"""Small drawn bars, one-faced straps and compact studs."""
from pathlib import Path
import sys
import unittest

import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('targets/skyrim-se','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
from metalstock import strap,square
from polish import stud
from uvpack import pack_uv


class ForgeStock(unittest.TestCase):
    def stock(self,op,material='iron',budget=28):
        f=Fabric('Rolled',profile='game')
        rng=f.r.getstate()
        op(f)
        self.assertEqual(f.r.getstate(),rng)
        v=f.pack({material:[1.]})[material]
        self.assertLessEqual(len(v)//3,budget)
        self.assertGreater(pack_uv(v[:,6:].copy().reshape(-1,3,2),'Rolled'),0.)
        p,k=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
        tri=k.reshape(-1,3)
        self.assertGreater(np.linalg.det(p[tri]-p.mean(axis=0)).sum(),0.)
        edges=np.stack((tri,np.roll(tri,1,axis=1)),axis=2).reshape(-1,2)
        self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
        self.assertTrue((np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all())
        return v

    def test_rolled_bar(self):
        for face in (-3,-2,-1,1,2,3):
            for collar in (True,False):
                def piece(f):
                    strap(f,'iron',0,0,1.48,.218,.047,.094,.007,
                          face=face,collar=collar)
                self.stock(piece,budget=28 if collar else 20)

    def test_muntin(self):
        self.stock(lambda f:square(f,'iron',(-.141,.214,1.02),
                                   (.141,.214,1.486),.010),budget=12)

    def test_seated_stud(self):
        for width,end in ((.019,-.029),(.036,-.036)):
            v=self.stock(lambda f:stud(f,'bronze',(0,0,0),(0,end,0),
                                      width,compact=True),'bronze',60)
            self.assertAlmostEqual(v[:,1].min(),end,delta=.001)
            self.assertAlmostEqual(v[:,1].max(),0.,delta=.001)


if __name__=='__main__':
    unittest.main()
