"""Closed seats, recessed taper, sampled crown contact and placement invariants."""
import json,sys,unittest
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
from bearing_stock import core, pad, springer

class Bearings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        meta=ROOT/'kits/materials/scales.json'
        if not meta.exists():meta=Path('materials/index.json')
        cls.meta=json.loads(meta.read_text())

    def test_solid(self):
        surface=lambda x,y:1.9-.36*y-.08*x*x
        for profile,level in [('game',0),('source',0),('game',1)]:
            for kind,op,limit in [
                    ('taper',lambda f:core(f,.61,.63,.38,2.25,batter=.076,knee=1.43),48),
                    ('flat',lambda f:pad(f,.78,.78,-.055,.041),64),
                    ('shoulder',lambda f:springer(f,.502,.522,1.32,surface,offset=(.04,.082)),384)]:
                with self.subTest(profile=profile,level=level,kind=kind):
                    f=Fabric('Masonry',level,profile=profile)
                    op(f)
                    self.assertFalse(f.hulls or f.sockets)
                    mesh=f.pack(self.meta,detail='assembly')
                    v=np.vstack(list(mesh.values()))
                    self.assertTrue(np.isfinite(v).all())
                    xyz,idx=np.unique(v[:,:3],axis=0,return_inverse=True)
                    idx=idx.reshape(-1,3)
                    edges=np.stack((idx,np.roll(idx,1,axis=1)),axis=2).reshape(-1,2)
                    unique,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
                    self.assertTrue((counts==2).all())
                    self.assertEqual(len(xyz)-len(unique)+len(idx),2)
                    self.assertEqual(set(map(tuple,edges)),set(map(tuple,edges[:,::-1])))
                    if profile=='game':self.assertLessEqual(len(idx),limit)
                    if kind=='taper':
                        x,y,z=xyz.T
                        reach=.076*np.clip((1.43-z)/(1.43-.38),0.,1.)
                        self.assertLess((np.abs(x)-reach).max(),.285)
                        self.assertLess((np.abs(y)-reach).max(),.295)
                        self.assertGreater(np.abs(x[z<.45]).max(),.338)
                    elif kind=='shoulder':
                        a,b,c=xyz[idx].transpose(1,0,2)
                        N=np.cross(b-a,c-a)
                        cap=(N[:,2]>.75*np.linalg.norm(N,axis=1))
                        cap&=xyz[idx][:,:,2].min(axis=1)>1.64
                        x,y,z=xyz[idx[cap]].reshape(-1,3).T
                        self.assertGreater(len(x),8)
                        self.assertGreater(np.min(z-surface(x,y)),.016)
                        self.assertLess(np.max(z-surface(x,y)),.049)
                    else:
                        self.assertLess(xyz[:,2].min(),-.045)
                        self.assertGreater(xyz[:,2].max(),.034)

    def test_reject(self):
        f=Fabric('Invalid')
        with self.assertRaises(ValueError):pad(f,.7,.7,.12,.123)
        with self.assertRaises(ValueError):core(f,.61,.63,.38,2.25,batter=.076,knee=.42)
        with self.assertRaises(ValueError):core(f,.61,.63,.38,2.25,inset=.605)
        with self.assertRaises(ValueError):springer(f,.5,.5,1,lambda x,y:1.02)
        with self.assertRaises(ValueError):springer(f,.5,.5,1,lambda x,y:2,offset=(.3,0.))
        self.assertFalse(f.faces)

if __name__=='__main__':unittest.main()
