"""Game wire: bend allocation and rounded faces under a rotated seat."""
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
import polish
from uvpack import pack_uv

def scroll():
    t=np.linspace(0,2.62*np.pi,19)
    r=.118-.0123*t
    return np.stack((r*.731*np.cos(t),0.*t,r*np.sin(t)),axis=1)

class RolledWire(unittest.TestCase):
    def check_stock(self,op,m):
        f=Fabric('SmithyShop',profile='game')
        with f.at(1.817,-.942,1.7,.61):
            op(f)
        v=f.pack({m:[1.]})[m]
        self.assertTrue(np.isfinite(v).all())
        self.assertGreater(pack_uv(v[:,6:].copy().reshape(-1,3,2),m),0.)
        p,k=np.unique(v[:,:3],axis=0,return_inverse=True)
        tri=k.reshape(-1,3)
        edges=np.stack((tri,np.roll(tri,1,axis=1)),axis=2).reshape(-1,2)
        self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
        self.assertTrue((np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all())
        a,b,c=p[tri].transpose(1,0,2)
        N=np.cross(b-a,c-a)
        N/=np.linalg.norm(N,axis=1,keepdims=True)
        self.assertGreater(float((v[:,3:6]*np.repeat(N,3,axis=0)).sum(1).min()),.61)
        return v,p

    def test_closed_loop(self):
        v,p=self.check_stock(lambda f:polish.loop(f,'bronze',0,0,0,.066,.007,.12),'bronze')
        self.assertEqual(len(p),len(np.unique(v[:,:6],axis=0)))
        self.assertLessEqual(len(v)//3,300)
        centre=np.array([1.817,-.942,1.7])
        tangent=np.array([np.cos(.61),np.sin(.61),0.])
        angle=np.arctan2((p-centre)[:,2],(p-centre)@tangent)
        a=np.sort(np.mod(angle,2*np.pi))
        self.assertLess(np.diff(np.r_[a,a[0]+2*np.pi]).max(),.29)

    def test_rolled_scroll(self):
        v,p=self.check_stock(lambda f:polish.scroll(f,'iron',scroll(),.015),'iron')
        self.assertLessEqual(len(v)//3,350)
        # One highlight along each side, independent end lands.
        self.assertEqual(len(np.unique(v[:,:6],axis=0)),len(p)+12)

if __name__=='__main__':
    unittest.main()
