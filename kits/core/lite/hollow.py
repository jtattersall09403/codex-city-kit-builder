"""Rooms and ways hollowed out of rock, clay or peat: say the empty space, get its skin.

    d = hollow.any_of(hollow.way(P, [(0, -3, 0), (0, 3, -2)], 1.3, 2.6), hollow.room(P, (0, 0, 0), (6, 4, 3), .5))
    hollow.skin(m, 'rock', space, lo, hi, cell=.28, rough=.14, keep=lambda P: ...)      # into a Mesh, seen from inside

`space(P)` gives metres to the edge of the empty space at each point, below nought inside it. Shapes: `room` (rounded box), `way` (a passage
along a line, flat under foot), `ball`; joined by `any_of`, taken from each other by `less`, melted together with `soft` metres.
The skin is cut off clean at the planes of lo and hi, so a way that runs out through one of them is open there and meets the next piece:
within `ease` metres of those planes the roughness fades away, so every mouth of one shape is the same mouth.
"""
import numpy as np
from .cliff import normals, simplify
from .mesh import TILE
from .rock import _noise


def room(P, at, size, r=.4):
    """A rounded box standing on `at` (the middle of its floor): size is wide, deep, high."""
    h = np.asarray(size, float)/2; q = np.abs(P-(np.asarray(at, float)+[0, 0, h[2]]))-(h-r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r


def way(P, line, half, high, r=None):
    """A passage along a line of floor points: `half` its half width, `high` its height, its shoulders rounded by r, its floor level across."""
    L = np.asarray(line, float); r = min(half, high/2)*.75 if r is None else r; best = np.full(P.shape[:-1], 1e9)
    for a, b in zip(L, L[1:]):
        d = b-a; n = d[:2]@d[:2]; t = np.clip(((P[..., :2]-a[:2])@d[:2])/max(n, 1e-9), 0, 1); s = np.linalg.norm(P[..., :2]-(a[:2]+t[..., None]*d[:2]), axis=-1); z = P[..., 2]-(a[2]+t*d[2])
        top = np.stack((s-(half-r), z-(high-r)), -1); arch = np.where(z > high-r, np.linalg.norm(np.maximum(top, 0), axis=-1)+np.minimum(top.max(-1), 0)-r, s-half); best = np.minimum(best, np.maximum(arch, -z))
    return best


def ball(P, at, size): q = (P-np.asarray(at, float))/np.asarray(size, float); k = np.linalg.norm(q, axis=-1); return (k-1)*float(np.min(size))


def any_of(*D, soft=0.):
    out = D[0]
    for d in D[1:]:
        if soft: h = np.clip(.5+.5*(d-out)/soft, 0, 1); out = d*(1-h)+out*h-soft*h*(1-h)
        else: out = np.minimum(out, d)
    return out


def less(a, *B, soft=0.):
    for b in B: a = -any_of(-a, b, soft=soft) if soft else np.maximum(a, -b)
    return a


def skin(m, mat, space, lo, hi, cell=.28, rough=.12, wave=1.3, seed=1, floor=.3, ease=.8, tris=None, col=1., tint=None, open_='xy', sharp=.55, floors=None):
    """floor: the share of the roughness left on what faces up. floors: another material for what is walked on. tint(P, N): colour. Gives (corners, triangles)."""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.maximum(np.rint((hi-lo)/cell).astype(int), 2); ax = [np.linspace(a, b, k+1) for a, b, k in zip(lo, hi, n)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D = space(X)
    if rough:
        e = np.ones(D.shape)
        for i, k in enumerate('xyz'):
            if k in open_: e = np.minimum(e, np.clip(np.minimum(X[..., i]-lo[i], hi[i]-X[..., i])/ease, 0, 1))
        g = np.gradient(D, *ax); up = np.clip(-g[2]*1.4, 0, 1); near = np.abs(D) < 3*cell+rough*2; q = np.zeros(D.shape); q[near] = _noise(X[near], seed, wave, 4); D = D+rough*q*e*(1-(1-floor)*up)
    V, T, _, _ = marching_cubes(D, 0., spacing=tuple((hi-lo)/n)); V = V+lo
    if tris: V, T = simplify(V, T, tris)
    c = V[T].mean(1); e = .3*cell; f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); f /= np.maximum(np.linalg.norm(f, axis=1), 1e-12)[:, None]
    if np.median(space(c+f*e)-space(c-f*e)) > 0: T = T[:, ::-1]; f = -f
    N = normals(V, T, sharp)[0]; P = V[T]; k = np.abs(f)*[1., 1., 1.15]; a = k.argmax(1); U = np.where((a == 0)[:, None, None], P[..., [1, 2]], np.where((a == 1)[:, None, None], P[..., [0, 2]], P[..., [0, 1]]))
    C = np.ones(P.shape)*np.asarray(col, float) if tint is None else np.asarray(tint(P.reshape(-1, 3), N.reshape(-1, 3))).reshape(P.shape); walk = f[:, 2] > .72
    for name, on in ((mat, ~walk if floors else np.ones(len(T), bool)), (floors, walk)):
        if name and on.any(): m._put(name, P[on], U[on]/TILE.get(name, 1.), C[on], N[on])
    return V, T
