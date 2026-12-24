import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import unseen


def box(lo, hi):
    c = np.array([[x, y, z] for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])], float); quad = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]
    return np.array([t for a, b, d, e in quad for t in ([c[a], c[b], c[d]], [c[a], c[d], c[e]])])


class Unseen(unittest.TestCase):
    ground = staticmethod(lambda x, y: np.zeros(np.shape(x)))

    def test_only_the_faces_no_head_can_come_before_go(self):
        floor = np.array([[[-50, -50, 0], [50, -50, 0], [50, 50, 0]], [[-50, -50, 0], [50, 50, 0], [-50, 50, 0]]], float); wall = box((-5, 0, 0), (5, 1, 6)); crate = box((-.4, -.88, .03), (.4, -.08, .8)); T = np.concatenate([floor, wall, crate]); h = unseen.hidden(T, self.ground)[14:]
        self.assertEqual(list(np.flatnonzero(h)), [0, 1, 8, 9])          # its underside, and the back 8 cm from the wall
        self.assertFalse(unseen.hidden(np.concatenate([floor, wall, crate-[0, 1., 0]]), self.ground)[22:].any())          # a metre out, a man looks behind it

    def test_a_soffit_over_a_street_stays(self):
        floor = np.array([[[-50, -50, 0], [50, -50, 0], [50, 50, 0]], [[-50, -50, 0], [50, 50, 0], [-50, 50, 0]]], float); self.assertFalse(unseen.hidden(np.concatenate([floor, box((-1, -1, 3), (1, 1, 4))]), self.ground).any())

    def test_a_cut_out_hides_nothing_and_a_wall_is_asked_all_over(self):
        floor = np.array([[[-50, -50, 0], [50, -50, 0], [50, 50, 0]], [[-50, -50, 0], [50, 50, 0], [-50, 50, 0]]], float); wall = box((-5, 0, 0), (5, 1, 6)); lime = wall[4:6]-[0, .02, 0]; T = np.concatenate([floor, wall, lime]); thin = np.arange(len(T)) >= 14
        self.assertTrue(unseen.hidden(T, self.ground)[6:8].all()); self.assertFalse(unseen.hidden(T, self.ground, ~thin, thin)[6:8].any())          # broken lime before a wall: the wall shows through it
        c = wall[4].mean(0); Q = wall[4]; spots = np.concatenate([box(p-[.5, .3, .5], p+[.5, -.02, .5]) for p in (unseen.SPOTS @ Q)]); self.assertFalse(unseen.hidden(np.concatenate([floor, wall, spots]), self.ground)[6])          # crates before its four points


if __name__ == '__main__': unittest.main()
