"""The explorer offers only pages whose data a build actually holds."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import types
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'viewer'))
import viewer_manifest


class ViewerManifest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        self.atlas = Path('atlas')
        self.atlas.mkdir()
        stub = types.ModuleType('heraldry')
        stub.boards, stub.groups = {'round': 'Seal'}, {'Oar': 'ferry'}
        held = sys.modules.get('heraldry')
        sys.modules['heraldry'] = stub
        self.addCleanup(lambda: sys.modules.__setitem__('heraldry', held) if held else sys.modules.pop('heraldry'))

    def read(self):
        viewer_manifest.write()
        text = (self.atlas/'available.js').read_text()
        return json.loads(text.strip()[len('window.available='):-1])

    def test_gallery_needs_its_catalogue(self):
        (self.atlas/'stills.html').write_text('<title>Sheet</title>')
        (self.atlas/'Weir.jpg').write_bytes(b'j')
        data = self.read()
        self.assertFalse(data['gallery'])
        self.assertEqual((data['stills'], data['rooms'], data['paths'], data['register']), (['Weir'], False, False, False))
        (self.atlas/'stills').mkdir()
        (self.atlas/'stills/version.txt').write_text('7')
        self.assertFalse(self.read()['gallery'])
        (self.atlas/'stills/catalogue.js').write_text('load([])')
        self.assertTrue(self.read()['gallery'])
        (self.atlas/'stills.html').unlink()
        self.assertFalse(self.read()['gallery'])

    def test_study_needs_every_tile(self):
        for name, tiles in (('Whole', 12), ('Short', 11)):
            (self.atlas/'studies'/name/'grid').mkdir(parents=True)
            (self.atlas/'studies'/name/'pair.jpg').write_bytes(b'j')
            for i in range(tiles):
                (self.atlas/'studies'/name/f'grid/{i%4}_{i//4}.jpg').write_bytes(b'j')
        self.assertEqual(self.read()['studies'], ['Whole'])


if __name__ == '__main__':
    unittest.main()
