"""Reversible wall courses and fitted boarding without changes to occupied space."""
import sys, unittest
from collections import Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for d in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/d))
from fabric import Fabric

def mesh(m,size,options,angle=.0,profile='game',lod=0):
    f=Fabric('Field',lod,profile=profile)
    with f.at(1.781,1.29,-.424,angle):
        f.box(m,0,0,0,*size,hit=True,**options)
    return f

def closed(f,m):
    edges=Counter()
    for p,uv,shift in f.faces[m]:
        pts=[tuple(a) for a in np.round(p,7)]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            edges[a,b]+=1
    return all(a!=b and n==1 and edges[b,a]==1 for (a,b),n in edges.items())

CASES=[
 ('ashlar',(4.16,.419,6.804),dict(exposed='both')),
 ('ashlar',(2.83,.337,3.471),dict(exposed='both')),
 ('oak',(4.392,.139,3.133),dict(lining='screen')),
 ('cedar',(2.11,.183,2.206),dict(lining='screen')),
 ('oak',(16.041,9.641,.159),dict(lining=[(j+.5-15)*16/30 for j in range(2,30,5)])),
 ('oak',(6.441,3.241,.159),dict(lining=[-1.867,.8]))
]

class FittedPanels(unittest.TestCase):
    def test_contact(self):
        for m,size,options in CASES:
            for angle in (.0,-.631):
                f=mesh(m,size,options,angle)
                bare=mesh(m,size,{},angle)
                self.assertEqual(f.hulls,bare.hulls)
                self.assertEqual(f.r.getstate(),bare.r.getstate())
                self.assertTrue(closed(f,m))
                self.assertEqual(set(f.faces),{m})
                pos=np.vstack([p for p,uv,s in f.faces[m]])
                loc=(pos-np.array(f.hulls[0][:3]))@np.array(f.hulls[0][6:]).reshape(3,3)
                if m=='ashlar':
                    for sign in (-1,1):
                        a=loc[:,1]*sign-size[1]/2
                        self.assertTrue(np.count_nonzero((a<-.002)&(a>-.006))>40)
                else:
                    axis=1 if options['lining']=='screen' else 2
                    for sign in ((-1,1) if axis==1 else (-1,)):
                        depth=loc[:,axis]*sign-size[axis]/2
                        self.assertGreater(np.count_nonzero((depth<-.003)&(depth>-.006)),4)
                    self.assertLessEqual(np.max(np.abs(loc)-np.array(size)/2),.0013)
    def test_distant_and_source_unchanged(self):
        for m,size,opt in CASES:
            for level,profile in [(1,'game'),(0,'source')]:
                args=dict(lod=level,profile=profile)
                v=mesh(m,size,opt,**args)
                w=mesh(m,size,{},**args)
                self.assertEqual(v.hulls,w.hulls)
                self.assertEqual(set(v.faces),set(w.faces))
                for mat in v.faces:
                    for a,b in zip(v.faces[mat],w.faces[mat],strict=True):
                        self.assertTrue(all(np.array_equal(i,j) for i,j in zip(a,b)))
    def test_only_masonry(self):
        with self.assertRaises(ValueError):
            mesh('oak',(3.25,.21,.171),dict(exposed='both'))
    def test_require_support(self):
        for v in ('unknown',[],[.1,.1],[1.65],[float('nan')]):
            with self.assertRaises(ValueError):mesh('oak',(3.2,1.4,.176),dict(lining=v))

if __name__=='__main__':unittest.main()
