"""Thorn's paving has no slit between two streets."""
import importlib.util
import sys
import unittest
from pathlib import Path
import shapely as sh
ROOT = Path(__file__).resolve().parents[1]


class Closed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """By its path: another kit has a streets.py too."""
        old, had = list(sys.path), {k: sys.modules.pop(k, None) for k in ('ground', 'plan', 'streets')}
        sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try:
            spec = importlib.util.spec_from_file_location('thorn_streets', ROOT/'cities/thorn/build/streets.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v
        cls.closed = staticmethod(m.closed)

    def test_a_slit_is_paved_and_a_gap_is_left(self):
        slit = self.closed(sh.box(0, 0, 2, 5) | sh.box(2.1, 0, 4, 5), sh.Polygon()); self.assertAlmostEqual(slit.area, 20, 2)
        gap = self.closed(sh.box(0, 0, 2, 5) | sh.box(2.6, 0, 4, 5), sh.Polygon()); self.assertAlmostEqual(gap.area, 17, 2)

    def test_never_over_another_paving(self): self.assertAlmostEqual(self.closed(sh.box(0, 0, 2, 5) | sh.box(2.1, 0, 4, 5), sh.box(2, 0, 2.1, 5)).area, 19.5, 2)


class Boats(unittest.TestCase):
    def test_no_water_shows_through_a_ship(self):
        """The deck once ended short of the bow, and a slit ran under the rail: the sea showed there from the quay."""
        import numpy as np
        old, names = list(sys.path), ('props', 'ground', 'plan', 'settle', 'lime', 'paint'); had = {k: sys.modules.pop(k, None) for k in names}
        sys.path[:0] = [str(ROOT/'cities/thorn/build'), str(ROOT/'kits/core')]
        try: from lite import faces; import props
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v
        for L, B, D, rig in ((13.5, 4., 1.9, 1), (5.2, 1.35, .55, 0)):
            T = np.concatenate([r[0] for rows in props.boat(L, B, D, rig).parts.values() for r in rows]); S = faces._scene(T)
            X, Y = np.meshgrid(np.linspace(-L/2, L/2, 200), np.linspace(-B/2, B/2, 80)); o = np.stack([X.ravel(), Y.ravel(), np.full(X.size, 30.)], 1).astype('f4')
            s = np.linspace(-1, 1, 9); o = o[abs(o[:, 1]) < np.interp(o[:, 0]/(L/2), s, B/2*(1-abs(s)**2.6)**.7)*.97]; h = S.run(o, np.tile([0, 0, -1.], (len(o), 1)).astype('f4'))
            up = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])[:, 2]; self.assertFalse(((h < 0) | ((up[h] <= 0) & (T[h, :, 2].mean(1) < D*1.1))).any())


if __name__ == '__main__': unittest.main()
