"""A free panel end must not expose the inside of its cord."""
from pathlib import Path
from unittest.mock import patch
from collections import Counter
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review'):
    sys.path.append(str(ROOT/sub))
from fabric import Fabric
import reedrooms


class FreeWeftEnds(unittest.TestCase):
    def test_two_opposite_cuts_at_any_yaw(self):
        for angle in (0.,1.121,np.pi/2):
            with self.subTest(angle=angle):
                def make(close):
                    f=Fabric('Outshut2',profile='game')
                    with f.at(2.29,.113,.9,angle):
                        reedrooms.stick(f,(-1.713,.017,.943),(1.713,.021,.96),.025,'cord',caps=close)
                    return f.pack({'cord':[.86]})['cord'].reshape(-1,3,8)
                open_mesh=make(False)
                mesh=make(True)
                points=mesh[:,:,:3].astype(float)
                self.assertEqual((len(open_mesh),len(mesh)),(6,8))
                self.assertTrue(np.isfinite(mesh).all())
                # Every edge is paired with its reverse. End faces use the same welds.
                p,ids=np.unique(points.reshape(-1,3),axis=0,return_inverse=True)
                self.assertEqual(len(p),6)
                ids=ids.reshape(-1,3)
                edges=Counter(zip(ids.ravel(),np.roll(ids,1,axis=1).ravel()))
                self.assertTrue(all(n==edges[b,a]==1 for (a,b),n in edges.items()))
                norm=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
                self.assertTrue(((norm*(points.mean(axis=1)-p.mean(axis=0))).sum(axis=1)>0).all())
                for tri in open_mesh:
                    self.assertTrue(np.any(np.all(mesh[:,:,[0,1,2,6,7]]==tri[:,[0,1,2,6,7]],axis=(1,2))))

    def test_outshut_free_weft_and_borders(self):
        lib={}
        reedrooms.register(lib)
        original=reedrooms.stick
        for shell in ('Outshut1','Outshut2','Outshut3'):
            for lod in (0,1):
                with self.subTest(shell=shell,lod=lod):
                    closed=[]
                    def trace(f,a,b,d,mat='drift',**kwargs):
                        if kwargs.get('caps'):
                            self.assertEqual(mat,'cord')
                            self.assertGreater(abs(a[0]-b[0]),3.)
                            closed.append((a,b))
                        original(f,a,b,d,mat,**kwargs)
                    with patch.object(reedrooms,'stick',trace):
                        lib[shell](Fabric(shell,lod,profile='game'))
                    self.assertEqual(len(closed),0 if lod else 2*(19+2))


if __name__=='__main__':
    unittest.main()
