"""Local face measurements on simple profiles with known dimensions."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from pell_check import cast,compare,outlines


def disc(radius,divisions):
    a=np.arange(divisions+1)*2*np.pi/divisions
    arc=np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],axis=1)*radius
    return np.stack([np.zeros_like(arc[:-1]),arc[:-1],arc[1:]],axis=1)


class ShieldReadback(unittest.TestCase):
    def test_first_hit_depth_and_open_background(self):
        mesh=disc(.25,8)
        tri=np.concatenate([mesh+[0,-.1,0],mesh+[0,-.29,0]])
        depth,indices=cast(tri,np.array([.1,.26]),np.array([.01,.01]))
        self.assertAlmostEqual(depth[0],-.29,places=6)
        self.assertGreaterEqual(indices[0],8)
        self.assertEqual(indices[1],-1)
        self.assertTrue(np.isinf(depth[1]))

    def test_sagitta_of_a_regular_octagon(self):
        stats,radii=outlines(disc(.1,8),0,0,100)
        self.assertEqual(stats['missing'],0)
        self.assertAlmostEqual(radii[45],100*np.cos(np.pi/8),delta=.501)
        self.assertAlmostEqual(stats['radialErrorMM']['min'],
                               100*(np.cos(np.pi/8)-1),delta=.501)

    def test_compare_excludes_hidden_surface_and_empty_angle(self):
        first=(np.array(['iron','iron','oak']),np.array([-.1,-.2,-.3]),
               {'iron':np.array([1.,2.,-1])})
        second=(np.array(['oak','iron','iron']),np.array([0.,-.22,-.1]),
                {'iron':np.array([.5,4.,100])})
        result=compare(first,second)
        self.assertEqual(result['commonMetalMM2'],1)
        self.assertEqual(result['farMinusNearMM']['min'],-20)
        item=result['materials']['iron']
        self.assertAlmostEqual(item['iou'],1/3,places=6)
        self.assertEqual(item['radialDifferenceMM']['max'],2)
        self.assertEqual((item['lost'],item['gained']),(1,1))


if __name__=='__main__':
    unittest.main()
