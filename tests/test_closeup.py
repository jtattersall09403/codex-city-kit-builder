"""A render is held against its study whole and in each of twelve squares, by what a reader found (tools/closeup.py)."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import closeup  # noqa: E402


def filled(d, **last):
    f = closeup.form(d)
    for r in f['squares']: r.update(shows='a carved arch', ours=[1, 1, 5, 5], there='our arch', says='ours has as deep a moulding', score=100)
    f['squares'][-1].update(last); f['whole'] = dict(says='ours is as rich as the study', score=96); closeup.write(d/'form.json', f)


def test_the_verdict_comes_from_the_whole_and_the_squares(tmp_path):
    s, r, t = tmp_path/'arch.jpg', tmp_path/'r.png', tmp_path/'studies.json'; d = tmp_path/'d'
    Image.new('RGB', (1344, 756), (90, 90, 90)).save(s); Image.new('RGB', (1600, 900), (60, 60, 60)).save(r)
    closeup.write(t, [dict(of=['arch', 'Hall'], picture='arch.jpg')]); assert len(closeup.cut(d, s, [r])) == 5
    with pytest.raises(SystemExit): closeup.pair(d)                                   # nobody has looked yet
    filled(d); assert len(closeup.pair(d)[0]) == 6
    filled(d, there=''); assert 'the same thing' in closeup.judged(closeup.form(d))[0][0]
    filled(d, ours=None, score=0, says='the bronze tree is not there'); assert 'C4 at 0' in closeup.keep(d, t, ['arch', 'Hall'])[0]
    assert json.loads(t.read_text())[0]['verdict'] == 'short'
    filled(d, score=70); assert closeup.judged(closeup.form(d)) == ([], [])            # a little poorer in one place, 95 over all
    filled(d, ours=None, score=None, says='only sky in this square'); assert not closeup.keep(d, t, ['arch', 'Hall'])
    row = json.loads(t.read_text())[0]; assert row['verdict'] == 'equal'
    root = Path('/'); row['against'] = str((tmp_path/'close/arch.jpg').relative_to('/')); assert closeup.faults(row, tmp_path, root) == []
    Image.new('RGB', (9, 9)).save(tmp_path/'close/arch.jpg'); assert 'not the one that was read' in closeup.faults(row, tmp_path, root)[0]
    assert 'square by square' in closeup.faults(dict(verdict='equal'), tmp_path, root)[0]


def test_a_second_look_keeps_where_things_are(tmp_path):
    s, r = tmp_path/'s.jpg', tmp_path/'r.png'; d = tmp_path/'d'; Image.new('RGB', (1344, 756)).save(s); Image.new('RGB', (1600, 900)).save(r)
    closeup.cut(d, s, [r]); filled(d); closeup.cut(d, s, [r]); q = closeup.form(d)['squares'][0]
    assert q['ours'] == [1, 1, 5, 5] and q['score'] == ''


def test_a_room_with_two_studies_has_a_verdict_for_each(tmp_path):
    s, r, t = tmp_path/'fire.jpg', tmp_path/'r.png', tmp_path/'studies.json'; d = tmp_path/'d'
    Image.new('RGB', (1344, 756), (90, 90, 90)).save(s); Image.new('RGB', (1600, 900), (60, 60, 60)).save(r)
    closeup.write(t, [dict(of=['Burrow'], picture='fire.jpg'), dict(of=['Burrow'], picture='pool.jpg', verdict='short')]); closeup.cut(d, s, [r]); filled(d)
    assert not closeup.keep(d, t, ['Burrow']); a, b = json.loads(t.read_text())
    assert a['verdict'] == 'equal' and a['close'] == 'close/fire.json' and b['verdict'] == 'short' and 'close' not in b
