"""Checks for the isolated pocket and pointed rib, independent of the map bake."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/arnesian','review'):
    sys.path.append(str(ROOT/folder))
import buried_ribs
from clearance import triangles
from fabric import Fabric

META = json.loads((ROOT/'kits/materials/scales.json').read_text())


def build(fn, level, **kw):
    f = Fabric('RibProbe',lod=level,profile='game')
    with f.at(1.5,3,.25,np.pi/2):
        fn(f,**kw)
    mesh=np.concatenate(list(f.pack(META).values()))
    if not np.isfinite(mesh).all():
        raise ValueError('Non-finite mesh')
    return f,mesh


class BuriedStock(unittest.TestCase):
    def test_limits_before_output(self):
        for fn,kw in ((buried_ribs.rib,dict(span=1.9)),(buried_ribs.rib,dict(depth=np.inf)),
                      (buried_ribs.niche,dict(sill=.45)),(buried_ribs.niche,dict(spring=np.nan)),
                      (buried_ribs.niche,dict(wear=-.1))):
            f=Fabric('InvalidPocket')
            with self.assertRaises(ValueError):
                fn(f,**kw)
            self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_second_rib(self):
        for level in (0,1):
            f,data=build(buried_ribs.rib,level,span=2.55,spring=2.26,rise=1.43,depth=.55)
            self.assertEqual([s[0] for s in f.sockets],['rib_bed','rib_bed','rib_crown'])
            np.testing.assert_allclose(f.sockets[-1][1:],[1.5,3,4.278,np.pi/2])
            self.assertEqual(len(f.hulls),14)
            self.assertLess(len(data)//3,(8000,1700)[level])
            xyz=data[:,:3].reshape(-1,3,3)
            # The mitre must reach the shared crown datum at both distances.
            self.assertLess(abs(xyz[:,:,2].max()-4.278),.006)
            for offset in [(0,0,0),(0,.425,0),(0,0,.98)]:
                mesh=xyz-np.add([1.5,3,1.418],offset)
                self.assertEqual(triangles(mesh,np.array([.84,.9,1.167])).any(),any(offset))
            if level:
                self.assertEqual(f.sockets,first.sockets)
                self.assertEqual(f.hulls,first.hulls)
            first=f

    def test_recess(self):
        for level in (0,1):
            f,v=build(buried_ribs.niche,level,width=2.45,sill=.765,spring=1.43)
            self.assertEqual(len(f.hulls),6)
            self.assertEqual(len(f.sockets),1)
            self.assertEqual(f.sockets[0][0],'sill')
            np.testing.assert_allclose(f.sockets[0][1:],[1.871,2.723,1.02,np.pi/2])
            self.assertLess(len(v)//3,(6500,1500)[level])
            mesh=v[:,:3].reshape(-1,3,3)
            # A small gauge rests off the central joint and in front of the relief.
            for z in (1.032,.988):
                shape=mesh-np.array([1.871,2.723,z+.115])
                self.assertEqual(triangles(shape,np.array([.113,.113,.115])).any(),z<1.02)
            if level:
                self.assertEqual(f.hulls,first.hulls)
                self.assertEqual(f.sockets,first.sockets)
            first=f

    def test_seed_preserves_interfaces(self):
        fn=buried_ribs.rib
        a,x=build(fn,0,seed=29)
        b,y=build(fn,0,seed=29)
        c,z=build(fn,0,seed=71)
        np.testing.assert_array_equal(x,y)
        self.assertFalse(np.array_equal(x,z))
        self.assertEqual(a.hulls,c.hulls)
        self.assertEqual(a.sockets,c.sockets)


if __name__=='__main__':
    unittest.main()
