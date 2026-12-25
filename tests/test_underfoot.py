"""What people walk on is solid as it is drawn: no floor over a notch, a block under every drawn floor that has none."""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"kits"/"core"))
from lite import collide, mesh  # noqa: E402


def test_a_broad_floor_does_not_swallow_a_notch():
    a = np.radians(np.linspace(5, 355, 60))
    leaf = Polygon([(2, 0), *zip(8*np.cos(a), 8*np.sin(a))])          # a leaf 16 m across, its notch over a metre wide at the rim: under 3 in 100 of it
    assert leaf.area > .97*leaf.convex_hull.area
    parts = collide.convex_parts(leaf, .97)
    assert not any(p.contains(Point(7.4, 0)) for p in parts)
    assert sum(p.area for p in parts) > .97*leaf.area


def test_a_drawn_floor_gets_a_block_and_a_carried_one_none():
    x = np.linspace(0, 6, 25)
    X, Y = np.meshgrid(x, x, indexing="ij")
    P = np.stack([X, Y, .5*X+.05*np.sin(Y)], -1)
    a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
    T = np.concatenate([np.stack(q, 2).reshape(-1, 3, 3) for q in ((a, b, c), (a, c, d))])
    m = mesh.Mesh()
    assert collide.underfoot(m, T, skin=.08)
    assert all(len(q) == 3 or flat for h in m.hulls for q, flat in collide.tops(h))          # the walking mesh takes them as they are
    n = len(m.hulls)
    inner = T[(T[..., :2].min((1, 2)) > .1) & (T[..., :2].max((1, 2)) < 5.9)]          # a tilted block may stop a finger short of the rim
    assert collide.underfoot(m, inner, skin=.08) == 0 and len(m.hulls) == n
