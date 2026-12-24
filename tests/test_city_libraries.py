import sys, json, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import city


class Libraries(unittest.TestCase):
    def tearDown(self):
        city.configure()

    def test_alternate_then_original(self):
        city.configure("thorn")
        self.assertEqual(city.namespace(), 'thorn')
        self.assertIn("kits/thornmarsh", city.FOLDERS)
        self.assertNotIn("cities/gideon", city.FOLDERS)
        city.configure()
        self.assertEqual(city.namespace(), 'gideon')
        self.assertNotIn("kits/thornmarsh", city.FOLDERS)

    def test_bad_libraries(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for libs in (['../../review'], ['core'], ['blackwood'] * 2, 'blackwood'):
                (path / 'kit.json').write_text(json.dumps(dict(libraries=libs)))
                with self.assertRaises(ValueError):
                    city.kit_config(path)

    def test_nested_workshop(self):
        city.configure("thorn")
        folders = [ROOT / name for name in city.FOLDERS]
        market = city.SITE / 'workshop/market'
        self.assertIn(market, folders)
        self.assertIn(city.SITE / 'workshop/site', folders)
        sources = [p for folder in folders for p in folder.glob('*.py')]
        self.assertEqual(len(sources), len({p.name for p in sources}))
        self.assertIn(market / 'market_sample.py', sources)
        self.assertEqual(set(city.SITE.glob('workshop/*/*.py')), {
            p for p in sources if p.is_relative_to(city.SITE / 'workshop')})
        self.assertFalse(any(p.is_relative_to(city.SITE) for p in city.site_sources()))
        city.configure()
        self.assertFalse(any('workshop/' in name for name in city.FOLDERS))

    def test_bad_workshop_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / 'sample'
            (site / 'lab').mkdir(parents=True)
            (site / 'escape').symlink_to(Path(tmp), target_is_directory=True)
            for paths in ('lab', ['lab', 'lab'], ['..'], ['lab/..'], ['escape'], ['absent'], [5]):
                with self.subTest(paths=paths):
                    (site / 'kit.json').write_text(json.dumps(dict(libraries=[], sourceFolders=paths)))
                    with self.assertRaises(ValueError):
                        city.kit_config(site)

    def test_prepare_nested_twice_and_reject_wrong_site(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / 'cities/sample'
            lab = site / 'workshop/lab'
            lab.mkdir(parents=True)
            for name in ('plan.json', 'views.json'):
                (site / name).write_text('{}')
            (site / 'kit.json').write_text(json.dumps(dict(
                libraries=[], driver='sample', sourceFolders=['workshop/lab'])))
            (lab / 'sample.py').write_text('result = 7')
            (root / 'tools').mkdir()
            for part in ('lite', 'sheets'):
                (root / 'kits/core' / part).mkdir(parents=True)
            for name in ('bc3_audit.py', 'colour_audit.py'):
                (root / 'tools' / name).touch()
            out = root / 'prepared'
            with patch.multiple(city, ROOT=root, SITE=site, OUT=out, CACHE=root / 'tmp'):
                dirs = city.source_folders(site)
                for path in dirs:
                    (root / path).mkdir(parents=True, exist_ok=True)
                with patch.object(city, 'FOLDERS', dirs):
                    city.prepare()
                    city.prepare()
                    self.assertEqual((out / 'src/sample.py').read_text(), 'result = 7')
                    record = json.loads((out / 'sources.json').read_text())
                    self.assertEqual(record['sample.py'], 'cities/sample/workshop/lab/sample.py')
                    with patch.object(city, 'SITE', root / 'cities/other'):
                        with self.assertRaisesRegex(ValueError, 'already belongs'):
                            city.prepare()
                    (site / 'sample.py').touch()
                    with self.assertRaisesRegex(RuntimeError, 'source name collision'):
                        city.prepare()
