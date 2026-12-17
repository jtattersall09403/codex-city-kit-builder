"""Probe the fired tile crowns and the underside of each fitted iron apron."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon', 'targets/skyrim-argonia'):
    sys.path.insert(0, str(ROOT/path))

from fabric import Fabric
import blocks
import roofing
import terrace

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())


def mesh(key, builder, detail):
    part = Fabric(key)
    builder(part)
    faces = part.pack(SCALES, detail=detail)
    return np.concatenate([v[:, :3] for v in faces.values()]).reshape(-1, 3, 3)


def surface(triangles, xy, above):
    scene = EmbreeScene()
    # Keep the Embree geometry alive for the entire query.
    geometry = TriangleMesh(scene, np.ascontiguousarray(triangles, dtype='f'))
    z, direction = (6, -1) if above else (-2, 1)
    origin = np.column_stack((xy, np.full(len(xy), z))).astype('f')
    hits = scene.run(origin, np.tile([0, 0, direction], (len(xy), 1)).astype('f'), output=1)
    return np.where(hits['geomID'] >= 0, z + direction*hits['tfar'], np.nan)


class FittedAprons(unittest.TestCase):
    def probe(self, kind, d, n, positions, detail):
        if kind == 'pan':
            tile = mesh('Pan'+str(d), lambda f: blocks.pan(f, d), detail)
            roof = np.concatenate([tile + [(i-(n-1)/2)*3.2, 0, 0] for i in range(n)])
        elif kind == 'hip':
            roof = mesh('Hip2x2', lambda f: roofing.hip(f, 7.44, 7.44, 0, 2.92, 1.22), detail)
        else:
            roof = mesh('Pitch2x2', lambda f: terrace.pitched(f, n, d), detail)

        # Sample every 4 by 5 mm. Include the reverse fold and the transition
        # into the flat where a T-junction would open after surface relief.
        half, toe = (.514, -.316) if d == 1 else (.763, -.383)
        grid = np.meshgrid(np.arange(-half+.004, half-.004, .004),
                           np.arange(toe+.002, -.092, .005))
        xy = np.column_stack([axis.ravel() for axis in grid])
        profiles = set()
        for x in positions:
            with self.subTest(x=x):
                rows = []
                roofing.dormer_pose(lambda *p: rows.append(p), x, d, 0, kind, n)
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows[0][1:], rows[1][1:])
                key, u, v, h = rows[1]
                profiles.add(key)
                apron = mesh(key, roofing.variants.pop(key), detail)
                # Replay must work from the saved placement without its plan.
                np.testing.assert_array_equal(apron, mesh(key, roofing.fitted(key), detail))
                metal = surface(apron, xy, above=False)
                clay = surface(roof, xy + [u, v], above=True) - h
                gap = metal - clay
                bad = np.flatnonzero(~np.isfinite(gap) | (gap <= 0))
                if len(bad):
                    i = bad[0]
                    self.fail(f'{key} has {len(bad)} missing or intersecting samples, '
                              f'first at {xy[i]} with gap {gap[i]} m')
                # A raised, flat apron could pass a clearance-only check.
                edge = xy[:, 1] < toe+.012
                self.assertGreater(np.ptp(metal[edge]), .068, key)
                self.assertLess(np.max(gap[edge]), .13, key)
        self.assertEqual(len(profiles), len(positions))

    @patch.dict(os.environ, {'MASTER': ''})
    @patch.dict(roofing.variants, clear=True)
    def test_fitted_hem(self):
        # The two off-centre stations are the west and east market windows.
        # The centre station crosses the joint between repeated roof units.
        for detail in ('assembly', 'edge'):
            for kind, depth, width, stations in (
                ('pan', 1, 2, [0]), ('pan', 2, 4, [-2, 0, 2]), ('pan', 3, 2, [0]),
                ('pitch', 2, 2, [0]), ('hip', 2, 2, [0]),
            ):
                with self.subTest(detail=detail, kind=kind, depth=depth):
                    self.probe(kind, depth, width, stations, detail)


if __name__ == '__main__':
    unittest.main()
