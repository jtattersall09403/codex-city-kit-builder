"""The shared Imperial hip keeps its contact planes across the distance switch."""
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for family in ('core', 'materials', 'blackwood', 'thornmarsh'):
    sys.path.insert(0, str(ROOT/'kits'/family))

from fabric import Fabric
import house


class ImperialHips(unittest.TestCase):
    def test_distance_pans(self):
        lib = {}
        for w,d in product((3,5),(2,3)):
            with self.subTest(width=w,depth=d):
                key = f'TmHip{w}{d}'
                poses = []
                house.assemble(lib, lambda *r: poses.append(r), 'imperial', w, d, 2)
                self.assertEqual([k for k,*_ in poses if k.startswith('TmHip')], [key])
                self.assertEqual(poses[-1], (key,0,0,2*house.RISE,0))
                baseline = Fabric(key, 1, profile='game')
                house._hip(baseline,w,d)
                far = Fabric(key, 1, profile='game')
                lib[key](far)
                self.assertFalse(hasattr(far,'distant_ceramic'))
                self.assertEqual(far.hulls,baseline.hulls)
                self.assertEqual(len(far.hulls),36)
                self.assertEqual(set(far.faces), (set(baseline.faces)-{'clay'}) | {'fired'})
                self.assertGreater(len(far.faces['fired']),len(baseline.faces['clay']))
                pans = np.concatenate([p for p,uv,phase in far.faces['fired']])
                self.assertTrue(np.isfinite(pans).all())
                source = Fabric(key, 1, profile='source')
                lib[key](source)
                self.assertIn('clay',source.faces)
                self.assertNotIn('fired',source.faces)


if __name__ == '__main__':
    unittest.main()
