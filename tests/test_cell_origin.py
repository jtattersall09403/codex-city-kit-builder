"""The site offset belongs only to the exterior, never to a rehearsal split."""
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('targets/skyrim-se', 'review', 'src'):
    sys.path.insert(0, str(ROOT / folder))
import site_export as target
import cell_rehearsal


class CellOrigin(unittest.TestCase):
    def test_shifted_exterior_and_scaled_interior(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            room = root / 'rooms' / 'Loft'
            atlas = room / 'atlas'
            for folder in [root/'survey', root/'Review', root/'atlas', atlas]:
                folder.mkdir(parents=True)

            def write(name, value):
                (root / name).write_text(json.dumps(value))

            # Independent rotated street entrance. Arrival and station in local space.
            host = 'Market/Loft'
            slot = host + '/entry.1'
            outside = [2, -4, .3, math.pi/2]
            approach = [3, -4, .3]
            leaf = [1, 0, 0, math.pi]
            arrival = [1, 1, .02, 0]
            write('atlas/city.json', dict(
                layout=[['Bay', *outside, host, 1, 1, 1], ['Leaf', *outside, host, 1, 1, 1]],
                pieces=dict(Bay=dict(sockets=[['load', 0, 0, 0, 0]]), Leaf=dict(sockets=[]))))
            # A shell split at 3 m, a separate loading door and a rotated scaled trim.
            quad = [[0, 0], [4, 0], [4, 4], [4, 4], [0, 4], [0, 0]]
            points = [[x, y, z] for z in (0, 6) for x, y in quad]
            points.extend([[0, 0, 0], [0, 0, 2], [.8, 0, 0]])
            v = np.pad(np.asarray(points, '<f4'), ((0, 0), (0, 5)))
            for f in ('city0.bin', 'city1.bin'):
                v.tofile(atlas/f)
            city = dict(layout=[['Loft', 0, 0, 0, 0, host, 1, 1, 1],
                                ['Leaf', *leaf, host, 1, 1, 1],
                                ['Trim', 3.2, 2.7, 1.5, .53, host, .83, 1.11, 1.57]],
                        pieces={'Loft': {'0': [['oak', 0, 12]], 'sockets': [['load', *leaf], ['arrival', *arrival]]},
                                'Leaf': {'0': [['oak', 384, 3]], 'sockets': []},
                                'Trim': {'0': [['oak', 384, 3]], 'sockets': [['edge', .8, 0, 0, 0]]}})
            write('rooms/Loft/atlas/city.json', city)
            revision = hashlib.sha256(b''.join((atlas/k).read_bytes() for k in target.FILES)).hexdigest()
            rec = dict(shell='Loft', revision=revision, exterior=host, name=host, slot=slot, door='Leaf',
                       transform=leaf, exteriorOrdinal=1, exteriorPose=outside, arrival=arrival, galleries=[],
                       reserves=[], lights=[], routes=dict(stair=[[1, 1, 0], [1, 1, 3]]))
            write('rooms/Loft/room.json', rec)
            write('rooms/index.json', {host: rec})
            write('Review/clearance.json', dict(Loft=dict(revision=revision, status='clear', name=host, slots=[])))
            house = dict(interior=dict(shell='Loft', revision=revision, slot=slot), leaf=outside, approach=approach,
                         outward=[1, 0], loadSlot=slot)
            write('survey/site.json', dict(name='Test', houses={host: house}, signs=dict(reviewRequired=[]),
                  fabrication=dict(profile='game'), geometrySHA256={}, sourceSHA256='trial',
                  paths={host: [[6, -4, .3], approach]}, stations={host: approach}))

            # Exercise build, including all door and frame validation. Stub only file emission.
            def emit(directory, expected, output, writer, namespace, origin, shell=None, *, paths, fabrication=None):
                city = target.load(directory/'atlas/city.json')
                _, refs, sockets = target.placement_data(city, namespace, origin, shell)
                return dict(shell=shell, refs=refs, sockets=sockets, reservations=[], revision=expected)

            def trial(origin):
                with patch.object(target, 'emit', side_effect=emit):
                    # emit is stubbed, so there are no meshes to pack. Packing is tested in test_pack.
                    return target.build(root, root/'trial', root/'survey/site.json', 'Reach', origin, modular=True)

            offset = [8761.25, -12461.5, 819.75]
            a, b = trial([0]*3), trial(offset)
            self.assertEqual(a['cells'][1], b['cells'][1])
            self.assertEqual(a['links'][0]['arrival'], b['links'][0]['arrival'])
            np.testing.assert_allclose(np.subtract(b['links'][0]['approach'], a['links'][0]['approach']), offset)
            plan = dict(cuts=[dict(z=3, openings=[[[.5, .5], [1.5, 1.5]]])])
            report = cell_rehearsal.observe(root/'rooms', 'Loft', plan)
            self.assertEqual(report['revision'], b['cells'][1]['revision'])
            self.assertEqual(report['seams'][0]['crossings'], [['stair', [1., 1.], True]])
            self.assertEqual(report['seams'][0]['interlevelLOS']['missing'], 0)
            _, shapes = cell_rehearsal.geometry(atlas, city)
            for bundle in (a, b):
                group = bundle['cells'][1]
                self.assertEqual(group['origin'], [0, 0, 0])
                # Portal location is already room-local. The only unit conversion is metres to units.
                x, y, _ = bundle['links'][0]['arrival']['position']
                np.testing.assert_allclose([x, y, report['portals'][0][3] * bundle['unitsPerMetre']], [70, 70, 210])
                edge = next(s for s in group['sockets'] if s['label'] == 'edge')
                np.testing.assert_allclose(edge['position'], shapes['2/Trim/oak/0'][2] * 70, atol=.0001)
                self.assertAlmostEqual(edge['yaw'], -.53)


if __name__ == '__main__':
    unittest.main()
