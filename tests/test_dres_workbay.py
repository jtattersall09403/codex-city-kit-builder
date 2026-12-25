"""Recover the rotated WestRim band and reject bad room and wall stations."""
from collections import Counter
from copy import deepcopy
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'cities/thorn'
for folder in ('kits/core', 'kits/materials', 'kits/blackwood', 'kits/thornmarsh',
               'review', 'cities/thorn/workshop/construction'):
    sys.path.insert(0, str(ROOT / folder))

import daylight
import dres_control
import dres_section
import dres_workbay
import roomkit
import thorn_rooms
from fabric import Fabric


class WorkBay(unittest.TestCase):
    def setUp(self):
        # Use the authored plot and the real exterior assembly without a staged site.
        # Fail if the stock trial ever reads a second plan alongside the district.
        paths = {'../../cities/thorn/blocks/district.json': SITE/'blocks/district.json'}
        with patch.object(dres_control, 'read', side_effect=lambda p: roomkit.read(paths[p])):
            self.plot, self.band, self.builders = dres_workbay.section(west_rim=True)
        self.options = dict(expected=dres_section.WestRim.schedule, cell_type=dres_section.WestRim)

    def test_actual_band_and_default_room(self):
        keys = Counter(row[0] for row in self.band['layout'])
        self.assertEqual(keys, {'TmDresSolid': 5, 'TmDresLight': 4, 'TmDresEntry': 1, 'Leaf': 1})
        self.assertEqual(set(keys), set(self.builders))
        record, build = thorn_rooms.bind(self.plot, self.band, **self.options)
        self.assertIs(type(build.__self__), dres_section.WestRim)
        self.assertEqual(record['programme']['walls'], [['WDW', 'SS', 'SSS', 'WW']])
        for level in (0, 1):
            fabric = Fabric(record['shell'], level)
            build(fabric)
            windows = [s[1:3] for s in fabric.sockets if s[0] == 'daylight']
            self.assertCountEqual([tuple(round(v, 3) for v in p) for p in windows],
                                  [(-3.2, -2.946), (3.2, -2.946), (-4.546, 1.6), (-4.546, -1.6)])
        with self.assertRaises(ValueError):
            thorn_rooms.bind(self.plot, self.band)
        legacy, build = thorn_rooms.bind(self.plot, dres_control.exterior(self.plot))
        self.assertIs(type(build.__self__), thorn_rooms.Cell)
        self.assertEqual(legacy['programme']['walls'], [['WDW', 'WW', 'WWW', 'WW']])
        for field in ('checks', 'services', 'reserves', 'arrival', 'transform', 'slot'):
            self.assertEqual(legacy[field], record[field])

    @patch.dict(os.environ, KEEP_BURIED='1', KIT_PROFILE='game')
    def test_bake_from_physical_band(self):
        meta = roomkit.read(ROOT/'kits/materials/scales.json')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exterior, _ = roomkit.bake(root/'band', self.builders, self.band['layout'],
                                       meta, interior=False)
            self.assertTrue(exterior['pieces']['TmDresSolid']['hulls'])
            record = thorn_rooms.bake_one(root/'rooms', self.plot, exterior, meta, **self.options)
            folder = root/'rooms'/record['shell']
            city = roomkit.read(folder/'atlas/city.json')
            shell = city['pieces'][record['shell']]
            self.assertEqual(sum(s[0] == 'daylight' for s in shell['sockets']), 4)
            for level in ('0', '1'):
                self.assertTrue({'dreslime', 'dresochre'} <= {m for m, *_ in shell[level]})
            front, panes = daylight.glass(root/'band/atlas', exterior=True)
            self.assertEqual(set(panes), {'TmDresLight'})
            outside = list(daylight.placed(front, daylight.plates(panes)))
            survey = daylight.record(record, folder/'atlas', outside)
            self.assertEqual(len(survey['openings']), 4)
            for row in survey['openings']:
                self.assertEqual(row['state'], 'paired')
                self.assertFalse(row['emit'])
                candidate, = row['exteriorCandidates']
                self.assertEqual(candidate['material'], 'amber')
                self.assertLess(candidate['offAxisM'], .001)
                self.assertLess(abs(candidate['depthM']), .001)
            # A gable of the same material must not become an extra light.
            front['pieces']['TmDresLight']['sockets'] = []
            with patch.object(daylight, 'read', return_value=front):
                self.assertFalse(daylight.glass(root/'band/atlas', exterior=True)[1])
            self.assertEqual(record['enclosure']['escaped'], 0)
            self.assertEqual(roomkit.read(folder/'clearance.json')['status'], 'clear')

    def test_missing_side_panel_duplicate_and_wrong_bay(self):
        # Side runs otherwise default to S in housing.recover, even when absent.
        rows = self.band['layout']
        i, j = [k for k, row in enumerate(rows) if row[0] == 'TmDresSolid'][:2]
        missing = deepcopy(self.band)
        del missing['layout'][i]
        duplicate = deepcopy(self.band)
        duplicate['layout'][i] = rows[j].copy()  # Same count, wrong occupied station.
        shifted = deepcopy(self.band)
        shifted['layout'][i][1] += .015
        wrong = deepcopy(self.band)
        wrong['layout'][i][0] = 'TmDresLight'
        for source, message in ((missing, 'missing physical panel'), (duplicate, 'wall overlap'),
                                (shifted, 'wall off grid'), (wrong, 'window or door mismatch')):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                thorn_rooms.bind(self.plot, source, **self.options)

    def test_bake_rejects_moved_stations_and_extra_light(self):
        record, build = thorn_rooms.bind(self.plot, self.band, **self.options)
        fabric = Fabric(record['shell'], 0)
        build(fabric)
        with tempfile.TemporaryDirectory() as tmp:
            for tag in ('load', 'arrival', 'daylight'):
                sockets = [list(s) for s in fabric.sockets]
                station = next(s for s in sockets if s[0] == tag)
                if tag == 'daylight':
                    sockets.append(station.copy())
                else:
                    station[1] += .015
                model = {'pieces': {record['shell']: {'sockets': sockets}}}
                with self.subTest(tag=tag), patch.object(roomkit, 'bake', return_value=(model, [])), \
                        patch.object(roomkit, 'seat'), self.assertRaisesRegex(
                            ValueError, 'window count' if tag == 'daylight' else tag):
                    thorn_rooms.bake_one(Path(tmp), self.plot, self.band, {}, **self.options)


if __name__ == '__main__':
    unittest.main()
