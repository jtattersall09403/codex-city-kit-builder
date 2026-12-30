"""The shared forms and sheets that came from the identity kits, on arrangements no kit uses."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import beasts, clay, cover, craft, hull, strand  # noqa: E402
from lite.mesh import Mesh  # noqa: E402
from sheets import beast, fibre, glass, hide, masonry, net, plaster, root, sand, stains, stone, wild, wood  # noqa: E402

F, W = fibre.stock('F'), craft.Stock('W', wood.rows(), 2.)
faces = lambda m, k=None: np.concatenate([np.asarray(q[0]).reshape(-1, 3, 3) for n, r in m.parts.items() if k in (None, n) for q in r])
ways = lambda T: np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])


def hut():
    """A leaning hut nobody has built: a round wall with one door."""
    b = clay.Clay(seed=17)
    b.add(clay.drum((3., -2.), 2.6, 0, 2.6))
    b.dig(clay.door((3., -4.6), 0., 1.3, 2., 1.4))
    b.chart(clay.Round((3., -2.), 2.6))
    return b


def test_a_cut_follows_the_line():
    T = np.random.default_rng(1).uniform(-1, 1, (300, 3, 3))
    A, _, _, hold = clay.cut(T, T, T, lambda C, n: C[:, 0] > .2)
    area = lambda X: np.linalg.norm(ways(X), axis=1).sum()
    assert abs(area(A)-area(T)) < 1e-6*area(T) and (A[hold][..., 0] > .15).all() and (A[~hold][..., 0] < .25).all()


def test_a_painted_band_stops_at_a_door():
    b = hut()
    b.band(clay.Round((3., -2.), 2.6, reach=.7), 1.2, .5, (0., .12), 'Band')
    P = faces(b.skin(Mesh(), 5000, 'Mud', h=.12), 'Band')
    C = P.mean(1)
    assert len(P) and P[..., 2].min() > 1.18 and P[..., 2].max() < 1.72
    assert not ((np.abs(C[:, 0]-3.) < .6) & (C[:, 1] < -3.5)).any()


def test_a_stain_lies_on_the_skin():
    b = hut()
    b.mark((5.6, -2., 1.2), (1., 0, 0), .5, .5, 'hands-red')
    P = faces(b.skin(Mesh(), 5000, 'Mud', h=.12), 'Stains').reshape(-1, 3)
    assert len(P) and np.abs(P[:, 1]+2).max() < .27 and (np.abs(b.field(P)) < .06).all()


@pytest.mark.parametrize('side', [1, -1])
def test_a_skin_looks_the_way_it_is_told(side):
    m, ball = Mesh(), lambda u, t: np.array([math.cos(u*6.28)*math.cos(t*1.5), math.sin(u*6.28)*math.cos(t*1.5), math.sin(t*1.5)])
    cover.skin(m, ball, F, 'mat', lambda u, t: side*ball(u, t), wide=.3, high=.3)
    T = faces(m)
    assert (side*(ways(T)*T.mean(1)).sum(1) > 0).mean() > .98


def test_bundles_bones_and_withies_are_closed_round_their_line():
    line = [(0, 0, 0), (.4, 0, 2.), (1.6, 0, 3.4)]
    for lay in (lambda m: cover.bundle(m, line, .17, F, rope=0), lambda m: beasts.bone(m, line, [.2, .15, .08], beast.stock('B')), lambda m: strand.wand(m, line, .05, F)):
        m = Mesh()
        lay(m)
        T = faces(m)
        P = np.array(line, float)
        t = [np.clip(((T.mean(1)-a) @ (b-a))/((b-a) @ (b-a)), 0, 1)[:, None]*(b-a)+a for a, b in zip(P, P[1:])]
        off = np.stack([T.mean(1)-q for q in t])
        near = np.take_along_axis(off, np.linalg.norm(off, axis=-1).argmin(0)[None, :, None], 0)[0]
        assert ((ways(T)*near).sum(1) > 0).mean() > .9


def test_a_hull_and_its_deck_are_cut_from_one_set_of_lines():
    L = hull.Lines(11., 4.2, 2.4)
    out, floor = Mesh(), Mesh()
    hull.planking(out, L, W, holes=[hull.Hole(1, -1., .2, .9, 2.)])
    A = hull.deck(floor, L, W, 1.1)
    P = faces(floor, 'W').reshape(-1, 3)
    assert (np.abs(P[:, 1]) <= L.half(np.clip(P[:, 0], -5.5, 5.5), np.full(len(P), 1.1))+.02).all() and A.area > 20
    C = faces(out).mean(1)
    assert not ((C[:, 1] > .5) & (C[:, 0] > -.9) & (C[:, 0] < .1) & (C[:, 2] > 1.) & (C[:, 2] < 1.9)).any()          # the hole is open


SHEETS = dict(beast=lambda: beast.beast(n=512), bone=beast.bone, hide=lambda: hide.hide(n=512), laced=lambda: hide.laced(256), panels=lambda: hide.panels(n=512), sand=lambda: sand.sand(512), net=lambda: net.net(256), stains=lambda: stains.stains(n=512),
              silk=glass.silk, curled=lambda: masonry.curled(n=512), coiled=lambda: plaster.coiled(n=512), carved=stone.hide, shell=lambda: wild.shell(512), mould=lambda: wild.mould(512), river=lambda: wild.river_stone(256), leaf=lambda: wild.leaf(256),
              shine=wild.shine, wicker=lambda: root.wicker(256), sap=lambda: root.sap(256), strand=lambda: root.strand(256), heart=lambda: root.heart(256), cap=lambda: root.cap(256))


@pytest.mark.parametrize('name', SHEETS)
def test_a_sheet_is_whole(name):
    r = SHEETS[name]()
    n = r[0].shape[0]
    assert r[0].shape == (n, n, 3) and r[1].shape == (n, n)
    assert all(np.isfinite(x).all() for x in r if isinstance(x, np.ndarray)) and 0 <= r[0].min() and r[0].max() <= 1 and .01 < r[0].mean() < .9


def test_fieldstone_lies_wider_than_it_is_high():
    def long(flat):
        who = masonry._slabs(3, 30, 256, 0., flat, 2)[0]
        return np.mean([np.ptp(x)/np.ptp(y) for y, x in (np.nonzero(who == k) for k in range(30)) if len(x) and max(np.ptp(x), np.ptp(y)) < 200])
    assert long(2.) > 1.5*long(1.)


def test_the_soil_sheets_are_whole_and_dark_where_they_should_be():
    from sheets import soil
    C, H, s, metres, _ = soil.dug(n=1024)
    assert C.shape == (1024, 1024, 3) and np.isfinite(C).all() and .03 < C.mean() < .2 and H.std() > .002 and metres == 4.
    C, H, s, metres, _, g = soil.mould(n=1024)
    assert .05 < (g.max(-1) > .02).mean() < .6 and g.max() <= 1
