"""Stable seam, landing and fitting tests. No baked district required."""
from pathlib import Path
import unittest
import numpy as np
import sys
ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon', 'targets/skyrim-argonia'):
    sys.path.insert(0, str(ROOT/path))
from fabric import Fabric
import tidal,port

def build(key,level=0,freeboard=None):
 lib={}
 port.register_parts(lib)
 f=Fabric(key,level)
 if freeboard is None:lib[key](f)
 else:lib[key](f,freeboard=freeboard)
 return f

class HarbourStock(unittest.TestCase):
 def test_bearing_plane_and_sills(self):
  for level in (0,1):
   f=build('Bank',level)
   self.assertEqual(len(f.hulls),2)
   np.testing.assert_allclose(f.hulls[1][:6],[0,0,-.09,4.801,6.8,.18])
   for x in (-1.933,1.933):
    # The face accepts the existing eye staple at the edge of each pier.
    face=np.vstack([v for v,q,s in f.faces['splash']])
    self.assertLess(np.abs(face[abs(face[:,0]-x)<.39,1]+3.7215).min(),1e-6)
   if not level:self.assertGreater(len(f.faces['wet']),100)
 def test_crane_housing(self):
  f=build('Bank')
  v=np.vstack([p for faces in f.faces.values() for p,_,_ in faces])
  foot=v[(abs(v[:,0])<=.9)&(abs(v[:,1]+2.117)<.842)]
  self.assertLess(foot[:,2].max(),.012)
  self.assertGreater(foot[:,2].max(),-.005)
 def test_ten_tread_centres(self):
  for level in (0,1):
   deck=build('Landing',level)
   treads=np.asarray([r for r in deck.hulls if r[3]>2])
   self.assertEqual(treads.shape,(10,15))
   np.testing.assert_allclose(treads[:,1],(np.arange(10)-4.5)*.368)
   np.testing.assert_allclose(treads[:,2]+treads[:,5]/2,.1625+np.arange(10)*.16)
   self.assertLess(abs(-5.232+treads[-1,1]+.186+3.4),.012)
   self.assertLess(abs(-5.232+treads[0,1]-.186+7.072),.012)
 def test_repeat_span_and_immersed_stock(self):
  for level in (0,1):
   f=build('Walk',level)
   np.testing.assert_allclose(f.hulls[0][:6],[0,0,-.101,3.201,4.001,.202])
   self.assertEqual(len(f.hulls),1)
  p=build('Walk',0,.89)
  q=build('Walk',0,1.12)
  np.testing.assert_allclose(p.hulls,q.hulls)
  def sample(f):return np.vstack([v for v,_,_ in f.faces['wet']])
  np.testing.assert_allclose(sample(p)-sample(q),np.tile([0,0,.23],(len(sample(p)),1)),atol=1e-8)
if __name__=='__main__':unittest.main()
