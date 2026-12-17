"""Fired floors must not inherit the steep bevel lighting across the crown."""
import unittest
from pathlib import Path
import sys,os
from unittest.mock import patch
import numpy as np
root=Path(__file__).resolve().parents[1]
for d in ('kits/core','kits/blackwood','kits/materials','targets/skyrim-se'):
    sys.path.insert(0,str(root/d))
from fabric import Fabric
from pavers import paver
from uvpack import pack_uv

class Paver(unittest.TestCase):
    def test_crowns(self):
        for profile in ('source','game'):
            f=Fabric('SmithyShop',profile=profile)
            rng=np.random.default_rng(189)
            for i in range(72):
                with f.at(i,0,0,rng.uniform(-3.14,3.14)):
                    paver(f,'smoked',0,0,-.031,rng.uniform(.16,.69),rng.uniform(.22,.638),.077,.008)
            with patch.dict(os.environ,KEEP_BURIED='1'):
                mesh=f.pack({'smoked':[1.283]})['smoked']
            tri=mesh.reshape(-1,3,8)
            self.assertTrue(np.isfinite(tri).all())
            self.assertGreater(pack_uv(tri[:,:,6:],'pavement'),0)
            if profile=='game':self.assertLess(len(tri),70*72)
            # Exact two-sided closure on all joints except the intentionally buried back.
            xyz,idx=np.unique(mesh[:,:3],axis=0,return_inverse=True)
            ids=idx.reshape(-1,3)
            e=np.stack([ids,np.roll(ids,-1,axis=1)],axis=-1).reshape(-1,2)
            self.assertTrue((e[:,0]!=e[:,1]).all())
            k,n=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
            self.assertEqual(n.max(),2)
            self.assertLess(xyz[k[n==1],2].max(),-.05)
            q=tri[:,:,:3]
            ng=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
            l=np.linalg.norm(ng,axis=1)
            self.assertGreater(l.min(),1.e-10)
            crown=ng[:,2]/l>.992
            self.assertLess(np.mean(tri[crown,:,5]<np.cos(np.deg2rad(10))),.001)
    def test_anchor(self):
        f=Fabric('Test',profile='game')
        f.box('basalt',0,0,-.152,4,2,.282,hit=True)
        rng=f.r.getstate()
        paver(f,'fired',0,0,-.031,.544,.512,.077)
        self.assertEqual(f.r.getstate(),rng)
        self.assertEqual(len(f.hulls),1)
        self.assertEqual(set(f.pack({'basalt':[2.],'fired':[1.283]})),{'fired','basalt'})
        for args in ((0,.4,.05),(.4,.4,.006),(.5,np.nan,.04)):
            with self.assertRaises(ValueError):paver(f,'fired',0,0,0,*args)
if __name__=='__main__':unittest.main()
