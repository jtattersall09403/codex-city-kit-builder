"""Independent checks on the emitted samples, approach profiles and release guard."""
from pathlib import Path
import tempfile
import unittest

import numpy as np
import shapely as sh

if __package__:
    from .relief import solve, GRID
else:
    from relief import solve, GRID


class Earthworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.field = solve()

    def test_aprons(self):
        f = self.field
        for l,r,d,u,h in [(-267,-223,-57,-13,720), (-77,-45,-60,-42,1344), (-70,-51,-110,-100,168)]:
            # Check every possible interpolation vertex surrounding these rectangles.
            i = (f.east > l-GRID) & (f.east < r+GRID)
            j = (f.north > d-GRID) & (f.north < u+GRID)
            self.assertTrue(i.any() and j.any())
            self.assertTrue((f.z[np.ix_(j,i)] == h).all())

    def test_approaches(self):
        f = self.field
        self.assertEqual(f.road[0], f.source['road346'][36])
        self.assertTrue(f.land.covers(sh.LineString(f.road).buffer(1.5)))
        for y in (-36.5, -35, -33.5):
            self.assertTrue(np.allclose(f(np.arange(-265,-224,.125), y),720/70))
        east = sh.LineString(f.road[f.road.index([-225,-35]):])
        self.assertGreater(east.length, 120)
        for side in [east, east.offset_curve(-1.5), east.offset_curve(1.5)]:
            s = np.arange(0,side.length,.125)
            z = f(*np.array([side.interpolate(i).coords[0] for i in s]).T)
            self.assertGreater(z.min(), 0)
            self.assertLess(np.abs(np.diff(z)).max()/.125, .20)

    def test_new_gate_preserves_toll_route(self):
        f = self.field
        west = [-162, -59.758620689655174]
        self.assertEqual(f.approach[0], [-225, -35])
        self.assertEqual(f.approach[-1], west)
        self.assertEqual(f.inner[0], west)
        self.assertEqual(f.inner[-1], [-108, -90])
        self.assertEqual(f.approach[:-1]+f.inner, f.road[f.road.index([-225,-35]):])
        east = sh.LineString([[-225,-35],[-220,-35],[-209,-46],[-176,-53],[-147,-67],[-108,-90]])
        self.assertLess(east.hausdorff_distance(sh.LineString(f.approach[:-1]+f.inner)), 1e-7)
        self.assertAlmostEqual(sh.LineString(f.approach).length, 69.836632, places=5)
        self.assertAlmostEqual(sh.LineString(f.inner).length, 61.933383, places=5)
        for points in (f.approach, f.inner):
            path = sh.LineString(points)
            for offset in (-2.9, -1.5, 0., 1.5, 2.9):
                side = path.offset_curve(offset) if offset else path
                s = np.linspace(0, side.length, int(np.ceil(side.length/.05))+1)
                z = f(*sh.get_coordinates(sh.line_interpolate_point(side, s)).T)
                self.assertGreater(z.min(), 0)
                self.assertLess(np.abs(np.diff(z)/np.diff(s)).max(), .20)
        self.assertAlmostEqual(float(f(*west)), 4.018, places=3)

    def test_field_hist(self):
        f = self.field
        centre = sh.Point(-181,-92)
        self.assertEqual(f.report['fieldHist']['xy'], centre.coords[0])
        self.assertGreater(centre.distance(f.land.boundary), 12)
        x,y = np.meshgrid(np.arange(-188,-173.99,.25), np.arange(-99,-84.99,.25))
        self.assertGreater(f(x,y).min(),0)
        self.assertGreater(centre.distance(sh.LineString(f.road)),7+1.5)

    def test_masonry_covers_native_triangles(self):
        f = self.field
        # Either diagonal. Upper bound the LAND over each tread by the
        # highest included lattice node, including the edges of neighbouring cells.
        for k in range(96):
            start = -98.5 + 9.4*(k//24) + .325*(k%24)
            end = start + (.325 if k%24 < 23 else 1.925)
            x = (f.east > -65.8-GRID) & (f.east < -56.2+GRID)
            y = (f.north > start-GRID) & (f.north < end+GRID)
            self.assertLessEqual(f.z[np.ix_(y,x)].max()/70,2.4+.175*(k+1)+1e-6)

    def test_water_and_roads(self):
        f = self.field
        x,y = np.meshgrid(f.east, f.north)
        pts = sh.points(x[f.change], y[f.change])
        self.assertTrue(sh.contains(f.land, pts).all())
        self.assertTrue((f.raw[f.change] > 0).all())
        self.assertTrue((f.z[f.change] > 0).all())
        self.assertFalse(sh.intersects(f.protected, pts).any())
        self.assertGreater(sh.distance(pts, sh.LineString(f.source['road335'])).min(),4)
        self.assertGreater(y[f.change].min(), -115)
        self.assertFalse((f.z%8).any())

    def test_trial_forbidden(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                self.field.write(Path(tmp)/'forbidden.npz')
            self.assertFalse(list(Path(tmp).iterdir()))


if __name__ == '__main__':
    unittest.main()
