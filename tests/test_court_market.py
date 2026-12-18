"""Build an occupied stair precinct from data alone and test its walking lines."""
import sys,json,unittest
from pathlib import Path
from math import pi
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/folder))
import compose,settlement,paved_field,headroom
from fabric import Fabric
class CourtMarket(unittest.TestCase):
    def test_joint(self):
        example=json.loads((ROOT/'examples/court-market.json').read_bytes())
        poses=compose.compile_plan(example)
        lib=settlement.registry(poses)
        self.assertFalse({r[0] for r in poses}-set(lib))
        self.assertEqual(sum(r[0]=='MarketWalk' for r in poses),12)
        self.assertEqual(sum(r[0]=='MarketRill' for r in poses),12)
        self.assertEqual(sum(r[0].startswith('MarketOutfall') for r in poses),6)
        meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        for lod in (1,0):
            f=Fabric('Pronaos',lod,profile='game')
            lib['Pronaos'](f)
            t=np.concatenate(list(f.pack(meta).values()))[:,:3].reshape(-1,3,3)
            for x in (-.41,0,.41):
                self.assertFalse(headroom.test(t,np.array([x,-.575,1.396]),np.array([x,1.84,1.396])))
    def test_split_and_recover(self):
        for w in (8.5,10,43.616,50):
            rows=[]
            paved_field.place(compose.Group(rows,'Flags'),w,[[4.36,'wet',.71,.52],[6,'worn',.89,.72]])
            area=0
            for k,x,y,*_ in rows:
                kw=paved_field.fitted(k).keywords
                self.assertLessEqual(max(kw['width'],kw['depth']),5.)
                area+=kw['width']*kw['depth']
                self.assertLessEqual(abs(x)+kw['width']/2,w/2+.00001)
            self.assertAlmostEqual(area,w*10.36)
    def test_fail_without_partial_output(self):
        rows=[]
        with self.assertRaises(ValueError):
            paved_field.place(compose.Group(rows,'Flags'),10,[[2,'wet',.72,.74],[3,'flags',.72,.74]])
        self.assertEqual(rows,[])
        for key in ('FlagBand_wet_401_99999999_534_533_0','FlagBand_empty_599_599_600_700_0'):
            with self.assertRaises(ValueError):paved_field.fitted(key)
