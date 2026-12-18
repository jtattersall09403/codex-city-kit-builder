"""Joined game boards keep the fibres registered over both sides of each groove."""
import sys
from pathlib import Path
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
from uvpack import area2,pack_uv


class JointChart(unittest.TestCase):
    def test_registered_bevels(self):
        for m,width,t,L in [('oak',.359,.101,3.405),('oak',.399,.094,3.216),
                            ('oak',.364,.051,3.226),('cedar',.438,.094,2.668),
                            ('oak',.581,.151,3.2),('drift',.724,.124,2.98)]:
            for axis in range(3):
                with self.subTest(m=m,width=width,axis=axis):
                    f=Fabric('JointedBoard',profile='game')
                    with f.at(.314,-.263,1.19,a=.314+axis):
                        f.box(m,0,0,0,*np.roll([L,width,t],axis),.008,True)
                    self.assertEqual(len(f.hulls),1)
                    self.assertNotIn(m,getattr(f,'_planed_sides',{}))
                    cuts=set()
                    narrow=0
                    for p,uv,shift in f.faces[m]:
                        cuts.add(shift)
                        for j in range(len(p)):
                            if abs(uv[j,1]-uv[j-1,1])>1.e-8:continue
                            length=np.linalg.norm(p[j]-p[j-1])
                            if length>.025:continue
                            # On both lips, U equals the actual transverse slope.
                            self.assertAlmostEqual(length,abs(uv[j,0]-uv[j-1,0]),places=7)
                            narrow+=1
                    self.assertGreaterEqual(len(cuts),3)
                    self.assertGreaterEqual(narrow,8*len(cuts))
                    scale=1.93 if m=='drift' else .91
                    mesh=f.pack({m:[scale],'endgrain':[.368]})
                    v=mesh[m].reshape(-1,3,8)
                    uv=v[:,:,6:].copy()
                    uv[:,:,1]=1-uv[:,:,1]
                    hand=area2(uv)
                    pack_uv(uv,'JointedBoard')
                    self.assertTrue((area2(uv.astype('f2'))*hand>0).all())
                    self.assertTrue(np.isfinite(v).all())
                    xyz=np.concatenate([a[:,:3]for a in mesh.values()]).reshape(-1,3,3)
                    a,b=xyz.reshape(-1,3),np.roll(xyz,1,axis=1).reshape(-1,3)
                    self.assertEqual(sorted(zip(map(tuple,a),map(tuple,b))),
                                     sorted(zip(map(tuple,b),map(tuple,a))))
