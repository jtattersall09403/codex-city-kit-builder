"""A pelt held at its holes, the cord that laces two together, and a tooth, at sizes no kit uses: whole numbers, where they were sent, within their cost."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"kits/core")]
from lite import beasts, craft, mesh  # noqa: E402
from sheets import beast, fibre  # noqa: E402

S = beast.stock("Beast")
ROPE = craft.Stock("Fibre", fibre.rows(), 2.)


def whole(m):
    for chunks in m.parts.values():
        assert all(np.isfinite(np.asarray(a, float)).all() for c in chunks for a in c)
    return m.bounds()


def test_pelts_are_laced_hole_to_hole():
    m = mesh.Mesh()

    def flat(a, b):
        return a*1.6, 0, b*1.2
    one = beasts.pelt(m, flat, [(0, 0), (.48, 0), (.48, 1), (0, 1)], (0, -1, 0), S, seed=1)
    two = beasts.pelt(m, flat, [(.52, 0), (1, 0), (1, 1), (.52, 1)], (0, -1, 0), S, seed=2)
    a, b = np.asarray(one[0][1]), np.asarray(two[0][3])[::-1]
    assert len(one[0]) == 4 and a.shape == b.shape
    assert np.linalg.norm(a-b, axis=1).max() < .35          # each hole looks at its own fellow over the gap
    beasts.lace(m, a, b, (0, -1, 0), ROPE)
    lo, hi = whole(m)
    assert hi[0]-lo[0] > 1.4 and hi[1]-lo[1] < .3


def test_a_tooth_ends_where_it_is_sent():
    m = mesh.Mesh()
    beasts.fang(m, (0, 0, 0), (0, 0, -1), .31, .05, S, bend=(.06, 0, 0))
    lo, hi = whole(m)
    assert abs(lo[2]+.31) < .02 and m.count <= 2*10*7
