"""Bound free weft shares an upright. Captive and distant stock do not change."""
import unittest
from unittest.mock import patch
from pathlib import Path
import sys
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review'):
 sys.path.append(str(ROOT/sub))
import reedrooms
from fabric import Fabric
import solids

class BoundEnds(unittest.TestCase):
 def test_inside_and_closed(self):
  # Test both actual layer depths and the most distant end of the widest weft.
  for profile in ('game','source'):
   for yaw in (0.,1.121,np.pi/2):
    with self.subTest(profile=profile,yaw=yaw):
     f=Fabric('Outshut2',profile=profile)
     before=f.r.getstate()
     with f.at(2.29,.113,.9,yaw):
      reedrooms._selvedge(f,3.4)
     self.assertEqual(f.r.getstate(),before)
     self.assertFalse(f.hulls or f.sockets)
     raw=f.pack({'cord':[.86],'madder':[.88]})
     self.assertEqual(set(raw),{'cord','madder'})
     self.assertTrue(all(np.isfinite(m).all()for m in raw.values()))
     all_tri=np.concatenate(list(raw.values())).reshape(-1,3,8)[:,:,:3].copy()
     if profile=='game':self.assertLessEqual(len(all_tri),312)
     vids=np.unique(all_tri.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3)
     edges=Counter(zip(vids.ravel(),np.roll(vids,1,axis=1).ravel()))
     self.assertTrue(all(n==edges[b,a]==1 for (a,b),n in edges.items()))
     if profile=='game':
      g=Fabric('Outshut2',profile=profile)
      with g.at(2.29,.113,.9,yaw):
       for y,z,d in ((.017,.869,.037),(.021,1.989,.037),(.063,.183,.032),(.063,.803,.032)):
        reedrooms.stick(g,(-1.686,y,z),(1.686,y,z),d,'cord',caps=True)
      cuts=g.pack({'cord':[.86]})['cord'].reshape(-1,3,8)[:,:,:3].copy()
      ends=cuts[np.ptp(cuts@np.array([np.cos(yaw),np.sin(yaw),0]),axis=1)<.005]
      self.assertEqual(len(ends),8)
      mask,_=solids.cover(np.concatenate((all_tri,ends)))
      self.assertTrue((mask[-8:]>=0).all())
 def test_scope(self):
  for lod in (0,1):
   for active in (True,False):
    f=Fabric('Outshut2',lod,profile='game')
    with patch.object(reedrooms,'_selvedge',wraps=reedrooms._selvedge)as hem:
     reedrooms.panel(f,3.4,3.,'madder',free_ends=active)
    self.assertEqual(hem.call_count,int(active and not lod))

if __name__=='__main__':unittest.main()
