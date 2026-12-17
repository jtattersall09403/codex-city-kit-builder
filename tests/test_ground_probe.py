"""Run with the installed city source imports or from the kit test directory."""
import json,math,sys,tempfile,unittest
from pathlib import Path
import numpy as np
from unittest.mock import patch,mock_open
ROOT=Path(__file__).resolve().parents[1]
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(ROOT/part))
from fabric import Fabric
from ground_probe import Terrain,probe,mask_shape

def tile(lo,hi,z):
    a,b,c,d=(lo,-1,z),(hi,-1,z),(hi,1,z),(lo,1,z)
    return np.array([[a,b,c],[a,c,d]],'f')

def coupon(path,groups):
    layout=[];pieces={}
    with (path/'city0.bin').open('wb') as stream:
        for k,t in groups.items():
            p=np.zeros((len(t)*3,8),'<f4');p[:,:3]=t.reshape(-1,3)
            pieces[k]={'0':[['stone',stream.tell(),len(p)]]}
            p.tofile(stream);layout.append([k,7,-4,2,math.pi/2,'test',1,1,1])
    (path/'city.json').write_text(json.dumps(dict(layout=layout,pieces=pieces)))
    return Terrain(path)

class GroundProbe(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.pg=mask_shape([[-1,-1],[1,-1],[1,1],[-1,1]])
    def tearDown(self):self.tmp.cleanup()
    def check(self,**meshes):
        scene=coupon(Path(self.tmp.name),dict(Earth=tile(-1,1,0),**meshes))
        return probe(scene,self.pg,[7,-4],90,.1,'Earth','Pave')['summary']
    def test_rotated_cover(self):
        r=self.check(PaveL=tile(-1,0,.047),PaveR=tile(0,1,.047))
        self.assertEqual(r['samples'],400)
        self.assertEqual(r['suspects'],0)
        self.assertAlmostEqual(r['supportAboveTerrainMM'][0],47.,places=2)
    def test_predicted_gap_is_covered_by_street(self):
        r=self.check(Pave=tile(-1,0,.047),Lane=tile(0,1,.11))
        self.assertEqual(r['suspects'],200)
        self.assertEqual(r['actorDown'],0)
        self.assertEqual(r['down'],0)
    def test_terrace_and_canopy(self):
        r=self.check(Pave=tile(-1,1,-.01),Roof=tile(-1,1,3.2))
        self.assertEqual(r['belowOrLevel'],400)
        self.assertEqual(r['down'],0)
        self.assertEqual(r['frontActorDown'],400)
        self.assertEqual(r['frontOblique'],400)
    def test_reversed(self):
        r=self.check(Pave=tile(-1,1,.047)[:,::-1,:])
        self.assertEqual(r['reversedCover'],400)
        self.assertEqual(r['frontActorDown'],0)
    def test_public_piece_supplies_world_origin(self):
        import public_space
        lib={};pose=[]
        class Captured(Exception):pass
        def put(*row):
            pose.extend(row)
            raise Captured  # Stop before publishing the district survey.
        mesh=lambda *_:tile(-1,1,1.)
        plan=[['station','yard',0.,0.,'wash','test']]
        with patch.object(Path,'read_text',return_value=json.dumps(plan)),patch('builtins.open',mock_open(read_data='{"wash":[1]}')):
            with self.assertRaises(Captured):
                public_space.install(lib,put,None,list(self.pg.exterior.coords),mesh,None,None,None,None)
        f=Fabric(pose[0])
        lib[f.key](f)
        np.testing.assert_array_equal(f.surface_origin,pose[1:4])

    def test_yard_relief_preserves_adjacent_plan_edges(self):
        # Offset seam lies inside both centroid chunks, well away from each
        # nominal +/-9.5 boundary. Two chunks and unlike materials must agree.
        xyz=np.array([[.188,0.,3.],[.188,.312,3.05],[.188,.629,3.1]])
        records=[]
        for i,mat in enumerate(('patina','flags','wash','damp','setts')):
            key='YardExample'+str(i)
            f=Fabric(key)
            origin=f.surface_origin=np.array([9.5 if i%2 else -9.5,9.5,0])
            sign=-1 if i%2 else 1
            for a,b in zip(xyz,xyz[1:]):
                mid=(a+b)*.5+[sign*.25,0,0]
                f.face(mat,np.stack([a,b,mid])-origin)
            raw=f.pack({mat:[1.]})[mat]
            points=raw[:,:3]+origin
            seats=np.array([points[np.linalg.norm(points-p,axis=1).argmin()] for p in xyz])
            np.testing.assert_allclose(seats[:,:2],xyz[:,:2],atol=1.e-6)
            records.append(seats)
        for seats in records[1:]:np.testing.assert_allclose(seats,records[0],atol=1.e-6)
        self.assertGreater(np.ptp(records[0][:,2]-xyz[:,2]),.0001)
if __name__=='__main__':unittest.main()
