"""Keep the two cuts and both sides of Thorn's door generation in register."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('core','materials','blackwood','thornmarsh'):
    sys.path.insert(0,str(ROOT/'kits'/folder))

from fabric import Fabric
import house
import streets
import thorn_water


def leaf(cut,fn):
    f=Fabric('Leaf',cut,profile='game')
    fn(f)
    return f


def planks(f):
    return sorted(round(np.mean(t[:,0]),4) for t,_,_ in f.faces['oak']
                  if np.max(t[:,1])<-.03 and np.ptp(t[:,2])>2)


class LoadDoor(unittest.TestCase):
    def test_ship_matches_house(self):
        building,port={},{}
        house.assemble(building,lambda *args:None,'imperial',3,2,2)
        thorn_water.harbour(port,lambda *args,**kwargs:None)
        for level in (0,1):
            a,b=[leaf(level,stock['Leaf']) for stock in (building,port)]
            self.assertEqual(a.hulls,b.hulls)
            self.assertEqual(a.faces.keys(),b.faces.keys())
            for k in a.faces:
                np.testing.assert_array_equal(np.vstack([t for t,_,_ in a.faces[k]]),
                                              np.vstack([t for t,_,_ in b.faces[k]]))
            self.assertTrue(a.faces['bronze'])

    def test_shared_default_and_switch(self):
        old=leaf(1,streets.leaf)
        new=leaf(1,lambda f:streets.leaf(f,detailed=True))
        self.assertEqual(old.hulls,new.hulls)
        self.assertNotIn('bronze',old.faces)
        self.assertEqual(planks(new),[round((i-4.5)*.146,4) for i in range(10)])
        self.assertLessEqual(sum(len(t)-2 for rows in new.faces.values() for t,_,_ in rows),880)
        bronze=np.vstack([t for t,_,_ in new.faces['bronze']])
        for side in (-1,1):
            self.assertTrue(np.any((abs(bronze[:,0]-side*.141)<.01)&(bronze[:,2]<1.)))
            for z in (.32,1.81):
                for j in range(4):
                    x=side*(.2+.147*j)
                    self.assertTrue(np.any((abs(bronze[:,0]-x)<.02)&
                                           (abs(bronze[:,2]-z)<.02)&(bronze[:,1]<-.087)))

    def test_fanlight_keeps_opening_and_overlaps_glass(self):
        for level in (0,1):
            a,b=[Fabric('TmImperialEntry',level,profile='game') for _ in range(2)]
            streets.bay(a,'brick','entry')
            streets.bay(b,'brick','entry',fanlight=True)
            self.assertEqual(a.hulls,b.hulls)
            self.assertEqual(a.sockets,b.sockets)
            if level:self.assertNotIn('iron',a.faces)
            metal=np.vstack([t for t,_,_ in b.faces['iron']])
            glass=np.vstack([t for t,_,_ in b.faces['quarry']])
            self.assertGreater(metal[:,2].min(),2.29)
            self.assertGreater(metal[:,1].max(),glass[:,1].min())
            self.assertLess(metal[:,1].min(),glass[:,1].min())


if __name__=='__main__':
    unittest.main()
