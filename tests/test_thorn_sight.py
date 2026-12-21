"""An exposed contact, an occluded one, and a sub-millimetre ambiguity."""
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review','tools'):
    sys.path.insert(0,str(ROOT/folder))

from duplicate_sight import probe
from wicker_trial import trilinear


class Sight(unittest.TestCase):
    def test_contact(self):
        face = np.array([[-1,-1,0],[1,-1,0],[0,1,0]],'f')
        mesh = np.stack([face,face])
        targets = mesh[:1]
        eye = {'eye':[0,0,1]}
        for z,expected in [(0.,True),(.0005,True),(.01,False)]:
            test = np.concatenate([mesh,targets+[0,0,z]])
            self.assertTrue((probe(test,eye,targets)==expected).all())

    def test_weave(self):
        field = np.array([[[.8,.4,.6,0,0,1]]],'f')
        levels = [field,field*[0,0,0,1,1,1]]
        rgb,n = trilinear(levels,np.ones((3,2)),np.array([0.,.25,1.]))
        np.testing.assert_allclose(rgb,[[.8,.4,.6],[.6,.3,.45],[0.,0.,0.]],atol=1e-6)
        np.testing.assert_allclose(n,[[0.,0.,1.]]*3)


if __name__=='__main__':
    unittest.main()
