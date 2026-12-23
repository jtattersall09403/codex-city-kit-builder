"""Aperture, fixture and player tests without any generated texture assets."""
import json
from pathlib import Path
import sys
import unittest

from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/arnesian','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric,frame
from clearance import triangles
from shop_shade import Fit,shade
import return_course
import screens

META = json.loads((ROOT/'kits/materials/scales.json').read_text())


def mesh(f):
    groups = f.pack(META)
    return np.concatenate(list(groups.values()))[:,:3].reshape(-1,3,3)


def direct(geo):
    # Shoot horizontally just above the sill, through the top and at the
    # four standing, sitting and crouching heights of the workshop survey.
    scene = EmbreeScene()
    hold = TriangleMesh(scene,np.ascontiguousarray(geo,'f'))
    y,z = np.meshgrid(np.arange(1.047,2.36,.011),[.897,.97,1.2,1.62,1.80,1.925])
    p = np.column_stack((np.full(y.size,.57),y.ravel(),z.ravel())).astype('f')
    direction = np.zeros_like(p)
    direction[:,0] = 1
    return int((scene.run(p,direction)<0).sum())


class ShopShade(unittest.TestCase):
    def test_reject_unfitted_cuts(self):
        for options in ({'opening':1.40},{'height':.62},{'opening':.84},
                        {'trim':'iron'},{'height':float('inf')}):
            with self.assertRaises(ValueError):
                Fit(**options)
        f = Fabric('invalid')
        with self.assertRaises(ValueError):
            shade(f,wear=1.1)
        self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_fit_at_both_lengths(self):
        for fit in (Fit(.85,.77,'oak'), Fit(1.37,1.74,'redcedar')):
            levels = []
            for d in (0,1):
                f = Fabric('PrivacyAlternate',d,profile='game')
                with f.at(.65,1.82,2.7,np.pi/2):
                    shade(f,fit,wear=.4,seed=9)
                groups = f.pack(META)
                self.assertIn(fit.trim,groups)
                self.assertTrue(np.isfinite(groups[fit.trim]).all())
                self.assertEqual([s[0] for s in f.sockets],['wall','wall','roll','lowerSeat'])
                self.assertAlmostEqual(f.sockets[2][3]-f.sockets[3][3],.11)
                self.assertEqual(len(f.hulls),9)
                levels.append(f)
            self.assertEqual(levels[0].sockets,levels[1].sockets)
            self.assertEqual(levels[0].hulls,levels[1].hulls)

    def test_shop_and_control(self):
        for level,limit in ((0,5850),(1,1000)):
            a = Fabric('MarketReturn',level,profile='game')
            return_course.shop(a)
            wall = mesh(a)
            (_,x,y,z,yaw), = [s for s in a.sockets if s[0]=='screen']
            np.testing.assert_allclose((x,y,z,yaw),(1.08,1.70,2.15,-np.pi/2))
            b = Fabric('ArnesianPrivacy',level,profile='game')
            shade(b)
            obj = mesh(b)@frame(yaw).T+[x,y,z]
            self.assertLessEqual(len(obj),limit)
            self.assertEqual(direct(np.concatenate([wall,obj])),0)
            c = Fabric('MarketShade',level,profile='game')
            screens.blind(c,width=1.40,drop=1.04)
            control = mesh(c)@frame(yaw).T+[x,y,z]
            self.assertGreater(direct(np.concatenate([wall,control])),0)
            r = np.array([.152,.767,.0695])
            sill = np.array([.781,1.70,.8075])
            self.assertFalse(triangles(obj-sill,r).any())
            self.assertTrue(triangles(obj-sill-[0,0,.06],r).any())


if __name__=='__main__':
    unittest.main()
