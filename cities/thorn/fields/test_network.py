"""Independent checks of the proposed saltrice network and failure cases."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import shapely as sh
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from terrain.revision.relief import solve
from blocks.district import GATES, CITY
from fields.network import GATE, HERE, measure, draw_up, survey


class Fields(unittest.TestCase):
    def test_receipt(self):
        d=measure(draw_up())
        self.assertEqual(json.loads(json.dumps(d)),json.loads((HERE/'network.json').read_text()))
        self.assertEqual((len(d['plots']),d['area']),(20,6748))
        self.assertEqual(sum('stand' in p for p in d['plots']),6)
        self.assertEqual(len({tuple(c['xy']) for c in d['crossings']}),40)

    def test_on_revised_ground(self):
        relief=solve()
        x,y=np.meshgrid(relief.east,relief.north)
        self.assertEqual(tuple(GATES['Coldbrine']),GATE)
        self.assertLess(CITY.boundary.distance(sh.Point(GATE)),1e-6)
        d=measure(draw_up())
        footprint=sh.union_all([sh.box(*p['bounds']) for p in d['plots']]+[
            sh.LineString(p['xy']).buffer(p['width']/2) for p in d['paths']])
        mask=sh.intersects_xy(footprint,x,y)
        self.assertFalse(relief.change[mask].any())
        self.assertGreater(float(relief.z[mask].min()),0)
        self.assertTrue(relief.land.covers(footprint))
        self.assertFalse(relief.protected.intersects(footprint))
        self.assertEqual(footprint.intersection(CITY).difference(sh.Point(GATE).buffer(3)).area,0)

    def test_gate_is_only_city_contact(self):
        d=draw_up()
        gate=sh.Point(GATE)
        for path in d['paths']:
            band=sh.LineString(path['xy']).buffer(path['width']/2)
            if path['id']=='gate':
                contact=band.intersection(CITY)
                self.assertTrue(contact.covers(gate))
                self.assertTrue(gate.buffer(3).covers(contact))
            else:
                self.assertTrue(CITY.disjoint(band),path['id'])
        for plot in d['plots']:
            x,y=plot['stook']
            self.assertTrue(CITY.disjoint(sh.box(x-.968,y-.501,x+.968,y+.501)))
            self.assertTrue(CITY.disjoint(sh.box(*plot['bounds'])))
        for edge in d['water']:
            if edge['width']:
                ditch=sh.LineString([p[:2] for p in edge['xyz']]).buffer(edge['width']/2)
                self.assertTrue(CITY.disjoint(ditch))

    def test_coldbrine(self):
        d=measure(draw_up())
        path=next(p for p in d['paths'] if p['id']=='gate')
        self.assertEqual(path['width'],3.)
        self.assertEqual(path['xy'],survey()[0]['road335'][21:44])
        self.assertEqual(tuple(path['xy'][0]),GATE)
        self.assertTrue(all(a>b for a,b in zip(*path['xy'][:2])))
        self.assertEqual(len(set(map(tuple,path['xy']))),23)
        walks=[p['gateWalkM'] for p in d['plots']]
        self.assertEqual((min(walks),max(walks)),(47.81,183.66))

    def test_duplicate_or_skipped_entry(self):
        for error in ('repeat','skip'):
            with self.subTest(error=error):
                d=draw_up()
                path=next(p for p in d['paths'] if p['id']=='gate')['xy']
                if error=='repeat':
                    path.insert(0,path[0])
                else:
                    del path[1]
                with self.assertRaisesRegex(ValueError,'Coldbrine alignment'):
                    measure(d)

    def test_cut_bund(self):
        d=draw_up()
        d['paths'] = [p for p in d['paths'] if p['id']!='bund4']
        with self.assertRaisesRegex(ValueError,'Disconnected'):
            measure(d)

    def test_closed_sluice(self):
        d=draw_up()
        del d['water'][next(i for i,e in enumerate(d['water']) if e['kind']=='gate')]
        with self.assertRaisesRegex(ValueError,'Broken water'):
            measure(d)

    def test_reversed_channel(self):
        d=draw_up()
        next(e for e in d['water'] if e['kind']=='drain')['xyz'].reverse()
        with self.assertRaisesRegex(ValueError,'Uphill'):
            measure(d)

    def test_missing_service(self):
        d=draw_up()
        del next(p for p in d['plots'] if 'stand' in p)['harvest']
        with self.assertRaisesRegex(ValueError,'Service 20'):
            measure(d)

    def test_rack_on_road(self):
        d=draw_up()
        d['plots'][3]['stook']=d['plots'][3]['walk']
        with self.assertRaisesRegex(ValueError,'Rack blocks'):
            measure(d)


if __name__=='__main__':
    unittest.main()
