"""No scene bake. Run with Gideon's src/ and its normal dependencies on PYTHONPATH."""
import json,unittest,math
import numpy as np
import sys
from pathlib import Path
for part in ("kits/core","kits/blackwood","kits/materials","cities/gideon"):
 sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric,frame
from arcades import bridge,install,section,layout
class Joins(unittest.TestCase):
 def test_repeatable(self):
  homes=[dict(name='A',bays=[3,2],yaw=0.,centre=[.0,.0,2.959]),dict(name='B',bays=[3,2],yaw=0.,centre=[.6,10.4,2.959])]
  spec=dict(name='Flour court',origin=['A',2,1],target=['B',0,1],profile='tile')
  lib={}
  args=[lib,lambda *a:lambda k:None,homes,[spec]]
  one=install(*args)
  for q in homes:
   q['centre']=(np.array([15.,-6.,0.])+frame(.837)@q['centre']).tolist()
   q['yaw']+=.837
  two=install(*args)
  self.assertEqual(one[0][0],two[0][0])
  self.assertEqual(len(lib),1)
  self.assertAlmostEqual(two[0][-1]-one[0][-1],.837)
 def test_interfaces(self):
  for profile,seq in [('arch',[[[0.,0.]],[[3.6,0.]]]),('fall',[[[0,0],[0,2.7]],[[4.1,.2],[4.7,2.8]]]),('tile',[[[0,0],[0,2.7]],[[3.4,0],[3.7,2.7]],[[6.8,.45],[6.9,3.2]]])]:
   lib={};parts=[]
   key=bridge(parts.append,seq,profile,lib)
   self.assertEqual(parts,[key])
   close,far=Fabric(key),Fabric(key,1)
   for f in (close,far):lib[key](f)
   self.assertTrue(np.allclose(close.hulls,far.hulls))
   self.assertTrue(all(np.isfinite(v[0]).all() for group in close.faces.values() for v in group))
   n=2 if profile=='arch' else 8 if profile=='tile' else 4
   self.assertEqual(sum(s[0]=='springer' for s in close.sockets),n)
 def test_reject(self):
  for seq in [[],[[[0,0],[0,2.7]],[[1,0],[1,2.7]]],[[[0,0],[0,2.7]],[[4,2.7],[4,0]]],[[[0,0],[0,2.7]],[[9,0],[9,2.7]]]]:
   with self.assertRaises(ValueError):bridge(lambda k:None,seq,registry={})
if __name__=='__main__':unittest.main()
