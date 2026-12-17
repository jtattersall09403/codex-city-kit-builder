"""Only fabricated geometry and tiny PNGs. No live review data."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'review'))
import material_review as review


class PhysicalRegister(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.atlas=self.root/'atlas'
        self.log=self.root/'history.jsonl'
        (self.root/'finish.py').write_text("assign('oak',.7)\nassign('iron',.4)\n")
        for i,name in enumerate(('oak','iron')):
            for suffix in ('','_n','_r'):
                Image.new('RGB',(8,8),(27,30,40+i)).save(self.root/(name+suffix+'.png'))
        self.vertices=np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],
                                [0,1,0,0,0,1,0,1]],dtype='<f4')
        self.room=self.atlas/'rooms'/'Hall'/'atlas'
        for path in (self.room,self.atlas):
            path.mkdir(parents=True,exist_ok=True)
            piece={'0':[['oak',0,3],['iron',96,3]],'1':[['oak',0,3]]}
            city=dict(pieces={'Leaf':piece},layout=[['Leaf',2,3,4,1,'building',1,1,1]])
            (path/'city.json').write_text(json.dumps(city))
            self.save_mesh(path,self.vertices)
            self.vertices.tofile(path/'city1.bin')
        (self.atlas/'rooms/index.json').write_text(json.dumps({'Hall':{'shell':'Hall'}}))

    def save_mesh(self,folder,oak):
        np.vstack((oak,self.vertices)).tofile(folder/'city0.bin')

    def doc(self,grain=()):
        doc=review.inventory(self.atlas,self.root,grain=grain,source=self.root)
        return review.report(doc,self.log)

    def detail(self,doc,name='oak',level='near',scope='Exterior'):
        return next(d for d in doc['details'] if d['material']==name and d['level']==level and
                    any(u['scope']==scope for u in d['uses']))

    def record(self,item):
        img=self.root/'detail.png'
        Image.new('RGB',(16,16)).save(img)
        for view in ('grey','finished'):
            review.evidence(item,view,img,'Check split at lower rail',self.log)

    def test_scope_sharing_and_selective_finish(self):
        doc=self.doc()
        self.assertEqual(len(doc['details']),3)
        self.assertEqual(doc['summary']['bindings'],6)
        near=self.detail(doc)
        self.assertEqual(near['copies'],2)
        self.assertIn(near['id'],doc['pieces']['Hall']['Leaf'])
        self.assertIn(near['id'],doc['pieces']['Exterior']['Leaf'])
        self.record(near)
        doc=self.doc()
        self.assertEqual(self.detail(doc,scope='Hall')['observed'],['finished','grey'])
        self.assertFalse(self.detail(doc,level='far')['observed'])
        Image.new('RGB',(8,8)).save(self.root/'iron_n.png')
        self.assertEqual(self.detail(self.doc())['id'],near['id'])
        Image.new('RGB',(8,8)).save(self.root/'oak_r.png')
        updated=self.detail(self.doc())
        self.assertEqual(updated['observed'],['grey'])
        self.assertEqual(updated['history'][1]['status'],'finish changed')
        (self.root/'detail.png').write_bytes(b'changed')
        self.assertFalse(self.detail(self.doc())['observed'])

    def test_scale_role_and_historical_geometry(self):
        doc=self.doc()
        self.record(self.detail(doc))
        moved=self.vertices.copy()
        moved[0,2]=.015
        self.save_mesh(self.room,moved)
        path=self.atlas/'city.json'
        city=json.loads(path.read_text())
        city['layout'][0][1:5]=[-18,23,41,-.9]
        city['layout'].append(['Leaf',0,1,0,0,'building',1.,1.3,1.])
        city['pieces']['Panel']=city['pieces']['Leaf']
        path.write_text(json.dumps(city))
        doc=self.doc()
        self.assertEqual(self.detail(doc)['observed'],['finished','grey'])
        stale=self.detail(doc,scope='Hall')
        self.assertEqual(stale['history'][0]['status'],'geometry changed')
        self.assertEqual(sum(bool(r['observed']) for r in doc['details']),1)
        self.assertEqual(self.detail(doc,'iron')['copies'],2)

    def test_uv_and_profile_selectivity(self):
        near=self.detail(self.doc())
        self.record(near)
        self.assertRaises(ValueError,review.evidence,near,'approval',self.root/'detail.png','ok',self.log)
        uv=self.vertices.copy()
        uv[0,6]=.3
        self.save_mesh(self.room,uv)
        doc=self.doc()
        self.assertEqual(self.detail(doc,scope='Hall')['observed'],['grey'])
        self.assertEqual(self.detail(doc)['observed'],['finished','grey'])
        (self.root/'finish.py').write_text("assign('oak',.7)\nassign('iron',.3)\n")
        self.assertEqual(self.detail(self.doc())['id'],near['id'])
        (self.root/'finish.py').write_text("assign('oak',.6)\nassign('iron',.3)\n")
        self.assertEqual(self.detail(self.doc())['observed'],['grey'])

    def test_grain_join_and_exports(self):
        near=self.detail(self.doc())
        row={key:0 for key in review.FIELDS}
        for b in review.BANDS:
            row.update({f'profile{b}':2,f'quiet{b}':1,f'sumSagMM{b}':.5})
        row.update(geometrySHA256=near['uses'][0]['variant'],faces=1,level=0,
                   material='oak',longestRun=1.2)
        path=self.root/'grain.csv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(row))
            writer.writeheader()
            writer.writerow(row)
        doc=self.doc([path])
        self.assertEqual(doc['summary']['measuredBindings'],2)
        self.assertEqual(doc['profiles']['near']['profile31'],2)
        self.assertIn('1.2  Leaf / oak',doc['text'])
        review.export(doc,self.root/'out')
        with (self.root/'out/bindings.csv').open() as f:
            self.assertEqual(len(list(csv.DictReader(f))),6)
        self.assertEqual(json.loads((self.root/'out/register.json').read_text())['summary'],doc['summary'])
        self.assertNotIn('approved',doc)
        moved=self.vertices.copy()
        moved[2,1]=2.
        self.save_mesh(self.room,moved)
        self.assertEqual(self.doc([path])['summary']['measuredBindings'],1)


if __name__=='__main__':
    unittest.main()
