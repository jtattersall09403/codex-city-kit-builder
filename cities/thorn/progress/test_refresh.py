import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

import refresh as r


class Progress(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((r.CITY/'work.json').read_text())
        self.base = json.loads((r.HERE/'baseline.json').read_text())
        self.marks = r.project(self.doc, self.base, {}, None, [])

    def test_no_transfer(self):
        self.assertEqual(0,r.count(self.marks))
        self.assertEqual(len(self.doc['items']), len(self.marks))
        with self.assertRaises(ValueError):
            r.project(self.doc, self.base, {}, None, ['L1-01'])

    def test_review(self):
        with tempfile.TemporaryDirectory() as name:
            site = Path(name)
            (site / 'plans').mkdir()
            (site / 'e').write_text('trial')
            (site / 'v').write_text('paired views')
            digest = {p.name:r.work.hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in (site/'e', site/'v')}
            for row in self.doc['items']:
                for field in ('milestone','replays','proof','reviewHistory','reviewReceipt'):
                    row.pop(field, None)
                row['status'] = 'active'
            row = self.doc['items'][0]
            row.update(tested=True, evidence=['test only'])
            key = row['id']
            review = dict(score=90, scope=r.work.key(row), reviewer='test', result='test',
                          majorOpen=False,inputs=digest,evidence=digest,
                          measurement='test',comparison='test',remaining='test')
            r.work.record(site,row,review)
            (site/'plans/work.json').write_text(json.dumps(self.doc))
            legacy = {key:dict(receipt=r.work.receipt(review))}
            with self.assertRaises(ValueError):
                r.project(self.doc,legacy,{},site,[key])
            approved = r.project(self.doc,{}, {}, site,[key])
            self.assertEqual(1,r.count(approved))
            (site / 'v').write_text('changed')
            self.assertEqual(0,r.count(r.project(self.doc,{},approved,site,[])))

    def test_chart_and_subjects(self):
        history = [dict(marks=self.marks,at='2026-12-21T11:00:00+00:00',
                        evidence=['work.json'],subjects=['L1-01'],note='trial')]
        page = r.page(self.doc,history,self.base)
        for key in self.marks:
            self.assertIn(key,page)
        for n in (1,2,100):
            svg = ElementTree.fromstring(r.chart(self.doc, history*n))
            self.assertEqual(min(n,24),len(list(svg.iter('{http://www.w3.org/2000/svg}circle'))))


if __name__ == '__main__':
    unittest.main()
