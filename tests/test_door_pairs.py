"""Both sweeps of a load door must end on their own side of the leaf."""
from pathlib import Path
import math,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
for sub in ('review','src','kits/core'):sys.path.append(str(ROOT/sub))
import numpy as np
import door_pairs,roomcheck

def slab(x0,y0,x1,y1,z):
    return [[[x0,y0,z],[x1,y0,z],[x1,y1,z]],[[x0,y0,z],[x1,y1,z],[x0,y1,z]]]

class Pairs(unittest.TestCase):
    def room(self,yaw=math.pi,y=-3.1):
        return dict(slot='A/entry.1',door='Leaf',transform=[.4,y,0,yaw],arrival=[.4,y+1.1,.03,0],
            galleries=[dict(slot='A/gallery.1',transform=[2,y,3.4,yaw])],checks=dict(gallery=[2,y+1,3.4]))
    def test_sides(self):
        r=self.room();lines=door_pairs.inside(r)
        for line in lines.values():
            self.assertGreater(line[1][1],-3.1);self.assertAlmostEqual(-3.1+.62,line[1][1])
        out=door_pairs.outside('Leaf',[10,20,2,math.pi/2])['approach']
        self.assertEqual([[12.25,20,2],[10.62,20,2]],[[round(v,6) for v in p] for p in out])
        self.assertEqual(1,len({tuple(p) for p in door_pairs.outside('Casement',[0,0,0,0])['approach']}))
        self.assertEqual([-.2,.2],[door_pairs.outside('Leaf',[0,0,0,0])[k][0][0] for k in ('left','right')])
        self.assertEqual(4,len(door_pairs.outside('Hatch',[0,0,0,0])))
    def test_blocked_street(self):
        # A post in the approach fails. The same street without it passes.
        street=slab(-3,-3,6,3,0);post=[[[1.4,-.2,0],[1.4,.2,0],[1.4,0,2]]]
        line=dict(a=door_pairs.outside('Leaf',[0,0,0,math.pi/2])['approach'])
        self.assertTrue(roomcheck.direct(np.array(street,float),line)['a']['clear'])
        self.assertFalse(roomcheck.direct(np.array(street+post,float),line)['a']['clear'])

if __name__=='__main__':unittest.main()
