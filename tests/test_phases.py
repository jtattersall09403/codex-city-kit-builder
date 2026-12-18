import hashlib,sys,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'review'))
import work

class Phases(unittest.TestCase):
 def test_order(self):
  with TemporaryDirectory() as out:
   root=Path(out)
   d=json.loads((BASE/'cities/gideon/work.json').read_bytes())
   d['items']=[next(r for r in d['items'] if r['level']==i) for i in (1,2,3)]
   def phase():return work.analyse(d,root)['phase']
   for r in d['items']:
    for k in ("milestone","reviewReceipt","reviewHistory","replays"):r.pop(k,None)
    r.update(status='active',tested=True,requires=[],evidence=['test'])
   self.assertEqual(phase(),1)
   for i,r in enumerate(d['items']):
    producer='stock'+str(i)
    files={}
    for rel in [producer,'image','metrics']:
     (root/rel).write_bytes(b'ab')
     files[rel]=hashlib.sha256(b'ab').hexdigest()
    proof=dict(scope=work.key(r),score=89,inputs={producer:files.pop(producer)},evidence=files,reviewer='reviewer',result='partial',measurement='sizes',comparison='views',remaining='grazing',majorOpen=True)
    r['milestone']=proof
    self.assertEqual(phase(),i+1)
    proof['score']=90
    with self.assertRaises(ValueError):phase()
    proof['majorOpen']=False
    self.assertEqual(phase(),i+2)
   (root/'stock1').write_bytes(b'stale')
   self.assertEqual(phase(),2)
   (root/'stock0').write_bytes(b'stale')
   self.assertEqual(phase(),1)

 def test_retained_milestone_and_specific_regression(self):
  with TemporaryDirectory() as out:
   root=Path(out)
   d=json.loads((BASE/'cities/gideon/work.json').read_bytes())
   d['items']=[next(r for r in d['items'] if r['level']==i) for i in (1,2,3)]
   for item in d['items']:item.update(status='active',tested=True,requires=[],evidence=['test'])
   r=d['items'][0]
   r.update(status='active',tested=True,requires=[],evidence=['test'])
   for key in ('reviewHistory','reviewReceipt','milestone'):r.pop(key,None)
   for k in ['wood','comparison','measurement']:(root/k).write_bytes(b'a')
   h=hashlib.sha256(b'a').hexdigest()
   proof=dict(scope=work.key(r),score=90,inputs={'wood':h},evidence={'comparison':h,'measurement':h},
      reviewer='inspector',result='stage ready',measurement='pin depth',comparison='grazing light',
      remaining='engine inspection',majorOpen=False)
   work.record(root,r,proof)
   def row():return work.analyse(d,root)['items'][0]
   (root/'metal').write_bytes(b'b')
   self.assertNotIn('recheck',row())
   (root/'wood').write_bytes(b'b')
   self.assertEqual(row()['recheck'],['wood'])
   self.assertEqual(row()['score'],90)
   (root/'comparison2').write_bytes(b'at camera 1')
   work.replay(root,r,'reviewer','Same packed file',['comparison2'])
   self.assertNotIn('recheck',row())
   self.assertEqual(row()['replay'],'Same packed file')
   (root/'comparison2').write_bytes(b'other')
   self.assertEqual(row()['recheck'],['wood'])
   (root/'comparison2').write_bytes(b'at camera 1')
   (root/'wood').write_bytes(b'c')
   self.assertEqual(row()['recheck'],['wood'])
   (root/'wood').write_bytes(b'b')
   with self.assertRaises(ValueError):work.record(root,r,proof)
   proof.update(inputs={'wood':hashlib.sha256(b'b').hexdigest()},score=88,majorOpen=True,result='gap')
   work.record(root,r,proof)
   self.assertEqual((row()['earned'],row()['score']),(90,88))
   self.assertEqual(r['reviewHistory'][0]['score'],90)
   self.assertIn(r['id'],work.analyse(d,root)['belowTarget']['1'])


class Waiting(unittest.TestCase):
 def test_a_row_waits_only_for_lower_work_it_depends_on(self):
  # An unseen plan: one late kit row, a place row that needs it and two that do not.
  def row(i,level,requires=()):
   return dict(id=i,level=level,status='active',title=i,area='A',finding='f',accept='a',next='n',
               requires=list(requires),tested=False,evidence=[],links=[],gates=[])
  doc=dict(schema=1,levels={'1':'Stock','2':'Kits','3':'Place'},
           items=[row('L1-01',1),row('L2-01',2,['L1-01']),row('L2-09',2,['L1-01']),row('L3-01',3,['L2-09']),row('L3-02',3,['L3-01']),row('L3-03',3,['L1-01'])])
  with TemporaryDirectory() as t:
   out={r['id']:r for r in work.analyse(doc,Path(t))['items']}
  self.assertFalse(out['L1-01']['deferred'])
  self.assertTrue(all(out[k]['deferred'] for k in ('L2-01','L2-09','L3-01','L3-02','L3-03')))
  self.assertEqual(out['L3-01']['status'],'paused')
  # With the stock row counted as finished, only work behind the open kit row waits.
  import unittest.mock as mock
  with TemporaryDirectory() as t, mock.patch.object(work,'stage_review',lambda root,source,row:100 if source['id'] in ('L1-01','L2-01') else None):
   out={r['id']:r for r in work.analyse(doc,Path(t))['items']}
  self.assertEqual({k for k,r in out.items() if r['deferred']},{'L3-01','L3-02'})
  self.assertEqual(out['L3-03']['status'],'active')
  self.assertEqual(out['L2-09']['status'],'active')
