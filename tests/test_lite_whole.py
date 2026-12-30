"""A build that stopped is known, two builds do not write in one folder, one name is one model. And what a room's skin gains from its weather."""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import clay, nif, weather, whole  # noqa: E402
from lite.mesh import Mesh  # noqa: E402


def test_a_build_that_stopped_is_known_until_one_ends(tmp_path):
    f = tmp_path/'Data/meshes/a.nif'; assert whole.unfinished(tmp_path) is None
    with pytest.raises(ZeroDivisionError), whole.writing([f]): assert 'still writing' in whole.unfinished(tmp_path); 1/0
    assert whole.unfinished(tmp_path)
    with whole.writing([f]): pass
    assert whole.unfinished(tmp_path) is None


def test_a_second_build_waits_and_a_dead_one_does_not_count(tmp_path):
    p = subprocess.Popen(['sleep', '60'], start_new_session=True); m = tmp_path/'.build'; m.mkdir(); (m/f'{p.pid}-{p.pid}').write_text('now')
    try:
        with pytest.raises(SystemExit, match='another build'), whole.writing([tmp_path/'Data/a.nif']): pass
    finally: p.kill(); p.wait()
    assert 'stopped' in whole.unfinished(tmp_path)
    with whole.writing([tmp_path/'Data/a.nif']): pass
    assert whole.unfinished(tmp_path) is None


def test_workers_of_one_build_write_side_by_side(tmp_path):
    m = tmp_path/'.build'; m.mkdir(); (m/f'{os.getpgrp()}-{os.getppid()}').write_text('now')
    with whole.writing([tmp_path/'Data/a.nif']): pass
    assert len(list(m.iterdir())) == 1


def plate(x): m = Mesh(); m.quad('W', (0, 0, 0), (x, 0, 0), (x, 0, 1), (0, 0, 1)); return m


def test_two_models_under_one_name_are_refused():
    P = whole.Pieces(); a = P.make('LampArm', lambda: plate(1)); assert P.make('LampArm', plate(1)) is a
    with pytest.raises(ValueError, match='LampArm'): P.make('LampArm', plate(2))


def test_a_sheet_far_from_nought_is_brought_back_by_whole_repeats():
    P = np.zeros((2, 3, 3)); U = np.array([[(100.2, 3), (101.2, 3), (101.2, 4)]]*2, float); V = nif.near({'S': (P, U, P, P)})['S'][1]
    assert np.abs(V).max() < 6 and np.allclose((U-V) % 1, 0) and np.allclose(np.ptp(V, 1), np.ptp(U, 1)); assert nif.near({'S': (P, U-100, P, P)})['S'][1] is not None


def test_salt_and_stains_only_when_asked():
    g = np.random.default_rng(1).uniform(0, 4, (4000, 3)); w = np.tile([0, -1., 0], (4000, 1)); f = np.tile([0, 0, 1.], (4000, 1)); g[:, 2] *= .4; A, B = weather.Climate(), weather.Climate(salt=.8, stains=.5)
    a, b = weather.factor(g, w, A, 'plaster', indoors=True), weather.factor(g, w, B, 'plaster', indoors=True); assert (b.sum(1) > a.sum(1)*1.02).any()
    a, b = weather.factor(g, f, A, indoors=True), weather.factor(g, f, B, indoors=True); q = (b.sum(1) < a.sum(1)*.9).mean(); assert .1 < q < .7


def test_a_corner_of_clay_is_dark_only_when_asked():
    class Room(clay.Clay):
        def field(self, P): return -np.minimum(np.minimum(P[:, 0], P[:, 2]), 9.)          # air where x and z are positive
    R = Room.__new__(Room); R.air = True; N = np.tile([1., 0, 0], (1, 3, 1)); low, high = np.array([[(0, 0, .03), (0, .1, .03), (0, 0, .06)]]), np.array([[(0, 0, 3), (0, .1, 3), (0, 0, 3.1)]])
    assert R.hollow(low, N, .62).max() < R.hollow(high, N, .62).min() and clay.Clay.hollows == 0 and clay.Clay.seams == 1
    P = plate(1).parts['W'][0][0]; d = clay._seams([('a', P), ('b', P+[1, 0, 0])], .66); assert np.isclose(d[0].min(), .66) and np.isclose(d[0].max(), 1)
