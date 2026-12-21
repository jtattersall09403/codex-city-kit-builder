import os,sys,unittest
from pathlib import Path
from math import pi
import numpy as np
ROOT=Path(os.environ.get('THORN_REPO',Path(__file__).resolve().parents[1]))
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review','tests'):sys.path.append(str(ROOT/folder))
from quay_stock import bank_head,deck,bay,stations,roof,valley
from test_reed_stilt import stream,cast
from fabric import Fabric,frame
import headroom
class QuayStock(unittest.TestCase):
    def test_bearing_heads(self):
        for lo,hi,water,typ,embed in [(-1.62,-1.2,-2.4,'dry-head',.36),(-.69,-.31,-2.4,'dry-head',.36),(-3.1,-2.9,-2.4,'marine',.45)]:
            test=lambda f:bank_head(f,0,0,lo,hi,.97,water,True)
            for lev in (0,1):
                f=Fabric('QuayFoot',lev,profile='game')
                self.assertEqual(test(f),typ)
                for m in stream(test,lev):
                    z=cast(m,[(0,0,lo-.8)],[0,0,1])[0]
                    self.assertAlmostEqual(lo-z,embed,delta=.03)
                    self.assertGreaterEqual(cast(m,[(0,0,1.4)],[0,0,-1])[0],.92)
                    # Actual supports reach every intermediate height below
                    # deck and post. Horizontal surface slicing along
                    # column axis gives finite occupied silhouette.
                    self.assertTrue(np.isfinite(m).all())
                    self.assertGreaterEqual(len(m),12)
    def test_two_joined_sections(self):
        w,l=6.8,6.1
        p=stations(w,l,3)
        for lod in (0,1):
            a=stream(lambda f:deck(f,width=w,length=l,beds=[(-1.5,-1.0)]*len(p),rows=3,guard='east',work=True),lod)
            b=stream(lambda f:deck(f,width=w,length=l,beds=[(-.69,-.31)]*len(p),rows=3,guard='east'),lod)
            for q,r in zip(a,b):
                m=np.concatenate((q+[0,-l/2,0],r+[0,l/2,0]))
                p0=np.array([(x,y,.26) for x in np.linspace(-2.6,-.7,81) for y in np.linspace(-.015,.015,65)])
                z=cast(m,p0,[0,0,-1]);self.assertTrue(np.isfinite(z).all());self.assertLessEqual(abs(z).max(),.025)
                for x in (-2.25,-1.20):
                    self.assertIsNone(headroom.test(m,np.array([x,-5.4,0]),np.array([x,5.4,0]),bottom=.065,top=headroom.HEIGHT+.2))
    def test_bay_opening_and_reuse(self):
        for kind,w in [('door',3.05),('cargo',8/3)]:
            for lod in (0,1):
                for m in stream(lambda f:bay(f,width=w,kind=kind),lod):
                    self.assertIsNone(headroom.test(m,np.array([0,-1.,.016]),np.array([0,1.2,.016]),bottom=.065,top=headroom.HEIGHT+.2))
                    # A near jamb intentionally intersects the person box.
                    self.assertIsNotNone(headroom.test(m,np.array([.61,-1.,.016]),np.array([.61,1.2,.016]),bottom=.065))
    def test_valley_seated(self):
        # Each module of the 1% fall has a real timber cradle in the
        # party seam, from 3.225m through the fitted clay liner underside.
        # Probe the upper support at distinct y and x stations.
        for lod in (0,1):
            for base in (3.292,3.353):
                f=Fabric('Valley',lod,profile='game')
                valley(f,length=6.1,start_z=base)
                m,_=stream(lambda f:valley(f,length=6.1,start_z=base),lod)
                pts=np.array([(x,y,3.) for x in (-.18,-.09,.09,.18) for y in np.linspace(-2.95,2.95,17)])
                z=cast(m,pts,[0,0,1])
                self.assertTrue(np.isfinite(z).all())
                self.assertLess(abs(z-3.225).max(),.002)
    def test_reject_unsupported(self):
        with self.assertRaises(ValueError):bank_head(Fabric('Bad'),0,0,-.72,-.12,-.272,-2.4)
        with self.assertRaises(ValueError):bank_head(Fabric('Bad'),0,0,-1.7,-.1,-.272,-2.4)
        with self.assertRaises(ValueError):bay(Fabric('Bad'),width=1.1,kind='door')
if __name__=='__main__':unittest.main()
