"""Cross-check the approved aerial's sightline anchors and the authored partition."""
import json
from pathlib import Path
import unittest
import shapely as sh
from shapely.geometry import shape
from district import ROOT, CITY, ISLAND, COAST, GATES, review


class Plan(unittest.TestCase):
    def setUp(self):
        d = review()
        self.assertEqual(json.loads(json.dumps(d)),json.loads((ROOT/'district.json').read_text()))
        self.d = d
        self.space = {k:shape(r['footprint']) for k,r in d['spaces'].items()}
        self.plot = {k:shape(r['footprint']) for k,r in d['plots'].items()}

    def test_hierarchy(self):
        p = self.plot
        self.assertLess(p['OldKeep'].centroid.x, p['ThornPalace'].centroid.x)
        self.assertLess(p['ThornPalace'].centroid.x,p['SaintRoris'].centroid.x)
        self.assertLess(p['MerchantHall'].centroid.x,self.space['Market'].centroid.x)
        self.assertTrue(self.space['Cistern'].covers(sh.Point(-102,-113).buffer(7)))
        self.assertTrue(self.space['Market'].covers(sh.Point(-67,-113).buffer(3)))
        self.assertTrue(p['Ulvarys'].difference(ISLAND).is_empty)
        self.assertTrue(COAST.covers(CITY))
        self.assertTrue(self.space['ClaimsStair'].covers(sh.box(-65.75,-100,-56.25,-60)))

    def test_public(self):
        walk=sh.union_all(list(self.space.values()))
        self.assertEqual(walk.buffer(-1.2).geom_type,'Polygon')
        for key,xy in GATES.items():
            self.assertTrue(walk.covers(sh.Point(xy)),key)
            self.assertAlmostEqual(CITY.boundary.distance(sh.Point(xy)),0)
        for k,row in self.d['outer_reserves'].items():
            pier=shape(row)
            self.assertTrue(pier.touches(walk),k)
            self.assertTrue(COAST.disjoint(sh.box(72,pier.bounds[1],73,pier.bounds[3])))
        for key,g in self.plot.items():
            self.assertGreaterEqual(g.boundary.intersection(walk.boundary).length,5,key)

    def test_fields_and_fort(self):
        fields=json.loads((ROOT.parent/'fields/network.json').read_text())
        self.assertTrue(all(CITY.disjoint(sh.box(*p['bounds'])) for p in fields['plots']))
        self.assertTrue(CITY.disjoint(sh.box(-267,-57,-223,-13)))
        self.assertTrue(CITY.disjoint(sh.Point(*self.d['Hist']).buffer(7)))


if __name__=='__main__':
    unittest.main()
