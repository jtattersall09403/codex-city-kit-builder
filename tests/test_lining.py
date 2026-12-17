"""Validate continuous, multi-material barrel extrusions before selective burial."""
from collections import Counter
from math import cos,sin,pi
import os,sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
for part in ('review','targets/skyrim-se','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from stock_trace import TracedFabric
from lining import barrel
import uvpack
META={'ivory':[2.],'freestone':[2.]}

def sample(mode,lod,n=20,depth=5.689,radius=1.81):
    f=TracedFabric('BathInn',lod,environment='room')
    f.profile=mode
    d=tuple('ivory' if i%5 else 'freestone' for i in range(n))
    barrel(f,-4.29,2.337,radius,.653,.135,depth,d)
    report=f.finish()
    with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
        v=f.pack(META)
    return v,report

def inspect(mesh):
    d=Counter();area=0.
    for m,v in mesh.items():
        soup=v.reshape(-1,3,8)
        pts=soup[:,:,:3].astype(float)
        area+=float(np.sum(pts[:,0]*np.cross(pts[:,1],pts[:,2]))/6.)
        quant=np.rint(pts*1e5).astype(int)
        for t in quant:
            for i in range(3):d[tuple(t[i-1]),tuple(t[i])]+=1
    return d,area

class Lining(unittest.TestCase):
    def test_operator_and_closed_carrier(self):
        for mode in ('source','game'):
            for lod in (0,1):
                for n,depth,r in ((20,5.689,1.81),(12,2.71,1.456)):
                    with self.subTest(profile=mode,lod=lod,courses=n):
                        mesh,report=sample(mode,lod,n,depth,r)
                        self.assertEqual(sum(r['occurrences'] for r in report['rows']),n)
                        self.assertEqual({r['operator'] for r in report['rows']},{'barrel lining'})
                        self.assertEqual(set(mesh),set(META))
                        d,volume=inspect(mesh)
                        self.assertGreater(volume,0)
                        self.assertTrue(all(a!=b and ct==1 and d[b,a]==1 for (a,b),ct in d.items()))
                        for mat,v in mesh.items():
                            uv=v.reshape(-1,3,8)[:,:,6:].copy()
                            uv[:,:,1]=1-uv[:,:,1]
                            self.assertGreater(uvpack.pack_uv(uv,mat),0.)
                        if mode=='game' or lod:
                            self.assertEqual(sum(len(v)//3 for v in mesh.values()),8*n+4)
    def test_retained_faces_preserve_the_original_cut(self):
        for mode in ('game','source'):
            with self.subTest(mode=mode):
                f=TracedFabric('BathInn',0,environment='room')
                f.profile=mode
                def point(index,d):
                    t=index*pi/20
                    return (-4.29+(1.81+d)*cos(t),2.337+(.653+d)*sin(t))
                for j in range(20):
                    f.slab('ivory' if j%5 else 'freestone',
                           [point(j,0),point(j,.135),point(j+1,.135),point(j+1,0)],0,5.689)
                f.finish()
                with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
                    original=f.pack(META)
                stitched,_=sample(mode,0)
                for mat,v in stitched.items():
                    old=Counter(t.tobytes() for t in original[mat].reshape(-1,3,8))
                    new=Counter(t.tobytes() for t in v.reshape(-1,3,8))
                    self.assertFalse(new-old)
                    self.assertTrue(old-new)

    def test_seat_respects_crosswall_after_dressing(self):
        # The outer right bearing should stay behind the dry face even
        # with the independent displacement fields used for brick and stone.
        for profile in ('game','source'):
            for lod in (0,1):
                f=TracedFabric('BathInn',lod,environment='room')
                f.profile=profile
                course=['ivory' if i%5 else 'freestone' for i in range(20)]
                barrel(f,-4.29,2.337,1.81,.653,.135,5.689,course,right_bed=.257/2-.014)
                raw=np.vstack([p for group in f.faces.values() for p,_,_ in group])
                self.assertAlmostEqual(raw[:,0].max(),-2.48+.257/2-.014)
                self.assertLess(np.linalg.norm(raw-[-2.48,-5.689/2,2.337],axis=1).min(),1e-10)
                f.finish()
                with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
                    mesh=f.pack(META)
                seam,volume=inspect(mesh)
                self.assertGreater(volume,0)
                self.assertTrue(all(a!=b and ct==1 and seam[b,a]==1 for (a,b),ct in seam.items()))
                self.assertLess(max(v[:,0].max() for v in mesh.values()),-2.48+.257/2-.008)
                for mat,v in mesh.items():
                    uv=v.reshape(-1,3,8)[:,:,6:].copy()
                    uv[:,:,1]=1-uv[:,:,1]
                    self.assertGreater(uvpack.pack_uv(uv,mat),0.)
        with self.assertRaises(ValueError):
            barrel(f,0,2,1,.6,.13,2.2,['ivory']*6,right_bed=-.01)

    def test_springing_and_crown(self):
        f=TracedFabric('Vault',0,environment='room')
        barrel(f,0.,2.337,1.81,.653,.135,5.689,['ivory']*20)
        v=np.vstack([p for p,q,s in f.faces['ivory']])
        for i in (0,10,20):
            for d in (0,.135):
                for y in (-5.689/2,5.689/2):
                    p=[(1.81+d)*cos(i*pi/20),y,2.337+(.653+d)*sin(i*pi/20)]
                    self.assertLess(np.linalg.norm(v-p,axis=1).min(),1e-10)
        self.assertFalse(f.hulls or f.sockets)
        with self.assertRaises(ValueError):
            barrel(f,0,2,1,.6,.13,2.2,['ivory'])
if __name__=='__main__':unittest.main()
