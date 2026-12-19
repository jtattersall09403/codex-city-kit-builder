"""Town floor inside a curtain whose gate towers turn off the station line. No Gideon data."""
import sys
import unittest
from pathlib import Path
import shapely as sh

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'kits/core'))
import landform

def load():
    return landform.curtain_support

class TestCurtainSupport(unittest.TestCase):
    def test_turned_gate_keeps_floor_inside_the_built_chord(self):
        support=load()
        stations=[(0,0),(30,0),(30,24),(0,24)]
        # The gate on the east side turns, so its south tower stands 2 m inside the station line.
        offsets=[[(0,0),(0,0)],[(28,1.5),(28,1.5)],[(31,20),(29,26)],[(0,24),(0,24)]]
        floor=sh.Polygon(support(stations,offsets,inset=1.))
        ring=sh.Polygon([p for pair in offsets for p in pair])
        self.assertLess(floor.difference(ring).area,1e-9)
        # The splayed bay outside the station line is still kept inside the wall.
        self.assertGreater(floor.difference(sh.Polygon(stations)).area,.5)
        self.assertTrue(floor.contains(sh.Point(15,12)))
    def test_rejects_crossed_curtain(self):
        support=load()
        with self.assertRaises(ValueError):
            support([(0,0),(10,0),(0,10),(10,10)],[[(0,0),(0,0)],[(10,0),(10,0)],[(0,10),(0,10)],[(10,10),(10,10)]])

class TestHoldFoot(unittest.TestCase):
    def test_bank_held_below_plinth_and_road_kept(self):
        # An unseen wall along y=0 with the town to the south; a bank rising north to 4 m and a road at x 5..7.
        import numpy as np
        y,x=np.mgrid[-4:10:57j,0:12:49j]
        z=np.clip(2+.4*y,0,4.)
        road=(x>=5)&(x<=7)
        out=landform.hold_foot(z,y,top=3.,face=1.2,rise=.5,reach=8.,keep=road)
        foot=(y>0)&(y<=1.2)&~road
        self.assertTrue(np.all(out[foot]<=3.+1e-9))
        self.assertTrue(np.all(out[(y>1.2)&(y<8)&~road]<=3.+.5*(y[(y>1.2)&(y<8)&~road]-1.2)+1e-9))
        self.assertTrue(np.array_equal(out[road],z[road]))
        self.assertTrue(np.array_equal(out[y<=0],z[y<=0]))
        self.assertTrue(np.array_equal(out[y>=8],z[y>=8]))
        self.assertTrue(np.all(out<=z))

if __name__=='__main__':unittest.main()
