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
    def test_large_floor_spanning_the_approach(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            atlas=Path(folder)
            v=np.zeros((6,8),dtype="<f4")
            v[:,:3]=np.array(slab(-20,-20,20,20,0)).reshape(6,3)
            v.tofile(atlas/"city0.bin")
            city=dict(layout=[["Land",0,0,0,0,"ground",1,1,1]],
                      pieces={"Land":{"0":[["earth",0,6]]}})
            faces=door_pairs.near(atlas,city,[[0,0,0]])
            self.assertEqual(len(faces),2)
            self.assertAlmostEqual(0,door_pairs.ground(faces,dict(approach=[[0,0,0],[0,-2,0]]))["approach"],3)

    def test_sides(self):
        r=self.room();lines=door_pairs.inside(r)
        for line in lines.values():
            self.assertGreater(line[1][1],-3.1);self.assertAlmostEqual(-3.1+.62,line[1][1])
        out=door_pairs.outside('Leaf',[10,20,2,math.pi/2])['approach']
        self.assertEqual([[12.25,20,2],[10.62,20,2]],[[round(v,6) for v in p] for p in out])
        self.assertEqual(1,len({tuple(p) for p in door_pairs.outside('Casement',[0,0,0,0])['approach']}))
        self.assertEqual(4,len(door_pairs.outside('Hatch',[0,0,0,0])))
    def test_blocked_street(self):
        # A post in the approach fails. The same street without it passes.
        street=slab(-3,-3,6,3,0);post=[[[1.4,-.2,0],[1.4,.2,0],[1.4,0,2]]]
        line=dict(a=door_pairs.outside('Leaf',[0,0,0,math.pi/2])['approach'])
        self.assertTrue(roomcheck.direct(np.array(street,float),line)['a']['clear'])
        self.assertFalse(roomcheck.direct(np.array(street+post,float),line)['a']['clear'])

    def test_board_gap(self):
        # A 15 mm gap between deck boards is floor. A 0.3 m hole is not.
        def deck(gap):return np.array(slab(-1,-3,1,-1-gap/2,0)+slab(-1,-1+gap/2,1,1,0),float)
        line=dict(a=door_pairs.outside('Leaf',[0,0,0,0])['approach'])
        self.assertAlmostEqual(0,door_pairs.ground(deck(.015),line)['a'],3)
        self.assertIsNone(door_pairs.ground(deck(.3),line)['a'])

if __name__=='__main__':unittest.main()
