"""A tilted floor stays walkable: every walked face of its hulls is level or has three corners."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"kits"/"core"))
from lite import collide  # noqa: E402

A = np.linspace(0, 2*np.pi, 9)[:-1]
SLAB = np.array([(3*np.cos(a), 3*np.sin(a), z) for a in A for z in (0., -.28)])
c, s = np.cos(.35), np.sin(.35)
TURN = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def test_level_slab_is_kept():
    assert len(collide.level_or_three([SLAB])) == 1


def test_tilted_slab_is_cut_in_three_cornered_tops():
    got = collide.level_or_three([SLAB @ TURN.T])
    assert len(got) == 6
    area = 0
    for h in got:
        up = collide.tops(h)
        assert [len(q) for q, _ in up] == [3]
        q = up[0][0]
        area += np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0]))/2
    assert abs(area-.5*8*9*np.sin(np.pi/4)) < 1e-6


def test_steep_solid_keeps_its_volume():
    from scipy.spatial import ConvexHull
    box = np.array([(x, y, z) for x in (0, 1.) for y in (0, 2.) for z in (0, .8)]) @ np.array([[1, 0, 0], [0, .75, -.6614], [0, .6614, .75]]).T
    got = collide.level_or_three([box])
    assert all(len(q) == 3 for h in got for q, flat in collide.tops(h) if not flat)
    assert abs(sum(ConvexHull(h).volume for h in got)-ConvexHull(box).volume) < 1e-9
