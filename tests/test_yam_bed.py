"""A squatter's yam bed is a kerbed earth bed with staked vines."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon',
                  'targets/skyrim-argonia', 'review'):
    sys.path.insert(0, str(ROOT/directory))

import reedcourt
from fabric import Fabric

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())


def bed(length, width, lod=0):
    part = Fabric('YamTrial', lod)
    reedcourt.yambed(part, length, width)
    packed = part.pack(SCALES)
    return part, packed, np.vstack([v[:, :3] for v in packed.values()])


class YamBed(unittest.TestCase):
    def test_unseen_sizes_stay_kerbed_low_and_cheap(self):
        for length, width in ((2.6, 1.5), (5.0, 2.5)):
            part, packed, points = bed(length, width)
            far = bed(length, width, 1)[2]
            # The kerb stays inside its hull and closes all four sides.
            (x, y, z, w, d, h), = [hull[:6] for hull in part.hulls]
            self.assertAlmostEqual(w, width+.3)
            self.assertAlmostEqual(d, length+.3)
            self.assertLessEqual(z+h/2, .3)
            stone = np.vstack([packed[m][:, :3] for m in ('oldstone', 'patina') if m in packed])
            self.assertLess(np.abs(stone[:, 0]).max(), w/2+.03)
            self.assertLess(np.abs(stone[:, 1]).max(), d/2+.03)
            for axis, half in ((0, width/2), (1, length/2)):
                for sign in (-1, 1):
                    side = stone[sign*stone[:, axis] > half-.2]
                    other = side[:, 1-axis]
                    self.assertLess(other.min(), -(length if axis == 0 else width-.5)/2+.05)
                    self.assertGreater(other.max(), (length if axis == 0 else width-.5)/2-.05)
            # Soil is bedded below grade and stakes stay within reach.
            self.assertLess(points[:, 2].min(), -.04)
            self.assertLess(points[:, 2].max(), 1.95)
            self.assertIn('leaf', packed)
            self.assertLess(len(far), .25*len(points))

    def test_rejects_a_bed_no_one_could_tend(self):
        for length, width in ((2.0, 2.0), (6.0, 2.0), (3.4, 1.2), (3.4, 3.0)):
            with self.assertRaises(ValueError):
                reedcourt.yambed(Fabric('YamBad'), length, width)


if __name__ == '__main__':
    unittest.main()
