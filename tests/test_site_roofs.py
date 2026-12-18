"""Portable site roof options and export provenance. No writer required."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/folder))
import settlement
import site_export


class SiteRoofs(unittest.TestCase):
    rows = [['Pan2'], ['RainShoe'], ['Pan2'], ['Hip3x3']]

    def test_choice(self):
        select = settlement.distant_roofs
        with patch.dict(os.environ, KIT_PROFILE='game'):
            self.assertIsNone(select({}, self.rows))
            self.assertIsNone(select({'firedRoofs':False}, self.rows))
            self.assertEqual(select({}, self.rows, fired_roofs=True), ['Hip3x3', 'Pan2'])
            self.assertEqual(select({'firedRoofs':True}, self.rows), ['Hip3x3', 'Pan2'])
            self.assertEqual(select({'firedRoofs':True}, [['RainShoe']]), [])
            for v in (0, 'false', None):
                with self.assertRaisesRegex(ValueError, 'boolean'):
                    select({'firedRoofs':v}, self.rows)
        with patch.dict(os.environ, KIT_PROFILE='source'):
            self.assertIsNone(select({}, self.rows))
            with self.assertRaisesRegex(ValueError, 'KIT_PROFILE=game'):
                select({}, self.rows, fired_roofs=True)

    def test_far_selection(self):
        def far(m):
            return {'1':[[m,0,3]]}
        city = dict(layout=self.rows, surfaces={},
                    pieces={'Pan2':far('clay'), 'Hip3x3':far('clay'), 'RainShoe':far('clay')})
        old = dict(exteriorLeafcards=False)
        chosen = dict(old, firedRoofKeys=['Hip3x3', 'Pan2'])
        site_export.check_fabrication(city, old)
        with self.assertRaisesRegex(ValueError, 'material'):
            site_export.check_fabrication(city, chosen)
        for name in chosen['firedRoofKeys']:
            city['pieces'][name] = far('fired')
        site_export.check_fabrication(city, chosen)
        for mismatch in (old, dict(old, firedRoofKeys=['Pan2']), dict(chosen, exteriorLeafcards=True)):
            with self.assertRaisesRegex(ValueError, 'changed'):
                site_export.check_fabrication(city, mismatch)
        city['pieces']['Pan2']['1'].append(['clay',3,3])
        with self.assertRaisesRegex(ValueError, 'material'):
            site_export.check_fabrication(city, chosen)


if __name__ == '__main__':
    unittest.main()
