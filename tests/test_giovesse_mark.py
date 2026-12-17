"""The lost arms belong to the outer arch. The court returns stay bare."""
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon',
                  'targets/skyrim-argonia', 'review'):
    sys.path.insert(0, str(ROOT/directory))

import castle
import compose
from fabric import Fabric


class DucalMasonry(unittest.TestCase):
    def test_location_and_recipe(self):
        rows, library = [], {}
        castle.build(compose.Group(rows, 'Giovesse'), library)
        self.assertEqual([r[:5] for r in rows if r[0].startswith('Ducal')], [
            ['DucalReturn', -4.6, 3.47, 0, math.pi/2],
            ['DucalReturn', 4.6, 3.47, 0, math.pi/2],
            ['DucalGate', 0, -10, 0, 0],
            ['DucalSteps', 0, 4.8, 0, 0],
            ['DucalBase', 0, 4.8, .416, 0],
        ])
        self.assertNotIn('Twyllbek', [r[0] for r in rows])
        for row in rows:
            if row[0].startswith('Ducal'):
                self.assertIn(row[0], library)
                self.assertEqual(row[6:], [1, 1, 1])
        # All ducal builders must be available to a catalogue missing the new parts.
        extras = compose.variants([r for r in rows if r[0].startswith('Ducal')], {})
        self.assertEqual(set(extras), {'DucalGate', 'DucalReturn', 'DucalBase', 'DucalSteps'})

        def first(**kwargs):
            spec = dict(id='arch', recipe='ruin-gate', pose=[1, 2, 3, 90], parameters=kwargs)
            return compose.compile_plan({'site': [spec]})[0]
        self.assertEqual(first()[0], 'Twyllbek')
        self.assertEqual(first(armorial='defaced')[:5], ['DucalGate', 1, 2, 3, math.pi/2])
        with self.assertRaises(ValueError):
            first(armorial='intact')

    def test_bearing_clearance_and_relief(self):
        scales = json.loads((ROOT/'kits/materials/scales.json').read_text())
        library = {}
        castle.register_parts(library)
        for name in ('DucalGate', 'DucalReturn'):
            marked = name == 'DucalGate'
            scale = np.array([1.42, 1.52, 1.43] if marked else [1, 1, 1])
            for lod in (0, 1):
                part = Fabric(name, lod)
                library[name](part)
                packed = part.pack(scales)
                self.assertFalse({'bronze', 'brocade', 'ivory'} & packed.keys())
                self.assertEqual(sum(s[0]=='hacked-arms' for s in part.sockets), int(marked))
                vertices = np.vstack(list(packed.values()))
                self.assertTrue(np.isfinite(vertices).all())
                points = vertices[:, :3]/scale
                # Original jamb centres, unobstructed passage, exterior envelope.
                self.assertTrue(np.all(abs(points[:, :2]) < [2.66, .672]))
                self.assertGreater(points[:, 2].min(), -.6)
                self.assertLess(points[:, 2].max(), 7.32)
                self.assertAlmostEqual(abs(part.hulls[0][0])/scale[0], 1.97, places=5)
                for hull in part.hulls:
                    x, y, z, w, d, h = hull[:6]
                    if z-h/2 < 2.10:
                        self.assertGreater((abs(x)-w/2)/scale[0], 1.28)
                # Entire triangles, including the tip and the chipped lower edges.
                tri = vertices[:, :3].reshape(-1, 3, 3)
                low = tri[tri[:, :, 2].min(1) < 2.10, :, 0]
                self.assertTrue(((low.min(1) > 1.27*scale[0]) |
                                 (low.max(1) < -1.27*scale[0])).all())
                if marked and not lod:
                    # Individual tool blows are recessed behind the raised rim.
                    x, y, z = packed['worn'][:, :3].T
                    scar = y[(abs(x)<.24) & (abs(z-8.545)<.34) & (y<-.735)]
                    self.assertGreater(len(scar), 100)
                    self.assertGreater(np.ptp(scar), .02)
                    self.assertGreater(scar.min(), -.86)
                    self.assertLess(vertices[:, 1].min(), -.95)


if __name__ == '__main__':
    unittest.main()
