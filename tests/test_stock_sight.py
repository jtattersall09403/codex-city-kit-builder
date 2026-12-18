"""Run with kit src on PYTHONPATH. All fixtures are local and synthetic."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sqlite3
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib
import numpy as np

import sys
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
import stock_sight as s


def pane(z,owner,reverse=False):
    a=np.array([[-1,-1,z,0,0,1,0,0],[1,-1,z,0,0,1,1,0],[1,1,z,0,0,1,1,1],
                [-1,1,z,0,0,1,0,1]],dtype='f')
    tri=a[[0,1,2,2,3,0]]
    return (tri[::-1].copy()if reverse else tri),np.full(2,owner,dtype=np.int32)


TOP=[[0,0,3],[0,0,0],36]
BOTTOM=[[0,0,-3],[0,0,0],36]


class Coverage(unittest.TestCase):
    def test_reverse_and_blocked(self):
        packed={'oak':pane(.5,0),'iron':pane(-.5,1)}
        scene=s.Carrier(packed,2,None)
        top,_=scene.frame(TOP,64)
        below,_=scene.frame(BOTTOM,64)
        self.assertGreater(top[0,0],0)
        self.assertGreater(below[1,1],0)
        self.assertEqual(top[1].sum(),0)
        self.assertEqual(below[0].sum(),0)
        self.assertEqual(top.sum(),below.sum())
        self.assertEqual(top[:,1:].sum(),0)

    def test_alpha_matches_validated_lens(self):
        alpha=np.zeros((32,32,1),dtype=np.uint8)
        alpha[:,:16]=255
        packed={'leafcards':pane(.5,0,True),'iron':pane(-.5,1)}
        scene=s.Carrier(packed,2,alpha)
        hits,stats=scene.frame(TOP,64)
        self.assertGreater(hits[0,3],0)
        self.assertEqual(hits[0,3],hits[0,1])
        self.assertEqual(hits[1,0],stats['throughToSurface'])
        self.assertGreater(hits[1,0],0)
        self.assertEqual(hits[0,0]+hits[1,1],0)
        parts=[dict(id=i,operator='pane')for i in (0,1)]
        fields=(np.full((8,8,3),127,dtype='u1'),)*2
        with patch.object(s.lens,'_mask',return_value=(alpha,'test')),patch.object(
                s.lens,'maps',return_value=(*fields,[])):
            _,report=s.lens.snapshot(packed,parts,Path('.'),*TOP,64,[1,0,1],1,masked=True)
        self.assertEqual(report['cutout']['primary'],stats)
        for row in report['exposed']:
            f,b,cf,cb=hits[row['family']]
            self.assertEqual(row['reversePixels'],b)
            self.assertEqual(row['pixels'],f+b)
            self.assertEqual(row['maskedReversePixels'],cb)
        self.assertEqual(report['maskedPixels'],hits[:,2:].sum())

    def test_missing_mask(self):
        with self.assertRaisesRegex(ValueError,'alpha mask'):
            s.Carrier({'leafcards':pane(0,0)},1,None)

    def test_pose_range_and_zeroes(self):
        packed={'oak':pane(.5,0),'iron':pane(-.5,1),'cedar':pane(0,2)}
        for n in range(8,15):
            row=s.sample(packed,['outer','inner','middle','gone'],[[2],[2],[2],[0]],n,64,None)
            self.assertEqual(len(row['cameras']),n)
            self.assertEqual(len(set(tuple(p[0])for p in row['cameras'])),n)
            self.assertEqual([r[0]for r in row['families']],['outer','inner','middle'])
        self.assertEqual(s.sample({},['gone'],[[0]],8,64,None),dict(families=[],cameras=[]))
        with self.assertRaises(ValueError):s.sample(packed,['a','b','c'],[[1],[3],[2]],8,64,None)

    def test_ownership_and_descriptor(self):
        part=dict(id='one',kind='stock',operator='test',occurrences=1,materials=['oak'],
                  join='rail',exposure='door',profile={})
        f=SimpleNamespace(packed={'oak':pane(.5,0)},parts=[part],active=[1],buried=Counter())
        doc=dict(owners=s.pack.owner_digest(f),mesh='same',faces=2,
                 families=[['one','stock','test',1,1,0,['oak'],'rail','door',{}]])
        s.check_pack(f,'same',2,doc)
        f.packed['oak'][1][0]=1
        with self.assertRaisesRegex(ValueError,'owner'):s.check_pack(f,'same',2,doc)
        f.packed['oak'][1][0]=0
        part['profile']={'width':3}
        with self.assertRaisesRegex(ValueError,'descriptor'):s.check_pack(f,'same',2,doc)
        with self.assertRaisesRegex(ValueError,'vertices'):s.check_pack(f,'other',2,doc)

    def test_global_variant_index_for_subset(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE scoped_job(zone,piece,lod,copies,error,data)')
        for key,n in [('A',3),('B',1)]:
            jobs=[dict(scale=[1,1,i+1],scope={'x':1})for i in range(n)]
            blob=zlib.compress(json.dumps(dict(variants=jobs)).encode())
            db.execute('INSERT INTO scoped_job VALUES (?, ?, ?, ?, ?, ?)',('room',key,0,n,None,blob))
        args=SimpleNamespace(piece=['B'],zone=None,lod=0,limit=None)
        self.assertEqual(s.plan(db,args,dict(jobs=2)),[('room','B',0,4,1)])
        args.piece=['missing']
        with self.assertRaisesRegex(ValueError,'requested'):s.plan(db,args,dict(jobs=2))

    def test_integrity_and_complete_counts(self):
        with TemporaryDirectory() as work:
            path=Path(work)/'proof.gz'
            db=Path(work)/'db'
            db.write_bytes(b'fixed')
            head=dict(type='manifest',schema=1,width=64,height=48,poses=8,
                      variants=1,packSHA256=s.sha(db))
            item=dict(type='variant',variantIndex=2,scale=[1,1,1],copies=1,scopes={'outside':1},
                      cameras=[TOP]*8,families=[['A',[[0,61,1,0,0],[1,62,1,0,0]]],
                      ['B',[[1,0,30,0,0]]],['C',[]]])
            counts=Counter()
            s.add_counts(counts,item)
            self.assertEqual((counts['reverseOnly'],counts['front64'],counts['noHit']),(1,0,1))
            with gzip.open(path,'wb')as f:s.write(f,[head,item,dict(type='end',totals=counts)])
            self.assertEqual(s.read(path,db)[1]['totals'],counts)
            db.write_bytes(b'other')
            with self.assertRaisesRegex(ValueError,'digest'):s.read(path,db)
            data=gzip.decompress(path.read_bytes()).replace(b'"A"',b'"X"')
            path.write_bytes(gzip.compress(data))
            with self.assertRaisesRegex(ValueError,'digest'):s.read(path)
            with gzip.open(path,'wb')as f:f.write(json.dumps(head).encode())
            with self.assertRaisesRegex(ValueError,'incomplete'):s.read(path)
            item['families'][0][1][0][3]=63
            with self.assertRaisesRegex(ValueError,'invalid hit'):s.check_row(head,item)


if __name__=='__main__':unittest.main()
