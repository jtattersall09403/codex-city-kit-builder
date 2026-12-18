"""Inner-trimmed pilaster base at one named curtain joint. No Gideon data."""
import sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for p in ('kits/core','kits/materials','kits/blackwood'):sys.path.insert(0,str(ROOT/p))
from fabric import Fabric
import base_stock

def points(f,lo=-.1,hi=.75):
    p=np.concatenate([np.asarray(q,float) for rows in f.faces.values() for q,*_ in rows])
    return p[(p[:,2]>lo)&(p[:,2]<hi)]

class CurtainTrim(unittest.TestCase):
    def build(self,key):
        f=Fabric(key,0);base_stock.lib[key](f);base_stock.fit_defences(key,f);return f
    def test_one_end_cut_back_to_the_pier(self):
        plain=self.build('Curtain')
        for key,end in (('CurtainTrimR',1),('CurtainTrimL',-1)):
            f=self.build(key)
            p=points(f);q=points(plain)
            at=lambda r,s:r[(s*r[:,0]>2.2)&(s*r[:,0]<3.21)]
            # The trimmed end stops at the pier face on the inner side, the outer face is unchanged.
            self.assertLessEqual(at(p,end)[:,1].max(),1.11+1e-6)
            self.assertAlmostEqual(at(q,end)[:,1].max(),1.30,2)
            self.assertAlmostEqual(at(p,end)[:,1].min(),at(q,end)[:,1].min(),6)
            # The stepped return sets the top of each cut course back to the 1.05 collision face.
            tops=at(p,end);self.assertTrue((tops[tops[:,1]>1.051][:,2]<.72).all())
            # The other end and the collision are untouched.
            self.assertAlmostEqual(at(p,-end)[:,1].max(),1.30,2)
            self.assertEqual(f.hulls,plain.hulls)
            self.assertEqual(f.sockets,plain.sockets)

if __name__=='__main__':unittest.main()
