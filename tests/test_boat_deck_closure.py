"""The oak backing must close the view through each hull after backface culling."""
from collections import Counter
import json
import os
from unittest.mock import patch
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for rel in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon',
            'review', 'targets/skyrim-se'):
    sys.path.append(str(ROOT / rel))
from boats import register_parts, rake
from fabric import Fabric


# Actual lines of sight from outside the stern, just above the water.
# Each tuple specifies eye in metres, then near and distant directions.
WITNESSES = {
    'Coaster': ((9.2755, 1.1578, .0400),
                (-.966269, .034081, .255269), (-.963130, .037902, .266352)),
    'Lighter': ((6.8061, -.8892, .0545),
                (-.949801, -.050717, .308716), (-.987131, -.016498, .159058)),
}


def front_hits(triangles, eye, direction):
    """Möller–Trumbore with backface culling, including every later hit."""
    a, b, c = triangles.astype(float).transpose(1, 0, 2)
    edges = b - a
    p = np.cross(direction, c - a)
    det = np.sum(edges * p, axis=1)
    t = eye - a
    u = np.sum(t * p, axis=1)
    q = np.cross(t, edges)
    v = q @ direction
    distance = np.sum((c - a) * q, axis=1)
    return ((det > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= det) & (distance > 0))


class DeckClosure(unittest.TestCase):
    def test_lap_end_welds(self):
        lib = {}
        register_parts(lib)
        path = ROOT / 'kits/materials/scales.json'
        scales = json.loads((path if path.exists() else Path('materials/index.json')).read_text())
        for key, length in (('Coaster', 17.6), ('Lighter', 12.89)):
            for lod in (0, 1):
                with self.subTest(key=key, lod=lod):
                    f = Fabric(key, lod, profile='game')
                    lib[key](f)
                    # Include cuts hidden inside the separate stem timbers
                    # in this weld check. Test ordinary culling below.
                    ends = [p for p, _, _ in f.faces['drift'] if len(p)==4
                            and abs(p[:, 0].mean()) > .4*length and p[0, 1] < 0 < p[1, 1]
                            and .135 < np.ptp(p[:, 2]) < 1.6 and np.ptp(p[:, 0]) > .015]
                    with patch.dict(os.environ, KEEP_BURIED='1'):
                        mesh = f.pack(scales)
                    stock = np.concatenate([mesh[m][:, :3] for m in ('drift', 'oak')])
                    _, codes = np.unique(stock, axis=0, return_inverse=True)
                    codes = codes.reshape(-1, 3)
                    edges = Counter(zip(codes.ravel(), np.roll(codes, -1, axis=1).ravel()))
                    triangles = mesh['drift'][:, :3].reshape(-1, 3, 3)
                    for end in (-1, 1):
                        faces = [p for p in ends if p[0, 0]*end > 0]
                        self.assertEqual(len(faces), 4 if lod else 10)
                        for p in faces:
                            for side in (-1, 1):
                                lo, hi = sorted(p[p[:, 1]*side > 0], key=lambda v:v[2])
                                cut = np.array([lo, hi + [0, .028*side, 0], hi])[::end*side]
                                # Locate the cut in its placed winding after relief.
                                error = np.linalg.norm(triangles - cut, axis=2).max(axis=1)
                                self.assertLess(error.min(), .012)
                                tri = codes[error.argmin()]
                                for a, b in zip(tri, np.roll(tri, -1)):
                                    self.assertEqual((edges[a, b], edges[b, a]), (1, 1))

    def test_pairs_and_stern_sightlines(self):
        lib = {}
        register_parts(lib)
        path = ROOT / 'kits/materials/scales.json'
        scales = json.loads((path if path.exists() else Path('materials/index.json')).read_text())
        for key, length, height in (('Coaster', 17.6, 1.39), ('Lighter', 12.89, .917)):
            for lod in (0, 1):
                with self.subTest(key=key, lod=lod):
                    f = Fabric(key, lod, profile='game')
                    lib[key](f)
                    mesh = f.pack(scales)
                    # The transverse sheet spans the centreline at each
                    # station, 28 mm below the raised deck. Allow relief.
                    oak = mesh['oak'].reshape(-1, 3, 8)
                    x, y, z = oak[:, :, :3].transpose(2, 0, 1)
                    expected = height - .028 + np.vectorize(rake)(2*x/length)
                    mask = (y.min(1) < 0) & (y.max(1) > 0) & (abs(z - expected).max(1) < .010)
                    sheet = oak[mask]
                    self.assertEqual(len(sheet), 48 if lod else 96)
                    p = sheet[:, :, :3]
                    up = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])[:, 2] > 0

                    def keys(rows):
                        return sorted(tuple(sorted(map(tuple, tri)))
                                      for tri in rows[:, :, [0, 1, 2, 6, 7]])

                    self.assertEqual(keys(sheet[up]), keys(sheet[~up]))
                    eye, near, far = WITNESSES[key]
                    ray = far if lod else near
                    # Each original sky leak now meets a fitted return
                    # before reaching the secondary oak backing.
                    rest = np.vstack([v[:, :3] for m, v in mesh.items() if m != 'oak'] +
                                     [oak[~mask, :, :3].reshape(-1, 3)]).reshape(-1, 3, 3)
                    first = rest[front_hits(rest, eye, ray)]
                    self.assertEqual(len(first), 1)
                    self.assertGreater(first[0, :, 0].min(), .4*length)
                    # With equal course counts the broad end panel itself
                    # can also be the blocker at the distant switch.
                    differences = np.abs(first[0] - np.roll(first[0], 1, axis=0))
                    lip = (np.linalg.norm(differences - [0, .028, 0], axis=1) < .004).any()
                    panel = first[0, :, 1].min() < 0 < first[0, :, 1].max()
                    self.assertTrue(lip or panel)
                    self.assertFalse(front_hits(p[up], eye, ray).any())
                    self.assertEqual(front_hits(p[~up], eye, ray).sum(), 1)


if __name__ == '__main__':
    unittest.main()
