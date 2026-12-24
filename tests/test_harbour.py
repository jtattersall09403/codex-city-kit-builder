"""Harbour regression tests in local metres. No baked survey needed."""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon', 'targets/skyrim-argonia'):
    sys.path.insert(0, str(ROOT/path))
from fabric import Fabric
import commons
import kit
import watchwalk


def footprint(part, material, x, y):
    """Return the lowest and highest surface enclosing this vertical line."""
    levels = []
    for poly, _, _ in part.faces[material]:
        if not (poly[:, 0].min() <= x <= poly[:, 0].max()
                and poly[:, 1].min() <= y <= poly[:, 1].max()):
            continue
        for j in range(2, len(poly)):
            a, b, c = poly[[0, j-1, j]]
            m = np.column_stack(((b-a)[:2], (c-a)[:2]))
            if abs(np.linalg.det(m)) < 1e-12:
                continue
            u, v = np.linalg.solve(m, [x, y]-a[:2])
            if min(u, v, 1-u-v) >= -1e-7:
                levels.append((a + u*(b-a) + v*(c-a))[2])
    if not levels:
        raise AssertionError(f'no {material} bearing at {(x, y)}')
    return min(levels), max(levels)


class Harbour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = []
        watchwalk.install(lambda *row: cls.rows.append(row))

    def test_columns_end_before_the_towers(self):
        self.assertEqual(len(self.rows), 62)
        for height, axes in [(2.61, [-83.455]), (17.6, [-81.212, -78.788])]:
            for axis in axes:
                posts = sorted(y for k, x, y, z, *_ in self.rows
                               if k in ('Loggia', 'QuayRespond') and x == axis and z == height)
                np.testing.assert_allclose(posts, np.arange(6)*3.2-16.5)
                for y in posts:
                    for tower in (-19.73, 2.73):
                        self.assertGreater(abs(y-tower), 2.82+.37)
        self.assertEqual(sum(k == 'WatchGuard' for k, *_ in self.rows), 9)

    def test_roof_contacts_and_returns(self):
        lib = {}
        watchwalk.register(lib)
        terminal = Fabric('QuayRespond', 1)
        lib['QuayRespond'](terminal)
        _, capital = footprint(terminal, 'ivory', .13, .04)
        default = []
        commons.portico(lambda *row: default.append(row))
        z = next(row[3] for row in default if row[0] == 'QuayCanopy')
        h = next(row[3] for row in self.rows if row[0] == 'WatchRoof')
        base = next(row[3] for row in self.rows if row[0] == 'WatchWalk')
        self.assertAlmostEqual(z, h-base)
        # Include an even bay count with an intermediate tie on the origin.
        for count in (4, 5, 7):
            canopy = Fabric('TestCanopy', 1)
            watchwalk.framed_hip(canopy, count)
            for side in (-1, 1):
                y = side*1.212
                for i in range(count+1):
                    x = (i-count/2)*3.2
                    low, high = footprint(canopy, 'cedar', x+.042, y+.01)
                    beam, _ = footprint(canopy, 'oak', x+.042, y+.01)
                    self.assertLess(beam, high)
                    if i in (0, count):
                        foot, top = footprint(canopy, 'freestone',
                                              x+math.copysign(.13, x), y+.04)
                        self.assertLess(foot+z, capital)
                        self.assertGreater(top, low)

    def test_other_sites_replay_roof_lengths(self):
        import compose
        import settlement
        rows = []
        for count in range(2, 13):
            key = watchwalk.canopy(count)
            recipes = ['portico'] if count == 2 else ['portico', 'watchwalk']
            for recipe in recipes:
                job = dict(id='span', recipe=recipe, parameters=dict(count=count))
                parts = compose.compile_plan(dict(site=[job]))
                self.assertEqual(sum(p[0] == key for p in parts), 1)
                rows.extend(parts)
        builders = settlement.registry(rows)
        self.assertFalse(set(p[0] for p in rows)-builders.keys())
        for n in range(2, 13):
            key = watchwalk.canopy(n)
            # Reconstruct only from this saved piece key, then check both ends.
            replay = compose.variants([[key]], {})[key]
            for make in (replay, builders[key]):
                roof = Fabric(key, 1)
                make(roof)
                for sign in (-1, 1):
                    low, high = footprint(roof, 'cedar', sign*1.6*n, 1.212)
                    self.assertLess(low, .05)
                    self.assertGreater(high, .15)
        for n in (0, 1, True, 3.5, 13):
            with self.assertRaises(ValueError):
                commons.portico(lambda *a: None, count=n)

    def test_entrance_tracks_the_return_stair(self):
        import compose
        for n, stair in ((3, 2), (6, 3), (12, 10)):
            params = dict(count=n, stair=stair, lower=False, defences=True)
            job = dict(id='guard', recipe='watchwalk', parameters=params)
            rows = compose.compile_plan(dict(site=[job]))
            self.assertEqual(sum(p[0] == 'Bastion' for p in rows), 2)
            self.assertNotIn('QuayFlight', [r[0] for r in rows])
            top = next(p for p in rows if p[0] == 'WatchTurn')
            edge = np.array(top[1:4])+compose.frame(top[4]) @ [2.199, 4.48, 1.875]
            np.testing.assert_allclose(edge, [3.2*(stair+.5-n/2), 1.741, 15.], atol=1e-6)
            rear = [x for k, x, y, *_ in rows if k == 'WatchGuard' and y > 0]
            self.assertEqual(len(rear), n-1)
            self.assertGreater(min(abs(x-edge[0]) for x in rear), 3.19)
        for bad in (1, True, 4.5, 5):
            with self.assertRaises(ValueError):
                watchwalk.article(lambda *a: None, stair=bad)

    def test_return_steps_and_landings(self):
        lib = {}
        watchwalk.register(lib)
        cache = {}
        # The highest collision plate is below the bastion's dressed stone cap.
        # Its vertical shift comes from the two existing raised tower placements.
        tower = Fabric('Bastion', 1)
        kit.tower(tower, False)
        # The roof plate, not the solid parapet that stands on its rim.
        top = max((h for h in tower.hulls if min(h[3:5]) > 3), key=lambda h: h[2]+h[5]/2)
        z = 2.6 + 2.25 + top[2]+top[5]/2
        floors = [(-80, y, z, top[3]/2, top[4]/2) for y in (-19.73, 2.73)]
        for k, x, y, z, angle, *_ in self.rows:
            if k not in ('TowerStep', 'WatchFoot', 'WatchTurn', 'WatchWalk', 'WatchFlight'):
                continue
            if k not in cache:
                part = Fabric(k, 1)
                lib[k](part)
                cache[k] = part.hulls
            c, s = math.cos(angle), math.sin(angle)
            for u, v, w, a, b, h, *_ in cache[k]:
                if min(a, b) < .30:
                    continue
                floors.append((x+c*u-s*v, y+s*u+c*v, z+w+h/2,
                               (abs(c)*a+abs(s)*b)/2, (abs(s)*a+abs(c)*b)/2))
        X, Y, Z, A, B = np.array(floors).T
        for name, points in watchwalk.routes().items():
            if name == 'Quay terrace':
                continue
            # The city pavement supplies the start of the ground approach.
            if name == 'Harbour stair':
                points = points[1:]
            for p, q in zip(points, points[1:]):
                for x, y, z in np.linspace(p, q, 1+math.ceil(math.dist(p, q)/.05)):
                    hits = (abs(X-x) <= A+.002) & (abs(Y-y) <= B+.002)
                    self.assertTrue(np.any(hits & (abs(Z-z) < .23)), (name, x, y, z))


if __name__ == '__main__':
    unittest.main()
