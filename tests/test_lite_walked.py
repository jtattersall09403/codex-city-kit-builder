"""The faults no export may carry: a walked surface with no solid, a bank where people walk, a solid in clear air, a floor nobody can see. No city's data."""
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

def doorway(sill,solid,deep=.6):
    """Two rooms, a wall as thick as `deep` between them, and a doorway 1.4 wide through it: its sill drawn or not, solid or not."""
    x=10+deep;piers=np.concatenate([box(10,0,0,x,3.3,3),box(10,4.7,0,x,8,3),box(10,3.3,2.3,x,4.7,3)])
    rows=[yard(),dict(name='wall',drawn=piers,solid=piers),dict(name='hall',drawn=level(x,0,x+8,8,0),solid=box(x,0,-.3,x+8,8,0))]
    return rows+[dict(name='sill',drawn=level(10,3.3,x,4.7,0) if sill else np.zeros((0,3,3)),solid=box(10,3.3,-.3,x,4.7,0) if solid else np.zeros((0,3,3)))]

class TestWalked(unittest.TestCase):
    def test_a_doorway_drawn_and_solid_passes(self):
        for deep in (.3,.6,2.):self.assertEqual(walked.check(doorway(True,True,deep),SEED),[])
    def test_a_doorway_solid_and_not_drawn_is_a_floor_nobody_can_see(self):
        """Ysan's drowned hall had one: a black slot across the way in, and the walk said nothing."""
        for deep in (.3,.6,2.):
            found=walked.check(doorway(False,True,deep),SEED);self.assertEqual(len(found),1);self.assertIn('a floor nobody can see: sill',found[0])
        self.assertEqual(walked.check(doorway(False,True)+[dict(name='bolster',drawn=level(10,3.3,10.6,4.7,-.05))],SEED),[])
    def test_a_ledge_within_a_solid_wall_is_no_fall(self):
        """Shop sills and a wall's foot course stood inside the wall's own block, and were called floors a foot falls through."""
        wall=lambda out:[yard(),dict(name='house',drawn=np.concatenate([level(6,0,6.2,8,.4),level(6.2,0,6.6,8,.4),quad((6,0,0),(6,8,0),(6,8,.4),(6,0,.4))]),solid=box(out,0,-1,9,8,4))]
        self.assertEqual(walked.report(wall(5.95),SEED)[1],[]);self.assertEqual([r[0] for r in walked.report(wall(6.65),SEED)[1]],['house'])
    def test_an_unseen_sill_is_found_however_the_house_is_turned(self):
        for a in (0,.3,.785,1.2):
            c,s=np.cos(a),np.sin(a);R=np.array([[c,s,0],[-s,c,0],[0,0,1]])
            for sill in (False,True):
                rows=[dict(p,drawn=p['drawn']@R,solid=p['solid']@R) for p in doorway(sill,True,.3)]
                self.assertEqual([r[0] for r in walked.blind(rows,walked.report(rows,np.array(SEED)@R)[0])],[] if sill else ['sill'],a)
    def test_a_sill_that_shows_the_ground_under_the_house_is_found(self):
        self.assertIn('nobody can see: sill',walked.check(doorway(False,True)+[dict(name='earth',drawn=level(9,0,12,8,-.8))],SEED)[0])
    def test_a_sill_up_a_step_is_found(self):
        rows=doorway(False,True);rows[2]=dict(name='hall',drawn=level(10.6,0,18,8,.43),solid=box(10.6,0,-.3,18,8,.43))
        self.assertEqual([r[0] for r in walked.blind(rows,walked.report(rows,SEED)[0])],['sill'])
    def test_ground_that_is_only_looked_at(self):
        foot=dict(name='footing',drawn=np.zeros((0,3,3)),solid=box(10,0,-1,16,8,-.02));land=dict(name='Land',drawn=np.zeros((0,3,3)),solid=np.zeros((0,3,3)),earth=level(9,-1,20,9,0))
        self.assertIn('footing',walked.check([yard(),foot],SEED)[0]);self.assertEqual(walked.check([yard(),foot,land],SEED),[])
    def test_an_export_nothing_of_which_can_be_walked_is_a_fault(self):
        import contextlib,io,json,tempfile
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'rooms/Hall').mkdir(parents=True);(Path(d)/'rooms/Hall/room.json').write_text(json.dumps(dict(arrival=[0,0,0,0],refs=[dict(mesh='Gone',position=[0,0,0],yaw=0)])))
            with contextlib.redirect_stdout(io.StringIO()) as said:self.assertEqual(walked.main([d]),1)
        self.assertIn('in Hall: not walked',said.getvalue())
    def test_a_doorway_drawn_and_not_solid_is_named_for_its_solid(self):
        found=walked.check(doorway(True,False,3.),SEED);self.assertEqual(len(found),1);self.assertIn('not solid: sill',found[0])
    def test_what_is_no_unseen_floor(self):
        rim=dict(name='rim',drawn=box(4,3,0,6,5,.4),solid=box(3.7,2.7,0,6.3,5.3,.4))                      # a solid a little wider than its stone
        kerb=dict(name='kerb',drawn=box(0,7.6,0,10,8,.12),solid=box(0,7.6,0,10,8,.2)); under=dict(name='under',drawn=level(0,0,10,8,0),solid=box(0,0,-.3,10,8,-.06))
        roof=dict(name='roof',drawn=box(0,0,2.6,10,8,3),solid=box(0,0,2.6,10,8,3)); stone=dict(name='stone',drawn=box(0,0,0,3,8,3),solid=box(.1,.1,0,2.9,7.9,3))
        self.assertEqual(walked.check([yard(),rim,kerb,roof],SEED),[]);self.assertEqual(walked.check([under],SEED),[]);self.assertEqual(walked.check([yard(),stone],[(8,4,0)]),[])
        slats=np.concatenate([box(10,.6*i,-.1,18,.6*i+.25,0) for i in range(13)])                         # open boards over a floor that is seen between them
        self.assertEqual(walked.check([yard(),dict(name='slats',drawn=slats,solid=box(10,0,-.1,18,7.45,0)),dict(name='bed',drawn=level(10,0,18,8,-.7),solid=box(10,0,-1,18,8,-.7))],SEED),[])
    def test_the_games_own_ground_carries_and_a_shelf_of_air_does_not(self):
        earth=dict(name='the ground',drawn=np.zeros((0,3,3)),solid=level(-5,-5,30,20,-.1),earth=True);pad=dict(name='pad',drawn=np.zeros((0,3,3)),solid=box(10,0,-.3,16,8,0))
        P=walked.report([yard(),pad],SEED)[0];self.assertEqual([r[0] for r in walked.blind([yard(),pad],P)],['pad']);self.assertEqual(walked.blind([yard(),pad,earth],P),[])
        shelf=dict(name='shelf',drawn=box(10,0,-3,16,8,-2),solid=box(10,0,-3,16,8,0));self.assertEqual([r[0] for r in walked.blind([yard(),shelf],P)],['shelf'])
        shut=box(9.9,-1,-1,10.1,9,3);self.assertEqual(walked.blind([yard(),pad,dict(name='wall',drawn=shut,solid=shut)],P),[])          # behind a wall nobody comes to it
    def test_the_solids_of_a_piece_come_apart(self):
        """Steps that share corners are still each its own, and a sheet of ground is none."""
        steps=np.concatenate([box(i,0,0,i+1,2,.2*(i+1)) for i in range(5)]+[level(0,0,9,9,5)])
        self.assertEqual([len(t) for t in walked.lumps(steps)],[12]*5)
        self.assertEqual(walked.inside(walked.lumps(steps),np.array([[.5,1,.1],[.5,1,.3],[4.5,1,.9],[8,8,4.9]])).tolist(),[True,False,True,False])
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


def test_room_reference_frames(tmp_path, monkeypatch):
    """The same rotated landing in both export conventions."""
    import json
    mesh = tmp_path / 'Data' / 'Landing.nif'
    mesh.parent.mkdir()
    mesh.touch()
    slab = level(0, 0, 2, 1, 0)
    monkeypatch.setattr(walked, '_model', lambda _: (slab, slab, 0))
    for name, units, direction, extra in [
            ('legacy', walked.U, -1, {}),
            ('local', 1, 1, {'ref_frame': 'metres-ccw'})]:
        folder = tmp_path / 'rooms' / name
        folder.mkdir(parents=True)
        ref = dict(mesh='Landing', position=[3*units, 4*units, 2*units], yaw=direction*np.pi/2)
        (folder/'room.json').write_text(json.dumps(dict(refs=[ref], **extra)))
    for _, placed, *_ in walked.rooms(tmp_path):
        points = placed[0]['drawn'].reshape(-1, 3)
        np.testing.assert_allclose(points.min(0), [2, 4, 2])
        np.testing.assert_allclose(points.max(0), [3, 6, 2])
