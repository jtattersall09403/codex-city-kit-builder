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
