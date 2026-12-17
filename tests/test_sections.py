"""Checks repeated joint geometry before same-piece burial.

Run from Gideon with PYTHONPATH=src python /path/to/test_sections.py.
In a split repository run with python -m unittest discover -s tests -p test_sections.py.
"""
from pathlib import Path
import json
import os
import sys
import unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'kits').is_dir():
    for part in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
        sys.path.insert(0,str(ROOT/part))
    META=json.loads((ROOT/'kits/materials/scales.json').read_text())
else:
    META=json.loads(Path('materials/index.json').read_text())

from fabric import Fabric
import homestead
import undercroft


def indexed(v):
    # Mirror grain.cpp including midpoint rounding away from zero.
    pos=v[:,:3].astype('d')*100000
    q=(np.sign(pos)*np.floor(np.abs(pos)+.5)).astype('i')
    return np.unique(q,axis=0,return_inverse=True)[1].reshape(-1,3)


class Masonry(Fabric):
    # Isolate exactly the two carriers checked here while preserving all
    # random draws, transforms, sockets and physical seating decisions.
    def face(self,m,*args,**kwargs):
        if m in ('brick','damp'):
            super().face(m,*args,**kwargs)


class Sections(unittest.TestCase):
    @patch.dict(os.environ,KEEP_BURIED='1')
    def test_quadrant(self):
        for key,x,y,z,angle,rank in [('Home21',1.6,-3.109,3.4,0,0),
                                      ('Alternate',-4.8,-1.509,0,np.pi/2,1)]:
            with self.subTest(key=key):
                f=Fabric(key)
                with f.at(x,y,z,angle):
                    homestead.knee(f,rank)
                v=f.pack(META,seal=True)['oak']
                self.assertTrue(np.isfinite(v).all())
                t=indexed(v)
                self.assertFalse((t==t[:,[1,2,0]]).any())
                p=v[:,:3].reshape(-1,3,3)
                minimum=np.linalg.norm(p-p[:,[1,2,0]],axis=2).min()
                self.assertGreater(minimum,.00002)

    @patch.dict(os.environ,KEEP_BURIED='1')
    def test_packed_vault_and_gallery(self):
        for r,w in ((6.48,11.3),(6.26,10.87)):
            plan=undercroft.PLAN
            params=dict(plan,bearing=dict(plan['bearing'],gallery=r,wall=w))
            for level in (0,1):
                f=Masonry('RuctionHall',level)
                undercroft.hall(f,params)
                mesh=f.pack(META)
                for k in ('brick','damp'):
                    with self.subTest(gallery=r,wall=w,level=level,material=k):
                        self.assertTrue(np.isfinite(mesh[k]).all())
                        t=indexed(mesh[k])
                        self.assertFalse((t==t[:,[1,2,0]]).any())
                        unique=np.unique(np.sort(t,axis=1),axis=0)
                        self.assertEqual(len(unique),len(t))
                        directed=np.stack([t,t[:,[1,2,0]]],axis=-1).reshape(-1,2)
                        edges=np.sort(directed,axis=1)
                        counts=np.unique(edges,axis=0,return_counts=True)[1]
                        self.assertTrue((counts==2).all())
                        self.assertEqual(len(directed),len(np.unique(directed,axis=0)))


if __name__=='__main__':
    unittest.main()
