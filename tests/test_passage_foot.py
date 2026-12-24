"""A wall bay in an open passage stands on the street, not over it."""
import sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for p in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):sys.path.insert(0,str(ROOT/p))
from fabric import Fabric
import returns
class Foot(unittest.TestCase):
 def feet(self,ends):
  rows=[];lib={};returns.wing(lambda *r:rows.append(r),ends,2,True,registry=lib)
  f=Fabric('Saddle');next(iter(lib.values()))(f);solid=[r for r in rows if r[0]=='bricksolid' and not r[3]]
  return solid,[np.array(h[:3]) for h in f.hulls if h[2]+h[5]/2<.02 and abs(h[5]-.47)<1e-6]
 def test_each_tight_bay_has_a_foot(self):
  # 1.65 m deep: a hand too shallow for an arch.
  solid,feet=self.feet([(0,0),(0,1.65),(6.4,0),(6.4,1.65)]);self.assertTrue(solid);self.assertEqual(len(feet),len(solid))
  for r,h in zip(solid,feet):self.assertLess(np.hypot(h[0]-r[1],h[1]-r[2]),.2);self.assertLess(h[2],-.2)
 def test_open_arches_get_none(self):
  solid,feet=self.feet([(0,0),(0,7),(6.4,0),(6.4,7)]);self.assertEqual((solid,feet),([],[]))
if __name__=='__main__':unittest.main()
