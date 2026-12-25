import unittest,os,sys
from pathlib import Path
import numpy as np
ROOT=Path(os.environ.get('THORN_REPO',Path(__file__).resolve().parents[1]))
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review','tests'):
    sys.path.append(str(ROOT/folder))
from stilt_links import support_stations,landing,gate
from test_reed_stilt import stream,cast
from fabric import Fabric,frame
from math import pi
import headroom

class StiltLinks(unittest.TestCase):
    def test_support_stations(self):
        for w,l,n in [(8.5,.8,4),(8.5,3.2,4),(6,8.5,3)]:
            pts=support_stations(w,l,n)
            xs=sorted(set(x for x,y in pts));ys=sorted(set(y for x,y in pts))
            self.assertLessEqual(max(np.diff(xs)),3.15)
            if len(ys)>1:self.assertLessEqual(max(np.diff(ys)),3.15)
            self.assertTrue(all(-w/2<x<w/2 and -l/2<y<l/2 for x,y in pts))
    def test_collision_seam_lap(self):
        pts=support_stations(6,8.5,3)
        fn=lambda f:landing(f,width=6,length=8.5,beds=[-2.6]*len(pts),guards=('east',),rows=3)
        for lev in (0,1):
            f=Fabric('ReedBridge',lev,profile='game');fn(f)
            self.assertAlmostEqual(f.hulls[0][4],8.512)
            a=stream(fn,lev);b=stream(lambda f:gate(f,width=6.,length=6.,lowest=-1.8),lev,'ReedGate')
            for aa,bb in zip(a,b):
                joined=np.concatenate([aa@frame(-pi/2).T+[4.25,-3.,0],bb+[-3.,-3.,0]])
                q=np.array([(x,y,.32) for x in np.linspace(-.015,.015,31) for y in np.linspace(-4.1,-3.14,33)])
                h=cast(joined,q,[0,0,-1])
                self.assertTrue(np.isfinite(h).all())
                self.assertGreaterEqual(h.min(),-.030)
                self.assertLessEqual(h.max(),.010)
                self.assertIsNone(headroom.test(joined,np.array([-5.5,-3.1,0]),np.array([3.,-3.1,0]),bottom=.065))
    def test_end_caps(self):
        for l,guards in [(.8,('west',)),(3.2,('west','east','north'))]:
            pts=support_stations(8.5,l,4)
            bed=[-1.9-.14*i for i in range(len(pts))]
            fn=lambda f:landing(f,width=8.5,length=l,beds=bed,rows=4,guards=guards)
            for lev in (0,1):
                for m in stream(fn,lev):
                    for (x,y),z in zip(pts,bed):
                        d=z-cast(m,[(x,y,z-.75)],[0,0,1])[0]
                        self.assertAlmostEqual(d,.45,delta=.025)
                    h=cast(m,np.array([(x,y,.32) for x in np.linspace(-3.24,-2.35,41)
                                       for y in np.linspace(-l/2+.01,l/2-.31,31)]),[0,0,-1])
                    self.assertTrue(np.isfinite(h).all())
                    self.assertLessEqual(abs(h).max(),.022)
    def test_invalid_input(self):
        with self.assertRaises(ValueError):support_stations(1.,2.)
        with self.assertRaises(ValueError):landing(Fabric('Invalid'),width=8.5,length=.8,beds=[-.4],rows=4)
        with self.assertRaises(ValueError):gate(Fabric('Invalid'),width=8.,length=6.,lowest=-1.8)
if __name__=='__main__':unittest.main()
