"""Rolled caps stay on a splayed service roof at both eave heights. No site data."""
import sys,unittest
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood'):
    sys.path.append(str(ROOT/folder))
import backing
from fabric import Fabric

class ServiceRoof(unittest.TestCase):
    def test_rolls_end_at_the_backing(self):
        # Deep left, deep right and a low short span. None is a Gideon roof.
        for W,left,right,pitch,low in [(4.1,7.9,5.2,.61,False),(6.3,3.1,8.4,.36,False),(2.6,2.4,3.3,.41,True)]:
            f=Fabric('LeanToTrial');backing.shed(f,W,left,right,pitch,low)
            H=2.627 if low else 3.736
            for m in ('fired','smoked'):
                p=np.concatenate([q[0] for q in f.faces[m]])
                end=left+(right-left)*np.clip(p[:,0],0,W)/W
                self.assertLess(float((p[:,1]-end).max()),.09,(W,left,right,m))
                self.assertLess(float((p[:,2]-H-pitch*(end-.5)).max()),.2,(W,left,right,m))
            # Every roll still reaches the high abutment.
            p=np.concatenate([q[0] for q in f.faces['fired']])
            self.assertGreater(float(p[:,1].max()),max(left,right)-.5)

if __name__=='__main__':unittest.main()
