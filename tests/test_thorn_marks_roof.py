"""Thorn's marks and house roofs: what stands on a curve lies on it, and a ridge runs only between walls that face apart."""
import importlib, sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; HERE = ROOT/'cities/thorn/build'


class Roofs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Thorn's own modules, and the names given back: other kits have a shell.py too."""
        names = [p.stem for p in HERE.glob('*.py')]; old, had = list(sys.path), {k: sys.modules.pop(k, None) for k in names}; sys.path[:0] = [str(HERE), str(ROOT/'kits/core')]
        try: cls.marks, cls.shell, cls.paint = (importlib.import_module(k) for k in ('landmarks', 'shell', 'paint'))
        finally:
            sys.path[:] = old
            for k, v in had.items():
                sys.modules.pop(k, None)
                if v is not None: sys.modules[k] = v

    def test_a_vent_lies_on_the_dome(self):
        from lite import faces
        m = self.marks.dome(4.9, 3.4); T = m.merged(); g = np.asarray(T['gilt'][0]).reshape(-1, 3, 3); v = np.asarray(T['trim+'][0]).reshape(-1, 3, 3)          # the dark way in; its gilt lip stands round it
        self.assertGreater(len(v), 20); n = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; self.assertTrue((n[:, 2] > 0).all())
        q = v.reshape(-1, 3); N = np.repeat(n, 3, 0); d = faces._scene(g.astype('f4')).run((q+N*.5).astype('f4'), (-N).astype('f4'), query='DISTANCE')-.5
        self.assertGreater(d.min(), .004); self.assertLess(d.max(), .04)

    def test_a_wedge_of_a_house_has_no_gable(self):
        for P, apart in (([(44, -33.2), (53, -33.4), (56, -32), (43, -30.5)], False), ([(0, 0), (9, 0), (9, 5), (0, 5)], True)):
            Q = self.shell.hull(np.array(P, float)); e = np.roll(Q, -1, 0)-Q; i, j = self.shell.ends(Q); self.assertEqual((e[i] @ e[j])/np.hypot(*e[i])/np.hypot(*e[j]) < -.7, apart)

    def test_a_sharp_corner_has_no_spike(self):
        import shapely as sh
        Q = np.array([(44, -33.2), (53, -33.4), (56, -32), (43, -30.5)], float); B = self.shell.blunt(self.shell.hull(Q)); eave = sh.Polygon(B).buffer(.65, join_style=2)
        self.assertGreater(len(B), 4); self.assertTrue(eave.covers(sh.Polygon(Q))); self.assertLess(max(sh.Polygon(Q).distance(sh.Point(p)) for p in eave.exterior.coords), 1.3)          # 2.3 before the cut
        R = np.array([(0, 0), (9, 0), (9, 5), (0, 5)], float); self.assertEqual(len(self.shell.blunt(R)), 4)

    def test_a_sheet_older_than_its_recipe_is_found(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.paint.old(t, ['thatch', 'wood']), ['thatch', 'wood'])
            (Path(t)/'thatch.recipe').write_text(self.paint.stamp('thatch')); (Path(t)/'wood.recipe').write_text('another'); self.assertEqual(self.paint.old(t, ['thatch', 'wood']), ['wood'])

    def test_straw_lies_down_the_slope(self):
        """Along a stalk the sheet changes far less than across it: the first recipe had it the wrong way round."""
        import tempfile
        from PIL import Image
        with tempfile.TemporaryDirectory() as t:
            self.paint.one((t, 'thatch')); a = np.asarray(Image.open(Path(t)/'thatch.png').convert('L')).astype(float); self.assertGreater(np.abs(np.diff(a, axis=1)).mean(), 2*np.abs(np.diff(a, axis=0)).mean())
