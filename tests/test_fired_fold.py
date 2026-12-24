"""Protect the lipped roof bed and the covered ends under starter rolls."""
from pathlib import Path
import sys, unittest, os
from unittest.mock import patch
import numpy as np
for part in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
from fired_stock import fold,underlap
from uvpack import pack_uv
import returns

def pack(f):
    return f.pack({m:[1.] for m in f.faces})

class FoldTest(unittest.TestCase):
    @patch.dict(os.environ,{'KEEP_BURIED':'1'})
    def test_skew(self):
        for pf in ('source','game'):
            f=Fabric('Splayed',profile=pf)
            fold(f,[(0,0,0),(5.7,.1,.01),(5.71,.412,.188),(0,.32,.21)],starter=True)
            v=pack(f)['fired']
            self.assertGreater(pack_uv(v[:,6:].reshape(-1,3,2),'Splayed'),0.)
            xyz,i=np.unique(v[:,:3].astype(float),axis=0,return_inverse=True)
            tris=i.reshape(-1,3)
            edges=np.stack([tris,np.roll(tris,1,axis=1)],axis=2).reshape(-1,2)
            if pf=='game':
                # No underside: on a twisted course it folds the other way and comes up through the face.
                t=xyz[tris];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
                self.assertGreater(n[:,2].min(),-.5);self.assertLessEqual(len(tris),28);continue
            self.assertTrue((np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all())
            self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
            self.assertGreater(np.linalg.det(xyz[tris]-xyz.mean(0)).sum(),0.)

    def test_bedded(self):
        f=Fabric('Overlap',profile='game')
        underlap(f,.22,3.9,3,.047)
        v=pack(f)['smoked']
        self.assertGreater(pack_uv(v[:,6:].reshape(-1,3,2),'Overlap'),0.)
        self.assertEqual(len(v)//3,36)
        self.assertAlmostEqual(v[:,1].min(),.22,delta=.005)
        self.assertAlmostEqual(v[:,1].max(),3.9,delta=.005)
        with self.assertRaises(ValueError):underlap(f,.5,.5,0,.04)

    def test_same_seat(self):
        sections=np.array([(0.,0.),(0.,3.2),(2.53,.64),(2.53,3.84)])
        reference=None
        for pf,lod in [('game',0),('source',0),('game',1)]:
            f=Fabric('Splayed',lod,profile=pf)
            returns.saddle(f,sections,2,True)
            state=f.sockets,f.hulls
            if reference is None:reference=state
            self.assertEqual(state,reference)
            if not lod and pf=='game':
                mesh=pack(f)
                self.assertLess((len(mesh['smoked'])+len(mesh['fired']))//3,5400)
if __name__=='__main__':unittest.main()
