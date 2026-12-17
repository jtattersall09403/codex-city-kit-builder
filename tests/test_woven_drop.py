"""Check both sides of the pointed cloth in the same precision as Skyrim."""
from collections import defaultdict
from pathlib import Path
import sys
import unittest
import numpy as np

root = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se'):
    sys.path.insert(0,str(root/folder))
from fabric import Fabric
from fibre_stock import woven_drop
from rings import pennon
from uvpack import pack_uv


class WovenDrop(unittest.TestCase):
    def test_stations(self):
        for n, bands in [(0,[(0,'oak')]),(1,[]),(2,[(0,'oak'),(.7,'oak'),(.3,'oak')])]:
            with self.assertRaises(ValueError):
                woven_drop(None,None,n,0,bands=bands,steps=())

    def test_cutout_front_and_lining(self):
        for level in (0,1):
            f=Fabric('RimBanner',level,profile='game')
            pennon(f)
            mesh=f.pack({'madder':[1.0],'bronze':[1.0]})
            self.assertFalse(f.hulls)
            self.assertLessEqual(sum(len(v)//3 for v in mesh.values()),(1100,384)[level])
            tri=mesh['madder'].reshape(-1,3,8)
            uv=tri[:,:,6:].copy()
            uv[:,:,1]=1-uv[:,:,1]
            pack_uv(uv,'madder')
            uv=uv.astype('f2').astype(float)
            v=tri[:,:,:3]
            normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            normal/=np.linalg.norm(normal,axis=1)[:,None]
            for side in (1,-1):
                edges=defaultdict(list)
                for i in np.flatnonzero(side*normal[:,1]>.78):
                    for j in range(3):
                        a,b=sorted([j,(j+1)%3],key=lambda j:tuple(v[i,j]))
                        edges[tuple(v[i,[a,b]].ravel())].append((i,a,b))
                seams=0
                for entries in edges.values():
                    if len(entries)!=2:
                        continue
                    (i,a,b),(j,c,d)=entries
                    if normal[i]@normal[j]<.65:
                        continue
                    delta=uv[i,[a,b]]-uv[j,[c,d]]
                    self.assertLessEqual(np.linalg.norm(delta-np.round(delta),axis=1).max()*2048,1)
                    np.testing.assert_allclose(tri[i,[a,b],3:6],tri[j,[c,d],3:6],atol=.0001)
                    seams+=1
                self.assertGreaterEqual(seams,100)
