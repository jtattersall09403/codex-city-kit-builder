"""Ship planking has a continuous top against the sheer and through each mitre."""
from pathlib import Path
from collections import Counter
import sys
import unittest
import numpy as np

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
                        mesh=f.pack({'drift':[1.93]})['drift']
                        self.assertGreater(pack_uv(mesh[:,6:].reshape(-1,3,2).copy(),key),0.)
                        p=mesh[:,:3].reshape(-1,3,3)
                        if profile=='game':
                            self.assertLessEqual(len(p),96 if lod else 1536)
                        projected=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,2]
                        self.assertGreater(projected.min(),0.)
                        if lod:continue
                        x,y,z=rail.T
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
