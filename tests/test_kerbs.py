"""Tight street corners, stock continuity and worn gutter costs."""
from collections import Counter
from pathlib import Path
import math,random,sys,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials'):
    sys.path.append(str(ROOT/path))
from fabric import Fabric
import kerbs

def segment(length=1.33,lod=0,near=True,start=0.,end=0.):
    f=Fabric('LaneTest',lod)
    kerbs.fit(f,(18.,1.,0.),(18.+length,1.,0.),length,near,start,end)
    return f

class Coursing(unittest.TestCase):
    def test_mitres_meet(self):
        for theta in np.linspace(-1.25,1.25,13):
            u=np.array([1.32,0])
            v=np.array([1.32*math.cos(theta),1.32*math.sin(theta)])
            m=kerbs.mitre(u,v)
            turn=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
            np.testing.assert_allclose(turn@[m,1],[-m,1],atol=1.e-8)
        self.assertEqual(kerbs.mitre([1,0],[0,0]),0)

    def test_joint_and_corner_clearance(self):
        rng=random.Random(49)
        for i in range(500):
            length=rng.uniform(.18,1.41)
            bound=min(.91,.26*length/.395)
            p,q=[rng.uniform(-bound,bound) for _ in range(2)]
            n=max(1,round(length/rng.uniform(.37,.81)))
            blocks=list(kerbs.joints(p,q,length,n,rng))
            for y in (-.197,.061,.40):
                ranges=[(kerbs.at(b,y,0),kerbs.at(b,y,1))for b in blocks]
                self.assertGreater(min(b-a for a,b in ranges),.05)
                for (_,b),(c,_) in zip(ranges,ranges[1:]):
                    self.assertGreaterEqual(c-b,.008-1e-8)
                    self.assertLessEqual(c-b,.018+1e-8)

    def test_closed_visual_stock(self):
        for lod,near in ((1,True),(0,False),(0,True)):
            for length in (.19,.62,1.33):
                f=segment(length,lod,near,.1,-.12)
                self.assertFalse(f.hulls)
                for faces in f.faces.values():
                    edges=Counter()
                    for p,q,shift in faces:
                        self.assertTrue(np.isfinite(p).all())
                        self.assertLessEqual(p[:,2].max(),.17)
                        for a,b in zip(p,np.roll(p,-1,axis=0)):
                            edges[tuple(a),tuple(b)]+=1
                    for (a,b),n in edges.items():
                        self.assertEqual(n,1)
                        self.assertEqual(edges[b,a],1)

    def test_gutter_fit(self):
        # Preserve a buried toe, worn end returns and fully supported hollow.
        # Exclude accidental sharp right-angle seams and folded cap fans.
        from unittest.mock import patch
        for i in range(80):
            with patch.object(kerbs,'_sweep') as sweep:
                f=segment(.181+i*.015)
                for call in sweep.call_args_list:
                    _,_,rings,_,chart=call.args
                    v=np.array(rings)
                    self.assertGreater(np.min(np.diff(v[:,:,0],axis=0)),0)
                    for ring in (v[0],v[-1]):
                        cross=np.cross(ring[1:-1]-ring[0],ring[2:]-ring[0])
                        self.assertLess(np.max(cross[:,0]),0)
                    if len(chart)==7:
                        self.assertEqual(len(v),4)
                        self.assertLess(v[:,0,1].max(),.02)
                        self.assertGreater(v[:,1,2].min(),0)
                        self.assertGreater(v[1,1,2]-v[0,1,2],.005)
                        self.assertGreater(v[-2,1,2]-v[-1,1,2],.005)
                    else:
                        self.assertLess(v[:,-1,2].max(),-.015)
                        self.assertGreater(v[:,-1,1].min(),.032)

    def test_lod_preserves_seats_and_materials(self):
        # Endpoints at the heel and heel-to-joint spacing share the same
        # cuts, regardless of how many samples refine each exposed edge.
        for lod in (0,1):
            f=segment(lod=lod);t=segment(lod=lod)
            self.assertEqual(set(f.faces),set(t.faces))
            for k in f.faces:
                np.testing.assert_array_equal(np.vstack([p for p,_,_ in f.faces[k]]),
                                              np.vstack([p for p,_,_ in t.faces[k]]))
            seats=[]
            for k,v in f.faces.items():
                for p,q,s in v:
                    if len(p)>=4 and np.min(p[:,1])<-.16 and np.ptp(p[:,0])<1.e-2:
                        seats.append((k,round(p[p[:,1].argmin(),0],6)))
            if lod==0:old=sorted(seats)
            else:self.assertEqual(old,sorted(seats))

if __name__=='__main__':unittest.main()
