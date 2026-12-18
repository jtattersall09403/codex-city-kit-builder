"""A recently replaced relief cannot ship with polish derived from another face."""
import unittest
import sys
import tempfile
from contextlib import chdir
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
for folder in ('kits/materials','targets/skyrim-se'):
    sys.path.append(str(root/folder))
import finish,native_maps,surface_bake


class MatchedFinish(unittest.TestCase):
    def test_stale_roughness_rejected_before_publication(self):
        with tempfile.TemporaryDirectory() as tmp,chdir(tmp):
            materials=Path('materials')
            materials.mkdir()
            Path('atlas').mkdir()
            (materials/'index.json').write_text('{"basalt":[2]}')
            Image.new('RGB',(2048,2048),(85,74,61)).save(materials/'basalt.png')
            normal=Image.new('RGB',(2048,2048),(128,128,254))
            normal.save(materials/'basalt_n.png')
            finish.bake('basalt')
            previous=finish.game_mask('basalt').tobytes()
            normal.paste((217,128,218),(128,384,1600,980))
            normal.save(materials/'basalt_n.png')
            browser=Path('atlas/basalt_r.webp')
            retained=browser.read_bytes()
            with self.assertRaisesRegex(ValueError,'basalt stale roughness'):
                native_maps.check(encode=True)
            self.assertEqual(browser.read_bytes(),retained)
            with self.assertRaisesRegex(ValueError,'basalt stale roughness'):
                surface_bake.ensure(['basalt'],audit=False)
            self.assertFalse(list(Path().rglob('*.dds')))
            finish.bake('basalt')
            self.assertNotEqual(finish.game_mask('basalt').tobytes(),previous)

    def test_independent_masks_and_inconsistent_pigment(self):
        with tempfile.TemporaryDirectory() as tmp,chdir(tmp):
            Path('materials').mkdir()
            Path('atlas').mkdir()
            mono=Image.new('L',(2048,2048),162)
            mono.save('materials/leafcards_r.png')
            finish.check_roughness('leafcards')
            mono.convert('RGB').save('materials/glaze.png')
            Image.new('RGB',mono.size,(128,128,254)).save('materials/glaze_n.png')
            finish.bake('glaze')
            mono.paste(40,(17,79,154,1951))
            mono.convert('RGB').save('materials/glaze.png')
            with self.assertRaisesRegex(ValueError,'glaze stale roughness'):
                finish.game_mask('glaze')


if __name__=='__main__':unittest.main()
