"""Repeatable stock checks with representative site constructors."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
import unittest

import numpy as np

for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))

import civic,estuary,fittings,footway,kerbs,kit,roofing,tidal
from stock_trace import Fabric,TracedFabric,encoded


def digest(f):
    h=sha256(encoded([f.hulls,f.sockets,f.r.getstate()]).encode())
    for m,faces in f.faces.items():
        h.update(m.encode())
        for p,q,s in faces:
            for v in (p,q,s):
                a=np.ascontiguousarray(v)
                h.update(encoded([a.shape,a.dtype.str]).encode())
                h.update(a)
    return h.hexdigest()


def run(key,fn,profile='game',lod=0):
    f=TracedFabric(key,lod,environment='exterior')
    f.profile=profile
    fn(f)
    doc=f.finish()
    counts=Counter()
    for row in doc['rows']:
        counts[row['operator']]+=row['occurrences']
    return doc,counts


class StockTags(unittest.TestCase):
    def test_nested_quay_stock(self):
        for lod in (0,1):
            doc,ops=run('Bank',tidal.bank,lod=lod)
            self.assertEqual(ops['worn flag'],57)
            self.assertEqual(ops['tidal nosing'],16)
            self.assertEqual(ops['salt band'],0 if lod else 10)
            # Each attached salt band already owns the colonies on it.
            self.assertEqual(ops['shell colony'],0 if lod else 8)
            self.assertEqual(ops['facet'],0)
            self.assertEqual(sum(sum(r['polygons'].values()) for r in doc['rows']),
                             doc['polygons'])

    def test_existing_roll_stations_and_rivets(self):
        def tiles(f):
            roofing.tiles(f,1.56,1.2)
            for r in (.127,.14):
                roofing._roll(f,0.,0.,.4,.04,r,'fired')
        doc,ops=run('Tile',tiles)
        p=[r['profile'] for r in doc['rows'] if r['operator']=='barrel tile']
        self.assertEqual(ops['barrel tile'],17)
        self.assertTrue({127.,140.}<={a['radius'] for a in p})
        self.assertTrue(all('tail' in a and 'stop' in a for a in p))
        self.assertEqual({a['starter'] for a in p},{False,True})
        self.assertEqual(ops['facet'],0)

    def test_plants_and_post_binding(self):
        for profile in ('source','game'):
            _,ivy=run('Ivy',civic.planted,profile)
            self.assertEqual((ivy['creeper'],ivy['folded leaf'],ivy['facet']),(18,205,0))
        _,lodge=run('Saxhleel',estuary.lodge)
        self.assertEqual((lodge['reed sheaf'],lodge['wound lashing'],lodge['facet']),(404,21,0))

    def test_regular_and_terminal_kerbs(self):
        def edge(f):
            kerbs.fit(f,[0,0,0],[3,0,0],3,True)
            kerbs.fit(f,[0,0,0],[3,0,.02],3,False,(.5,.7),(.08,.1))
        for lod in (0,1):
            doc,n=run('Edge',edge,lod=lod)
            self.assertEqual(n['facet'],0)
            self.assertGreater(n['kerb stone'],0)
            self.assertEqual(n['gutter sett']==0,bool(lod))
            self.assertEqual({r['profile']['terminal'] for r in doc['rows']},{True,False})
            self.assertTrue(all(float(v)>0 for r in doc['rows'] for v in r['cuts']))

    def test_unmodified_emission_and_random_state(self):
        for key,fn in [('GalleryBay',fittings.balcony),('Stoop',footway.stoop),
                       ('Pan2',lambda f:roofing.pan(f,2)),('Creeper',kit.garland)]:
            for profile in ('source','game'):
                for lod in (0,1):
                    original=Fabric(key,lod)
                    traced=TracedFabric(key,lod,environment='exterior')
                    for f in (original,traced):
                        f.profile=profile
                        fn(f)
                    report=traced.finish()
                    self.assertEqual(digest(traced),digest(original))
                    self.assertNotIn('facet',[r['kind'] for r in report['rows']])

    def test_unrelated_facet_kept(self):
        def mixed(f):
            footway.stone(f,'worn',.5,.3,.2)
            f.face('wet',[(0,0,0),(1,0,0),(0,1,0)])
        _,n=run('Mixed',mixed)
        self.assertEqual(n,{'sill step':1,'facet':1})


if __name__=='__main__':
    unittest.main()
