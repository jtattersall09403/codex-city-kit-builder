"""Regression checks on both the shared crossing and Thorn's laid deck."""
from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','cities/thorn','review'):
    sys.path.insert(0,str(ROOT/folder))

from fabric import Fabric
from grainwall import crossing
from paving import causeway


def bed(cut,laid=True):
    f=Fabric('Causeway',cut,profile='game')
    if laid:
        lib={}
        crossing(lib,lambda *args:None,0,8,0)
        lib['Causeway'](f)
    else:
        causeway(f)
    return f


def tops(f):
    for mat in ('basalt','patina'):
        for xyz,_,shift in f.faces[mat]:
            centre=xyz.mean(0)
            if abs(centre[0])<2.43 and centre[2]>-.035 and np.ptp(xyz[:,2])<1e-8:
                yield mat,tuple(np.round(centre,7)),tuple(shift)


def bars(f):
    return sum(np.ptp(t[:,2])<1e-8 and t[0,2]>0 for t,_,_ in f.faces['iron'])


class Crossing(unittest.TestCase):
    def test_worn_stones_are_registered(self):
        near,far=bed(0),bed(1)
        stones=list(tops(near))
        self.assertEqual(Counter(t[0] for t in stones),{'basalt':65,'patina':15})
        self.assertCountEqual(stones,tops(far))
        self.assertNotIn('damp',far.faces)
        self.assertEqual([bars(f) for f in (near,far)],[18,18])
        self.assertLessEqual(sum(len(t)-2 for rows in far.faces.values() for t,_,_ in rows),1500)

    def test_old_bed_is_still_available(self):
        near,far=bed(0,False),bed(1,False)
        self.assertEqual(len(near.hulls),11)
        self.assertIn('damp',far.faces)
        self.assertEqual(bars(far),10)
        self.assertCountEqual(tops(near),tops(bed(0)))

    def test_rail_collision_reaches_every_joint(self):
        old=bed(0,False)
        new=bed(0)
        self.assertEqual(len(new.hulls),3)
        np.testing.assert_allclose(new.hulls[0],old.hulls[0])
        for h,s in zip(new.hulls[1:],(-1,1)):
            np.testing.assert_allclose(h[:6],[s*2.99,0,.024,.39,4,.378])
            for r in old.hulls[1:]:
                self.assertAlmostEqual(h[2]+h[5]/2,r[2]+r[5]/2)


if __name__=='__main__':
    unittest.main()
