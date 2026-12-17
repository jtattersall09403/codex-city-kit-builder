import hashlib,json,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'review'))
import work,goal

class Work(unittest.TestCase):
 def setUp(self):
  self.d=json.loads((ROOT/'cities/gideon/work.json').read_bytes())

 def test_owned(self):
  work.analyse(self.d,ROOT,goal.criteria)
  self.d['items']=[r for r in self.d['items'] if not r['gates']]
  with self.assertRaises(ValueError):work.analyse(self.d,ROOT,goal.criteria)

 def test_cycles(self):
  a,b=self.d['items'][:2]
  a['requires']=[b['id']]
  b['requires']=[a['id']]
  with self.assertRaises(ValueError):work.analyse(self.d,ROOT)

 def test_badge_needs_scoped_proof(self):
  with TemporaryDirectory() as d:
   root=Path(d)
   a,b,c=self.d['items'][:3]
   b['requires']=[a['id']]
   def result():return [i['status'] for i in work.analyse(self.d,root)['items'][:3]]
   for i,t in enumerate((a,b,c)):
    name='evidence'+str(i)
    (root/name).write_bytes(b'file')
    sha=hashlib.sha256(b'file').hexdigest()
    (root/'geometry').write_bytes(b'file')
    t.update(status='verified',tested=True,evidence=['checked'])
    self.assertEqual(result()[i],'retest')
    t['proof']=dict(reviewer='reviewer',result='accepted',scope=work.key(t),inputs={'geometry':sha},evidence={name:sha})
   self.assertEqual(result(),['verified']*3)
   (root/'evidence0').write_text('new')
   self.assertEqual(result(),['retest','retest','verified'])
   c['accept']='changed condition'
   self.assertEqual(result(),['retest']*3)
