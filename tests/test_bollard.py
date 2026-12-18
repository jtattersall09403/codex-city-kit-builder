"""Closed timber stop, pitched end-grain and clear landing for turns of rope."""
import sys
from pathlib import Path
from collections import Counter
from unittest import TestCase
import numpy as np
for rel in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/rel))
from fabric import Fabric
from uvpack import pack_uv
from worked import mooring_post


class Bollard(TestCase):
    def test_turning(self):
        for profile in ('game','source'):
            for level in (0,1):
                with self.subTest(profile=profile,level=level):
                    f=Fabric('Bollard',level,profile=profile)
                    mooring_post(f,'drift',0,0,0)
                    out=f.pack({'drift':[1.93],'endgrain':[.368]})
                    for v in out.values():
                        self.assertGreater(pack_uv(v[:,6:].reshape(-1,3,2).copy(),'Bollard'),0.)
                    v=np.vstack(list(out.values()))[:,:3]
                    _,ids=np.unique(v,axis=0,return_inverse=True)
                    t=ids.reshape(-1,3)
                    edges=Counter(zip(t.ravel(),t[:,[1,2,0]].ravel()))
                    self.assertTrue(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()))
                    p=v.reshape(-1,3,3)
                    normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                    self.assertGreater(np.sum(p[:,0]*normals)/6,.015)
                    if profile=='game':
                        self.assertLessEqual(len(t),48 if level else 224)
                    if level:continue
                    cap=out['endgrain'][:,:3]
                    cap=cap[cap[:,2]>.45]
                    r=np.linalg.norm(cap[:,:2],axis=1)
                    self.assertGreater(cap[r<.01,2].min()-cap[r>.10,2].max(),.005)
                    self.assertGreater(r.max(),.115)
                    self.assertTrue((normals[p[:,:,2].min(1)>.49,2]>0.).all())
                    neck=v[(v[:,2]>.39)&(v[:,2]<.42)]
                    self.assertLess(np.linalg.norm(neck[:,:2],axis=1).max(),.108)

    def test_require_timber_and_a_stop(self):
        f=Fabric('Bollard',profile='game')
        with self.assertRaises(ValueError):
            mooring_post(f,'iron',0,0,0)
        with self.assertRaises(ValueError):
            mooring_post(f,'oak',0,0,0,head=.10)
