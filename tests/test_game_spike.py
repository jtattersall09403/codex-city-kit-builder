"""Actual game spike budgets, paired section fit and deck contact."""
import unittest,sys
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(__file__).resolve().parents[1]
for d in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.append(str(ROOT/d))
from fabric import Fabric
from polish import spike_profile
from uvpack import pack_uv
import estuary,tidal

THREE=[(-.016,.016),(.005,.017),(.010,.012)]
TWO=[(-.014,.019),(.007,.016)]

def pack(f):
    return f.pack({m:[1.] for m in f.faces},detail='assembly')

def rays(v,origins):
    scene=EmbreeScene()
    geo=TriangleMesh(scene,np.ascontiguousarray(v[:,:3].reshape(-1,3,3),'f'))
    h=scene.run(np.ascontiguousarray(origins,'f'),np.tile(np.array([0.,0.,-1.],'f'),(len(origins),1)),output=1)
    return np.where(h['geomID']>=0,origins[:,2]-h['tfar'],np.nan)

class GameSpikes(unittest.TestCase):
    def test_filter(self):
        for p in ([(0,.015),(.025,.015)],[(0,.017),(.021,.019)],
                  [(0,.017),(.004,.011)],[(0,.014),(.05,.013)],
                  [(0,.023),(.018,.019)],[(0,.017),(.012,.015),(.013,.011)],
                  [(0,.018),(.014,.02),(.017,.006)]):
            self.assertIsNone(spike_profile(p))
        self.assertEqual(spike_profile(TWO),TWO)
        cut=spike_profile(THREE)
        self.assertEqual(len(cut),4)
        self.assertEqual(cut[::3],THREE[::2])
        self.assertLess(max(r for _,r in cut),.017)
        self.assertGreater(max(r for _,r in cut),.0168)

    def test_sealed(self):
        for p,ntri in ((TWO,64),(THREE,96)):
            for phase in (0,.156):
                f=Fabric('Iron',profile='game')
                f.turn('iron',0,0,p,6,phase)
                v=pack(f)['iron']
                self.assertEqual(len(v)//3,ntri)
                self.assertTrue(np.isfinite(v).all())
                self.assertGreater(pack_uv(v[:,6:].copy().reshape(-1,3,2),'iron'),0)
                xyz,ix=np.unique(v[:,:3],axis=0,return_inverse=True)
                tri=ix.reshape(-1,3)
                e=np.c_[tri.ravel(),np.roll(tri,1,axis=1).ravel()]
                self.assertEqual(len(np.unique(e,axis=0)),len(e))
                self.assertEqual(set(map(tuple,e)),set(map(tuple,e[:,::-1])))
                self.assertGreater(np.linalg.det(xyz[tri]).sum(),0)
                self.assertEqual(len(xyz)-len(e)//2+len(tri),2)
                # The upper die surface and the stem use a single chart.
                # Match every incident corner above the underside seam.
                above=v[v[:,2]>p[0][0]+.003]
                self.assertEqual(len(np.unique(above[:,:3],axis=0)),
                                 len(np.unique(above[:,[0,1,2,6,7]],axis=0)))
                pts,indices=np.unique(above[:,:3],axis=0,return_inverse=True)
                normals=above[:,3:6]
                common=np.zeros_like(pts)
                common[indices.ravel()]=normals
                np.testing.assert_allclose(common[indices.ravel()],normals,atol=1e-5)
                # The high point sits above a genuinely relieved rim.
                cap=v.reshape(-1,3,8)
                cap=cap[cap[:,:,2].min(1)>p[0][0]+.003]
                cap=cap[(np.linalg.norm(cap[:,:,:2],axis=2)<.003).any(1)]
                corners=np.unique(cap[:,:,:3].reshape(-1,3),axis=0)
                rim=corners[np.linalg.norm(corners[:,:2],axis=1)>.003]
                self.assertEqual(len(rim),8)
                self.assertGreater(np.ptp(rim[:,2]),.00016)
            for profile,level,n,m,count in [('game',0,17,'iron',17),('source',0,6,'iron',24),
                                           ('game',1,6,'iron',5),('game',0,6,'bronze',24)]:
                # Face counts before relief isolate the authored side count
                # even where the full source retessellates small surfaces.
                f=Fabric('Iron',level,profile=profile)
                f.turn(m,0,0,p,n)
                z0=p[0][0]
                base=np.concatenate([v for v,_,_ in f.faces[m]])
                rim=base[(base[:,2]==z0)&(np.linalg.norm(base[:,:2],axis=1)>.005)]
                self.assertEqual(len(np.unique(rim,axis=0)),count)

    def test_assembled(self):
        for k,make,p,count,cost in [('Walk',tidal.walk,THREE,64,88),('Ropewalk',estuary.pier,TWO,32,56)]:
            f=Fabric(k,profile='game')
            original=f.turn
            heads=[]
            def traced(m,x,y,rows,*args,**kwargs):
                if m=='iron' and spike_profile(rows) is not None:
                    heads.append(f.org+f.R@[x,y,rows[-1][0]])
                original(m,x,y,rows,*args,**kwargs)
            f.turn=traced
            make(f)
            self.assertEqual(len(heads),count)
            v=pack(f)
            q=v['iron'].reshape(-1,3,8)
            heads=np.asarray(heads)
            nearby=np.linalg.norm(q[:,0,None,:3]-heads,axis=2).min(1)<.039
            self.assertEqual(int(nearby.sum()),cost*count)
            self.assertGreater(pack_uv(v['iron'][:,6:].copy().reshape(-1,3,2),'iron'),0)
            # One UV per position after the SSE exporter's V flip and
            # periodic quantisation. A split here also splits the tangent.
            heads_uv=q[nearby].copy()
            heads_uv[:,:,7]=1.-heads_uv[:,:,7]
            pack_uv(heads_uv[:,:,6:],k)
            corners=heads_uv.reshape(-1,8)
            _,first,ids=np.unique(corners[:,:3],axis=0,return_index=True,return_inverse=True)
            np.testing.assert_array_equal(corners[:,6:],corners[first][ids.ravel(),6:])
            # The shoulder is above actual wood, the seat below actual wood.
            origins=heads+[0,0,.025]
            wood=rays(np.concatenate((v['oak'],v['drift'])),origins)
            cap=rays(v['iron'],origins)
            self.assertTrue(np.all(np.isfinite(wood+cap)))
            self.assertGreater((cap-wood).min(),.002)
            self.assertGreater((wood-(heads[:,2]+p[0][0]-p[-1][0])).min(),.006)

if __name__=='__main__':unittest.main()
