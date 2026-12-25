"""Offline registration, dry land, route and window checks."""
import json
import unittest
from pathlib import Path

import numpy as np
from shapely.geometry import Point, LineString, shape

if __package__:
    from .window import cut, pinned
else:
    from window import cut, pinned


class TestThorn(unittest.TestCase):
    site = json.loads(Path(__file__).with_name('source.json').read_text())

    def test_shore_and_road(self):
        land = shape(self.site['land'])
        self.assertTrue(land.is_valid)
        self.assertEqual(land.bounds, (-360, -360, 263.60714, 360))
        self.assertFalse(land.contains(Point(0, 0)))
        self.assertTrue(land.contains(Point(-60, -80)))
        self.assertTrue(land.contains(Point(48, -60)))
        self.assertFalse(land.contains(Point(18, -60)))
        # build_db's road flags use rounded pixel indices. The land polygon follows pixel edges.
        x, y = self.site['pt3_px']
        step = self.site['map_m_per_px']
        def sample(e, n):
            return Point((round(x + e / step) + 0.5 - x) * step,
                         (y - round(y - n / step) - 0.5) * step)
        actual = [i for i, p in enumerate(self.site['road335']) if not land.covers(sample(*p))]
        self.assertEqual(actual, self.site['water_vertices'])

    def test_registered_shore(self):
        coast = json.loads(Path(__file__).with_name('coast.json').read_text())
        self.assertEqual(coast['anchor_units'], self.site['anchor_units'])
        self.assertEqual(coast['origin_units'], [186880, 196992])
        land = shape(coast['land'])
        self.assertTrue(land.is_valid)
        self.assertAlmostEqual(land.distance(Point(0, 0)), 8.87, delta=0.01)
        road = LineString(self.site['road335'])
        self.assertAlmostEqual(road.difference(land).length, 8.93, delta=0.01)

    def test_fort_register(self):
        import shapely as sh
        if __package__:
            from .grading import solve, BEARING, DECK
        else:
            from grading import solve, BEARING, DECK
        here = Path(__file__).parent
        land = shape(json.loads((here/'coast.json').read_text())['land'])
        plan = json.loads((here.parents[2]/'tests/fixtures/thorn-compact.json').read_text())
        road = self.site['road346']
        track = self.site['fort_track']
        pin = next(p for p in self.site['neighbours'] if p['id'] == 'fort-thornmoth')
        self.assertEqual(road[0], pin['xy'])
        self.assertEqual(len(road), 60)
        self.assertEqual(track['junction_links'], ['345', '347'])
        self.assertEqual(track['water_vertices'], [0, 1, 2, 3])
        self.assertAlmostEqual(LineString(road[:16]).difference(land).length, 32.62, places=2)
        self.assertAlmostEqual(land.boundary.intersection(LineString([(-166, -45), (-166, -32)])).y,
                               -40.7944, places=3)
        # Exercise both independent and joint plans using the documented dry approach.
        width, toll = plan['roads']['Thornmoth']
        self.assertEqual(toll[:7], road[15:8:-1])
        self.assertTrue(land.covers(LineString(toll).buffer(max(4.0, width/2 + 1.38))))
        self.assertEqual(toll[-1], plan['roads']['Salt Way'][1][0])
        plan.pop('fort', None)
        with self.assertRaisesRegex(ValueError, 'neighbouring place'):
            solve(plan, self.site, land)
        plan['fort'] = dict(id='fort-thornmoth', x=-166, y=-66, side=40)
        field = solve(plan, self.site, land)
        self.assertFalse(field.protected.contains(Point(*road[0])))
        for neighbour in self.site['neighbours']:
            if neighbour['id'] != 'fort-thornmoth':
                self.assertTrue(field.protected.contains(Point(*neighbour['xy'])))
        x, y = np.meshgrid(np.arange(-188, -143.9, .25), np.arange(-88, -43.9, .25))
        self.assertTrue(np.all(field(x, y) == BEARING))
        self.assertTrue(np.all(field(*sh.get_coordinates(LineString(toll).segmentize(.1)).T) == BEARING))
        self.assertEqual(field(-166, -41), BEARING)
        self.assertLess(field(-166, -39), -DECK)
        self.assertLess(field(*road[0]), -DECK)
        self.assertEqual(field.report['changedProtected'], 0)
        self.assertEqual(field.report['changedWet'], 0)
        with self.assertRaisesRegex(ValueError, 'dry bearing'):
            solve(dict(plan, fort=dict(plan['fort'], y=-20)), self.site, land)

    def test_cut(self):
        world = np.broadcast_to(np.arange(6849, dtype=np.float32), (5761, 6849))
        record = dict(height=5761, width=6849, origin_world_x=-442368, origin_world_y=360448,
                      sample_units=128, water_level_units=0)
        data, r = cut(world, record, self.site)
        self.assertEqual(r['origin_units'], [186880, 196992])
        self.assertEqual(data.shape, (411, 412))
        self.assertEqual(data[0, 0], 4916)
        self.assertEqual(data[-1, -1], 5327)
        with self.assertRaises(ValueError):
            cut(world, record, dict(self.site, anchor_units=[0, 360448]))

    def test_trial_registration(self):
        if __package__:
            from .trial import read
        else:
            from trial import read
        sub, receipt = read()
        self.assertFalse(receipt['pinned'])
        self.assertEqual(sub.shape, (411, 412))
        self.assertEqual(receipt['origin_units'], [186880, 196992])
        self.assertEqual(receipt['anchor_units'], self.site['anchor_units'])
        self.assertTrue((sub % 8 == 0).all())
        self.assertLess(sub[205, 205], 0)

    def test_grade(self):
        import shapely as sh
        from tempfile import TemporaryDirectory
        if __package__:
            from .grading import solve, BEARING, DECK
        else:
            from grading import solve, BEARING, DECK
        here = Path(__file__).parent
        plan = json.loads((here.parents[2]/'tests/fixtures/thorn-compact.json').read_text())
        land = shape(json.loads((here/'coast.json').read_text())['land'])
        field = solve(plan, self.site, land)
        self.assertEqual(field.report['changedWet'], 0)
        self.assertEqual(field.report['changedCoast'], 0)
        self.assertEqual(field.report['changedProtected'], 0)
        self.assertEqual(field.report['maxBearingError_m'], 0)
        self.assertLess(field.report['maxRoundedError_m'], .015)
        self.assertLessEqual(field.report['maxEditedStep_units'], 127 * 8)
        self.assertGreater(field.report['changedSamples'], 0)
        self.assertLess(field(0., -76.), -DECK)
        self.assertEqual(field(*plan['hist']), BEARING)
        for b in plan['buildings']:
            c, s = np.cos(b['a']), np.sin(b['a'])
            approach = 1.6*b['d'] + 3.5
            self.assertEqual(field(b['x'], b['y']), BEARING)
            self.assertEqual(field(b['x']+s*approach, b['y']-c*approach), BEARING)
            if b['id'] in ('GuildGranary', 'Ulvarys'):
                self.assertEqual(field(b['x']-s*approach, b['y']+c*approach), BEARING)
        for name, (_, line) in dict(plan['roads'], Coldbrine=[3, self.site['road335'][3:44]]).items():
            pts = sh.get_coordinates(LineString(line).segmentize(.1))
            dry = sh.intersects_xy(land, *pts.T)
            if not np.all(dry):
                self.assertEqual(name, 'Salt Way')
                # The raised approach continues to the bridge seat across the last 0.53 m.
                self.assertTrue(np.all(sh.intersects_xy(sh.box(-9, -80, -8, -72), *pts[~dry].T)))
            self.assertTrue(np.all(field(*pts[dry].T) == BEARING))
        for points in [np.array(plan['paddies']), np.array(list(plan['stations'].values()))[:,:2]]:
            self.assertTrue(np.all(field(*points.T) == BEARING))
        # Every dry half-metre bearing, plus angular edges, on the continuous field.
        left, bottom, right, top = field.bounds
        x, y = np.meshgrid(np.arange(left, right, .5), np.arange(bottom, top, .5))
        keep = sh.intersects_xy(field.required, x, y) & sh.intersects_xy(land, x, y)
        self.assertTrue(np.all(field(x[keep], y[keep]) == BEARING))
        with self.assertRaises(ValueError):
            field(900, 2)
        with TemporaryDirectory() as root:
            dest = Path(root)/'LAND.npz'
            with self.assertRaisesRegex(ValueError, 'pinned'):
                field.write(dest)
            self.assertFalse(dest.exists())

    def test_reject_unpinned(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as root:
            root = Path(root)
            db = root / 'newworld/story/data/db'
            db.mkdir(parents=True)
            (db/'terrain_build.jsonl').write_text('{"sha256":"000"}')
            centre = dict(id="thorn", world_x=213176.3, world_y=170762.2)
            (db/'place.jsonl').write_text(json.dumps(centre))
            (root/'out/newworld/terrain').mkdir(parents=True)
            (root/'out/newworld/terrain/heightmap.npy').write_bytes(b'wrong build')
            with self.assertRaisesRegex(ValueError, 'differs'):
                pinned(root, root/'out-cut')
            self.assertFalse((root/'out-cut').exists())


if __name__ == '__main__':
    unittest.main()
