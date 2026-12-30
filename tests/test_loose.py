import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import loose  # noqa: E402

W = {'a:1': dict(weight=.5, value=1), 'a:2': dict(weight=3., value=4), 'a:9': dict(weight=9., value=25, anim='sword', speed=1., reach=1., damage=7, keywords=['k'])}
ROPE = dict(id='rope', name='Coil of rope', kind='misc', model='Rope', size=[.4, .4, .1], weight=1., value=2, like=['a:1', 'a:2'], why='none is held')


def test_an_item_is_priced_like_its_kin_and_armour_is_refused():
    assert loose.item(ROPE, W, {}) == []
    assert 'outside' in loose.item({**ROPE, 'value': 50}, W, {})[0]
    assert 'armour' in loose.item({**ROPE, 'kind': 'armour'}, W, {})[0]


def test_a_hung_bunch_yields_a_held_herb():
    r = dict(id='bunch', name='Drying bog cotton', kind='harvest', model='Bunch', size=[.2, .2, .5], why='no such bunch is held', gives='a:3')
    assert loose.item(r, {'a:3': dict(kind='ingredient')}, {}) == []
    assert 'gives' in loose.item({**r, 'gives': 'a:1'}, W, {})[0]


def test_a_weapon_is_meant_and_works_as_its_base():
    w = {**ROPE, 'kind': 'weapon', 'like': ['a:9', 'a:2'], 'weight': 8., 'value': 20, 'size': [.1, 1., .05]}
    assert len(loose.item(w, W, {'a:9': 1.})) == 2
    w |= dict(base='a:9', on_purpose='their guards carry it')
    assert loose.item(w, W, {'a:9': 1.}) == []
    assert 'reach' in loose.item({**w, 'reach': 1.4}, W, {'a:9': 1.})[0]
    assert 'long' in loose.item(w, W, {'a:9': 1.6})[0]


def test_a_thing_that_looks_loose_is_an_item_or_fixed(tmp_path):
    f = tmp_path/loose.F; f.mkdir(parents=True); c = tmp_path/'cities/show-x'; c.mkdir(parents=True)
    (f/'worth.jsonl').write_text(json.dumps(dict(id='a:1', **W['a:1']))); (f/'held.json').write_text('{"things": {}}'); (f/'measures.jsonl').write_text('')
    (c/'scenes.json').write_text(json.dumps(dict(scenes=[dict(id='s', rooms=['R'])])))
    assert len(loose.check('show-x', tmp_path)) == 2
    rows = [dict(where='s', none=True), dict(where='R', thing='a cup', item='a:1'), dict(where='R', thing='a knife')]
    (c/'takeable.json').write_text(json.dumps(rows)); assert loose.check('show-x', tmp_path) == ['R: a knife looks as if one could take it, and nobody can']


def test_a_real_book_chosen_by_title_may_lie_on_a_table():
    import furnished
    ids = loose.books()
    assert len(ids) > 800
    row = dict(id='top', role='goods', items=[sorted(ids)[0]])
    assert furnished.bare(dict(things=[dict(id='t', piece='table', role='table'), row])) == []
