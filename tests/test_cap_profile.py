import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'kits/core'))
from development import cap_profile

class CapProfile(unittest.TestCase):
    def test_opposed_windings(self):
        q=[(1.95,-.043),(2.117,-.128),(2.187,-.215),(2.337,-.215),(2.398,-.183),(2.398,-.05),(2.213,-.021)]
        p=cap_profile(q)
        self.assertEqual(p,[q[-1],*q[:-1]])
        self.assertEqual(cap_profile(p),p)
        for ring,sign in [(p,1),(p[::-1],-1)]:
            x,y=ring[0]
            for (u,v),(a,b) in zip(ring[1:],ring[2:]):
                self.assertGreater(sign*((u-x)*(b-y)-(v-y)*(a-x)),1.e-9)

    def test_no_safe_pivots(self):
        for p in ([(0,0),(1,1),(1,0)],[(0,0),(3,0),(3,2),(2,2),(2,1),(1,1),(1,2),(0,2)]):
            with self.assertRaises(ValueError):cap_profile(p)
