"""Hollow bell bands, hardware fit, runout and cost."""
from pathlib import Path
import sys, unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for d in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/d))
from fabric import Fabric
from metalstock import cast,pin,count
from uvpack import pack_uv
import records,fittings,quaywork

def assembly(fn,k='Test',profile='game',lod=0):
    f=Fabric(k,lod,profile=profile)
    fn(f)
    out=f.pack({m:[1.] for m in f.faces})
    n=0
    for m,v in out.items():
        if m not in ('iron','bronze'):continue
        assert np.isfinite(v).all() and pack_uv(v[:,6:].reshape(-1,3,2),k)>0
        n+=len(v)//3
    return out,n,(f.hulls,f.sockets)

def closed(v):
    pts,idx=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
    faces=idx.reshape(-1,3)
    e=np.stack((faces,np.roll(faces,-1,axis=1)),axis=2).reshape(-1,2)
    assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
    assert len(np.unique(e,axis=0))==len(e)
    return np.linalg.det(pts[faces]).sum()/6

class CastingTests(unittest.TestCase):
    def test_leaf_seats(self):
        import os, streets
        from unittest.mock import patch
        from embreex.rtcore_scene import EmbreeScene
        from embreex.mesh_construction import TriangleMesh

        def distance(v, x, front=True):
            scene=EmbreeScene()
            mesh=TriangleMesh(scene,np.ascontiguousarray(v[:,:3].reshape(-1,3,3)))
            origins=np.array([(a,-1 if front else 1,1.114) for a in x],dtype='f')
            ray=np.tile([0,1 if front else -1,0],(len(x),1)).astype('f')
            hit=scene.run(origins,ray,output=1)
            self.assertTrue(np.all(hit['geomID']>=0))
            return (hit['tfar']-1)*(1 if front else -1)

        # Interrogate the complete mating surfaces before buried caps disappear.
        with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
            for profile in ('game','source'):
                v,_,_=assembly(streets.leaf,'Leaf',profile)
                boards=[-.18,-.113,.113,.18]
                pivots=[-.141,.141]
                seats=(distance(v['iron'],boards,False)-distance(v['oak'],boards),
                       distance(v['bronze'],pivots,False)-distance(v['iron'],pivots))
                for depth in seats:
                    self.assertTrue(np.all((depth>.002)&(depth<.009)))
        v,n,links=assembly(streets.leaf,'Leaf')
        self.assertLessEqual(n,2440)
        self.assertEqual(len(links[0]),1)
        self.assertEqual(links,assembly(streets.leaf,'Leaf',lod=1)[2])

    def test_hollow(self):
        for style in ('game','source'):
            p=[(0,.123),(.012,.122),(.02,.117)]
            v,_,_=assembly(lambda f:cast(f,'iron',0,0,p,wall=.0062),profile=style)
            self.assertGreater(closed(v['iron']),.00007)
            self.assertLess(closed(v['iron']),.00011)
            mid=v['iron'][:,:3].reshape(-1,3,3).mean(1)
            self.assertGreater(np.linalg.norm(mid[:,:2],axis=1).min(),.105)
        for p,w in (([(0,.01)],None), ([(.1,.01),(0,.02)],.006),
                    ([(0,.01),(.1,.03)],.011), ([(0,.01),(.1,.03)],np.nan)):
            with self.assertRaises(ValueError):
                cast(Fabric('Test'),'iron',0,0,p,wall=w)

    def test_pin(self):
        for a in ((0,0,1),(0,1,0),(.33,-.21,-.86)):
            v,n,_=assembly(lambda f:pin(f,'bronze',(0,0,0),a,.026))
            self.assertGreater(closed(v['bronze']),.00038)
            self.assertLessEqual(n,120)
        with self.assertRaises(ValueError):
            pin(Fabric('Test',profile='game'),'bronze',(0,0,0),(0,0,0),.026)
        for r in (.009,.015,.030,.055,.113,.137):
            self.assertLessEqual(r*(1-np.cos(np.pi/count(r))),.00105)

    def test_open_mouth(self):
        for style in ('game','source'):
            v,n,_=assembly(records.bell,'SessionBell',style)
            if style=='game':self.assertLess(n,2500)
            t=v['iron'][:,:3].reshape(-1,3,3)
            mid=t.mean(1)
            near=(mid[:,2]>1.824)&(mid[:,2]<1.844)
            r=np.linalg.norm(mid[near,:2]-[0,-.282],axis=1)
            # A cap closing the bore would cross the open annulus
            # between the central clapper shaft and the inner skirt.
            self.assertGreater(((r>.097)&(r<.116)).sum(),50)
            self.assertFalse(((r>.031)&(r<.091)).any())

    def test_fittings(self):
        for k,fn in [('SessionBell',records.bell), ('BladeArm',fittings.blade_arm),
                     ('WarpEye',quaywork.warp_eye), ('WearSill',quaywork.wear_sill),
                     ('PileSister',quaywork.sister)]:
            for lod in (0,1):
                _,a,u=assembly(fn,k,'source',lod)
                _,b,v=assembly(fn,k,'game',lod)
                self.assertEqual(u,v)
                if lod:self.assertEqual(a,b)
                else:self.assertLess(b,a)

if __name__=='__main__':unittest.main()
