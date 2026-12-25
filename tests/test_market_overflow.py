"""Physical grade and scope guards for opt-in Thorn cistern overflow."""
import unittest
from math import pi
import numpy as np
import market_overflow as o
import cistern_court as cc

class TestOverflowPlan(unittest.TestCase):
    def test_measured_grade(self):
        for p in (o.Plan(),o.Plan(9.4,-10.6)):
            d,dirs,normals=o._align(p.route)
            self.assertAlmostEqual(d[-1],p.length)
            self.assertTrue(np.all(np.diff(d)>0))
            self.assertTrue(np.isfinite(normals).all())
            self.assertLess(p.end_invert,o.START_INVERT)
            self.assertGreater(p.end_invert,o.SUMP_OUT)
            self.assertGreater(o.SUMP_OUT,o.SUMP_FLOOR)
            self.assertLess(o.START_INVERT+o.PIPE_H+o.T,-.30)
            self.assertGreater(cc.Run().invert(p.station),p.end_invert)
            self.assertFalse(p.pit_hole.intersects(p.shaft_hole))
            self.assertGreater(float(dirs[-1]@p.forward),.6)
    def test_primary_reference(self):
        p=o.Plan()
        self.assertAlmostEqual(p.length,5.217727,places=5)
        self.assertAlmostEqual(p.end_invert,-.578266,places=5)
        self.assertAlmostEqual(cc.Run().invert(p.station)-p.end_invert,.538752,places=5)
        self.assertAlmostEqual(p.shaft_hole.area,o.SHAFT_IN*(o.SOUTH-o.BACK_IN))
    def test_non_cardinal_guard(self):
        with self.assertRaises(AssertionError):
            o.Plan(a=pi/7)

if __name__=='__main__':
    unittest.main()
