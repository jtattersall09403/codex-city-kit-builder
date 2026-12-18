"""Route sweep and road cost on unseen data: a synthetic site with a hole, and the example plan."""
import json, sys, tempfile, unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/path))
import road_cost, route_walk

def plate(l,b,r,t,z=0.):
    a,c,d,e=[l,b,z],[r,b,z],[r,t,z],[l,t,z]
    return [a,c,d,d,e,a]

def site(folder,hole=False,lift=0.,height=0.,walls=None):
    # Ground in two plates either side of x 1..2, and an optional gap between them. A deck bridges nothing.
    land=plate(-30,-20,1,20)+plate(2,-20,30,20)+([] if hole else plate(1,-20,2,20))
    deck=plate(-1,-2.6,1,2.6,lift)
    rows=[];pieces={}
    for key,tri in (('Land',land),('Deck',deck)):
        start=len(rows)*32;rows+=[[*p,0,0,1,0,0] for p in tri]
        pieces[key]={'0':[['oldstone',start,len(tri)]],'1':[['oldstone',start,len(tri)]],
                     'hulls':[] if key=='Land' else [[0,0,lift-.05,2,5.2,.1,1,0,0,0,1,0,0,0,1]]}
    (folder/'atlas').mkdir();(folder/'survey').mkdir()
    for level in (0,1):np.asarray(rows,'<f4').tofile(folder/f'atlas/city{level}.bin')
    layout=[['Land',0,0,0,0,'Landscape',1,1,1],['Deck',-6,0,0,0,'Spans',1,1,1]]
    (folder/'atlas/city.json').write_text(json.dumps(dict(layout=layout,pieces=pieces)))
    route=dict(stations=[[-12,0,height],[12,0,height]],width=4.)
    extra={} if walls is None else dict(walls={'Lane':walls})
    (folder/'survey/outbound.json').write_text(json.dumps(dict(routes={'Lane':route},crossings={},**extra)))

class RouteReview(unittest.TestCase):
    def walk(self,**k):
        with tempfile.TemporaryDirectory() as d:
            site(Path(d),**k);return route_walk.run(Path(d))

    def test_whole_ground_passes_both_streams(self):
        report=self.walk()
        self.assertEqual(report['routes'],{'Lane':dict(length=24.,crossings=0)})
        self.assertEqual(report['paths'],6)
        for level in report['lods']:
            for mode in ('visual','collision'):self.assertEqual(level[mode]['failures'],[])

    def test_gap_and_step_fail(self):
        for level in self.walk(hole=True)['lods']:
            for mode in ('visual','collision'):
                bad=level[mode]['failures']
                self.assertEqual({f['path'].split('/')[1] for f in bad},{'centre','left','right'})
                self.assertTrue(all(1<f['first'][0]<2 for f in bad if 'return' not in f['path']))
        # A deck standing 0.3 m proud of the ground is a step on the visual stream.
        level=self.walk(lift=.3)['lods'][0]
        self.assertTrue(level['visual']['failures'])
        self.assertIn('Deck',level['visual']['worst']['owner'])

    def test_shoulder_edges_need_walls(self):
        # Ground level with the road needs no wall. A road 0.5 m up needs one each side.
        self.assertEqual({e['open'] for e in self.walk(walls=[])['edges'].values()},{0})
        bare=self.walk(height=.5,walls=[])['edges']
        self.assertEqual(set(bare),{'Lane -1','Lane +1'})
        for e in bare.values():
            self.assertEqual(e['open'],e['samples']);self.assertAlmostEqual(e['worst'],.614,3)
        half=self.walk(height=.5,walls=[dict(side=-1,start=0,end=24),dict(side=1,start=0,end=12)])['edges']
        self.assertEqual(half['Lane -1']['open'],0)
        self.assertTrue(all(s>12 for s in half['Lane +1']['first']))

    def test_cost_per_metre_of_the_example(self):
        report=road_cost.run(ROOT/'examples/fenward-road.json')
        self.assertEqual(list(report),['Fenward'])
        r=report['Fenward']
        self.assertEqual(set(r['groups']),{'road','spans','seats','piers','walls'})
        self.assertEqual(sum(g['placements'] for g in r['groups'].values()),r['total']['placements'])
        self.assertGreater(r['spanned'],0);self.assertLess(r['spanned'],r['length'])
        self.assertGreater(r['perMetre']['near'],r['perMetre']['far'])
        self.assertGreater(r['spanPerMetre']['near'],r['roadPerMetre']['near'])

if __name__=='__main__':unittest.main()
