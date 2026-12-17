"""Test millimetre metal shoulders in both straight and peened sections."""
from pathlib import Path
import sys
from math import tau
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
from polish import cut_profile
from heraldry import boss
from records import rivet
from ground_fittings import _peen
from quaywork import warp_eye
from fittings import blade_arm


def close_mesh(mesh):
    v,inds=np.unique(mesh[:,:3],axis=0,return_inverse=True)
    triangle=inds.reshape(-1,3)
    edge=np.stack([triangle,np.roll(triangle,-1,axis=1)],axis=2).reshape(-1,2)
    _,count=np.unique(np.sort(edge,axis=1),axis=0,return_counts=True)
    # Exactly two faces per edge, opposite winding, positive signed volume.
    return (np.isfinite(mesh).all() and (count==2).all()
            and len(np.unique(edge,axis=0))==len(edge)
            and np.linalg.det(v[triangle]).sum()>0.)


def rose_error(r,x,z,angles):
    angles=np.append(angles,angles[0]+tau)
    def die(a):
        radius=r*1.12*(1+.115*np.cos(4*a)+.027*np.sin(3*a+4*x)+.022*np.cos(7*a+3*z))
        return np.stack([radius*np.cos(a),radius*np.sin(a)],axis=-1)
    t=np.linspace(0.,1.,33)[:,None]
    a=die(angles)
    curve=die(angles[:-1]+t*np.diff(angles))
    chord=a[:-1]+t[:,:,None]*np.diff(a,axis=0)
    return np.linalg.norm(curve-chord,axis=-1).max()


def stations(r,x,z,profile='source'):
    class Die(Fabric):
        def loft(self,m,rings,*a,**kw):
            self.section=np.asarray(rings[1])[:,:2]
    f=Die('Sign',profile=profile)
    boss(f,x,0,z,r)
    u,v=f.section.T
    return np.unwrap(np.arctan2(v,u-r*.084*.13))


class Shoulder(unittest.TestCase):
    def test_end_seats_and_straight_shank(self):
        for m in ('iron','bronze'):
            for length,r in ((.039,.025),(.009,.0135),(.31,.019),(.008,.009)):
                a,b=.218,.218+length
                points=np.array(cut_profile([(a,r),(b,r)],m))
                self.assertEqual(points[0,0],a)
                self.assertEqual(points[-1,0],b)
                self.assertTrue((np.diff(points[:,0])>0).all())
                self.assertGreaterEqual(points[:,1].min(),.86*r)
                self.assertEqual(points[:,1].max(),r)
                self.assertLess(max(points[0,1],points[-1,1]),r)
                self.assertEqual(len(points),4)

    def test_ordinary_and_already_tapering_stock(self):
        for m,p in [('ivory',[(0,.04),(.03,.04)]),('iron',[(0,.006),(.001,.006)]),
                    ('bronze',[(0,.029),(.031,.022)])]:
            self.assertEqual(cut_profile(p,m),p)

    def test_rose_corner_and_cost(self):
        for x in (-.29,.01,.27):
            for z in (-.31,.03,.28):
                for r in (.0171,.019):
                    for profile,tolerance in [('source',.00029),('game',.00042)]:
                        a=stations(r,x,z,profile)
                        self.assertLessEqual(rose_error(r,x,z,a),tolerance)
                        self.assertLessEqual(len(a),28)

    def test_closed_peened_and_cylindrical_heads(self):
        def straight(f):
            f.beam('bronze',(0,0,0),(0,-.039,0),.05,rounds=8)
        for make in (straight,lambda f:boss(f,.017,0,-.08,.019),
                    lambda f:rivet(f,0,0,0,.011,'bronze'),lambda f:_peen(f,0,0,.021)):
            f=Fabric('Stud')
            make(f)
            mesh=f.pack({'iron':[1],'bronze':[1]},detail='assembly')
            self.assertTrue(close_mesh(np.vstack(list(mesh.values()))))

    def test_existing_sockets(self):
        for op in (warp_eye,blade_arm):
            a,b=Fabric('Mount'),Fabric('Mount',1)
            op(a)
            op(b)
            self.assertEqual(a.sockets,b.sockets)
            self.assertEqual(a.hulls,b.hulls)

if __name__=='__main__':
    unittest.main()
