"""Exercise the inset field independently of the district and under its host."""
import json
from pathlib import Path
import sys
import unittest
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT=Path(__file__).resolve().parents[1]
for name in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se'):
    sys.path.insert(0,str(ROOT/name))
from fabric import Fabric, frame
from settled_flags import inset, tessera
from civic import border
META=json.loads((ROOT/'kits/materials/scales.json').read_text())


class Inset(unittest.TestCase):
    def _sample(self,mesh,x,y,angle=0):
        xy=np.stack(np.meshgrid(x,y),axis=-1).reshape(-1,2)
        o=np.c_[xy,np.full(len(xy),.1)]@frame(angle).T
        scene=EmbreeScene()
        vertices=np.vstack(list(mesh.values()))
        self.assertTrue(np.isfinite(vertices).all())
        p=np.ascontiguousarray(vertices[:,:3].reshape(-1,3,3))
        triangles=TriangleMesh(scene,p)
        hit=scene.run(o.astype('f'),np.tile([0,0,-1],(len(xy),1)).astype('f'),output=1)
        self.assertTrue(np.all(hit['geomID']>=0))
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        self.assertTrue(np.all(n[hit['primID'],2]>0))
        return .1-hit['tfar']

    def test_border(self):
        near,far=[Fabric('Border',lod,profile='game') for lod in (0,1)]
        border(near)
        border(far)
        self.assertEqual(near.hulls,far.hulls)
        self.assertEqual(near.sockets,far.sockets)
        self.assertEqual(len(near.hulls),1)
        mesh=near.pack(META)
        self.assertEqual(set(mesh),set(far.pack(META)))
        self.assertLessEqual(sum(map(len,mesh.values()))//3,2292)
        t=np.linspace(-1.58,1.58,321)
        h=self._sample(mesh,t,t)
        self.assertGreater(h.min(),-.008)
        self.assertLess(h.max(),.017)
        t=np.linspace(-1.38,1.38,241)
        h=self._sample(mesh,t,t)
        self.assertGreater(np.mean(h>-.003),.94)
        self.assertGreater(h.std(),.001)

    def test_rotation_and_limits(self):
        for profile in ('source','game'):
            f=Fabric('Other',profile=profile)
            with f.at(a=.87):
                f.box('patina',0,0,-.082,3,2.4,.164,.012,True)
                rng=f.r.getstate()
                inset(f,2.68,2.04,seed='other')
                self.assertEqual(rng,f.r.getstate())
                self.assertEqual(len(f.hulls),1)
            mesh=f.pack(META)
            h=self._sample(mesh,np.linspace(-1.32,1.32,201),np.linspace(-1,1,171),.87)
            self.assertGreater(h.min(),-.003)
            self.assertLess(h.max(),.018)
        with self.assertRaises(ValueError):inset(f,2,2,rise=.02)
        with self.assertRaises(ValueError):inset(f,2,2,stone='flags')
        with self.assertRaises(ValueError):tessera(f,'ochre',0,0,.17,.08,.015,.001,2)
