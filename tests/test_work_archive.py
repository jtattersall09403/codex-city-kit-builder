from test_work import work,ROOT,unittest,json,TemporaryDirectory,Path,hashlib

class Archive(unittest.TestCase):
    def test_history(self):
        root=ROOT/'cities/gideon'
        doc=json.loads((root/'work.json').read_bytes())
        records=[]
        for row in doc['items']:
            for rec in [row.get('milestone',{}),*row.get('reviewHistory',[]),*row.get('replays',[])]:
                evidence={}
                for key,digest in rec.get('evidence',{}).items():
                    self.assertTrue(key.startswith('Review/'))
                    evidence[key.replace('Review/','research/',1)]=digest
                records.append(dict(evidence=evidence))
        self.assertGreater(work.check_archive(root,dict(items=[dict(reviewHistory=records)])),0)

    def test_reused_basename(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'proof.json'
            row=dict(id='L1-09',reviewHistory=[])
            for text in ('a','b'):
                p.write_text(text)
                rel=work.attach(tmp,row,p)
                self.assertEqual(rel,work.attach(tmp,row,p))
                row['reviewHistory'].append(dict(evidence={rel:hashlib.sha256(p.read_bytes()).hexdigest()}))
            doc=dict(items=[row])
            self.assertEqual(work.check_archive(tmp,doc),2)
            (Path(tmp)/rel).write_text('c')
            with self.assertRaises(ValueError):work.check_archive(tmp,doc)
            with self.assertRaises(ValueError):work.attach(tmp,row,p)
