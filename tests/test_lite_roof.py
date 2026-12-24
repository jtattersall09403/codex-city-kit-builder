"""A lifted roof has no slit under its tiles, and its hip caps bend with the slope."""
import sys
import unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite.mesh import Mesh
from lite.parts import roof, ridges, reach, inset

BOX = [(0, 0), (12, 0), (12, 7), (0, 7)]


class Roof(unittest.TestCase):
    def test_the_eave_board_meets_the_tiles_all_along(self):
        m = Mesh(); roof(m, BOX, 5., lambda d: .6*d, 'tile', .65, (1, 3), (0., 2., 9.), .35)
        tiles, boards = [np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts[k]]) for k in ('tile', 'wood')]
        self.assertAlmostEqual(tiles[np.abs(tiles[:, 1]+.65) < 1e-3][:, 2].min(), 5.35, 2)
        edge = boards[(np.abs(boards[:, 1]+.65) < 1e-3)]; self.assertTrue(((edge[:, 0] < 0) | (edge[:, 0] > 12)).all(), 'a board that dips between the corners')

    def test_caps_follow_a_curved_slope(self):
        o = inset(BOX, -.65); R = reach(o, ()); sec = lambda d: 3*(.55*(d/R)+.45*(d/R)**2.1); bands = (0., R*.4, R*.75, R+1)
        straight, bent = ridges(BOX, (), .65, sec, 5.), ridges(BOX, (), .65, sec, 5., bands)
        self.assertEqual((len(straight), len(bent)), (5, 13))
        for a, b in bent: self.assertFalse(abs(a[2]-b[2]) < 1e-6 and a[2] < 5+3-.05, 'a cap across the middle of a slope')


if __name__ == '__main__': unittest.main()
