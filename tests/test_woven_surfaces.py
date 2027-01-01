"""The rod-laid wicker, the splint-laid mat, old paint on boards and the small skins: they close on themselves, hold their relief, and keep the rows others lay by."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits'/'core'))
from sheets import fibre, root, strand, vellum, wood  # noqa: E402


def seam(a, axis):
    """How much a picture jumps where it meets itself, beside how much it changes from one dot to the next inside."""
    b = np.moveaxis(a if a.ndim == 2 else a.mean(-1), axis, 0)
    return float(np.abs(b[0]-b[-1]).mean()/max(1e-9, np.abs(np.diff(b, axis=0)).mean()))


class WovenSurfaces(unittest.TestCase):
    def test_withies_close_both_ways_and_stand_proud(self):
        c, h, s, m = root.withies(512, pitch=.042, stakes=7)          # an odd number is made even
        self.assertEqual(c.shape, (512, 512, 3)); self.assertEqual(m, 1.6)
        for axis in (0, 1): self.assertLess(seam(c, axis), 2.5)
        self.assertGreater(np.ptp(h), .010)                     # a withy as thick as a finger, and the dark behind it
        self.assertGreater(c.mean(-1).std()/c.mean(), .35)

    def test_the_mat_keeps_its_row_and_arches(self):
        c, h, s, m, a = fibre.sheet(fibre.Fibre(seed=4), 1024)
        before = c.copy(); strand.plaited(c, h, s, (204, 172, 118), (126, 94, 62), seed=4)
        lo, hi = round(.98*512), round(1.42*512)
        np.testing.assert_array_equal(c[:lo], before[:lo]); np.testing.assert_array_equal(c[hi:], before[hi:])
        self.assertLess(seam(c[lo:hi], 1), 2.5)
        self.assertGreater(float(np.ptp(h[lo:hi])), .004)

    def test_old_paint_shows_the_wood_where_it_has_gone(self):
        some, much = (wood.painted(n=512, gone=g)[0].mean(-1) for g in (.15, .6))
        self.assertGreater((much < .3).mean(), (some < .3).mean()+.05)
        self.assertGreater(float(np.median(some)), .5)           # white, so that the vertex colour is the paint

    def test_a_skin_keeps_inside_its_cell(self):
        *_, m, cut = vellum.vellum(n=512)
        for i in range(6):
            u0, v0, u1, v1 = (round(q*512) for q in vellum.cell(i)); q = cut[v0:v1, u0:u1]
            self.assertGreater((q > .5).mean(), .45)
            self.assertLess(max(q[0].max(), q[-1].max(), q[:, 0].max(), q[:, -1].max()), .5)


if __name__ == '__main__':
    unittest.main()


def test_a_laced_hide_can_be_sewn_smaller():
    """Hide.stitch draws the same seams with a smaller cord and lips: for a panel wider than an arm. At 1 it changes nothing."""
    from dataclasses import replace
    from sheets import hide
    look = hide.Hide(base=(196, 142, 84), smoke=.8, seed=3, sewn=4., laced=True)
    assert look.stitch == 1.
    wide, fine = (hide.panels(replace(look, stitch=s), (None,)*4, n=512, across=4) for s in (1., .4))
    rough = [np.abs(np.diff(q[1], axis=0)).mean() for q in (wide, fine)]
    assert wide[0].shape == fine[0].shape and rough[1] < rough[0]
