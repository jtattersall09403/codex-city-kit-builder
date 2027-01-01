"""The skin of shaped earth: paint ends in a clean edge, no band crosses an opening, and a sheet never changes its lie from one face to the next."""
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/red-clay-mound'), str(ROOT/'kits/core')]
import clay  # noqa: E402
from lite.mesh import Mesh  # noqa: E402


def body():
    """A leaning hut nobody has built: a round wall with one door, a band round it."""
    b = clay.Clay(seed=17); b.add(clay.drum((3., -2.), 2.6, 0, 2.6)); b.dig(clay.door((3., -4.6), 0., 1.3, 2., 1.4)); b.chart(clay.Round((3., -2.), 2.6)); return b


def test_a_cut_follows_the_line():
    T = np.random.default_rng(1).uniform(-1, 1, (300, 3, 3)); A, _, _, hold = clay.cut(T, T, T, lambda C, n: C[:, 0] > .2); area = lambda X: np.linalg.norm(np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]), axis=1).sum()
    assert abs(area(A)-area(T)) < 1e-6*area(T) and (A[hold][..., 0] > .2-.05).all() and (A[~hold][..., 0] < .2+.05).all()


def test_a_band_stops_at_a_door():
    b = body(); b.band(clay.Round((3., -2.), 2.6, reach=.7), 1.2, .5, (0., .12), 'RcBand'); m = b.skin(Mesh(), 5000, 'RcRed', h=.12); P = np.concatenate([r[0] for r in m.parts['RcBand']]); C = P.mean(1)
    assert len(P) and P[..., 2].min() > 1.2-.02 and P[..., 2].max() < 1.7+.02
    assert not ((np.abs(C[:, 0]-3.) < .6) & (C[:, 1] < -3.5)).any()


def test_faces_that_meet_are_laid_alike():
    b = body(); P, N, G = b.faces(5000, h=.12); lay = b.lay(P); key = {}
    for i, t in enumerate(np.round(P, 5)):
        for j in range(3): key.setdefault(tuple(sorted((tuple(t[j]), tuple(t[(j+1) % 3])))), []).append(i)
    pairs = np.array([v for v in key.values() if len(v) == 2]); assert (lay[pairs[:, 0]] != lay[pairs[:, 1]]).mean() < .08
    assert np.isfinite(N).all() and np.allclose(np.linalg.norm(N, axis=-1), 1, atol=1e-6) and math.isfinite(G.sum())


def test_a_mark_lies_on_the_skin():
    b = body(); b.mark((5.6, -2., 1.2), (1., 0, 0), .5, .5, 'hands-red'); m = b.skin(Mesh(), 5000, 'RcRed', h=.12); P = np.concatenate([r[0] for r in m.parts['RcMarks']]).reshape(-1, 3)
    assert len(P) and np.abs(P[:, 1]+2).max() < .27 and (np.abs(b.field(P)) < .06).all()


def test_a_coil_faces_out_of_itself():
    import houses
    import yard
    for w, h, foot in ((1.2, 2.1, True), (1.2, 1.6, False), (.7, .7, False)):
        for a in (0., 1.3, 3.1, -1.2):
            m = Mesh(); houses.rim(m, (0, 0, 0), a, w, h, .1, foot=foot); o = np.array([math.cos(a), math.sin(a), 0.]); assert np.mean([(N @ o).mean() for rows in m.parts.values() for *_, N in rows]) > .4
    for side in (1, -1):
        class S: m = Mesh()
        yard.rail(S, [(0, 0, 0), (2, .3, .4), (4, .2, 1.)], side, 1.5, posts=False); top = max((P[..., 2].max(), N[np.unravel_index(P[..., 2].argmax(), P.shape[:2])][2]) for rows in S.m.parts.values() for P, _, _, N in rows); assert top[1] > .5


def test_a_lit_window_glows_to_whoever_looks_in():
    """The pane behind a slit and a tall window looks out of the wall, and the day behind a room's window looks into the room: turned about, a lit window is a black hole."""
    import border
    import earth
    import houses
    import rooms
    s = border.stone('Slit', 1); border.slit(s, (0, 0, 1.), 0.); assert s.m.parts['RcSilk'][0][3][..., 0].min() > .9
    s = earth.Site('Tall', 1); houses.window(s, np.array([0, 0, 1.5]), 0., .35, tall=1.); assert s.m.parts['RcGlass'][0][3][..., 0].min() > .9
    s = rooms.Room('Day', 1); rooms.chamber(s, (0, 0), 3., 0, 3.); rooms.tall_window(s, 0.); assert s.m.parts['RcView'][0][3][..., 0].max() < -.9


def test_a_coat_ends_in_crumbled_plaster_and_its_strips_face_the_room():
    b = body(); b.rule(lambda C, n: C[:, 2] > 1.4, 'RcOchre'); m = b.skin(Mesh(), 5000, 'RcRed', h=.12); P, U, C, N = (np.concatenate([r[i] for r in m.parts['RcEdges']]) for i in range(4)); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    assert len(P) > 60 and abs(P[..., 2].max()-1.45) < .05 and P[..., 2].min() > 1.4-.25          # it hangs from the edge of the upper coat over the lower
    assert (np.einsum('ni,ni->n', n, N.mean(1)) > 0).all()


def test_shells_look_out_of_the_counter_they_are_pressed_into():
    import rooms
    s = rooms.Room('Shells', 1); rooms.chamber(s, (0, 0), 3., 0, 3.); rooms.bench(s, [(1., -1.), (1., 1.)], 0, .9, .54, 'c'); rooms.shells(s, [(1., -1.), (1., 1.)], .25, .74, (-1, 0), 6, 5, .25)
    assert np.mean([r[3][..., 0].mean() for r in s.m.parts['RcSlip']]) < -.4
