"""Run with Gideon src or packaged kit and review directories available."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

import numpy as np

for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
import stock_inventory as inv
from stock_trace import TracedFabric
from material_review import groups


class PlacedStock(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = inv.database(':memory:')
        self.addCleanup(self.db.close)
        self.v = np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],
                           [0,1,0,0,0,1,0,1]],dtype='<f4')
        self.parts = [['iron',0,3]]
        self.site(self.root,2)
        (self.root/'rooms').mkdir()
        self.room = self.root/'rooms/Annex/atlas'
        self.site(self.room,1)
        (self.root/'rooms/index.json').write_text('{"entry":{"shell":"Annex"}}')

    def site(self,path,copies):
        path.mkdir(parents=True,exist_ok=True)
        city = dict(pieces=dict(Pin={'0':self.parts,'1':[]},Unplaced={}),
                    layout=[['Pin',i,1,0,0,'bench',1+i,1,1] for i in range(copies)])
        (path/'city.json').write_text(json.dumps(city))
        (path/'city0.bin').write_bytes(self.v.tobytes())
        (path/'city1.bin').write_bytes(b'')

    def one(self,q):
        return self.db.execute(q).fetchone()[0]

    def setup_jobs(self):
        paths = inv.scan(self.db,self.root,'first','source')
        for (zone,key,lod),items in paths.items():
            f=TracedFabric(key,lod,environment=zone)
            if not lod:
                for i in range(3):
                    f.beam('iron',(0,0,i),(1,0,i),.01,rounds=8)
            h = inv.hash_mesh([] if lod else [('iron',3,inv.sha(self.v))])
            report=f.finish()
            inv.record(self.db,('source',zone,key,lod),'first',(report,h,1-lod),.1)
        inv.refresh(self.db,paths,paths)
        return paths

    def test_weighting_exact_once_and_empty(self):
        self.setup_jobs()
        self.assertEqual(self.one("select count(*) from placements"),3)
        self.assertEqual(self.one("select count(*) from stock_placements"),3)
        self.assertEqual(self.one("select sum(placed) from ranked_stock"),9)
        self.assertEqual(self.one("select sum(bound) from ranked_stock"),9)
        self.assertEqual(self.one("select sum(copies) from coverage where state='empty'"),3)
        self.assertEqual(self.one("select count(distinct scale) from stock_placements"),2)
        self.assertEqual(self.one("select count(*) from coverage where piece='Unplaced'"),0)

    def test_reuse_changed_uv_and_changed_recipe(self):
        self.setup_jobs()
        self.assertFalse(list(inv.queue(self.db,'source',None,None,True)))
        self.v[0,6] = .01
        (self.room/'city0.bin').write_bytes(self.v.tobytes())
        paths=inv.scan(self.db,self.root,'first','source')
        self.assertEqual(self.one("select sum(bound) from ranked_stock"),0)
        inv.refresh(self.db,paths,paths)
        self.assertEqual(self.one("select sum(bound) from ranked_stock"),6)
        self.assertEqual(self.one("select scope from coverage where state='different'"),'Annex')
        inv.scan(self.db,self.root,'first','game')
        self.assertFalse(list(inv.queue(self.db,'source',None,None,True)))
        self.assertEqual(len(list(inv.queue(self.db,'game',None,None,False))),4)
        inv.scan(self.db,self.root,'second','source')
        self.assertEqual(len(list(inv.queue(self.db,'source',['Pin'],[0],False))),2)
        self.assertEqual(self.one("select count(*) from placed_stock"),0)

    def test_scaled_material_aliases(self):
        paths = self.setup_jobs()
        file=self.root/'bindings.csv'
        with file.open('w',newline='') as out:
            w=csv.writer(out)
            w.writerow('scope piece copies level sx sy sz material variant triangles id grain'.split())
            with (self.root/'city0.bin').open('rb') as mesh:
                variant,_ = groups(mesh,self.parts,(1.,1.,1.))
            # The second row claims a stretched scale with the unit digest.
            for sx in [1,2]:
                w.writerow(['Exterior','Pin',1,'near',sx,1,1,'iron',variant,1,
                            'detail'+str(sx),'measured'])
        inv.link_materials(self.db,paths,file)
        self.assertEqual(self.one("select count(*) from material_candidates"),1)
        self.assertEqual(self.one("select detail from material_candidates"),'detail1')

    def test_invalid_group_and_retry(self):
        self.setup_jobs()
        job=('source','exterior','Pin',0)
        inv.record(self.db,job,'first',None,.1,'bad generator')
        self.assertEqual(list(inv.queue(self.db,'source',None,None,True)),[job[1:]])
        self.assertEqual(self.one("select sum(placed) from ranked_stock"),3)
        (self.root/'city0.bin').write_bytes(b'')
        with self.assertRaisesRegex(ValueError,'invalid group'):
            inv.scan(self.db,self.root,'first','source')
        self.assertEqual(self.one("select count(*) from placements"),3)

    def test_real_hardware_nested_composites_and_finish(self):
        import records,quaywork
        for profile in ('source','game'):
            for fn,key,expected in [(records.bell,'SessionBell',[3,1]),
                                    (quaywork.sister,'PileSister',[0,9])]:
                result,_,_ = inv.emit(fn,'exterior',key,0,profile,{},
                                      {'weatheredOakWithEnds':['PileSister']},False)
                self.assertEqual([sum(x['occurrences'] for x in result['rows']
                                       if x['operator']==op)
                                  for op in ('turned casting','through pin')],expected)
                if key=='PileSister':
                    self.assertIn('greyoak',{m for x in result['rows'] for m in x['materials']})
                self.assertEqual(result['polygons'],
                                 sum(sum(r['polygons'].values()) for r in result['rows']))

    def test_distinguish_partial_and_raw_from_operations(self):
        import stock_audit
        self.setup_jobs()
        def mixed(f):
            f.raw['flags']=self.v
            f.face('clay',self.v[:,:3])
            f.beam('iron',(0,0,0),(0,1,0),.01,rounds=8)
        result=inv.emit(mixed,'exterior','Pin',0,'source',{}, {},False)
        inv.record(self.db,('source','exterior','Pin',0),'first',result,.1)
        d=stock_audit.report(self.db,'source',0)
        self.assertEqual(d['totals']['operations'],5)
        self.assertEqual(d['totals']['onMatchedMeshes'],3)
        self.assertEqual(d['coverage'][0]['fullyAssigned'],0)
        self.assertEqual(d['coverage'][1]['fullyAssigned'],1)
        self.assertEqual(d['unassigned'][0]['facets'],2)
        self.assertEqual(d['raw'][0]['triangles'],2)
        self.assertEqual(d['coverage'][0]['withStock'],2)

    def test_raw_and_unclassified_stay_separate(self):
        def raw(f):
            f.raw['iron']=self.v
            f.face('clay',[[0,0,0],[1,0,0],[0,1,0]])
        report,h,_=inv.emit(raw,'room','Stub',0,'source',{}, {},False)
        self.assertIsNone(h)
        self.assertEqual(report['rawTriangles'],{'iron':1})
        self.assertEqual(report['rows'][0]['kind'],'facet')
        self.assertEqual(report['rows'][0]['materials'],['fired'])


if __name__=='__main__':
    unittest.main()
