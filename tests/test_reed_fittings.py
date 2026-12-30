"""Stone, sculpture and fittings of the stilt and reed kit at sizes no place uses: closed joints, sound faces, sizes kept."""
import importlib
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"kits/argonian-stilt-reed"), str(ROOT/"kits/core")]


def points(m):
    return np.concatenate([f[0].reshape(-1, 3) for fs in m.parts.values() for f in fs])


def sound(m, most):
    n = 0
    for fs in m.parts.values():
        for P, UV, C, N in fs:
            assert np.isfinite(np.asarray(P, float)).all() and np.isfinite(np.asarray(UV, float)).all()
            assert 0 <= np.asarray(C, float).min() and np.asarray(C, float).max() < 1.15          # the exporter cuts at 1
            n += len(P)
    assert 0 < n < most, n


@pytest.mark.parametrize("half,rise,n", [(.47, .31, 7), (1.9, 1.05, 17)])
def test_arch_stones_meet(half, rise, n):
    mason, mesh = importlib.import_module("mason"), importlib.import_module("stock").mesh
    m = mesh.Mesh()
    mason.arch(m, (3., -2., 1.2), half, rise, n=n, joint=None, seed=9)
    P = points(m)-[3., -2., 1.2]
    a = np.sort(np.arctan2(P[:, 2]/rise, P[:, 0]/half))
    # the widest empty angle, at the opening's edge, is a joint and no gap
    a = a[(a > .05) & (a < math.pi-.05)]
    inner = P[np.hypot(P[:, 0]/half, P[:, 2]/rise) < 1.12]
    t = np.unique(np.round(np.sort(np.arctan2(inner[:, 2]/rise, inner[:, 0]/half)), 4))
    assert len(t) >= 2*n-2
    joints = np.sort(np.diff(t))[:n-1]*max(half, rise)
    assert joints.max() < .06, joints.max()


def test_fittings_at_other_sizes():
    fit = importlib.import_module("fit")
    for m, most in ((fit.stove(1.3, .7, .8, pipe_=1.9, seed=41), 6000), (fit.niche(.8, 1.2, seed=41), 6000), (fit.hoist(1.7, .8, seed=41), 6000),
                    (fit.netheap(1.4, 1.1, .3, seed=41), 6000), (fit.catch(.9, .4, seed=41, n=30), 6000), (fit.cases([(0, 0, 0, .2, (.8, .5, .4))], 41), 6000)):
        sound(m, most)


def test_figure_keeps_its_height_and_fineness():
    sculpt, mesh = importlib.import_module("sculpt"), importlib.import_module("stock").mesh
    n = []
    for fine in (.45, .75):
        m = mesh.Mesh()
        sculpt.figure(m, high=1.42, seed=77, fine=fine)
        P = points(m)
        assert abs(P[:, 2].max()-P[:, 2].min()-1.42) < .25
        n.append(sum(len(f[0]) for fs in m.parts.values() for f in fs))
    assert n[0] < n[1]
