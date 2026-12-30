"""Choosing which lamps cast a light: under the limit, never too near, and evenly spread."""
import sys,unittest
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'tools'))
import lamps
class Lamps(unittest.TestCase):
    def test_spread(self):
        P=[(x*6.,y*20.,3.) for x in range(12) for y in range(6)];on=lamps.spread(P,20);Q=np.array(P)[on]
        d=np.linalg.norm(Q[:,None]-Q[None],axis=2)+1e9*np.eye(len(Q));self.assertEqual(on.sum(),20);self.assertGreaterEqual(d.min(),8.4)
    def test_far_apart_places_do_not_share_a_limit(self):
        P=[(x*10.,0,0) for x in range(10)]+[(5000+x*10.,0,0) for x in range(10)];self.assertTrue(lamps.spread(P,10).all())
if __name__=='__main__':unittest.main()
