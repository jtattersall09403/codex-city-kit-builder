"""Independent stock envelope, rooted sockets and alternate rotated user checks."""
from math import pi,cos,sin
import unittest
import numpy as np
from test_factor_back import streams,cast,SCALES
from fabric import Fabric,frame
from market_stele import stele,RESERVE,RADIUS,HEIGHT,SOIL,CURB
from headroom import test as sweep
import clearance
class MarketStele(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tris=streams(stele,key='MarketStele')
        cls.f=[Fabric('MarketStele',i,profile='game') for i in (0,1)]
        for f in cls.f:stele(f)
    def test_bounds_and_metadata(self):
        self.assertEqual(self.f[0].hulls,self.f[1].hulls)
        self.assertEqual(self.f[0].sockets,self.f[1].sockets)
        for mode,t in self.tris.items():
            p=t.reshape(-1,3)
            self.assertLess(float(np.linalg.norm(p[:,:2],axis=1).max()),RADIUS+.009)
            self.assertGreater(float(p[:,2].max()),HEIGHT-.01)
            self.assertLess(float(p[:,2].max()),HEIGHT+.01)
        self.assertLess(len(self.tris['near']),22000)
        self.assertLess(len(self.tris['mid']),12000)
        self.assertLess(len(self.tris['mid']),.79*len(self.tris['near']))
        self.assertEqual(len(self.f[0].hulls),11)
    def test_bearing_root_and_curb_radial_continuity(self):
        roots=[s[1:4] for s in self.f[0].sockets if s[0].startswith('root-')]
        self.assertEqual(len(roots),15)
        # Dense soil points within the real ring, omitting any overhanging
        # leaves above. Probe just above soil itself to isolate the bearing.
        pts=np.array([(r*cos(a),r*sin(a),SOIL+.085) for r in (1.54,1.66,1.84,1.93) for a in np.arange(128)*2*pi/128])
        for mode in ('near','mid'):
            t=self.tris[mode]
            surface=cast(t,pts,[0,0,-1])
            self.assertTrue(np.isfinite(surface).all(),mode)
            self.assertLess(float(surface.max()),.100,mode)
            # All rooted sockets actually enter the soil. Vertical probe
            # shoots up from root to the soil cap (includes stem contact).
            p=np.asarray(roots)
            d=cast(t,p,[0,0,1])
            self.assertTrue(np.isfinite(d).all(),mode)
            self.assertLess(float(d.max()),.040,mode)
        for mode,t in self.tris.items():
            for a in np.arange(128)*2*pi/128:
                p=[3*cos(a),3*sin(a),.16]
                radial=3-cast(t,[p],[-cos(a),-sin(a),0])[0]
                self.assertTrue(2.18<radial<2.52,(mode,a,radial))
    def test_rotated_lowered_approach(self):
        O=np.array([27.45,-12.12,-.8]);R=frame(.318)
        transform=lambda p:np.asarray(p)@R.T+O
        plane=np.array([[[-5,-5,0],[5,-5,0],[5,5,0]],[[-5,-5,0],[5,5,0],[-5,5,0]]])
        a=np.arange(48)*2*pi/48
        route=np.column_stack((3.25*np.cos(a),3.25*np.sin(a),np.zeros(len(a))))
        for mode,t in self.tris.items():
            t=transform(np.concatenate([t,plane]))
            ring=transform(route)
            self.assertTrue(all(not sweep(t,p,q) for p,q in zip(ring,np.roll(ring,-1,axis=0))),mode)
            for role,x,y,z,a in self.f[0].sockets:
                if not role.startswith('gardener-'):continue
                h=transform([x,y,z+.946])
                self.assertFalse(clearance.triangles((t-h)@frame(a+.318),np.array([.467,.467,.918])).any(),(mode,role))
if __name__=='__main__':unittest.main()
