"""Welds, phases, rotation and profile constraints for exposed cut stone."""
from pathlib import Path
import sys, unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
from courses import bond

META={'ashlar':[2], 'splash':[4]}

def panel(m,w,h,origin=(0,0,0,0),expose=True,profile='game',lod=0):
    f=Fabric('CourseTest',lod,profile=profile)
    with f.at(*origin):
        f.box(m,0,.1,h/2,w,.2,h,.009,True,exposed=expose)
    return f

class Courses(unittest.TestCase):
    def test_rotation_contact_and_uv(self):
        for m,w,h in [('ashlar',1.02,3.4),('ashlar',3.2,3.4),('splash',1.597,.382)]:
            for origin in [(0.,0.,0.,0.),(.24,-3.01,.314,1.25)]:
                with self.subTest(m=m,origin=origin):
                    f=panel(m,w,h,origin)
                    ref=panel(m,w,h,origin,False)
                    self.assertEqual(ref.hulls,f.hulls)
                    def contacts(g):
                        return set(map(tuple,np.concatenate([p for p,q,s in g.faces[m]])))
                    self.assertTrue(contacts(ref)<=contacts(f))
                    period,columns=bond(m)
                    rise=period/len(columns)
                    depths=[]
                    for p,q,sh in f.faces[m]:
                        if not (q[:,2]==0).all():continue
                        local=(p-f.hulls[0][:3])@np.array(f.hulls[0][6:]).reshape(3,3)
                        if np.abs(local[:,1]+.1).max()>.008:continue
                        np.testing.assert_allclose(q[:,:2],local[:,[0,2]]+[0,h/2],atol=1e-9)
                        for (u,v),y in zip(q[:,:2]+np.array(sh)*period,local[:,1]):
                            depths.append(y+.1)
                            if y+.1<.003:continue
                            # Every physically recessed vertex sits on a repeat
                            # bed or a head course centreline, even after turns.
                            if abs(v/rise-round(v/rise))<1.e-7:continue
                            row=int(np.floor(-v/rise))%len(columns)
                            self.assertLess(abs((u-columns[row]+period/2)%period-period/2).min(),1.e-8)
                    self.assertGreater(max(depths),.0035)
                    self.assertLess(min(depths),-.001)
                    self.closed(f.pack(META,detail='master')[m])

    def closed(self,mesh):
        self.assertTrue(np.isfinite(mesh).all())
        _,ids=np.unique(mesh[:,:3],axis=0,return_inverse=True)
        t=ids.reshape(-1,3)
        self.assertLess(len(t),1500)
        edges=np.stack((t,np.roll(t,1,axis=1)),axis=2).reshape(-1,2)
        _,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        self.assertTrue(np.all(n==2))
        self.assertEqual(set(map(tuple,edges)),set(map(tuple,edges[:,::-1])))
        a,b,c=mesh[:,:3].reshape(-1,3,3).transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        self.assertTrue((np.sum(normals[:,None,:]*mesh.reshape(-1,3,8)[:,:,3:6],axis=2)>0.).all())

    def test_no_interference(self):
        for m in META:
            for profile,lod in [('source',0),('game',1),('source',1)]:
                args=dict(profile=profile,lod=lod)
                a=panel(m,1.,.64,**args)
                b=panel(m,1.,.64,expose=False,**args)
                self.assertEqual(a.hulls,b.hulls)
                for rows in zip(*[g.faces[m] for g in (a,b)],strict=True):
                    for lhs,rhs in zip(*rows):np.testing.assert_array_equal(lhs,rhs)
if __name__=='__main__':unittest.main()
