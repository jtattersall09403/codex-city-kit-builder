"""Dry, reproducibly rooted opaque silhouettes for the two Thorn meshes."""
import json
from pathlib import Path
import sys
from unittest import TestCase, main

import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core', 'kits/materials', 'kits/thornmarsh', 'cities/thorn'):
    sys.path.insert(0, str(ROOT/folder))

from fabric import Fabric
import reedbank
from terrain.grading import solve


class TestReedBank(TestCase):
    @classmethod
    def setUpClass(cls):
        base = ROOT/'cities/thorn'
        cls.plan = json.loads((ROOT/'tests/fixtures/thorn-compact.json').read_text())
        cls.land = sh.geometry.shape(json.loads((base/'terrain/coast.json').read_text())['land'])
        cls.field = solve(cls.plan, json.loads((base/'terrain/source.json').read_text()), cls.land)
        cls.lib, cls.scene = cls.make()

    @classmethod
    def make(cls):
        lib, scene = {}, []
        reedbank.install(lib, lambda *row: scene.append(row), cls.plan, cls.land, cls.field)
        return lib, scene

    def test_dry_roots_at_grade(self):
        again, scene = self.make()
        self.assertEqual(self.scene, scene)
        self.assertLess(len(scene), 96)
        roots = []
        for key, x, y, z, a, _ in scene:
            self.assertEqual(self.lib[key].keywords, again[key].keywords)
            self.assertEqual(a, 0)
            roots.extend((x+dx, y+dy, z+dz) for dx, dy, dz, *_ in again[key].keywords['roots'])
        x, y, z = np.array(roots).T
        np.testing.assert_allclose(z, self.field(x, y), atol=1e-9)
        self.assertGreater(z.min(), self.field.report['waterLocal_m'])
        self.assertGreater((y > 0).sum(), 150)
        self.assertGreater((y < -130).sum(), 500)
        self.assertGreater((sh.distance(sh.points(x, y), self.land.boundary) < 12).sum(), 600)

    def test_mesh_envelopes_and_cost(self):
        keep = sh.union_all([self.field.required, self.field.protected,
                             sh.Polygon(self.plan['curtain']), sh.box(-13, -81, 42, -71),
                             sh.box(-174, -46, -158, -7)])
        free = self.land.difference(keep)
        sh.prepare(free)
        for lod, budget in [(0, 120000), (1, 25000)]:
            total = 0
            for key, x, y, z, *_ in self.scene:
                f = Fabric(key, lod, profile='game')
                self.lib[key](f)
                self.assertFalse(f.hulls)
                self.assertFalse(set(f.faces)-{'leaf', 'rush', 'moss', 'straw', 'basalt', 'splash'})
                pieces = [p for faces in f.faces.values() for p, *_ in faces]
                vertices = np.vstack(pieces)
                self.assertTrue(np.isfinite(vertices).all())
                self.assertTrue(sh.contains_xy(free, x+vertices[:, 0], y+vertices[:, 1]).all())
                total += len(vertices) - 2*len(pieces)
            self.assertGreater(total, 0)
            self.assertLess(total, budget)


if __name__ == '__main__':
    main()
