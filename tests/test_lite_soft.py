"""Cloth, roots and fires: each faces outward, keeps its size and its cost, and lies on what it is laid on."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'tools')]
import solved as S  # noqa: E402
from lite import basketry as K, craft, drape as D, fire, grown as G, hearth as H, mesh  # noqa: E402
from sheets import beast, embers, fibre, pelt, weave, wood  # noqa: E402

C, F, W, E, R = weave.stock('c'), fibre.stock('f'), craft.Stock('w', wood.rows(), 2., hewn=1.), embers.stock('e'), craft.Stock('r', G.ROWS, 2.4)
I = craft.Stock('i', dict(bar=(0, .2)), .5, 'iron')


def made(f, *a, **k): m = mesh.Mesh(); r = f(m, *a, **k); return m, r
def tris(m, k=None): return np.concatenate([p[0] for q, v in m.parts.items() if k in (None, q) for p in v])
def volume(T): return float(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum()/6)


@pytest.mark.parametrize('k', [dict(), dict(slump=.5, full=.5), dict(seed=7, yaw=2.)])
def test_a_sack_is_full_and_stands_on_its_floor(k):
    m, _ = made(D.sack, (0, 0, 0), C, **k); T = tris(m); assert .02 < volume(T-[0, 0, .3]) < .13 and T[..., 2].min() > -.02 and len(T) < 900


def test_sacks_lie_on_each_other():
    m, _ = made(D.stack, (1, 2, 0), .7, C, rows=2, wide=2, tie=F); T = tris(m); assert -.02 < T[..., 2].min() and .4 < T[..., 2].max() < .7


def test_a_bed_covers_its_boards_and_hangs():
    m, top = made(D.bed, (0, 0, .3), 2., .95, C, stripes=[(.1, .2, (1, 1, 0))]); T = tris(m); assert .45 < top < .6 and T[..., 2].min() < .25 and abs(T[..., 0]).max() < 1.1 and len(T) < 3000


def test_cloth_is_never_stretched_across_a_fold_of_its_picture():
    for f, a in ((D.bed, ((0, 0, 0), 2., .9, C)), (D.over, ((0, 0, 1), (1, 0, 1), .9, C)), (D.curtain, ((0, 0, 2), (1.4, 0, 2), 1.8, C))):
        m, _ = made(f, *a); P, UV = (np.concatenate([p[i] for p in m.parts['c']]) for i in (0, 1)); d, e = UV[:, 1]-UV[:, 0], UV[:, 2]-UV[:, 0]; u = abs(d[:, 0]*e[:, 1]-d[:, 1]*e[:, 0])*4; A = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1); assert (u > .2*A)[A > 1e-4].mean() > .9, f.__name__


def test_a_skin_has_its_outline():
    m, _ = made(D.hide, lambda x, y: np.array([x, y, .02]), craft.Stock('b', dict(scraped=(0, .5)), 2.)); T = tris(m); assert 1.4 < np.ptp(T[..., 0]) < 2.2 and T[..., 2].min() > 0 and hasattr(beast, 'beast')


def test_a_fur_lies_on_its_bed_and_hangs_over_its_side():
    F_ = pelt.stock('p'); m, _ = made(D.fur, D.lying((1, 2, .6), .4, .9, seed=3), F_, (1., 1.3), seed=3); T = tris(m); assert .18 < T[..., 2].min() < .56 and .6 < T[..., 2].max() < .78 and len(T) < 1900
    m, _ = made(D.fur, lambda x, y: np.array([x, y, .01]), F_); assert tris(m)[..., 2].min() > 0


def test_a_tie_at_a_crossing_is_as_small_as_the_joint():
    for a, b, see in (((1, 0, 0), (0, 0, 1), (0, -1, 0)), ((1, 0, .4), (-.3, 0, 1), (0, -1, 0)), ((1, 0, 0), (0, 0, 1), (.6, -1, .4))):          # the side it is seen from need not be square to them
        m, _ = made(craft.crossing, (0, 0, 0), a, b, see, .035, .035, F, (3, 2)); T = tris(m); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); front = T[..., 1].mean(1) < -.06; assert len(T) == 160 and abs(T).max() < .11 and N[front][:, 1].sum() < 0


def test_a_lining_without_age_is_the_lining_it_was():
    from lite import cover
    f = lambda **k: made(cover.soffit, lambda u, t: np.array([u*3, 2*t, 1+t]), lambda u, t: np.array([0, -.45, .89]), craft.Stock('s', dict(under=(0, .5), tuft=(.5, .7)), 2.), [0, .5, 1.], **k)[0].parts['s'][0]; a, b, c = f(), f(age=0.), f(age=.8); assert np.array_equal(a[2], b[2]) and np.array_equal(a[0], c[0]) and c[2].mean() < .8*a[2].mean()
    made_ = lambda **k: made(cover.soffit, lambda u, t: np.array([u*3, 2*t, 1+t]), lambda u, t: np.array([0, -.45, .89]), craft.Stock('s', dict(under=(0, .5), tuft=(.5, .7)), 2.), [0, .5, 1.], **k)[0]; assert len(tris(made_(shag=1., loose=.2))) < 1.1*len(tris(made_(loose=2.2)))          # the depth costs no more than the stalks did


def test_roots_keep_to_their_wall_and_start_behind_its_top():
    m, _ = made(G.overgrow, G.wall((0, 0, 0), (1, 0, 0), (0, -1, 0)), (0, 3), (0, 2.6), R); T = tris(m); low = T[T[..., 2].max(1) < 2.35]; assert low[..., 1].max() < .12 and low[..., 1].min() > -.6 and T[..., 1].max() > .3 and T[..., 0].min() > -.8 and len(T) < 9000


def test_a_root_is_turned_outward():
    from lite import winding
    m, _ = made(G.root, [(0, 0, 0), (0, .1, .5), (.1, 0, 1), (0, 0, 1.5)], .1, .03, R); assert volume(tris(m)) > .008 and winding


def test_a_trees_foot_dives_into_the_ground():
    m, _ = made(G.spread, (0, 0, 0), R, trunk=.4, ground=lambda x, y: .1*x); T = tris(m).reshape(-1, 3); far = np.hypot(T[:, 0], T[:, 1]) > 1.5; assert (T[far, 2]-.1*T[far, 0]).min() < -.02 and (T[far, 2]-.1*T[far, 0]).max() < .5


def test_a_fire_gives_its_row_and_a_cold_one_none():
    for r in (.3, .4, .55): m, f = made(H.ring, (1, 1, 0), r, E, W, 'stone', id='cook'); assert not [b for b in fire.faults([f]) if 'kind' in b or 'wide' in b], fire.faults([f]); assert len(tris(m)) < 3200
    m, f = made(H.fire, (0, 0, 0), .35, E, W, lit=False); assert f is None
    m, _ = made(H.fire, (0, 0, 0), .35, E); T = tris(m); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])[:, 2]; assert n[abs(n) > 1e-5].sum() > 0          # the bed is seen from above


def test_irons_reach_over_the_fire():
    _, hook = made(H.crane, (0, 0, 0), I, high=1.2, reach=.6, hook=.5); assert abs(hook[0]-.54) < .02 and .5 < hook[2] < .9; _, mid = made(H.spit, (0, 0, 0), W, I); assert mid[2] > .5
    P = np.array([[0, 0, .5], [3, 0, .5]]); k = H.soot(P, (0, 0, 0)); assert k[0] < .6 < .98 < k[1]


def test_a_kit_that_makes_its_own_hearth_is_told():
    code = {'kits/x/a.py': 'def hearth(w):\n    return 1\n'}; assert list(S.own(code)) == ['hearth'] and not S.own({**code, 'kits/x/b.py': 'from lite import cover, hearth\nhearth.ring(m, at, .5, E, W, S)'}) and len(S.faults('show-x', code, {}, ())) == 1
    assert not S.faults('show-x', code, {'plain': {'hearth': 'a kiln, not a fire: no such shape is shared'}}, ())


@pytest.mark.parametrize('form', K.FORMS)
def test_a_basket_is_woven_closed_below_and_open_above(form):
    m, top = made(K.basket, (1, 0, 0), F, .24, .32, form=form, ears=False, worn=0); T = tris(m)-[1, 0, 0]; r = np.hypot(T[..., 0], T[..., 1]); assert abs(top-.32) < 1e-9 and r.max() < .27 and -.02 < T[..., 2].min() and len(T) < 2228
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); c = T.mean(1); side = (abs(n[:, 2]) < .5*np.linalg.norm(n, axis=1)) & (r.mean(1) > .96*np.interp(c[:, 2]/.32, *np.array(K.FORMS[form]).T)*.24) & (c[:, 2] < .28); assert ((n[:, :2]*c[:, :2]).sum(1)[side] > 0).mean() > .95


def test_a_tie_is_a_sleeve_until_its_rope_says_by_hand():
    a, b = (made(craft.bind, (0, 0, 1), (0, 0, 1), .05, 3, fibre.stock('f', c), .012)[0] for c in (False, True)); A, B = tris(a), tris(b); assert len(A) == 72 == len(B) and not np.allclose(A, B) and len(tris(made(craft.tied, (0, 0, 1), (0, 0, 1), .05, 3, F, .012, knot=True)[0])) < 190 and np.hypot(B[..., 0], B[..., 1]).max() < .16 and abs(np.hypot(A[..., 0], A[..., 1]).max()-.0757) < .004


def test_a_figured_basket_is_a_ware():
    m, top = made(K.figured, (0, 0, 0), F, .24, .3, lid=True); T = tris(m); assert len(T) <= 2228 and T[..., 2].max() < .5 and abs(top-.3) < 1e-9


def test_a_seam_lies_on_its_skin_and_looks_out():
    m, _ = made(D.seam, [(0, 0, z) for z in np.linspace(0, 1.2, 9)], (0, -1, 0), F); T = tris(m); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); assert T[..., 1].max() < .006 and -.03 < T[..., 1].min() < -.008 and abs(T[..., 0]).max() < .052 and N[:, 1].sum() < 0 and len(T) < 330


def test_a_throw_lies_on_its_bed_and_a_corner_hangs():
    m, _ = made(D.throw, D.lying((0, 0, .5), 0., .9), C, (1.2, 1.5), turn=.7); T = tris(m); assert T[..., 2].max() < .64 and T[..., 2].min() < .40 and len(T) < 1300


def test_a_ring_set_in_clay_holds_its_stones_and_costs_little():
    a, _ = made(H.ring, (0, 0, 0), .5, E, W, 'stone', seed=2); b, _ = made(H.ring, (0, 0, 0), .5, E, W, 'stone', seed=2, bed=craft.Stock('clay', dict(all=(0, .25)), 2.)); T = tris(b, 'clay'); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); assert N[:, 2].sum() > 0 and T[..., 2].max() < .16 and len(T) < 400 and 'clay' not in a.parts


def test_mud_lies_low_on_its_floor_and_faces_up():
    from lite import cover
    from sheets import mire
    m, _ = made(cover.mire, (1, 2, .1), 1.6, 1., mire.stock('m'), .4, 3); T = tris(m); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); assert (N[:, 2] > 0).all() and .1 < T[..., 2].min() and T[..., 2].max() < .125 and len(T) == 162


def test_a_pelt_over_cushions_lies_on_their_real_shape():
    c = mesh.Mesh(); D.cushion(c, (-.4, 0, .12), 1.1, .9, .21, C, seed=2, n=20, hem=True); D.cushion(c, (.4, 0, .12), .7, .9, .24, C, seed=3, n=20, hem=True); a = np.unique(tris(c).reshape(-1, 3).round(5), axis=0); a = a[a[:, 2] > .2]

    def through(face):          # measured only where the pelt is, against the highest of its own triangles there
        m = mesh.Mesh(); D.fur(m, face, pelt.stock('p'), (1., 1.1), seed=2); T = tris(m); o, u, v = T[:, 0], T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; det = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]; ok = abs(det) > 1e-9; o, u, v, det = o[ok], u[ok], v[ok], det[ok]
        d = a[:, None, :2]-o[None, :, :2]; s, r = (d[..., 0]*v[:, 1]-d[..., 1]*v[:, 0])/det, (u[:, 0]*d[..., 1]-u[:, 1]*d[..., 0])/det; z = np.where((s >= 0) & (r >= 0) & (s+r <= 1), o[:, 2]+s*u[:, 2]+r*v[:, 2], -9).max(1); return (a[:, 2]-z)[z > -1]
    flat = D.lying((0, 0, .2), 0., .9); assert through(flat).max() > .03; got = through(D.resting(flat, c)); assert len(got) > 300 and got.max() < .004, got.max()


def test_a_pelt_near_the_eye_ends_in_locks_with_a_body():
    a, _ = made(D.fur, lambda x, y: np.array([x, y, .05]), pelt.stock('p'), (1.1, 1.1)); b, _ = made(D.fur, lambda x, y: np.array([x, y, .05]), pelt.stock('p'), (1.1, 1.1), near=True); T = tris(b); assert len(tris(a)) < 1900 < len(T) < 4500 and np.ptp(T[..., 0]) < 1.6 and T[..., 2].min() > -.06


def test_a_wall_of_osiers_goes_before_and_behind_its_stakes_and_leaves_its_door_open():
    from lite import cover, craft
    S = craft.Stock('Osier', {'osier': (0, 1)}, 1.6, 'wood'); X = np.linspace(0, 2.4, 13); m = mesh.Mesh()
    cover.osiers(m, lambda x, z, o: np.stack(np.broadcast_arrays(x, -np.asarray(o, float), z), -1), X, 0, 2., S, lambda x: np.broadcast_to((0, -1., 0), (len(x), 3)), skip=lambda x, z: (x > .8) & (x < 1.6) & (z < 1.4), stakes=(F, .6)); E = tris(m, 'f'); assert E[(E[..., 0].min(1) > .9) & (E[..., 0].max(1) < 1.5)][..., 2].min() > 1.36          # nor does a stake hang into it
    P = np.concatenate([np.asarray(r[0]).reshape(-1, 3, 3) for r in m.parts['Osier']]); c = P.mean(1)
    assert P[..., 1].min() < -.012 and P[..., 1].max() > .012
    assert not ((c[:, 0] > .82) & (c[:, 0] < 1.58) & (c[:, 2] < 1.3)).any() and ((c[:, 0] > .82) & (c[:, 0] < 1.58) & (c[:, 2] > 1.5)).any()
    assert len(P)/(2.4*2-.8*1.4) < 1000


def test_a_ring_of_osiers_closes_on_itself():
    from lite import cover, craft
    S = craft.Stock('Osier', {'osier': (0, 1)}, 1.6, 'wood'); a = np.linspace(0, 2*np.pi, 61); m = mesh.Mesh()
    cover.osiers(m, lambda x, z, o: np.stack(np.broadcast_arrays((1.8-o)*np.cos(x), (1.8-o)*np.sin(x), z), -1), a, 0, .3, S, lambda x: -np.stack([np.cos(x), np.sin(x), 0*x], 1), closed=True)
    for r in m.parts['Osier']:
        P, U = np.asarray(r[0]).reshape(-1, 3), np.asarray(r[1]).reshape(-1, 2); q = np.round(P, 6)
        for z in np.unique(q[(abs(q[:, 1]) < 1e-5) & (q[:, 0] > 0)][:, 2]):
            u = U[(abs(q[:, 1]) < 1e-5) & (q[:, 0] > 0) & (q[:, 2] == z), 0]
            assert np.allclose((u-u[0]+.5) % 1, .5, atol=1e-4)


def test_osiers_are_cut_out_of_the_gaps_between_them():
    from sheets import root
    c, h, s, metres, a = root.osiers(512)
    assert .30 < a.mean() < .80 and c[a > 0].mean() > 0
    for j in range(root.OSIERS):          # a band keeps to itself
        assert not a[j*512//root.OSIERS].any()


def test_a_mat_of_rushes_lies_on_its_floor_faces_up_and_is_ragged():
    from lite import cover, craft
    S = craft.Stock('Osier', {'osier': (0, 1)}, 1.6, 'wood'); m = mesh.Mesh(); cover.rushes(m, (2, 1, .5), .4, 1.5, 1.1, S, F, seed=2); T = tris(m, 'Osier'); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    assert (n[:, 2] > 0).all() and .5 < T[..., 2].min() and T[..., 2].max() < .53 and len(tris(m)) < 1100
    c, s = np.cos(.4), np.sin(.4); x = (T[..., 0]-2)*c+(T[..., 1]-1)*s; assert .77 < x.max() < .81 and len(np.unique(np.round(x[x > .69], 3))) > 15


def test_on_a_wall_that_curves_the_stakes_stay_behind_the_withies_that_pass_before_them():
    from lite import cover, craft
    S = craft.Stock('Osier', {'osier': (0, 1)}, 1.6, 'wood'); a = np.linspace(-.4, .4, 9); m = mesh.Mesh(); R = lambda z: 2.5*np.cos((np.asarray(z)-1)/2.5)
    cover.osiers(m, lambda x, z, o: np.stack(np.broadcast_arrays((R(z)-o)*np.cos(x), (R(z)-o)*np.sin(x), z), -1), a, 0, 2., S, lambda x: -np.stack([np.cos(x), np.sin(x), 0*x], 1), stakes=(F, .6))
    near = lambda T: (R(T[..., 2])-np.hypot(T[..., 0], T[..., 1])).max(); E = tris(m, 'f'); mid = E.mean(1)          # the middle of each face, where a chord stands out
    assert (R(mid[:, 2])-np.hypot(mid[:, 0], mid[:, 1])).max() < .013 < near(tris(m, 'Osier'))-.006


def test_trodden_mud_stands_in_clods_and_still_ends_at_the_boards():
    from lite import cover
    from sheets import mire
    m, _ = made(cover.mire, (0, 0, 0), 2., 1.4, mire.stock('m'), 0., 3, n=20, clods=.018); T = tris(m); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); P = T.reshape(-1, 3); far = np.hypot(P[:, 0], P[:, 1]/.7)
    assert (N[:, 2] > 0).all() and .024 < P[:, 2].max() < .045 and abs(P[far > 1][:, 2]-.004).max() < .001 and len(T) == 800


def test_a_ragged_rim_of_mud_ends_before_its_sheet_does():
    from sheets import mire
    a, b = mire.mire(256)[4], mire.mire(256, ragged=1.)[4]; y, x = (np.mgrid[0:256, 0:256]+.5)/128-1; r = np.hypot(x, y); rim = (r > .8) & (r < .9); assert b[rim].mean() < .4*a[rim].mean() and b[r < .5].mean() > .6


def test_a_ceiling_in_rolls_goes_dark_between_its_bundles():
    from lite import cover, craft
    Q = craft.Stock('q', dict(under=(.0, .5), tuft=(.5, .9)), 2., 'fibre'); lay = lambda **k: made(cover.soffit, lambda u, t: np.array([u*2.4, -t*1.2, t*1.3]), lambda u, t: np.array([0, .735, .678]), Q, [0, .5, .999], loose=0., seed=3, sheaf=.22, step=.055, belly=.055, hang=.012, **k)[0]
    a, b = lay(), lay(rolls=.8); A, B = (np.concatenate([p[2] for v in m.parts.values() for p in v]).reshape(-1, 3).mean(1) for m in (a, b)); r = B/np.maximum(A, 1e-6); assert np.array_equal(tris(a), tris(b)) and r.min() < .45 and r.max() > 1.05


def test_a_hearth_of_boulders_stands_higher_than_a_ring_of_cobbles_for_no_more():
    M = craft.Stock('mud', dict(all=(0, 1)), 2., 'soil'); a = tris(made(H.ring, (0, 0, 0), .48, E, W, 'stone', size=.135, seed=4, bed=M)[0]); b_, _ = made(H.ring, (0, 0, 0), .46, E, W, 'stone', size=.175, seed=4, bed=M, bed_col=(.6, .5, .4), boulders=True); b = tris(b_); s, c = tris(b_, 'stone'), tris(b_, 'mud')
    assert len(b) < 1.05*len(a) and .14 < c[..., 2].max() < .28 and s[..., 2].min() < .01 and np.hypot(s[..., 0], s[..., 1]).max() < .80


def test_mud_stops_at_a_hatch_and_lies_whole_beside_it():
    from lite import cover
    from sheets import mire
    m, _ = made(cover.mire, (0, 0, 0), 2., 1.6, mire.stock('m'), .2, 3, n=18, clods=.01, clear=[(.35, -.5, 1.2, .5)]); T = tris(m); g = np.random.default_rng(1).dirichlet((1, 1, 1), 40); P = np.einsum('ij,tjk->tik', g, T).reshape(-1, 3); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    assert not ((P[:, 0] > .36) & (P[:, 0] < 1.19) & (abs(P[:, 1]) < .49)).any() and (n[:, 2] > -1e-9).all() and ((P[:, 0] < .3) & (abs(P[:, 1]) < .4)).mean() > .3


def test_no_tuft_of_a_pelt_is_lit_from_behind():
    m, _ = made(D.fur, lambda x, y: np.array([x, y, .5-.9*max(0., abs(y)-.35)]), pelt.stock('p'), (1.1, 1.1), near=True); N = np.concatenate([p[3] for v in m.parts.values() for p in v]); T = tris(m); edge = np.hypot(*(T.mean(1)[:, :2].T)) > .45
    assert (N[edge][..., 2] > 0).mean() > .97


def test_a_floor_laid_tight_has_narrow_worn_edges_in_their_own_grain_for_the_same_cost():
    from lite import joinery
    H = craft.Stock('h', wood.rows(), 2., hewn=.8); lay = lambda **k: made(joinery.plank, (0, 0, 0), (2, 0, 0), .24, .05, H, seed=3, **k)[0]; a, b = lay(), lay(close=1.)
    def worn(m): P, UV = (np.concatenate([p[i] for v in m.parts.values() for p in v]) for i in (0, 1)); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; k = (n[:, 2] > .3) & (n[:, 2] < .95); return np.ptp(P[k][..., 1], axis=1).max(), np.ptp(UV[k][..., 1], axis=1).max()*2.
    (wa, ua), (wb, ub) = worn(a), worn(b); assert len(tris(a)) == len(tris(b)) and wb < .5*wa and ua < .5*wa and .7 < ub/wb < 1.6
