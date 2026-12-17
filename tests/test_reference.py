"""A written brief, oriented sheet, independent panel and held-out controls."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPT = Path(__file__).resolve().parents[1]/'tools/reference.py'
spec = importlib.util.spec_from_file_location('site_reference',SCRIPT)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


class Reference(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.output = self.base/'site'/'reference'
        self.input = self.base/'references.json'

    def test_brief_only_fresh_folder_and_verification(self):
        brief = self.base/'brief.md'
        brief.write_text('A market beside a ford. No walls.', encoding='utf8')
        subprocess.run([sys.executable,'-S',str(SCRIPT),'--input',str(brief),'--output',str(self.output)],
                       cwd=self.base,check=True,capture_output=True)
        result = reference.verify(self.output)
        self.assertEqual(result['brief'],brief.read_text())
        self.assertEqual(result['totals']['sources'],0)
        self.assertEqual(result['input']['sha256'],hashlib.sha256(brief.read_bytes()).hexdigest())
        with self.assertRaises(ValueError):
            reference.ingest(brief,self.output)
        (self.output/'input.md').write_text('Changed')
        with self.assertRaises(ValueError):
            reference.verify(self.output)

    def test_holdouts_do_not_bias_scale_or_position(self):
        result = reference.calibration(dict(
            northUp=True, controls=[
                dict(a=[1,1],b=[6,1],metres=10),
                dict(a=[0,1],b=[0,9],metres=16),
                dict(a=[2,3],b=[8,3],metres=14,holdout=True)],
            anchors=[
                dict(id='Pier',pixel=[1,2],metres=[0,0]),
                dict(id='Mill',pixel=[4,6],metres=[3,-4],holdout=True)]),(10,10))
        self.assertEqual(result['metresPerPixel'],2)
        self.assertEqual(result['pixelToEastNorth'],[[2,0,-2],[0,-2,4]])
        self.assertEqual(result['controls'][-1]['residualMetres'],-2)
        self.assertEqual(result['anchors'][-1]['residualMetres'],[3,-4])
        self.assertEqual(result['anchors'][-1]['errorMetres'],5)

    def test_north_right_and_unknown_directions(self):
        data = dict(metresPerPixel=1,anchors=[dict(id='P',pixel=[1,2],metres=[5,9])])
        self.assertNotIn('pixelToEastNorth',reference.calibration(data,(5,5)))
        result = reference.calibration(dict(data,north=[2,0]),(5,5))
        self.assertEqual(result['pixelToEastNorth'],[[0,1,3],[1,0,8]])
        with self.assertRaises(ValueError):
            reference.calibration(dict(data,northUp=True,north=[2,0]),(5,5))
        with self.assertRaises(ValueError):
            reference.calibration(dict(data,controls=[dict(a=[0,0],b=[0,6],metres=4)]),(5,5))

    def test_invalid_manifest_does_not_publish(self):
        for invalid in ('{}','{"brief":"a","brief":"b"}','{"brief":"a","sources":0}'):
            self.input.write_text(invalid)
            with self.assertRaises(ValueError):
                reference.ingest(self.input,self.output)
            self.assertFalse(self.output.exists())

    @unittest.skipUnless(importlib.util.find_spec('PIL'),'Image fixtures use Pillow')
    def test_exif_orientation_panels_and_exact_coverage(self):
        from PIL import Image, ImageOps
        image = Image.new('RGB',(17,11))
        for x in range(image.width):
            for y in range(image.height):
                image.putpixel((x,y),(x*10,y*20,111))
        exif = image.getexif()
        exif[274] = 6
        path = self.base/'sheet.jpg'
        image.save(path,exif=exif)
        single = reference.ingest(path,self.base/'single','map')
        self.assertEqual(single['sources'][0]['kind'],'map')
        self.assertEqual(single['input']['file'],single['sources'][0]['file'])
        source = dict(id='river',path='sheet.jpg',kind='artwork',direction='west',panels=[
            dict(id='wharf',rect=[2,4,9,7],direction='east')])
        self.input.write_text(json.dumps(dict(name='Ford',sources=[source])))
        reference.ingest(self.input,self.output)
        summary = reference.verify(self.output)
        row = summary['sources'][0]
        self.assertEqual(row['size'],[11,17])
        self.assertEqual(row['orientation'],6)
        self.assertEqual((self.output/row['file']).read_bytes(),path.read_bytes())
        self.assertEqual(row['panels'][0]['direction'],'east')
        self.assertEqual(row['direction'],'west')
        with Image.open(path) as original:
            expected = ImageOps.exif_transpose(original)
        for record,box in [(row,[0,0,11,17]),(row['panels'][0],[2,4,11,11])]:
            wanted = expected.crop(box)
            rebuilt = Image.new('RGB',wanted.size)
            area = 0
            self.assertEqual(len(record['grid']),12)
            for crop in record['grid'].values():
                left,top,_,_ = crop['box']
                with Image.open(self.output/crop['file']) as tile:
                    rebuilt.paste(tile,(left-box[0],top-box[1]))
                    area += tile.width*tile.height
            self.assertEqual(area,wanted.width*wanted.height)
            self.assertEqual(rebuilt.tobytes(),wanted.tobytes())
        source['panels'][0]['rect'] = [2,4,10,7]
        self.input.write_text(json.dumps(dict(name='Ford',sources=[source])))
        with self.assertRaises(ValueError):
            reference.ingest(self.input,self.base/'bad')
        self.assertFalse((self.base/'bad').exists())
