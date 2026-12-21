"""Independent checks of the proposed saltrice network and failure cases."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import shapely as sh
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from terrain.revision.relief import solve
from blocks.blueprint import GATES, CITY
from fields.network import GATE, HERE, measure, draw_up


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
        self.assertEqual(GATES['Coldbrine'],GATE)
        d=measure(draw_up())
        footprint=sh.union_all([sh.box(*p['bounds']) for p in d['plots']]+[
            sh.LineString(p['xy']).buffer(p['width']/2) for p in d['paths']])
        mask=sh.intersects_xy(footprint,x,y)
        self.assertFalse(relief.change[mask].any())
        self.assertGreater(float(relief.z[mask].min()),0)
        self.assertTrue(relief.land.covers(footprint))
        self.assertFalse(relief.protected.intersects(footprint))
        self.assertEqual(footprint.intersection(CITY).difference(sh.Point(GATE).buffer(3)).area,0)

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
