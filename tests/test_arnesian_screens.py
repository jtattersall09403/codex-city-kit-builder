"""Mounted rush stock. These checks need no texture bake or game files."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/arnesian','review'):
    sys.path.append(str(ROOT/folder))
from clearance import triangles
from fabric import Fabric
from screens import blind

META = json.loads((ROOT/'kits/materials/scales.json').read_text())


def sample(level=0, width=1.4, drop=.985, seed=17, wear=.7, rotated=False):
    f = Fabric('ArnesianBlind',level,profile='game')
    with f.at(3,4,2.18,np.pi/2) if rotated else f.at():
        blind(f,width,drop,seed=seed,wear=wear)
    return f,f.pack(META)


class ArnesianScreens(unittest.TestCase):
    def test_validate_before_emission(self):
        for bad in (dict(width=.81),dict(width=1.95),dict(drop=.6),dict(drop=2.),
                    dict(seed=np.nan),dict(wear=np.inf),dict(wear=-1)):
            f = Fabric('Invalid')
            with self.assertRaises(ValueError):
                blind(f,**bad)
            self.assertFalse(f.hulls or f.sockets or f.faces)

    def test_static_cost_and_route(self):
        for level,limit in ((0,5400),(1,1010)):
            f,groups = sample(level)
            self.assertEqual(set(groups),{'cedar','endgrain','bronze','cord','rush'})
            self.assertEqual(len(f.hulls),5)
            mesh = np.concatenate(list(groups.values()))[:,:3].reshape(-1,3,3)
            self.assertLessEqual(len(mesh),limit)
            self.assertFalse(triangles(mesh-[0,-.81,-.84],np.array([.75,.45,1.1])).any())
            self.assertTrue(triangles(mesh-[0,-.71,-.84],np.array([.75,.45,1.1])).any())

    def test_scaled_jambs_and_lod(self):
        for width,drop,wear in [(.85,.64,0),(1.85,1.9,1)]:
            a,near = sample(0,width,drop,23,wear,True)
            b,mid = sample(1,width,drop,23,wear,True)
            self.assertEqual(a.sockets,b.sockets)
            self.assertEqual(a.hulls,b.hulls)
            self.assertEqual([s[0] for s in a.sockets],['wall','wall','roll'])
            np.testing.assert_allclose(a.sockets[-1][1:],[3.236,4,2.18-drop,np.pi/2])
            self.assertAlmostEqual(a.sockets[1][2]-a.sockets[0][2],width+.222)
            for groups in (near,mid):
                for v in groups.values():
                    self.assertTrue(np.isfinite(v).all())
                    p = v.reshape(-1,3,8)
                    d,e = (p[:,1:]-p[:,:1]).transpose(1,0,2)
                    self.assertGreater(abs(d[:,6]*e[:,7]-d[:,7]*e[:,6]).min(),0)
                wood = groups['cedar'][:,:3]
                for socket in a.sockets[:2]:
                    x,y,z = socket[1:4]
                    inside = wood[(abs(wood[:,1]-y)<.058)&(wood[:,2]<z+.03)]
                    self.assertGreater(x-inside[:,0].min(),.043)

    def test_replay_and_wear(self):
        a,first = sample()
        b,repeat = sample()
        c,aged = sample(seed=19,wear=1)
        self.assertEqual(a.hulls,c.hulls)
        self.assertEqual(a.sockets,c.sockets)
        for key in first:
            np.testing.assert_array_equal(first[key],repeat[key])
        self.assertFalse(np.array_equal(first['rush'],aged['rush']))
        np.testing.assert_array_equal(first['cedar'],aged['cedar'])


if __name__=='__main__':
    unittest.main()
