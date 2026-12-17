"""Run with the Fabric and kit source directories on PYTHONPATH."""
import json
import unittest
from hashlib import sha256
import math

import sys
from pathlib import Path
for part in ("review","kits/core","kits/blackwood","kits/materials","cities/gideon"):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from stock_trace import TracedFabric, Fabric, inventory, encoded, ROOM_ALIASES, RULES
import ground_fittings
import streets
import homestead


def fixture(cls,key='fixture'):
    f=cls(key)
    for cut in (.63,.97):
        with f.at(x=2.,y=-2.,a=.75):
            f.beam('iron',(0,0,0),(0,0,cut),.025,rounds=7)
    f.box('oak',0,0,0,0,.45,1)
    f.box('freestone',0,0,.3,1.4,.33,.086,.008,drip=True)
    f.box('freestone',0,0,.5,1.4,.33,.086,.008)
    f.box('oak',4,1,.07,.14,.14,1.02,.007,True)
    return f


def raw(f):
    digest=sha256()
    digest.update(encoded([f.hulls,f.sockets,f.r.getstate()]).encode())
    for m,faces in f.faces.items():
        digest.update(m.encode())
        for p,q,s in faces:
            digest.update(p.tobytes())
            digest.update(q.tobytes())
            digest.update(encoded(s).encode())
    return digest.hexdigest()


class TestTrace(unittest.TestCase):
    def test_nonintrusive_and_exactly_once(self):
        f=fixture(TracedFabric)
        self.assertEqual(raw(f),raw(fixture(Fabric)))
        report=f.finish()
        stock=inventory([report])
        self.assertFalse(stock['unclassifiedFacets'])
        self.assertEqual(stock['occurrences'],5)
        self.assertEqual(sum(sum(r['polygons'].values()) for r in stock['families']),
                         sum(len(rows) for rows in f.faces.values()))
        by={r['operator']:r for r in stock['families']}
        self.assertEqual(set(by),{'round bar','drip cap','stone course','timber'})
        self.assertEqual(by['round bar']['occurrences'],2)
        self.assertEqual(by['round bar']['cuts'],{'630.0':1,'970.0':1})
        self.assertEqual(by['timber']['materials'],['endgrain','oak'])
        with self.assertRaises(RuntimeError):
            f.box('iron',0,0,0,1,1,1)

    def test_order_repeat_and_duplicate(self):
        def run(key):
            return fixture(TracedFabric,key).finish()
        a,b=run('one'),run('two')
        self.assertEqual(encoded(inventory([a,b])),encoded(inventory([run('two'),run('one')])))
        self.assertEqual(encoded(inventory([a,b])),encoded(inventory(json.loads(encoded([a,b])))))
        self.assertEqual(len(inventory([a,b])['families']),4)
        with self.assertRaises(ValueError):
            inventory([a,a])

    def test_composites_no_double_count(self):
        f=TracedFabric('quarters',aliases=ROOM_ALIASES)
        for angle in (0,math.pi/2,math.pi):
            with f.at(x=angle,a=angle):
                homestead.knee(f,1)
        homestead.knee(f,0)
        f.box('clay',0,0,0,.06,.02,.1)
        d=inventory([f.finish()])
        self.assertEqual(d['occurrences'],5)
        rows=[r for r in d['families'] if r['operator']=='quadrant knee']
        self.assertEqual(sorted(r['occurrences'] for r in rows),[1,3])
        self.assertIn(['fired'],[r['materials'] for r in d['families']])
        self.assertEqual(sum(sum(r['callers'].values()) for r in d['families']),5)

    def test_raw_and_unattributed(self):
        f=TracedFabric('unclaimed')
        f.face('iron',[(0,0,0),(0,1,0),(1,0,0)])
        f.face('iron',[(0,0,0),(0,1,0)])
        d=inventory([f.finish()])
        self.assertEqual(d['occurrences'],0)
        self.assertEqual(len(d['unclassifiedFacets']),1)
        g=TracedFabric('outside')
        g.faces['iron'].extend(f.faces['iron'])
        with self.assertRaisesRegex(ValueError,'unaccounted'):
            g.finish()

    def test_real_scupper_and_grille(self):
        lib={}
        streets.library(lib)
        ground_fittings.register(lib)
        for lod in (0,1):
            reports=[]
            for key in ('QuayScupper','Grille'):
                f=TracedFabric(key,lod)
                lib[key](f)
                original=Fabric(key,lod)
                lib[key](original)
                self.assertEqual(raw(f),raw(original))
                reports.append(f.finish())
            d=inventory(reports)
            self.assertFalse(d['unclassifiedFacets'])
            def counts(op):
                return sorted(r['occurrences'] for r in d['families'] if r['operator']==op)
            self.assertEqual(counts('peened pin'),[] if lod else [2,4])
            self.assertEqual(counts('scupper tooth'),[18])
            self.assertEqual(counts('grille bar'),[6])
            self.assertEqual(counts('drip cap'),[1])
            cap=next(r for r in d['families'] if r['operator']=='drip cap')
            self.assertEqual(cap['profile']['undercut'],not lod)


if __name__=='__main__':
    unittest.main()
