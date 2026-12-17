"""Test precision where NIF tangents are actually stored."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'targets/skyrim-se'))
from uvpack import area2, pack_uv

class HalfUv(unittest.TestCase):
    def test_duplicate_rows_on_lashing(self):
        initial = np.array([[[.25,.25],[.2021484375,.203125],[.2021484375,.203126]]], 'f')
        self.assertEqual(area2(initial.astype('f2'))[0], 0)
        for order in (initial, initial[:,::-1]):
            v = order.copy()
            self.assertGreater(pack_uv(v, 'cord'), 0)
            self.assertTrue((area2(v.astype('f2')) * area2(order) > 0).all())
            self.assertLess(np.max(abs(v-order)), .0002)

    def test_seamed_triangle_sets_and_tile_phase(self):
        v = np.array([[[43.25,-5.25],[43.5,-5.25],[43.25,-5.15]],
                      [[12.25,.1],[12.33,.3],[12.57,.90001]]], 'f')
        old = v.copy()
        pack_uv(v, 'mixed')
        self.assertTrue((area2(v.astype('f2')) * area2(old) > 0).all())
        np.testing.assert_allclose(v-old, np.round(v-old), atol=.00051)

    def test_bad_source_rejected(self):
        with self.assertRaisesRegex(ValueError,'invalid source'):
            pack_uv(np.zeros((1,3,2),'f'),'fault')
