"""Isolated source handoff, omitted city dependencies and drift detection."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import site_kit


class PortableKit(unittest.TestCase):
    def setUp(self):
        base = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(base).resolve()/'Bundle'

    def test_pack_and_move(self):
        site_kit.pack(self.path)
        moved = self.path.rename(self.path.with_name('Moved'))
        site_kit.verify(moved, current=True)
        kit = moved/'kit'
        self.assertFalse((kit/'cities').exists())
        self.assertFalse((kit/'work').exists())
        expected = json.loads((moved/'sources.json').read_bytes())['files']
        for module in ['kits/core/roomkit.py','kits/blackwood/terrace_parts.py',
                       'kits/blackwood/base_stock.py','kits/core/street_turn.py']:
            self.assertIn(module, expected)
        result = subprocess.check_output([sys.executable, '-B', 'kit/tools/site_kit.py',
                                          'verify', '.', '--current'], cwd=moved)
        self.assertEqual(json.loads(result)['sources'], len(expected))
        with self.assertRaises(FileExistsError):
            site_kit.pack(moved)

    def test_material_or_source_drift(self):
        site_kit.pack(self.path)
        for filename in ('kits/core/roomkit.py', 'kits/materials/scales.json', 'tools/extra.py'):
            part = self.path/'kit'/filename
            original = part.read_bytes() if part.exists() else None
            part.write_bytes(b'unexpected')
            with self.assertRaisesRegex(ValueError, 'changed files'):
                site_kit.verify(self.path)
            part.unlink()
            if original is not None:
                with self.assertRaisesRegex(ValueError, 'changed files'):
                    site_kit.verify(self.path)
                part.write_bytes(original)
        site_kit.verify(self.path)

    def test_missing_example_report(self):
        site_kit.pack(self.path, example=True)
        with self.assertRaises(FileNotFoundError):
            site_kit.verify(self.path)

    @unittest.skipUnless(shutil.which('git'), 'needs a local git executable')
    def test_first_walk_fetch_without_prepared_city(self):
        # Exercise checkout startup with a file-local source. No network or build.
        git = lambda *args: subprocess.check_output(['git', '-C', self.path, *args],
                                                    stderr=subprocess.STDOUT, text=True)
        self.path.mkdir()
        git('init', '-q')
        git('-c','user.name=Test','-c','user.email=test@invalid',
            '-c','commit.gpgsign=false','commit','-q','--allow-empty','-m','Dependency')
        commit = git('rev-parse','HEAD').strip()
        target = self.path.parent/'Fresh'
        cache = target/'work/scratch'
        with patch.object(site_kit.city, 'CACHE', cache), patch.object(site_kit.city, 'OUT', target/'missing'):
            site_kit.city.checkout('test', self.path.as_uri(), commit)
        self.assertTrue((cache/'test/.git').is_dir())
        self.assertFalse((target/'missing').exists())
