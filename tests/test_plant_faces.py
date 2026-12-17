"""Regress game leaf winding, silhouette, opaque fringe and triangle budget."""
import sys,unittest
from pathlib import Path
from collections import Counter
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(__file__).resolve().parents[1]
for rel in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/rel))
from fabric import Fabric
import thatching,twyllbek


def triangles(f):
    return np.array([p[[0,j-1,j]] for k,v in f.faces.items()
                     if k in ('leaf','moss','rush','straw') for p,_,_ in v for j in range(2,len(p))])


class OpaqueGrowth(unittest.TestCase):
    def closed(self,f):
        t=triangles(f)
        self.assertGreater(len(t),0)
        _,ids=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
        ids=ids.reshape(-1,3)
        self.assertEqual(len(np.unique(np.sort(ids,axis=1),axis=0)),len(ids))
        edges=Counter(zip(ids.ravel(),ids[:,[1,2,0]].ravel()))
        self.assertTrue(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()))
        self.assertGreater(np.linalg.det(t-t.mean((0,1))).sum(),0)
        return t

    def test_distant_fringe(self):
        f=Fabric('ThatchHem',1)
        thatching.hem(f)
        self.assertEqual(set(f.faces),{'rush'})
        self.assertFalse(f.hulls)
        p=self.closed(f)
        self.assertEqual(len(p),384)
        sections=p.reshape(48,8,3,3)
        self.assertTrue(np.all(np.linalg.det(sections-sections.mean((1,2),keepdims=True)).sum(1)>0))
        x,z=np.meshgrid(np.linspace(-5.35,5.35,190),np.linspace(2.5,3.6,64))
        for h in (-.55,.3):
            d=np.tile([0.,1.,h],(x.size,1)).astype('f')
            eye=np.column_stack([x.ravel(),np.full(x.size,-8.),z.ravel()-8*h]).astype('f')
            def cast(body):
                scene=EmbreeScene()
                keep=TriangleMesh(scene,np.ascontiguousarray(body,'f'))
                hit=scene.run(eye,d,output=1)
                return np.where(hit['geomID']>=0,hit['tfar'],100.)
            face=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])@d[0])<0
            a,b=cast(p),cast(p[face])
            self.assertGreater(sum(a<100),300)
            np.testing.assert_allclose(a,b,atol=.0001)

    def test_folded_plants(self):
        for profile in ('source','game'):
            for lod in (0,1):
                for variant in range(4):
                    f=Fabric('IvyMat'+str(variant),lod)
                    f.profile=profile
                    twyllbek.thicket(f,variant)
                    body=self.closed(f)
                    self.assertLessEqual(len(body),210 if lod else 1848)
            for seed in (0,1,9,29):
                f=Fabric('Foliage')
                f.profile=profile
                twyllbek.foliage(f,0,-.2,2.19,1.91,.75,seed)
                self.closed(f)
                fern=Fabric('Fern')
                fern.profile=profile
                twyllbek.brake(fern,0,0,0,seed)
                self.closed(fern)


if __name__=='__main__':unittest.main()
