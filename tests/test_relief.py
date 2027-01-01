"""A wall of stones in relief: it covers its outline once, leaves its openings open, faces the way it is told, and stands out of its joints."""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import relief  # noqa: E402
from sheets import masonry  # noqa: E402

LOOK = masonry.Stone(lay='slabs', slabs=60, even=1, flat=1.6, deep=.05, proud=.03, tilt=.03, seed=4)
T = relief.tile(LOOK, n=512, sheet=False)
WALL = lambda s, z: np.stack(np.broadcast_arrays(np.asarray(s, float), 0., np.asarray(z, float)), -1)


def area(P): return np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1).sum()/2


def test_the_tile_covers_its_repeat_once():
    w = T['x'][T['t']]; e, h = w[:, 1]-w[:, 0], w[:, 2]-w[:, 0]; a = (e[:, 0]*h[:, 1]-e[:, 1]*h[:, 0])/2
    assert (a > 0).all() and abs(a.sum()-1) < 2e-3


def test_a_wall_with_a_hole_is_whole_and_open():
    region = box(0, 0, 5, 2.6)-box(2, .5, 3, 1.9)
    for flip in (False, True):
        (P, UV, C, N), = relief.lay(T, region, WALL, flip=flip)
        flat = P.copy(); flat[..., 1] = 0
        assert abs(area(flat)-region.area) < .02*region.area
        c = P.mean(1); assert not ((c[:, 0] > 2.01) & (c[:, 0] < 2.99) & (c[:, 2] > .51) & (c[:, 2] < 1.89)).any()
        way = 1. if flip else -1.
        assert (N[..., 1]*way > 0).mean() > .97 and (np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])[:, 1]*way > 0).mean() > .99
        assert np.isfinite(N).all() and np.ptp(P[..., 1]) > .06


def test_an_outline_of_nothing_gives_nothing():
    assert relief.lay(T, box(0, 0, 0, 0), WALL) == []
