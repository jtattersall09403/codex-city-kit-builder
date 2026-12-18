"""Prepared work links must resolve from a fresh archive at every level."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('city_assets',ROOT/'tools/city.py')
city=importlib.util.module_from_spec(spec)
spec.loader.exec_module(city)

class WorkImages(unittest.TestCase):
    def test_every_public_image(self):
        site=ROOT/'cities/gideon'
        photos=city.work_images(site/'research/Physical')
        for item in json.loads((site/'work.json').read_text())['items']:
            for link in item['links']:
                name=link['href'].split('#')[0].split('?')[0]
                if name.endswith('.jpg'):
                    with self.subTest(item=item['id'],photo=name):
                        self.assertTrue(name in photos or (ROOT/'viewer/web'/name).is_file())

    def test_legacy_and_digest_names(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for level in range(1,4):
                folder=root/f'L{level}-02'
                folder.mkdir()
                (folder/'Door.jpg').write_bytes(b'legacy')
                (folder/('a'*64+'-Door.jpg')).write_bytes(b'new')
            self.assertEqual(set(city.work_images(root)),
                             {f'L{i}02{base}.jpg' for i in range(1,4) for base in ['Door','a'*12]})
            (folder/('a'*12+'b'*52+'-Door.jpg')).write_bytes(b'collision')
            with self.assertRaises(ValueError):
                city.work_images(root)
