"""Tests for exact identity joins and isolated visibility triage."""
from copy import deepcopy
from pathlib import Path
import shlex
from types import SimpleNamespace
import tempfile
import unittest

import sys
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
import stock_sight_report as r


def fixture():
    # Variant 1 lives outside this selected job. Both placed scales must join.
    receipt=dict(profile='game',leafcards=True)
    header=dict(packReceipt=receipt,hit=['cameraIndex',*r.sight.CHANNELS],camera=['eye','aim','lensMM'],
                family=['family','hits'],width=152,height=114,poses=12,alphaSHA256='mask',
                variants=2,jobs=1,completeSelection=False)
    meta=dict(piece='Door',zone='room',lod=0,geometry='unit',mesh='wood',owners='matched',
              copies=1,scopes={'Inn':1},scale=(1,1,1))
    variants={1:dict(meta,zone='exterior'),2:meta,3:dict(meta,scale=(2,1,1),geometry='larger')}
    names='abcdef'
    spec=dict(operator='cut pin',materials=['bronze'],join='rail',exposure='room',profile={})
    audit=SimpleNamespace(variants=variants,hashes={},recipe=receipt,
                         families={key:spec for key in names},by_variant={})
    rows=[]
    for ix in (2,3):
        audit.by_variant[ix]=[(k,ix,None,33 if k=='b' else 0,{'reachable':1},1,1,0,10) for k in names]
        pose=[[-1e-27,1.,1.],[0,0,0],36]
        hits=[['a',[[0,0,150,0,149],[1,0,73,0,0]]],
              ['b',[[0,0,450,0,450]]],
              ['c',[[1,13,0,0,0],[2,0,300,0,0]]],['d',[]],
              ['e',[[0,57,3,0,0],[1,57,0,0,0]]],
              ['f',[[0,510,0,0,0]]]]
        rows.append(dict(type='variant',variantIndex=ix,**variants[ix],cameras=[pose]*12,
                         maskStats=[{}]*12,families=hits))
    return header,rows,audit


class SightReport(unittest.TestCase):
    def test_reverse_queue(self):
        h,v,a=fixture()
        saved=deepcopy(v)
        report=r.Report(h,v,a)
        rev=list(report.lines('reverse'))
        self.assertEqual(v,saved)
        self.assertEqual([x['family']for x in rev],list('aabb'))
        self.assertEqual(rev[0]['cameraID'],[2,1])
        self.assertEqual(rev[0]['opaqueReverse'],73)
        self.assertEqual(rev[-1]['maskedReverse'],450)
        self.assertEqual(rev[-1]['lensPixels'],33)
        self.assertEqual(rev[-1]['alphaSHA256'],'mask')
        self.assertEqual([x['family']for x in report.lines('reverse-views')],list('ccaabb'))
        self.assertEqual([x['family']for x in report.lines('both')],list('ccee'))
        self.assertEqual([x['family']for x in report.lines('misses')],list('dd'))
        self.assertEqual(report.totals['front64'],2)
        self.assertEqual(report.totals['lensWithoutOrbitFront'],2)

    def test_assets_and_summary(self):
        report=r.Report(*fixture())
        summary=report.summary(1)
        self.assertFalse(summary['selectedAll'])
        self.assertEqual(len(summary['reverseOnly']),1)
        self.assertEqual(summary['byLOD'][0]['pairs'],12)
        self.assertEqual(summary['methods'][0]['method'],'cut pin')
        self.assertEqual(summary['assets'][0]['variants'],2)
        self.assertEqual(summary['assets'][0]['copies'],2)
        self.assertEqual(summary['assets'][0]['opaqueReverseOnly'],2)

    def test_command(self):
        row=next(r.Report(*fixture()).lines('reverse'))
        cmd=shlex.split(row['rerun'])
        self.assertEqual(cmd[3],'Door')
        self.assertEqual(cmd[-1],'--leafcards')
        start=cmd.index('--eye')+1
        self.assertNotIn('e',cmd[start])
        self.assertEqual(list(map(float,cmd[start:start+3])),row['eye'])
        self.assertEqual(cmd[cmd.index('--width')+1],'152')

    def test_bad_owner_geometry_scale_and_scope(self):
        for k,bad in [('owners','new'),('geometry','other'),('scale',[2,1,1]),('scopes',{'Other':1})]:
            h,v,a=fixture()
            v[0][k]=bad
            with self.assertRaisesRegex(ValueError,'variant binding'):r.Report(h,v,a)

    def test_bad_or_missing_families(self):
        for action in ('removed','changed','duplicated'):
            h,v,a=fixture()
            items=v[0]['families']
            if action=='removed':items.pop()
            elif action=='changed':items[0][0]='other'
            else:items.append(items[0])
            with self.assertRaisesRegex(ValueError,'family order'):r.Report(h,v,a)

    def test_incomplete_job(self):
        h,v,a=fixture()
        h['variants']=1
        with self.assertRaisesRegex(ValueError,'every scale'):r.Report(h,v[:1],a)
        h,v,a=fixture()
        h['completeSelection']=True
        with self.assertRaisesRegex(ValueError,'scope mismatch'):r.Report(h,v,a)

    def test_different_recipe(self):
        h,v,a=fixture()
        h['packReceipt']={'leafcards':False}
        with self.assertRaisesRegex(ValueError,'pack receipt'):r.Report(h,v,a)

    def test_bad_pack_digest(self):
        with tempfile.TemporaryDirectory()as d:
            base=Path(d)
            db=base/'game.db'
            db.write_bytes(b'unrelated')
            path=base/'sight.jsonl.gz'
            with r.gzip.open(path,'wb')as fp:
                r.sight.write(fp,[dict(type='manifest',schema=1,variants=0,packSHA256='original'),
                                  dict(type='end',totals={})])
            with self.assertRaisesRegex(ValueError,'different pack digest'):r.load(path,base,db)


if __name__=='__main__':unittest.main()
