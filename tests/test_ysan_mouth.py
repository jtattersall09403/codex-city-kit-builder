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


if __name__ == "__main__":
    unittest.main()
