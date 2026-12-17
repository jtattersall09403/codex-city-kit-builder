"""Game ledges must close at their wet ends and keep the hit box."""
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for package in ('kits/core','kits/materials','kits/blackwood'):
    sys.path.insert(0,str(ROOT/package))
from fabric import Fabric


class ProjectingCap(unittest.TestCase):
    def test_tangent_drips(self):
        for width,depth in ((1.78,.40),(.40,1.78)):
            with self.subTest(length=width):
                def cap(profile):
                    f=Fabric('Grille',profile=profile)
                    f.box('ivory',0,-.057,2.646,width,depth,.082,.009,
                          True,drip=True,exposed=True)
                    return f
                form=cap('game')
                master=cap('source')
                self.assertEqual(form.hulls,master.hulls)
                self.assertEqual(form.r.getstate(),master.r.getstate())
                v=form.pack({'ivory':[2.]})['ivory']
                self.assertTrue(np.isfinite(v).all())
                p=v[:,:3].reshape(-1,3,3).astype(float)
                self.assertLessEqual(len(p),800)
                front=p[:,:,1]+.057 if width>depth else -p[:,:,0]
                nose=np.max(front,axis=1)<-.16
                self.assertGreater(nose.sum(),150)
                span=np.linalg.norm(p[nose]-np.roll(p[nose],1,axis=1),axis=2)
                self.assertLess(np.percentile(span.max(1),95),.102)
                d=np.diff(v[:,6:].reshape(-1,3,2)[nose],axis=1)
                scale=np.linalg.svd(np.linalg.solve(d,np.diff(p[nose],axis=1)),
                                    compute_uv=False)
                self.assertLess(np.percentile(scale[:,0]/scale[:,1],95),1.55)
                _,k=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
                k=k.reshape(-1,3)
                a,b=k.ravel(),np.roll(k,1,axis=1).ravel()
                stride=k.max()+1
                np.testing.assert_array_equal(np.sort(a*stride+b),np.sort(b*stride+a))
                self.assertEqual(len(a),len(np.unique(a*stride+b)))


if __name__=='__main__':
    unittest.main()
