"""The giant's mouth from inside: what a player at standing height sees between the stones is stone, never the dark packing and never the day."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"cities"/"ysan"), str(ROOT/"kits"/"core"), str(ROOT/"tools")]
import open_space as S

EYES = [(x, y, 2.69) for y in (7.2, 5.5, 4, 2.5, 1, -.5, -2, -3.5, -4.6) for x in (-.8, .6)]+[(-2.05, y, z+1.6) for y, z in ((-3., 1.35), (-2., 2.3), (-1.2, 3.1))]
RAYS = 20000
STAIR = ((-3.2, 1.35), (-2.9, 1.5), (-2.5, 1.8), (-2., 2.3), (-1.6, 2.7), (-1.2, 3.1), (-.7, 3.7), (-.5, 3.8), (-.1, 3.9))


def seen(P, eyes=EYES):
    """For each eye: the share of its view that is unlit packing (colour .14 throughout), and the rays that leave through stone deeper than a joint."""
    import head
    T, dark = [], []
    for name in ("Head", "HeadHall", "HeadLife", "HeadSteps"):
        for q in (P[name].merged().values() if name in P else ()):
            T.append(np.asarray(q[0]).reshape(-1, 3, 3))
            dark.append((np.abs(np.asarray(q[2]).reshape(len(T[-1]), -1)-.14) < .004).all(1))
    T, dark = np.concatenate(T), np.concatenate(dark)
    D = np.random.default_rng(1).normal(size=(RAYS, 3))
    D /= np.linalg.norm(D, axis=1)[:, None]
    s, out = S._scene(T), []
    for e in np.asarray(eyes, float):
        a, _ = S._cast(s, np.repeat(e[None], RAYS, 0), D)
        w = np.array([head.whole(e+d*np.arange(0, 14, .05)[:, None]).min() for d in D[a < 0][::4]])
        out.append((dark[a[a >= 0]].sum()/RAYS, int((w < -.10).sum())))
    return np.array(out)


class Mouth(unittest.TestCase):
    def test_no_black_slit_and_no_day_between_the_stones(self):
        try:
            import models
            P = models.pieces(["head", "life"])
        except (ImportError, FileNotFoundError) as e:
            self.skipTest(f"the models are not made here: {e}")
        r = seen(P)
        self.assertEqual(0, r[:, 1].sum(), "daylight through the stone")
        self.assertLess(r[:, 0].max(), .001, "dark packing in view")

    def test_what_is_seen_from_the_stair_and_the_open_eye_is_finished(self):
        """No hide cut off on the way out, no stone drawn out into stripes, and no face seen from its back."""
        try:
            import models
            P = models.pieces(["head"])
        except (ImportError, FileNotFoundError) as e:
            self.skipTest(f"the models are not made here: {e}")
        import head
        T, U, hide = [], [], []
        for name in ("Head", "HeadHall"):
            for mat, q in P[name].merged().items():
                T.append(np.asarray(q[0]).reshape(-1, 3, 3))
                U.append(np.asarray(q[1]).reshape(-1, 3, 2))
                hide += [mat == "YsaScale"]*len(T[-1])
        T, U, hide = np.concatenate(T), np.concatenate(U), np.array(hide)
        a, b = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]
        n = np.cross(a, b)
        big = np.linalg.norm(n, axis=1)[:, None]
        x = a/np.linalg.norm(a, axis=1)[:, None]
        y = np.cross(n/big, x)
        E = np.stack([np.stack([(a*x).sum(1), (a*y).sum(1)], 1), np.stack([(b*x).sum(1), (b*y).sum(1)], 1)], 1)
        k = np.linalg.svd(np.linalg.pinv(E) @ np.stack([U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]], 1), compute_uv=False)
        drawn = k[:, 0] > 3*np.maximum(k[:, 1], 1e-9)
        D = np.random.default_rng(2).normal(size=(RAYS, 3))
        D /= np.linalg.norm(D, axis=1)[:, None]
        s = S._scene(T)
        for e in [(x_, y_, z+1.6) for y_, z in STAIR for x_ in (-2.3, -1.9)]+[(-2.9, .1, 5.6)]:
            i, t = S._cast(s, np.repeat(np.array(e)[None], RAYS, 0), D)
            on = i >= 0
            H = np.array(e)+D*np.where(on, t, 0)[:, None]
            way = on & (H[:, 2] > 3.6) & ((head.socket(H) < .45) | (H[:, 0] < -2.75))
            back = on & ((n[i]*D).sum(1) > .05*big[i, 0]) & (head.socket(H) < .45)
            for what, k_ in (("hide", way & hide[i] & (head.socket(H) < .3)), ("stripes", way & drawn[i]), ("backs", back)):
                self.assertLess(k_.sum()/RAYS, .002, f"{what} in view from {e}")

    def test_the_ropes_and_weed_lie_on_the_raised_stone(self):
        """No rope ends in the air over the block and no weed hangs clear of it."""
        import haul
        from scipy.spatial import ConvexHull
        M = haul.raised().merged()
        stone = np.asarray(M["YsaSea"][0]).reshape(-1, 3)
        E = ConvexHull(stone).equations
        F = np.concatenate([np.asarray(q[0]).reshape(-1, 3) for k, q in M.items() if "Fibre" in k])
        F = F[(F[:, 2] > .6) & (np.abs(F[:, 0]) < 1.2)]
        self.assertGreater(len(F), 100)
        self.assertLess((F @ E[:, :3].T+E[:, 3]).max(), .09)

    def test_no_picture_is_taken_from_inside_the_stone(self):
        import ast
        import head
        import plan
        views = ast.parse((ROOT/"cities"/"ysan"/"look.py").read_text())
        V = next(n.value for n in views.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "VIEWS")
        h = plan.HEAD
        c, s = np.cos(h[2]), np.sin(h[2])
        for w in V.keywords:
            d = np.array(ast.literal_eval(w.value)[0])-[h[0], h[1], h[3]]
            self.assertGreater(head.whole(np.array([[c*d[0]+s*d[1], c*d[1]-s*d[0], d[2]]]))[0], .1, w.arg)


if __name__ == "__main__":
    unittest.main()
