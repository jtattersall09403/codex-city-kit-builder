"""Regression tests for floor seating, stale markers and unsupported edges."""
from copy import deepcopy
from math import pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'review'))
import bearing


def plate(z=0., left=-2., right=2., front=-2., rear=2.):
    a, b, c, d = (left, front, z), (right, front, z), (right, rear, z), (left, rear, z)
    return np.array([[a, b, c], [a, c, d]], dtype=float)


class BottomSupport(unittest.TestCase):
    def evaluate(self, surface, hull=None):
        slot = dict(position=[0., 0., 0., 0.], extent=[1., 1., 1.72])
        parts = dict(render=surface, collision=plate() if hull is None else hull)
        return bearing.evaluate(parts, slot, (0., 0.))

    def test_seat_only_the_required_distance(self):
        step, result = self.evaluate(plate(.014))
        self.assertEqual(step[:2], [0., 0.])
        self.assertLessEqual(.014 - step[2], .003)
        self.assertGreater(.014 - step[2], .001)
        for support in result['support'].values():
            self.assertGreaterEqual(support['rays'], 169)
            self.assertEqual(support['hits'], support['rays'])
            self.assertEqual(support['cornerFraction'], 1.)

    def test_reject_missing_or_false_bearing(self):
        wall = np.array([[[-.3, 0., 0.], [-.3, 0., 1.25], [.3, 0., 0.]]])
        tests = [
            ('floating above floor', plate(-.11), plate(-.11)),
            ('vertical wall', np.vstack([plate(), wall]), plate()),
            ('stepped ledge', np.vstack([plate(), plate(.056, .1, .5)]), plate()),
            ('isolated pad', np.vstack([plate(), plate(.036, -.022, .022, -.022, .022)]), plate()),
            ('unsupported edge', plate(.01, -.07, .51), plate()),
            ('missing collision floor', plate(.012), np.empty((0, 3, 3))),
            ('new overhead conflict', np.vstack([plate(.014), plate(1.722)]), plate()),
            ('underside only', plate(.014)[:, ::-1], plate()),
        ]
        for name, surface, hull in tests:
            with self.subTest(name=name):
                step, result = self.evaluate(surface, hull)
                self.assertIsNone(step)
                self.assertTrue(result['reason'])


class PlacementLinks(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.atlas = Path(scratch.name)

    def bake(self, surface, sockets):
        # The ordinary geometry reader consumes eight floats per vertex.
        packed = np.zeros((surface.size // 3, 8), dtype='<f4')
        packed[:, :3] = surface.reshape(-1, 3)
        packed.tofile(self.atlas / 'city0.bin')
        floor = [0., 0., -.05, 4., 4., .1, *np.eye(3).flatten().tolist()]
        return {
            'layout': [['Room', 0., 0., 0., 0., 'Room', 1., 1., 1.]],
            'pieces': {'Room': {'0': [['oak', 0, len(packed)]], 'hulls': [floor], 'sockets': sockets}},
        }

    def test_actor_steps_clear_of_sill_and_preserves_links(self):
        p = [0., 0., 0.]
        actor = dict(role='release', position=[*p, 0.], extent=[1., 1., 1.83])
        route = [[0., .8, 0.], list(p)]
        room = dict(shell='Room', reserves=[actor], checks={'release': p}, routes={'out': route})
        city = self.bake(np.vstack([plate(.006), plate(.037, front=-.65, rear=-.455)]),
                         [['reserve-release', *p, 0.], ['station-release', *p, 0.]])
        result = bearing.fit(self.atlas, city, room)
        self.assertEqual(result['adjusted'], 1)
        pose = room['reserves'][0]['position']
        self.assertGreater(pose[1], .045)
        self.assertLessEqual(pose[1], bearing.DRIFT)
        self.assertLess(pose[2], .01)
        self.assertEqual(room['checks']['release'], pose[:3])
        self.assertEqual(room['routes']['out'][-1], pose[:3])
        self.assertEqual(room['routes']['out'][0], route[0])
        for row in city['pieces']['Room']['sockets']:
            self.assertEqual(row[1:], pose)
        self.assertEqual(actor['position'], [0.] * 4)
        self.assertEqual(route[-1], [0.] * 3)
        self.assertEqual(bearing.verify(self.atlas, city, room)['status'], 'clear')
        before = deepcopy((room, city))
        self.assertEqual(bearing.fit(self.atlas, city, room)['adjusted'], 0)
        self.assertEqual((room, city), before)

    def test_civic_bounds_move_together(self):
        city = self.bake(plate(.012), [
            ['object-desk', 0., 0., 0., 0.],
            ['desk-min', -.5, -.25, 0., 0.],
            ['desk-max', .5, .25, 1., 0.],
        ])
        room = dict(shell='Room', objects={'desk': [0., 0., 0., 1., .5, 1.]})
        self.assertEqual(bearing.fit(self.atlas, city, room)['adjusted'], 1)
        z = room['objects']['desk'][2]
        origin, low, high = city['pieces']['Room']['sockets']
        self.assertEqual(origin[3], z)
        self.assertEqual(low[3], z)
        self.assertAlmostEqual(high[3], 1. + z)

    def test_long_rotated_slot_does_not_use_its_world_bounding_box(self):
        # A raised obstruction in the corner of the world AABB misses the
        # narrow rotated slot. The broad floor is still available below it.
        city = self.bake(np.vstack([plate(.009), plate(.16, .34, .46, -.46, -.34)]), [])
        room = dict(shell='Room', reserves=[
            dict(role='bench', position=[0., 0., 0., pi / 4], extent=[1.4, .21, 1.])
        ])
        self.assertEqual(bearing.fit(self.atlas, city, room)['adjusted'], 1)
        self.assertEqual(room['reserves'][0]['position'][-1], pi / 4)
        self.assertEqual(bearing.verify(self.atlas, city, room)['status'], 'clear')

    def test_no_automatic_shift_into_other_reservations(self):
        city = self.bake(plate(.014), [])
        room = dict(shell='Room', reserves=[
            dict(role='trunk', position=[0., 0., 0., 0.], extent=[.81, .49, .7]),
            dict(role='locker', position=[0., 0., .705, 0.], extent=[.81, .49, .3]),
        ])
        original = deepcopy(room)
        self.assertIn('reserves/0', bearing.fit(self.atlas, city, room)['review'])
        self.assertEqual(room, original)

    def test_vessel_base_and_gate_datum(self):
        city = self.bake(plate(.014), [])
        gate = dict(role='staff gate', position=[-1., 0., 0., 0.], extent=[.9, .11, 2.1], sillLift=.035)
        room = dict(shell='Room', reserve=[dict(use='berth', centre=[.5, 0., 0.], size=[1., .9, .6])],
                    reserves=[gate])
        self.assertEqual(bearing.fit(self.atlas, city, room)['adjusted'], 1)
        self.assertGreater(room['reserve'][0]['centre'][2], .01)
        self.assertEqual(room['reserves'][0], gate)
        self.assertEqual(gate['position'][2], 0.)


if __name__ == '__main__':
    unittest.main()
