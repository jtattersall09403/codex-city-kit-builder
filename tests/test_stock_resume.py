"""Recompose small real SQLite and gzip fixtures without generating a city."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
import zlib

for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))

import stock_resume as resume
from stock_resume import sight, focus


class TestResume(unittest.TestCase):
    pieces = ('Coaster','Lighter')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.mask = self.root/'leafcards_a.png'
        self.mask.write_bytes(b'coverage')
        self.old = self.database('old')
        self.new = self.database('new')
        self.out = self.root/'merged.gz'

    def database(self, name, change=None, *, cards=True):
        path = self.root/name
        jobs = [('Coaster',0,[1,2]), ('Coaster',1,[1]), ('Deck',0,[1,2]), ('Lighter',0,[1])]
        stamp = dict(schema=2,kernel='test',profile='game',chunkTriangles=20000,recipe=name,
                     atlas='fixture',leafcards=cards,columns=['faces'],jobs=len(jobs))
        db = sqlite3.connect(path)
        try:
            db.executescript('CREATE TABLE receipt(stamp);'
                             'CREATE TABLE scoped_job(zone,piece,lod,copies,error,data);')
            db.execute('INSERT INTO receipt VALUES(?)',(json.dumps(stamp),))
            for key,lod,scales in jobs:
                token = key+str(lod)+(name if key in self.pieces else '')
                job = dict(families=[[key],[key+'-buried']],faces=1,mesh=token,owners=token,
                           variants=[dict(scale=[s,1,1],sha=token+str(s),stats=[[1],[0]],shapes=1,
                                          scope={'Ship':1 if name=='old' else 2}) for s in scales])
                if change and key=='Deck':
                    change(job)
                copies = sum(sum(v['scope'].values()) for v in job['variants'])
                db.execute('INSERT INTO scoped_job VALUES(?,?,?,?,NULL,?)',
                           ('exterior',key,lod,copies,zlib.compress(json.dumps(job).encode())))
            db.commit()
        finally:
            db.close()
        return path

    def sweep(self, db, name, *, subset=False, local=False, adjust=None):
        path = self.root/name
        with resume.delta.snapshot(db) as (info, jobs):
            header = dict(type='manifest',packReceipt=info['stamp'],packSHA256=info['sha256'],
                          versions=sight.versions(),completeSelection=not subset,
                          alphaSHA256=sight.sha(self.mask) if info['stamp']['leafcards'] else None,
                          jobs=3 if subset else 4)
            if local:
                header.update(schema='local-1',fields=focus.FIELDS,cap=8,width=16,height=12,
                              scope=focus.DESCRIPTION,script=sight.sha(Path(focus.__file__)))
            else:
                header.update(schema=1,poses=8,width=32,height=24,scope=resume.ORBIT_SCOPE,
                              camera=['eye','aim','lensMM'], family=['family','hits'],
                              hit=['cameraIndex',*sight.CHANNELS])
            rows = []
            index = 0
            for key in sorted(jobs):
                zone, piece, lod = key
                job,_,variants = resume.delta.job(jobs[key],key,info['stamp'],index)
                index += len(variants)
                if subset and piece not in self.pieces:
                    continue
                for i,v in variants.values():
                    r = dict(type='variant',variantIndex=i,zone=zone,piece=piece,lod=lod,
                             geometry=v['sha'],mesh=job['mesh'],owners=job['owners'],
                             scale=v['scale'],copies=sum(v['scope'].values()),scopes=v['scope'])
                    hits = i + (10 if piece in self.pieces and db!=self.old else 0)
                    if local:
                        r['probes'] = [[piece,1,1,1,0,1.,[0,0,.21],[0,0,0],hits,0,1,0,0,0,192-hits]]
                    else:
                        r['cameras'] = [[[0,0,1],[0,0,0],24]]*8
                        r['families'] = [[piece,[[0,hits,0,0,0]]]]
                    rows.append(r)
        if adjust:
            adjust(header,rows)
        header['variants'] = len(rows)
        counts = Counter()
        for row in rows:
            if local:
                focus.counts(counts,row,header)
            else:
                sight.add_counts(counts,row)
        with path.open('wb') as raw:
            with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=5) as stream:
                sight.write(stream,[header,*rows,dict(type='end',totals=counts)])
        return path

    def run_resume(self, old, part, db=None):
        return resume.resume(self.old,db or self.new,old,part,self.out,
                             pieces=self.pieces,maps=self.root)

    def test_identical_to_full_scan(self):
        for local in (False,True):
            with self.subTest(focus=local):
                full = self.sweep(self.new,'control',local=local)
                prior = self.sweep(self.old,'prior',local=local)
                part = self.sweep(self.new,'partial',subset=True,local=local)
                stats = self.run_resume(prior,part)
                self.assertEqual(stats['replaced'],4)
                self.assertEqual(self.out.read_bytes(),full.read_bytes())
                with self.assertRaises(ValueError):
                    self.run_resume(prior,part)
                self.assertEqual(self.out.read_bytes(),full.read_bytes())
                self.out.unlink()

    def test_delta_excludes_changed_unselected_variants(self):
        for i,func in enumerate((
                lambda d:d.update(owners='other'), lambda d:d.update(mesh='other'),
                lambda d:d['variants'][0].update(sha='other'),
                lambda d:d['variants'][0].update(scale=[3,1,1]),
                lambda d:d['variants'].reverse(), lambda d:d['families'].reverse())):
            with self.subTest(case=i):
                new = self.database('changed'+str(i),func)
                prior = self.sweep(self.old,'prior')
                part = self.sweep(new,'part',subset=True)
                with self.assertRaises(ValueError):
                    self.run_resume(prior,part,new)
                self.assertFalse(self.out.exists())

    def test_integrity_beyond_valid_footer(self):
        prior = self.sweep(self.old,'prior')
        for i,adjust in enumerate((
                lambda h,r:r.pop(), lambda h,r:r[0].update(geometry='foreign'),
                lambda h,r:r[0].update(owners='foreign'), lambda h,r:r[0].update(scale=[4,1,1]),
                lambda h,r:r[0].update(families=[['other',[]]]),
                lambda h,r:h.update(width=36,height=27),
                lambda h,r:h.update(alphaSHA256='wrong'), lambda h,r:h.update(versions={}),
                lambda h,r:r[2].update(variantIndex=4), lambda h,r:r[0].update(scopes={'Other':2}))):
            with self.subTest(case=i):
                part = self.sweep(self.new,'part',subset=True,adjust=adjust)
                with self.assertRaises(ValueError):
                    self.run_resume(prior,part)
                self.assertFalse(self.out.exists())
                self.assertFalse(list(self.root.glob('.resume-*')))

    def test_incomplete_prior_bad_cutout_and_corruption(self):
        p = self.sweep(self.new,'part',subset=True,local=True)
        old = self.sweep(self.old,'prior',subset=True,local=True)
        with self.assertRaisesRegex(ValueError,'full prior'):
            self.run_resume(old,p)
        old = self.sweep(self.old,'prior',local=True)
        changed = self.sweep(self.new,'changed.gz',subset=True,local=True,
                             adjust=lambda h,r:h.update(cap=16))
        with self.assertRaisesRegex(ValueError,'options'):
            self.run_resume(old,changed)
        self.mask.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'coverage'):
            self.run_resume(old,p)
        self.mask.write_bytes(b'coverage')
        p.write_bytes(p.read_bytes()[:-9])
        with self.assertRaises((EOFError,OSError,ValueError)):
            self.run_resume(old,p)
        self.assertFalse(self.out.exists())

    def test_matching_bad_options_on_both_inputs(self):
        # Both footers and both option sets agree. Each stream must also
        # describe a possible isolated sweep from the recorded scanner.
        def invalid_width(w):
            def adjust(h, rows):
                h['width'] = w
                if 'probes' in rows[0]:
                    h['height'] = focus.frame_height(w)
                    for row in rows:
                        row['probes'][0][-1] += w*h['height'] - 192
                else:
                    h['height'] = w*3//4
            return adjust

        for local,adjust in (
            (False, invalid_width(16)), (False, invalid_width(1025)), (True, invalid_width(17)),
            (False, lambda h,r:h.update(scope='placement approval')),
            (True, lambda h,r:h.update(scope='placement approval')),
            (False, lambda h,r:h.update(camera=['aim','eye','lensMM'])),
            (False, lambda h,r:h.update(family=['hits','family'])),
            (True, lambda h,r:h.update(cap=8.0)),
        ):
            with self.subTest(local=local, adjust=adjust):
                old = self.sweep(self.old,'prior',local=local,adjust=adjust)
                part = self.sweep(self.new,'part',subset=True,local=local,adjust=adjust)
                with self.assertRaisesRegex(ValueError,'options'):
                    self.run_resume(old,part)
                self.assertFalse(self.out.exists())

    def test_masked_focus_with_opaque_pack(self):
        self.old = self.database('opaque-prior',cards=False)
        self.new = self.database('opaque-next',cards=False)
        def masked(h,rows):
            rows[0]['probes'][0][focus.FIELDS.index('maskedFront')] = 1
        for bad in ('prior','part'):
            with self.subTest(stream=bad):
                old = self.sweep(self.old,'prior',local=True,adjust=masked if bad=='prior' else None)
                part = self.sweep(self.new,'part',subset=True,local=True,
                                  adjust=masked if bad=='part' else None)
                with self.assertRaisesRegex(ValueError,'masked probe'):
                    self.run_resume(old,part)
                self.assertFalse(self.out.exists())
                self.assertFalse(list(self.root.glob('.resume-*')))
        old = self.sweep(self.old,'prior',local=True)
        part = self.sweep(self.new,'part',subset=True,local=True)
        self.run_resume(old,part)
        self.assertEqual(self.out.read_bytes(), self.sweep(self.new,'full',local=True).read_bytes())


if __name__ == '__main__':
    unittest.main()
