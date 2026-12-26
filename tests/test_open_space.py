"""The measure of an open space, on shapes whose answer is known."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]/"tools"))
import open_space as S


def quad(a, b, c, d): return np.array([[a, b, c], [a, c, d]], float)


FLOOR = quad((-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0))
YARD = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
FAR_OFF = quad((900, 0, 0), (901, 0, 0), (901, 1, 0), (900, 1, 0))
ring = lambda r, h=9.: np.concatenate([quad((r*np.cos(a), r*np.sin(a), -1), (r*np.cos(b), r*np.sin(b), -1), (r*np.cos(b), r*np.sin(b), h), (r*np.cos(a), r*np.sin(a), h)) for a, b in zip(np.arange(8)*np.pi/4, np.arange(1, 9)*np.pi/4)])


class OpenSpace(unittest.TestCase):
    def test_bare_ground_is_blank(self):
        r = S.measure(FLOOR, FAR_OFF, YARD, 3.)
        self.assertEqual((9, 0., 1.), (len(r["stands"]), r["dressed"], r["blank"])); self.assertFalse(S.passes(r))

    def test_a_hedge_all_round_is_all_that_is_seen_at_eye_height(self):
        r = S.measure(FLOOR, ring(6.), YARD, 3.)
        self.assertGreater(r["dressed"], .4); self.assertEqual(0., r["blank"]); self.assertTrue(S.passes(r, "street"))

    def test_beyond_fourteen_metres_nothing_counts(self):
        self.assertEqual(0., S.measure(FLOOR, ring(24.), YARD, 3.)["dressed"])

    def test_behind_a_wall_nothing_counts(self):
        self.assertEqual(0., S.measure(np.concatenate([FLOOR, ring(5.)]), ring(6.5), YARD, 3.)["dressed"])

    def test_what_the_divers_hung_leaves_the_way_in_and_the_steps_free(self):
        root = Path(__file__).resolve().parents[1]
        sys.path[:0] = [str(root/"cities/ysan/inside"), str(root/"cities/ysan")]
        import drying
        import headroom
        from stock import mesh
        M = mesh.Mesh(); drying.hang(M, np.random.default_rng(25))
        T = np.concatenate([np.asarray(q[0]).reshape(-1, 3, 3) for q in M.merged().values()])
        V = np.concatenate([T.reshape(-1, 3), T.mean(1)])
        head = lambda x: x+2.0
        way = (np.abs(V[:, 0]) < 1.45) & (V[:, 1] > -.3) & (V[:, 2] < head(headroom.DECK))
        room = (np.abs(V[:, 0]) < 1.4) & (V[:, 1] > -4.9) & (V[:, 1] < -.3) & (V[:, 2] < head(headroom.DECK))
        step = headroom.F+headroom.RISE*np.clip(np.floor((V[:, 1]-headroom.Y0)/headroom.GO)+1, 0, headroom.N)
        stairs = (V[:, 0] > -2.34) & (V[:, 0] < headroom.X[1]) & (V[:, 1] > headroom.Y0) & (V[:, 1] < -.1) & (V[:, 2] < head(step))
        self.assertEqual((0, 0, 0), tuple(int(q.sum()) for q in (way, room, stairs)))


if __name__ == "__main__": unittest.main()
