"""UV continuity and closure of the broken circular stone stock."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
from fracture import drum


class Fracture(unittest.TestCase):
    def test_shaft_and_split(self):
        for level in (0,1):
            for r,h,phase in ((.41,.666,0.),(.24,.4,.27),(.41,.22,2.88)):
                with self.subTest(level=level,r=r,h=h):
                    f=Fabric('SplitDrum',level)
                    drum(f,'ivory','patina',.1,r,.1+h,r*.89,phase=phase)
                    mesh=f.pack({'ivory':[2],'patina':[2]},detail='assembly')
                    v=np.vstack(list(mesh.values()))
                    self.assertTrue(np.isfinite(v).all())
                    self.assertGreater(v[:,2].min(),.09)
                    points,ids=np.unique(v[:,:3],axis=0,return_inverse=True)
                    ids=ids.reshape(-1,3)
                    edges=np.stack((ids,np.roll(ids,-1,axis=1)),axis=2).reshape(-1,2)
                    _,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
                    self.assertTrue((count==2).all())
                    for material,t in mesh.items():
                        if material=='ivory':
                            # Exclude the back cap and its perimeter.
                            t=t[t[:,2]>.11]
                        _,idx,c=np.unique(t[:,:3],axis=0,return_inverse=True,return_counts=True)
                        uv=t[idx.ravel().argsort(),6:8]
                        first=np.cumsum([0,*c[:-1]])
                        spread=np.maximum.reduceat(uv,first)-np.minimum.reduceat(uv,first)
                        split=(spread.max(axis=1)>.00001).sum()
                        if material=='patina':
                            self.assertEqual(split,0)
                        else:
                            # At most one cut along the back, never one per facet.
                            self.assertLess(split,.08*len(c))
                            self.assertGreater(np.ptp(uv[:,0])*2,5*r)

if __name__=='__main__':
    unittest.main()
