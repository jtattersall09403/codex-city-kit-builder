"""A carved rock is a game mesh: near its triangle count, coloured, open only under the ground, with solids to stand on."""
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip('fast_simplification'); pytest.importorskip('skimage')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite.rock import carve


def test_a_boulder():
    m = carve(112, [((0, 0, .45), (1.35, 1.05, .95))], 380, depth=.6, worn=.38, rough=.08, sides=13)
    P, UV, C, N = m.merged()['rock']
    assert 300 < len(P) < 420 and m.far.count < 100 and len(m.hulls) == 1
    assert np.allclose(np.linalg.norm(N, axis=-1), 1, atol=1e-3) and C.min() >= .12
    n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); assert (n*(P.mean(1)-[0, 0, .3])).sum() > 0             # it faces outward
    assert .8 < m.top < 1.8 and P[..., 2].min() >= -.75
