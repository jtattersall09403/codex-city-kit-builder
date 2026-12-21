"""Test the physical window comparison without reading a prepared city."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for path in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/path))

from fabric import Fabric
from bay_master import constructions,samples,EYES


class WindowTrial(unittest.TestCase):
    def test_registrations(self):
        recipes=constructions()
        self.assertEqual(set(recipes),{'TmReedLight','TmImperialLight','TmDresLight'})
        for name,build in recipes.items():
            near=Fabric(name,0,profile='game')
            far=Fabric(name,1,profile='game')
            build(near)
            build(far)
            self.assertTrue(near.hulls)
            self.assertTrue(near.sockets)
            self.assertEqual(near.hulls,far.hulls)
            self.assertEqual(near.sockets,far.sockets)

    def test_common_only(self):
        # A missed pixel must affect overlap but cannot dilute colour error.
        a=np.array([[[255,0,0],[255,252,251],[10,10,10]]],dtype='u1')
        b=np.array([[[0,0,0],[0,0,0],[12,14,16]]],dtype='u1')
        q=samples(a,b,np.array([1,np.inf,2]),np.array([np.inf,1,2]))
        self.assertEqual(q['common'],1)
        self.assertEqual(q['overlap'],1/3)
        self.assertEqual(q['meanAbsolute'],4)
        with self.assertRaisesRegex(ValueError,'No shared'):
            samples(a,b,np.full(3,np.inf),np.ones(3))

    def test_eyes(self):
        for name,(eye,target,focal) in EYES.items():
            v=np.subtract(eye,target)
            facing=v[1]/np.linalg.norm(v)
            self.assertGreater(focal,0)
            if name=='front':
                self.assertLess(facing,-.99)
            elif name=='rear':
                self.assertGreater(facing,.90)
            else:
                self.assertTrue(-.4<facing<0)


if __name__=='__main__':
    unittest.main()
