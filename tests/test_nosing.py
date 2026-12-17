"""Projection and winding checks with a small synthetic chart."""
import unittest,sys
from pathlib import Path
import numpy as np
for d in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/d))
import nosing,uvpack,trim_bake as tb,finish
class Tread(unittest.TestCase):
    def test_coverage(self):
        for j in range(2):
            for lod in (0,1):
                v=nosing.tread(j,lod).reshape(-1,3,8)
                self.assertLessEqual(len(v),16 if lod else 320)
                np.testing.assert_allclose(np.linalg.norm(v[:,:,3:6],axis=2),1,atol=.00001)
                e=v[:,1:,:3]-v[:,:1,:3]
                normal=np.cross(e[:,0],e[:,1])
                self.assertTrue(((normal[:,None]*v[:,:,3:6]).sum(-1)>0).all())
                uv=v[:,:,6:].copy()
                self.assertTrue((uvpack.area2(uv)>0).all())
                self.assertGreater(uvpack.pack_uv(uv,'trim'),0)
                # Both charts land at the same x=0 border including any mid-stone recess.
                border=v[np.isclose(v[:,:,0],0)]
                self.assertEqual(len(np.unique(border[:,:3],axis=0)),5 if lod else 9)
    def test_transfer(self):
        a=np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],[0,1,0,0,0,1,0,1]],'f')
        c=np.ones((2,2,3),'f')
        maps={'oak':(c*110,c*[127,185,244],c[:,:,:1]*127,finish.profiles['oak'])}
        for sign in (1,-1):
            a[2,-1]=sign
            model=tb.Model({'oak':a},maps)
            good,p=tb.project(model,np.array([[.25,.25,0],[.75,.75,0]]),np.tile(np.eye(3),(2,1,1)))
            self.assertEqual(good.tolist(),[True,False])
            self.assertGreater(sign*p[0,4],.35)
            self.assertAlmostEqual(p[0,6],127/255,places=5)
            sheet=tb.dilate(p.reshape(1,2,7),good.reshape(1,2),2)
            np.testing.assert_equal(sheet[4,5],p[0])
