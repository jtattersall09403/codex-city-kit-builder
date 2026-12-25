"""Check the optional gilt's finish handoff without widening base-stock refresh."""
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,sys,unittest
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
for d in ('kits/materials','targets/skyrim-se'):
    sys.path.append(str(ROOT/d))
import finish,stock_refresh,native_maps,surface_bake

class GiltFinish(unittest.TestCase):
    def test_base_choices_and_gilt_opt_in(self):
        expected=('freestone','ivory','basalt','leaf','amber','glaze','madder',
                  'shadow','moss','ashlar','flags')
        self.assertEqual(finish.refreshed_fields(),expected)
        self.assertEqual(stock_refresh.CHOICES,expected)
        sites=ROOT/'cities'
        for name in ('gideon','thorn'):
            m=sites/name/'kit.json'
            recipes=json.loads(m.read_text()).get('materialRecipes',[]) if m.is_file() else []
            self.assertEqual('gilt' in recipes,name=='thorn')

    def test_bad_opt_in_fails_before_writing(self):
        with TemporaryDirectory() as tmp,chdir(tmp):
            Path('plans').mkdir();Path('materials').mkdir()
            Path('plans/kit.json').write_text('{"materialRecipes":"gilt"}')
            env={**os.environ,'PYTHONPATH':os.pathsep.join(
                str(ROOT/d) for d in ('kits/core','kits/materials')),
                'OPENBLAS_NUM_THREADS':'1'}
            r=subprocess.run([sys.executable,str(ROOT/'kits/materials/surfaces.py')],
                             env=env,text=True,capture_output=True)
            self.assertNotEqual(r.returncode,0)
            self.assertIn('invalid optional materialRecipes',r.stderr)
            self.assertEqual(list(Path('materials').iterdir()),[])

    def test_gilt_stale_roughness_rejected(self):
        with TemporaryDirectory() as tmp,chdir(tmp):
            p=Path('materials');p.mkdir();Path('atlas').mkdir()
            (p/'index.json').write_text('{"gilt":[1,123,0.161]}')
            Image.new('RGB',(2048,2048),(151,121,71)).save(p/'gilt.png')
            normal=Image.new('RGB',(2048,2048),(128,128,254))
            normal.save(p/'gilt_n.png')
            finish.bake('gilt')
            before=finish.game_mask('gilt').tobytes()
            normal.paste((217,128,218),(128,384,1600,980))
            normal.save(p/'gilt_n.png')
            with self.assertRaisesRegex(ValueError,'gilt stale roughness'):
                native_maps.check(encode=True)
            with self.assertRaisesRegex(ValueError,'gilt stale roughness'):
                surface_bake.ensure(['gilt'],audit=False)
            self.assertFalse(list(Path().rglob('*.dds')))
            finish.bake('gilt')
            self.assertNotEqual(finish.game_mask('gilt').tobytes(),before)

if __name__=='__main__':unittest.main()
