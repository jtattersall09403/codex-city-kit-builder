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

    def test_a_wall_behind_a_cut_out_stays(self):
        """Thorn's fallen plaster is a picture with holes, 11 mm before its wall: the wall behind it was left out, and the house had holes."""
        from lite.mesh import Mesh
        def house(): m = Mesh(); m.box('plaster', (0, .5, 0), (4, 1, 3)); m.quad('worn', (-2, -.011, 0), (2, -.011, 0), (2, -.011, 3), (-2, -.011, 3)); return m
        front = lambda m: sum(int((np.abs(np.asarray(q[0])[..., 1]).max(1) < 1e-6).sum()) for q in m.parts['plaster'])
        for clear, left in (((), 0), (('worn',), 2)):
            P = {'House': house()}; unseen.drop(P, [('House', (0, 0, 0), 0., 1., 'h')], self.ground, clear=clear); self.assertEqual(front(P['House']), left)

    def test_a_wall_is_asked_all_over(self):
        floor = np.array([[[-50, -50, 0], [50, -50, 0], [50, 50, 0]], [[-50, -50, 0], [50, 50, 0], [-50, 50, 0]]], float); wall = box((-5, 0, 0), (5, 1, 6))
        crates = np.concatenate([box(p-[.5, .3, .5], p+[.5, -.02, .5]) for p in unseen.SPOTS @ wall[4]]); self.assertFalse(unseen.hidden(np.concatenate([floor, wall, crates]), self.ground)[6])          # crates stand before its four points


if __name__ == '__main__': unittest.main()
