"""Exercise both camera paths and all three texture channels on one triangle."""
import importlib.util
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from PIL import Image

SCRIPT=Path(__file__).resolve().parents[1]/'tools/compose_preview.py'
spec=importlib.util.spec_from_file_location('compose_preview',SCRIPT)
preview=importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)


class Preview(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        self.site=root/'trial'
        self.atlas=self.site/'atlas'
        self.atlas.mkdir(parents=True)
        self.plan=root/'site.json'
        self.plan.write_text('{}')
        piece={str(i):[['pine',0,3]] for i in (0,1)}
        model=dict(pieces={'Key':piece},layout=[['Key',3,5,7,0,'Pier',2,1,1]],surfaces={'pine':[1]})
        preview.write(self.atlas/'city.json',model)
        triangle=struct.pack('<24f',*[v for p in [(0,0,0),(1,0,0),(0,1,0)] for v in [*p,0,0,1,0,0]])
        for i in (0,1):
            (self.atlas/f'city{i}.bin').write_bytes(triangle)
        self.assets=root/'assets'
        self.assets.mkdir()
        for name in ('three.core.min.js','three.module.min.js','RGBELoader.js','OrbitControls.js','sky.hdr',
                     'pine.webp','pine_n.webp','pine_r.webp'):
            (self.assets/name).write_text('sample')
        Image.new('RGB',(32,32),(68,99,135)).save(self.assets/'pine.webp',lossless=True)
        preview.write(self.assets/'response.json',{'pine':dict(normal=1.,metal=0.,specular=.3)})

    def stage(self,url='../'):
        return preview.stage(self.site,self.plan,self.assets,url)

    def test_shared_urls_and_transformed_bounds(self):
        result=self.stage('../../atlas/')
        self.assertEqual(result['triangles'],[1,1])
        self.assertEqual(result['resources'],8)
        self.assertEqual(preview.read(self.atlas/'views.json')['Approach'][1],[4.,5.5,7.])
        self.assertEqual(preview.read(self.atlas/'site.json')['assetBase'],'../../atlas/')
        self.assertIn('../../atlas/OrbitControls.js',(self.atlas/'index.html').read_text())
        self.assertFalse({p.name for p in self.assets.iterdir()} & {p.name for p in self.atlas.iterdir()})
        self.assertEqual([f.name for f in self.atlas.glob('*.webp')],['preview.webp'])
        with Image.open(self.atlas/'preview.webp') as image:
            self.assertEqual(image.size,(128,128))
        self.assertEqual(preview.read(self.atlas/'site.json')['preview']['names'],['pine'])
        self.assertFalse((self.atlas/'sky.hdr').exists())
        self.assertTrue(all(not r['accepted'] for r in preview.read(self.atlas/'register.json')['rows']))

    def test_leaf_alpha(self):
        key=self.assets/'leafcards.webp'
        rgba=Image.new('RGBA',(128,128),(60,71,97,255))
        rgba.save(key,lossless=True)
        with self.assertRaisesRegex(ValueError,'masked'):
            preview.preview_sheet(self.assets,{'leafcards':{}},self.atlas)
        rgba.paste((0,0,0,0),(0,0,64,128))
        rgba.save(key,lossless=True)
        preview.preview_sheet(self.assets,{'leafcards':{}},self.atlas)
        with Image.open(self.atlas/'preview.webp') as image:
            self.assertEqual(image.getchannel('A').getextrema(),(0,255))

    def test_named_camera(self):
        pose={'Existing':[[0,-3,2],[0,0,1],28]}
        preview.write(self.plan.with_suffix('.views.json'),pose)
        self.assertEqual(self.stage()['cameras'],['Existing'])
        self.assertEqual(preview.read(self.atlas/'views.json'),pose)

    def test_unavailable_asset_or_invalid_url(self):
        with self.assertRaises(ValueError):self.stage('https://example.com/')
        (self.assets/'pine_r.webp').unlink()
        with self.assertRaisesRegex(ValueError,'pine_r.webp'):self.stage()


if __name__=='__main__':
    unittest.main()
