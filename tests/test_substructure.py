"""Check closed construction, outward winding, signed UV, bearing and cost."""
import unittest,sys
from pathlib import Path
for name in ('kits/core','kits/blackwood','cities/gideon','kits/materials'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import numpy as np
from fabric import Fabric
from substructure import found

def fixture(kind,lod=0):
    f=Fabric(kind,lod,profile='game')
    if kind=='Curtain':
        f.hit(0,.18,1.66,6.4,1.74,11.32)
    else:
        f.hit(0,0,-1.55,5.64,5.64,5.2)
    return f

class TestFooting(unittest.TestCase):
    def test_solid(self):
        for kind in ('Curtain','Belvedere','Bastion'):
            for lod in (0,1):
                for immersion in (1.05,1.62,4.40,6.):
                    with self.subTest(kind=kind,lod=lod,depth=immersion):
                        f=fixture(kind,lod)
                        original=f.hulls[0].copy()
                        z=found(f,kind,immersion,water=-2.60)
                        self.assertLessEqual(z,-2.6-immersion-.55)
                        self.assertEqual(f.hulls[0],original)
                        self.assertEqual(len(f.hulls),2)
                        sole=original[2]-original[5]/2
                        self.assertAlmostEqual(f.hulls[1][2]-.5*f.hulls[1][5],z)
                        self.assertAlmostEqual(f.hulls[1][2]+.5*f.hulls[1][5],sole+.052)
                        v=f.pack({'splash':[4.,37,3.53]})['splash'].reshape(-1,3,8)
                        self.assertLessEqual(len(v),12 if lod else 100)
                        p=v[:,:,:3].astype(float)
                        self.assertLess(abs(p[:,:,2].min()-z),.01)
                        self.assertLess(abs(p[:,:,2].max()-sole-.052),.01)
                        _,i=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
                        i=i.reshape(-1,3)
                        edges=np.stack([i,np.roll(i,-1,axis=1)],axis=2).reshape(-1,2)
                        self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
                        self.assertTrue((np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all())
                        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                        self.assertGreater((n*p[:,0]).sum(),0)
                        uv=v[:,:,6:].astype('f2').astype(float)*4
                        d=p[:,1:]-p[:,:1]
                        R=np.linalg.qr(d.transpose(0,2,1),mode='r').transpose(0,2,1)
                        scales=np.linalg.svd(np.linalg.solve(R,uv[:,1:]-uv[:,:1]),compute_uv=False)
                        self.assertGreater(scales.min(),.65)
                        self.assertLess(scales.max(),1/.65)
                        lateral=np.ptp(p[:,:,2],axis=1)>.025
                        self.assertLess(abs(uv[lateral,:,1]-p[lateral,:,2]).max(),.011)
    def test_ownership(self):
        from stock_trace import TracedFabric
        for lod in (0,1):
            f=TracedFabric('Curtain',lod)
            f.hit(0,.18,1.66,6.4,1.74,11.32)
            found(f,'Curtain',4.4,water=-2.6)
            row,=f.finish()['rows']
            self.assertEqual(row['operator'],'immersed footing')
            self.assertEqual(row['occurrences'],1)
            self.assertEqual(row['profile'],dict(kind='Curtain',immersion=4400,cover=550,water=-2600))
            self.assertEqual(row['polygons']['splash'],len(f.faces['splash']))
    def test_guards(self):
        f=fixture('Curtain')
        self.assertEqual(found(f,'Curtain',.2,water=-1.),-4.)
        self.assertEqual(len(f.hulls),1)
        self.assertFalse(f.faces)
        for kind,depth in [('Throat',5),('Belvedere',5),('Curtain',-1),('Curtain',float('inf'))]:
            with self.assertRaises(ValueError):
                found(f,kind,depth,water=-2.6)
        found(f,'Curtain',5,water=-2.6)
        with self.assertRaises(ValueError):
            found(f,'Curtain',5,water=-2.6)
if __name__=='__main__':unittest.main()
