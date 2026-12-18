"""Raw closed board solids, full and clipped hips and SSE half precision."""
from collections import Counter
from math import hypot
from unittest import TestCase
import os
from unittest.mock import patch
import numpy as np
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for path in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia','targets/skyrim-se'):
    sys.path.insert(0,str(root/path))
from fabric import Fabric
from loftboards import lining
from uvpack import pack_uv

class Lining(TestCase):
    def test_open_hips(self):
        for w,d,h,r in [(6.30,6.30,2.46,.13)]+[(n*3.2+1.16,4.637,1.403,n*3.2+1.16-4.637)for n in (2,3,4,5,6,7,12)]:
            with self.subTest(width=w):
                f=Fabric('HipCheck',profile='game')
                rand=f.r.getstate()
                for j in range(4):
                    width,run,tip=(d,(w-r)/2,0.) if j%2 else (w,d/2,r)
                    s=hypot(run,h)
                    with f.at(z=3,a=j*np.pi/2,axes=np.eye(3) if not j else np.diag([1,-1,-1])):
                        lining(f,width,s,tip,h,.142,j)
                self.assertEqual(f.r.getstate(),rand)
                self.assertFalse(f.hulls or f.sockets)
                self.assertEqual(set(f.faces),{'cedar','endgrain'})
                boards=len(f.faces['endgrain'])//2
                offset=0
                self.assertLessEqual(len(f.faces['cedar']),boards*12)
                for i in range(boards):
                    caps=f.faces['endgrain'][2*i:2*i+2]
                    sides=f.faces['cedar'][offset:offset+6]
                    if not np.array_equal(caps[1][0][0],sides[0][0][-1]):
                        sides.extend(f.faces['cedar'][offset+6:offset+12])
                    offset+=len(sides)
                    solid=sides+caps
                    edges=Counter((tuple(a),tuple(b))for face,_,_ in solid for a,b in zip(face,np.roll(face,-1,axis=0)))
                    self.assertEqual(len(edges),4*len(sides)+12)
                    self.assertTrue(all(a!=b and v==edges[b,a]==1 for (a,b),v in edges.items()))
                    mid=np.mean([p.mean(0) for p,_,_ in solid],0)
                    for p,_,_ in solid:
                        normal=np.cross(p[1:-1]-p[0],p[2:]-p[0])
                        self.assertTrue(np.all(normal@(p[0]-mid)>0))
                self.assertEqual(offset,len(f.faces['cedar']))
                with patch.dict(os.environ,KEEP_BURIED='1'):
                    packed=f.pack({'endgrain':[.41],'cedar':[1.07]})
                for key,v in packed.items():
                    uv=v.reshape(-1,3,8)[:,:,6:].copy()
                    uv[:,:,1]=1-uv[:,:,1]
                    self.assertGreater(pack_uv(uv,key),1.e-7)
                self.assertEqual(sum(len(v)for v in packed.values()),24*boards+6*offset)

    def test_far(self):
        f=Fabric('FarHip',1,profile='game')
        lining(f,6.3,4.,.13,2.46,.142,0)
        self.assertFalse(f.faces)
