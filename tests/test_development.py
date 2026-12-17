"""Continuous UVs through bends, mouldings and irregular cuts."""
from math import tau
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','targets/skyrim-se'):
    sys.path.insert(0,str(ROOT/folder))
from development import sheet
from fabric import Fabric
from uvpack import area2, pack_uv


def shaft(n=48):
    angles=tau*np.arange(n)/n
    z=.86+.13*np.cos(angles)+.065*np.sin(7*angles)
    return [np.stack((r*np.cos(angles),r*np.sin(angles),z*t),axis=1)
            for t,r in [(0,.41),(.58,.39),(.83,.383),(1,.36)]]


def splits(rows):
    distinct=np.unique(rows[:,[0,1,2,6,7]],axis=0)
    _,counts=np.unique(distinct[:,:3],axis=0,return_counts=True)
    return (counts>1).sum()


def mesh(material,rings,level=0,wrap=None):
    # Datum skips displacement and profiling for direct UV measurements.
    f=Fabric('Datum',level)
    with f.at(2,-1,.5,a=.77):
        f.loft(material,rings,(.125,.375),cap=False,wrap=wrap)
    return f.pack({material:[2.]})[material]


class Development(unittest.TestCase):
    def assert_packable(self,rows):
        self.assertTrue(np.isfinite(rows).all())
        uv=rows[:,6:].reshape(-1,3,2).copy()
        self.assertTrue((area2(uv)>0).all())
        uv[:,:,1]=1.-uv[:,:,1]
        self.assertGreater(pack_uv(uv,'Stock'),0)
        self.assertTrue((area2(uv.astype('f2'))<0).all())

    def test_cut_shaft_one_seam_all_families(self):
        rings=shaft()
        for m in ('ivory','iron','clay','rush','glaze'):
            for level in (0,1):
                with self.subTest(m=m,level=level):
                    before=mesh(m,rings,level,False)
                    after=mesh(m,rings,level)
                    np.testing.assert_array_equal(before[:,:6],after[:,:6])
                    self.assertGreater(splits(before),100)
                    self.assertEqual(splits(after),len(rings))
                    self.assertGreater(np.ptp(after[:,6])*2,2.3)
                    self.assert_packable(after)

    def test_bent_rail_uv_shear(self):
        t=tau*np.arange(12)/12
        rings=[]
        for angle in np.linspace(0,tau,37):
            r=.16+.021*np.cos(t)
            rings.append(np.stack((r*np.sin(angle),-.021*np.sin(t),r*np.cos(angle)),1))
        uv=sheet(rings)
        # Compare the closing station with the shear from naively accumulating
        # arclength on each rail. This hoop should remove over 99% of that drift.
        uncorrected=np.linalg.norm(np.diff(rings,axis=0),axis=2).sum(axis=0)
        self.assertLess(np.ptp(uv[-1,:,2,1]),.01*np.ptp(uncorrected))
        self.assert_packable(mesh('iron',rings))

    def test_sharp_cone_and_moulded_profile(self):
        for m in ('iron','ivory'):
            for lod in (0,1):
                f=Fabric('Datum',lod)
                f.turn(m,1.,-2.,[(0,.27),(.17,.29),(.195,.29),(.206,.24),
                                  (.256,.24),(.31,.23),(.45,0)],24)
                rows=f.pack({m:[2.]})[m]
                self.assert_packable(rows)
                self.assertLess(splits(rows),len(np.unique(rows[:,:3],axis=0))*.6)

    def test_box_and_paint_projections_are_preserved(self):
        rings=shaft()
        for m in ('signpaint','brocade'):
            np.testing.assert_array_equal(mesh(m,rings),mesh(m,rings,wrap=False))
        square=[row[::12] for row in rings]
        np.testing.assert_array_equal(mesh('brick',square),mesh('brick',square,wrap=False))
        self.assertEqual(splits(mesh('ivory',square,wrap=True)),len(square))

    def test_reject_bad_ring_dimensions(self):
        for p in (np.zeros((3,4)),np.zeros((1,5,3)),np.full((2,5,3),np.nan)):
            with self.assertRaises(ValueError):
                sheet(p)


if __name__=='__main__':
    unittest.main()
