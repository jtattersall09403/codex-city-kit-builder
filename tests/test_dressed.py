"""How dressed a street looks: the measure on scenes whose answer is known. No city's data."""
import sys,unittest
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import dressed

def quad(a,b,c,d):return np.array([[a,b,c],[a,c,d]],float)
GROUND=quad((-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0))
def wall(x,h=8.):return quad((x,-60,0),(x,60,0),(x,60,h),(x,-60,h))
def place(D,**k):return dict(solid=GROUND,dressing=np.asarray(D,float).reshape(-1,3,3),top=20.,streets=[('lane',[(0,-28),(0,28)],3.)],**k)

class TestDressed(unittest.TestCase):
    def test_bare_ground_is_blank(self):
        rows=dressed.measure(place([]));self.assertEqual(len(rows),2)          # 56 metres are two lengths
        for r in rows:self.assertEqual((r['dressed'],r['blank'],r['ok']),(0,1,False))
    def test_green_walls_on_both_sides_are_dressing(self):
        for r in dressed.measure(place(np.concatenate([wall(-4),wall(4)]))):self.assertTrue(r['ok']);self.assertGreater(r['dressed'],.4)
    def test_one_green_side_leaves_the_other_blank(self):
        for r in dressed.measure(place(wall(4))):self.assertGreater(r['blank'],.28);self.assertFalse(r['ok'])
    def test_what_stands_behind_a_wall_is_not_seen(self):
        p=place(wall(5));p['solid']=np.concatenate([GROUND,wall(4.5)])
        for r in dressed.measure(p):self.assertEqual(r['dressed'],0)
    def test_dressing_in_other_units_stops_the_measure(self):
        with self.assertRaises(SystemExit):dressed.measure(place(wall(4)*70+5000))

if __name__=='__main__':unittest.main()
