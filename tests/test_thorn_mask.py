"""Independent alpha decision and coverage diagnostics."""
import sys
import unittest
from pathlib import Path

import numpy as np

from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
from mask_trial import decisions,difference


class Masks(unittest.TestCase):
    def test_equal_counts_can_hide_moved_coverage(self):
        a = np.array([[0,127],[128,255]],np.uint8)
        b = np.array([[0,128],[127,255]],np.uint8)
        self.assertEqual(decisions(a,b),dict(texels=4,accepted=2,lost=1,gained=1))

    def test_broadcast_rejected(self):
        with self.assertRaises(ValueError):
            decisions(np.zeros((2,2)),np.zeros((1,2)))

    def test_occlusion(self):
        a = np.array([2,1,0,2]),np.array([2.,1.,0.,3.])
        b = np.array([0,1,2,2]),np.array([0.,1.0001,1.,4.])
        self.assertEqual(difference(a,b),dict(covered=3,cards=2,decodedCards=2,
                                              lost=1,gained=1,changedDepth=1))


if __name__=='__main__':
    unittest.main()
