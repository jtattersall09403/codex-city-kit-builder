"""Protect the expanded district from stale placement output and retired inputs."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'cities/thorn'
sys.path[:0]=[str(ROOT/'tools'),str(SITE/'workshop/site')]
import city
import thorn_district

class District(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(city.kit_config(SITE)['driver'],'thorn_district')
        brief=thorn_district.plan(SITE)
        self.assertEqual(brief['fort'],[-245,-35])
        self.assertEqual(brief['cityHosts'],48)
        self.assertEqual(brief['publicSpaces'],51)
        self.assertEqual(len(brief['roomBriefs']),52)
        self.assertEqual(len(brief['roomBriefs']['Canal25']['parts']),3)
        self.assertFalse(brief['roomBriefs']['MothBarracks']['parts'])
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'plan.json'
            p.write_bytes((ROOT/'tests/fixtures/thorn-compact.json').read_bytes())
            with self.assertRaisesRegex(ValueError,'expanded district'):
                thorn_district.plan(p.parent)

    def test_stale_products(self):
        with tempfile.TemporaryDirectory() as td, patch.object(city,'SITE',SITE), patch.object(city,'OUT',Path(td)), patch.object(city,'prepare') as prepare, patch.object(city,'run') as run:
            for modular in (True,False):
                with self.assertRaisesRegex(SystemExit,'offline'):
                    city.run_task(SimpleNamespace(task='transfer',modular=modular))
            for name in ('atlas/city0.bin','atlas/city1.bin','atlas/city.json','atlas/rooms','atlas/geometry',
                         'atlas/views.json','atlas/nav-render.json','atlas/response.json','atlas/available.js',
                         'Data/meshes/mock.nif','packed','ProjectDraft','LOD','burial.json','survey/claims.json',
                         'survey/roads.json','survey/fleet.json','survey/layout.json','survey/placements.json','Review/registration.json'):
                p=city.OUT/name
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(b'old')
                with self.subTest(name=name), self.assertRaisesRegex(SystemExit,'clean --out'):
                    city.run_task(SimpleNamespace(task='build'))
                self.assertEqual(p.read_bytes(),b'old')
                p.unlink()
            prepare.assert_not_called()
            run.assert_not_called()

if __name__=='__main__':
    unittest.main()
