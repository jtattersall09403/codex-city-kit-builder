"""Coordinate and identity checks for close and orbit exposure."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
import stock_triage as t
from stock_evidence import method_hints,associations

class Exposure(unittest.TestCase):
    def setUp(self):
        v=dict(variantIndex=1,piece='Woven',lod=0,zone='room',scale=[1,1,1],
               mesh='mat',geometry='geom',owners='own',copies=1,scopes={'Lodge':1})
        family=['cord',1,None,0,dict(reachable=1,masked=0),None,None,None,17]
        audit=SimpleNamespace(variants={1:v},families={'cord':dict(operator='weave')})
        self.s=SimpleNamespace(audit=audit,pairs=[(v,family,None,None)])
        self.frame=dict(**v,probes=[['cord',17,17,0,10,1.56,[0,0,.21],[0,0,0],0,0,0,0,0,0,475]])

    def test_no_front(self):
        result=t.summary(t.combine(self.s,[self.frame]))
        self.assertEqual(result['totals']['noFrontOpen'],1)
        self.assertEqual(result['largestUnseen'][0]['family'],'cord')

    def test_small_close_only(self):
        self.frame['probes'][0][8]=2
        self.frame['probes'][0][-1]=473
        totals=t.summary(t.combine(self.s,[self.frame]))['totals']
        self.assertEqual((totals['closeOnly'],totals['front'],totals['front64'],totals['rendered']),(1,1,0,0))

    def test_changed_or_missing(self):
        for replacement in ([],[dict(self.frame,mesh='wrong')],[dict(self.frame,scale=[1,1,1.2])],
                            [dict(self.frame,probes=[])],[dict(self.frame,owners='renamed')]):
            with self.assertRaises(ValueError):
                list(t.combine(self.s,replacement))

    def test_new_operators(self):
        out=method_hints(dict(items=[dict(id='L1-04',level=1,operators=['recess','recess']),
                                     dict(id='L1-13',level=1)]))
        self.assertEqual(out['recess'],['L1-04'])
        self.assertEqual(out['woven drop'],[])
        with self.assertRaises(ValueError):method_hints(dict(items=[dict(id='L1-01',level=1,operators='rail')]))
