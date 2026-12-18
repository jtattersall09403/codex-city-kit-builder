"""Run with python -m unittest test_stock_delta."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
import zlib

sys.path.append(str(Path(__file__).resolve().parents[1]/'review'))
from stock_delta import compare


def panel(key='Panel', zone='room', lod=0, order=('a','b'), owner='o', mesh='m',
          scales=(1,), scope=None):
    rows=[(k,'kind','method',1,1,0,['material'],'join','inside',{}) for k in order]
    return (zone,key,lod),dict(mesh=mesh,owners=owner,installed={},faces=len(rows),
        families=rows,variants=[dict(scale=[s,1,1],scope=scope or {'Hall':2},
        sha=mesh+str(s),shapes=1,stats=[[1,k] for k in order]) for s in scales])


class Deltas(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder=Path(d.name)

    def write(self, name, *jobs, **opts):
        path=self.folder/name
        stamp=dict(schema=2,profile='game',kernel='grain',columns=['faces','firstTriangle'],
                   chunkTriangles=20000,recipe=name,jobs=len(jobs))
        stamp.update(opts)
        con=sqlite3.connect(path)
        try:
            con.executescript('CREATE TABLE receipt(stamp);'
                              'CREATE TABLE scoped_job(zone,piece,lod,copies,error,data);')
            con.execute('INSERT INTO receipt VALUES(?)',(json.dumps(stamp),))
            for key,job in jobs:
                copies=sum(sum(v['scope'].values()) for v in job['variants'])
                blob=zlib.compress(json.dumps(job).encode())
                con.execute('INSERT INTO scoped_job VALUES(?,?,?,?,NULL,?)',(*key,copies,blob))
            con.commit()
        finally:
            con.close()
        return path

    def test_count_changes_and_shifted_variant_indices(self):
        a=self.write('a',panel(),panel(zone='exterior'),panel(lod=1))
        b=self.write('b',panel(scope={'Hall':1,'Tower':1}),panel(lod=1),panel('A'))
        r=compare(a,b)
        self.assertEqual(r['totals'],dict(reusable=2,changed=0,scaled=0,new=1,removed=1))
        self.assertEqual({tuple(x[-3:]) for x in r['placements'] if x[:3]==['room','Panel',0]},
                         {('Hall',2,1),('Tower',0,1)})
        self.assertEqual(r['variants']['removed'][0][0],'exterior')

    def test_family_ordinals_are_not_identities(self):
        a=self.write('a',panel())
        b=self.write('b',panel(order=('b','a'),owner='o2'))
        r=compare(a,b,families=True)
        self.assertEqual(r['variants']['changed'][0][-1],{'moved':['a','b']})
        self.assertEqual(r['changes'][0]['reasons'],['owners','moved'])
        self.assertEqual(r['counts']['exactGeometry'],1)
        self.assertEqual(r['familyDelta']['stats'],0)

    def test_removed_and_inserted_family(self):
        a=self.write('a',panel())
        b=self.write('b',panel(order=('c','a'),owner='o2'))
        r=compare(a,b,families=True)
        self.assertEqual(r['variants']['changed'][0][-1],
                         {'added':['c'],'removed':['b'],'moved':['a']})

    def test_scale_loss_gain_and_changed_scaled_hash(self):
        a=self.write('a',panel(scales=(1,2,3)))
        b=panel(scales=(4,3,2))
        b[1]['variants'][2]['sha']='changed'
        r=compare(a,self.write('b',b))
        self.assertEqual(r['totals'],dict(removed=1,scaled=1,reusable=1,changed=1,new=0))
        self.assertEqual(r['variants']['reusable'][0][4:],[3,2])
        self.assertEqual(r['changes'][0]['reasons'],['scaledMesh'])

    def test_kernel_change_preserves_geometry_only(self):
        r=compare(self.write('a',panel()),self.write('b',panel(),kernel='new'))
        self.assertEqual(r['metricChanges'],['kernel'])
        self.assertTrue(r['changes'][0]['exactGeometry'])
        self.assertEqual(r['totals']['reusable'],0)

    def test_incomplete_or_inconsistent_rejected(self):
        a=self.write('a',panel())
        for b in [self.write('b',panel(),jobs=2),self.write('c',panel(order=('a','a'))),
                  self.write('d',panel(scales=(1,1))),self.write('e',panel(),profile='source')]:
            with self.assertRaises(ValueError):
                compare(a,b)


if __name__=='__main__':
    unittest.main()
