"""Return roof coupons against real Thorn stock, including cut positions."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('core','materials','blackwood','thornmarsh'):
    sys.path.insert(0,str(ROOT/'kits'/folder))

import high_gable
import house
from fabric import Fabric


class HighGables(unittest.TestCase):
    def test_seating(self):
        for temple in (True,False):
            c=high_gable.Cut(temple)
            # Test across every straight-sided plate, not just the rib ends.
            xs=np.linspace(0,c.width,7 if temple else 10)
            ends=np.array([c.end(x) for x in xs])
            self.assertTrue((np.diff(ends)<0).all())
            self.assertGreaterEqual(min(ends),0)
            self.assertAlmostEqual(ends[0],c.stop,places=5)
            for x,X,a,b in zip(xs,xs[1:],ends,ends[1:]):
                for t in np.linspace(0,1,17):
                    top=(1-t)*c.roof(x,a)+t*c.roof(X,b)
                    seat=c.host(a*(1-t)+b*t)
                    self.assertGreater(seat-top,.212)
                    self.assertLess(seat-top,.335)
            # Lantern saddles at y = +/- .418 occupy .229 m depth
            # plus the short cross-beams. Leave a full metre behind.
            if temple:
                self.assertGreater(c.depth*house.BAY/2-max(ends),1.)

    def test_conversion(self):
        scales=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        for style,w,d in [('palace',5,3),('temple',3,2)]:
            poses,lib=[],{}
            def put(*r):
                poses.append(r)
            house.assemble(lib,put,style,w,d,2)
            before=poses.copy()
            high_gable.dress(lib,put,dict(style=style,w=w,d=d,levels=2))
            self.assertEqual(before,poses[:-1])
            key,x,y,z,a=poses[-1]
            self.assertEqual((x,y,z,a),(0,-d*1.6,6.8,0))
            self.assertEqual(sum(r[0]=='TmPorch' for r in poses),1)
            self.assertEqual(sum(r[0]=='TmSanctum' for r in poses),int(style=='temple'))
            sizes=[]
            for lod in (0,1):
                f=Fabric(key,lod,profile='game')
                lib[key](f)
                self.assertFalse(f.sockets)
                parts=f.pack(scales)
                p=np.concatenate(list(parts.values()))
                sizes.append(len(p)//3)
                self.assertTrue(np.isfinite(p).all())
                self.assertGreater(p[:,2].min()+z,2.32)
                self.assertGreater(p[:,2].max()+z,13 if style=='palace' else 11)
                self.assertLess(np.abs(p[:,0]).max(),w*house.BAY/2)
                # A clear head passage remains under all additions.
                for hull in f.hulls:
                    axes=np.array(hull[6:]).reshape(3,3)
                    self.assertAlmostEqual(np.linalg.det(axes),1)
                    low=hull[2]+z-abs(axes[2])@np.array(hull[3:6])/2
                    self.assertGreater(low,2.32)
                # Feet must enter the two matching capital beds at 2.478 m.
                supports=[h for h in f.hulls if h[5]>4.55 and h[2]<0]
                self.assertEqual(len(supports),2)
                for h in supports:
                    self.assertAlmostEqual(abs(h[0]),1.281 if style=='temple' else 1.919)
                    self.assertAlmostEqual(h[1],-1.721)
                    self.assertLess(h[2]+z-h[5]/2,2.478)
            self.assertGreater(sizes[0],sizes[1])

    def test_distant_amber_divisions(self):
        for temple in (True,False):
            cut=high_gable.Cut(temple)
            f=Fabric('Light',1,profile='game')
            high_gable._light(f,cut)
            strips=[p for p,_,_ in f.faces['bronze']
                    if np.allclose(p[:,1],cut.frame-.2965)]
            self.assertEqual(len(strips),5)
            h=cut.roof(0,cut.frame-.17)-.554
            for j,p in enumerate(strips,1):
                self.assertEqual(p.shape,(4,3))
                self.assertAlmostEqual(p[:,2].mean(),.128+(h-.128)*j/6)
                self.assertAlmostEqual(np.ptp(p[:,2]),.048)
                self.assertAlmostEqual(np.ptp(p[:,0]),2*(cut.post-.163)*(1-j/6)+.059)
                self.assertLess(np.cross(p[1]-p[0],p[2]-p[0])[1],0)
            returns=[p for p,_,_ in f.faces['bronze']
                     if np.allclose(p[:,1].min(),cut.frame-.2965) and
                     np.allclose(p[:,1].max(),cut.frame-.208)]
            self.assertEqual(len(returns),10)
            for j,p in enumerate(returns):
                sign=(-1,1)[j%2]
                self.assertTrue(np.allclose(p[:,2],strips[j//2][:,2].mean()+sign*.024))
                self.assertGreater(sign*np.cross(p[1]-p[0],p[2]-p[0])[2],0)
            self.assertEqual(f.hulls,[])

    def test_decline_mismatched_bay(self):
        with self.assertRaises(ValueError):
            high_gable.dress({},self.fail,dict(style='temple',w=5,d=2,levels=2))


if __name__=='__main__':
    unittest.main()
