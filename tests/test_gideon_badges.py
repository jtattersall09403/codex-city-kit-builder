"""Gideon shop identities, public service bindings and local wall clearance."""
from pathlib import Path
import sys
import unittest

import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/core', 'kits/blackwood', 'cities/gideon', 'targets/skyrim-argonia'):
    sys.path.append(str(ROOT / directory))

from fabric import Fabric
import domestic
import fittings
import heraldry


def dress(*hosts):
    rows, library = [], {}

    def at(x, y, angle, host, z):
        return lambda key, *pose: rows.append((host, key, pose))

    domestic.dress(library, [
        dict(name=host, centre=[0, 0, 0], yaw=0, bays=[4 if host == 'Bathhouse' else 3, 2], levels=2)
        for host in hosts
    ], at)
    return library, rows


def pigment(piece, material, side):
    """Read the exposed design in centimetres looking at either side."""
    faces = []
    for points, _, _ in piece.faces[material]:
        if np.allclose(points[:, 0] * side, .094):
            p = points[:, 1:] + [.692, .604]
            shape = sh.Polygon(p * [100 * side, 100])
            if not shape.exterior.is_ccw:
                raise AssertionError('pigment faces into the board')
            faces.append(shape)
    return sh.union_all(faces)


class GideonBadges(unittest.TestCase):
    def test_paired_placements_and_unchanged_service_codes(self):
        _, rows = dress('Company', 'Bathhouse', 'Herbalist', 'Tenement 27')
        for host, code, board in [('Company', 'company', 'GuildBoard'),
                                  ('Bathhouse', 'trader-innkeeper', 'GuildBoard'),
                                  ('Herbalist', 'trader-apothecary', 'Medallion')]:
            mark = 'Mark' + heraldry.service[code]
            assets = [(k, p) for h, k, p in rows if h == host and
                      (k.startswith('Mark') or k in heraldry.boards.values())]
            self.assertEqual([k for k, _ in assets], [board, mark])
            self.assertEqual(assets[0][1], assets[1][1])
            self.assertAlmostEqual(assets[0][1][2], 3.327)
        self.assertFalse(any(h == 'Tenement 27' and k.startswith('Mark') for h, k, _ in rows))

    def test_ordinary_kit_keeps_generic_emblems(self):
        company, _ = dress('Company')
        bath, _ = dress('Bathhouse')
        generic = {}
        fittings.fit(generic)
        self.assertIs(company['MarkSail'], heraldry.topal_factor)
        self.assertIs(bath['MarkCup'], heraldry.bathhouse_inn)
        for lib, key in [(company, 'MarkCup'), (bath, 'MarkSail'),
                         (generic, 'MarkCup'), (generic, 'MarkSail')]:
            piece = Fabric(key, 1)
            lib[key](piece)
            self.assertIn('bronze', piece.faces)
            self.assertNotIn('glaze', piece.faces)

    def test_two_sided_motifs_and_clearance(self):
        library, _ = dress('Bathhouse', 'Company')
        for level in (0, 1):
            for key in ('MarkCup', 'MarkSail'):
                with self.subTest(key=key, level=level):
                    piece = Fabric(key, level)
                    library[key](piece)
                    self.assertFalse(piece.hulls)
                    p = np.concatenate([xyz for faces in piece.faces.values() for xyz, _, _ in faces])
                    self.assertTrue(np.isfinite(p).all())
                    self.assertGreater(3.327 + p[:, 2].min(), 2.30)
                    self.assertLess(abs(p[:, 1] + .692).max(), .33)  # between binding straps
                    self.assertLess(abs(p[:, 0]).max(), .1)
                    art = pigment(piece, 'glaze', 1)
                    self.assertLess(art.symmetric_difference(pigment(piece, 'glaze', -1)).area, 1.e-6)
                    if key == 'MarkSail':
                        waves = [part for part in sh.get_parts(art) if part.bounds[3] < -10]
                        self.assertEqual(len(waves), 3)
                        self.assertTrue(art.contains(sh.Point(0, 20)))
                    else:
                        cup = pigment(piece, 'madder', 1)
                        self.assertLess(cup.symmetric_difference(pigment(piece, 'madder', -1)).area, 1.e-6)
                        self.assertLess(cup.bounds[3], art.bounds[1])
                        self.assertGreater(cup.area, 200)
                        self.assertGreater(art.area, 400)
                        self.assertFalse(art.contains(sh.Point(-18, 13.5)))  # eye
