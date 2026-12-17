"""Per-static foot placement. The near and far mesh may have different minima."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
from soil_beds import bed, origin


def use(folder):
    return patch.dict(os.environ,SOIL_PLAN=str(Path(folder)/'soil.json'))


class GroundContact(unittest.TestCase):
    def setUp(self):
        setup=use(ROOT/'cities/gideon')
        setup.start()
        self.addCleanup(setup.stop)

    def test_waterline_is_stable_across_detail_levels(self):
        for key,world in [('Bank',2.61),('Walk',1.02),('Landing',1.01),
                          ('Slip',2.622),('LowStage',1.02),('Stake',0.),
                          ('Canoe',0.),('Coaster',0.)]:
            with self.subTest(key=key):
                for minimum in (-8.,-.34,None):
                    self.assertEqual(world+bed(key,minimum),0.)

    def test_no_second_ground_band(self):
        for key in ('plasterlight','plasterentry','plasterlightB','plastersolid',
                    'GalleryBay','Hip3x1','DormerHip2','SoakerPan2_3200_2500',
                    'Chimney','WatchRoof','LaneW2N0','YardE0S2'):
            with self.subTest(key=key):
                self.assertEqual(bed(key,None),-100.)
        for key in ('ashlarlight','Party','Loggia','QuayRespond'):
            with self.subTest(key=key):
                self.assertTrue(-1.<bed(key,0.)<0.)

    def test_full_key_and_default_minimum(self):
        for key in ('Banking','Planter','WalkRight','ashlarentry',None):
            self.assertIsNone(bed(key,None))
            self.assertEqual(bed(key,-.013),-.013)

    def test_active_plan_directory_and_first_match(self):
        with TemporaryDirectory() as folder,use(folder):
            self.assertIsNone(bed('Bank',None))
            path=Path(folder)/'soil-beds.json'
            path.write_text(json.dumps({'rules':[['Bank',-1.25],['Bank.*',-2.5]]}))
            self.assertEqual(bed('Bank',None),-1.25)
            self.assertEqual(bed('BankWall',None),-2.5)
            self.assertIsNone(bed('Walk',None))
        self.assertEqual(bed('Bank',None),-2.61)

    def test_adjacent_coordinate_fields(self):
        for key,point in [('LaneW2N0',(-36.,12.)),('LaneW2S1',(-36.,-12.)),
                          ('LaneE0S2',(12.,-36.)),('LaneE11N2',(276.,60.)),
                          ('YardW1N0',(-9.5,9.5)),('YardE0N0',(9.5,9.5)),
                          (None,(0.,0.)),('Bank',(0.,0.)),('LaneE1S1B',(0.,0.))]:
            self.assertEqual(origin(key),point)
        self.assertEqual(origin('LaneW2N0')[1]-12.,origin('LaneW2S1')[1]+12.)
        self.assertEqual(origin('YardW1N0')[0]+9.5,origin('YardE0N0')[0]-9.5)

    def test_grid_pitch_is_plan_specific(self):
        with TemporaryDirectory() as folder,use(folder):
            self.assertEqual(origin('LaneE0N1'),(0.,0.))
            path=Path(folder)/'soil-beds.json'
            pattern='Deck([EW])([0-9]+)([NS])([0-9]+)'
            path.write_text(json.dumps({'grids':[[pattern,3.25]]}))
            self.assertEqual(origin('DeckW1S2'),(-1.625,-4.875))
            self.assertEqual(origin('LaneE0N1'),(0.,0.))

    def test_invalid_grids(self):
        for rule in [['Deck',1],['Deck(.)(.)(.)(.)',0]]:
            with self.subTest(rule=rule),TemporaryDirectory() as folder,use(folder):
                path=Path(folder)/'soil-beds.json'
                path.write_text(json.dumps({'grids':[rule]}))
                with self.assertRaises(ValueError):
                    origin('DeckW1S2')

    def test_reject_invalid_height(self):
        for value in (True,None,'air',float('inf')):
            with self.subTest(value=value),TemporaryDirectory() as folder,use(folder):
                (Path(folder)/'soil-beds.json').write_text(json.dumps({'rules':[['Bank',value]]}))
                with self.assertRaises(ValueError):
                    bed('Bank',None)


if __name__=='__main__':
    unittest.main()
