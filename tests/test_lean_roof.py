"""Maintain the eave silhouette while cutting covered laps in the game profile."""
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import patch
import numpy as np
for kit in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/kit))
from fabric import Fabric
from uvpack import pack_uv
import roofing


@patch.dict(os.environ, KEEP_BURIED='1')
class LeanRoof(unittest.TestCase):
    def build(self,seed,mode,r,starter,crest):
        f=Fabric(seed,profile=mode)
        roofing._roll(f,0,0,.39,0,r,'fired',starter=starter,crest=crest)
        return f

    def test_station_limits(self):
        for r,starter,crest,budget in [(.081,True,False,122),(.184,False,True,82),(.081,False,False,22)]:
            for seed in ('ClippedRidge','NarrowCut','Pagoda','Roof','Eave','Mudflat'):
                with self.subTest(seed=seed,r=r,starter=starter):
                    f=self.build(seed,'game',r,starter,crest)
                    source=self.build(seed,'source',r,starter,crest)
                    self.assertEqual(f.r.getstate(),source.r.getstate())
                    if starter:
                        # Retain the 18 outer chords and six hidden chords.
                        xz=np.unique(np.concatenate([p for p,_,_ in f.faces['fired']]),axis=0)
                        self.assertIn((xz[:,1]<.08).sum(),(48,49))
                        self.assertEqual((xz[:,1]>.35).sum(),14)
                    for p,_,_ in f.faces['fired']:
                        if np.max(p[:,1])<.08:
                            # Reach the preceding course without a reversed mouth.
                            self.assertLess(np.cross(p[1:-1]-p[0],p[2:]-p[0])[:,1].max(),0)
                    a=f.pack({'fired':[.95]})['fired'].reshape(-1,3,8)
                    self.assertLessEqual(len(a),budget)
                    uv=a[:,:,6:].copy()
                    uv[:,:,1]=1-uv[:,:,1]
                    self.assertGreater(pack_uv(uv,seed),1.e-8)
                    if starter or crest:
                        _,ids=np.unique(a[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
                        tri=ids.reshape(-1,3)
                        pairs=np.stack([tri,np.roll(tri,-1,axis=1)],axis=-1).reshape(-1,2)
                        self.assertEqual(len(np.unique(pairs,axis=0)),len(pairs))
                        self.assertEqual(set(map(tuple,pairs)),set(map(tuple,pairs[:,::-1])))


if __name__=='__main__':unittest.main()
