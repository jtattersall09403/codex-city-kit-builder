"""A sheet doubled back to back is drawn, and nothing else in the preview moves."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite.show import stand_apart

SHEET = np.array([[[0, 0, 0], [1, 0, 0], [0, 1, 0]]], float)


def test_two_backs_in_one_place_stand_a_hair_apart():
    P = stand_apart(np.concatenate((SHEET, SHEET[:, ::-1])))
    assert np.allclose(P[0, :, 2], .001) and np.allclose(P[1, :, 2], -.001)


def test_a_single_sheet_a_copy_of_it_and_a_thin_board_stay():
    for P in (SHEET, np.concatenate((SHEET, SHEET)), np.concatenate((SHEET, SHEET[:, ::-1]-[0, 0, .02]))):
        assert np.allclose(stand_apart(P), P)


def test_a_pair_at_the_edge_of_a_cell_is_still_a_pair():
    """Thorn's west gate showed a white slit that is not in its file: three numbers added in another order end in another digit."""
    r = np.random.default_rng(3); P = r.uniform(-9, 9, (4000, 3, 3)); P -= (P.mean(1)-np.rint(P.mean(1)/.002)*.002+.001)[:, None]
    both = stand_apart(np.concatenate((P, P[:, ::-1]))); assert np.linalg.norm(both-np.concatenate((P, P[:, ::-1])), axis=2).min() > .0008
