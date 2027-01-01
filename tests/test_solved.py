"""A solved material is called and never laid again by hand; a built space is never left bare."""
import datetime
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
import furnished as F
import solved as S

DAY = datetime.date(2026, 12, 25)
CUP = 'Skyrim.esm:0B9BDC'
ROOM = dict(things=[dict(id='bed', role='bed', piece='dunmer bed'), dict(id='top', role='goods', items=[CUP])])


@pytest.mark.parametrize('code', ["a = ROW['thatch']", "a, b = fibre.rows()['reed']", "S.v('mat', .5)", "v = T.v(f'board{n}', .1)", "x = S.rows['rope']"])
def test_a_library_row_taken_by_hand_is_seen(code):
    assert S.by_hand(code)


@pytest.mark.parametrize('code', ["craft.member(m, a, b, .2, .2, W, 'board1')", "S.v('beam0', .5)", "kind == 'reed'", "style['reed']", "cover.thatch(m, f, S)"])
def test_giving_the_row_or_the_sheet_to_the_library_is_not(code):
    assert not S.by_hand(code)


def test_a_kit_folder_beside_the_city_is_read_too():
    D = S.folders('show-root-canopy')
    assert D[0] == 'cities/show-root-canopy' and {'kits/root-and-sap', 'kits/canopy', 'kits/spore-tree'} <= set(D)
    assert not [d for d in D if d.startswith('kits/core')]
    assert S.folders('no-such-city') == ['cities/no-such-city']


def test_every_sheet_answers_for_itself():
    code = {'cities/a/paint.py': 'from sheets import fibre\nfibre.sheet(fibre.Fibre())\n'}
    say = lambda row, **k: S.faults('a', code, row, ['X'], today=DAY, **k)
    assert 'no row' in say({})[0]
    assert say({'X': dict(by='fibre.sheet')}) == []
    assert 'no code of a calls it' in say({'X': dict(by='wood.timber')})[0]
    assert '`tried`' in say({'X': dict(new='salt crust')})[0]
    new = dict(new='salt crust', tried='cliff.face tinted white: it breaks like rock', since='2026-12-24')
    assert say({'X': new}) == []
    assert 'not yet in the library' in say({'X': new | dict(since='2026-12-20')})[0]
    assert say({'X': new | dict(since='2026-12-20', only_here='no other place has pans')}) == []
    assert say({}, owed=dict(sheets=['X'])) == []


def test_a_strip_cut_for_another_thing_says_what_it_is():
    code = {'kits/a/r.py': "x = S.v('thatch', 0)\ny = S.v('mat', 0)\n"}
    left = S.faults('a', code, dict(strips={'kits/a/r.py': dict(thatch='single blades of long grass', mat='why')}), [])
    assert len(left) == 1 and 'woven mat' in left[0]


def test_a_show_is_answered_for_by_its_kits(tmp_path, monkeypatch):
    import json, subprocess
    put = lambda f, t: ((tmp_path / f).parent.mkdir(parents=True, exist_ok=True), (tmp_path / f).write_text(t))
    put('kits/register.json', json.dumps(dict(kits=[dict(id='hut', folders=['kits/hut/', 'cities/show-x', 'kits/core/lite']), dict(id='b', folders=['kits/b', 'cities/show-y'])])))
    for f in ('kits/hut/part.py', 'kits/b/part.py', 'kits/core/lite/mesh.py', 'cities/show-x/build.py'): put(f, 'a = 1\n')
    git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=tmp_path, check=True, capture_output=True)
    git('init', '-q'); git('add', '.'); git('commit', '-qm', 'one')
    monkeypatch.setattr(S, 'ROOT', tmp_path)
    assert set(S.files('show-x')) == set(S.files('show-x', 'HEAD')) == {'cities/show-x/build.py', 'kits/hut/part.py'}


def test_an_old_count_may_fall_and_never_rise():
    one, two = {'cities/a/r.py': "x = S.v('thatch', 0)\n"}, {'cities/a/r.py': "x = S.v('thatch', 0)\ny = S.v('thatch', 1)\n"}
    owed = dict(rows={'cities/a/r.py': 1})
    assert not S.faults('a', one, {}, [], owed) and S.faults('a', two, {}, [], owed) and S.faults('a', one, {}, [])


