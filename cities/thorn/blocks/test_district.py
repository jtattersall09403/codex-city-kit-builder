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
        self.assertTrue(self.space['Market'].covers(shape(self.d['composition']['marketStele']['footprint'])))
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

    def test_composition(self):
        c=self.d['composition']
        self.assertEqual(c['reference']['gitBlob'],'09c9da059e08bb101722ef9d52effb0b3e96e0f4')
        self.assertEqual((ROOT/'blueprint.json').read_bytes(),(ROOT/'district.json').read_bytes())
        tiers=c['palace']['tiers']
        self.assertEqual(len(tiers),3)
        self.assertGreater(self.plot['ThornPalace'].area,450)
        for low,high in zip(tiers,tiers[1:]):
            self.assertTrue(shape(low['footprint']).covers(shape(high['footprint'])))
            self.assertEqual(low['top'],high['floor'])
        for tower,support in zip(c['palace']['pylons'],(tiers[0],tiers[-1])):
            self.assertTrue(shape(support['footprint']).covers(shape(tower['footprint'])))
            self.assertEqual(tower['floor'],support['top'])
        self.assertEqual(sum(x['cap']=='gold dome' for x in c['shrine']['crowns']),1)
        self.assertTrue(all(self.plot[x['host']].covers(shape(x['footprint'])) for x in c['shrine']['crowns']))
        self.assertGreater(c['marketStele']['centre'][0],self.d['ClaimsStair']['start'][0])
        self.assertGreater(c['marketStele']['clearTrial_m'],1.0)
        self.assertEqual(len(c['merchantTrial']['retainedDisplacedUses']),9)
        self.assertEqual(c['merchantTrial']['stairTarget'],[[-62.0,-98.5,2.575],[-60.0,-98.5,2.575]])
        for key,row in c['merchantTrial']['setbackRectangles'].items():
            low,high=shape(row['lowerFootprint']),shape(row['upperFootprint'])
            self.assertTrue(self.plot[key].covers(low),key)
            self.assertTrue(low.covers(high),key)
            self.assertLess(row['floor'],row['lowerRoofCap'])
            self.assertLess(row['lowerRoofCap'],row['upperRoofCap'])
            self.assertGreaterEqual(row['minLowerViewClearance_m'],.15)

        hall=c['waterfrontHall']; foot=shape(hall['footprint'])
        self.assertTrue(self.plot['StoneMarket'].covers(foot))
        self.assertAlmostEqual(foot.area,98)
        self.assertGreater(foot.distance(self.plot['StoneMarket'].boundary),1.25)
        self.assertTrue(self.plot['ResinShop'].touches(self.plot['ResinShopReturn1']))
        self.assertEqual(self.d['plots']['ResinShopReturn1']['role'],'ResinShop')
        self.assertLess(foot.distance(shape(self.d['waterfront']['deck'])),3.5)
        approach=shape(hall['approach'])
        public=sh.union_all([*self.space.values(),shape(self.d['waterfront']['walk']),self.plot['StoneMarket']])
        self.assertTrue(public.buffer(1e-6).covers(approach))
        self.assertLess(approach.intersection(shape(self.d['wall'])).area,1e-6)
        self.assertLess(approach.intersection(foot).area,1e-6)
        self.assertLess(approach.intersection(shape(c['merchantTrial']['footprint'])).area,1e-6)
        q=[foot,shape(hall['occupiedAnnex']),shape(hall['parcelCourt']),approach.intersection(self.plot['StoneMarket'])]
        self.assertLess(sh.union_all(q).symmetric_difference(self.plot['StoneMarket']).area,1e-6)
        self.assertAlmostEqual(sum(g.area for g in q),self.plot['StoneMarket'].area)
        court=shape(hall['parcelCourt']); access=shape(hall['balanceApproach'])
        for p in hall['courtFittings'].values():
            g=shape(p);self.assertTrue(court.covers(g));self.assertLess(g.intersection(access).area,1e-6)
        self.assertTrue(court.union(sh.union_all(list(self.space.values()))).buffer(1e-6).covers(access))
        self.assertGreater(hall['groundMin_m'],0)
        self.assertLess(hall['groundMax_m'],hall['floor'])

        w=self.d['waterfront']
        self.assertTrue(shape(w['deck']).touches(shape(self.d['spaces']['Bridge']['footprint'])))
        self.assertEqual(len(w['dwellings']),4)
        self.assertEqual(sum(w['area_m2'][key] for key in ('houses','public')),w['area_m2']['deck'])
        self.assertEqual({row['role'] for row in self.d['plots'].values()}-{'GatePier'},__import__('district').IDS)

    def test_fields_and_fort(self):
        fields=json.loads((ROOT.parent/'fields/network.json').read_text())
        self.assertTrue(all(CITY.disjoint(sh.box(*p['bounds'])) for p in fields['plots']))
        self.assertTrue(CITY.disjoint(sh.box(-267,-57,-223,-13)))
        self.assertTrue(CITY.disjoint(sh.Point(*self.d['Hist']).buffer(7)))


if __name__=='__main__':
    unittest.main()
