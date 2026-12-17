"""Exercise private room receipts and feature coverage on two tiny camera frames."""
from contextlib import chdir
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

REVIEW=Path(__file__).resolve().parents[1]/'review'
PIL=importlib.util.find_spec('PIL')


@unittest.skipUnless(PIL,'Install Pillow for interior evidence tests')
class Rooms(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(chdir(folder.name))
        Path('src').mkdir()
        for name in ('dependencies','scene_dependencies','scrutiny','correspondence','room_review'):
            p=Path('src',name+'.py')
            shutil.copyfile(REVIEW/p.name,p)
            spec=importlib.util.spec_from_file_location(name,p)
            module=importlib.util.module_from_spec(spec)
            self.enterContext(patch.dict(sys.modules,{name:module}))
            spec.loader.exec_module(module)
        self.tool=sys.modules['room_review']
        self.matches=sys.modules['correspondence']
        Path('src/roomview.py').write_text('Test renderer')
        self.room=Path('atlas/rooms/Hall')
        self.label=self.room/'Review/First'
        self.label.mkdir(parents=True)
        (self.room/'atlas').mkdir()
        (self.room/'atlas/city.json').write_text('{"surfaces":{}}')
        for name in ('city0.bin','city1.bin'):
            (self.room/'atlas'/name).write_bytes(b'room')
        self.tool.write(Path('survey/interiors.json'),dict(
            briefs={'Planned':{'use':'Tavern'},'House':{'use':'Home'}},
            loadDestinations={'Planned':'tavern/door','House':'house/door'}))
        self.house=dict(name='House',brief='House',slot='house/door',operator='home',shell='Hall',
                        revision=self.tool.revision(self.room),lights=[],exposure=1,
                        views=dict(East=[[1,2,3],[2,2,2],25],West=[[2,3,4],[1,2,2],25]))
        self.index=Path('atlas/rooms/index.json')
        self.tool.write(self.index,{'House':self.house})
        captures={}
        for n,(camera,pose) in enumerate(self.house['views'].items()):
            frame=self.label/(camera+'.png')
            Image.new('RGB',(48,32),(n,66,30)).save(frame)
            captures[camera]=dict(pose=pose,sha256=self.tool.sha(frame))
        self.log=dict(views=list(captures),captures=captures,width=48,spp=1,lights=[],exposure=1,
                      clay=True,raw=True,textureLimit=512,revision=self.house['revision'],look=self.tool.look(self.room,self.house,True,True))
        self.tool.write(self.label/'pass.json',self.log)

    def read(self):
        return self.tool.load(Path('atlas/room-reviews.json'))['items']['Interior/House']

    def test_unchanged_views_and_plan(self):
        totals=self.tool.report()
        self.assertEqual((totals['planned'],totals['states'],totals['approved']),(1,{'captured':2},0))
        row=self.read()['views'][0]
        self.tool.write(Path('review.json'),dict(view=row['view'],label='First',image=row['image'],
            reviewer='Fixture',decision='rework',findings='Repair beam',open=['Gap'],grid={'A1':'Exposed end'}))
        self.tool.report(notes=Path('review.json'))
        self.label.rename('removed')
        self.house['views']['West'][2]=34
        self.tool.write(self.index,{'House':self.house})
        totals=self.tool.report()
        self.assertEqual(totals['states'],{'rework':1,'stale':1})
        self.assertEqual(self.read()['views'][0]['grid'],1)
        self.assertEqual(totals['inspections'],1)
        self.assertFalse(Path('Review/actions.jsonl').exists())

    def test_selective_room_receipt_survives_unrelated_rebuild(self):
        proof=sys.modules['scene_dependencies']
        atlas=self.room/'atlas'
        self.tool.write(atlas/'city.json',dict(surfaces={},pieces={},layout=[]))
        self.log['revision']=self.house['revision']=self.tool.revision(self.room)
        scene=proof.Scene(atlas,proof.Inputs('src','materials'),self.house)
        for entry in self.log['captures'].values():
            entry['dependencies']=scene.receipt(entry['pose'],dict(raw=True,grey=True,level=0))
        self.tool.write(self.label/'pass.json',self.log)
        self.tool.write(self.index,{'House':self.house})
        self.assertEqual(self.tool.report()['states'],{'captured':2})
        self.label.rename('earlier')
        (atlas/'city1.bin').write_bytes(b'unrelated level')
        self.house['revision']=self.tool.revision(self.room)
        self.house['views']['West'][2]=30
        self.tool.write(self.index,{'House':self.house})
        totals=self.tool.report()
        self.assertEqual(totals['states'],{'captured':1,'stale':1})
        self.assertEqual(totals['retained'],1)
        self.house['exposure']+=.1
        self.tool.write(self.index,{'House':self.house})
        self.assertEqual(self.tool.report()['states'],{'stale':2})
        self.assertEqual(len(list(Path('Review/RoomEvidence/records').glob('*.json'))),2)

    def test_selective_camera_matches(self):
        from PIL import Image
        Image.new('RGB',(48,32),(200,120,40)).save('private.png')
        rows={k:dict(image=str(self.label/('West.png' if k=='B1' else 'East.png')),
                    feature=k,note='Observe '+k,rect=[.12,.02,.51,.25]) for k in self.matches.CELLS}
        rows['B1'].update(missing=True,defects=['Missing latch'])
        rows['C1']=dict(unavailable=True,feature='Beam',note='Need overhead view')
        self.tool.write(Path('cells.json'),rows)
        self.matches.run('private.png','cells.json','bundle')
        totals=self.tool.report(matches=[('Hall','bundle')])
        self.assertEqual((totals['matched'],totals['missing'],totals['unavailable']),(10,1,1))
        item=self.read()
        self.assertEqual([v['grid'] for v in item['views']],[0,0])
        self.assertFalse(item['approved'])
        cells=item['comparisons'][0]['tiles']
        self.assertEqual(cells['B1']['camera'],'West')
        self.assertEqual(cells['B1']['textureLimit'],512)
        self.assertNotIn('path',cells['C1'])
        self.assertEqual(self.tool.sha(Path('atlas')/cells['A1']['path']),cells['A1']['sha256'])
        private=hashlib.sha256(Path('private.png').read_bytes()).hexdigest()
        self.assertFalse(any(self.tool.sha(p)==private for p in Path('atlas').rglob('*.png')))
        self.house['views']['West'][2]=35
        self.tool.write(self.index,{'House':self.house})
        self.tool.report()
        cells=self.read()['comparisons'][0]['tiles']
        self.assertFalse(cells['B1']['current'])
        self.assertTrue(cells['A1']['current'])

    def test_no_pass_by_decision_alone(self):
        self.tool.report()
        row=self.read()['views'][0]
        self.tool.write(Path('decision.json'),dict(view=row['view'],label='First',image=row['image'],
            reviewer='Fixture',decision='pass',findings='All clear',open=[]))
        with self.assertRaises(ValueError):
            self.tool.report(notes=Path('decision.json'))
        self.assertFalse(Path('Review/RoomEvidence/reviews.jsonl').exists())

    def test_legacy_and_tampered_passes(self):
        self.log.pop('captures')
        self.tool.write(self.label/'pass.json',self.log)
        self.assertEqual(self.tool.report()['states'],{'unverified':2})
        frame=next(Path('Review/RoomEvidence/frames').glob('*.png'))
        frame.write_bytes(b'tampered')
        with self.assertRaises(ValueError):
            self.tool.report()
