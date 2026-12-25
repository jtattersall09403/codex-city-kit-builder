"""Cliff runs join: whatever the seed, length or turn, every piece ends in its country's one outline, inside its budget, with solids."""
import sys
import unittest
from math import radians
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
try:
    import fast_simplification, scipy, skimage  # noqa: F401, E401
    from lite import cliff
except ImportError:
    cliff = None


@unittest.skipIf(cliff is None, 'the sculptor needs scipy, scikit-image and fast-simplification')
class Cliffs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.C = C = cliff.Country('stone', seed=5, beds=(.4, 1.4), joints=(1., 3.), setback=.4)
        cls.runs = [cliff.run(C, 1, 6, 5), cliff.run(C, 2, 10, 5), cliff.run(C, 3, 0, 5, turn=60), cliff.run(C, 4, 0, 5, turn=-60, radius=5)]

    def ends(self, m):
        """The surface over each end of a run, in that end's own frame: how far out it stands at each height."""
        V = m.face[0]; s = V[0, :, 0]; out = []
        for x in (0., m.length):
            i = int(np.abs(s - x).argmin()); d, z = V[:m.lip, i, 1], V[:m.lip, i, 2]; out.append(np.interp(np.arange(-1, 4.8, .1), z, d))
        return out

    def test_any_end_meets_any_other(self):
        E = [e for m in self.runs for e in self.ends(m)]
        self.assertLess(max(np.abs(a - b).max() for a in E for b in E), .07)

    def test_the_lap_closes_a_turn(self):
        for m in self.runs[:2]:                     # half a metre past each end the face runs on into the hill
            s = m.face[0][0, :, 0]; self.assertAlmostEqual(float(s.min()), -cliff.LAP, 2); self.assertAlmostEqual(float(s.max()), m.length + cliff.LAP, 2)

    def test_budget_far_and_solids(self):
        for m in self.runs:
            self.assertLessEqual(m.count, cliff.MOST * 1.1); self.assertLess(m.far.count, .3 * m.count); self.assertGreater(len(m.hulls), 0)
            self.assertTrue(all(np.isfinite(r[0]).all() for r in m.merged().values()))

    def test_the_solid_of_rock_is_the_rock_that_is_drawn(self):
        """A block over a bay or past the lip was a floor nobody could see: seven metres square of it on one fort's river cliff."""
        from lite import collide, walked
        cap = cliff.run(self.C, 6, 10, 1.9, seat=0., under=1.5, out=1., back=2.8); rock = cliff.stand(self.C, 7, (2., 1.4), 2., taper=.16, square=.9)
        for m in [*self.runs, cap, rock]:
            drawn = np.concatenate([v[0] for v in m.merged().values()]).astype('f4'); solid = np.concatenate(collide.surface(m.boxes, m.hulls)).astype('f4'); lo, hi = m.bounds()
            g = np.array([[[lo[0]-6, lo[1]-6, 0], [hi[0]+6, lo[1]-6, 0], [hi[0]+6, hi[1]+6, 0]], [[lo[0]-6, lo[1]-6, 0], [hi[0]+6, hi[1]+6, 0], [lo[0]-6, hi[1]+6, 0]]], 'f4')
            placed = [dict(name='rock', drawn=drawn, solid=solid), dict(name='ground', drawn=g, solid=g, earth=True, stair=True)]; top = drawn[walked._up(drawn)[0] > .8].mean(1)
            P, _, _ = walked.report(placed, [(x, lo[1]-2, 0) for x in np.linspace(lo[0], hi[0], 4)]+[tuple(q) for q in top[::5]], skin=walked.DEEP); self.assertGreater(len(P), 50); self.assertEqual(walked.blind(placed, P), [])
            T = drawn; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; k = (np.abs(n[:, 2]) < .5) & (T.mean(1)[:, 2] > .1); Q = T.mean(1)[k]; n = n[k]*(1, 1, 0); n /= np.linalg.norm(n, axis=1)[:, None]
            r = walked._scene(solid).run((Q+n*.6).astype('f4'), (-n).astype('f4'), output=1); self.assertLess(float((r['tfar'] > 1.4).mean()), .03)          # and no way into the rock below a ledge

    def test_corner_turns(self):
        self.assertAlmostEqual(self.runs[2].ends[1][2], radians(60)); self.assertAlmostEqual(self.runs[3].ends[1][2], radians(-60))

    def test_a_falling_end_goes_under(self):
        m = cliff.run(self.C, 6, 8, 5, fall=(0, 6)); V = m.face[0]; self.assertLess(V[m.lip, -1, 2], 0.); self.assertGreater(V[m.lip, 0, 2], 4.5); self.assertLessEqual(m.count, cliff.MOST * 1.1)

    def test_a_cap_dies_on_the_level_it_lies_on(self):
        m = cliff.run(self.C, 6, 5, 1.9, fall=(2.4, 0), seat=0., under=1.5, cover=True); self.assertGreater(float(m.face[0][:m.lip + 1, :, 2].min()), -.6)      # it once hung down past it as a tongue

    def test_a_blank_place_on_a_scan_is_found(self):
        from sheets import cliff as sheet
        g = np.random.default_rng(1); L = 1 + .2 * g.normal(size=(sheet.N, sheet.N)).astype('f4'); L[300:700, 300:700] = 1.; k = sheet.dull(L); self.assertGreater(float(k[450:550, 450:550].min()), .9); self.assertLess(float(k[1200:, 1200:].max()), .05)

    def test_a_blank_place_is_mended_with_sharp_stone(self):
        from sheets import cliff as sheet
        g = np.random.default_rng(1); L = 1 + .2 * g.normal(size=(sheet.N, sheet.N)).astype('f4'); L[300:700, 300:700] = 1.; M, _ = sheet.mended(L, L); self.assertGreater(float(M[350:650, 350:650].std()), .15); self.assertLess(float(sheet.dull(M).max()), .5)

    def test_a_long_piece_moves_its_picture_between_its_ends(self):
        m = cliff.run(self.C, 3, 16., 5.); P, U, *_ = m.merged()[self.C.mat]; x, u = P.reshape(-1, 3)[:, 0], np.mod(U.reshape(-1, 2)[:, 0], 1); front = lambda a, b: np.unique(np.round(np.mod(u - x / cliff.TILE[0], 1)[(x > a) & (x < b)], 1))
        self.assertLess(len(front(0, .3)), len(front(3, 13)))

    def test_a_thin_top_never_comes_out_on_the_far_side(self):
        from dataclasses import replace
        C = replace(self.C, setback=1.3, block=.8)
        for seed in range(4):
            V = cliff.stand(C, seed, (1.4, 1.1), 6., taper=.3, crown=.55, seat=1.).face[0]; V = V[:len(V) * 3 // 5]; n = V.shape[1]; a = np.arange(n) * 2 * np.pi / n; self.assertGreater(float((V[..., 0] * np.cos(a) + V[..., 1] * np.sin(a)).min()), .05)

    def test_blocks(self):
        for seed in range(3):
            m = cliff.boulder(self.C, seed, 1.2); self.assertLessEqual(m.count, 360); self.assertGreater(len(m.hulls), 0); self.assertGreater(m.seat, .2)

    def test_a_row_of_the_shared_sheet_keeps_its_place(self):
        from lite.mesh import Mesh
        from sheets.cliff import ROWS
        m = Mesh(); P = np.array([[[0, 0, 0], [3, 0, 0], [3, 3, 0]], [[0, 0, 0], [3, 3, 0], [0, 3, 0]]], float); cliff.lay(m, 'rubble', P, P[..., 0], P[..., 1], (1., 1., 1.), np.broadcast_to((0, 0, 1.), P.shape)); v = 1 - m.merged()['cover'][1][..., 1]
        self.assertGreaterEqual(float(v.min()), ROWS['rubble'][0]); self.assertLessEqual(float(v.max()), ROWS['rubble'][1])
        a = m.merged()['cover'][0]; self.assertAlmostEqual(float(np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1).sum() / 2), 9., 3)

    def test_a_root_takes_one_tone_or_a_colour_a_point(self):
        from lite.mesh import Mesh
        X = [(0, 0, 0), (0, 0, 1.), (0, .1, 2.)]; many = np.array([(1., .5, .2), (.8, .5, .2), (.2, .5, .9)])
        for col, want in ((.7, (.7, .7, .7)), ((.2, .6, .9), None), (many, many)):
            m = Mesh(); cliff.tube(m, X, .1, col=col); c = m.merged()['cover'][2]; self.assertEqual(c.shape[-1], 3)
            if want is not None: self.assertEqual({tuple(k) for k in np.round(np.asarray(c, float).reshape(-1, 3), 2)}, {tuple(k) for k in np.round(np.atleast_2d(want), 2)})

    def test_a_slim_tip_does_not_squeeze_its_sheet(self):
        m = cliff.stand(self.C, 9, (6, 5), 22., taper=.7, crown=.2, h=.2, tris=2500); P, UV = m.merged()['stone'][:2]; mid = P.mean(1)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(n, axis=1); tip = (mid[:, 2] > 17) & (area > .02); e, f = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]
        wide = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) * cliff.TILE[0] * cliff.TILE[1] / area      # sheet laid on a square metre of rock
        self.assertGreater(tip.sum(), 20); self.assertLess(float(np.average(wide[tip], weights=area[tip])), 1.6)


if __name__ == '__main__':
    unittest.main()
