"""Conservative burial tests on packed stock and an independent ray check."""
from itertools import product
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from fabric import Fabric
from solids import cover, exterior


def box(low=(-1, -1, -1), high=(1, 1, 1)):
    points = np.array(list(product(*zip(low, high))), dtype=np.float32)
    sides = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
             (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return points[[tri for a, b, c, d in sides for tri in ((a, b, c), (a, c, d))]]


def notch():
    # An extruded U. The top edge of a candidate can leave the solid even
    # when all three vertices and the centroid lie strictly inside.
    cells = {(x, y) for x in range(3) for y in range(2)} - {(1, 1)}
    xs = [-2, .25, .6, 2]
    ys = [-2, 0, 2]
    stock = []
    for x, y in sorted(cells):
        block = box((xs[x], ys[y], -1), (xs[x+1], ys[y+1], 1))
        for i, step in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            if (x+step[0], y+step[1]) not in cells:
                stock.extend(block[2*i:2*i+2])
        stock.extend(block[8:])
    return np.array(stock)


def packed(tri):
    rows = np.empty((tri.size//3, 8), dtype=np.float32)
    rows[:, :3] = tri.reshape(-1, 3)
    normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    rows[:, 3:6] = np.repeat(normals, 3, axis=0)
    # Every corner has its own seam. Only position can identify neighbours.
    rows[:, 6:] = np.arange(2*len(rows)).reshape(-1, 2)/17
    return rows


def distances(tri, eyes, directions):
    scene = EmbreeScene()
    geometry = TriangleMesh(scene, np.ascontiguousarray(tri, dtype='f'))
    hits = scene.run(eyes, directions, output=1)
    return np.where(hits['geomID'] < 0, np.inf, hits['tfar'])


class SolidCover(unittest.TestCase):
    def test_seams_order_and_materials(self):
        shell = box()
        mixed = np.concatenate([shell[:6], shell*.35, shell[6:]])
        mesh = {'oak': packed(mixed[:12]), 'iron': packed(mixed[12:]),
                'bronze': packed(shell*.11)}
        before = {m: v.copy() for m, v in mesh.items()}
        audit = {}
        result = exterior(mesh, audit=audit)
        self.assertEqual(list(result), ['oak', 'iron'])
        self.assertEqual(audit['buried'], 24)
        self.assertEqual(audit['perMaterial'], {'oak': 6, 'iron': 6, 'bronze': 12})
        np.testing.assert_array_equal(result['oak'], before['oak'][:18])
        np.testing.assert_array_equal(result['iron'], before['iron'][-18:])
        for m in mesh:
            np.testing.assert_array_equal(mesh[m], before[m])

    def test_open_inverted_nonmanifold_and_translucent(self):
        shell = box()
        cracked = shell.copy()
        cracked[0, 0, 2] += 1.e-6
        flipped = shell.copy()
        flipped[2] = flipped[2, ::-1]
        for outer in (shell[:-1], shell[:, ::-1], np.concatenate([shell, shell[:1]]),
                      cracked, flipped):
            with self.subTest(triangles=len(outer)):
                mask, _ = cover(np.concatenate([outer, shell*.33]))
                self.assertTrue((mask == -1).all())
        for material in ('quarry', 'glaze', 'rush', 'cord', 'brocade', 'unknown'):
            mesh = {'oak': packed(shell[:-1]), material: packed(shell[-1:]),
                    'iron': packed(shell*.3)}
            self.assertIn('iron', exterior(mesh))

    def test_touch_and_metric_clearance(self):
        candidates = np.array([[[-.13, -.16, z], [.2, -.05, z], [.1, .12, z]]
                               for z in (0, .998, .9999, 1., 1.01)], dtype='f')
        scene = np.concatenate([box(), candidates])
        mask, _ = cover(scene)
        self.assertEqual((mask[-5:] >= 0).tolist(), [True, True, False, False, False])
        mask, _ = cover(scene, margin=.003)
        self.assertEqual((mask[-5:] >= 0).tolist(), [True, False, False, False, False])

    def test_sloping_cover_and_hidden_point_contact(self):
        # All these triangles have ample clearance from the bounding box
        # after rotation. Only the first clears the actual sloping face.
        samples = np.array([[[x, -.14, 0], [.6, .03, -.11], [.42, -.08, .17]]
                            for x in (.998, .9999, 1., 1.002)], dtype='f')
        rotation = np.array([[.8, -.6, 0], [.6, .8, 0], [0, 0, 1]])
        scene = np.concatenate([box(), samples]) @ rotation
        outer = scene[:-4].reshape(-1, 3)
        self.assertTrue(np.all(scene[-4:] > outer.min(0)+.2))
        self.assertTrue(np.all(scene[-4:] < outer.max(0)-.2))
        mask, _ = cover(scene)
        self.assertEqual((mask[-4:] >= 0).tolist(), [True, False, False, False])

    def test_concave_shell_crossing_and_void(self):
        candidates = np.array([[[-1, 1, 0], [1, 1, 0], [0, -.7, 0]],
                               [[.3, .8, 0], [.51, .8, 0], [.46, 1, 0]],
                               [[-.8, .9, 0], [-.1, .8, 0], [-.41, -.3, 0]]], dtype='f')
        mask, _ = cover(np.concatenate([notch(), candidates]))
        self.assertEqual((mask[-3:] >= 0).tolist(), [False, False, True])

    def test_intersecting_solids_first_hits(self):
        # The cutter may remove covered caps from both overlapping solids.
        # Transform the assembly to catch accidental axis-aligned assumptions.
        source = np.concatenate([box(), box((.2, -.4, -.29), (1.61, .39, .35)),
                                 box((1.18, -.17, -.13), (1.4, .17, .13))])
        rotation = np.array([[.8, -.6, 0], [.6, .8, 0], [0, 0, 1]])
        source = (source @ rotation + [4.71, -3.26, .83]).astype('f')
        mask, _ = cover(source)
        self.assertEqual(int((mask >= 0).sum()), 14)
        rng = np.random.default_rng(321)
        samples = rng.normal(size=(2048, 3))
        eyes = ([4.71, -3.26, .83]+samples/np.linalg.norm(samples, axis=1)[:, None]*4).astype('f')
        targets = source[mask >= 0].mean(axis=1)
        directions = (targets[np.arange(len(eyes)) % len(targets)]-eyes).astype('f')
        reference = distances(source, eyes, directions)
        self.assertTrue(np.isfinite(reference).all())
        np.testing.assert_allclose(distances(source[mask < 0], eyes, directions), reference,
                                   rtol=0, atol=2.e-6)

    def test_no_cross_reference_cover(self):
        outside = packed(box())
        inside = packed(box()*.25)
        np.testing.assert_array_equal(exterior({'oak': outside})['oak'], outside)
        np.testing.assert_array_equal(exterior({'iron': inside})['iron'], inside)
        self.assertEqual(exterior({}), {})

    def test_fabric_pack_scope(self):
        scales = {'iron': [2, 1, 1], 'bronze': [2, 1, 1]}
        def build(key='Bracket', lod=0, detail='site', keep=False):
            part = Fabric(key, lod)
            part.box('iron', 0, 0, 0, .38, .41, .46, hit=True)
            part.box('bronze', 0, 0, 0, .09, .08, .05, hit=True)
            part.socket('contact', 0, 0, 0)
            with patch.dict(os.environ, KEEP_BURIED='1' if keep else '0',
                            SURFACE_DETAIL='assembly', MASTER=''):
                groups = part.pack(scales, detail=detail)
            return groups, part
        reference, original = build(keep=True)
        reduced, current = build()
        self.assertNotIn('bronze', reduced)
        self.assertIn('bronze', reference)
        np.testing.assert_array_equal(reduced['iron'], reference['iron'])
        self.assertEqual(current.hulls, original.hulls)
        self.assertEqual(current.sockets, original.sockets)
        self.assertEqual(current.reduction['buried'], len(reference['bronze'])//3)
        self.assertEqual(original.reduction, {})
        for kwargs in ({'detail': 'master'}, {'lod': 1}, {'key': 'Datum'}):
            self.assertIn('bronze', build(**kwargs)[0])

    def test_input_validation(self):
        for p in (np.zeros((4, 3)), np.full((1, 3, 3), np.nan)):
            with self.assertRaises(ValueError):
                cover(p)
        with self.assertRaises(ValueError):
            cover(box(), margin=-1)
        with self.assertRaises(ValueError):
            cover(box(), opaque=np.ones((12, 2)))
        with self.assertRaises(ValueError):
            exterior({'iron': np.zeros((4, 8), 'f')})


if __name__ == '__main__':
    unittest.main()
