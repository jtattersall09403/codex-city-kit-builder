"""Keep near sheaves distinct, closed and irregular without reopening the roof."""
from collections import Counter
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core', 'kits/materials', 'kits/blackwood', 'cities/gideon'):
    sys.path.append(str(ROOT / folder))

from fabric import Fabric
import hamlet
import marshboats
import reedcourt
import reed_stock


@patch.dict(os.environ, {'MASTER': '', 'KEEP_BURIED': '0', 'SURFACE_DETAIL': 'assembly'})
class ReedBudget(unittest.TestCase):
    def test_sheaf(self):
        f = Fabric('Sheaf', 0, profile='game')
        state = f.r.getstate()
        reed_stock.sheaf(f, (0, 0, 0), (0, 0, 1), .134)
        self.assertEqual(f.r.getstate(), state)
        edges = Counter()
        for pts, _, _ in f.faces['rush']:
            for a, b in zip(pts, np.roll(pts, 1, axis=0)):
                edges[tuple(a), tuple(b)] += 1
        self.assertTrue(edges)
        for (a, b), n in edges.items():
            self.assertEqual(n, 1)
            self.assertEqual(edges[b, a], 1)
        cuts = [p[2] for p, _ in edges if p[2] < .1]
        self.assertGreater(np.ptp(cuts), .06)
        # Keep the exposed face broken into staggered fibres.
        self.assertGreaterEqual(len({v for v in cuts if v < -.02}), 3)
        self.assertGreater(len({p[2] for p, _ in edges if .2 < p[2] < .5}), 0)

    def test_bent_splint(self):
        f = Fabric('Toe', 0, profile='game')
        reed_stock.splint(f, 'rush', (0, 0, 0), (0, 0, .4), .029)
        points = np.unique(np.concatenate([v for v, _, _ in f.faces['rush']]), axis=0)
        elbow = points[(points[:, 2] > .08) & (points[:, 2] < .32)]
        self.assertGreaterEqual(len(elbow), 3)
        self.assertGreater(np.linalg.norm(elbow[:, :2].mean(axis=0)), .004)
        self.assertGreater(np.ptp(points[points[:, 2] < .08, 2]), .01)

    def pack(self, key, fn, budget):
        f = Fabric(key, 0, profile='game')
        fn(f)
        source = Fabric(key, 0, profile='source')
        fn(source)
        self.assertEqual(source.sockets, f.sockets)
        self.assertEqual(source.hulls, f.hulls)
        meta = json.loads((ROOT/'kits/materials/scales.json').read_text())
        g = f.pack(meta)
        self.assertLess(sum(len(v)//3 for v in g.values()), budget)
        for mat in ('cord', 'rush', 'straw'):
            self.assertIn(mat, g)
        return g

    def test_cabin(self):
        g = self.pack('ReedCabin', marshboats.reedcabin, 40000)
        self.assertLessEqual(sum((len(v)+59999)//60000 for v in g.values()), 9)
        data = np.concatenate([g[k][:, :3] for k in ('rush', 'straw')])
        scene = EmbreeScene()
        mesh = TriangleMesh(scene, data.reshape(-1, 3, 3))
        x, y = np.meshgrid(np.arange(-1.98, 1.99, .016), np.arange(-.62, 4.23, .016))
        p = np.stack([x, y, np.full(x.shape, 2.03)], axis=-1).reshape(-1, 3).astype('f')
        d = np.tile([0., 0., 1.], (len(p), 1)).astype('f')
        self.assertTrue((scene.run(p, d, output=1)['geomID'] >= 0).all())
        # Front skirt stays high across the load door even at its torn edges.
        x, y = np.meshgrid(np.arange(-.84, .845, .006), np.arange(-1.01, -.082, .006))
        p = np.stack([x, y, x*0], axis=-1).reshape(-1, 3).astype('f')
        hit = scene.run(p, d[:len(p)].copy(), output=1)
        self.assertGreater(hit['tfar'][hit['geomID'] >= 0].min(), 2.0)

    def test_gable(self):
        self.pack('ReedGable', hamlet.cover, 15500)

    def test_outshuts(self):
        for w, d, r, budget in [(4.45, 3.6, 1.41, 33500), (5.5, 4.24, 1.83, 39000), (7.62, 5.71, 2.571, 48000)]:
            lib = {}
            k = reedcourt.house(lambda *args: None, w, d, r, registry=lib)
            g = self.pack(k, lib[k], budget)
            self.assertLess(len(g['cord'])//3, 20000)


if __name__ == '__main__':
    unittest.main()
