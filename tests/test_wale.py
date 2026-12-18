"""Ship strip seats, through-head fixings and the envelope of a served pile."""
import sys
from pathlib import Path
from collections import Counter
from unittest import TestCase
from unittest.mock import patch
import numpy as np
for rel in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/rel))
import boats,polish,estuary
from fabric import Fabric
from uvpack import pack_uv


def cast(vertices,origins,directions):
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(vertices[:,:3].reshape(-1,3,3)))
    query=scene.run(np.asarray(origins,'f'),np.asarray(directions,'f'),output=1)
    assert (query['geomID']>=0).all()
    return query['tfar']


class HullSeats(TestCase):
    def test_panel_diagonal(self):
        points=np.array([(0.,0.,0.),(0.,0.,1.),(1.,.5,1.),(1.,0.,0.)])
        for s,y in [(1,.125),(-1,0)]:
            p,n=boats._panel(points,s,.25,.68)
            np.testing.assert_allclose(p,[.25,y,.68])
            self.assertGreater(s*n[1],.7)

    def test_hull(self):
        lib={}
        boats.register_parts(lib)
        for name in ('Coaster','Lighter'):
            f=Fabric(name,profile='game')
            with patch.object(boats,'_wave',wraps=boats._wave) as strip,patch.object(polish,'stud',wraps=polish.stud) as stud,patch.object(boats,'binding',wraps=boats.binding) as wraps:
                lib[name](f)
            self.assertEqual(len(stud.call_args_list),288)
            self.assertEqual(len(strip.call_args_list),44)
            meta={k:[1.] for k in f.faces}
            meta.update(drift=[1.93],cedar=[.91],oak=[.91],endgrain=[.368],cord=[.471])
            mesh=f.pack(meta)
            self.assertLess(sum(len(v)//3 for v in mesh.values()),44000)
            # Both cut rings of every binding must finish inside the stock
            # even where relief moves the rope outward and timber inward.
            cord=mesh['cord'][:,:3]
            ends=[]
            for entry in wraps.call_args_list:
                x,y,z=entry.args[1:4]
                offset=cord-[x,y,z]
                r=np.linalg.norm(offset[:,:2],axis=1)
                ends_in_z=abs(abs(offset[:,2]-.066)-.066)<.006
                points=np.unique(cord[(r>.071)&(r<.104)&ends_in_z],axis=0)
                self.assertEqual(len(points),40)
                outward=points-[x,y,z]
                outward[:,2]=0
                outward/=np.linalg.norm(outward,axis=1,keepdims=True)
                ends.append((points,outward))
            self.assertEqual(len(ends),12)
            root,outward=np.concatenate(ends,axis=1)
            seat=.021-cast(mesh['drift'],root+.021*outward,-outward)
            self.assertGreater(seat.min(),.002)
            wood=np.vstack([mesh[m] for m in ('oak','cedar','redcedar','drift')])
            start,end=np.array([entry.args[2:4] for entry in stud.call_args_list]).transpose(1,0,2)
            n=end-start
            n/=np.linalg.norm(n,axis=1,keepdims=True)
            skin=cast(wood,end,-n)
            crown=cast(mesh['iron'],end+.004*n,-n)
            back=cast(mesh['iron'],start-.004*n,n)
            self.assertGreater((skin+.004-crown).min(),.005)
            self.assertGreater((.033-skin-back).min(),.008)
            # The high bronze crest must project on one side of the planking
            # and have purchase on its other side throughout every wave.
            rays=[]
            for entry in strip.call_args_list:
                _,q,s=entry.args
                for t in np.linspace(.025,.975,31):
                    center,_=boats._panel(q,s,t,(.162+.092*np.sin(2*np.pi*t))/.349)
                    rays.append([center,[0.,s,0.]])
            p,y=np.array(rays).transpose(1,0,2)
            skin=cast(mesh['redcedar'],p+.11*y,-y)
            back=cast(mesh['bronze'],p-.049*y,y)
            front=cast(mesh['bronze'],p+.11*y,-y)
            self.assertGreater((.159-skin-back).min(),.004)
            self.assertGreater((skin-front).min(),.010)

    def test_binding(self):
        f=Fabric('Binding',profile='game')
        estuary.binding(f,0,0,.221,.114,seat=.094)
        v=f.pack({'cord':[.471]})['cord']
        self.assertLess(len(v)//3,530)
        self.assertGreater(pack_uv(v[:,6:].reshape(-1,3,2),'Binding'),0.)
        _,indices=np.unique(v[:,:3],axis=0,return_inverse=True)
        t=indices.reshape(-1,3)
        edges=Counter(zip(t.ravel(),t[:,[1,2,0]].ravel()))
        self.assertTrue(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()))
