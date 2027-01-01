"""The bone-worker's makers on arrangements that no scene has: another head, another skin, another roof."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"cities/show-stilt-reed")]
import base  # noqa: E402,F401
import bone  # noqa: E402
import leviathan  # noqa: E402
from stock import BEAST, Mesh, V, Z, beasts  # noqa: E402


def faces(m, mat=None):
    rows = [r for k, rs in m.parts.items() if mat in (None, k) for r in rs]
    return tuple(np.concatenate([np.asarray(r[i], float).reshape(-1, 3, 2 if i == 1 else 3) for r in rows]) for i in (0, 1))


def sound(m, metres=None):
    P, UV = faces(m)
    assert np.isfinite(P).all() and np.isfinite(UV).all()
    return P, UV


def smear(P, UV, metres):
    """The share of the surface whose picture is stretched more than fourfold along one edge."""
    e, u = np.linalg.norm(P-np.roll(P, 1, 1), axis=-1), np.linalg.norm(UV-np.roll(UV, 1, 1), axis=-1)*metres
    a = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1)
    return a[(e.max(1) > .02) & (u.max(1) < e.max(1)/4)].sum()/a.sum()


@pytest.mark.parametrize("w, h, pins", [(1.3, 2.9, (3, 7, 2, 5)), (3.4, .9, (8, 2, 6, 3)), (.7, .7, (2, 2, 2, 2))])
def test_a_pelt_of_any_shape_has_its_holes_inside_its_edge_and_no_smear(w, h, pins):
    m = Mesh()
    S = lambda a, b: V(w*a, .4*np.sin(2*a+b), h*b)          # a bent wall that no room has
    H, W = beasts.pelt(m, S, ((0, 0), (1, 0), (1, 1), (0, 1)), (0, -1, 0), leviathan.OLD, "raw", pins, cell=.08, seed=5)
    assert tuple(len(q) for q in H) == pins
    P, UV = sound(m)
    for q, n in zip(H, W):
        assert (q[:, 0] > .004).all() and (q[:, 0] < w-.004).all() and (q[:, 2] > .004).all() and (q[:, 2] < h-.004).all()
        assert (n[:, 1] < 0).mean() > .9
    assert smear(P, UV, 4.) < .05


def test_a_head_of_another_size_looks_outward_and_stands_clear_of_the_ground():
    l, w, h = 5.0, 3.6, 2.4
    m = Mesh()
    side = bone._shell(m, l, w, h, 60, 30)
    P, _ = sound(m)
    n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    c = P.mean(1)
    away = c*(0, 1, 1)-V(0, 0, .3*h)
    assert ((n*away).sum(1) > 0).sum() > .80*len(n)
    assert np.allclose(side[0][:, 0], side[1][:, 0], atol=1e-6)          # the halves meet at the crown
    whole = bone.skull(l, w, h)
    assert whole.count <= 40000
    sound(whole)


def test_an_opening_is_cut_on_a_clean_curve_however_coarse_the_grid():
    F = leviathan
    for ns, nt in ((60, 30), (98, 42), (75, 37)):
        m = Mesh()
        bone._shell(m, 5., 3.6, 2.4, ns, nt)
        sound(m)
        # Decode both overlapping sheets into the same neck-to-nose coordinates
        # before finding boundary edges. The join must not count as a hole.
        halves = []
        for mat, start in (("SrHeadA", 0.), ("SrHeadB", 1-F.HALF)):
            xyz, uv = faces(m, mat)
            uv[..., 0] = start + F.HALF*uv[..., 0]
            uv[..., 1] = (1-uv[..., 1]-.004)/.992*F.WRAP
            halves.append((xyz, uv))
        P, UV = (np.concatenate(pair) for pair in zip(*halves))
        u = UV[..., 1]
        for o in F.HOLES:
            assert F.ring(UV[..., 0], u, o).min() > .97          # no cell reaches into it
        k, i = np.unique(np.round(P.reshape(-1, 3), 5), axis=0, return_inverse=True)          # and no notch is left out of its edge
        T, at = i.reshape(-1, 3), np.stack([UV[..., 0].ravel(), u.ravel()], -1)[np.unique(i, return_index=True)[1]]
        E, n = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
        rim = at[np.unique(E[n == 1])]
        rim = rim[(rim[:, 0] > .02) & (rim[:, 0] < .98) & (rim[:, 1] > .02) & (rim[:, 1] < F.WRAP-.02)]
        assert len(rim) > 60 and (np.min([F.ring(rim[:, 0], rim[:, 1], o) for o in F.HOLES], axis=0) < 1.02).all()


def test_the_joints_meet_themselves_and_end_closed():
    m = Mesh()
    bone.joint(m, V(1, 2, 3), (.3, 1, .2), .5, .8, lobes=((45, .7, 30, 0, .6),), sides=11, rings=5)
    P, _ = sound(m)
    q = np.round(P, 5).reshape(-1, 3)
    names = {tuple(p): i for i, p in enumerate(np.unique(q, axis=0))}
    T = np.array([names[tuple(p)] for p in q]).reshape(-1, 3)
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    _, n = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
    assert (n == 2).all()


def test_roots_start_in_the_roof_they_break_through():
    roof = lambda q: 3.1-.5*q          # a cone, not the cellar's dome
    m = bone.rootfall((.6, -.4), 7, .5, .9, 3, roof)
    P, _ = sound(m)
    q = P.reshape(-1, 3)+V(.6, -.4, roof(np.hypot(.6, .4)))
    gap = roof(np.hypot(q[:, 0], q[:, 1]))-q[:, 2]
    assert gap.min() < 0 and gap.max() < 1.6
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k, i = np.unique(np.round(q, 5), axis=0, return_inverse=True)
    i = i.reshape(-1, 3)
    _, part = connected_components(coo_matrix((np.ones(2*len(i)), (np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]])), shape=(len(k),)*2))
    g = roof(np.hypot(k[:, 0], k[:, 1]))-k[:, 2]
    thick = [p for p in range(part.max()+1) if (part == p).sum() > 40]          # the main roots and the lifted clay: none hangs in the air
    assert thick and all(g[part == p].min() < .02 for p in thick)


@pytest.mark.parametrize("kind", ["hand", "foot"])
def test_a_dipped_hand_faces_out_of_its_board_at_any_slant(kind):
    m, N = Mesh(), V(.6, -.64, .48)
    U = np.cross(N, Z)/np.linalg.norm(np.cross(N, Z))
    beasts.dipped(m, V(0, 0, 0), U, np.cross(U, N) if np.cross(U, N)[2] > 0 else -np.cross(U, N), N, .3, BEAST, kind, 9)
    P, _ = sound(m)
    n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    a = np.linalg.norm(n, axis=1)
    assert ((n @ N)*a).sum()/(a*a).sum() > 0 and a[n @ N < -.5*a].sum() < .12*a.sum()          # it swells over its sides, but nothing of it looks into the board
    assert (P @ N).max() > .02


def test_a_rope_wound_on_a_slant_lies_on_what_it_holds():
    m, f, c = Mesh(), V(.5, .2, .84), V(1, 1, 1)
    f = f/np.linalg.norm(f)
    bone.wound(m, c, f, .15, 4, .02, loose=0)
    q = faces(m)[0].reshape(-1, 3)-c
    r = np.linalg.norm(q-np.outer(q @ f, f), axis=1)
    assert .13 < r.min() and r.max() < .20


def test_the_yard_pieces_keep_inside_an_ordinary_models_limit():
    for make in (bone.hideframe, bone.rushmat, bone.bonepile, bone.dipped, bone.jaw, bone.hidewall, bone.stool, lambda: bone.trophies(2.6, 2.5), lambda: bone.trophies(1.7, 2.0, 8)):
        m = make()
        sound(m)
        assert m.count <= 6000


@pytest.mark.parametrize("mirror", [1, -1])
def test_a_carved_body_faces_outward_with_its_hole_open_and_no_smear(mirror):
    space = lambda P: np.maximum(beasts.capsules(P, [((-.3, 0, 0), (.3, .1, 0), .16, .10), ((0, 0, 0), (0, .1, .4), .12, .06)], .08), -(np.hypot(P[..., 0]-.02, P[..., 1]-.03)-.05))
    m, M = Mesh(), np.diag([1., mirror, 1.])
    beasts.carved(m, space, (-.6, -.4, -.4), (.6, .4, .6), .025, 1500, leviathan.OLD, "fifth", (1, 0, 0), at=((2, 3, 4), M), seed=4)
    P, UV = sound(m)
    q = (P-V(2, 3, 4)) @ M
    c, n = q.mean(1), np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]) @ M
    a = np.linalg.norm(n, axis=1)
    u = n/a[:, None]
    assert a[space(c+u*.01)-space(c-u*.01) > 0].sum() > .97*a.sum()
    assert (np.hypot(q[..., 0]-.02, q[..., 1]-.03) > .035).all()          # the hole goes right through
    assert smear(P, UV, 4.) < .08
    v = UV[..., 1]
    lo, hi = sorted(float(leviathan.OLD.v("fifth", t)) for t in (0, 1))
    assert v.min() > lo and v.max() < hi          # and no triangle runs into the next row's picture


def test_roots_hold_to_the_roof_as_its_mesh_has_it():
    for x, y in ((.3, -.9), (-1.4, .2), (0, 0), (1.1, 1.2)):
        m = Mesh()
        bone.rootmat(m, (x, y), bone.claydome, .25, 9, 7)
        q = faces(m)[0].reshape(-1, 3)
        assert max(abs(bone.claydome(a, b)-c) for a, b, c in q) < .012


def test_an_inner_skin_cut_for_fewer_openings_has_a_wall_behind_the_others():
    def area(cut):
        m = Mesh()
        bone._shell(m, 6.1, 2.7, 2.2, 60, 30, cut=cut)          # a head of a size no scene has
        P, _ = sound(m)
        return .5*np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1).sum()
    every, some, none = area((0, 1, 2, 3, 4)), area((0, 1, 3)), area(())
    assert every < some < none
