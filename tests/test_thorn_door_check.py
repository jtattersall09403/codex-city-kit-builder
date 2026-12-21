"""Known front depths, empty material masks and touching door hardware."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from door_check import compare,front,pivot_mask,seat


def panel(y):
    v=np.array([[-1,y,0],[1,y,0],[1,y,2],[-1,y,2]],'f')
    return v[[[0,1,2],[2,3,0]]]


class LeafProbe(unittest.TestCase):
    def test_culling(self):
        parts={'oak':panel(0),'iron':panel(-.07),'bronze':panel(-.12)[:,::-1]}
        y,kind=front(parts,np.array([0.,1.5]),np.ones(2))
        self.assertEqual(kind.tolist(),[2,0])
        self.assertAlmostEqual(y[0],-.07,places=6)
        self.assertTrue(np.isinf(y[1]))

    def test_hit_and_material_masks(self):
        result=compare((np.array([-.12,0,np.inf]),np.array([3,1,0])),
                       (np.array([-.07,.005,0]),np.array([2,1,1])))
        self.assertEqual(result['commonMM2'],2)
        self.assertEqual(result['wood']['farMinusNearMM']['max'],5)
        self.assertEqual(result['bronze']['iou'],0)
        self.assertIsNone(result['bronze']['farMinusNearMM'])

    def test_joint_overlap_requires_positive_depth(self):
        first=np.concatenate([panel(-.12),panel(-.07)])
        second=np.concatenate([panel(-.072),panel(-.03)])
        self.assertEqual(seat(first,second,.2,1.)['positive'],81)
        self.assertEqual(seat(first,second+[0,.004,0],.2,1.)['positive'],0)

    def test_weld_preserves_whole_ring(self):
        triangles=np.array([[[.14,-.14,1.11],[.15,-.14,1.11],[.15,-.14,1.12]],
                            [[.15,-.14,1.12],[.19,-.14,1.09],[.18,-.14,1.1]],
                            [[.14,-.15,1.11],[.15,-.15,1.11],[.15,-.15,1.12]]])
        self.assertEqual(pivot_mask(triangles).tolist(),[False,False,True])


if __name__=='__main__':
    unittest.main()
