"""Keep painted registration, relief seating and independent surfaces intact."""
from contextlib import nullcontext
from pathlib import Path
import sys
import unittest
import numpy as np
here=Path(__file__).resolve().parent
for name in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    folder=here.parent/name
    if folder.exists():
        sys.path.insert(0,str(folder))
from fabric import Fabric
import carving,castle,signpaint,votive


class PaintCapture:
    lod=0
    def __init__(self):
        self.panel=[]
    def at(self,*args,**kwargs):
        return nullcontext()
    def face(self,mat,p,uv):
        self.panel.append((np.asarray(p),np.asarray(uv)))


class Registration(unittest.TestCase):
    def test_painted_roll(self):
        # Two columns, each with independently registered front and reverse.
        for col in (0,1):
            sample=PaintCapture()
            signpaint.facing(sample,col)
            self.assertTrue(sample.panel)
            half=len(sample.panel)//2
            for i,(p,uv) in enumerate(sample.panel):
                cell=np.array([col,1-i//half])
                coords=(uv*2-cell-.5)*(signpaint.HALF*2)
                self.assertLess(np.max(np.abs(coords)),signpaint.HALF)
                rolled=np.isclose(p[2:,1],-.056).all()
                n=2 if rolled else 4
                np.testing.assert_allclose(coords[:n],p[:n][:,[0,2]],atol=1e-12)
                if rolled:
                    stretch=np.linalg.norm(coords[2:]-coords[1::-1],axis=1)
                    rise=np.linalg.norm(p[2:]-p[1::-1],axis=1)
                    np.testing.assert_allclose(stretch,rise,atol=1e-12)

    def test_metric_repeat(self):
        for name,op,material in [('DucalGate',castle.hacked_arms,'worn'),
                                 ('Belvedere',carving.delta_tablet,'freestone')]:
            f=Fabric(name)
            op(f)
            chart=[]
            for p,q,_ in f.faces[material]:
                if np.all(q[:,2]==0):
                    for j in range(2,len(p)):
                        chart.append([p[[0,j-1,j]],q[[0,j-1,j]]])
            pos,uv=np.asarray(chart).transpose(1,0,2,3)
            ref=pos[:,:,[0,2]]
            def diff(t):return t[:,1:]-t[:,:1]
            self.assertTrue((np.linalg.det(diff(ref))*np.linalg.det(diff(uv[:,:,:2]))>0).all())
            basis=np.linalg.qr(diff(pos).transpose(0,2,1),mode='r').transpose(0,2,1)
            def flags(t):
                v=np.linalg.svd(np.linalg.solve(basis,diff(t)),compute_uv=False)
                return (np.minimum(v[:,1],1/v[:,0])<.65).sum()
            self.assertLess(flags(uv[:,:,:2]),flags(ref))

    def test_guided_normals(self):
        f=Fabric('WatchStrongroom')
        votive.mount(f,votive.watch,'freestone',base=.276,depth=.00122,ground='basalt',metric=True)
        self.assertTrue(f.normal_guides)
        for mat,faces in f.faces.items():
            tri=np.array([p[[0,j-1,j]] for p,_,_ in faces for j in range(2,len(p))])
            outside=np.array([[[-3.,0.,0.],[-2.,0.,0.],[-2.,0.,1.]]])
            tri=np.concatenate([tri,outside]).astype('f')
            normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            normal/=np.linalg.norm(normal,axis=1,keepdims=True)
            v=np.zeros((tri.size//3,8),'f')
            v[:,:3]=tri.reshape(-1,3)
            v[:,3:6]=np.repeat(normal,3,axis=0)
            before=v.copy()
            for guide in f.normal_guides:guide(mat,tri,v)
            np.testing.assert_array_equal(v[-3:],before[-3:])
            np.testing.assert_array_equal(v[:,:3],before[:,:3])
            self.assertTrue(np.any(v[:,3:6]!=before[:,3:6]))
            self.assertTrue((np.einsum('ijk,ik->ij',v[:,3:6].reshape(-1,3,3),normal)>0).all())


if __name__=='__main__':unittest.main()
