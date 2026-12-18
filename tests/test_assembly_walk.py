"""Geometry alone can hide a miss between support joints."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'))
import assembly_walk as aw
import numpy as np

def slab(x,span):
    return (aw.CUBE*[span,3,.4]+[x,0,-.2])[aw.SIDES]

class Walking(unittest.TestCase):
    def test_missed_support(self):
        path=list(aw.segments([dict(id='flight',points=[[-.8,0,0],[.8,0,0]])]))
        clear=aw.sweep([('paving',slab(0,2))],path)
        self.assertFalse(clear['failures'])
        gap=aw.sweep([('a',slab(-.51,.98)),('b',slab(.51,.98))],path)
        self.assertGreater(gap['failures'][0]['missing'],0)
        blocked=aw.sweep([('paving',slab(0,2)),('spar',slab(0,.04)+[0,0,1.7])],path)
        self.assertEqual(blocked['failures'][0]['obstacle'],'spar')
    def test_bad_path(self):
        for points in [[],[[0,1,0],[0,1,.2]],[[0,0,0],[0,1,np.nan]]]:
            with self.assertRaises(ValueError):
                list(aw.segments([dict(id='a',points=points)]))
