"""A carved socket must retain its device at distance."""
from pathlib import Path
import sys
import unittest
import numpy as np
here=Path(__file__).resolve().parent
for name in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    folder=here.parent/name
    if folder.exists():
        sys.path.insert(0,str(folder))
from fabric import Fabric
import votive


def far(design):
    f=Fabric('Tablet',1,profile='game')
    votive.mount(f,design,'freestone',base=.276,depth=.00122,ground='basalt',metric=True)
    return f


class DistantTablet(unittest.TestCase):
    def test_silhouette(self):
        f=far(votive.watch)
        self.assertFalse(f.hulls)
        count=sum(len(p)-2 for faces in f.faces.values() for p,_,_ in faces)
        self.assertLessEqual(count,1500)
        d=votive.watch()
        correct=total=0.
        for mat in ('freestone','basalt'):
            xyz=np.stack([p for p,_,_ in f.faces[mat] if len(p)==3])
            edges=xyz[:,1:]-xyz[:,:1]
            area=np.cross(edges[:,0],edges[:,1])[:,1]
            self.assertTrue(np.all(area>0))
            # Area-weighted comparison of the emblem against its authored field.
            for weights in ((.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
                x,_,z=(xyz*np.array(weights)[None,:,None]).sum(1).T
                X,Y=np.rint((np.array([-x,z-1.51])*1000-d.axis[0])/4).astype(int)
                inner=d.r[Y,X]<448
                hit=(d.h[Y,X]>11.4)==(mat=='freestone')
                correct+=area[inner&hit].sum()
                total+=area[inner].sum()
        self.assertGreater(correct/total,.94)
        self.assertAlmostEqual(total/6,np.pi*.448**2,delta=.04)

    def test_blank_does_not_acquire_a_badge(self):
        f=far(votive.Tablet)
        self.assertFalse(f.faces.get('freestone'))
        self.assertTrue(f.faces.get('basalt'))


if __name__=='__main__': unittest.main()
