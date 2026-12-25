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
        edge = boards[(np.abs(boards[:, 1]+.65) < 1e-3)]; self.assertTrue(((edge[:, 0] < .45) | (edge[:, 0] > 11.55)).all(), 'a board that dips between the corners')

    def test_boards_close_the_overhang_of_a_gable(self):
        """Thorn's dock tavern: from the lane a bright wedge showed through the roof, where one small face of its underside was missing."""
        m = Mesh(); roof(m, BOX, 5., lambda d: .6*d, 'tile', .65, (1, 3), (0., 2., 9.)); Q = np.concatenate([np.asarray(q[0]) for q in m.parts['wood']]); n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])
        under = (n[:, 2] < -1e-6) & (Q[..., 0].min(1) > 11.55); self.assertAlmostEqual(-n[under, 2].sum()/2, (7+1.3)*.79, delta=.2)

    def test_the_board_turns_at_every_bend_on_both_sides(self):
        """Thorn's dock tavern: the board ran straight past one bend, and a line of sky stood under it."""
        o = inset(BOX, -.65); R = reach(o, (1, 3)); m = Mesh(); roof(m, BOX, 5., lambda d: 3*(.55*(d/R)+.45*(d/R)**2.1), 'tile', .65, (1, 3), (0., R*.4, R*.75, R+1), .35, wall='plaster', verge=('trim', 0., .1))
        Y = np.unique(np.concatenate([np.asarray(q[0])[..., 1].ravel() for q in m.parts['trim']]).round(2))
        for d in (R*.4, R*.75):
            for y in (o[:, 1].min()+d, o[:, 1].max()-d): self.assertLess(np.abs(Y-y).min(), .02)

    def test_the_gable_wall_reaches_the_tiles_where_the_slope_bends(self):
        """Thorn's dyers' lane: a wedge of sky between gable wall and tiles, under each bend of a swept roof."""
        o = inset(BOX, -.65); R = reach(o, (1, 3)); sec = lambda d: 3*(.45*(d/R)+.55*(d/R)**2.1); bands = (0., R*.4, R*.75, R+1); m = Mesh(); roof(m, BOX, 5., sec, 'tile', .65, (1, 3), bands, wall='plaster')
        W = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for q in m.parts['plaster']]); W = W[W[:, 2] > 5.02]; y = np.unique(np.round(np.minimum(W[:, 1], 7-W[:, 1]), 2))
        for d in bands[1:3]: self.assertLess(np.abs(y+.65-d).min(), .02, 'no corner of the wall under the bend')

    def test_caps_follow_a_curved_slope(self):
        o = inset(BOX, -.65); R = reach(o, ()); sec = lambda d: 3*(.55*(d/R)+.45*(d/R)**2.1); bands = (0., R*.4, R*.75, R+1)
        straight, bent = ridges(BOX, (), .65, sec, 5.), ridges(BOX, (), .65, sec, 5., bands)
        self.assertEqual((len(straight), len(bent)), (5, 13))
        for a, b in bent: self.assertFalse(abs(a[2]-b[2]) < 1e-6 and a[2] < 5+3-.05, 'a cap across the middle of a slope')


if __name__ == '__main__': unittest.main()
