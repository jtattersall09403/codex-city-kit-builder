"""Foliage pair and winding diagnostics. No atlas required."""
import sys
import unittest
from pathlib import Path
import numpy as np

from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
from leaf_audit import pairing


class LeafPairs(unittest.TestCase):
    def setUp(self):
        self.tri = np.array([[0,0,0, 0,0,1, 0,0],
                             [1,0,0, 0,0,1, 1,0],
                             [0,1,0, 0,0,1, 0,1]],'f')
        self.back = self.tri[[2,1,0]].copy()
        self.back[:,5] *= -1

    def test_pair(self):
        self.back[0,0] = -0.
        result = pairing(np.vstack([self.tri,self.back]))
        self.assertEqual(result,dict(triangles=2,unpaired=0,unpairedWithUV=0,
                                     degenerate=0,nonpositiveCorners=0))

    def test_unpaired_duplicate(self):
        result = pairing(np.vstack([self.tri,self.tri,self.back]))
        self.assertEqual(result['unpaired'],1)

    def test_shading_and_uv(self):
        self.back[0,7] = .68
        self.back[1,5] = 1.
        result = pairing(np.vstack([self.tri,self.back]))
        self.assertEqual(result['unpaired'],0)
        self.assertEqual(result['unpairedWithUV'],2)
        self.assertEqual(result['nonpositiveCorners'],1)


if __name__=='__main__':
    unittest.main()
