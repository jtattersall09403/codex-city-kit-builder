"""Metal stock production checks. Use a grille and a counter as the physical test rigs."""
from pathlib import Path
import sys, unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for d in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/d))
from fabric import Fabric
from polish import loop, stud
from uvpack import pack_uv
import smithy, fittings, records

def stock(f):
    return f.pack({m:[1.] for m in f.faces},seal=True)

class MetalGrille(unittest.TestCase):
    def test_game_hardware_budget(self):
        a,b=Fabric('SmithyShop',profile='game'),Fabric('SmithyShop',profile='source')
        for f in (a,b):smithy.shop(f)
        self.assertEqual(a.hulls,b.hulls)
        self.assertEqual(a.sockets,b.sockets)
        self.assertEqual(set(a.faces),set(b.faces))
        self.assertEqual(a.r.getstate(),b.r.getstate())
        packed=stock(a)
        nverts=tris=0
        for m in ('iron','bronze'):
            v=packed[m]
            self.assertLessEqual(len(v),60000)
            self.assertTrue(np.isfinite(v).all())
            self.assertGreater(pack_uv(v[:,6:].reshape(-1,3,2),m),0)
            nverts+=len(np.unique(v,axis=0))
            tris+=len(v)//3
        self.assertLess(tris,13000)
        self.assertLess(nverts,16000)

    def test_loop_welds(self):
        f=Fabric('SmithyShop',profile='game')
        for j in range(-3,4):
            fittings.hoop(f,.37*j,-.004,2.74,.066,.014,'bronze')
        v=stock(f)['bronze']
        self.assertLessEqual(len(v)//3,7*300)
        # A lapped UV at the chart break must not split the highlight.
        self.assertEqual(len(np.unique(v[:,:3],axis=0)),len(np.unique(v[:,:6],axis=0)))

    def test_chased_sheet(self):
        f=Fabric('SmithyShop',profile='game')
        smithy.rosette(f,0,-.265,.536,.149)
        v=stock(f)['bronze']
        # The rivet is separately charted. Check the petal fields beyond it.
        petals=v[np.linalg.norm(v[:,[0,2]]-[0,.536],axis=1)>.035]
        self.assertEqual(len(np.unique(petals[:,:3],axis=0)),
                         len(np.unique(petals[:,[0,1,2,6,7]],axis=0)))

    def test_bell_shank(self):
        for profile in ('game','source'):
            f=Fabric('SessionBell',profile=profile)
            records.rivet(f,0,-.357,2.158,.023,'bronze')
            v=stock(f)['bronze']
            self.assertGreater(v[:,1].max(),-.350)
            self.assertAlmostEqual(v[:,1].min(),-.364,delta=.002)
if __name__=='__main__':unittest.main()
