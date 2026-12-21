"""Exterior forge stock. Checks run without maps, a game checkout or placement."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/thornmarsh','kits/arnesian','review'):
    sys.path.append(str(ROOT/folder))
from clearance import triangles, EPS
from fabric import Fabric, frame
import forge

META=json.loads((ROOT/'kits/materials/scales.json').read_text())
SIZE=np.array([1.807,1.240,1.595])


def sample(level, width, *, seed=17, painted=True):
    f=Fabric('ForgeCheck',level,profile='game')
    with f.at(2,3,0,np.pi/2):
        forge.surround(f,width,seed=seed,painted=painted)
    parts=f.pack(META)
    rows=np.concatenate(list(parts.values()))
    if not np.isfinite(rows).all():
        raise ValueError('Invalid stream')
    return f,parts,((rows[:,:3]-[2,3,0])@frame(np.pi/2)).reshape(-1,3,3)


class ForgeTests(unittest.TestCase):
    def test_limits(self):
        for width in (2.05,2.47,np.nan,np.inf):
            f=Fabric('Invalid')
            with self.assertRaises(ValueError):
                forge.surround(f,width)
            self.assertFalse(f.faces or f.sockets or f.hulls)

    def test_station_and_pad(self):
        for width in (2.06,2.46):
            near=None
            for level in (0,1):
                f,parts,mesh=sample(level,width)
                self.assertLess(len(mesh),(9800,2300)[level])
                self.assertEqual(len(f.hulls),15)
                self.assertEqual([s[0] for s in f.sockets],['drain','drain','flue','forge'])
                np.testing.assert_allclose(f.sockets[-1][1:],[3.623,3,0,np.pi/2])
                np.testing.assert_allclose(f.sockets[-2][1:],[2.1675,3,3.527,np.pi/2])
                if near:
                    self.assertEqual(f.hulls,near.hulls)
                    self.assertEqual(f.sockets,near.sockets)
                near=f
                def hit(x,y):
                    return triangles(mesh-[x,y,SIZE[2]/2],SIZE/2-EPS).any()
                for y in (-1.623,-1.4):
                    self.assertFalse(hit(0,y))
                    self.assertTrue(hit(-.41,y))
                    self.assertTrue(hit(.41,y))
                self.assertTrue(hit(0,-.84))
                # Side test at nominal depth intersects the foot only if
                # its pad extends far enough. The central paving meets z=0.
                top=triangles(mesh-[0,-1.52,0],np.array([.895,.726,.0001]))
                self.assertTrue(top.any())
                np.testing.assert_allclose(mesh[top,:,2],0,atol=1e-6)
                self.assertFalse(triangles(mesh-[0,-1.238,2.1],np.array([.53,.241,.19])).any())
                self.assertFalse(triangles(mesh-[0,-.433,2.21],np.array([.17,.023,1.42])).any())

    def test_variant(self):
        for level in (0,1):
            f,base,_=sample(level,2.2)
            same,repeat,_=sample(level,2.2)
            other,bare,_=sample(level,2.2,seed=29,painted=False)
            for m,v in base.items():
                np.testing.assert_array_equal(v,repeat[m])
            self.assertEqual(f.hulls,other.hulls)
            self.assertEqual(f.sockets,other.sockets)
            self.assertTrue({'malachite','ironred'}<=base.keys())
            self.assertTrue({'malachite','ironred'}.isdisjoint(bare))
            self.assertFalse(np.array_equal(base['smoked'],bare['smoked']))


if __name__=='__main__':
    unittest.main()
