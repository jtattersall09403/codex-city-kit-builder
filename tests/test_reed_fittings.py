"""Stone, sculpture and fittings of the stilt and reed kit at sizes no place uses: closed joints, sound faces, sizes kept."""
import importlib
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"kits/argonian-stilt-reed"), str(ROOT/"kits/core")]


def points(m):
    return np.concatenate([f[0].reshape(-1, 3) for fs in m.parts.values() for f in fs])


def sound(m, most):
    n = 0
    for fs in m.parts.values():
        for P, UV, C, N in fs:
            assert np.isfinite(np.asarray(P, float)).all() and np.isfinite(np.asarray(UV, float)).all()
            assert 0 <= np.asarray(C, float).min() and np.asarray(C, float).max() < 1.15          # the exporter cuts at 1
            n += len(P)
    assert 0 < n < most, n


@pytest.mark.parametrize("half,rise,n", [(.47, .31, 7), (1.9, 1.05, 17)])
def test_arch_stones_meet(half, rise, n):
    mason, mesh = importlib.import_module("mason"), importlib.import_module("stock").mesh
    m = mesh.Mesh()
    mason.arch(m, (3., -2., 1.2), half, rise, n=n, joint=None, seed=9)
    P = points(m)-[3., -2., 1.2]
    a = np.sort(np.arctan2(P[:, 2]/rise, P[:, 0]/half))
    # the widest empty angle, at the opening's edge, is a joint and no gap
    a = a[(a > .05) & (a < math.pi-.05)]
    inner = P[np.hypot(P[:, 0]/half, P[:, 2]/rise) < 1.12]
    t = np.unique(np.round(np.sort(np.arctan2(inner[:, 2]/rise, inner[:, 0]/half)), 4))
    assert len(t) >= 2*n-2
    joints = np.sort(np.diff(t))[:n-1]*max(half, rise)
    assert joints.max() < .06, joints.max()


def test_fittings_at_other_sizes():
    fittings = importlib.import_module("fittings")
    for m, most in ((fittings.stove(1.3, .7, .8, pipe_=1.9, seed=41), 6000), (fittings.niche(.8, 1.2, seed=41), 6000), (fittings.hoist(1.7, .8, seed=41), 6000),
                    (fittings.netheap(1.4, 1.1, .3, seed=41), 6000), (fittings.catch(.9, .4, seed=41, n=30), 6000), (fittings.cases([(0, 0, 0, .2, (.8, .5, .4))], 41), 6000)):
        sound(m, most)


def test_figure_keeps_its_height_and_fineness():
    sculpt, mesh = importlib.import_module("sculpt"), importlib.import_module("stock").mesh
    n = []
    for fine in (.45, .75):
        m = mesh.Mesh()
        sculpt.figure(m, high=1.42, seed=77, fine=fine)
        P = points(m)
        assert abs(P[:, 2].max()-P[:, 2].min()-1.42) < .25
        n.append(sum(len(f[0]) for fs in m.parts.values() for f in fs))
    assert n[0] < n[1]


def test_footing_lies_in_level_courses_that_break_joint():
    mason = importlib.import_module("mason")
    m = mason.footing(((-1., .5), (3.3, .9), (3.1, -2.4)), -.7, .5, .5, seed=61, gone=0., water=0.)
    sound(m, 6000)
    P = points(m)
    assert P[:, 2].min() > -.76 and P[:, 2].max() > .3          # its corner stands to the last course
    top = {}          # along the first leg every bed below the water is whole: no hole wider than a joint
    u = np.array([4.3, .4])/np.hypot(4.3, .4)
    s, side = (P[:, :2]-[-1., .5]) @ u, (P[:, :2]-[-1., .5]) @ [-u[1], u[0]]
    row = (abs(side) < .27) & (P[:, 2] > -.66) & (P[:, 2] < -.44) & (s > 0) & (s < 4.2)
    assert np.diff(np.sort(s[row])).max() < .40


@pytest.mark.parametrize("round_", [2.2, 6., 12.])
def test_rock_is_shut_and_faces_out(round_):
    mason, mesh = importlib.import_module("mason"), importlib.import_module("stock").mesh
    m = mesh.Mesh()
    mason.rock(m, (4., 1., -2.), (1.3, .7, .5), .8, (.1, -.05), 1., 19, 3, round_, .1)
    sound(m, 200)
    c = np.array([4., 1., -1.75])
    for fs in m.parts.values():
        for P, UV, C, N in fs:
            f = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
            assert ((f*(P.mean(1)-c)).sum(1) > 0).all() and ((f*N.mean(1)).sum(1) > 0).all()


def test_stone_is_cut_from_the_even_part_of_its_sheet():
    mason, mesh, chance = importlib.import_module("mason"), importlib.import_module("stock").mesh, importlib.import_module("stock").chance
    for k, (w, h) in enumerate(((.3, .2), (.9, .4), (1.9, .7))):
        m = mesh.Mesh()
        mason.bar(m, (0, 0, 1), (w, 0, 1), h, .2, n=1, seed=k)
        for UV in (f[1].reshape(-1, 2) for fs in m.parts.values() for f in fs):
            assert any(((UV[:, 0] > a-.02) & (UV[:, 0] < b+.02) & (1-UV[:, 1] > p-.02) & (1-UV[:, 1] < q+.02)).all() for a, b, p, q in mason.CALM), UV


