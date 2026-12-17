"""Exercise the packed reed roofs, rotating dressings and stepped approaches."""
import json
import math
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

from fabric import Fabric, frame
import estuary
import hamlet
import quaywork
import reedcourt

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())
TRIM = json.loads((ROOT/'cities/gideon/quaywork.json').read_text())['lodge_trim']


def grid(left, right, front, back, spacing):
    x, y = np.meshgrid(np.linspace(left, right, 1+math.ceil((right-left)/spacing)),
                       np.linspace(front, back, 1+math.ceil((back-front)/spacing)))
    return np.column_stack((x.ravel(), y.ravel()))


def vertical(pieces, xy, height, direction):
    """Return world Z. A missed downward ray is a leak, a missed upward ray is open sky."""
    scene = EmbreeScene()
    meshes = [TriangleMesh(scene, np.ascontiguousarray(p, dtype='f')) for p in pieces]
    origins = np.column_stack((xy, np.full(len(xy), height))).astype('f')
    dirs = np.tile([0, 0, direction], (len(xy), 1)).astype('f')
    hits = scene.run(origins, dirs, output=1)
    return np.where(hits['geomID'] >= 0, height+direction*hits['tfar'], direction*np.inf)


@patch.dict(os.environ, {'MASTER': '', 'KEEP_BURIED': '0'})
class ReedRoofs(unittest.TestCase):
    def test_lodge_jamb_inlay(self):
        # The last panel's intermediate pole used to cover all three left
        # insets. Test the first visible surface from either side of the walk.
        part = Fabric('Saxhleel')
        estuary.lodge(part)
        scene = EmbreeScene()
        materials, meshes = [], []
        for name, data in part.pack(SCALES, detail='site').items():
            points = np.ascontiguousarray(data[:, :3].reshape(-1, 3, 3))
            meshes.append(TriangleMesh(scene, points))
            materials.append(name)
        targets = np.array([(side*x, -3.407, z+u)
                            for side in (-1, 1) for x in (.865, .887, .909)
                            for z in (.619, 1.31, 2.001) for u in (-.04, 0, .04)], 'f')
        for x in (-1.31, 0, 1.31):
            eye = np.tile([x, -8.324, 1.62], (len(targets), 1)).astype('f')
            hits = scene.run(eye, targets-eye, output=1)
            for i, index in enumerate(hits['geomID']):
                face = materials[index] if index >= 0 else 'open sky'
                self.assertEqual(face, 'lozenge', f'{eye[i]} toward {targets[i]}')
                self.assertAlmostEqual(hits['tfar'][i], 1, delta=.003)

    def part(self, key, builder, lod):
        f = Fabric(key, lod)
        builder(f)
        packed = f.pack(SCALES, detail='site')
        self.assertTrue(all(np.isfinite(v).all() for v in packed.values()), key)
        triangles = np.concatenate([v[:, :3] for v in packed.values()]).reshape(-1, 3, 3)
        return triangles, f.sockets, f.hulls

    def above(self, label, xy, z, limit):
        index = np.argmin(z)
        self.assertGreater(z[index], limit, f'{label} at {xy[index]}')

    def test_round_weather_layer_and_crown(self):
        xy = grid(-4.7, 4.7, -4.7, 4.7, .04)
        xy = xy[np.linalg.norm(xy, axis=1) < 4.70]
        # Sample between hip poles. A smooth, sealed cone alone would pass the rain test.
        a = np.arange(24)*math.pi/12 + math.pi/24
        r = np.arange(.64, 4.72, .014)
        sections = np.column_stack(((np.sin(a[:, None])*r).ravel(),
                                    (-np.cos(a[:, None])*r).ravel()))
        for lod in (0, 1):
            with self.subTest(lod=lod):
                roof, _, _ = self.part('Thatch', lambda f: estuary.roof(f, False), lod)
                self.above('shelter cover', xy, vertical([roof], xy, 10, -1), 2.7)
                z = vertical([roof], sections, 10, -1).reshape(len(a), len(r))
                self.assertGreater(np.ptp(z[:, -1]), .10)
                self.assertGreaterEqual(np.min(np.sum(np.diff(z, axis=1) < -.04, axis=1)), 4)
                throat = vertical([roof], [[0, 0]], 10, -1)[0]
                self.assertGreater(roof[:, :, 2].max()-throat, .75)

    def test_lodge_entrances(self):
        lib = {}
        quaywork.register_parts(lib)
        # Width of the actor radius plus the two offset paths, converging
        # onto the centreline for the final step to the load door.
        radius = 32/70
        wide = radius+.52
        xy = np.vstack((grid(-wide, wide, -6.7, -4.15, .025),
                        grid(-radius, radius, -4.15, -3.22, .025)))
        rain = grid(-4.7, 4.7, -4.7, 4.7, .05)
        rain = rain[np.linalg.norm(rain, axis=1) < 4.7]
        for lod in (0, 1):
            shell, sockets, hulls = self.part('Saxhleel', estuary.lodge, lod)
            self.assertIn(['load', 0, -3.204, 0, 0], sockets)
            self.assertEqual(len(hulls), 24)
            self.above('lodge cover', rain, vertical([shell], rain, 10, -1), 2.7)
            hem, _, hits = self.part('ThatchHem', lib['ThatchHem'], lod)
            self.assertFalse(hits)
            trims = {}
            for name in set(TRIM):
                key = 'Eave'+name
                trim, anchors, hits = self.part(key, lib[key], lod)
                self.assertIn(['base', 0, 0, 0, 0], anchors)
                self.assertFalse(hits)
                trims[name] = trim
                self.assertLessEqual(len(trim)+len(shell)+len(hem), 6600 if lod else 305000)
            for slot, name in enumerate(TRIM):
                with self.subTest(lod=lod, slot=slot, kind=name):
                    fringe = hem @ frame(slot*math.pi/6).astype('f').T
                    z = vertical([shell, fringe, trims[name]], xy, .048, 1)
                    self.above('entry soffit', xy, z, 2.10)

    def test_gable_joints(self):
        # The narrowest stock and lowest roof are the limiting case at the centre.
        aisle = grid(-.98, .98, -3.55, 3.55, .04)
        rain = grid(-3.55, 3.55, -3.55, 3.55, .05)
        for lod in (0, 1):
            roof, _, _ = self.part('ReedGable', hamlet.cover, lod)
            pieces = [roof + [0, y, 0] for y in (-2.4, 0, 2.4)]
            self.above('adjacent roof bays', rain, vertical(pieces, rain, 9, -1), 1.45)
            z = .95*vertical(pieces, aisle, .65, 1)-.54
            self.above('gable aisle', aisle, z, 2.10)

    def test_outshut_weather_layer(self):
        # Three installed roof pitches and the extremes allowed by reedcourt.house.
        for width, depth, rise in ((5.084, 4.138, 1.93), (5.020, 3.372, 1.613),
                                   (4.948, 3.288, 1.578), (4.36, 3.28, 1.13),
                                   (4.36, 3.28, .61*3.28), (8.2, 7.2, .61*7.2)):
            def roof(f):
                reedcourt.thatch(f, width, depth, 3.392+rise, rise/depth)

            rain = grid(-width*.48, width*.48, -depth-.95, .09, .05)
            xy = grid(-.46, .46, -depth-1.53, -depth-.081, .03)
            stair = np.where(xy[:, 1] < -depth-.83, .18,
                             np.where(xy[:, 1] < -depth-.43, .36, .54))
            for lod in (0, 1):
                with self.subTest(width=width, depth=depth, rise=rise, lod=lod):
                    panel, _, _ = self.part('Outshut', roof, lod)
                    self.above('lean-to cover', rain, vertical([panel], rain, 12, -1), 2.6)
                    z = vertical([panel], xy, .77, 1)-stair
                    self.above('lean-to underside', xy, z, 2.10)


if __name__ == '__main__':
    unittest.main()
