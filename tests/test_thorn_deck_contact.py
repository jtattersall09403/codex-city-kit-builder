"""Check that bridge floor probes distinguish a seam, a gutter and its approach."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from deck_contact import cast,margins,report


def slab(a,b,z=0.):
    points=np.array([[a,-80,z],[b,-80,z],[b,-72,z],[a,-72,z]],'f')
    return points[[[0,1,2],[2,3,0]]]


class DeckContact(unittest.TestCase):
    def test_top_surface_and_missing(self):
        tri=np.vstack([slab(0,3,-.03),slab(1,2,.21),slab(3,5,-.7),slab(0,5,1)])
        row=cast(tri,np.arange(.5,5,1),np.array([0.]))[:,0]
        np.testing.assert_allclose(row[:3],[-.03,.21,-.03],atol=1e-5)
        self.assertTrue(np.isnan(row[3:]).all())

    def test_joint_and_outside_are_distinct(self):
        # Leave the x=0 join unsupported only within 1.1 mm. The ends
        # at +/-4 are supported up to their datums but not beyond.
        tri=np.vstack([slab(-4.0001,-.0011),slab(.0011,4.0001)])
        for row in margins(tri,np.array([-4,0,4])).values():
            self.assertEqual(row['below250OrAbsent'],9*171)
            for end in ('west','east'):
                self.assertEqual(row[end]['onLine'],0)
                self.assertEqual(row[end]['below250OrAbsent'],0)
                self.assertEqual(row[end]['outside'],24*171)

    def test_compare_common_hits_only(self):
        values=report(dict(collision=np.zeros(3),render=np.array([.018,-.002,np.nan]),
                           far=np.array([.005,np.nan,.30])))
        self.assertEqual(values['render-collision']['maxMM'],18)
        self.assertEqual(values['far-render']['missing'],2)
        self.assertEqual(values['far-render']['minMM'],-13)
        self.assertEqual(values['far-collision']['over100'],1)


if __name__=='__main__':
    unittest.main()
