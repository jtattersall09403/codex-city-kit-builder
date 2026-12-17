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
