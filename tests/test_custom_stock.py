"""Follow the worked example without an atlas, a mesh writer or a material pack."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(os.environ.get('CITY_KIT_ROOT', Path(__file__).resolve().parents[1]))
SCRIPT = Path(__file__).with_name('custom_stock.py')
if not SCRIPT.exists():
    SCRIPT = ROOT/'review'/'custom_stock.py'


class WorkedSill(unittest.TestCase):
    def test_isolated_replay(self):
        with tempfile.TemporaryDirectory() as td:
            site = Path(td)
            materials = site/'materials'
            materials.mkdir()
            # Flat diagnostic maps exercise file loading, not surface quality.
            (materials/'index.json').write_text('{"freestone":[2,24,1.146]}')
            Image.new('RGB', (8,8), (180,151,128)).save(materials/'freestone.png')
            Image.new('RGB', (8,8), (128,128,255)).save(materials/'freestone_n.png')
            out = site/'results'
            cmd = [sys.executable, '-B', str(SCRIPT.resolve()), '--src', str(ROOT.resolve()),
                   '--width', '320', '--out', 'results']
            subprocess.run(cmd, cwd=site, check=True, stdout=subprocess.DEVNULL)
            data = json.loads((out/'proof.json').read_text())
            self.assertTrue(data['nifSignatureChecked'])
            self.assertFalse(data['nifWritten'])
            views = data['views']
            self.assertEqual([v['triangles'] for v in views], [2040,760,200,200])
            self.assertTrue(all(v['reverse']==0 and v['covered']>9000 for v in views))
            self.assertTrue(all(len(v['section'])==3 for v in views))
            self.assertEqual(views[2]['geometry'], views[3]['geometry'])
            subprocess.run(cmd+['--verify'], cwd=site, check=True, stdout=subprocess.DEVNULL)
            (out/'proof.jpg').write_bytes(b'damaged')
            error = subprocess.run(cmd+['--verify'], cwd=site, capture_output=True, text=True)
            self.assertNotEqual(error.returncode, 0)
            self.assertIn('Replay differs for proof.jpg', error.stderr)
            self.assertEqual((out/'proof.jpg').read_bytes(), b'damaged')


if __name__=='__main__':
    unittest.main()
