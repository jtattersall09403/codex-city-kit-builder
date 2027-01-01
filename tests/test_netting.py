"""A net hangs from its hooks, lies on what is under it and never through it, and falls past an edge."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import mesh, netting  # noqa: E402
from sheets import net  # noqa: E402

N = netting.stock('Net')


def test_it_hangs_by_its_hooks_and_swags_between():
    m = mesh.Mesh(); P = netting.slung(m, [(0, 0, 2.), (2., 0, 2.)], N, 1.)
    assert np.allclose(P[0, 0], (0, 0, 2.)) and np.allclose(P[0, -1], (2., 0, 2.))
    assert 2.-P[0, P.shape[1]//2, 2] > .3 and .7 < np.ptp(P[:, P.shape[1]//2, 2]) < 1.15 and 0 < m.count < 2500


def test_it_lies_on_a_bench_and_falls_past_its_edge():
    H = lambda x, y: np.where(np.abs(y) < .25, .5, 0.)
    m = mesh.Mesh(); P = netting.thrown(m, (0, 0, 0), 1., 1., N, H, seed=2)
    on = np.abs(P[..., 1]) < .22
    assert (P[on][:, 2] > .5).all() and P[..., 2].min() < .40 and P[..., 2].min() > 0


def test_a_heap_is_low_and_thick_and_stands_on_its_floor():
    m = mesh.Mesh(); P = netting.heap(m, (1., 2., .5), 1., .8, N, high=.24)
    assert .15 < P[..., 2].max()-.5 < .5 and P[..., 2].min() > .499 and np.ptp(P[..., 0]) < 1.6


def test_its_sheet_is_mostly_holes():
    c, h, s, metres, a = net.fine(256)
    assert .1 < a.mean() < .35 and metres == 1. and h.max() > 0
