"""Contact, face winding, metre register and budget for blind-arch backing."""
import unittest
from unittest.mock import patch
import sys,os
from pathlib import Path
for name in ('kits/core','kits/blackwood','cities/gideon','kits/materials'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import numpy as np
from fabric import Fabric
from curtain_panel import infill
from uvpack import pack_uv

class TestBacking(unittest.TestCase):
    @patch.dict(os.environ,{'KEEP_BURIED':'1'})
    def test_panel(self):
        from build import fit_defences
        for width,depth,h,opening,spring,lift in [(6.4,1.74,7.32,2.34,3.26,2.18),
                                                (5.8,1.6,6.8,2.,3.,0.)]:
            f=Fabric('Curtain',profile='game')
            infill(f,width,depth,-4.,h,.18,opening,spring,lift=lift)
            if lift:fit_defences('Curtain',f)
            self.assertEqual(len(f.hulls),1)
            np.testing.assert_allclose(f.hulls[0][:6],[0.,.18,.5*(h-4+lift),width,depth,h+4+lift])
            v=f.pack({'oldstone':[4.,37,3.53]})['oldstone'].reshape(-1,3,8)
            self.assertLess(len(v),1044)
            p=v[:,:,:3].astype(float)
            _,i=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
            i=i.reshape(-1,3)
            edges=np.stack([i,np.roll(i,-1,axis=1)],axis=2).reshape(-1,2)
            self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
            self.assertTrue((np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all())
            for y in (.18+depth*.5,.18-depth*.5):
                near=(abs(p[:,:,1]-y).max(1)<.025)&(abs(p[:,:,0]).max(1)<opening+.12)
                self.assertGreater(int(near.sum()),120)
                self.assertGreater(np.ptp(p[near,:,1]),.006)
                self.assertLess(np.ptp(p[near,:,2],axis=1).max(),.355)
                # UV charts are pre-warp. Check the sign and scale of
                # each face after relief, including the fitted arch lift.
                U=v[near,:,6]*4
                V=v[near,:,7]*4
                phase=(-4.+.0061)*lift/(h+4.-.0122)
                self.assertLess(np.max(abs(U-np.sign(.18-y)*p[near,:,0])),.01)
                self.assertLess(np.max(abs(V-p[near,:,2]-phase)),.01)
            uv=v[:,:,6:].copy()
            uv[:,:,1]=1-uv[:,:,1]
            pack_uv(uv,'Curtain')
            uv=uv.astype('f2').astype(float)*4
            for scale in (.8222,1.,1.2074):
                d=(p[:,1:]-p[:,:1])*[scale,1,1]
                R=np.linalg.qr(d.transpose(0,2,1),mode='r').transpose(0,2,1)
                scales=np.linalg.svd(np.linalg.solve(R,uv[:,1:]-uv[:,:1]),compute_uv=False)
                self.assertGreater(scales.min(),.65)
                self.assertLess(scales.max(),1/.65)
    def test_fallback(self):
        for lod,profile in ((1,'game'),(0,'source')):
            f=Fabric('Curtain',lod,profile=profile)
            g=Fabric('Curtain',lod,profile=profile)
            infill(f,6.4,1.74,-4.,7.32,.18,2.34,3.26,lift=2.18)
            g.box('oldstone',0,.18,1.66,6.4,1.74,11.32,hit=True)
            self.assertEqual(g.hulls,f.hulls)
            for a,b in zip(f.faces['oldstone'],g.faces['oldstone'],strict=True):
                for i,j in zip(a,b):
                    np.testing.assert_array_equal(i,j)
if __name__=='__main__':unittest.main()
