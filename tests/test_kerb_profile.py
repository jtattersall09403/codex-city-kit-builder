"""The reduced street profile keeps the master cut positions and wheel trough."""
from pathlib import Path
from unittest.mock import patch
import sys,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for rel in ('kits/core','kits/blackwood','kits/materials'):
    sys.path.insert(0,str(ROOT/rel))
import kerbs
from fabric import Fabric


def stock(profile,length,start,end,detail=True,lod=0):
    f=Fabric('LaneSweep',lod)
    f.profile=profile
    with patch.object(kerbs,'_sweep') as chart:
        kerbs.fit(f,(23,-21,0),(23+length,-21,.14),length,detail,start,end)
        return [(a[1],a[3],np.array(a[2])) for a,_ in chart.call_args_list]


def triangles(shape):
    n,m=shape.shape[:2]
    return 2*(n-1)*m+2*(m-2)


class Shoulder(unittest.TestCase):
    def test_curves(self):
        coarse=dense=0
        for i,length in enumerate(np.linspace(.179,1.37,75)):
            a=min(.91,.26*length/.395)
            for start,end in ((a,-a),(-a,a),(a,a)):
                fields=(length,start,end)
                full=stock('source',*fields)
                game=stock('game',*fields)
                self.assertEqual(len(full),len(game))
                for (m,offset,s),(material,phase,g) in zip(full,game):
                    self.assertEqual((m,offset),(material,phase))
                    np.testing.assert_array_equal(s[[0,-1],0],g[[0,-1],0])
                    np.testing.assert_array_equal(s[[0,-1],-1],g[[0,-1],-1])
                    self.assertTrue((np.diff(g[:,:,0],axis=0)>0).all())
                    for p in g[[0,-1]]:
                        self.assertTrue((np.cross(p[1:-1]-p[0],p[2:]-p[0])[:,0]<0).all())
                    if s.shape[1]==7:
                        np.testing.assert_array_equal(s[:,3],g[:,2])
                    else:
                        self.assertEqual(s.shape[1],8)
                        broken=1+np.argmax(s[1:-1,4,2]-s[1:-1,6,2])
                        self.assertTrue(np.any((g[:,3]==s[broken,4]).all(1)))
                    coarse+=triangles(g)
                    dense+=triangles(s)
        self.assertLess(coarse,dense*.72)

    def test_common_bisector_on_grade(self):
        # A very tight hairpin. Each side rises at its own angle.
        f=Fabric('LaneReturn')
        def spin(yaw):
            c,s=np.cos(yaw),np.sin(yaw)
            return np.array([[c,-s,0],[s,c,0],[0,0,1]])
        def tilt(rise):
            s=rise
            c=np.sqrt(1-s*s)
            return np.array([[c,0,-s],[0,1,0],[s,0,c]])
        for yaw in np.deg2rad([155.,-155.,-99.,99.]):
            a=np.array([1.,0,0]);b=spin(yaw)@a
            head=kerbs.corner(a,b)
            tail=kerbs.corner(a,b,-1)
            self.assertIsInstance(head,tuple)
            prev=kerbs.Return(f,0.,tail,1.,.11)
            rear=kerbs.Return(f,head,0.,1.,-.06)
            for y in (-.19,.08,.385):
                for z in (-.02,.015,.135):
                    right=np.array(rear.point([-.5+head[0]*y,y,z]))
                    left=np.array(prev.point([.5+tail[0]*y,y,z]))
                    p=tilt(.11)@(left-.5*a)
                    q=spin(yaw)@tilt(-.06)@(right+.5*a)
                    np.testing.assert_allclose(p,q,atol=1.e-12)
                    self.assertAlmostEqual(p[2],z)
        self.assertEqual(kerbs.corner(a,a),0.)
        self.assertEqual(kerbs.corner(a,b*.1),0.)

    def test_buried_return(self):
        # Both tapered and square paths have a separate closed mortar bed
        # below the walking profile, without a new shape or collision box.
        for start,end in [(0.,0.),((.26,.91),-.21),(.51,-.33)]:
            for lod in [0,1]:
                f=Fabric('LaneReturn',lod)
                kerbs.bedding(f,(11.,0.,7.),(12.,0.,7.),1.,start,end)
                self.assertFalse(f.hulls)
                if lod:
                    self.assertFalse(f.faces)
                    continue
                self.assertEqual(set(f.faces),{'basalt'})
                faces=[v for v,_,_ in f.faces['basalt']]
                self.assertEqual(len(faces),6)
                a=np.vstack(faces)
                self.assertLess(a[:,2].max(),-.01)
                self.assertLess(a[:,1].min(),-.28)
                self.assertGreater(a[:,1].max(),.03)
                self.assertGreater(a[:,0].max(),.51)
                self.assertLess(a[:,0].min(),-.51)
                edges={(tuple(a),tuple(b)) for v in faces for a,b in zip(v,np.roll(v,1,axis=0))}
                self.assertEqual(edges,{(b,a) for a,b in edges})

    def test_sloping_return_seat(self):
        f=Fabric('LaneRamp')
        kerbs.bedding(f,(0.,0.,0.),(.9,0.,.12),.908,0.,(-.56,-4.21))
        body=np.concatenate([v for v,_,_ in f.faces['basalt']])
        self.assertLessEqual(np.ptp(body[:,1]),.034)
        self.assertLess(body[:,2].max(),-.01)
        self.assertGreater(np.ptp(body[:,0]),.92)

    def test_far_and_plain(self):
        for lod,detail in [(1,True),(1,False),(0,False)]:
            fields=(.967,-.374,.512,detail,lod)
            a=stock('source',*fields)
            b=stock('game',*fields)
            self.assertEqual(len(a),len(b))
            for old,new in zip(a,b):
                self.assertEqual(old[:2],new[:2])
                np.testing.assert_array_equal(old[2],new[2])


if __name__=='__main__':
    unittest.main()
