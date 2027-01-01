"""Thorn's goods are made with their faces outward: hung cloths, drying herbs, bale ropes and wheel rims were once made inside out, and the repair step patched them face by face."""
import sys
import unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]


class Outward(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old, names = list(sys.path), ('wares', 'skins'); had = {k: sys.modules.pop(k, None) for k in names}
        sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try: import wares; cls.W = wares; from lite import faces; cls.faces = faces
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v

    def backs(self, m, front):
        """The share of what an eye round it meets that has its back turned; `front`: the thing hangs on a wall. The largest over its parts."""
        rows = m.parts['wares']; T = np.concatenate([r[0] for r in rows]); part = np.repeat(np.arange(len(rows)), [len(r[0]) for r in rows]); S = self.faces._scene(T); lo, hi = m.bounds(); c, R = (lo+hi)/2, np.linalg.norm(hi-lo); g = np.random.default_rng(1); n = 30000
        a = -g.uniform(.15, 3., n) if front else g.uniform(0, 6.28, n); o = c+np.stack([np.cos(a)*(R+.5), np.sin(a)*(R+.5), g.uniform(-.1, .9, n)*R], 1); d = g.uniform(lo, hi, (n, 3))-o; h = S.run(o.astype('f4'), d.astype('f4')); d, h = d[h >= 0], h[h >= 0]
        N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); back = (N[h]*d).sum(1) > 0; seen = np.bincount(part[h], minlength=len(rows)); return max((np.bincount(part[h][back], minlength=len(rows))/np.maximum(seen, 1))[seen > 150])

    def test_a_hank_hangs_from_its_peg_and_lies_on_the_wall(self):
        """Two readers took the round hoops on the palace wall for rings stuck on it."""
        P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for rows in self.W.ropes().parts.values() for q in rows]); one = P[P[:, 0] < 0]; top, foot = one[one[:, 2] > one[:, 2].max()-.12], one[one[:, 2] < one[:, 2].min()+.3]
        self.assertLess(np.ptp(top[:, 0]), .6*np.ptp(foot[:, 0])); self.assertGreater(P[:, 1].max(), -.01)

    def test_nothing_is_inside_out(self):
        W = self.W
        for m in (W.hung(1), W.rack('cloth'), W.bale(), W.cart(), W.crate(), W.barrel(), W.coil(), W.sack(), W.steps([]), W.timber(), W.jar()): self.assertLess(self.backs(m, False), .7)
        for m in (W.ropes(), W.strands(), W.drying(), W.trays(), W.carpet()): self.assertLess(self.backs(m, True), .7)

    def test_a_cloths_lining_never_comes_through_it(self):
        for s in range(9):
            for h in (.6, .9, 1.25):
                T = np.concatenate([r[0] for r in self.W.hung(1, .6, h, s).parts['wares']]); S = self.faces._scene(T); x, z = [q.ravel() for q in np.meshgrid(np.linspace(-.27, .27, 60), np.linspace(-.42*h, -.05, 40))]
                for g in (-1, 1):
                    k = S.run(np.stack([x, 0*x+g*3, z], 1).astype('f4'), np.tile([0, -float(g), 0], (len(x), 1)).astype('f4')); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); self.assertFalse(((k >= 0) & (N[k, 1]*g < 0)).any())


if __name__ == '__main__': unittest.main()
