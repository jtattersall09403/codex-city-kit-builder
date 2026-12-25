"""Mid cut cannot turn the processional staircase into a visual ramp."""
import math, unittest
import numpy as np
from civic_stair import flight,landing,COUNT,PITCH,RISE,WIDTH,REST,RUN,CLIMB
from test_factor_back import streams,cast,SCALES
from fabric import Fabric,frame
import headroom
class CivicStairMid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flight=streams(flight,key='CivicFlight')
        cls.rest=streams(landing,key='CivicLanding')
        cls.f0=Fabric('CivicFlight',0,profile='game')
        cls.f1=Fabric('CivicFlight',1,profile='game')
        flight(cls.f0);flight(cls.f1)
        cls.materials={k:v[:,:3].reshape(-1,3,3) for k,v in cls.f1.pack(SCALES).items()}
    def test_near_mid_collision_sockets_agree(self):
        self.assertEqual(self.f0.sockets,self.f1.sockets)
        np.testing.assert_array_equal(self.f0.hulls,self.f1.hulls)
        self.assertEqual(self.f0.sockets,[['foot',0,0,0,0],['head',0,RUN,CLIMB,0]])
        self.assertLessEqual(len(self.flight['mid']),1900)
        self.assertLess(len(self.flight['mid']),.22*len(self.flight['near']))
    def test_each_mid_tread_has_real_nose_recess_and_material_course(self):
        # Horizontal rays at the exact same relative height on each rise;
        # between actual previous and current foot planes. Avoid segment joins.
        pts=lambda h:[[x,i*PITCH-.12,(i+1)*RISE-h] for i in range(COUNT) for x in (-3.45,-2.,-.5,.5,2.,3.45)]
        mid=self.flight['mid']
        nose=cast(mid,pts(.026),(0,1,0))
        backing=cast(mid,pts(.09),(0,1,0))
        # Packing's physical edge wear has a bounded 3mm displacement.
        # Probe the actual measured relief separation as well as both planes.
        self.assertLess(float(abs(nose-.101).max()),.0032)
        self.assertLess(float(abs(backing-.12).max()),.0032)
        self.assertGreater(float((backing-nose).min()),.013)
        self.assertLess(float(abs(cast(mid,pts(.14),(0,1,0))-.12).max()),.0032)
        # The darker band really belongs to the front material, no
        # ray-height-only overlay or false colour baked into textures.
        self.assertLess(float(abs(cast(self.materials['basalt'],pts(.09),(0,1,0))-.12).max()),.0032)
        self.assertLess(float(abs(cast(self.materials['oldstone'],pts(.14),(0,1,0))-.12).max()),.0032)
        # Every nose also has actual horizontal support at the new lip.
        p=np.array([[x,i*PITCH-.012,(i+1)*RISE+.2] for i in range(COUNT) for x in (-3.45,.5,3.45)])
        self.assertLess(float(abs(cast(mid,p,(0,0,-1))-.2).max()),.0032)
    def test_rotated_alt_assembly_landings_and_all_treads(self):
        # Held-back assembly is rotated 27 degrees and translated. Check
        # a second repeated flight and intermediate landing at lower datum.
        R=frame(math.radians(27));O=np.array([19.25,5.6,-4.2])
        trans=lambda p:np.asarray(p)@R.T+O
        p=[]; heights=[]
        for run,z in ((0,0),(RUN+REST,CLIMB)):
            for i in range(COUNT):
                for x in np.linspace(-3.94,3.94,13):
                    for yoff in (.04,.1625,.28):
                        top=z+(i+1)*RISE
                        p.append((x,run+i*PITCH+yoff,top+.3));heights.append(top+O[2])
            for i in range(4):
                for x in np.linspace(-3.94,3.94,13):
                    p.append((x,run+RUN+(i+.5)*REST/4,z+CLIMB+.3));heights.append(z+CLIMB+O[2])
        points=trans(p);heights=np.array(heights)
        for mode in ('near','mid','collision'):
            tri=np.concatenate([self.flight[mode],self.rest[mode]+[0,RUN,CLIMB],
                         self.flight[mode]+[0,RUN+REST,CLIMB],self.rest[mode]+[0,2*RUN+REST,2*CLIMB]])
            tri=trans(tri)
            h=points[:,2]-cast(tri,points,(0,0,-1))
            self.assertLess(float(abs(h-heights).max()),.014,mode)
            for x in (-3.45,0.,3.45):
                for y,z,b,w in ((0,0,RUN,CLIMB),(RUN,CLIMB,RUN+REST,CLIMB),
                               (RUN+REST,CLIMB,2*RUN+REST,2*CLIMB),(2*RUN+REST,2*CLIMB,2*RUN+2*REST-.03,2*CLIMB)):
                    self.assertFalse(headroom.test(tri,trans((x,y,z)),trans((x,b,w))),mode)
if __name__=='__main__':unittest.main()
