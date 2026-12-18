"""Negative controls for the packed endpoint verifier."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/folder))

import stock_reuse as check


class Contacts(unittest.TestCase):
    def test_endpoint_ray(self):
        hull=[0,0,0,2,4,.2,*np.eye(3).ravel()]
        vertices=check.boxes([hull])
        origins=np.array([[0,1.99,.33],[0,2.002,.33],[0,2.01,.33]])
        for pitch,expected in [(4,[False]*3),(4.006,[False,True,False])]:
            pair=np.vstack([vertices,vertices+[0,pitch,0]])
            t=check.hits(pair,origins,2,-1,.5)
            self.assertEqual(np.isnan(t).tolist(),expected)

    def test_drainage_and_solid_backing(self):
        # Retain real clearance in the near planks. The distant proxy is continuous.
        data=dict(Ropewalk=dict(internalDrainage=dict(maxMM=7),
                                planks=dict(render=dict(missed=1,maxOpenMM=6))))
        self.assertEqual(check.review_gaps([data]),[])
        self.assertEqual(check.review_gaps([data,data]),[[1,'Ropewalk','planks','render']])
        data['Ropewalk']['planks']['render']['maxOpenMM']=8
        self.assertEqual(len(check.review_gaps([data])),1)
        data=dict(Terrace=dict(coping=dict(collision=dict(missed=20,lines=2,uncoveredOnBothFlanks=2))))
        self.assertEqual(check.review_gaps([data]),[])
        data['Terrace']['coping']['collision']['uncoveredOnBothFlanks']=1
        self.assertEqual(len(check.review_gaps([data])),1)

    def test_removing_cap_fails(self):
        import compose
        sample=dict(id='porch',recipe='portico',parameters=dict(count=2,roof=False))
        self.assertEqual(check.terminal_supports([sample])['Loggia to QuayRespond'],10)
        original=compose.compile_plan
        def delete_end(spec):
            return [row for row in original(spec) if row[0]!='QuayRespond']
        with patch.object(compose,'compile_plan',delete_end):
            with self.assertRaisesRegex(ValueError,'missing or duplicate bearing'):
                check.terminal_supports([sample])

    def test_snapped_gutter_is_not_an_origin(self):
        case=dict(id='Stalls',recipe='market-walk',parameters=dict(n=3))
        fake=dict(MarketWalk=[dict(sockets=[['gutter',0,-2.966,6.097,0]]) for lod in (0,1)])
        self.assertEqual(check.contacts([case],fake)['gutter']['matches'],30)
        fake['MarketWalk'][1]['sockets'][0][1]=.001
        with self.assertRaisesRegex(ValueError,'socket separation'):
            check.contacts([case],fake)


if __name__=='__main__':
    unittest.main()
