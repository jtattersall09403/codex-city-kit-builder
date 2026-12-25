"""Optional grade stock geometry relationships and policy rejection."""
from pathlib import Path
import sys,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'kits/thornmarsh'),str(ROOT/'kits/core'),str(ROOT/'kits/materials')]
from fabric import Fabric
from field_culvert import Crossing,crossing
from field_culvert_grade import Grade,graded_crossing,inclined_hull

class GradeStock(unittest.TestCase):
    def test_grade_is_optional_and_sockets_are_exact(self):
        c=Crossing(2.,.48,0.);g=Grade(c,.121142857,-.121142857)
        legacy=Fabric('FieldCross',0,profile='game');crossing(legacy,c)
        self.assertEqual([q[0] for q in legacy.sockets],['water-in','way-in','water-out','way-out'])
        for lod in (0,1):
            f=Fabric('FieldCrossGrade',lod,profile='game');graded_crossing(f,g)
            lookup={s[0]:s[1:4] for s in f.sockets}
            self.assertEqual(lookup['water-in'],[0,-1.,.121142857])
            self.assertEqual(lookup['water-out'],[0,1.,-.121142857])
            self.assertAlmostEqual(lookup['invert-in'][2],-.078857143)
            self.assertAlmostEqual(lookup['invert-out'][2],-.321142857)
            self.assertAlmostEqual(lookup['way-in'][2],.45)
            self.assertAlmostEqual(lookup['way-out'][2],.45)
            self.assertEqual(len(f.sockets),6)

    def test_pitched_bed_top_and_bounds(self):
        c=Crossing(3,.85,-.525507097);g=Grade(c,.085364401,-.085364401)
        f=Fabric('Bed',0,profile='game')
        inclined_hull(f,g,-c.water/2,c.water/2,-c.half,c.half,-.42,-.20)
        for box in f.hulls:
            center=np.array(box[:3]);R=np.reshape(box[6:],(3,3));w,d,h=box[3:6]
            self.assertTrue(np.allclose(R.T@R,np.eye(3)))
            top=np.array([[-w/2,-d/2,h/2],[w/2,-d/2,h/2],[w/2,d/2,h/2],[-w/2,d/2,h/2]])@R.T+center
            self.assertTrue(np.allclose(top[:,2]-g.water(top[:,1]),-.20,atol=1e-12))
            self.assertLessEqual(np.max(np.abs(top[:,0])),c.water/2+1e-12)
        envelope=g.envelope()
        self.assertTrue(np.allclose(np.asarray(envelope['surface'])[:,2]-np.asarray(envelope['invert'])[:,2],.20))
        self.assertEqual(len(envelope['surface']),4)

    def test_reject_invalid_or_reversed_mouth(self):
        c=Crossing()
        for i,o in ((float('nan'),0),(-.05,.05),(.1,-.05),(.18,-.18)):
            with self.assertRaises(ValueError):Grade(c,i,o)
        f=Fabric('x',0,profile='game')
        with self.assertRaises(ValueError):graded_crossing(f,Grade(c,0,0),reveal=.011)

    def test_skew_collision_reduction(self):
        c=Crossing(3,.85,-.525507097);g=Grade(c,.085364401,-.085364401)
        old=Fabric('old',0,profile='game');crossing(old,c)
        f=Fabric('new',0,profile='game');graded_crossing(f,g)
        self.assertEqual(len(old.hulls)*12,1368)
        self.assertEqual(len(f.hulls)*12,1080)

if __name__=='__main__':unittest.main()
