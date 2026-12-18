"""One walled state cell holds the door seat, bed place and strongbox seat."""
import copy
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

import gaol
from fabric import Fabric

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())

LINE = dict(name='Trial', state='abandoned', shaft=4.1,
            allowances=dict(offset=.55, gateExtent=[1.902, .122, 2.61], doorExtent=[1.05, .08, 2.1],
                            chestExtent=[.9, .5, .6]),
            rooms=[dict(name='Drop', bay=[0, 0], kind='shaft', exits='N', lamp='W'),
                   dict(name='North stair', bay=[0, 1], kind='flight', exits='SN', down='N'),
                   dict(name='Court', bay=[0, 2], kind='release', exits='SE', lamp='N'),
                   dict(name='Hall', bay=[1, 2], kind='hall', exits='WE', lamp='S'),
                   dict(name="Duke's cell", bay=[2, 2], kind='state', exits='W', lamp='N')])


def boxes(part):
    for x, y, z, w, d, h, *r in part.hulls:
        r = np.reshape(r, (3, 3))
        e = abs(r)@[w/2, d/2, h/2]
        yield np.array([x, y, z])-e, np.array([x, y, z])+e


def overlaps(part, lo, hi):
    return [(a, b) for a, b in boxes(part) if (a < np.array(hi)-.002).all() and (b > np.array(lo)+.002).all()]


