"""Check both sides of the pleated awning, including post-burial visibility."""
import os,sys,unittest,json
from pathlib import Path
from collections import Counter
from unittest.mock import patch
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(__file__).resolve().parents[1]
for rel in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/rel))
from fabric import Fabric
from fittings import hood
import fibre_stock,solids


def mesh_triangles(group):
    return np.concatenate([v[:,:3].reshape(-1,3,3) for v in group.values()])


def stations():
    """Obliques, top, underside, both hems, roller and wall sockets."""
    samples=[]
    for x in (-1.,0.,1.):
        for z in (-1.,1.):
            axis=np.array([x,-1.,z])
            axis/=np.linalg.norm(axis)
            side=np.cross(axis,[0,0,1.])
            side/=np.linalg.norm(side)
            up=np.cross(side,axis)
            i,j=np.mgrid[-1.75:1.75:241j,-1.06:1.06:151j]
            points=np.array([0,-.63,-.35])+side*i.reshape(-1,1)+up*j.reshape(-1,1)
            samples.append((points+axis*4.,np.broadcast_to(-axis,points.shape)))
    return tuple(np.ascontiguousarray(np.concatenate(v),'f') for v in zip(*samples))


class Awning(unittest.TestCase):
    def test_developed_strip(self):
        for profile in ('game','source'):
            f=Fabric('Shade')
            f.profile=profile
            with patch.object(fibre_stock,'skin') as capture:
                hood(f)
            rows=capture.call_args.args[1]
            v=np.asarray([[row[0] for row in strip] for strip in rows])
            w=np.asarray([[row[1] for row in strip] for strip in rows])
            pitch=(len(v)-1)//11
            crease=v[:,3 if profile=='game' else 6,2]
            relief=(crease[::pitch][:-1]+crease[::pitch][1:])/2-crease[pitch//2::pitch]
            self.assertGreater(relief.min(),.009)
            self.assertGreater(np.min(np.linalg.norm(v-w,axis=2)),.004)
            self.assertGreater(np.ptp(v[:,-1,2]),.04)
            self.assertGreater(np.min(v[:,0,2]-v[:,-1,2]),.78)
            self.assertLess(np.max(v[:,-1,1]),-1.19)

    def test_closed_until_opaque(self):
        checkout=ROOT/'kits/materials/scales.json'
        if not checkout.exists():checkout=Path(sys.modules['fabric'].__file__).resolve().parents[1]/'materials/index.json'
        scales=json.loads(checkout.read_text())
        with patch.dict(os.environ,{'KEEP_BURIED':'1','MASTER':'','SURFACE_DETAIL':'assembly'}):
            ray=stations()
            for profile in ('game','source'):
                f=Fabric('Shade')
                f.profile=profile
                hood(f)
                full=f.pack(scales)
                p=mesh_triangles({k:full[k] for k in ('madder','straw')})
                _,ids=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
                ids=ids.reshape(-1,3)
                edges=Counter(zip(ids.ravel(),ids[:,[1,2,0]].ravel()))
                self.assertTrue(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()))
                self.assertGreater(np.linalg.det(p-p.mean(axis=(0,1))).sum(),0.)
                reduced=solids.exterior(full)
                def cast(group):
                    scene=EmbreeScene()
                    keep=TriangleMesh(scene,mesh_triangles(group).copy())
                    hit=scene.run(*ray,output=1)
                    return np.where(hit['geomID']>=0,hit['tfar'],10.)
                before,after=cast(full),cast(reduced)
                self.assertGreater(np.count_nonzero(before<10),20000)
                np.testing.assert_allclose(before,after,atol=1.e-5,rtol=0)


if __name__=='__main__':unittest.main()
