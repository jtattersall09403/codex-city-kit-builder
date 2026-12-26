"""Corner shade: a buried corner does not darken the wall above it."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite import shade  # noqa: E402
from lite.mesh import Mesh  # noqa: E402


class Shade(unittest.TestCase):
    def test_a_corner_under_a_bank_draws_no_dark_up_the_wall(self):
        """A tower's foot went down behind a stair, and two dark wedges ran five metres up its wall."""
        wall, bank = Mesh(), Mesh(); wall.quad('plaster', (-3, 0, 0), (3, 0, 0), (3, 0, 8), (-3, 0, 8)); bank.box('setts', (0, -4, -1), (12, 8.2, 3)); P = {'wall': wall, 'bank': bank}
        shade.place(P, [('wall', (0, 0, 0), 0., 1., ''), ('bank', (0, 0, 0), 0., 1., '')]); C = wall.merged()['plaster']; low = np.asarray(C[0]).reshape(-1, 3)[:, 2] < .1; c = np.asarray(C[2]).reshape(-1, 3)[:, 1]
        self.assertGreater(c[low].min(), .75*c[~low].max())

    def test_a_corner_in_the_open_is_left_as_it_was(self):
        P = np.array([[0, 0, .5], [2, 0, 3.]]); N = np.array([[0, -1., 0]]*2); o = np.array([.4, .8]); self.assertEqual(shade.risen(None, P, N, o, 5., .06).tolist(), o.tolist())


if __name__ == '__main__': unittest.main()
