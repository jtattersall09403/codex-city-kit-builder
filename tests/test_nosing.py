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

    def test_rear_landing(self):
        # The highest rear station can stand 2.4 mm above nominal grade.
        # Bridge the 22.6 mm hinge bed at every X, including broken joints.
        for phase in (0,1):
            for lod in (0,1):
                v=nosing.tread(phase,lod)
                rear=v[np.isclose(v[:,1],.183)]
                xs=np.unique(rear[:,0])
                self.assertEqual(list(xs[[0,-1]]),list(np.float32([-2.415,2.415])))
                for x in xs:
                    col=rear[rear[:,0]==x]
                    top=col[col[:,5]>.96]
                    face=col[col[:,4]>.99]
                    self.assertTrue(len(top)>0 and len(face)>0)
                    self.assertEqual(top[:,2].max(),face[:,2].max())
                    self.assertLess(face[:,2].min(),-.029)
                if lod:
                    crest=v[np.isclose(v[:,1],v[:,1].min())]
                    self.assertLessEqual(crest[:,1].min(),-.204)
                    self.assertAlmostEqual(crest[:,2].max(),0.,places=6)

    def test_cage_retry(self):
        # A deep mortar bed gets its own colour. A true gap remains
        # marked for bounded dilation. Near texels keep their first hit.
        floor=np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],[0,1,0,0,0,1,0,1]],'f')
        bed=floor.copy()
        bed[:,0]+=1
        bed[:,2]-=.092
        c=np.ones((2,2,3),'f')
        maps={'oak':(c*110,c*[127,127,255],c[:,:,:1]*127,finish.profiles['oak'])}
        model=tb.Model({'oak':np.vstack([floor,bed])},maps)
        p=np.array([[.25,.25,0],[1.25,.25,0],[2.25,.25,0]])
        frame=np.tile(np.eye(3),(3,1,1))
        primary,pix=tb.project(model,p,frame,.009)
        mask,values,count=nosing.transfer(model,p,frame)
        self.assertEqual(count,2)
        self.assertEqual(mask.tolist(),[True,True,False])
        np.testing.assert_equal(values[primary],pix[primary])
        self.assertGreater(values[1,0],0)
        self.assertLess(values[1,0],values[0,0])
        # No chart drift across the split texture at the centre datum.
        for phase in (0,1):
            a,f=nosing.strip_samples(phase,0,0,1)
            b,g=nosing.strip_samples(phase,1,0,1)
            np.testing.assert_allclose(a[-1,1:],b[0,1:])
            np.testing.assert_allclose(a[-1,0],-b[0,0])
            np.testing.assert_allclose(f[-1],g[0])

    def test_bedded_support(self):
        from collections import Counter
        for phase in (0,1):
            for lod in (0,1):
                base=nosing.tread(phase,lod)
                parts=nosing.bedded(phase,lod)
                self.assertEqual(set(parts),{'steptile','oldstone'})
                np.testing.assert_array_equal(base[:,3:],parts['steptile'][:,3:])
                self.assertGreaterEqual((parts['steptile'][:,2]-base[:,2]).min(),0)
                for name,rows in parts.items():
                    self.assertGreater(uvpack.pack_uv(rows[:,6:].reshape(-1,3,2).copy(),
                                                     name,atlas=name=='steptile'),0)
                triangles=np.vstack(list(parts.values())).reshape(-1,3,8)
                self.assertLessEqual(len(triangles),42 if lod else (374,462)[phase])
                self.assertAlmostEqual(float(triangles[:,:,2].min()),-1.2155,places=6)
                e=triangles[:,1:,:3]-triangles[:,:1,:3]
                normal=np.cross(e[:,0],e[:,1])
                self.assertTrue(((normal[:,None]*triangles[:,:,3:6]).sum(-1)>0).all())
                edges=Counter((tuple(a),tuple(b)) for tri in triangles[:,:,:3]
                              for a,b in zip(tri,tri[[1,2,0]]))
                self.assertTrue(all(count==edges[b,a]==1 for (a,b),count in edges.items()))
        for phase,scale in ((2,4),(0,0),(1,float('inf'))):
            with self.assertRaises(ValueError):
                nosing.bedded(phase,scale=scale)
