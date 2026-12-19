"""Fan cuts round a convex retaining joint on an unseen trace. No Gideon data."""
import sys
from pathlib import Path
for name in ("kits/core","kits/materials","kits/blackwood"):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import math,unittest
from terrace_parts import fan

def chord(p,q,z=4.):
    return ((p[0]+q[0])/2,(p[1]+q[1])/2,z,math.atan2(q[1]-p[1],q[0]-p[0]),math.dist(p,q))

class TestFan(unittest.TestCase):
    # A run east 7 m, then a convex turn of 75 degrees north-east, then a concave turn back.
    pts=[(0,0),(7,0),(7+5*math.cos(math.radians(75)),5*math.sin(math.radians(75))),(15,6)]
    def chords(self):return [chord(p,q) for p,q in zip(self.pts,self.pts[1:])]
    def test_named_convex_joint_is_fanned(self):
        cuts=fan(self.chords(),[(7,0)])
        turn=math.radians(75)
        self.assertEqual(len(cuts),math.ceil(turn/.14)-1)
        for x,y,z,a,d in cuts:
            self.assertAlmostEqual(x,7);self.assertAlmostEqual(y,0);self.assertEqual(z,4.);self.assertEqual(d,0.)
            self.assertTrue(0<a<turn)
        steps=[b[3]-a[3] for a,b in zip(cuts,cuts[1:])]
        self.assertTrue(all(0<s<=.14+1e-9 for s in steps))
    def test_concave_or_unnamed_joint_is_left(self):
        self.assertEqual(fan(self.chords(),[self.pts[2]]),[])
        self.assertEqual(fan(self.chords(),[(50,50)]),[])

if __name__=='__main__':unittest.main()
