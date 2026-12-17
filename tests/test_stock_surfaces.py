"""Construction surfaces, raw buffers and attribution guardrails."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

for part in ('review','targets/skyrim-argonia','targets/skyrim-se','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))

import backing,boats,fracture,roofing,stock_audit,stock_inventory,streets
from tempfile import TemporaryDirectory
from contextlib import chdir
import shutil
with TemporaryDirectory() as fixture:
    site=Path(fixture)
    (site/'survey').mkdir()
    shutil.copyfile(Path(__file__).resolve().parents[1]/'cities/gideon/plan.json',site/'survey/plan.json')
    with chdir(site):
        import land
from stock_trace import Fabric,TracedFabric,encoded


def digest(f):
    h=sha256(encoded([f.hulls,f.sockets,f.r.getstate()]).encode())
    for m,faces in f.faces.items():
        h.update(m.encode())
        for p,q,s in faces:
            for value in (p,q,s):
                a=np.ascontiguousarray(value)
                h.update(encoded([a.shape,a.dtype.str]).encode())
                h.update(a)
    for m,vertices in f.raw.items():
        h.update(m.encode())
        h.update(vertices.tobytes())
    return h.digest()


def counts(report):
    result=Counter()
    for row in report['rows']:
        result[row['operator']]+=row['occurrences']
    return result


class Surfaces(unittest.TestCase):
    def test_sheet_counts_ignore_intervening_fasteners(self):
        def example():
            f=TracedFabric('Cut')
            for y in (0.,2.):
                roofing.flashing(f,(0,y,0),(1,y,0),(0,-.25,-.1),gauge=.5)
            return f.finish()
        report=example()
        self.assertEqual(report,example())
        sheets=[s for s in report['rows'] if s['operator']=='flashing sheet']
        self.assertEqual({s['profile']['span'] for s in sheets},{500.,546.})
        self.assertEqual(sum(s['occurrences'] for s in sheets),4)
        self.assertEqual(sum(s['polygons']['iron'] for s in sheets),56)
        self.assertGreater(sum(s['polygons'].get('bronze',0) for s in report['rows']),0)
        self.assertEqual(counts(report)['facet'],0)

    def test_cut_variants_and_levels(self):
        for lod in (0,1):
            f=TracedFabric('Gallery',lod)
            streets.gallery_order(f)
            doc=f.finish()
            tongue={s['profile']['short']:s['occurrences'] for s in doc['rows']
                    if s['operator']=='capital tongue'}
            self.assertEqual(tongue,{} if lod else {True:4,False:8})
            self.assertEqual(counts(doc)['facet'],0)

    def test_distant_simplification(self):
        f=TracedFabric('Far',1)
        f.turn('iron',0,0,[(0,.2),(.5,.2)],16)
        f.beam('iron',(0,0,0),(0,0,1),.04,rounds=7)
        f.arch('iron',0,0,1,.7,.12,.13,17)
        f.box('iron',0,0,0,.6,.2,.1,.01)
        ops={s['operator']:s['profile'] for s in f.finish()['rows']}
        self.assertEqual(ops['turn']['sides'],8)
        self.assertEqual(ops['round bar']['sides'],5)
        self.assertEqual(ops['arch']['segments'],7)
        self.assertEqual(ops['box']['bevel'],0.)

    def test_skew_pan_courses(self):
        for profile in ('game','source'):
            a,b=Fabric('Skew'),TracedFabric('Skew')
            for f in (a,b):
                f.profile=profile
                backing.tilefield(f,1.4,lambda x:1.82+.113*x,2.4,.4)
            doc=b.finish()
            self.assertEqual(digest(a),digest(b))
            ops=counts(doc)
            self.assertEqual(ops['facet'],0)
            self.assertGreater(ops['barrel tile'],0)
            pans=[row for row in doc['rows'] if row['operator']=='scribed pan course']
            self.assertEqual(sum(r['occurrences'] for r in pans),4)
            self.assertEqual(sum(r['polygons']['fired'] for r in pans),4)
            self.assertEqual(sum(r['polygons']['smoked'] for r in pans),4)
            self.assertGreater(len(pans),1)

    def test_hull_hardware_and_skins(self):
        for lod in (0,1):
            f=TracedFabric('Barge',lod)
            boats.hull(f)
            doc=f.finish()
            n=counts(doc)
            self.assertEqual(n['side strake'],8 if lod else 20)
            self.assertEqual(n['bulwark band'],4)
            self.assertEqual(n['garboard floor'],1)
            self.assertEqual(n['deck underside'],1)
            self.assertEqual(n['deck plank'],4 if lod else 18)
            self.assertEqual(n['stem closure'],2)
            self.assertEqual(n['facet'],0)
            self.assertEqual(sum(sum(s['polygons'].values()) for s in doc['rows']),doc['polygons'])

    def test_arch_and_shaft_byte_identical(self):
        for mode in ('source','game'):
            for lod in (0,1):
                a,b=Fabric('Order',lod),TracedFabric('Order',lod)
                for f in (a,b):
                    f.profile=mode
                    streets.fluted_order(f,3.4)
                    for cut in (-1,0,1):
                        fracture.archivolt(f,'freestone',0,0,0,1,.3,.4,.3,.51,free=cut)
                doc=b.finish()
                self.assertEqual(digest(a),digest(b))
                self.assertEqual(counts(doc)['facet'],0)
                arches=[s for s in doc['rows'] if s['operator']=='riven archivolt']
                self.assertEqual({s['profile']['broken'] for s in arches},{-1,0,1})
                self.assertEqual(sum(s['occurrences'] for s in arches),3)

    def test_raw_counts_and_same_material_unknown(self):
        tri=np.array([[[0.,0,0],[1,0,0],[1,1,0]]])
        with patch.object(land,'triangulation',return_value=tri):
            a,b=Fabric('Land'),TracedFabric('Land')
            for f in (a,b):
                land.terrain(f,None)
        doc=b.finish()
        self.assertEqual(digest(a),digest(b))
        self.assertEqual(doc['rawSources']['silt']['generator'],'land.terrain')
        self.assertEqual(doc['rawTriangles'],{'silt':1})
        db=stock_inventory.database(':memory:')
        self.addCleanup(db.close)
        db.executemany("INSERT INTO meta VALUES(?,?)",[('recipe','a'),('source','source')])
        db.execute("INSERT INTO carriers VALUES('Exterior','exterior','Land',0,2,1,'[]',NULL)")
        def audit(report):
            stock_inventory.record(db,('source','exterior','Land',0),'a',(report,None,None),1.)
            return stock_audit.report(db,'source',0)['coverage'][0]
        known=audit(doc)
        self.assertEqual(known['fullyAssigned'],2)
        self.assertEqual(known['attributedRawTriangles'],2)
        self.assertEqual(known['operations'],0)
        other=TracedFabric('Land')
        other.raw['silt']=a.raw['silt']
        other.face('silt',tri[0])
        unknown=audit(other.finish())
        self.assertEqual(unknown['fullyAssigned'],0)
        self.assertEqual(unknown['unknownRawTriangles'],2)
        self.assertEqual(unknown['unassignedFacets'],2)
        doc['rawSources']['silt']['triangles']=3
        with self.assertRaises(ValueError):
            audit(doc)
        self.assertEqual(stock_audit.report(db,'source',0)['coverage'][0],unknown)
        db.execute("DROP TABLE raw_sources")
        self.assertEqual(stock_audit.report(db,'source',0)['coverage'][0],unknown)


if __name__=='__main__':
    unittest.main()
