"""A turned-in pin closes the seam between the bronze cap and the clay bud."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
for folder in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/folder))
from fabric import Fabric
from crown_stock import finial, tapered_turn
from uvpack import pack_uv


class CrownStock(unittest.TestCase):
    @patch.dict(os.environ, KEEP_BURIED='1')
    def test_cap(self):
        for mode in ('source','game'):
            f=Fabric('Belvedere',profile=mode)
            rng=f.r.getstate()
            with f.at(z=17.15):finial(f)
            self.assertEqual(f.r.getstate(),rng)
            scene=EmbreeScene()
            meshes=[]
            for material,v in f.pack({'bronze':[1.],'smoked':[1.]}).items():
                uv=v[:,6:].reshape(-1,3,2).copy()
                uv[:,:,1]=1-uv[:,:,1]
                self.assertGreater(pack_uv(uv,material),0.)
                _,idx=np.unique(v[:,:3],axis=0,return_inverse=True)
                tri=idx.reshape(-1,3)
                edges=np.stack([tri,np.roll(tri,1,axis=1)],axis=-1).reshape(-1,2)
                self.assertEqual(len(edges),len(np.unique(edges,axis=0)))
                self.assertEqual(set(map(tuple,edges)),set(map(tuple,edges[:,::-1])))
                meshes.append(TriangleMesh(scene,np.ascontiguousarray(v[:,:3].reshape(-1,3,3))))
            a=np.arange(72)*np.pi/36
            z=np.arange(.657,.695,.00035)
            rays=np.repeat(np.column_stack((-np.cos(a),-np.sin(a),np.zeros_like(a))),len(z),axis=0).astype('f')
            eye=-rays.copy()
            eye[:,2]=17.15+np.tile(z,len(a))
            hit=scene.run(eye,rays,output=1)
            self.assertTrue(np.all(hit['geomID']>=0))
            changes=np.diff(hit['geomID'].reshape(len(a),-1),axis=1)
            self.assertTrue((np.count_nonzero(changes,axis=1)==1).all())
            self.assertLess(np.abs(np.diff(hit['tfar'].reshape(len(a),-1),axis=1)).max(),.001)

    def test_fit_and_wear(self):
        def raw(wear):
            f=Fabric('Crown',profile='game')
            finial(f,diameter=.62,height=.91,wear=wear,phase=.4)
            return np.concatenate([p for p,_,_ in f.faces['bronze']])
        a,b=raw(0),raw(1)
        self.assertAlmostEqual(b[:,2].max(),.91)
        self.assertGreater(np.abs(a-b).max(),.001)
        with self.assertRaises(ValueError):
            tapered_turn(Fabric('Ring'),'bronze',[(0,.2),(.5,.04)],16,.8,.2)
