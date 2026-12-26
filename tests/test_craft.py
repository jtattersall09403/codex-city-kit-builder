"""The making of made things: every face looks outward, grain follows the member, heads are seated, costs are as written."""
import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
pytest.importorskip('mapbox_earcut')
from lite import craft, hoist, weather
from lite.mesh import Mesh

W = craft.Stock('wood', dict(beam0=(.5, .65), end=(.875, 1.)), 2.)
I = craft.Stock('metal', dict(a=(.01, .49)), 1., 'iron')
F = craft.Stock('fibre', dict(rope=(.9, .93)), 2.)


def outward(m, middle):
    """Share of triangles whose face and normals both look away from the nearest point of the piece's own middle line."""
    good = []
    for rows in m.parts.values():
        for P, _, _, N in rows:
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            c = P.mean(1)
            good += list((np.sum(n * (c - middle(c)), 1) > 0) & (np.sum(n * N.mean(1), 1) > 0))
    return np.mean(good)


@pytest.mark.parametrize('b', [(0, 0, 3.), (3., 0, 0), (1., 2., 1.5), (-2., .3, -1.)])
def test_member(b):
    m = Mesh()
    craft.member(m, (0, 0, 0), b, .2, .24, W, 'beam0')
    assert m.count == 28
    b = np.array(b, float)
    assert outward(m, lambda c: np.clip(c @ b / (b @ b), .1, .9)[:, None] * b) == 1
    for P, UV, _, _ in m.parts['wood'][:8]:                 # U runs along the timber, a metre for a metre
        along = np.ptp(P.reshape(-1, 3) @ craft.unit(b))
        if along > .5:
            assert np.ptp(UV[..., 0]) * 2 == pytest.approx(np.linalg.norm(b), rel=.01)
    P = np.concatenate([r[0].reshape(-1, 3) for r in m.parts['wood']])
    f, r, q = craft.frame((0, 0, 0), b)
    assert np.ptp(P @ r) == pytest.approx(.2, abs=1e-6) and np.ptp(P @ q) == pytest.approx(.24, abs=1e-6)


def test_bindings_stand_proud_and_heads_are_seated():
    m = Mesh()
    craft.hoop(m, (0, 0, 1), (0, 0, 1), .2, .2, .1, I, 'a')
    P = np.concatenate([r[0].reshape(-1, 3) for r in m.parts['metal']])
    assert m.count == 24 and .108 < np.abs(P[:, 0]).max() < .125
    assert outward(m, lambda c: c * (0, 0, 1) * 0 + np.array([0, 0, 1.])) > .99
    m = Mesh()
    craft.pin(m, (0, -.11, 1), (0, .11, 1), .02, I, 'a')
    P = np.concatenate([r[0].reshape(-1, 3) for r in m.parts['metal']])
    assert m.count == 36 and .10 < np.abs(P[:, 1]).min() < .11 < np.abs(P[:, 1]).max()
    assert outward(m, lambda c: np.sign(c[:, 1:2]) * np.array([[0, .10, 0]]) + (0, 0, 1)) == 1


def test_rope_chain_lashing_and_turned_work():
    path = craft.smooth_path([(0, 0, 0), (0, 0, 2), (1, 0, 2.5)], .3)
    m = Mesh()
    craft.rope(m, path, .02, F)
    assert m.count == 12 * (len(path) - 1) + 8
    q = np.array(path)
    assert outward(m, lambda c: q[np.argmin(np.linalg.norm(c[:, None] - q[None], axis=2), 1)]) > .85
    m = Mesh()
    craft.lashing(m, (0, 0, 0), (0, 0, 1), .2, .2, 3, .015, F)
    assert m.count == 144 and outward(m, lambda c: c * (0, 0, 1)) == 1
    m = Mesh()
    craft.turns(m, (0, 0, 1), (0, 0, 1), .2, .24, 5, .015, F)
    assert m.count == 16 * 5 and outward(m, lambda c: c * (0, 0, 1)) == 1
    P = np.concatenate([r[0].reshape(-1, 3) for r in m.parts['fibre']])
    assert np.ptp(P[:, 2]) == pytest.approx(.15, abs=1e-6) and np.abs(P[:, :2]).min(0).min() > .1          # stands off the timber
    m = Mesh()
    n = craft.chain(m, [(0, 0, 0), (0, 0, -1)], I, 'a')
    assert m.count == 48 * n
    for i in range(n):                                      # outward from the bar of each link, not from its middle
        P, N = m.parts['metal'][i][0], m.parts['metal'][i][3]
        assert (np.sum(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1), 1) > 0).all()
    V = np.concatenate([r[0] for r in m.parts['metal'][:1]])
    assert np.einsum('ij,ij->i', V[:, 0] - V.mean((0, 1)), np.cross(V[:, 1] - V.mean((0, 1)), V[:, 2] - V.mean((0, 1)))).sum() > 0      # a closed skin the right way out has a volume above nothing
    m = Mesh()
    craft.turned(m, (0, 0, 0), (1, 0, 0), [(0, .1), (.1, .15), (.2, .1)], I, 'a', 8)
    assert outward(m, lambda c: np.array([.1, 0, 0])) == 1


