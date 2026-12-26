"""A pier against a house has a stone head and foot, not two bare ends: three readers named the bare one."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class Piers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old, had = list(sys.path), {k: sys.modules.pop(k) for k in ('shell', 'skins', 'lime', 'plan', 'wares') if k in sys.modules}; sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try:
            import shell; from lite.mesh import Face, Mesh; cls.shell, cls.Mesh = shell, Mesh; cls.face = Face
        finally:
            sys.path[:] = old
            for k in ('shell', 'skins', 'lime', 'plan', 'wares'): sys.modules.pop(k, None)
            sys.modules.update(had)

    def test_a_pier_has_a_head_and_a_foot(self):
        class Wall:
            def at(self, s, h, o=0.): return np.array([s, -o, h])
        m = self.Mesh(); self.shell.leaner(m, Wall(), 0., .62, .42, -.5, 3., .12, 0.); P = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['ashlar+']]); L = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['plaster']])
        self.assertGreater(P[:, 2].max(), L[:, 2].max()+.2)                                                       # the head covers its top
        for z in (L[:, 2].max(), .2):                                                                             # and stands proud of it, as the foot does
            near = P[np.abs(P[:, 2]-z) < .25]; self.assertGreater(np.ptp(near[:, 0]), .72*.62)
        N = [np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])) for q in m.parts['ashlar+'] for t in np.asarray(q[0]).reshape(-1, 3, 3)]; C = [np.asarray(t).mean(0) for q in m.parts['ashlar+'] for t in np.asarray(q[0]).reshape(-1, 3, 3)]
        self.assertTrue(all(n @ (c-np.array([0, .3, c[2]-.05 if n[2] >= 0 else c[2]+.05])) > 0 for n, c in zip(N, C)))  # every face looks out


if __name__ == '__main__': unittest.main()
