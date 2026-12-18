"""Check untagged beams and deck planks after game packing and a late fit."""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
from uvpack import pack_uv


class TestTimberProfiles(unittest.TestCase):
    def stock(self,width,depth,material,axis,yaw,length,*,exposed=False):
        dimensions=np.roll([length,width,depth],axis)
        f=Fabric('Joist',profile='game')
        with f.at(1.23,-2.19,.7,a=yaw):
            f.box(material,0,0,0,*dimensions,.005 if depth<.07 else .008,
                  hit=True,exposed=exposed)
        self.assertEqual(len(f.hulls),1)
        # The normal guide must follow late defence and gallery fitting.
        for rows in f.faces.values():
            for p,uv,phase in rows:p[:,2]+=2.25
        scale=1.93 if material=='drift' else .91
        mesh=f.pack({material:[scale],'endgrain':[.368]})
        xyz=np.concatenate([v[:,:3] for v in mesh.values()]).reshape(-1,3,3)
        a,b=map(tuple,xyz.reshape(-1,3)),map(tuple,np.roll(xyz,1,axis=1).reshape(-1,3))
        edges=sorted(zip(a,b))
        self.assertEqual(edges,sorted((v,u)for u,v in edges))
        # Test only lateral strips, excluding real cross cuts and mitres.
        source=mesh[material].reshape(-1,3,8)
        lateral=np.linalg.norm(source[:,:,:3]-np.roll(source[:,:,:3],1,axis=1),axis=2).max(1)>.37
        sides=source[lateral]
        points=sides[:,:,:3].astype(float)
        uv=sides[:,:,6:].copy()
        uv[:,:,1]=1-uv[:,:,1]
        pack_uv(uv,'Joist')
        encoded=uv.astype('f2').astype(float)*scale
        # Compare the singular values in actual metres, including uniform scale error.
        metric=np.linalg.solve(np.diff(encoded,axis=1),np.diff(points,axis=1))
        ratio=np.linalg.svd(metric,compute_uv=False)
        self.assertLess(max(ratio.max(),1/ratio.min()),1/.65)
        normals=sides[:,:,3:6]
        np.testing.assert_allclose(np.linalg.norm(normals,axis=2),1,atol=1.e-5)
        face=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
        face/=np.linalg.norm(face,axis=1,keepdims=True)
        self.assertGreater(np.min(np.sum(face[:,None,:]*normals,axis=2)),.6699)
        previous={}
        for p,n in zip(points.reshape(-1,3),normals.reshape(-1,3)):
            np.testing.assert_allclose(previous.setdefault(tuple(p),n),n,atol=1.e-5)
        return len(sides)

    def test_plain_stock_keeps_the_two_spans(self):
        for material,w,d,L in [('oak',.155,.12,16.),('oak',.093,.117,12.8),
                               ('drift',.181,.10,15.9),('oak',.139,.176,3.24)]:
            for axis in range(3):
                with self.subTest(material=material,width=w,axis=axis):
                    self.assertEqual(self.stock(w,d,material,axis,.428+axis,L),32)

    def test_single_plank_both_sloping_lips(self):
        for width,L in [(.22612,7.781),(.222125,5.934)]:
            for axis in range(3):
                with self.subTest(width=width,axis=axis):
                    self.assertEqual(self.stock(width,.062,'cedar',axis,.774+axis,L),40)

    def test_gallery_grain_follows_the_shoulder(self):
        from carpenter import stock
        # A low fillet, two travelling shoulders, and a crowned grip.
        side=[(.055,.956),(.067,.972),(.052,.995),(.076,1.009),
              (.081,1.036),(.052,1.068),(.029,1.073)]
        profile=side+[(-y,z) for y,z in reversed(side)]
        for style in ('source','game'):
            f=Fabric('GalleryBay',profile=style)
            stock(f,'oak',1.594,profile)
            a=f.pack({'oak':[.91]})['oak']
            uv=a[:,6:].copy().reshape(-1,3,2)
            uv[:,:,1]=1-uv[:,:,1]
            self.assertGreater(pack_uv(uv,'Rail'),0)
            # A single opening for the wrap belongs below the guard.
            locations={}
            for p,t in zip(a[:,:3],uv.astype('f2').reshape(-1,2)):
                locations.setdefault(tuple(p),[]).append(t)
            def jump(samples):
                delta=np.asarray(samples,dtype='d')-samples[0]
                # Ignore whole repeats introduced by the SSE encoder.
                return np.max(np.abs(delta-np.rint(delta)))>.001
            cuts=np.array([p for p,v in locations.items() if jump(v)])
            self.assertGreaterEqual(len(cuts),3)
            self.assertTrue(np.all(cuts[:,1]<-.046))
            self.assertTrue(np.all(cuts[:,2]<.966))

    def test_thin_exposed_joist(self):
        L=16.
        count=self.stock(.155,.12,'oak',1,1.28,L,exposed=True)
        self.assertEqual(count,16*math.ceil((L-2*.64*.008)/.91))


if __name__=='__main__':
    unittest.main()
