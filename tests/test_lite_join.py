"""Neighbouring lots become one model: fewer draws, not one triangle moved, and nothing far off or over size is drawn in."""
import sys, unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import join
from lite.mesh import Mesh


def lot(*mats):
    m = Mesh(); [m.box(k, (0, 0, 1.+i), (4, 4, 1)) for i, k in enumerate(mats)]; return m


def world(p):
    out = []
    for n, at, yaw, s, *_ in p.refs:
        c, q = np.cos(yaw), np.sin(yaw); R = np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]])
        out += [np.asarray(r[0]).reshape(-1, 9)@np.kron(np.eye(3), R)*s+np.tile(at, 3) for rows in p.pieces[n].parts.values() for r in rows]
    out = np.concatenate(out).round(4)+0.; return out[np.lexsort(out.T)]


class Join(unittest.TestCase):
    def test_neighbours_join_and_nothing_moves(self):
        p = SimpleNamespace(pieces=dict(House_a=lot('plaster', 'wood', 'tile'), House_b=lot('plaster', 'wood'), House_far=lot('plaster', 'wood'), Door=lot('wood')), refs=[('House_a', (0, 0, 0), .0, 1., 'a'), ('House_b', (4.2, 0, .5), .3, 1.1, 'b'), ('House_far', (60, 0, 0), 0., 1., 'c'), ('Door', (0, 2, 0), 0., 1., 'a|d')])
        was = world(p); self.assertEqual(join.neighbours(p), 2); np.testing.assert_allclose(world(p), was, atol=1e-3)
        self.assertEqual(sorted(r[0] for r in p.refs), ['Door', 'House_a', 'House_far']); self.assertNotIn('House_b', p.pieces)

    def test_no_model_grows_past_its_limits(self):
        p = SimpleNamespace(pieces={f'House_{i}': lot('plaster', 'wood') for i in range(30)}, refs=[(f'House_{i}', (4.1*i, 0, 0), 0., 1., str(i)) for i in range(30)]); join.neighbours(p, wide=20., triangles=(80, 1, 1))
        for r in p.refs: lo, hi = p.pieces[r[0]].bounds(); self.assertLessEqual(p.pieces[r[0]].count, 80); self.assertLessEqual(hi[0]-lo[0], 20.)
        self.assertLess(len(p.refs), 30)


if __name__ == '__main__': unittest.main()
