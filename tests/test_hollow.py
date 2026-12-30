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


def test_a_tunnel_under_open_ground_has_a_floor_of_its_own():
    H = hollow.Hollow((-6, -6, -5.6), (6, 6, 1), hollow.Rock(seed=4), h=.25).sky(lambda x, y: 0*x-.6)
    H.port((-5.6, 0, -4.), (-1, 0), 'walk').port((5.6, 0, -4.), (1, 0), 'walk').way([(-5.6, 0, -4.), (0, 0, -4.), (5.6, 0, -4.)], 'walk').shaft((-3.5, 0), 1., -4., 1.)
    V = H.cut(4000)
    solids = [h for m in V.meshes('rock').values() for h in m.hulls]
    tops = [h[:, 2].max() for h in solids if 0. < h[:, 0].mean() < 3. and abs(h[:, 1].mean()) < 1.]
    assert any(-4.4 < z < -3.5 for z in tops), 'the tunnel is a hole'
    assert any(-1. < z < -.1 for z in tops), 'the ground over it is a hole'


def test_nothing_hangs_past_an_open_end():
    H = hollow.Hollow((-6, -5, -3), (10, 5, 6), hollow.Rock(seed=5), h=.25)
    H.port((0, 0, 0), (-1, 0), 'walk').port((4, 0, 0), (1, 0), 'walk').way([(0, 0, 0), (2, 0, 0), (4, 0, 0)], 'walk')
    V = H.cut(900)
    assert V.V[V.T].mean(1)[:, 0].min() > -.8 and V.V[V.T].mean(1)[:, 0].max() < 4.8


@pytest.mark.parametrize("make", ("way", "shelf"))
def test_a_long_slope_has_no_step(make):
    """A line is carved by lengths; where one length ends the floor goes on as it was."""
    H = hollow.Hollow((-2, -4, -3), (22, 4, 11), hollow.Rock(out=0., join=0., rough=0., sway=0.), h=.2)
    line = [(0, 0, 6.), (10, 0, 3.), (20, 0, 0.)]
    H.way(line, (3., 3.)) if make == "way" else H.way(line, (5., 6.)).shelf([(x, y, z+.6) for x, y, z in line], 2.4, thick=.8)
    H.cut(4000)
    z = np.array([H.drop((x, 0., 7.6-.3*x)) for x in np.arange(2., 18., .4)])
    assert np.abs(np.diff(z)).max() < .3
