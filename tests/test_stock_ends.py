"""Small transparent relief tests for cloth and mortar-joint growth."""
from collections import Counter
from pathlib import Path
from random import Random
import sys
import unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.insert(0,str(ROOT/folder))

from fabric import Fabric
import reedrooms
import twyllbek

class Returns(unittest.TestCase):
    def test_woven_backing(self):
        for trim in ('madder','straw'):
            for lod in (0,1):
                f=Fabric('Woven',lod,profile='game')
                # The fabric is independent of the supporting rod, tassels and dye.
                with patch.object(reedrooms,'stick'),patch.object(reedrooms,'lash'),patch.object(reedrooms,'rhomb'),patch.object(f,'turn'):
                    reedrooms.banner(f,.13,.16,3.53,.497,1.416,trim)
                face='madder' if trim=='madder' else 'lozenge'
                self.assertEqual(set(f.faces),{'straw',face})
                self.assertEqual(len(f.faces[face]),2 if lod else 8)
                edges=Counter()
                volume=0.
                for polygons in f.faces.values():
                    for v,_,_ in polygons:
                        for a,b in zip(v,np.roll(v,1,axis=0)):
                            edges[tuple(a),tuple(b)]+=1
                        for i in range(2,len(v)):
                            volume+=np.dot(v[0],np.cross(v[i-1],v[i]))/6
                self.assertTrue(all(c==1 and edges[b,a]==1 for (a,b),c in edges.items()))
                self.assertGreater(volume,0.)
                for v,_,_ in f.faces[face]:
                    self.assertGreater(np.cross(v[1]-v[0],v[2]-v[0])[1],0.)

    def test_root_fans(self):
        for seed in range(32):
            f=Fabric('Root',profile='game')
            rng=Random(seed)
            twyllbek.seam(f,0,0,0,.284,.04,rng,seat=.034)
            fans=[v for v,q,shift in f.faces['leaf'] if len(v)==5]
            self.assertEqual(len(fans),2)
            for sign,p in zip((-1,1),fans):
                # A genuine outward fan, without reversed wedges on the narrow ends.
                self.assertGreater(np.ptp(p[p[:,2]<0,1]),.064)
                for a,b in zip(p[1:],p[2:]):
                    self.assertGreater(sign*np.cross(a-p[0],b-p[0])[0],0.)
            far=Fabric('Root',1,profile='game')
            twyllbek.seam(far,0,0,0,.284,.04,rng,seat=.034)
            self.assertFalse(far.faces)
