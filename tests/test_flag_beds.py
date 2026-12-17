"""Broad walkable flags. Test chart joins, rim, bearing and game closure."""
import sys, unittest
from pathlib import Path
from collections import defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for d in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/d))
from fabric import Fabric

def make(exposed=True,*,size=(9.58,9.61),level=0,profile='game',origin=(0,0,0,0)):
    f=Fabric('Pavement',level,profile=profile)
    with f.at(*origin):
        f.box('flags',0,0,-.109,*size,.219,.0061,True,exposed=exposed)
    return f

class WalkingBed(unittest.TestCase):
    def test_contacts_and_phase(self):
        for size,origin in [((9.58,9.61),(0.,0.,0.,0.)),((35.197,9.597),(-1.65,8.3,4.08,1.43)),
                           ((9.39,25.41),(1.,2.,3.,-2.33)),((2.51,2.65),(0,0,0,0))]:
            with self.subTest(size=size):
                f=make(size=size,origin=origin)
                control=make(False,size=size,origin=origin)
                self.assertEqual(f.hulls,control.hulls)
                def points(g):
                    return set(map(tuple,np.concatenate([p for p,q,s in g.faces['flags']])))
                self.assertTrue(points(control)<=points(f))
                charts=defaultdict(set)
                for p,q,s in f.faces['flags']:
                    if len(p)!=3 or q[:,2].any() or p[:,2].min()-origin[2]<-.01:continue
                    local=(p-np.asarray(origin[:3]))@np.array(f.hulls[0][6:]).reshape(3,3)
                    np.testing.assert_allclose(local[:,1],q[:,1],atol=1e-9)
                    for v,t in zip(p,q):charts[tuple(v)].add(tuple(t[:2]))
                pairs=[tuple(opts) for opts in charts.values() if len(opts)>1]
                self.assertGreater(len(pairs),0)
                for (u,v),(x,y) in pairs:
                    self.assertAlmostEqual(v*3.5,round(v*3.5))
                    self.assertAlmostEqual(y,v)
                    self.assertLessEqual(abs(u-x),.800001)
                if min(size)>8:self.assertTrue(any(abs(abs(a[0]-b[0])-.4)<1e-7 for a,b in pairs))
                data=f.pack({'flags':[2.]},detail='master')['flags']
                self.assertTrue(np.isfinite(data).all())
                xyz,ids=np.unique(data[:,:3],axis=0,return_inverse=True)
                ids=ids.reshape(-1,3)
                edges=np.stack((ids,np.roll(ids,1,axis=1)),axis=2).reshape(-1,2)
                _,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
                self.assertTrue((counts==2).all())
                self.assertEqual(set(map(tuple,edges)),set(map(tuple,edges[:,::-1])))
                self.assertLess(len(ids),2000)
                self.assertLess(xyz[:,2].max()-origin[2],.008)
    def test_inlay_support(self):
        f=Fabric('Inlay',profile='game')
        f.box('flags',0,0,-.121,9.393,4.613,.249,hit=True,exposed=True,max_recess=.003)
        deck=f.pack({'flags':[2.]},detail='master')['flags'].reshape(-1,3,8)
        walking=deck[deck[:,:,5].min(axis=1)>.94]
        self.assertGreater(len(walking),100)
        self.assertGreater(walking[:,:,2].min(),0)
        self.assertLess(walking[:,:,2].min(),.001)
    def test_unaffected(self):
        for args in [dict(level=1),dict(profile='source'),dict(size=(2.415,3.14))]:
            a,b=[make(exposed,**args) for exposed in [True,False]]
            self.assertEqual(a.hulls,b.hulls)
            for p,q in zip(a.faces['flags'],b.faces['flags'],strict=True):
                for x,y in zip(p,q):np.testing.assert_array_equal(x,y)
if __name__=='__main__':unittest.main()