def test_hearth_and_trunk_at_other_sizes():
    fittings = importlib.import_module("fittings")
    m = fittings.hearth(1.7, 1.0, .95, .45, 2.2, seed=43)
    parts = fittings.hearth_parts(m)
    for piece in parts.values():
        sound(piece, 6000)
    assert sum(piece.count for piece in parts.values()) == m.count
    assert sum(len(piece.boxes) for piece in parts.values()) == len(m.boxes)
    assert [fire for piece in parts.values() for fire in piece.fires] == m.fires
    f = parts["coals"].fires[0]["at"]
    assert abs(f[0]) < .85 and -.5 < f[1] < .1 and .35 < f[2] < .5          # the coals lie in the bed, in front of the ledge
    t = fittings.trunk(1.2, .6, .6, 43)
    sound(t, 2000)
    assert np.ptp(points(t)[:, 2]) == pytest.approx(.6, abs=.05)


def test_painted_band_takes_the_walls_own_plaster():
    hang, mesh = importlib.import_module("hang"), importlib.import_module("stock").mesh
    # a wall with a hole in its plaster from x = 1 to 1.6: the band lies on what is there and nowhere else
    P, U = [], []
    for a, b in ((0, 1.), (1.6, 3.)):
        q = np.array([[a, .04, 0], [b, .04, 0], [b, .04, 2.6], [a, .04, 2.6]])
        for i in ((0, 2, 1), (0, 3, 2)):
            P.append(q[list(i)])
            U.append(q[list(i)][:, [0, 2]]/4+.3)
    m = mesh.Mesh()
    hang.frieze(m, (0, 0, 0), (3., 0, 0), 1.3, .3, ground=(1., .9, .5), mat="SrRose", wall=(P, U), piece=.1)
    assert set(m.parts) == {"SrRose"}
    for p, uv, *_ in m.parts["SrRose"]:
        p, uv = p.reshape(-1, 3), uv.reshape(-1, 2)
        assert np.abs(uv-(p[:, [0, 2]]/4+.3)).max() < 1e-3 and .04 < p[:, 1].min() and p[:, 1].max() < .05
        assert not 1.12 < p[:, 0].mean() < 1.48


def test_urn_and_thrown_net_at_other_sizes():
    sculpt, fittings, mesh = importlib.import_module("sculpt"), importlib.import_module("fittings"), importlib.import_module("stock").mesh
    m = sculpt.urn(mesh.Mesh(), (2., -1., .3), 1.3, 7)
    sound(m, 2200)
    P = points(m)
    assert abs(P[:, 2].min()-.3) < .02 and abs(P[:, 2].max()-.3-1.3*.97) < .03
    net = fittings.netheap(1.5, 1.0, .16, seed=23, cell=.11)
    sound(net, 6000)
    assert "SrCloth" not in net.parts          # nothing but cords: the floor is seen through it


def test_nothing_comes_through_a_hull_seen_from_within():
    """The dark behind her seams lies behind every plank, on a hull of other lines."""
    ship = importlib.import_module("ship")
    m = ship.hull(8.6, 5.2, 2.9, inside=True, seed=43, strakes=11, skirt=False)
    dark, planks = [], []
    for sheet, fs in m.parts.items():
        for f in fs:
            P, C = np.asarray(f[0]).reshape(-1, 3), np.asarray(f[2]).reshape(-1, 3)
            # The iron nail heads have the same tint as the wooden backing.
            back = sheet == ship.SOUL.wood.mat and np.ptp(C) < 1e-6 and abs(C.mean()-.22) < 1e-6
            (dark if back else planks).append(P)
    dark, planks = np.concatenate(dark).reshape(-1, 3, 3).mean(1), np.concatenate(planks).reshape(-1, 3, 3)
    a, u, v = planks[:, 0], planks[:, 1]-planks[:, 0], planks[:, 2]-planks[:, 0]

    def met(o, p):          # is a plank hit on the way from o to p
        d = p-o
        h = np.cross(d, v)
        k = np.einsum("ij,ij->i", u, h)
        k = np.where(abs(k) < 1e-12, np.inf, k)
        s = np.einsum("ij,ij->i", o-a, h)/k
        q = np.cross(o-a, u)
        t, w = np.einsum("j,ij->i", d, q)/k, np.einsum("ij,ij->i", v, q)/k
        return bool(((s >= 0) & (t >= 0) & (s+t <= 1) & (w > .01) & (w < 1.)).any())
    look = dark[abs(dark[:, 0]) < 2.5]
    # from her middle line at two heights: through a seam one may see it, through a plank's face not
    seen = sum(not any(met(np.array([p[0], 0., z]), p) for z in (.9, 1.6)) for p in look)
    assert len(look) > 100 and seen == 0, (seen, len(look))
