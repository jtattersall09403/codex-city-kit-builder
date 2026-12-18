"""Both faces of a wet shoot must occupy the identical bent surface."""
from collections import Counter
from math import ceil
from pathlib import Path
import random
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review'):
    sys.path.append(str(ROOT/sub))
from fabric import Fabric
from breach import seep


def oriented(a,b,c):
    return min((a,b,c),(b,c,a),(c,a,b))


class WetShoot(unittest.TestCase):
    def test_exact_reverse_pairs(self):
        for profile in ('game','source'):
            for sign,depth,yaw in ((-1,.822,0.),(1,1.43,1.181)):
                with self.subTest(profile=profile,sign=sign):
                    f=Fabric('KeepWard',profile=profile)
                    with f.at(.91,.73,1.3,yaw):
                        seep(f,random.Random(5),3.2,sign*1.738,.87,depth,sign)
                    v=f.pack({'moss':[1.]},detail='site')['moss'].reshape(-1,3,8)
                    self.assertTrue(np.isfinite(v).all())
                    if profile=='game':
                        self.assertEqual(len(v),4*(1+3*max(2,ceil(depth/.115))))
                    self.assertGreater(len(v),0)
                    p=v[:,:,:3].astype(float)
                    ids=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3)
                    faces=Counter(oriented(*t) for t in ids)
                    reverse=Counter(oriented(*t) for t in ids[:,::-1])
                    self.assertEqual(sum((faces-reverse).values()),0)
                    self.assertEqual(max(faces.values()),1)
                    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                    self.assertTrue(((n*v[:,:,3:6].mean(axis=1)).sum(axis=1)>0).all())
                    self.assertTrue((abs(np.linalg.det(np.diff(v[:,:,6:],axis=1)))>0).all())

    def test_far_omits_shoot(self):
        f=Fabric('KeepWard',1,profile='game')
        rng=random.Random(5)
        before=rng.getstate()
        seep(f,rng,3.2,1.738,.87,.822)
        self.assertNotIn('moss',f.faces)
        self.assertEqual(before,rng.getstate())


if __name__=='__main__':
    unittest.main()
