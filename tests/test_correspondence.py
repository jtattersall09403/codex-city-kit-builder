"""Tiny synthetic frames verify manual cross-camera assignments and immutable reports."""
import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

PIL = importlib.util.find_spec('PIL')
if PIL:
    from PIL import Image
    path = Path(__file__).resolve().parents[1]/'review/correspondence.py'
    spec = importlib.util.spec_from_file_location('correspondence', path)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)


@unittest.skipUnless(PIL, 'Install Pillow to test image comparisons')
class Correspondence(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.study = self.root/'study.png'
        self.output = self.root/'review'
        self.mapping = self.root/'input.json'
        image = Image.new('RGB', (29,17))
        for y in range(17):
            for x in range(29):
                image.putpixel((x,y), (x,y,111))
        image.save(self.study)
        self.camera = self.root/'camera.png'
        self.other = self.root/'other.png'
        Image.new('RGB',(100,50),(11,22,33)).save(self.camera)
        Image.new('RGB',(40,80),(44,55,66)).save(self.other)
        self.rows = {k:dict(feature='Feature '+k, note='Observation '+k,
                            image=str(self.camera),rect=[.62,.5,.24,.32]) for k in tool.CELLS}

    def run_tool(self):
        self.mapping.write_text(json.dumps(self.rows))
        return tool.run(self.study,self.mapping,self.output)

    def test_complete_coverage_and_selected_camera(self):
        self.rows['B1'].update(image=str(self.other),rect=[.05,.1,.5,.25],
                               measurements={'widthPx':20},defects=['Gap under tie'])
        self.rows['D1'].update(missing=True,defects=['Missing recess'])
        self.rows['C3']=dict(feature='Hidden soffit',note='Need an upward camera',unavailable=True)
        self.run_tool()
        data=tool.verify(self.output)
        self.assertEqual(data['missing'], ['D1'])
        self.assertEqual(data['unavailable'], ['C3'])
        self.assertEqual(data['counts'], dict(unavailable=1,missing=1,matched=10))
        self.assertEqual(data['cells']['A1']['actualBox'],[62,25,86,41])
        self.assertEqual(data['cells']['B1']['actualBox'],[2,8,22,28])
        self.assertEqual(data['cells']['B1']['measurements']['widthPx'],20)
        self.assertEqual(data['cells']['B1']['source']['sha256'],hashlib.sha256(self.other.read_bytes()).hexdigest())
        with Image.open(self.output/'actual/B1.png') as crop:
            self.assertEqual(crop.size,(20,20))
            self.assertEqual(crop.getpixel((0,0)),(44,55,66))
        self.assertFalse((self.output/'actual/C3.png').exists())
        self.assertTrue((self.output/'actual/D1.png').is_file())
        self.assertIn('Gap under tie',(self.output/'report.md').read_text(encoding='utf-8'))
        result=Image.new('RGB',(29,17))
        area=0
        for k,r in data['cells'].items():
            with Image.open(self.output/r['referenceTile']['file']) as part:
                area+=part.width*part.height
                result.paste(part,r['studyBox'])
        self.assertEqual(area,29*17)
        with Image.open(self.study) as study:
            self.assertEqual(result.tobytes(),study.tobytes())
        self.assertEqual(len(list((self.output/'rows').glob('*.jpg'))),3)
        self.assertEqual(len(list((self.output/'grid').glob('*.jpg'))),12)
        with self.assertRaises(FileExistsError):
            self.run_tool()
        (self.output/'actual/D1.png').write_bytes(b'altered')
        with self.assertRaises(ValueError):
            tool.verify(self.output)

    def test_no_implicit_rect_or_missing_reference_cell(self):
        self.rows['A1'].pop('rect')
        with self.assertRaises(ValueError):
            self.run_tool()
        self.assertFalse(self.output.exists())
        self.rows.pop('D3')
        with self.assertRaises(ValueError):
            self.run_tool()
        with self.assertRaises(ValueError):
            tool.parse('{"A1":1,"A1":2}')

    def test_invalid_rectangle(self):
        for rect in ([0,0,0,1],[0,0,1,2],[.9,0,.2,1],[0,0,-1,1],[0,0,None,1],[0,0,True,1]):
            with self.subTest(rect=rect),self.assertRaises(ValueError):
                tool.actual_box('A1',rect,(20,30))

    def test_reject_study_as_actual(self):
        self.rows['A1']['image']=str(self.study)
        with self.assertRaises(ValueError):
            self.run_tool()
        self.assertFalse(self.output.exists())
