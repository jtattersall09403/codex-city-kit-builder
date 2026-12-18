"""A woven hung mat must keep both sides in the same order on a twisted frame."""
from collections import Counter
import numpy as np
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'kits/blackwood'))
from fibre_stock import bound_panel

class Panel(unittest.TestCase):
    def test_warp(self):
        q=[(0,.1,0),(1,.15,.03),(1.02,.3,1),(0,.19,.95)]
        front,back,*edges=list(bound_panel(q))
        self.assertEqual(len(edges),4)
        np.testing.assert_allclose(back[[0,3,2,1]]-front,np.tile([0,.01,0],(4,1)))
        count=Counter((tuple(u),tuple(v)) for face in [front,back,*edges]
                      for u,v in zip(face,np.roll(face,-1,axis=0)))
        self.assertEqual(len(count),24)
        self.assertTrue(all(count[b,a]==n==1 for (a,b),n in count.items()))
        with self.assertRaises(ValueError):list(bound_panel(q[::-1]))
        with self.assertRaises(ValueError):list(bound_panel(q,axis=(0,0,0)))
