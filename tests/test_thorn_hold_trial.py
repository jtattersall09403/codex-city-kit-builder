"""Fitted cargo collision follows both taper and rise, without altering mesh stock."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/blackwood',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))
import hold
from fabric import Fabric
from hold_trial import errors


class HoldSides(unittest.TestCase):
    def test_twisted_taper(self):
        def width(x,h):
            return 1.4+.3*x+.2*h-.03*x*h
        for side in (-1,1):
            f=Fabric('Sample',0)
            hold._side_hit(f,width,0,1,.7,1.1,side)
            h=np.asarray(f.hulls[0])
            axes=h[6:].reshape(3,3)
            np.testing.assert_allclose(axes.T@axes,np.eye(3),atol=1e-9)
            self.assertAlmostEqual(np.linalg.det(axes),1)
            for x in np.linspace(0,1,11):
                for z in np.linspace(.7,1.1,7):
                    q=(np.array([x,side*width(x,z),z])-h[:3])@axes
                    self.assertTrue(np.all(abs(q)<h[3:6]/2))
                    self.assertLess(abs(q[1]),.05)

    def test_signed_error(self):
        row=errors(np.array([1.,2.,3.]),np.array([.8,2.04,3.2]))
        self.assertEqual((row['solidAhead100'],row['visualAhead100']),(1,1))
        with self.assertRaises(ValueError):
            errors(np.array([np.inf]),np.ones(1))

    def test_opt_in(self):
        specs=json.loads((ROOT/'cities/thorn/holds.json').read_text())
        for spec in specs.values():
            if spec['door']!='Hatch':
                continue
            prior,new=[Fabric(spec['shell'],0) for _ in range(2)]
            hold.cargo(prior,dict(spec,fittedSides=False))
            hold.cargo(new,spec)
            self.assertEqual(new.sockets,prior.sockets)
            self.assertGreater(len(new.hulls),len(prior.hulls))
            self.assertLessEqual(len(new.hulls),400)
            self.assertEqual(prior.faces.keys(),new.faces.keys())
            for m in new.faces:
                for a,b in zip(prior.faces[m],new.faces[m],strict=True):
                    self.assertTrue(np.array_equal(a[0],b[0]))


if __name__=='__main__':
    unittest.main()
