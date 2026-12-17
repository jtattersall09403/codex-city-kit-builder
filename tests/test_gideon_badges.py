"""Gideon shop identities, public service bindings and local wall clearance."""
from pathlib import Path
import sys
import unittest

import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/materials', 'kits/core', 'kits/blackwood', 'cities/gideon', 'targets/skyrim-argonia'):
    sys.path.append(str(ROOT / directory))

from fabric import Fabric
import domestic
import fittings
import heraldry
import signpaint
import json


def dress(*hosts):
    rows, library = [], {}

    def at(x, y, angle, host, z):
        return lambda key, *pose: rows.append((host, key, pose))

    domestic.dress(library, [
        dict(name=host, centre=[0, 0, 0], yaw=0, bays=[4 if host == 'Bathhouse' else 3, 2], levels=2)
        for host in hosts
    ], at)
    return library, rows


class GideonBadges(unittest.TestCase):
    def test_paired_placements_and_unchanged_service_codes(self):
        _, rows = dress('Company', 'Bathhouse', 'Herbalist', 'Tenement 27')
        for host, code, board in [('Company', 'company', 'ReedSign'),
                                  ('Bathhouse', 'trader-innkeeper', 'Medallion'),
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
        self.assertIs(company['MarkTopal'], heraldry.topal_factor)
        self.assertNotIn('MarkTopal',generic)
        for lib, key in [(company, 'MarkCup'), (bath, 'MarkSail'), (bath, 'MarkCup'), (company, 'MarkSail'),
                         (generic, 'MarkCup'), (generic, 'MarkSail')]:
            piece = Fabric(key, 1)
            lib[key](piece)
            self.assertIn('bronze', piece.faces)
            self.assertNotIn('signpaint',piece.faces)

    def test_two_sided_motifs_and_clearance(self):
        library, placed = dress('Bathhouse', 'Company')
        self.assertNotIn('MarkTopal',[k for _,k,_ in placed])
        library={'MarkSail':library['MarkTopal'],'MarkCup':heraldry.bathhouse_inn}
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
                    self.assertEqual(set(piece.faces),{'signpaint'})
                    meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
                    vertices=piece.pack(meta)['signpaint']
                    self.assertTrue(np.isfinite(vertices).all())
                    self.assertLessEqual(len(vertices)//3,100 if level else 8000)
                    # Test UVs AFTER the metre tiling pass. Each side must
                    # hit the correct picture, right way up and unmirrored.
                    col=0 if key=='MarkSail' else 1
                    for row,side in enumerate((1,-1)):
                        face=vertices[vertices[:,0]*side>.067]
                        self.assertGreater(len(face),50)
                        uv=face[:,6:]
                        self.assertTrue(np.all((uv[:,0]>.5*col)&(uv[:,0]<.5*col+.5)))
                        self.assertTrue(np.all((uv[:,1]>.5*(1-row))&(uv[:,1]<1-.5*row)))
                        xy=(uv-.5*np.array([col+.5,1.5-row]))*(4*signpaint.HALF)
                        pos=(face[:,1:3]+[.692,.604])*[side,1]
                        self.assertLess(np.quantile(abs(xy-pos),.95),.007)
                        self.assertGreater(np.ptp(pos[:,1]),.75)

    def test_drawings_before_paint_loss(self):
        for draw in (heraldry.factor_design,heraldry.inn_design):
            rim,field,marks=draw()
            self.assertTrue(rim.contains(field))
            art=dict(marks)['glaze']
            self.assertTrue(field.contains(art))
            if draw is heraldry.factor_design:
                waves=[part for part in sh.get_parts(art) if part.bounds[3] < -10]
                self.assertEqual(len(waves),3)
                self.assertTrue(art.contains(sh.Point(0,20)))
            else:
                cup=dict(marks)['madder']
                self.assertLess(cup.bounds[3],art.bounds[1])
                self.assertGreater(cup.area,200)
                self.assertGreater(art.area,400)
                self.assertFalse(art.contains(sh.Point(-18,13.5)))

    def test_unassigned_tower_stays_plain(self):
        import carving
        def make(key):
            piece=Fabric('tablet')
            carving.tablet(piece,key)
            return len(piece.faces['freestone'])
        self.assertGreater(make('delta'),make(None)+300)
        with self.assertRaises(ValueError):make('foreign')
