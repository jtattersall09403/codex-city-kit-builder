"""Reed bindings, woven door heads and hearth inlays."""
from collections import Counter
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review'):
    sys.path.append(str(ROOT/sub))
from fabric import Fabric
import reedrooms


class ReedContacts(unittest.TestCase):
    def check_closed(self,tri):
        self.assertTrue(np.isfinite(tri).all())
        verts,ids=np.unique(tri[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
        ids=ids.reshape(-1,3)
        edges=Counter(zip(ids.ravel(),np.roll(ids,1,axis=1).ravel()))
        self.assertTrue(all(n==edges[b,a]==1 for (a,b),n in edges.items()))
        a,b,c=verts[ids].astype(float).transpose(1,0,2)
        self.assertGreater(np.sum(np.cross(a,b)*c),0.)

    def test_bundle_and_diagonals(self):
        for profile in ('source','game'):
            for axis,r,turns in ((0,.033,2),(2,.072,3),(1,.112,4),(2,.181,3)):
                with self.subTest(profile=profile,axis=axis,r=r):
                    f=Fabric('Lodge4',profile=profile)
                    ref=Fabric('Lodge4',profile=profile)
                    for _ in range(turns):ref.r.random()
                    with f.at(1.,2.,.1,1.174):
                        reedrooms.lash(f,.02,.01,.031,r,turns,axis)
                    self.assertEqual(f.r.getstate(),ref.r.getstate())
                    tri=f.pack({'cord':[.471]})['cord'].reshape(-1,3,8)
                    self.check_closed(tri)
                    if profile=='game':
                        self.assertLessEqual(len(tri),2*9*(2*turns+1)+(52 if r>.068 else 0))
                    f=Fabric('Lodge4',1,profile=profile)
                    reedrooms.lash(f,0,0,0,r,turns,axis)
                    self.assertFalse(f.faces)

    def test_lintel_mount(self):
        for lod in (0,1):
            f=Fabric('Outshut2',lod,profile='game')
            reedrooms.entry(f,2.917,-.168)
            field=np.concatenate([p for p,q,s in f.faces['madder']])
            self.assertGreater(field[:,1].min(),.19)
            self.assertGreater(field[:,2].min(),2.35)
            self.assertLess(field[:,2].max(),2.65)
            # The fascia takes a bearing at both the head and the cloth.
            faces=[p for p,q,s in f.faces['drift'] if p[:,2].min()>2.34 and p[:,2].max()<2.67
                   and np.ptp(p[:,2])>.15 and abs(p[:,0].mean())<.69]
            self.assertTrue(any(p[:,1].max()<.049 for p in faces))
            self.assertTrue(any(p[:,1].min()>.194 for p in faces))

    def test_hood_motifs(self):
        for kind,w,d,z in (('tray',1.06,1.12,.35),('fireback',1.392,1.161,.229)):
            f=Fabric('Lodge3',profile='game')
            reedrooms.hearth(f,kind,w,d,z,{'span':[5.084,4.138,1.93]})
            # Each rhomb is two rings of thread, eight pieces, all in one plane 7 mm off one physical trapezoid.
            lo=1.668 if kind=='fireback' else 2.169
            lower=[p for p,q,s in f.faces['umber'] if abs(p[:,2].min()-lo)<1.e-6 and abs(p[:,2].max()-(lo+.212))<1.e-6]
            self.assertEqual(len(lower),12)
            thread=[p for p,q,s in f.faces['straw']]
            self.assertEqual(len(thread),12*8)
            for k,field in enumerate(lower):
                norm=np.cross(field[1]-field[0],field[2]-field[1])
                for piece in thread[8*k:8*k+8]:np.testing.assert_allclose((piece-field[0])@(norm/np.linalg.norm(norm)),.001+reedrooms.PROUD,atol=1.e-7)

if __name__=='__main__':
    unittest.main()