def test_ironwork_lies_on_its_work_and_shows_its_own_edges():
    from lite import ironwork
    S = craft.Stock('metal', dict(plate=(.0, .25), strap=(.26, .37), bar=(.38, .45), worn=(.46, .5)), .5, 'iron', whole=('strap', 'bar'))
    m = Mesh()
    ironwork.strap(m, (0, 0, 1), (.6, 0, 1), (0, -1, 0), .08, .04, S)
    assert m.count == 6
    P, UV = [np.concatenate([r[i].reshape(-1, k) for r in m.parts['metal']]) for i, k in ((0, 3), (1, 2))]
    assert P[:, 1].min() == pytest.approx(-.006) and 0 < P[:, 1].max() < .004                  # thick, and seated in the board
    assert 1 - UV[:, 1].max() == pytest.approx(.26) and 1 - UV[:, 1].min() == pytest.approx(.37)            # edge to edge of its row
    ironwork.hinge(m, (0, 0, 1), (.6, 0, 1), (0, -1, 0), .08, .04, S, [(0, -.02), (.06, 0), (0, .02)], rivets=(S, 'worn', .008, .15))
    ironwork.ring(m, (0, 0, 1), (0, -1, 0), .05, .007, S)
    for rows in m.parts.values():
        for P, _, _, N in rows:
            assert (np.sum(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1), 1) > 0).all()
    m = Mesh()
    craft.member(m, (0, 0, 0), (0, 0, 1), .02, .02, S, 'bar', arris=.002)
    assert m.count == 28                                    # a metal bar is closed at both ends


def test_weather_falls_where_it_belongs():
    c = weather.Climate(damp=1.2, foot=.6, runs=0, patch=0, bleach=0)
    P = np.array([[0, 0, .05], [0, 0, 4.]])
    N = np.array([[0, -1., 0]] * 2)
    k = weather.factor(P, N, c)
    assert k[0].mean() < .75 and k[1].mean() > .97
    k = weather.factor(P + (0, 0, 1), N, c, fires=[(0, 0, .8, 1.)], indoors=True)
    assert k[0].mean() < k[1].mean()
    assert weather.factor(P, N, c, 'metal')[0].mean() > weather.factor(P, N, c, 'plaster')[0].mean()
    assert len(weather.cuts(c, 0, 5)) == 2


def test_a_rope_runs_at_a_tangent_and_round_the_outside_of_its_wheels():
    head, tip, low = np.array([0, 0, 5.]), np.array([4., 0, 6.]), np.array([4., 0, 2.])
    way = np.array(hoist.reeve([(-1, 0, 1), (head, .2, 1), (tip, .3, 1), (low, .15, 1), (3.8, 0, 5.6)], (0, 1, 0)))
    for c, r in ((head, .2), (tip, .3), (low, .15)):
        d = np.linalg.norm(way - c, axis=1)
        assert d.min() == pytest.approx(r, abs=1e-6) and (np.abs(d - r) < 1e-6).sum() >= 3
        mid = (way[1:] + way[:-1]) / 2
        assert np.linalg.norm(mid - c, axis=1).min() > r * .95           # never cuts through the wheel
    near = way[np.linalg.norm(way - head, axis=1) < .21]
    assert near[:, 2].max() > 5.15                                       # over the head wheel
    near = way[np.linalg.norm(way - low, axis=1) < .16]
    assert near[:, 2].min() < 1.88 and np.abs(way[:, 1]).max() < 1e-9    # and under the block


def test_working_gear_faces_outward():
    for f in (lambda m: hoist.ring(m, (0, 0, 0), (0, 1, 0), 1., .1, .1, I, 'a'), lambda m: hoist.sheave(m, (0, 0, 0), (0, 1, 0), .2, .1, I, 'a'),
              lambda m: hoist.plate(m, (0, 0, 0), (0, 1, 0), hoist.oval(.3, .4), .02, I, 'a'), lambda m: hoist.hook(m, (0, 0, 0), .1, .02, I, 'a'),
              lambda m: craft.bent(m, [(0, 0, 0), (1, 0, .1), (2, 0, .5)], .2, .3, W, 'beam0')):
        m = Mesh()
        f(m)
        T = np.concatenate([r[0] for v in m.parts.values() for r in v])
        N = np.concatenate([r[3] for v in m.parts.values() for r in v])
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        assert (np.sum(n * N.mean(1), 1) > -1e-12).all()
        c = T.mean((0, 1))
        assert np.einsum('ij,ij->i', T[:, 0] - c, np.cross(T[:, 1] - c, T[:, 2] - c)).sum() > 0


@pytest.mark.parametrize('sides', [4, 5, 6, 7, 10])
def test_the_grain_runs_up_a_round_pole_at_its_own_size(sides):
    m = Mesh()
    craft.turned(m, (0, 0, 0), (0, 0, 1), [(0, .1), (9.5, .08)], W, 'beam0', sides=sides)
    for P, UV, _, _ in m.parts['wood']:
        for p, uv in zip(P, UV):
            if np.ptp(p[:, 2]) < 1:       # an end: its rings, from the end row
                assert (1-uv[:, 1] >= .875).all()
                continue
            i, j = np.argsort(p[:, 2])[[0, -1]]
            assert abs(uv[i, 0]-uv[j, 0])*2 == pytest.approx(9.5, rel=.01)
            q = sorted(range(3), key=lambda k: p[k, 2])
            a, b = (q[0], q[1]) if p[q[1], 2] < 1 else (q[1], q[2])       # the side of the ring
            across = abs(uv[a, 1]-uv[b, 1])*2/np.linalg.norm(p[a]-p[b])
            assert .5 < across < 1.8, across


def test_the_picture_runs_round_a_wheel():
    m = Mesh()
    craft.turned(m, (0, 0, 0), (0, 0, 1), [(0, .4), (.1, .4)], W, 'beam0', sides=10)
    P, UV = (np.concatenate([r[k] for r in m.parts['wood']]) for k in (0, 1))
    side = np.ptp(P[:, :, 2], axis=1) > .05
    assert np.ptp(UV[side][..., 0]) > 1
