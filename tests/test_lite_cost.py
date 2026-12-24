"""The cost of a place is counted as the game loads it, and a model or a place over a limit is said by its key."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import cost

ROW = lambda t, *s: dict(triangles=t, sheets=list(s), middle=[0, 0, 100], radius=150.)


def test_joined_draws_and_the_loaded_squares():
    P = dict(Wall=ROW(100, 'stone', 'moss'), Post=ROW(10, 'wood')); R = [('Wall', (i*300, 0, 0), 0, 1) for i in range(9)]+[('Post', (90000, 0, 0), 0, 1), ('Lost', (0, 0, 0), 0, 1)]
    c = cost.scene(P, R, [(0, 0, 0), (0, 70, 0)], [(-600, 0, 0)])
    assert c['square']['triangles'] == 900 and c['square']['loose'] == 18 and c['square']['draws'] == 2 and c['square']['sheets'] == 2 and c['unknown'] == {'Lost': 1}
    assert c['view']['triangles'] == 900 and c['lamp_gap'] == 1.0 and any('lamps' in x for x in cost.over(c))


def test_a_view_leaves_out_what_is_behind():
    P = dict(A=ROW(100, 's')); c = cost.scene(P, [('A', (x*3000, y*3000, 0), 0, 1) for x, y in ((0, 1), (0, -1), (1, 0), (-1, 0))], (), [(0, 0, 0)])
    assert c['view']['triangles'] < 400 and c['square']['triangles'] == 400


def test_what_is_over_is_said_by_its_key():
    t = cost.LIMITS['view']['triangles']; P = dict(Roof=ROW(t//2, 'tile'), Shed=ROW(10, 'wood')); c = cost.scene(P, [('Roof', (0, i*100, 0), 0, 1) for i in range(4)], (), [(0, -900, 0)])
    assert any('Roof' in x for x in cost.over(c)) and 'OVER' in cost.report(c)
    assert [m for m in cost.models(P) if m.startswith('Roof')] and not [m for m in cost.models(P) if m.startswith('Shed')] and not cost.models(P, only={'Shed'})


def test_the_writer_notes_each_model(tmp_path):
    import numpy as np
    T = np.zeros((1, 3, 3)); T[0, 1, 0] = 2; q = dict(path=tmp_path/'draft/Data/meshes/X/A.nif', parts={'oak': (T, None, None, None)}); (tmp_path/'draft').mkdir()
    cost.note([q], {'A': dict(triangles=1)}, {'oak': dict(sheet='Wood')}); P = __import__('json').loads((tmp_path/'draft/cost.json').read_text())
    assert P['A'] == dict(triangles=1, sheets=['Wood'], middle=[70.0, 0.0, 0.0], radius=70.0)
