"""Actual arch terminations, UV, collision cost and bearing on both profiles."""
import math,random,sys,unittest
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(__file__).resolve().parents[1]
for rel in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.append(str(ROOT/rel))
from fabric import Fabric
from fracture import archivolt,sharpen
from twyllbek import remnant
from uvpack import pack_uv

META={'ivory':[2.], 'patina':[2.], 'freestone':[2.]}


def rays(mesh,origins,sign):
    scene=EmbreeScene()
    keep=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    result=scene.run(origins.astype('f'),np.tile([0.,0.,sign],(len(origins),1)).astype('f'),output=1)
    return np.where(result['geomID']>=0,sign*result['tfar']+origins[:,2],np.nan)


class FracturedArc(unittest.TestCase):
    def test_local_wear(self):
        for deg in (24,56,68,80,124):
            a=math.radians(deg)
            # Three corners per face, a shared geometric edge split in UV.
            # The third triangle is coplanar with the first outside the cut.
            v=np.zeros((9,8),dtype='f')
            v[:,:3]=[[0,0,0],[1,0,0],[0,1,0],
                     [1,0,0],[0,0,0],[0,-math.cos(a),math.sin(a)],
                     [0,0,0],[0,1,0],[-5,0,0]]
            v[:,3:6]=[1,0,0]
            v[:,6:]=np.arange(18).reshape(9,2)
            initial=v.copy()
            cut=(np.zeros(3),np.eye(3),(.45,.45,.45),True)
            sharpen({'freestone':v},{'freestone':[cut]})
            np.testing.assert_array_equal(v[6:],initial[6:])
            np.testing.assert_array_equal(v[:,:3],initial[:,:3])
            np.testing.assert_array_equal(v[:,6:],initial[:,6:])
            n=v[:6,3:6]
            np.testing.assert_allclose(np.linalg.norm(n,axis=1),1.,atol=2e-6)
            # At moderate angles both sides soften across the UV border.
            if deg<90:
                self.assertGreater(n[0,1],.02)
                self.assertGreater(n[4]@[0.,-math.cos(a),math.sin(a)],.02)
            else:
                np.testing.assert_allclose(n[0],[0.,0.,1.],atol=1.e-6)
            if deg<60:np.testing.assert_allclose(n[0],n[4],atol=1.e-6)
            self.assertGreaterEqual(n[:3,2].min(),math.cos(math.radians(36.)))
            self.assertGreaterEqual((n[3:]@[0.,math.sin(a),math.cos(a)]).min(),math.cos(math.radians(36.)))

    def test_exposed_ends(self):
        for pieces,cap in ((4,1108),(6,1391),(8,1632)):
            k='OldArc'+str(pieces)
            game=Fabric(k,profile='game')
            remnant(game,pieces,0)
            v=game.pack(META,detail='assembly')
            self.assertEqual(set(v),set(META))
            # Two exposed ends receive a fixed allowance for intermediate
            # samples on the broken lips. No per-course cost increase.
            self.assertLessEqual(sum(map(len,v.values()))//3,cap+2*48)
            # Include handedness at mirrored UV charts, as the target
            # writes a separate vertex for each tangent frame there.
            from export import wedge_key
            count=0
            for m,w in v.items():
                w=w.copy()
                w[:,:3]*=70
                w[:,3:6]/=np.linalg.norm(w[:,3:6],axis=1,keepdims=True)
                w[:,7]=1-w[:,7]
                pack_uv(w[:,6:].reshape(-1,3,2),m)
                count+=len(np.unique(wedge_key(w),axis=0))
            self.assertLessEqual(count,{4:1500,6:1950,8:2280}[pieces])
            self.assertEqual(len(game.hulls),pieces)
            for lod in (0,1):
                master=Fabric(k,lod,profile='source')
                remnant(master,pieces,0)
                np.testing.assert_array_equal(game.hulls,master.hulls)
            rng=random.Random(k)
            depth=[.533+rng.uniform(-.077,.041) for i in range(pieces)]
            for idx,side in ((0,-1),(pieces-1,1)):
                start=idx*.169+.001-math.pi/2
                for profile in ('game','source'):
                    # Validate each closed solid before the assembly pass
                    # removes triangles fully hidden by its neighbours.
                    groups={}
                    for m,y,r,t,d in [('freestone',0.,2.821,.823,depth[idx]),('ivory',-.277,2.921,.174,.167),('patina',-.265,3.386,.18,.191)]:
                        f=Fabric(k,profile=profile)
                        with f.at(0,3.21,0,axes=np.array([[1.,0,0],[0,0,1.],[0,-1.,0]])):
                            archivolt(f,m,0,y,0,r,t,d,start,start+.167,free=side,trim=bool(y))
                        groups.update(f.pack(META,detail='assembly'))
                    for m,a in groups.items():
                        self.assertGreater(pack_uv(a[:,6:].copy().reshape(-1,3,2),m),0)
                        _,ix=np.unique(a[:,:3],axis=0,return_inverse=True)
                        ix=ix.reshape(-1,3)
                        edges=np.column_stack((ix.ravel(),np.roll(ix,-1,axis=1).ravel()))
                        self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
                        self.assertEqual(set(map(tuple,edges)),set(map(tuple,edges[:,::-1])))
                    body=groups['freestone'][:,:3].reshape(-1,3,3)
                    trims=np.vstack([groups[m] for m in ('ivory','patina')])[:,:3].reshape(-1,3,3)
                    origins=trims[trims[:,:,2].max(1)<.219].mean(1)
                    self.assertGreater(len(origins),20)
                    origins[:,2]=1.
                    support=rays(body,origins,-1)
                    origins[:,2]=-.01
                    seat=rays(trims,origins,1)
                    self.assertTrue(np.isfinite(support).all())
                    self.assertTrue(np.all(support-seat>.015))

if __name__=='__main__':unittest.main()