def test_the_list_is_whole_and_the_page_is_made_from_it():
    from lite import basketry, drape, grown, hearth
    from lite import beasts, clay, craft, cliff, cover, hand, hollow, hull, ironwork, joinery, netting, parts, reed, rooms, strand, tideline, wares, works
    from sheets import hide, net, root, sand, stone, wild
    here = dict(basketry=basketry, drape=drape, grown=grown, hearth=hearth, joinery=joinery, reed=reed, hand=hand, beasts=beasts, clay=clay, hollow=hollow, hull=hull, strand=strand, netting=netting, tideline=tideline, hide=hide, net=net, root=root, sand=sand, stone=stone, wild=wild, cover=cover, craft=craft, parts=parts, cliff=cliff, ironwork=ironwork, rooms=rooms, wares=wares, works=works)
    for k, v in S.LIST['materials'].items():
        assert v['paint'] in S.LIST['painters'] and (S.ROOT / 'docs' / v['picture']).is_file(), k
        for c in v['call']:
            m, _, f = c.partition('.')
            assert m not in here or not f or hasattr(here[m], f.split('.')[0]), c
    assert (S.ROOT / 'docs/solved-materials.md').read_text() == S.page()


def test_a_built_space_is_furnished_with_loose_things_by_id():
    known = {CUP: {}}
    assert F.bare(ROOM, known) == []
    assert 'bare' in F.bare(None, known)[0]
    assert 'ids in `items`' in F.bare(dict(things=[ROOM['things'][0], dict(id='top', role='goods')]), known)[0]
    assert 'no thing one can carry' in F.bare(dict(things=[ROOM['things'][0], dict(id='top', role='goods', items=['x:1'])]), known)[0]
    assert F.bare(dict(things=ROOM['things'][:1], no_loose='a flooded shaft, nothing would stay'), known) == []


def test_one_space_is_finished_before_the_next_is_begun():
    order = [dict(space='Hut', made_by='rooms.py:hut'), dict(space='Shed', made_by='rooms.py:shed')]
    known = {CUP: {}}
    assert F.faults({'Hut': ROOM}, order, {'rooms.py:hut'}, known=known) == []
    got = F.faults({}, order, {'rooms.py:hut', 'rooms.py:shed'}, known=known)
    assert any('finish Hut first' in g for g in got) and len(got) == 3
    assert 'no order.json' in F.faults({'Hut': ROOM}, [], set(), known=known)[0]
    assert F.faults({'Old': None}, [], set(), owed=['Old'], older=True, known=known) == []


def test_the_held_list_is_names_and_sizes_only():
    H = F.held()
    assert len(H) > 250 and all(set(r) == {'name', 'kind', 'size', 'words'} and len(r['size']) == 3 for r in H.values())


def test_the_coverings_lay_what_they_say():
    import samples
    samples.ready()
    for n, f in samples.KINDS.items():
        m, _, _, (tris, amount, _) = f()
        assert 0 < tris <= m.count and amount > 0 and all((r[2] >= 0).all() for rows in m.parts.values() for r in rows), n


def test_a_bare_room_is_not_pictured(tmp_path):
    import handover
    d = tmp_path / 'cities/x/draft'
    (d / 'rooms/Hut').mkdir(parents=True)
    (d / 'rooms/Hut/room.json').write_text('{}')
    assert 'stands bare' in handover.not_shown(d, 'Hut')[0]
    assert handover.main(['add', str(d), '--picture', 'a.jpg', '--room', 'Hut']) == 1


def test_an_outdoor_space_is_written_about_the_worlds_axes(tmp_path):
    import json
    from unittest.mock import patch
    for name, turn in (('Yard', -.1), ('Well', -0.0)):
        d = tmp_path / 'cities/x/draft/outdoors' / name
        d.mkdir(parents=True)
        (d / 'room.json').write_text(json.dumps(dict(turn=turn)))
    with patch.object(F, 'ROOT', tmp_path):
        assert [r.split(':')[0] for r in F.turned('x')] == ['Yard']
