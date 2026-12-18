"""Tiny self-contained room, portal, light and provenance fixtures."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('review', 'src'):
    sys.path.insert(0, str(ROOT / folder))
from cell_plan import validate, coverage
from cell_rehearsal import observe


class Planning(unittest.TestCase):
    def setUp(self):
        self.bounds = [['A', [0, 0, 0], [4, 4, 3]], ['B', [0, 0, 3], [4, 4, 6]]]
        self.seam = ['A', 'B', 2, 3, [2, 1], [3, 2]]

    def test_bounds(self):
        validate(self.bounds, [self.seam])
        validate(self.bounds[:1], [])
        for b, p in [(self.bounds, []), (self.bounds * 2, [self.seam]),
                     (self.bounds + [['C', [1, 1, 1], [3, 3, 5]]], [self.seam]),
                     (self.bounds + [['C', [1, 1, 7], [3, 3, 8]]], [self.seam])]:
            with self.assertRaises(ValueError):
                validate(b, p)

    def test_links(self):
        with self.assertRaises(ValueError):
            validate(self.bounds, [self.seam, self.seam])
        for i, v in [(0, 'B'), (1, 'C'), (2, 1), (3, 3.01), (4, [2, 2]), (5, [3, 4.2]), (5, [3, float('nan')])]:
            p = self.seam.copy()
            p[i] = v
            with self.assertRaises(ValueError):
                validate(self.bounds, [p])

    def test_disjoint_shape(self):
        # Five lights touch different parts of the same long rail.
        p = np.array([[i, 0, 0] for i in range(5)])
        c = coverage(p, [.25] * 5, p, {'rail': p})
        self.assertEqual(c['vertex']['max'], 5)
        self.assertEqual(c['peak'], 1)
        self.assertIsNone(c['shadowPeak'])

    def test_shadow_and_radius(self):
        p = np.zeros((7, 3))
        c = coverage(p, [1] * 7, p[:1], {'beam': p}, [True] * 5 + [False] * 2)
        self.assertEqual((c['over6'], c['shadowOver4'], c['lampShadowPeak']), (1, 1, 5))
        with self.assertRaises(ValueError):
            coverage(p, [0] * 7, p, {'beam': p})
        with self.assertRaises(ValueError):
            coverage(p, [1] * 7, p, {'beam': p}, [1] * 7)


class Trial(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        atlas = self.root / 'Loft' / 'atlas'
        atlas.mkdir(parents=True)
        # One shell from bottom to top, split graph with two open floor seams.
        quad = [[0, 0], [4, 0], [4, 4], [4, 4], [0, 4], [0, 0]]
        v = np.array([[x, y, z, 0, 0, 0, 0, 0] for z in (0, 9) for x, y in quad], '<f4')
        v.tofile(atlas / 'city0.bin')
        v.tofile(atlas / 'city1.bin')
        city = dict(layout=[['Loft', 0, 0, 0, 0, 'House', 1, 1, 1],
                            ['Hatch', 3, 3, 0, 0, 'House', .15, .15, .01]],
                    pieces={k: {'0': [['oak', 0, n]], 'sockets': []} for k, n in [('Loft', 12), ('Hatch', 6)]})
        raw = json.dumps(city).encode()
        (atlas / 'city.json').write_bytes(raw)
        revision = hashlib.sha256(raw + v.tobytes() * 2).hexdigest()
        record = dict(shell='Loft', revision=revision, arrival=[1, 1, 0, 0],
                      lights=[dict(position=[1, 1, 1.5]), dict(position=[1, 1, 2], direction=[0, 1, 0])],
                      checks={'loft': [1, 1, 6]}, routes={'stairs': [[3, 3, 0], [3, 3, 6]]})
        (atlas.parent / 'room.json').write_text(json.dumps(record))

    def test_multilevel_visibility(self):
        cuts = [dict(z=z, openings=[[[2.5, 2.5], [3.5, 3.5]]]) for z in (3, 6)]
        out = observe(self.root, 'Loft', dict(cuts=cuts))
        self.assertEqual(len(out['bounds']), 3)
        for seam in out['seams']:
            self.assertTrue(seam['crossings'][0][-1])
            self.assertGreater(seam['interlevelLOS']['missing'], 0)
            self.assertGreater(seam['vertical']['visibleFromEyes'], 0)
            self.assertEqual(seam['levelShares']['0/Loft'], [2, 2, 0])
        for cut in cuts:
            cut['openings'].append([[0, 0], [4, 4]])
        for seam in observe(self.root, 'Loft', dict(cuts=cuts))['seams']:
            self.assertEqual(seam['interlevelLOS']['missing'], 0)
            self.assertEqual(seam['vertical']['outside'], 0)

    def test_hatch_and_states(self):
        state = dict(dusk=[dict(position=[1, 1, 1.5], radiusUnits=70, shadow=True)])
        out = observe(self.root, 'Loft', dict(states=state))
        self.assertEqual(out['loadDoors'], ['1/Hatch'])
        self.assertEqual(out['portals'], [])
        self.assertEqual(out['light']['dusk']['shadowPeak'], 1)
        self.assertEqual(out['light']['all']['lamps'], 2)
        self.assertEqual(out['light']['pointPlusDownward']['lamps'], 1)

    def test_stale_geometry(self):
        (self.root / 'Loft' / 'atlas' / 'city0.bin').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'disagree'):
            observe(self.root, 'Loft', {})


if __name__ == '__main__':
    unittest.main()
