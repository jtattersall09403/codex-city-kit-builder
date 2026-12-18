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

    def test_distant_outshut_roll(self):
        import thatching
        for width,depth,rise in ((5.084,4.138,1.93),(5.020,3.372,1.613),
                                  (4.948,3.288,1.578),(4.36,3.28,1.13),(8.2,7.2,4.392)):
            f=Fabric('Outshut',1,profile='game')
            span=width+.254
            front=-depth-1.018
            thatching.lean(f,span,front,lambda u,y:3.392+rise*(1+y/depth))
            self.assertFalse(f.hulls or f.sockets)
            self.assertEqual(set(f.faces),{'rush'})
            roof=f.pack(SCALES)['rush'].reshape(-1,3,8)
            # Include the complete underlay, head laps and turned edge.
            self.assertLessEqual(len(roof),136 if width<=5.1 else 292)
            roll=roof[roof[:,:,1].max(1)<front-.012]
            self.assertGreater(len(roll),20)
            self.assertLess(np.ptp(roll[:,:,0],axis=1).max(),.32)
            self.assertGreater(np.ptp(roll[:,:,1]),.082)
            self.assertTrue(np.all(roll[:,:,4]<0))
            uv=roof[:,:,6:].astype('f2').astype('f')
            d=uv[:,1:]-uv[:,:1]
            self.assertTrue(np.all(abs(np.linalg.det(d))>1.e-7))

    def test_distant_outshut_frontage(self):
        # Keep the coloured screen on both sides of the actual doorway.
        # Cast beyond the rails toward all twenty motifs, at the installed pitches.
        for args, limit in (((5.084, 4.138, 1.93, 1, False), 2700),
                            ((5.020, 3.372, 1.613, 0, False), 2488),
                            ((4.948, 3.288, 1.578, -1, True), 2800)):
            lib = {}
            key = reedcourt.house(lambda *row: None, *args, registry=lib)
            f = Fabric(key, 1, profile='game')
            lib[key](f)
            packed = f.pack(SCALES)
            self.assertLessEqual(sum(len(v)//3 for v in packed.values()), limit)
            cloth = packed['madder'].reshape(-1, 3, 8)
            self.assertEqual(len(cloth), 20)
            self.assertTrue(np.all(cloth[:, :, 4] < -.99))
            origins = cloth[:, :, :3].mean(axis=1)
            self.assertEqual(int((origins[:, 0] < 0).sum()), 10)
            origins[:, 1] = -args[1]-.169
            scene = EmbreeScene()
            meshes = [TriangleMesh(scene, np.ascontiguousarray(v[:, :3].reshape(-1, 3, 3)))
                      for v in packed.values()]
            rays = np.tile([0, 1, 0], (20, 1)).astype('f')
            hits = scene.run(origins, rays, output=1)
            self.assertTrue(np.all(hits['geomID'] == list(packed).index('madder')))
            # Probe each batten from behind any foreground door post.
            x = .923+(args[0]/2-.976)*np.arange(9)/8+.027/2
            stakes = np.tile([0, -args[1]-.132, 1.739], (18, 1)).astype('f')
            stakes[:, 0] = np.r_[-x, x]
            hits = scene.run(stakes, rays[:18], output=1)
            self.assertTrue(np.all(hits['geomID'] == list(packed).index('drift')))
            np.testing.assert_allclose(hits['tfar'], .018, atol=.004)

    def test_screen_mats(self):
        import reedrooms
        for kind, w, d, z in (('stitch', 3.294, .78, .772),
                              ('cloth', 1.695, .354, 1.124),
                              ('dry', 2.218, .722, .622)):
            f = Fabric('Rack', 0, profile='game')
            reedrooms.mount(f, kind, w, d, z, {})
            packed = f.pack(SCALES)
            faces = np.concatenate([packed[m] for m in ('wicker', 'straw')])
            tri = np.ascontiguousarray(faces[:, :3].reshape(-1, 3, 3))
            n = round(w/.572)
            self.assertLessEqual(len(tri), 12*n)
            normal = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
            scene = EmbreeScene()
            mesh = TriangleMesh(scene, tri)
            # Cast through all screen centres from both sides. Opposite
            # diagonals used to cross, hiding each skin behind a backface.
            starts = np.array([(w*((i+.5)/n-.5), 0, z+h) for i in range(n)
                               for h in (1.16, 1.33, 1.49)], dtype='f')
            thickness = 2.
            for side in (-1, 1):
                starts[:, 1] = side
                rays = np.tile([0, -side, 0], (len(starts), 1)).astype('f')
                hits = scene.run(starts, rays, output=1)
                self.assertTrue(np.all(hits['geomID'] >= 0))
                self.assertTrue(np.all(normal[hits['primID'], 1]*side > 0))
                thickness = thickness-hits['tfar']
            self.assertTrue(np.all((thickness > .004) & (thickness < .016)))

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
