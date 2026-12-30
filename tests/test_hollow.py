"""The carver of hollows: ends of one width meet point for point, and furniture gets level ground."""
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip('skimage')
pytest.importorskip('fast_simplification')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import hollow  # noqa: E402


def way(seed):
    H = hollow.Hollow((-3.5, -4, -2), (7.5, 4, 5.5), hollow.Rock(seed=seed), h=.25)
    H.port((0, 0, 0), (-1, 0), 'walk').port((4, 0, 0), (1, 0), 'walk').way([(0, 0, 0), (2, 0, 0), (4, 0, 0)], 'walk')
    return H, H.cut(900)


def test_two_pieces_meet_on_one_ring():
    for seed in (1, 2):
        H, V = way(seed)
        for p in H.ports:
            ring = H.ring(p)
            on = np.abs(V.V[:, 0]-p[0][0]) < 1e-6
            assert on.sum() > 12
            a, b = ring, np.roll(ring, -1, 0)
            d = min_to_ring(V.V[on], a, b)
            assert d.max() < .02


def min_to_ring(P, a, b):
    t = np.clip(((P[:, None]-a)*(b-a)).sum(-1)/((b-a)**2).sum(-1), 0, 1)
    return np.linalg.norm(P[:, None]-(a+t[..., None]*(b-a)), axis=-1).min(1)


def test_a_pad_is_level():
    H = hollow.Hollow((-6, -6, -3), (6, 6, 6), hollow.Rock(seed=3), h=.25)
    H.room((0, 0, 0), (4, 4), 3.5, bed=lambda x, y: .15*x)
    H.pad(1., 0., 1.4, 1.2)
    H.cut(3000)
    z = [H.drop((1+x, y, 1.5)) for x in (-.7, 0, .7) for y in (-.7, 0, .7)]
    assert np.ptp(z) < .06
