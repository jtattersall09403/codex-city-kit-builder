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


def test_a_model_over_its_kind_stops_the_export_before_a_file_is_written(tmp_path, monkeypatch):
    import numpy as np, pytest
    from lite import nif
    q = lambda n, **k: dict(path=tmp_path/'draft/Data/meshes/X/A.nif', parts={'oak': (np.zeros((n, 3, 3)), None, None, None)}, **k)
    monkeypatch.setattr(nif, 'writer', lambda: pytest.fail('it went on to write'))
    for row, said in ((q(6001), 'limit of a model'), (q(2229, kind='ware'), 'limit of a ware'), (q(40001, big=True), 'limit of a building'), (q(40001, kind='room'), 'limit of a room')):
        with pytest.raises(SystemExit, match=said): nif.write([row], 'T', {})
    assert not (tmp_path/'draft/Data').exists()
    cost.before_export([q(6000), q(2228, kind='ware'), q(40000, big=True), q(99999, far=True)], {})
    with pytest.raises(ValueError, match='no kind'): cost.before_export([q(1, kind='chair')], {})


def test_a_place_is_held_to_what_skyrim_puts_in_one_view_by_kind():
    P = {f'H{i}': ROW(15000, 's') | dict(big=True) for i in range(30)}; R = [(k, (i*300, 0, 0), 0, 1) for i, k in enumerate(P)]
    c = cost.scene(P, R, (), [(4000, -9000, 0)]); assert c['view']['built'] == 450000 and any('404,000' in b for b in cost.over(c)) and any('models stand in that view' in b for b in cost.over(c))
    P = {f'W{i}': ROW(2000, 's') | dict(kind='ware') for i in range(70)}; R = [(k, (i*100, 0, 0), 0, 1) for i, k in enumerate(P)]
    c = cost.scene(P, R, (), [(3000, -9000, 0)]); assert c['view']['ware'] == 140000 and any('furniture and wares' in b for b in cost.over(c))


def test_no_place_but_the_first_three_may_be_over_and_theirs_only_falls():
    most = dict(gideon=1600000, thorn=674587, tsonac=596845); L = cost.LIMITS
    assert set(L['places']) <= set(most) and all(L['places'][k]['view']['triangles'] <= most[k] for k in L['places'])
    assert L['view']['built'] == 404000 and L['view']['ware'] == 125000 and L['view']['triangles'] == L['view']['built']+L['view']['ware']      # Skyrim's five walled cities, docs/cost.md
