"""A rotated trial, a negative aperture test and a complete local room bake."""
import itertools
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
for library in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review'):
    sys.path.insert(0,str(ROOT/library))

import clearance
import house
import roomkit
import thorn_rooms
from fabric import around


def fixture(b):
    rows=[]
    def put(key,x,y,z=0,a=0):
        u,v=around(x,y,b['a'])
        rows.append([key,u+b['x'],v+b['y'],z+b['z'],a+b['a'],b['id'],1,1,1])
    house.assemble({},put,b['style'],b['w'],b['d'],b['levels'])
    return {'layout':rows}


class ThornRooms(unittest.TestCase):
    def setUp(self):
        self.plot=dict(id='Turn',style='reed',w=3,d=2,levels=1,x=5.23,y=-7.21,z=2.12,a=.518)
        self.jobs=json.loads((ROOT/'cities/thorn/plan.json').read_text())['buildings']

    def test_survey_all(self):
        slots=set()
        for plot in self.jobs:
            with self.subTest(name=plot['id']):
                record,_=thorn_rooms.bind(plot,fixture(plot))
                self.assertEqual(record['exterior'],plot['id'])
                self.assertEqual(record['programme']['trade'],plot.get('service','home'))
                self.assertAlmostEqual(record['transform'][3],math.pi)
                self.assertNotIn(record['slot'],slots)
                slots.add(record['slot'])
                for s,t in itertools.combinations(clearance.reservations(record),2):
                    if s['kind']==t['kind']=='actor':continue
                    self.assertLessEqual(clearance.pair(s,t),clearance.EPS)

    def test_moved_door_and_missing_rear_panel(self):
        model=fixture(self.plot)
        leaf=next(row for row in model['layout'] if row[0]=='Leaf')
        leaf[1]+=.015
        with self.assertRaises(ValueError):thorn_rooms.bind(self.plot,model)
        model=fixture(self.plot)
        del model['layout'][5]
        with self.assertRaises(ValueError):thorn_rooms.bind(self.plot,model)

    def test_service_contract(self):
        rooms={b['service']:thorn_rooms.bind(b,fixture(b))[0] for b in self.jobs}
        for service,expected in [('inn',{'rented bed','cooking pot','purse-cutter access'}),
                                 ('ulvarys',{'factor strongbox','letter chest','watch west access','watch east access'}),
                                 ('one',{'arcane enchanter'}),('temple',{'Saint Roris shrine'}),
                                 ('safehouse',{'member chest','member bed','keeper access'}),
                                 ('vicecanons',{'council stolen goods chest','log handover access'})]:
            self.assertTrue(expected.issubset({r['role'] for r in rooms[service]['reserves']}))
        routes=rooms['ulvarys']['routes']
        self.assertEqual(routes['quiet'],routes['escape'][::-1])

    def test_occupied_cargo_and_people(self):
        from unittest.mock import patch
        cargo = dict(reserve=[dict(use='bin',centre=[.4,1.,0],size=[.6,.4,.7])])
        building = dict(checks={'trader access':[1,1,0]},
                        reserves=[dict(role='trader access',position=[1,1,0,0],extent=[.92,.92,1.83]),
                                  dict(role='lockbox',position=[2,1,0,0],extent=[.7,.4,.5])])
        with patch.object(thorn_rooms.housing,'occupied') as verify:
            thorn_rooms.occupied(Path('.'),{'ship':cargo,'shop':building})
        cases=verify.call_args.args[1]
        self.assertEqual(cases['ship']['checks'],{})
        self.assertEqual(cases['ship']['reserves'][0]['position'],[.4,1.,0.,0.])
        self.assertEqual([r['role'] for r in cases['shop']['reserves']],['lockbox'])
        self.assertNotIn('checks',cargo)

    def test_bake_and_partial_build_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ('atlas','materials'):(root/name).mkdir()
            roomkit.write(root/'atlas/city.json',fixture(self.plot))
            roomkit.write(root/'materials/index.json',roomkit.read(ROOT/'kits/materials/scales.json'))
            jobs=thorn_rooms.generate([self.plot],root,only=['Turn'])
            self.assertFalse((root/'atlas/rooms').exists())
            room=jobs['Turn']
            self.assertEqual(room['enclosure']['escaped'],0)
            self.assertEqual(clearance.inspect(root/'Review/room-trial',room,.003)['status'],'clear')


if __name__=='__main__':
    unittest.main()
