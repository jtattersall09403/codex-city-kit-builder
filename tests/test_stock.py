"""Construction tolerances and independent placement on the walking datum."""
from pathlib import Path
import json, math, sys, unittest
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
import footway, worked, daylight, estuary, public_space
META=json.loads((ROOT/'kits/materials/scales.json').read_text())

class Stock(unittest.TestCase):
    def test_shared_post(self):
        f=Fabric('Corner')
        worked.newel(f,'oak',.4,.7,0,1.3,.115)
        with f.at(.4,.7,0,math.pi/2):
            with self.assertRaisesRegex(ValueError,'share the corner'):
                worked.newel(f,'oak',0,.01,0,1.3,.115)
            worked.newel(f,'oak',.7,.01,0,1.3,.115)

    def test_zero_is_a_face(self):
        f=Fabric('Board')
        # Isolate the zero-datum relief pass from a board's initial camber.
        face=[(-.125,-1.05,0),(.125,-1.05,0),(.125,1.05,0),(-.125,1.05,0)]
        f.face('oak',face,uv=[p[:2] for p in face])
        v=f.pack(META)['oak']
        top=v[(v[:,5]>.98)&(abs(v[:,0])<.09)&(abs(v[:,2])<.004)]
        self.assertGreater(len(top),24)
        self.assertGreater(np.ptp(top[:,2]),.0015)
        self.assertLess(abs(top[:,2]).max(),.002101)
        self.assertGreater(np.ptp(top[:,7]),1.5)

    def test_deck_runs_longitudinally(self):
        f=Fabric('Boardwalk')
        estuary.plank(f,0,3.16,.24,0)
        plank=f.faces['drift']
        self.assertIn('endgrain',f.faces)
        for xyz,uv,shift in plank:
            self.assertGreater(np.ptp(uv[:,1]),3.)
            self.assertLess(np.ptp(uv[:,0]),.26)

    def test_weld_is_independent_of_face_order(self):
        v=np.zeros((20,8));v[:,5]=1;v[:,6]=.07;v[:,7]=np.linspace(0,2.,20)
        v[0,3:6]=[1,0,0]
        ix=np.arange(20)//2
        cut=worked.plane_strokes(v,ix,.91,'oak')
        np.testing.assert_allclose(cut,worked.plane_strokes(v[::-1],ix[::-1],.91,'oak'))
        np.testing.assert_allclose(cut,worked.plane_strokes(v,ix,.91,'cedar')/.91)
        self.assertGreater(np.ptp(cut[:,2]),.0004)
        self.assertNotEqual(cut[0,0],0)

    def test_walked_flag(self):
        with self.assertRaises(ValueError):footway.flag(Fabric('Unit'),'ashlar',.5,.35)
        def floor(wear):
            f=Fabric('Unit')
            footway.flag(f,'patina',.5,.35,track=wear)
            return np.vstack([p for p,*_ in f.faces['patina']])
        delta=floor(1)-floor(0)
        self.assertAlmostEqual(delta[:,2].min(),-.0052)
        np.testing.assert_allclose(delta[:,:2],0)

    def test_arrival_excludes_bowl_without_moving_zone(self):
        zone=sh.box(-3,-3,3,2);bowl=sh.box(-1,-1.6,1,0)
        pt,slots=public_space.arrival(zone,(0,-1.5),[(97,bowl)])
        self.assertGreaterEqual(pt.distance(bowl),.4359)
        self.assertEqual(slots,[97])
        self.assertAlmostEqual(zone.area,30.)
        with self.assertRaises(ValueError):
            public_space.arrival(bowl,(0,-1),[(2,zone)])

    def test_daylight_screen(self):
        glass={'Bank':[dict(center=[0,1,2],extent=[1,.03,1],material='quarry')]}
        city=dict(pieces={'Bank':dict(sockets=[['screen',0,1,2,math.pi/2]])},
                  layout=[['Bank',10,0,3,math.pi/2,'boat',1,1,1]])
        pane,=daylight.placed(city,glass)
        self.assertEqual(pane['center'],[9,0,5])
        self.assertAlmostEqual(pane['yaw'],math.pi)
        rot,translation=daylight.transform(dict(exteriorPose=[3,4,6,math.pi],transform=[1,-2,1,0]))
        np.testing.assert_allclose(rot@[1,-2,1]+translation,[3,4,6])
if __name__=='__main__':unittest.main()
