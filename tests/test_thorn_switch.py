"""Atlas cut controls for nested radii, feature masks and installed stock."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for d in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'tools','review'):
    sys.path.insert(0,str(ROOT/d))

import switch_trial as trial


class TestSwitch(unittest.TestCase):
    def test_belvedere(self):
        from base_stock import lib
        from fabric import Fabric
        from grainwall import belvedere
        import json
        from collections import Counter
        scales=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        for level in (0,1):
            a,b=[Fabric('Belvedere',level,profile='game') for _ in range(2)]
            lib['Belvedere'](a)
            belvedere(b)
            self.assertFalse(hasattr(b,'distant_ceramic'))
            self.assertEqual(a.hulls,b.hulls)
            self.assertEqual(a.sockets,b.sockets)
            old,new=a.pack(scales),b.pack(scales)
            if level==0:
                self.assertEqual(old.keys(),new.keys())
                for key in old:
                    np.testing.assert_array_equal(old[key],new[key])
                continue
            self.assertIn('umber',old)
            self.assertIn('clay',old)
            self.assertNotIn('umber',new)
            self.assertNotIn('clay',new)
            self.assertIn('fired',new)
            self.assertIn('smoked',new)
            def xyz(data):
                return Counter(face.tobytes() for q in data.values()
                               for face in q[:,:3].reshape(-1,3,3))
            self.assertEqual(xyz(old),xyz(new))

    def test_union(self):
        p=np.array([[-1,0,0],[1,0,0]])
        for near,far in ((p,p*2),(2*p,p)):
            c,r=trial.sphere(near,far)
            np.testing.assert_array_equal(c,[0,0,0])
            self.assertEqual(r,2)
        c,r=trial.sphere(p,p+[4,0,0])
        np.testing.assert_array_equal(c,[2,0,0])
        self.assertEqual(r,3)

    def test_boundary(self):
        c,r=np.array([1,2,3]),10
        eye,_,f=trial.pose((c,r),[3,4],[1,2,5],1.65,43)
        self.assertAlmostEqual(np.linalg.norm(eye-c)-r,43)
        self.assertAlmostEqual(f*trial.W,trial.FOCAL*trial.FULL)
        with self.assertRaises(ValueError):
            trial.pose((c,r),[0,1],[1,2,5],60,43)

    def test_common(self):
        near=np.array([[255,7,0],[255,0,0]],'u1')
        far=np.array([[253,7,1],[0,255,255]],'u1')
        a,b=np.array([1,1],bool),np.array([1,0],bool)
        stats=trial.measure(near,far,a,b)
        self.assertEqual(stats['rgbShift'],[-2,0,1])
        self.assertEqual(stats['mae'],1)
        with self.assertRaises(ValueError):
            trial.measure(near,far,~b,b)


if __name__=='__main__':
    unittest.main()
