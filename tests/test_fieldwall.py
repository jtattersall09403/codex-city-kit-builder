"""A wall of gathered stones: each a body that looks at the room, joints left open to the earth, an opening kept clear, a ring that closes on itself."""
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import fieldwall  # noqa: E402
from lite.mesh import Mesh  # noqa: E402


def laid(region, f, **k):
    m = fieldwall.over(Mesh(), region, f, 'CbStone', **k); return [np.concatenate([np.asarray(c[i]) for c in m.parts['CbStone']]) for i in range(4)]


def test_cells_are_unlike_and_cover_the_plan():
    C = fieldwall.cells(box(0, 0, 6, 3), .34, seed=3); a = np.array([c.area for c in C if 0 < c.centroid.x < 6 and 0 < c.centroid.y < 3])
    assert .8*18 < a.sum() < 1.2*18 and np.percentile(a, 90) > 2.2*np.percentile(a, 10) and abs(np.sqrt(np.median(a))-.34) < .10


def test_a_wall_looks_out_and_leaves_its_window_open():
    for flip in (False, True):
        P, UV, C, N = laid(box(0, 0, 5, 2.6)-box(2, .6, 3, 1.9), lambda s, v, d: np.stack([s, d if flip else -d, v], -1), flip=flip, seed=2); way = 1. if flip else -1.
        n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); assert (n[:, 1]*way > -1e-9).mean() > .97 and (N[..., 1]*way > 0).mean() > .9
        c = P.mean(1); assert not ((c[:, 0] > 2.02) & (c[:, 0] < 2.98) & (c[:, 2] > .62) & (c[:, 2] < 1.88)).any()
        assert np.ptp(P[..., 1]) > .09 and np.isfinite(UV).all() and np.isfinite(N).all() and 0 <= C.min() and C.max() <= 1 and len(P) < 13*650


def test_a_ring_closes():
    r = 3.3; w = math.tau*r; P, *_ = laid(box(0, 0, w, 2), lambda s, v, d: np.stack([(r-d)*np.cos(s/r), (r-d)*np.sin(s/r), v], -1), flip=True, wrap=w, seed=5, bed=False)
    a = np.arctan2(P[..., 1], P[..., 0]).mean(1); seam = np.abs(a) < .05; assert seam.sum() > 20          # stones lie across the place where the plan begins and ends
