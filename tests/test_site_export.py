"""Detached SSE handoff checks. Surface and collision tests need no SDK or city."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'targets/skyrim-se'))
import site_export as target


class SiteTransfer(unittest.TestCase):
    def test_move_and_rotate(self):
        city = dict(pieces={'Pier': {'sockets': [['rim', 1, 0, 2, .4], ['rim', 0, 1, 2, 0]]},
                            'Leaf': {'sockets': []}},
                    layout=[['Pier', 0, 0, 0, math.pi/2, 'Wharf', 2, 1, 1],
                            ['Leaf', 1, 2, 0, 0, 'Wharf', 1, 1, 1]])
        _, refs, points = target.placement_data(city, 'bay', [-2, 4095, 3])
        np.testing.assert_allclose(points[0]['position'], [-2, 4235, 143])
        self.assertAlmostEqual(points[0]['yaw'], -math.pi/2-math.atan2(2*math.sin(.4), math.cos(.4)))
        self.assertNotEqual(points[0]['id'], points[1]['id'])
        self.assertEqual(refs[0]['cell'], [-1, 0])
        self.assertEqual(refs[1]['id'], target.reservations.identity('Wharf/entry.1', 'bay'))
        city['layout'][0][1:5] = [9, 0, 1, .3]
        city['layout'].reverse()
        _, moved, new = target.placement_data(city, 'bay', [0, 0, 0])
        self.assertEqual([p['id'] for p in refs + points], [p['id'] for p in moved[::-1] + new])
        for ns, shell in [('bay', 'Loft'), ('bay2', None)]:
            _, other, _ = target.placement_data(city, ns, [0, 0, 0], shell)
            self.assertNotEqual(refs[1]['id'], other[0]['id'])

    def test_collision_transform(self):
        h = [1, 0, .5, 2, 1, .5, .8, -.6, 0, .6, .8, 0, 0, 0, 1]
        correct = np.array([[1+.8*x-.6*y, .6*x+.8*y, .5+z]
                            for x in (-1, 1) for y in (-.5, .5) for z in (-.25, .25)])
        tris = np.resize(correct*[140, 70, 70], (12, 3, 3))
        self.assertLess(target.error([h], tris, [2, 1, 1]), 1e-9)
        # Matching count with one corner drifting beyond the tolerance must fail.
        tris[1, 0, 1] += .051
        self.assertGreater(target.error([h], tris, [2, 1, 1]), .05)
        with self.assertRaises(ValueError):
            target.error([h], tris[:-1], [2, 1, 1])

    def test_room_links(self):
        slot = 'Old/entry.1'
        record = dict(exterior='Old', slot=slot, door='Leaf', exteriorOrdinal=5,
                      transform=[1, 0, 0, 3], exteriorPose=[0, 2, 0, .4], galleries=[], arrival=[0]*4)
        edge = dict(ordinal=5, id='out', piece='Leaf', type='DOOR', address=slot, yaw=-.4,
                    position=[27, 142, 1])
        inside = dict(ordinal=1, id='in', piece='Leaf', type='DOOR', yaw=-3, position=[70, 0, 0])
        exterior = dict(refs=[edge], origin=[27, 2, 1])
        interior = dict(refs=[inside], origin=[0]*3, shell='Home',
                        sockets=[dict(label='arrival', position=[0]*3, yaw=0)])
        h = dict(loadSlot=slot, leaf=record['exteriorPose'], approach=[0, 1, 0])
        links = target.links_for(exterior, interior, record, h)
        self.assertEqual(links[0]['approach'], [27, 72, 1])
        self.assertEqual(links[0]['interior'], 'in')
        edge['position'][1] -= 1
        with self.assertRaisesRegex(ValueError, 'Changed door'):
            target.links_for(exterior, interior, record, h)

    def test_duplicate_names(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'index.json'
            path.write_text('{"North/Shop": 0,"North/Shop": 1}')
            with self.assertRaisesRegex(ValueError, 'Duplicate key'):
                target.load(path)

    def test_owner_and_repeated_reserves(self):
        root = dict(id='A', piece='North', section='Shop', type='STAT')
        leaf = dict(id='B', piece='Leaf', section='Shop', type='DOOR', address='inside',
                    position=[0,0,0], yaw=math.pi)
        record = dict(exterior='Shop', arrival=[0,1,0,0],
                      reserves=[dict(role='bed', position=[x,1,0,0]) for x in (-2, 2)])
        def marker(name, x, y, yaw=0):
            return dict(owner='A', id=f'{name}/{x}', label=name, position=[70*x,70*y,0], yaw=yaw)
        points = [marker('load',0,0,-math.pi), marker('arrival',0,1),
                  marker('reserve-bed',-2,1), marker('reserve-bed',2,1)]
        group = dict(shell='North', refs=[root, leaf], sockets=points, origin=[0]*3)
        target.check_frames(group, record)
        self.assertEqual(leaf['frame'], 'load/0')
        leaf['section'] = 'Other'
        with self.assertRaisesRegex(ValueError, 'owner'):
            target.check_frames(group, record)
        leaf['section'] = 'Shop'
        record['reserves'][1]['position'][0] = -2
        with self.assertRaisesRegex(ValueError, 'Unbound reserve'):
            target.check_frames(group, record)
        record['reserves'][1]['position'][0] = 2
        points.append(marker('load',0,0))
        points[-1]['yaw'] = math.pi
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            target.check_frames(group, record)

    def test_actual_entry_sweep(self):
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            (directory/'atlas').mkdir()
            path = directory/'atlas/city0.bin'
            vertices = np.zeros((9,8), '<f4')
            vertices[:6,:3] = [(-2,-2,0), (2,-2,0), (2,2,0), (2,2,0), (-2,2,0), (-2,-2,0)]
            vertices[6:,:3] = [(-1,.8,0), (1,.8,0), (0,.8,2)]
            vertices.tofile(path)
            axes = np.eye(3).ravel().tolist()
            room = {'0': [['oak',0,6]], 'hulls': [[0,0,-.1,4,4,.2,*axes]]}
            city = dict(layout=[['Roof',0,0,0,0,'Host',1,1,1]], pieces={'Roof':room})
            record = dict(exterior='Host', transform=[0,0,0,math.pi], arrival=[0,1,.02,0])
            lines = target.arrival_route(record)
            actual = target.entry_clearance(directory, city, lines)
            self.assertEqual(set(actual), {'collision', 'render'})
            record['arrival'][0] = 12
            with self.assertRaisesRegex(ValueError, 'unsupported door'):
                target.entry_clearance(directory, city, target.arrival_route(record))
            room['0'][0][2] = 9
            with self.assertRaisesRegex(ValueError, 'render'):
                target.entry_clearance(directory, city, lines)
            room['hulls'].append([0,.8,1,1,.05,2,*axes])
            with self.assertRaisesRegex(ValueError, 'collision'):
                target.entry_clearance(directory, city, lines)

    def test_reject_partial_builds(self):
        with tempfile.TemporaryDirectory() as td:
            site = Path(td)/'Site'
            for name in ('survey', 'rooms', 'Review', 'atlas'):
                (site/name).mkdir(parents=True)
            def write(name, obj):
                (site/name).write_text(json.dumps(obj))
            h = dict(interior=dict(shell='North', revision='stale'))
            write('survey/site.json', dict(fabrication=dict(profile='game'), houses={'Shop': h},
                                           signs=dict(reviewRequired=[])))
            write('rooms/index.json', {'Shop': {}})
            write('Review/clearance.json', {'North': dict(revision='stale', status='blocked')})
            output = site.parent/'Game'
            with self.assertRaisesRegex(ValueError, 'Blocked'):
                target.transfer(site, output, 'unused', 'bay', [0, 0, 0])
            self.assertFalse(output.exists())
            for name in target.FILES:
                (site/'atlas'/name).write_bytes(b'')
            hashes = {f: sha256(b'').hexdigest() for f in target.FILES}
            (site/'atlas/city1.bin').write_bytes(b'stale')
            with self.assertRaisesRegex(ValueError, 'Stale atlas'):
                target.atlas_data(site, hashes)


if __name__ == '__main__':
    unittest.main()
