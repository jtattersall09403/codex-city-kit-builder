"""Hewn timber, turned work and wandering thatch: closed, facing outward, inside their cost, and nothing changes for a stock that does not ask."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'tools')]
import solved as S  # noqa: E402
from lite import cover, craft, joinery as J, mesh, reed  # noqa: E402
from sheets import fibre, wood  # noqa: E402

OLD, NEW = (craft.Stock('w', wood.rows(), 2., hewn=h) for h in (0., 1.))
Z = np.array([0, 0, 1.])


def tris(m): return np.concatenate([p[0] for v in m.parts.values() for p in v])
def volume(T): return float(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum()/6)


def test_planed_timber_is_what_it_was():
    m = mesh.Mesh(); craft.member(m, (0, 0, 0), (0, 0, 2), .2, .2, OLD, 'beam0'); T = tris(m); assert len(T) == 28
    n = mesh.Mesh(); craft.member(n, (0, 0, 0), (0, 0, 2), .2, .2, NEW, 'beam0', arris=0); assert len(tris(n)) == 12          # and what is never seen close stays cheap


@pytest.mark.parametrize('end', [(0, 0, 3), (2.5, 0, 0), (1, 1.5, .7)])
def test_a_hewn_beam_is_closed_and_near_its_size(end):
    m = mesh.Mesh(); craft.member(m, (0, 0, 0), end, .2, .24, NEW, 'beam0'); T = tris(m); L = np.linalg.norm(end); assert len(T) <= 130 and .82*.2*.24*L < volume(T) < 1.06*.2*.24*L
    assert abs(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]).sum(0)).max() < 2e-3          # closed: its faces' areas cancel


@pytest.mark.parametrize('kind', J.FINIALS)
def test_a_finial_stands_closed_and_outward(kind):
    m = mesh.Mesh(); J.finial(m, (1, 2, 3), Z, NEW, kind, .1, .4, lobes=6); T = tris(m)-[1, 2, 3]; assert volume(T) > 0 and abs(T[..., 2].max()-.4) < 1e-6 and len(T) < 480


@pytest.mark.parametrize('kind', J.BRACKETS)
@pytest.mark.parametrize('out', [(1, 0, 0), (0, -1, 0), (-.6, .8, 0)])
def test_a_bracket_faces_outward_whichever_way_it_looks(kind, out):
    m = mesh.Mesh(); J.bracket(m, (0, 0, 2), out, NEW, .5, .6, kind=kind); T = tris(m); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); s = np.cross(out, Z); c = T.mean(1) @ s
    flat = abs(n @ s) > .99*np.linalg.norm(n, axis=1); assert flat.any() and ((n @ s)[flat]*c[flat] > 0).all() and (n[~flat] @ Z < 1e-3).sum() >= .9*(~flat).sum()-len(J.BRACKETS[kind])


@pytest.mark.parametrize('kind', J.MOULDINGS)
def test_a_moulding_shows_its_face(kind):
    m = mesh.Mesh(); J.moulding(m, [(0, 0, 0), (2, 0, 0)], NEW, kind, .1, out=(0, -1, 0)); T = tris(m); assert volume(T-np.array([1, 0, 0])) > 0


@pytest.mark.parametrize('kind', [*J.BALUSTERS, 'cut', 'sticks'])
def test_a_balustrade_goes_up_a_stair(kind):
    m = mesh.Mesh(); J.balustrade(m, (0, 0, 0), (1.5, 0, .9), NEW, kind); T = tris(m); assert 300 < len(T) < 2400 and T[..., 2].max() > 1.9


def test_thatch_steps_until_its_stock_says_coat():
    P = [(0, 0), (5, 0), (5, 3.6), (0, 3.6)]; n = {}
    for c in (False, True): m = mesh.Mesh(); top = cover.thatch_roof(m, P, 2., lambda d: d, fibre.stock('f', c), gables=(1, 3), wood=NEW); n[c] = len(tris(m)); assert abs(top-4.4) < .01
    assert n[False] < 1500 < n[True] < 10500          # a hut of five metres, its ridge and both gables with it


def test_the_lip_wanders_and_the_picture_is_never_smeared():
    m = mesh.Mesh(); S_ = fibre.stock('f'); reed.coat(m, lambda u, t: np.array([5*u, 2*t, 2*t]), S_, under=None, out=(0, -1, 1)); P, UV = (np.concatenate([p[i] for p in m.parts['f']]) for i in (0, 1))
    a = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); d, e = UV[:, 1]-UV[:, 0], UV[:, 2]-UV[:, 0]; b = abs(d[:, 0]*e[:, 1]-d[:, 1]*e[:, 0])*4; assert (b[a > .004] > .15*a[a > .004]).mean() > .98


@pytest.mark.parametrize('code, n', [("W = craft.Stock('w', wood.rows(), 2.)", 1), ("W = craft.Stock('w', wood.rows(), 2., hewn=.6)", 0), ("S = fibre.stock('f')", 1), ("S = fibre.stock('f', coat=True)", 0), ("m.box(WOOD, c, (1, 1, 1))", 1), ("m.box('stone', c, (1, 1, 1))", 0)])
def test_what_is_left_plain_is_named(code, n):
    assert len(S.plain(code)) == n; said = {}
    assert len([b for b in S.faults('show-new', {'kits/new/a.py': code}, said, ())]) == n and not S.faults('thorn', {'cities/thorn/a.py': code}, said, ()) and not S.faults('show-new', {'kits/new/a.py': code}, {'plain': {'kits/new/a.py': 'a town joiner made it, planed and waxed'}}, ())


def test_hewn_wood_takes_a_colour_wherever_it_takes_a_number():
    from shapely import box
    C = np.array([.8, .6, .5]); m = mesh.Mesh(); cover.boards(m, (0, 0), (1, 0), (0, 1), 2., 1., 0, NEW, col=C); cover.boards_over(m, box(0, 0, 2, 1), (1, 0), 1., NEW, col=C); craft.member(m, (0, 0, 0), (0, 0, 2), .2, .2, NEW, 'beam0', col=C)
    J.balustrade(m, (0, 0, 0), (1, 0, 0), NEW, 'vase', col=C); J.balustrade(m, (0, 0, 0), (1, 0, 0), NEW, 'cut', col=C); J.bracket(m, (0, 0, 1), (1, 0, 0), NEW, col=C); J.moulding(m, [(0, 0, 0), (1, 0, 0)], NEW, col=C); J.tenon(m, (0, 0, 1), (1, 0, 0), .1, .15, NEW, col=C); J.peg(m, (0, 0, 0), (1, 0, 0), .01, NEW, C)
    S_ = fibre.stock('f', True); cover.thatch_roof(m, [(0, 0), (4, 0), (4, 3), (0, 3)], 2., lambda d: d, S_, wood=NEW, col=C); reed.crest(m, [(0, 0, 3), (3, 0, 3)], S_, NEW, col=C); craft.bind(m, (0, 0, 1), (0, 0, 1), .05, 3, S_, .012, col=C)
