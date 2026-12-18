"""Check the public recheck states and the matching work register controls."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'review'))
import work


class WorkRecheck(unittest.TestCase):
    def test_retained_rating_and_replay(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('cutter.py', 'image', 'metrics'):
                (root / name).write_bytes(b'old')
            digest = hashlib.sha256(b'old').hexdigest()
            item = dict(id='L1-01', level=1, title='Pin', area='Iron', status='active',
                        finding='Flat', next='Measure', accept='Round', tested=True,
                        requires=[], gates=[], links=[], evidence=['Checked'])
            review = dict(scope=work.key(item), score=90, reviewer='Tester', result='Reviewed',
                          measurement='2 mm', comparison='Rounder', remaining='Polish',
                          majorOpen=False, inputs={'cutter.py': digest},
                          evidence={'image': digest, 'metrics': digest})
            work.record(root, item, review)
            (root / 'cutter.py').write_bytes(b'new')
            row = dict(item)
            self.assertEqual(work.stage_review(root, item, row), 90)
            self.assertEqual(row['earned'], 90)
            self.assertEqual(row['recheck'], ['cutter.py'])
            self.assertTrue(row['reviewReason'])
            blank = dict(item, reviewReason='  ')
            self.assertEqual(work.stage_review(root, blank, blank), 90)
            self.assertTrue(blank['reviewReason'].strip())
            work.replay(root, item, 'Tester', 'Same silhouette', ['metrics'])
            row = dict(item)
            self.assertEqual(work.stage_review(root, item, row), 90)
            self.assertEqual(row['replay'], 'Same silhouette')
            self.assertNotIn('recheck', row)
            self.assertNotIn('reviewReason', row)
            child = root / 'arch.py'
            child.write_bytes(b'newly extracted')
            work.replay(root, item, 'Tester', 'Moved to arch', ['metrics'], dependencies=['arch.py'])
            child.write_bytes(b'changed')
            row = dict(item)
            self.assertEqual(work.stage_review(root,item,row),90)
            self.assertEqual(row['recheck'], ['arch.py'])
            work.replay(root, item, 'Tester', 'Still supported', ['metrics'])
            self.assertIn('arch.py',item['replays'][-1]['inputs'])
            row = dict(item)
            self.assertEqual(work.stage_review(root,item,row),90)
            self.assertNotIn('recheck',row)
            item['replays']=item['replays'][:1]
            (root / 'cutter.py').write_bytes(b'old')
            (root / 'image').unlink()
            row = dict(item)
            self.assertEqual(work.stage_review(root, item, row), 90)
            self.assertEqual(row['recheck'], [])
            self.assertIn('evidence', row['reviewReason'].lower())

    def test_viewer_labels_and_filter(self):
        page = (ROOT / 'viewer/web/work.html').read_text(encoding='utf-8')
        for label in ('value="recheck"', '?status=recheck', 'have reached 90%',
                      'now at target', 'to recheck', 'Previously '):
            self.assertIn(label, page)
        node = shutil.which('node')
        if not node:
            self.skipTest('Node needed for work register search')
        script = page.split('<script type="module">')[1].split('</script>')[0]
        # Load the page's own functions without starting the browser fetch.
        helpers = script[:script.index('const compareRows')]
        subprocess.run([node, '--input-type=module', '-e', helpers + """
import assert from 'node:assert/strict'
const item={status:'retest',requires:[],evidence:[],links:[],earned:90,score:85}
const changed={...item,reviewReason:'New input',recheck:['src/Cutter.py'],
               review:{comparison:'Rounder',measurement:'2 mm',remaining:'Polish'}}
const missing={...item,reviewReason:'Evidence missing',recheck:[]}
const replay={...item,replay:'Same silhouette'}
assert.deepEqual([item,changed,missing,replay].filter(v=>chosen(v,'recheck')),[changed,missing])
assert(chosen(replay,'retest'))
for(const term of ['new input','cutter.py','rounder','2 mm','polish','earned 90%','85%'])
  assert(searchText(changed,'Metal').includes(term),term)
assert(searchText(replay,'Metal').includes('same silhouette'))
"""], check=True)
