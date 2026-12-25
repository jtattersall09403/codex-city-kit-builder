"""Pack bank woodland against the same terrain replay and reserves as Thorn."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np
import shapely as sh
from shapely.geometry import shape
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
for folder in ('review','kits/core','kits/blackwood','kits/materials','kits/thornmarsh','cities/thorn'):
    sys.path.insert(0,str(ROOT/folder))

from terrain.grading import solve
from fabric import Fabric
import marsh_tree


def read(path):
    return json.loads((ROOT/path).read_text())


class MarshTree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read('tests/fixtures/thorn-compact.json')
        source=read('cities/thorn/terrain/source.json')
        cls.land=shape(read('cities/thorn/terrain/coast.json')['land'])
        cls.field=solve(cls.plan,source,cls.land)
        cls.lib,cls.rows={},[]
        marsh_tree.install(cls.lib,lambda *row:cls.rows.append(row),cls.plan,cls.land,cls.field)

    def test_dry_and_free(self):
        x,y,z=np.asarray([row[1:4] for row in self.rows]).T
        np.testing.assert_allclose(z,self.field(x,y),atol=1e-7)
        self.assertGreater(z.min(),self.field.report['waterLocal_m'])
        self.assertGreater((y>-31).sum(),140)
        self.assertGreater((y<-120).sum(),55)
        self.assertFalse(cKDTree(np.c_[x,y]).query_pairs(4.29))
        crowns=sh.buffer(sh.points(x,y),marsh_tree.RADIUS)
        self.assertTrue(sh.covers(self.land,crowns).all())
        self.assertTrue(sh.disjoint(crowns,self.field.required).all())
        self.assertTrue(sh.disjoint(crowns,self.field.protected).all())
        self.assertTrue(sh.disjoint(crowns,sh.Polygon(self.plan['curtain'])).all())
        self.assertTrue(sh.disjoint(crowns,sh.Point(*self.plan['hist']).buffer(14)).all())

    def test_packed_extents_and_cost(self):
        self.assertEqual(len(self.lib),len(marsh_tree.STOCK))
        meta=read('kits/materials/scales.json')
        for cut,budget in enumerate((330000,110000)):
            counts={}
            for key,make in self.lib.items():
                f=Fabric(key,cut,profile='game')
                make(f)
                verts=np.concatenate(list(f.pack(meta).values()))[:,:3]
                self.assertTrue(np.isfinite(verts).all())
                self.assertLess(np.linalg.norm(verts[:,:2],axis=1).max(),marsh_tree.RADIUS)
                self.assertLess(verts[:,2].min(),-.55)
                self.assertGreater(verts[:,2].max(),4.9)
                self.assertTrue(f.hulls)
                counts[key]=len(verts)//3
            self.assertLess(sum(counts[row[0]] for row in self.rows),budget)


if __name__=='__main__':
    unittest.main()
