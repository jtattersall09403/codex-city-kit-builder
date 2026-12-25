"""The two faults no export may carry: a walked surface with no solid, and a bank where people walk. No city's data."""
import sys,unittest
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import walked

def quad(a,b,c,d):return np.array([[a,b,c],[a,c,d]],float)
def level(x,y,X,Y,z):return quad((x,y,z),(X,y,z),(X,Y,z),(x,Y,z))
def slope(x,X,z,Z,y=0,Y=8):return quad((x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z))
def box(x,y,z,X,Y,Z):
    return np.concatenate([level(x,y,X,Y,Z),level(x,y,X,Y,z)[:,::-1],quad((x,y,z),(X,y,z),(X,y,Z),(x,y,Z)),quad((x,Y,z),(x,Y,Z),(X,Y,Z),(X,Y,z)),
                           quad((x,y,z),(x,y,Z),(x,Y,Z),(x,Y,z)),quad((X,y,z),(X,Y,z),(X,Y,Z),(X,y,Z))])
SEED=[(1,1,0)]
def yard(**k):return dict(name='yard',drawn=level(0,0,10,8,0),solid=box(0,0,-.3,10,8,0),**k)

class TestWalked(unittest.TestCase):
    def test_a_yard_with_its_solid_passes(self):
        self.assertEqual(walked.check([yard()],SEED),[])
    def test_a_yard_without_one_is_named(self):
        lane=dict(name='lane',drawn=level(10,0,16,8,0))
        self.assertEqual([r[0] for r in walked.report([yard(),lane],SEED)[1]],['lane'])
    def test_a_solid_a_hand_below_what_is_drawn_does_not_carry_it(self):
        sunk=dict(name='sunk',drawn=level(0,0,10,8,0),solid=box(0,0,-.5,10,8,-.2))
        self.assertIn('not solid: sunk',walked.check([sunk],SEED)[0])
    def test_what_nobody_reaches_is_left(self):
        roof=dict(name='roof',drawn=level(0,0,10,8,6)); island=dict(name='island',drawn=level(20,0,30,8,0))
        self.assertEqual(walked.check([yard(),roof,island],SEED),[])
    def test_a_roof_whose_solid_hangs_lower_than_it_is_drawn_is_named(self):
        roof=dict(name='roof',drawn=box(0,0,2.2,10,8,3),solid=box(0,0,1.6,10,8,3))
        P=walked.report([yard(),roof],SEED)[0]
        self.assertEqual([r[0] for r in walked.low([yard(),roof],P)],['roof']); self.assertTrue(any('hangs' in r for r in walked.check([yard(),roof],SEED)))
        self.assertEqual(walked.low([yard(),dict(roof,solid=box(0,0,2.2,10,8,3))],P),[])
        post=dict(name='post',drawn=box(4.9,3.9,0,5.1,4.1,3),solid=box(4.6,3.6,0,5.4,4.4,3)); self.assertEqual(walked.low([yard(),post],P),[])
    def test_a_wall_stops_the_walk(self):
        wall=dict(name='wall',drawn=box(9.9,-1,-1,10.1,9,3),solid=box(9.9,-1,-1,10.1,9,3)); behind=dict(name='behind',drawn=level(10,0,16,8,0))
        self.assertEqual(walked.check([yard(),wall,behind],SEED),[])
    def test_a_bank_fails_and_a_street_a_wall_and_a_stair_do_not(self):
        bank=dict(name='bank',drawn=slope(10,12,0,2.4))
        self.assertEqual([r[0] for r in walked.report([yard(),bank],SEED)[2]],['bank'])
        self.assertEqual(walked.report([yard(),dict(bank,stair=True)],SEED)[2],[])
        self.assertEqual(walked.report([yard(),dict(name='wall',drawn=slope(10,10.3,0,2.4))],SEED)[2],[])
        self.assertEqual(walked.report([yard(),dict(name='kerb',drawn=slope(10,10.5,0,.6))],SEED)[2],[])
        steps=np.concatenate([box(10+.3*i,0,-.3,10.3+.3*i,8,.17*(i+1)) for i in range(10)])
        self.assertEqual(walked.check([yard(),dict(name='stair',drawn=steps,solid=steps)],SEED),[])
    def test_a_fine_bank_fails_and_the_knocked_edges_of_boards_do_not(self):
        fine=np.concatenate([slope(10+.2*i,10.2+.2*i,.24*i,.24*i+.24,.2*j,.2*j+.2) for i in range(10) for j in range(40)])
        self.assertEqual([r[0] for r in walked.report([yard(),dict(name='bank',drawn=fine)],SEED)[2]],['bank'])
        ribs=np.concatenate([slope(10,12,0,2.4,.16*j,.16*j+.05) for j in range(50)]+[slope(10,10.05,0,.06)])
        self.assertGreater(walked._up(ribs)[1].sum(),walked.BANK)
        self.assertEqual(walked.report([yard(),dict(name='boards',drawn=ribs)],SEED)[2],[])
    def test_earth_behind_a_wall_is_no_bank(self):
        bank=dict(name='bank',drawn=slope(10,12,0,2.4)); wall=dict(name='wall',drawn=box(9.7,-1,-1,10,9,2.5)); lid=dict(name='street',drawn=level(9.7,-1,14,9,2.5))
        self.assertEqual(walked.report([yard(),bank,wall,lid],SEED)[2],[])
    def test_a_bed_carries_drawn_ground_and_leaves_a_bank_bare(self):
        import sys;from pathlib import Path
        sys.path.append(str(Path(__file__).resolve().parents[1]/'kits/core'))
        from fabric import Fabric
        from lite.collide import bed
        g=np.arange(0,12.1,1.);h=lambda x,y:.06*np.sin(x*.7)+.04*y
        ground=np.array([[(a,b,h(a,b)) for a,b in t] for x in g[:-1] for y in g[:-1] for t in (((x,y),(x+1,y),(x+1,y+1)),((x,y),(x+1,y+1),(x,y+1)))])
        drawn=np.concatenate([ground,slope(12,14,.4,3.)]);f=Fabric('Yard',0);n=bed(f,drawn)
        self.assertLess(n,40);solid=np.concatenate([walked.boxes(np.array(f.hulls))])
        P,soft,_=walked.report([dict(name='yard',drawn=ground,solid=solid)],[(1,1,.1)])
        self.assertGreater(len(P),400);self.assertEqual(soft,[])
        self.assertLess(solid[:,:,0].max(),12.3)
if __name__=='__main__':unittest.main()
