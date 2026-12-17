"""Exercise the bonded floor independently of the walls or terrain."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT=Path(__file__).resolve().parents[1]
for name in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/name))
from fabric import Fabric, frame
from settled_flags import floor, splayed

META=json.loads((ROOT/'kits/materials/scales.json').read_text())


class SettledPavement(unittest.TestCase):
    def test_bed_and_cost(self):
        for w,d,h in ((5.734,5.74,.378),(2.115,1.697,.232),(1.87,.843,.388)):
            with self.subTest(width=w):
                f=Fabric('FloorTrial')
                rng=f.r.getstate()
                with f.at(1.37,-2.21,0,.643):
                    floor(f,w,d,h,camber=lambda x,y:.012*abs(x)/(w/2))
                self.assertEqual(rng,f.r.getstate())
                far=Fabric('FloorTrial',1)
                with far.at(1.37,-2.21,0,.643):
                    floor(far,w,d,h)
                self.assertEqual(f.hulls,far.hulls)
                self.assertEqual(len(f.hulls),1)
                np.testing.assert_allclose(f.hulls[0][:6],[1.37,-2.21,-h/2,w,d,h])
                self.assertEqual(len(far.pack(META)['flags']),36)
                mesh=f.pack(META,detail='assembly')
                self.assertEqual(set(mesh),{'flags','worn'})
                self.assertTrue(all(np.isfinite(v).all() for v in mesh.values()))
                vertices=np.vstack(list(mesh.values()))
                self.assertLess(len(vertices)//3,230*w*d+240)
                # Cast across the mortar as well as down through the centres.
                x,y=np.meshgrid(np.linspace(.035-w/2,w/2-.035,183),
                                np.linspace(.035-d/2,d/2-.035,157))
                rays=np.c_[x.ravel(),y.ravel(),np.full(x.size,.15)]
                rays=rays@frame(.643).T+[1.37,-2.21,0]
                scene=EmbreeScene()
                surface=TriangleMesh(scene,np.ascontiguousarray(vertices[:,:3].reshape(-1,3,3),dtype='f'))
                hits=scene.run(rays.astype('f'),np.tile([0,0,-1],(len(rays),1)).astype('f'),output=1)
                self.assertTrue((hits['geomID']>=0).all())
                height=.15-hits['tfar']
                self.assertGreater(height.min(),-.025)
                self.assertLess(height.max(),.031)
                self.assertGreater(height.std(),.002)
                self.assertLess(np.mean(np.abs(height)<.0001),.1)

    def test_skewed_floor(self):
        returns=[('Trial','Splay',[[0.,-2.],[4.74,.42],[1.01,5.67],[0.,3.74]])]
        returns.append(('Trial','Narrow end',[[0.,-.85],[6.,-1.6],[4.,2.61],[0.,2.]]))
        for key,seed,poly in returns:
            with self.subTest(shape=seed):
                f=Fabric(key);far=Fabric(key,1)
                rng=f.r.getstate()
                for m in [f,far]:
                    with m.at(1.52,-.824,0,.441):splayed(m,poly,.174,stone='freestone',seed=seed)
                    self.assertEqual(len(m.hulls),0)
                self.assertEqual(rng,f.r.getstate())
                self.assertEqual(len(far.pack(META)['flags']),36)
                mesh=f.pack(META,detail='assembly')
                verts=np.vstack(list(mesh.values()))
                self.assertTrue(np.isfinite(verts).all())
                p,a,b,q=np.asarray(poly)
                area=.5*((b[0]-p[0])*(q[1]-a[1])-(b[1]-p[1])*(q[0]-a[0]))
                self.assertLess(len(verts)//3,225*area+370)
                u,v=[t.reshape(-1,1) for t in np.meshgrid(np.linspace(.014,.986,283),np.linspace(.014,.986,217))]
                P=(1-u)*((1-v)*p+v*q)+u*((1-v)*a+v*b)
                rays=np.c_[P,np.full(len(P),.15)]@frame(.441).T+[1.52,-.824,0]
                scene=EmbreeScene()
                stones=TriangleMesh(scene,np.ascontiguousarray(mesh['freestone'][:,:3].reshape(-1,3,3),dtype='f'))
                bed=TriangleMesh(scene,np.ascontiguousarray(mesh['flags'][:,:3].reshape(-1,3,3),dtype='f'))
                hits=scene.run(rays.astype('f'),np.tile([0,0,-1],(len(rays),1)).astype('f'),output=1)
                h=.15-hits['tfar']
                self.assertTrue((hits['geomID']>=0).all())
                self.assertGreater(h.min(),-.025)
                self.assertLess(h.max(),.025)
                self.assertGreater(h.std(),.002)
                self.assertGreater((hits['geomID']==0).mean(),.88)
                self.assertLess((hits['geomID']==0).mean(),.99)

    def test_invalid_polygon(self):
        for poly in ([(0,0),(1,1),(1,-1),(0,-1)],[(0,0),(1,1),(1,-1),(0,1)],
                     [(0,0),(1,0),(1,1)],[(0,0),(1,0),(1,1),(0,float('nan'))],
                     [(0,0),(1,0),(1,0),(0,1)]):
            with self.assertRaises(ValueError):splayed(Fabric('FloorTrial'),poly,.174)

    def test_limits(self):
        for options in (dict(camber=lambda x,y:.06),dict(pitch=(0,.65)),
                        dict(stone='flags'),dict(pitch=(float('nan'),.62))):
            with self.assertRaises(ValueError):
                floor(Fabric('FloorTrial'),2,2,.3,**options)

    def test_first_landing_has_one_walking_surface(self):
        import breach
        for lod in (0,1):
            f=Fabric('KeepWard',lod)
            breach.watch(f)
            # The ground-floor landing and floor once occupied the same
            # plane. Count all upward faces under a point in the doorway,
            # since testing only the nearest hit misses coincident triangles.
            parts=f.pack(META,detail='assembly')
            tri=np.vstack(list(parts.values()))[:,:3].astype(float).reshape(-1,3,3)
            a,b,c=tri.transpose(1,0,2)
            u,v=b-a,c-a
            det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
            ids=np.flatnonzero(det>1e-10)
            x,y=1.7617667-a[ids,0],-1.9575562-a[ids,1]
            p=(x*v[ids,1]-y*v[ids,0])/det[ids]
            q=(u[ids,0]*y-u[ids,1]*x)/det[ids]
            z=a[ids,2]+p*u[ids,2]+q*v[ids,2]
            hits=z[(p>=0)&(q>=0)&(p+q<=1)&(np.abs(z)<.08)]
            self.assertTrue(len(hits))
            self.assertLess(abs(hits.max()),.025)
            self.assertEqual(np.count_nonzero(hits>hits.max()-.0005),1)


if __name__=='__main__':
    unittest.main()
