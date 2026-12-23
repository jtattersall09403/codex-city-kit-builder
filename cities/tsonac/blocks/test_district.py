"""Fit tests for the Tsonac allocation. No installed geometry is assumed."""
import hashlib
import json
import unittest
from shapely import Point, box, unary_union
from shapely.geometry import shape
from district import ROOT, review, public_floor


class District(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = review()
        cls.plots = {k:shape(v['footprint']) for k,v in cls.d['plots'].items()}
        cls.spaces = {k:shape(v['footprint']) for k,v in cls.d['spaces'].items()}

    def test_authority_and_regeneration(self):
        saved = json.loads((ROOT/'district.json').read_text())
        self.assertEqual(saved, json.loads(json.dumps(self.d)))
        for k,file in [('discovery','Tsonac-Discovery.png'),('east','compass/east.png')]:
            h = hashlib.sha256((ROOT.parent/'concepts'/file).read_bytes()).hexdigest()
            self.assertEqual(h, self.d['composition'][k])

    def test_partition_and_no_paper_seams(self):
        polygons = [*self.plots.values(),*self.spaces.values()]
        total = unary_union(polygons)
        self.assertLess(shape(self.d['city']).symmetric_difference(total).area,1e-6)
        self.assertAlmostEqual(total.area,sum(g.area for g in polygons),places=6)
        self.assertAlmostEqual(self.plots['Xanmeer'].area,32**2)
        for name,g in self.plots.items():
            cleaned = g.buffer(-1e-6,join_style='mitre').buffer(1e-6,join_style='mitre')
            self.assertAlmostEqual(g.length, cleaned.length, places=4,msg=name)

    def test_joined_envelopes(self):
        edges = [(r['a'],r['b']) for r in self.d['seams'] if r['length_m']>=2]
        self.assertEqual(set(self.plots),set(k for pair in edges for k in pair))
        for row in self.d['links'].values():
            self.assertGreaterEqual(min(row['bearing_m2']),2)
            edges.append(tuple(row['hosts']))
        reached={'Xanmeer'}
        for _ in range(len(self.plots)):
            for a,b in edges:
                if a in reached or b in reached: reached.update([a,b])
        self.assertEqual(set(self.plots),reached)

    def test_access_and_negative_control(self):
        floor=public_floor(self.spaces)
        core=floor.buffer(-1)
        self.assertEqual(core.geom_type,'Polygon')
        for xy in [*self.d['gates'].values(),*self.d['stations'].values()]:
            self.assertTrue(core.covers(Point(xy)))
        for k,row in self.d['plots'].items():
            if k=='PyramidSkirt':continue
            door=row['door']
            self.assertTrue(core.contains(Point(door['station'])),k)
            self.assertLess(self.plots[k].boundary.distance(Point(door['xy'])),1e-7,k)
        # Block the full mouth of the court. The test must detect isolation.
        severed=floor.difference(box(-2,21,0,25)).buffer(-1)
        point=Point(self.d['stations']['BreakersCourt'])
        self.assertTrue(severed.contains(point))
        self.assertFalse(any(g.contains(point) and g.contains(Point(self.d['gates']['Quay']))
                             for g in severed.geoms))

if __name__=='__main__':
    unittest.main()
