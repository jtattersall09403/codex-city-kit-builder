"""Selective game sampling on the long worked arrises of field flags."""
from pathlib import Path
import sys,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood'):
    sys.path.append(str(ROOT/folder))
import footway
from fabric import Fabric

def build(profile,lod,field):
    f=Fabric('Field',lod,profile=profile)
    for w,d,h in ((1.078,.736,.167),(.528,.548,.058),(.234,.68,.063)):
        with f.at(w,d,h,.35):
            footway.flag(f,'patina',w,d,depth=h,track=.66,field=field)
    return f.r.getstate(),f.faces['patina']

class FieldFlags(unittest.TestCase):
    def test_stations(self):
        for profile in ('source','game'):
            for lod in (0,1):
                s,old=build(profile,lod,False)
                t,cut=build(profile,lod,True)
                self.assertEqual(s,t)
                self.assertEqual({p[2] for p in old},{p[2] for p in cut})
                xyz=lambda faces:np.vstack([q[0] for q in faces])
                if profile!='game' or lod:
                    np.testing.assert_array_equal(xyz(old),xyz(cut))
                    continue
                # Every game flag keeps its corners and one lost chip, and nothing a normal map can say.
                self.assertLess(len(cut),20*3);self.assertLess(len(old),20*3)
                self.assertTrue(set(map(tuple,xyz(cut)))<=set(map(tuple,xyz(old))))
                # All upper triangles have an explicit XY chart including
                # the centre dip. No collapsed projected triangles.
                for p,uv,_ in cut:
                    if len(p)==3:
                        self.assertGreater(abs(np.linalg.det((uv[1:]-uv[0])[:,:2])),1e-8)
