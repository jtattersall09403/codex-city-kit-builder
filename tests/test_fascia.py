"""Exposed game timber follows each dressed bevel across all of its stations."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
import math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','targets/skyrim-se'):
    sys.path.append(str(ROOT/path))
from fabric import Fabric
import roofing
from uvpack import pack_uv


def beam(length, *, exposed=True, yaw=0., profile='game', lod=0):
    f=Fabric('DressedRun',lod,profile=profile)
    with f.at(-3.3,.4,.2,a=yaw):
        f.beam('oak',(-length/2,0,0),(length/2,0,0),.22,.18,.016,True,exposed=exposed)
    return f


class TestFascia(unittest.TestCase):
    def test_hip_selects_fascia(self):
        f=Fabric('Hip8x3',profile='game')
        with patch.object(roofing,'sheet'), patch.object(roofing,'seam'):
            roofing.hip(f,26.64,10.64,0.,4.38,17.22)
        self.assertEqual(set(f._planed_sides),{'oak'})
        self.assertEqual(len(f._planed_sides['oak']),8*2*(30+12))
        # Each of the four faces carries a person who steps onto it, in three boxes.
        self.assertEqual(len(f.hulls),12)

    def test_same_contract(self):
        for profile,lod,length in [('game',0,26.64),('source',0,26.64),
                                   ('game',1,26.64),('game',0,3.2)]:
            a=beam(length,exposed=False,profile=profile,lod=lod)
            b=beam(length,profile=profile,lod=lod)
            self.assertEqual(a.hulls,b.hulls)
            self.assertEqual(a.sockets,b.sockets)
            self.assertEqual(a.r.getstate(),b.r.getstate())
            for m in a.faces:
                if not lod and profile=='game' and length>3.2 and m=='oak':continue
                self.assertEqual(len(a.faces[m]),len(b.faces[m]))
                for u,v in zip(a.faces[m],b.faces[m]):
                    for i in range(3): np.testing.assert_array_equal(u[i],v[i])

    def test_fascia_profile(self):
        for i,L in enumerate((4.24,6.23,7.44,10.64,17.04,26.64,36.24)):
            with self.subTest(L=L):
                f=beam(L,yaw=i*1.17)
                # A fitting step may shift vertices after the stock was cut.
                for faces in f.faces.values():
                    for p,q,s in faces:p[:,2]+=2.25
                mesh=f.pack({'oak':[.91],'endgrain':[.368]})
                v=mesh['oak'].reshape(-1,3,8)
                self.assertLessEqual(len(v),16*math.ceil(L/.91)+24)
                # Every cut edge in the finished solid has one opposite.
                all_xyz=np.concatenate([x[:,:3] for x in mesh.values()]).reshape(-1,3,3)
                a,b=all_xyz.reshape(-1,3),np.roll(all_xyz,1,axis=1).reshape(-1,3)
                self.assertEqual(sorted(zip(map(tuple,a),map(tuple,b))),
                                 sorted(zip(map(tuple,b),map(tuple,a))))
                p=v[:,:,:3].astype(float)
                length=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2)
                self.assertLess(length.max(),1.18)
                uv=v[:,:,6:].copy()
                uv[:,:,1]=1-uv[:,:,1]
                pack_uv(uv,f.key)
                lateral=length.max(1)>.28
                s=np.linalg.svd(np.linalg.solve(np.diff(uv.astype('f2').astype(float),axis=1),
                                               np.diff(p,axis=1)),compute_uv=False)
                self.assertLess(np.max((s[:,0]/s[:,1])[lateral]),1.35)
                # Check both normal continuity and registered seam widths.
                seen={}
                joins=0
                for row,half in zip(v[lateral],uv[lateral].astype("f2").astype(float)):
                    for j in range(3):
                        left,right=row[j-1],row[j]
                        key=tuple(left[:3]),tuple(right[:3])
                        old=seen.get(key[::-1])
                        if old is not None:
                            for u,w in zip((left,right),old[0][::-1]):
                                self.assertGreater(u[3:6]@w[3:6],.99999)
                                if abs(left[7]-right[7])<1.e-5:
                                    np.testing.assert_array_equal(u[6:],w[6:])
                                    joins+=1
                            if abs(left[7]-right[7])<1.e-5:
                                delta=old[1]-half[[j,j-1]]
                                # At most one texel of the 2048 side map after SSE packing.
                                self.assertLess(np.max(abs(delta-np.rint(delta))),1/2048)
                        seen[key]=((left,right),half[[j-1,j]])
                self.assertGreater(joins,32)


if __name__=='__main__':
    unittest.main()