class StateCell(unittest.TestCase):
    def test_unseen_line_and_site_plan(self):
        for spec in (LINE, gaol.plan):
            nodes = gaol.validate(spec)
            cell = next(r for r in nodes.values() if r['kind'] == 'state')
            key = gaol.key_for(cell)
            self.assertTrue(key.isalnum())
            room = gaol.rooms(spec)[spec['name']]
            X, Y = [gaol.P*v for v in cell['bay']]
            Z = -gaol.drop
            w, t, h = spec['allowances']['doorExtent']
            c, d, e = spec['allowances']['chestExtent']
            objects = [r for r in room['reserves'] if not r['role'].endswith('marker')]
            door = next(r for r in objects if r['role'] == cell['name']+' rusted door')
            chest = [r for r in objects if 'access' in r]
            self.assertEqual(len(chest), 1)
            chest = chest[0]
            self.assertEqual(chest['role'], spec['allowances'].get('chest', 'strongbox'))
            self.assertEqual(chest['extent'], [c, d, e])
            swing = next(g for g in room['gates'] if g['role'] == door['role'])
            self.assertAlmostEqual(swing['hinge'][1], Y+w/2)
            library = {}
            gaol.register(library, spec)
            for lod in (0, 1):
                part = Fabric(key, lod)
                library[key](part)
                self.assertEqual([s[0] for s in part.sockets].count('door'), 1)
                self.assertNotIn('pallet', [s[0] for s in part.sockets])
                self.assertNotIn('gate', [s[0] for s in part.sockets])
                # Bay frame. The door seat, the swung leaf and the walk through stay open.
                x = door['position'][0]-X
                self.assertFalse(overlaps(part, [x-.3, -w/2, .03], [x+.3, w/2, h+.026]))
                self.assertFalse(overlaps(part, [x, w/2-t, .03], [x+w, w/2, h]))
                # The blocking closes the rest of the arch to its crown.
                for y in (-1.1, -.7, .7, 1.1):
                    self.assertTrue(overlaps(part, [x-.1, y-.05, 1.], [x+.1, y+.05, 1.2]))
                self.assertTrue(overlaps(part, [x-.1, -.3, 2.7], [x+.1, .3, 2.85]))
                # The box rests on the stone seat with its lid volume and the user's place free.
                u, v, z = np.subtract(chest['position'][:3], [X, Y, Z])
                self.assertFalse(overlaps(part, [u-c/2, v-d/2, z], [u+c/2, v+d/2, z+e+.5]))
                seat = overlaps(part, [u-c/2, v-d/2, z-.05], [u+c/2, v+d/2, z])
                self.assertTrue(seat)
                self.assertAlmostEqual(max(b[2] for a, b in seat), z, delta=.012)
                a = np.subtract(chest['access'], [X, Y, Z])
                self.assertFalse(overlaps(part, [a[0]-.458, a[1]-.458, .05], [a[0]+.458, a[1]+.458, 1.84]))
                if not lod:
                    # Visible stone clears both movable volumes, as the clearance audit reads them.
                    tri = np.vstack([v[:, :3] for v in part.pack(SCALES).values()]).reshape(-1, 3, 3)
                    k = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [.5, 0, .5], [0, .5, .5],
                                  [1/3, 1/3, 1/3]])
                    samples = np.einsum('sk,tkc->tsc', k, tri).reshape(-1, 3)
                    for lo, hi in (([x-t/2, -w/2, .03], [x+t/2, w/2, h+.026]),
                                   ([u-c/2, v-d/2, z], [u+c/2, v+d/2, z+e])):
                        inside = ((samples > np.add(lo, .001)) & (samples < np.subtract(hi, .001))).all(1)
                        self.assertFalse(inside.any(), (lo, hi, samples[inside][:3]))
                for name in ('visitor', 'follower'):
                    m = np.subtract(room['checks'][f'{key} {name}'], [X, Y, Z])
                    self.assertFalse(overlaps(part, [m[0]-.458, m[1]-.458, .05], [m[0]+.458, m[1]+.458, 1.84]))
                    self.assertGreater(math.dist(m[:2], a[:2]), .5)
            # The cell is the farthest bay from the shaft on every route.
            depth = {(0, 0): 0}
            queue = [(0, 0)]
            while queue:
                k = queue.pop(0)
                for side in nodes[k]['exits']:
                    dx, dy = gaol.directions[side]
                    n = (k[0]+dx, k[1]+dy)
                    if n not in depth:
                        depth[n] = depth[k]+1
                        queue.append(n)
            self.assertEqual(depth[tuple(cell['bay'])], max(depth.values()))

    def test_rejected_plans(self):
        def changed(i, **kw):
            spec = copy.deepcopy(LINE)
            spec['rooms'][i].update(kw)
            return spec
        for spec in (changed(4, lamp='S'), changed(4, exits='S'), changed(3, kind='state', exits='W', lamp='N')):
            with self.assertRaises(ValueError):
                gaol.validate(spec)
        twin = copy.deepcopy(LINE)
        twin['rooms'][3]['exits'] = 'WES'
        twin['rooms'].append(dict(name='Second', bay=[1, 1], kind='state', exits='N', lamp='N'))
        with self.assertRaises(ValueError):
            gaol.validate(twin)
        for key, value in (('doorExtent', [1.4, .08, 2.1]), ('doorExtent', [1.05, .08, 2.5]), ('chestExtent', [1.7, .5, .6])):
            spec = copy.deepcopy(LINE)
            spec['allowances'][key] = value
            with self.assertRaises(ValueError):
                gaol.rooms(spec)

    def test_site_record(self):
        plan = json.loads((ROOT/'cities/gideon/interiors.json').read_text())
        give = [f for f in plan['functions'] if f[:2] == ['giovesse', 0]]
        self.assertEqual([f[2:5] for f in give], [['boss-chest', 'Giovesse', "gaoler's chest"]])
        zones = sum(plan['other']['Giovesse'][3], [])
        self.assertIn("gaoler's chest", zones)
        self.assertIn("Tavia's cell", zones)
        self.assertNotIn("gaoler's chest", sum(plan['other']['Giovesse tower'][3], []))
        self.assertEqual(plan['other']['Giovesse tower'][1], 'proposed')
        self.assertEqual(gaol.plan['allowances']['chest'], "gaoler's chest")
        self.assertEqual(plan['occupancy']['Giovesse']['staff'], 0)


if __name__ == '__main__':
    unittest.main()
