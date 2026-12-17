"""Check texture registration and metric bevels in the native and game charts."""
from pathlib import Path
import sys
import unittest
import numpy as np

root=Path(__file__).resolve().parents[1]
for folder in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(root/folder))
from fabric import Fabric
from uvpack import area2,pack_uv
from signpaint import HALF,facing


class BoardWitness(unittest.TestCase):
    def test_surface_pitch(self):
        for key,col in (('MarkTopal',0),('MarkInn',1)):
            for lod in (0,1):
                for profile in ('source','game'):
                    with self.subTest(key=key,lod=lod,profile=profile):
                        f=Fabric(key,lod,profile=profile)
                        facing(f,col)
                        a=f.pack({'signpaint':[4*HALF,35,.1]})['signpaint']
                        if profile=='game':
                            self.assertLessEqual(len(a)//3,80 if lod else 4240)
                        p=a[:,:3].astype(float).reshape(-1,3,3)
                        tri=np.linalg.qr((p[:,1:]-p[:,:1]).transpose(0,2,1),mode='r').transpose(0,2,1)
                        uv=a[:,6:].copy().reshape(-1,3,2)
                        uv[:,:,1]=1-uv[:,:,1]
                        winding=area2(uv)
                        game=uv.copy()
                        pack_uv(game,key)
                        game=game.astype('f2').astype('f')
                        self.assertTrue((winding*area2(game)>0).all())
                        err=(game-uv+.5)%1-.5
                        self.assertLess(float(np.max(abs(err)))*2048,.251)
                        for u in (uv,game):
                            j=np.linalg.solve(tri,(u[:,1:]-u[:,:1])*(4*HALF))
                            s=np.linalg.svd(j,compute_uv=False)
                            self.assertGreaterEqual(np.min(np.minimum(s[:,1],1/s[:,0])),.65)


if __name__=='__main__':
    unittest.main()
