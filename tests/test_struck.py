"""Check exposed pin shoulders and the lighting chart of a pressed rose."""
from pathlib import Path
import sys, math, unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for d in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/d))
from fabric import Fabric
from polish import stud, circle
from heraldry import boss
from records import rivet

def heads(v,origin,axis,split=.30):
    """Report shading and chart cuts for the first finish beyond the shank."""
    xyz,ids=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
    faces=ids.reshape(-1,3)
    edge=np.stack([faces,np.roll(faces,-1,axis=1)],axis=2).reshape(-1,2)
    e,inv,count=np.unique(np.sort(edge,axis=1),axis=0,return_inverse=True,return_counts=True)
    assert (count==2).all() and len(np.unique(edge,axis=0))==len(edge)
    assert np.linalg.det(xyz[faces]-origin).sum()>0
    i,j=inv.ravel().argsort().reshape(-1,2).T
    # Compare normals and UV at both sides of the same directed weld.
    a,b=v[i],v[3*(j//3)+(j+1)%3]
    assert np.array_equal(a[:,:3],b[:,:3])
    a2,b2=v[3*(i//3)+(i+1)%3],v[j]
    assert np.array_equal(a2[:,:3],b2[:,:3])
    h=((xyz-origin)@axis)[e]
    uvgap=np.linalg.norm(a[:,6:]-b[:,6:],axis=1)
    uvgap=np.maximum(uvgap,np.linalg.norm(a2[:,6:]-b2[:,6:],axis=1))
    delta=np.maximum(np.linalg.norm(a[:,3:6]-b[:,3:6],axis=1),
                     np.linalg.norm(a2[:,3:6]-b2[:,3:6],axis=1))
    # A sheet may be cut around the waist, where it meets the shank.
    # It must stay continuous all the way over the crown, including the tip.
    front=h.max(1)>h.max()-split if split<.05 else h.max(1)>split*h.max()
    slope=(h.max(1)>.30*h.max())&(h.min(1)>h.min()+.0005)
    abc=v.reshape(-1,3,8).astype(float)
    p=abc[:,1]-abc[:,0];q=abc[:,2]-abc[:,0]
    area=np.linalg.norm(np.cross(p[:,:3],q[:,:3]),axis=1)
    uv=abs(p[:,6]*q[:,7]-q[:,6]*p[:,7])
    density=uv/area
    return dict(cuts=int((front&(uvgap>.0001)).sum()),splits=int((slope&(delta>.001)).sum()),
                peak=float(np.degrees(2*np.arcsin(delta[slope].max()/2))),
                min_uv=float(density.min()),max_uv=float(density.max()),tris=len(faces))

def stamp(factory,key='MarkSail',m='bronze',lod=0,profile='source'):
    f=Fabric(key,lod)
    f.profile=profile
    factory(f)
    return f.pack({m:[1]},detail='assembly')[m]

class PinTests(unittest.TestCase):
    def test_struck_rose(self):
        for x,z,r in [(-.3,0,.0171),(.3,0,.0171),(0,-.34,.0171),(.363,.284,.019),(-.363,-.291,.019)]:
            v=stamp(lambda f:boss(f,x,-.064,z,r))
            a=heads(v,[x,-.064,z],[0,-1,0])
            self.assertEqual(a['cuts'],0)
            self.assertEqual(a['splits'],0)
            self.assertLessEqual(a['tris'],280)
            self.assertGreater(a['min_uv'],.60)
            self.assertLess(a['max_uv'],2.1)
            far=stamp(lambda f:boss(f,x,-.064,z,r),lod=1)
            self.assertLessEqual(heads(far,[x,-.064,z],[0,-1,0])['tris'],32)

    def test_diamond(self):
        for r in (.011,.0171,.019,.023):
            v=stamp(lambda f:rivet(f,0,0,0,r,'bronze'),'SessionBell')
            a=heads(v,[0,0,0],[0,-1,0])
            self.assertEqual(a['cuts'],0)
            self.assertLessEqual(a['tris'],80)

    def test_stud(self):
        for m in ('iron','bronze'):
            for w,length in ((.027,.012),(.027,.017),(.031,.018),(.05,.039),(.063,.042)):
                start=(.1,-.029,.26)
                end=(.1,-.029-length,.26)
                v=stamp(lambda f:stud(f,m,start,end,w),'Closure',m)
                a=heads(v,start,[0,-1,0],.11*min(w,.047))
                self.assertEqual(a['cuts'],0)
                self.assertEqual(a['splits'],0)
                self.assertEqual(a['tris'],8*circle(w/2,8,m))
                self.assertGreater(a['min_uv'],.59)
                self.assertLess(a['max_uv'],2.)
                v1=stamp(lambda f:stud(f,m,start,end,w),'Closure',m,1)
                old=stamp(lambda f:f.beam(m,start,end,w,rounds=8),'Closure',m,1)
                self.assertTrue(np.array_equal(v1,old))

    def test_game(self):
        for x,z,r in [(-.3,0,.0171),(.3,0,.0171),(0,-.34,.0171),(.363,.284,.019),(-.363,-.291,.019)]:
            v=stamp(lambda f:boss(f,x,-.064,z,r),profile='game')
            a=heads(v,[x,-.064,z],[0,-1,0])
            self.assertEqual((a['cuts'],a['splits']),(0,0))
            self.assertLessEqual(a['tris'],220)
            far=stamp(lambda f:boss(f,x,-.064,z,r),lod=1,profile='game')
            self.assertLessEqual(heads(far,[x,-.064,z],[0,-1,0])['tris'],24)
        for w,length in ((.019,.029),(.027,.012),(.027,.017),(.031,.018),(.05,.039),(.063,.042)):
            start=(.1,-.029,.26)
            end=(.1,-.029-length,.26)
            v=stamp(lambda f:stud(f,'iron',start,end,w),'Closure','iron',profile='game')
            a=heads(v,start,[0,-1,0],.11*min(w,.047))
            self.assertEqual((a['cuts'],a['splits']),(0,0))
            self.assertLessEqual(a['tris'],112)
            self.assertGreater(a['min_uv'],.59)
            self.assertLess(a['max_uv'],2.)

    def test_stock_variation(self):
        f=Fabric('stud')
        state=f.r.getstate()
        for x in (.14,.28,.42):
            stud(f,'iron',(x,-.01,.05),(x,-.042,.05),.044)
        self.assertEqual(f.r.getstate(),state)
        v=f.pack({'iron':[1]})['iron']
        uv=[v[np.linalg.norm(v[:,:3]-[x,-.042,.05],axis=1).argmin(),6:] for x in (.14,.28,.42)]
        self.assertEqual(len(np.unique(uv,axis=0)),3)
        self.assertEqual((f.sockets,f.hulls),([],[]))
        for m in ('bronze','wood'):
            with self.assertRaises(ValueError):
                stud(f,m,(0,0,0),(0,0,0) if m=='bronze' else (0,0,.08),.05)
if __name__=='__main__':unittest.main()
