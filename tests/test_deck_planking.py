"""Ship planking has a continuous top against the sheer and through each mitre."""
from pathlib import Path
from collections import Counter
import sys
import unittest
import numpy as np
import shapely as sh

for rel in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/rel))
from fabric import Fabric
from boats import deck_planks,breadth,rake
from worked import mooring_post
from uvpack import pack_uv


class Planking(unittest.TestCase):
    def test_sheer(self):
        for key,length,beam,deck in [('Coaster',17.6,4.8,1.39),('Lighter',12.89,3.66,.917)]:
            for profile in ('source','game'):
                for lod in (0,1):
                    with self.subTest(key=key,profile=profile,lod=lod):
                        f=Fabric(key,lod,profile=profile)
                        rail=np.array([(s*length/2,breadth(s)*beam/2,deck+rake(s)) for s in np.linspace(-1,1,13 if lod else 25)])
                        deck_planks(f,rail)
                        # Tangent is across the run. Grain follows developed length.
                        for p,uv,_ in f.faces['drift']:
                            np.testing.assert_allclose(uv[:,0],-p[:,1])
                        # Match packed corners to their undeformed positions after
                        # adaptive subdivision and before the surface guides run.
                        original=[]
                        if not lod:
                            f.normal_guides.append(lambda _,p,v: original.append(p.copy()))
                        mesh=f.pack({'drift':[1.93]})['drift']
                        self.assertGreater(pack_uv(mesh[:,6:].reshape(-1,3,2).copy(),key),0.)
                        p=mesh[:,:3].reshape(-1,3,3)
                        if profile=='game':
                            self.assertLessEqual(len(p),96 if lod else 1536)
                        projected=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,2]
                        self.assertGreater(projected.min(),0.)
                        if lod:continue
                        x,y,z=rail.T
                        # Only the shoulder of a long bevel is eased. Check its
                        # stored normals against the physical face at that edge.
                        N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                        N/=np.linalg.norm(N,axis=1)[:,None]
                        shading=mesh[:,3:6].reshape(-1,3,3)
                        np.testing.assert_allclose(np.linalg.norm(shading,axis=2),1.,atol=1e-5)
                        cosine=np.sum(shading*N[:,None],axis=2)
                        self.assertGreater(cosine.min(),.4)
                        if profile=='game':
                            long=(np.ptp(p[:,:,0],axis=1)>1.2)&(abs(N[:,1])>.56)
                            self.assertTrue(long.any())
                            self.assertGreater(np.mean(np.ptp(cosine[long],axis=1)),.006)
                        base,=original
                        self.assertEqual(p.shape,base.shape)
                        np.testing.assert_array_equal(p[:,:,0],base[:,:,0])
                        drift=p[:,:,1]-base[:,:,1]
                        self.assertGreater(np.max(abs(drift)),.004)
                        self.assertLessEqual(np.max(abs(drift)),.010001)
                        # No lateral movement at either cut end or curved sheer.
                        u,v=base[:,:,0],base[:,:,1]
                        sheer=(abs(u)>length/2-.0001)|(abs(np.interp(u,x,y)-abs(v))<1e-5)
                        self.assertTrue(sheer.any())
                        self.assertEqual(abs(drift[sheer]).max(),0.)
                        # Area alone cannot distinguish overlap from a matching gap.
                        # Check the actual union against the complete rail polygon.
                        target=sh.Polygon(np.column_stack((np.r_[x,x[::-1]],np.r_[y,-y[::-1]])))
                        facesXY=sh.polygons(p[:,:,:2].astype(float))
                        footprint=sh.union_all(facesXY)
                        self.assertLess(float(sh.area(facesXY).sum())-footprint.area,1e-7)
                        self.assertLess(footprint.symmetric_difference(target).area,1e-5)
                        area=(np.diff(x)*(y[1:]+y[:-1])).sum()
                        self.assertAlmostEqual(area,.5*projected.sum(),delta=.0001)
                        pts,t=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
                        faces=t.reshape(-1,3)
                        edges=Counter(zip(faces.ravel(),faces[:,[1,2,0]].ravel()))
                        self.assertEqual(max(edges.values()),1)
                        ends=np.array([(a,b) for a,b in edges if not edges[b,a]])
                        u,v,_=pts[ends].mean(axis=1).T
                        border=(np.abs(u)>length/2-.0001)|(abs(np.interp(u,x,y)-abs(v))<.0001)
                        self.assertTrue(border.all(),pts[ends][~border][:2])
                        # The V groove is deeper than incidental dressing.
                        h=pts[:,2]-np.interp(pts[:,0],x,z)
                        self.assertLess(h.min(),-.005)
                        self.assertGreater(h.min(),-.013)
                        self.assertLess(h.max(),.009)

    def test_distant_crown(self):
        f=Fabric('DistantPost',1,profile='game')
        mooring_post(f,'drift',0,0,0)
        mesh=f.pack({'drift':[1.93],'endgrain':[.368]})
        self.assertLessEqual(sum(len(v)//3 for v in mesh.values()),48)
        p=mesh['endgrain'][:,:3]
        cap=p[p[:,2]>.45]
        r=np.linalg.norm(cap[:,:2],axis=1)
        self.assertGreater(cap[r<.01,2].min()-cap[r>.10,2].max(),.004)
