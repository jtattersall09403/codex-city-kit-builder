"""Run beside stock_groups.py with python -B -m unittest -v test_stock_groups."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'))
import stock_groups as sg


def code(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()


class Groups(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.folder=self.root/'current'
        self.folder.mkdir()
        self.db=self.root/'game.db'
        self.variants=[]
        self.details=[]
        self.jobs=[]
        # A near x2 scales, A far, B shared oak with two owners, C grade changed,
        # D identical profile different mesh, and an identical raw A in a room.
        for key in 'ABCD':
            for lod in (0,1):
                self.job(key,lod)
        self.job('A',0,'room')
        self.doc=dict(recipe=dict(schema=2,columns=list(sg.HEAD),jobs=9,profile='game',leafcards=True),
                      lens=[dict(status='matched',variantIndex=1,groups=1)],
                      coverage=dict(jobs=9,variants=10,exterior0=15,exterior1=12,room0=3),
                      totals=dict(familyVariantPairs=12,pairsWithLensPixels=1,noSurvivingTriangles=10,
                                  pairsWithReachable=0,pairsWithoutMethodHint=0))

    def job(self,key,lod,zone='exterior'):
        spec=dict(kind='stock',operator='box',materials=['oak'],join='mortise',
                  exposure='exterior',lod=lod,profile={'width':15 if key=='C' and lod else 10})
        alt=dict(spec,profile={'width':12})
        specs=[spec,alt] if key=='B' else [spec]
        def entry(s,survive):
            return [code(s)[:24],s['kind'],s['operator'],1,int(survive),0 if survive else 2,
                    s['materials'],s['join'],s['exposure'],s['profile']]
        fam=[entry(s,True)for s in specs]+[entry(dict(spec,materials=['iron']),False)]
        mesh=code([key,lod if key=='D' else 0])
        job=dict(mesh=mesh,owners=code(fam),families=fam,faces=2*len(specs),variants=[])
        for height in ([1,2] if key=='A' and not lod and zone=='exterior' else [1]):
            scale=[1,1,height]
            sha=code([mesh,scale])
            scopes={'Kitchen' if zone=='room' else 'Exterior':3}
            stats=[[2,0,0,0,0,0,0,1,.55,1,['oak',i*2]]for i in range(len(specs))]
            stats.append([0]*10+[None])
            job['variants'].append(dict(scale=scale,scope=scopes,sha=sha,stats=stats))
            ix=len(self.variants)+1
            flags=dict(checks='no warnings',repeat=0,reachable=0,masked=0,collapsed=0)
            self.variants.append(dict(variantIndex=ix,zone=zone,piece=key,lod=lod,copies=3,
                scale=json.dumps(scale),scopes=json.dumps(scopes),geometry=sha,mesh=mesh,owners=job['owners'],
                groups=len(specs),lensGroups=int(ix==1),methods='box',maxReachableMM=0,**flags))
            for s in specs:
                self.details.append(dict(variantIndex=ix,family=code(s)[:24],operator='box',joint=s['join'],
                    materials='oak',exposure=s['exposure'],faces=2,relatedReviews='L1',
                    lensPixels=22 if ix==1 else 0,largestReachable='',**flags))
        self.jobs.append((zone,key,lod,len(job['variants'])*3,None,job))

    def freeze(self):
        con=sqlite3.connect(self.db)
        with con:
            con.execute('CREATE TABLE receipt(stamp TEXT)')
            con.execute('INSERT INTO receipt VALUES (?)',(json.dumps(self.doc['recipe']),))
            con.execute('CREATE TABLE scoped_job(zone TEXT,piece TEXT,lod INTEGER,copies INTEGER,error TEXT,data BLOB)')
            for *fields,job in self.jobs:
                con.execute('INSERT INTO scoped_job VALUES (?,?,?,?,?,?)',(*fields,zlib.compress(json.dumps(job).encode())))
        con.close()
        (self.folder/'summary.json').write_text(json.dumps(self.doc))
        for name,data,write in [('variants.csv',self.variants,open),('families.csv.gz',self.details,gzip.open)]:
            with write(self.folder/name,'wt',newline='')as stream:
                w=csv.DictWriter(stream,fieldnames=data[0])
                w.writeheader()
                w.writerows(data)

    def audit(self):
        self.freeze()
        return sg.collect(self.folder,None)

    def test_exact_repeat_is_local(self):
        a=self.audit()
        d=a.report()
        self.assertEqual(d['totals']['cuts'],12)
        self.assertEqual(d['totals']['direct'],1)
        self.assertEqual(d['totals']['placementCuts'],36)
        self.assertEqual(d['totals']['distinctPhysicalGroups'],11)
        self.assertEqual(d['equivalentDetailPairs'],1)
        self.assertEqual(d['directInOnlyOneDetail'],1)
        near,scaled,far=map(a.cut,a.rows[:3])
        self.assertEqual(near['probe'],far['probe'])
        self.assertNotEqual(near['family'],far['family'])
        self.assertEqual(near['family'],scaled['family'])
        self.assertNotEqual(near['probe'],scaled['probe'])
        self.assertEqual([r['frontPixels']for r in [near,scaled,far]],[22,0,0])
        self.assertEqual(near['counterpart'],[(far['family'],3)])
        for r in a.rows[3:]:
            self.assertFalse(a.cut(r)['counterpart'])
        self.assertFalse(a.cut(a.rows[3])['soleOwner'])

    def test_cli_read_only(self):
        self.freeze()
        def stamps():
            return {str(p):sg.digest(p) for p in self.root.rglob('*') if p.is_file()}
        before=stamps()
        def run(*args):
            out=subprocess.check_output([sys.executable,'-B',sg.__file__,str(self.folder),*args])
            return [json.loads(x)for x in out.splitlines()]
        probes=run('--format','probes','--state','counterpart')
        self.assertEqual(len(probes),1)
        self.assertEqual([r['frontPixels']for r in probes[0]['members']],[22,0])
        cuts=run('--format','cuts','--state','unseen','--zone','exterior','--material','oak',
                 '--piece','A','--lod','0','--limit','1')
        self.assertEqual([r['variant']for r in cuts],[2])
        self.assertEqual(stamps(),before)

    def test_mixed_warning_order(self):
        self.assertEqual(sg.status(dict(repeat=1,reachable=1,masked=1,collapsed=1)),
                         'collapsed|reachable|masked|repeat')

    def test_raw_no_authored_count(self):
        spec=dict(kind='raw',operator='field',lod=0,profile={},join='none',exposure='road',materials=['flags'])
        self.assertEqual(sg.parsed([code(spec)[:24],'raw','field',0,1,0,['flags'],'none','road',{}],0),spec)

    def test_dropped_family(self):
        self.details.pop()
        with self.assertRaisesRegex(ValueError,'detail mismatch'):self.audit()

    def test_unbound_pack(self):
        self.variants[2]['owners']=code('stale')
        with self.assertRaisesRegex(ValueError,'ownership mismatch'):self.audit()

    def test_changed_profile(self):
        self.jobs[0][-1]['families'][0][-1]={'width':123}
        with self.assertRaisesRegex(ValueError,'invalid family ID'):self.audit()

    def test_wrong_exposure_scope(self):
        self.variants[-1]['scopes']='{"Exterior":3}'
        with self.assertRaisesRegex(ValueError,'placement mismatch'):self.audit()

    def test_spurious_lens(self):
        self.doc['lens']=[]
        with self.assertRaisesRegex(ValueError,'missing matched lens'):self.audit()

    def test_counts(self):
        self.doc['totals']['pairsWithLensPixels']=0
        with self.assertRaisesRegex(ValueError,'summary mismatch'):self.audit()


if __name__=='__main__':
    unittest.main()
