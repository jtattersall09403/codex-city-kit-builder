"""Independent actual geometry checks for the oblique party-pier screen."""
import json
import unittest
from functools import partial
from math import atan2
import numpy as np

from test_factor_back import ROOT, streams, cast
from fabric import frame
from factor_link import link
from dres_bay import factor
import court_arch, house, headroom

EAST=json.loads((ROOT/'cities/thorn/research/Physical/merchant/lamps/east.json').read_bytes())

# The measured join used in the courtyard checkpoint. Test its real
# masonry, with all transforms independently applied from the survey.
START=np.array([17.33,.52])
YAW=np.radians(EAST['localYaw_deg'])
MIDDLE=np.asarray(EAST['localMiddle'])
END=MIDDLE+frame(YAW)[:2,:2]@[3.2,.83]
ANGLE=atan2(*(END-START)[::-1])
HALF=float(np.linalg.norm(END-START)/2)
CENTRE=np.r_[.5*(START+END),0.]

def link_frame(tri,pos,yaw):
    return (tri@frame(yaw).T+np.asarray(pos)-CENTRE)@frame(ANGLE)

def winding(tri,point):
    # Signed solid angle of the actual packed surfaces. An entry ray
    # from the link's inside may begin inside its host too; the first hit
    # would then be the host's exit. Measure actual occupancy here.
    a,b,c=(tri-point).transpose(1,0,2)
    la,lb,lc=map(lambda v:np.linalg.norm(v,axis=1),(a,b,c))
    n=np.einsum('ij,ij->i',a,np.cross(b,c))
    d=la*lb*lc+np.einsum('ij,ij->i',a,b)*lc+np.einsum('ij,ij->i',b,c)*la+np.einsum('ij,ij->i',c,a)*lb
    return float(np.arctan2(n,d).sum()/(2*np.pi))


class FactorLink(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.link=streams(link,2*HALF,key='FactorLink')
        arch=streams(partial(court_arch.vault,single=True),key='TilePass')
        roof=streams(partial(house._roof,depth=1,reed=False,end=True),key='ArchStop')
        wall=streams(factor,key='Factor')
        shift=np.r_[MIDDLE,0.]
        other=shift+frame(YAW)@[6.4,0.,0.]
        cls.left={mode:np.concatenate((link_frame(arch[mode],[12.8,0,0],0),
                                link_frame(roof[mode],[16,1.6,6.8],0)))
                  for mode in cls.link}
        cls.right={mode:np.concatenate((link_frame(wall[mode],shift,YAW),
                                link_frame(wall[mode],other,YAW)))
                   for mode in cls.link}

    def test_actual_end_bearings(self):
        for mode in self.link:
            for sign,host in ((-1,self.left[mode]),(1,self.right[mode])):
                with self.subTest(mode=mode,end=sign):
                    # A broad contact strip, rising through both storeys.
                    # Avoid probing exactly on the shared Factor centre
                    # party plane, where solid angle is undefined.
                    for z in [.41,1.12,2.13,3.61,4.61,5.81,6.61]:
                        ws=[abs(winding(host,[sign*HALF,y,z]))
                            for y in [-.29,-.18,-.07,.07,.18,.29]]
                        self.assertGreater(min(ws),.75,(z,ws))
                    # At swept roof level overlap remains on the inner
                    # part of the arch cap. The cap doesn't need to match
                    # the roof's full footprint.
                    high=[abs(winding(host,[sign*HALF,y,7.18]))
                          for y in [-.29,-.18,-.07,.07,.18,.29]]
                    self.assertGreaterEqual(sum(w>.75 for w in high),2,high)

    def test_actual_passage_and_piers(self):
        for mode,tri in self.link.items():
            with self.subTest(mode=mode):
                alltri=np.concatenate((tri,self.left[mode],self.right[mode]))
                for x in [-.55,0,.55]:
                    a,b=np.array([x,-1.5,0.]),np.array([x,1.5,0.])
                    self.assertIsNone(headroom.test(alltri,a,b,bottom=.055))
                for x in [-HALF+.33,HALF-.33]:
                    a,b=np.array([x,-1.5,0.]),np.array([x,1.5,0.])
                    self.assertIsNotNone(headroom.test(tri,a,b,bottom=.055))
                h=cast(tri,[[0,0,1.9]],[0,0,1])[0]+1.9
                self.assertGreater(h,3.15)
                self.assertLess(h,3.65)

    def test_reusable_spans(self):
        for length in (3.4,6.2):
            for mode,tri in streams(link,length,key='OtherLink').items():
                self.assertIsNone(headroom.test(tri,np.array([0,-1.5,0.]),
                                                np.array([0,1.5,0.]),bottom=.055))
                v=tri.reshape(-1,3)
                self.assertLessEqual(max(abs(v[:,0])),length/2+.01)
                self.assertGreater(float(v[:,2].max()),7.37)
                self.assertLess(len(tri),4000 if mode=='near' else 1000)


if __name__=='__main__':
    unittest.main()
