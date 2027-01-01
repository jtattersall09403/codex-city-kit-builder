"""The wall of a cave, a mine or a cellar cut in rock, as it is at arm's length: bedded, split along joints, real shoulders and hollows that take the light.

    rockwall.over(m, f, s0, s1, 'CbRock', rows=(0., 2.1), holes=[outline])

f(s, v, d) -> points: the plain face, s metres along, v up, d metres out of the room (into the rock). Any face will do: a round cavern, a bent gallery, the back of a house.
A scan on a smooth wall is washed out from near by and drawn out over every bump; slabs stuck on it read as boards. Here five lengths of rock, 2.6 m by 2.4, are carved as solids (lite/rock.py), once in a
run, and laid one after another, each turned or not, overlapping, and bent to the face: none is known again. Keep a plain skin of the same sheet behind them, for the slits at their edges.
300 triangles a metre of wall and row. The sheet is a rock scan with cracks of its own, `tile` metres to a repeat. Collision stays the plain face's. First made for the Kothringi mine."""
import numpy as np
from shapely import contains_xy

from . import rock

_MADE = {}
LONG = 2.3                                          # metres from one length to the next: they overlap


def _square(g):
    """A block that breaks along its beds and joints: squared, its corners worn."""
    D = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.7, .7, 0), (-.7, .7, 0), (0, .7, .7), (0, .7, -.7)], float)+g.normal(0, .13, (10, 3))
    return D/np.linalg.norm(D, axis=1, keepdims=True), np.r_[g.uniform(.84, 1.04, 6), g.uniform(1.0, 1.22, 4)]


def length(k, tris=1500, dip=.30):
    """One carved length, made once: corners [n, 3, 3] (along, out toward the room, up), colours and normals. dip: how far its beds slope."""
    if (k, tris, dip) not in _MADE:
        g = np.random.default_rng(k+70); L = [((0, -.42, .95), (1.75, .44, 1.75))]
        for j in range(9): L.append(((-1.25+.5*(j % 6)+g.uniform(-.2, .2), -.20, .1+.62*(j*7 % 4)+g.uniform(-.1, .1)), (g.uniform(.34, .70), g.uniform(.22, .44), g.uniform(.20, .36))))
        with np.errstate(invalid='ignore'): q = rock.carve(k+310, L, tris, worn=.10, beds=(.34, .085, (dip, .04)), joints=[((1, .2, .25), g.uniform(-.9, .9), .03, .16), ((1, -.2, -.3), g.uniform(-.9, .9), .025, .12)], rough=.05, moss=0., depth=.30, grid=84, planes=_square)
        _MADE[k, tris, dip] = [np.nan_to_num(np.concatenate([np.asarray(c[i], float) for v in q.parts.values() for c in v])) for i in (0, 2, 3)]
    return _MADE[k, tris, dip]


def over(m, f, s0, s1, mat, rows=(0.,), seed=0, holes=(), keep=(), col=.74, tint=None, inset=.03, tile=2.6, tris=1500, dip=.30):
    """Carved rock over the face f from s0 to s1. rows: the height each row of lengths stands at, about 2.1 apart. holes: outlines (shapely, metres s and v) left open. keep: (from, to) stretches left bare.
    inset: how far it is set back, more where shelves and benches stand against it. tint(P, s, v) -> shade [n] or [n, 3]."""
    g = np.random.default_rng([abs(int(seed)), 19]); at = lambda a, b, d=0.: np.asarray(f(a.ravel(), b.ravel(), np.broadcast_to(d, a.shape).ravel()), float).reshape(*a.shape, 3)
    unit = lambda V: V/np.maximum(np.linalg.norm(V, axis=-1, keepdims=True), 1e-9)
    for r, v0 in enumerate(rows):
        for n, s in enumerate(np.arange(s0+LONG*(.45+.5*(r % 2)), s1+LONG*.2, LONG)):
            P, C, N = length(int(g.integers(5)), tris, dip); turn = -1. if g.random() < .5 else 1.; q, v, y = s+P[..., 0]*turn, v0+P[..., 2], P[..., 1]
            ok = (N[..., 1].mean(1) > -.10) & (y.max(1) > -.20) & (q.min(1) > s0-.25) & (q.max(1) < s1+.25) & (v.max(1) > 0.)          # what looks into the room
            for h in holes: ok &= ~contains_xy(h, q, v).any(1)
            for a, b in keep: ok &= ~((q.max(1) > a) & (q.min(1) < b))
            e = np.clip((np.abs(P[..., 0])-.95)/.45, 0, 1); h = np.clip((P[..., 2]-1.85)/.50, 0, 1); w = np.maximum(e*e*(3-2*e), h*h*(3-2*h)); y = y-(y+.16)*w          # it sinks into the wall at its ends and its head: an edge that ends in the air is paper
            if not ok.any(): continue
            q, v, y, w, P, C, N = q[ok], np.maximum(v[ok], -.2), y[ok], w[ok][..., None], P[ok], C[ok], N[ok]; e = .04
            X = at(q, v, inset-.06-y); along, up, room = unit(at(q+e, v)-at(q-e, v)), unit(at(q, v+e)-at(q, v-e)), unit(at(q, v, -e)-at(q, v, e)); NX = unit(along*(N[..., 0]*turn)[..., None]+up*N[..., 2:]+room*N[..., 1:2])
            k = np.abs(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])).argmax(1)[:, None, None]; pick = lambda w: np.take_along_axis(P, np.array(w)[k].repeat(3, 1), 2)[..., 0]
            uv = np.stack([pick([1, 0, 0]), pick([2, 2, 1])], -1)/tile+[.37*n+.5*r, .21*n]          # from the side each triangle looks to, so nothing is drawn out
            lum = C.mean(-1, keepdims=True); c = np.clip(.38+.62*lum/max(float(np.percentile(lum, 80)), 1e-6), .34, 1.); c = (c*(1-w)+.84*w)*np.broadcast_to(np.asarray(col, float), 3)*np.array([1., .96, .90])
            if tint is not None: c = c*np.asarray(tint(X.reshape(-1, 3), q.ravel(), v.ravel()), float).reshape(*q.shape, -1)
            if np.median(np.einsum('ij,ij->i', np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]), NX.mean(1))) < 0: X, uv, c, NX = X[:, ::-1], uv[:, ::-1], c[:, ::-1], NX[:, ::-1]
            m.tris(mat, X, uv, np.clip(c, 0, 1), NX)
    return m
