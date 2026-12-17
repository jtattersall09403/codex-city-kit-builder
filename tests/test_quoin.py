"""Closed, metre-registered jamb stones under rotation and packed UVs."""
import sys
import os
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
for folder in ('kits/core','kits/blackwood','cities/gideon','kits/materials'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/folder))
from fabric import Fabric
from uvpack import pack_uv
from quoin import stone

class TestQuoin(unittest.TestCase):
    @patch.dict(os.environ,{'KEEP_BURIED':'1'})
    def test_sections(self):
        for key in ('ashlarlight','Grille','brickentry','ochrelightB'):
            for size in ((.193,.335,.474,.011),(.218,.263,3.285,.009)):
                with self.subTest(key=key,size=size):
                    f=Fabric(key,profile='game')
                    with f.at(.88,-1.15,.45,.631):
                        stone(f,'freestone',0,0,1.65,*size)
                    # Keep one opaque material and two draws on the random stream.
                    control=Fabric(key,profile='game')
                    control.box('freestone',0,0,1.65,*size)
                    self.assertEqual(f.r.getstate(),control.r.getstate())
                    self.assertEqual(set(f.faces),{'freestone'})
                    packed=f.pack({'freestone':[2.]})['freestone'].reshape(-1,3,8)
                    self.assertLessEqual(len(packed),128 if size[2]>1 else 60)
                    p=packed[:,:,:3].astype(float)
                    _,idx=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
                    idx=idx.reshape(-1,3)
                    edges=np.stack((idx,np.roll(idx,1,axis=1)),axis=2).reshape(-1,2)
                    a,b=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
                    self.assertTrue((b==2).all())
                    self.assertEqual(len(np.unique(edges,axis=0)),2*len(a))
                    diff=p[:,1:]-p[:,:1]
                    n=np.cross(diff[:,0],diff[:,1])
                    n/=np.linalg.norm(n,axis=1,keepdims=True)
                    self.assertGreater(float(np.min(np.sum(n[:,None]*packed[:,:,3:6],axis=2))),.60)
                    u=packed[:,:,6:].copy()
                    u[:,:,1]=1-u[:,:,1]
                    pack_uv(u,key)
                    uv=u.astype('f2').astype(float)*2
                    R=np.linalg.qr(diff.transpose(0,2,1),mode='r').transpose(0,2,1)
                    s=np.linalg.svd(np.linalg.solve(R,uv[:,1:]-uv[:,:1]),compute_uv=False)
                    self.assertGreater(float(s.min()),.65)
                    self.assertLess(float(s.max()),1/.65)

    def test_baseline(self):
        for lod,profile,material in ((1,'game','freestone'),(0,'source','freestone'),(0,'game','oak')):
            meshes=[]
            for draw in (Fabric.box,stone):
                f=Fabric('Frame',lod,profile=profile)
                draw(f,material,.673,.009,1.25,.193,.335,.474,.011)
                meshes.append(f.faces)
            for m in meshes[0]:
                self.assertEqual(len(meshes[0][m]),len(meshes[1][m]))
                for a,b in zip(meshes[0][m],meshes[1][m]):
                    for u,v in zip(a,b):
                        np.testing.assert_array_equal(u,v)
if __name__=='__main__':unittest.main()
