"""The previews draw a sheet laid twice from both its sides."""
import numpy as np
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/'kits/core'))
from lite.show import parted


def test_a_sheet_laid_twice_is_parted_and_a_single_one_stays():
    a = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0.]]); T = np.stack([a, a[::-1], a+[5, 0, 0]]); P = parted(T)
    assert np.allclose(P[0, :, 2], .0015) and np.allclose(P[1, :, 2], -.0015) and np.allclose(P[2], T[2])
