"""Attachment and switch budgets for the Thorn returned reed eaves."""
import json
from pathlib import Path
from random import Random
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh'):
    sys.path.insert(0,str(ROOT/folder))

from fabric import Fabric
import house
from thatching import _straight, _bundle


def point(x,y,z):
    return x,y,z


class Reeds(unittest.TestCase):
    def test_far_roots(self):
        for width in (2.7,3.2,3.704):
            f = Fabric('Test',1,profile='game')
            _straight(f,point,width,0,3,6,Random(3),outshut=True,returned=True)
            faces = [np.asarray(p) for p,_,_ in f.faces['rush']]
            ends = [p for p in faces if len(p)==3]
            toes = [p[:2] for p in faces if len(p)==4 and
                    np.all(p[:2,2]<0) and np.all(p[:2,1]>=3)]
            self.assertEqual(len(toes),round(width/.281))
            self.assertEqual(len(ends),6*len(toes))
            for j,(a,b) in enumerate(toes):
                group = ends[6*j:6*j+6]
                last = a
                for front,back in zip(group[::2],group[1::2]):
                    np.testing.assert_allclose(front[[0,2,1]],back)
                    np.testing.assert_allclose(front[0],last)
                    last = front[2]
                    along = (last-a)@(b-a)/((b-a)@(b-a))
                    self.assertTrue(0 < along <= 1.000001)
                    np.testing.assert_allclose(last,a+(b-a)*along,atol=1e-7)
                    self.assertLess(front[1,2],min(a[2],b[2]))
                np.testing.assert_allclose(last,b)

    def test_paired_cheeks(self):
        for edge in (True,False):
            for returned in (True,False):
                f = Fabric('Test',0,profile='game')
                _bundle(f,point,0,.25,1,0,.07,.17,1,Random(5),edge=edge,returned=returned)
                sides = [np.asarray(p) for p,_,_ in f.faces['rush'] if len(p)==3]
                self.assertEqual(len(sides),4 if returned else 2)
                if returned:
                    for a,b in zip(sides[::2],sides[1::2]):
                        np.testing.assert_array_equal(a[[0,2,1]],b)

    def test_switch(self):
        scales = json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        for depth,end,near,far in [(2,True,15528,1180),(2,False,12258,812),
                                   (3,True,17931,1244),(3,False,14367,876)]:
            sections = []
            for lod,limit in enumerate((near,far)):
                f = Fabric('TmSheaf'+str(depth)+('Stop' if end else 'Run'),lod,profile='game')
                house._roof(f,depth,True,end)
                mesh = f.pack(scales)
                self.assertLessEqual(sum(map(len,mesh.values()))//3,limit)
                sections.append((f.sockets,f.hulls))
            self.assertEqual(*sections)
