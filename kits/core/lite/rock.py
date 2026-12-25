"""Rock for any city: sculpted as a solid, cut down to a game mesh, coloured by its own hollows and moss.

    m = rock.carve(seed, lobes=[(centre, radii), ...], tris=500, **character)

A rock is a few broken blocks grown together. Each block is a set of random planes with worn edges, so it has faces, shoulders and
corners where a noisy ball has none. Beds (parallel ledges), joints (straight splits through the whole rock) and cuts (boxes sawn out by
a quarryman) are taken from the solid itself, then a thinner takes away every triangle that does not show. A second or less each, no bake.

Character is what tells one country's rock from another's: `worn` rounds the edges (.05 fresh, .35 river worn), `beds` = (spacing, depth,
tilt), `joints` = [(direction, offset, width, depth)], `rough` = lumps in metres, `moss` = how much of the top is green, `sides` = planes a block; `planes` = a function of the dice
that gives a block's own planes (directions, distances from its middle) where a stone breaks square.
The mesh is open underneath, `m.depth` metres below its zero, where the ground hides it. `m.hulls` holds the convex solids to collide
with, `m.far` the far model. Its picture is `rock` of kits/core/sheets/stone.py. Look in docs/kits.md, Rocks and cliffs, before you carve new ones.
Needs scikit-image and fast-simplification. First made for Tsonac (its ten shapes: cities/tsonac/exterior/ts_rocks.py).
"""
from math import pi
import numpy as np
from .mesh import Mesh
from .collide import follow_form

SPAN = 4.0                                          # metres across the sheet
MOSS = np.array((.62, .98, .22))


def _noise(P, seed, wave, octaves=4, gain=.5):
    """Smooth value noise at points, about -1..1. wave is the longest bump in metres."""
    from scipy.ndimage import map_coordinates
    g = np.random.default_rng(seed); out = 0.; a = 1.
    for o in range(octaves):
        T = g.random((16, 16, 16)) * 2 - 1
        out = out + a * map_coordinates(T, (P / (wave / 2 ** o) + g.uniform(0, 16, 3)).reshape(-1, 3).T, order=1 if o > 1 else 2, mode='grid-wrap').reshape(P.shape[:-1]); a *= gain
    return out


def _dirs(g, n):
    """Directions spread evenly, then shaken."""
    i = np.arange(n) + .5; z = 1 - 2 * i / n; a = pi * (1 + 5 ** .5) * i + g.uniform(0, 6.28); r = np.sqrt(1 - z * z)
    d = np.column_stack((r * np.cos(a), r * np.sin(a), z)) + g.normal(0, .26, (n, 3))
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def carve(seed, lobes, tris=500, worn=.14, sides=15, beds=None, joints=(), cuts=(), rough=.06, moss=.6, depth=.5, grid=72, name='rock', mat='rock', planes=None):
    import fast_simplification as fs
    from skimage.measure import marching_cubes
    from scipy.ndimage import gaussian_filter, label, map_coordinates
    g = np.random.default_rng(seed); C = np.array([l[0] for l in lobes], float); R = np.array([np.broadcast_to(l[1], 3) for l in lobes], float)
    lo, hi = (C - R * 1.4).min(0), (C + R * 1.4).max(0); lo[2] = max(lo[2], -depth - .25); h = float((hi - lo).max() / grid)
    ax = [np.arange(a - 2 * h, b + 3 * h, h) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    size = float(R.mean()); Q = P + .10 * size * np.stack([_noise(P, seed * 7 + i, size * 1.7, 2) for i in range(3)], -1)
    F = None
    for i, (c, r) in enumerate(zip(C, R)):
        D, off = planes(g) if planes else (_dirs(g, sides), g.uniform(.80, 1.06, sides)); k = 1 / max(worn, .02) * 3
        q = (Q - c) / r; v = (q @ D.T - off) * k; top = v.max(-1)
        f = (top + np.log(np.exp(v - top[..., None]).sum(-1))) / k * r.min()
        F = f if F is None else np.minimum(F, f) - .05 * size * np.exp(-np.abs(F - f) / (.10 * size))     # blocks meet in a soft crease
        _dirs(g, 60)                                # dice thrown and not used: without them every rock already made would change its shape
    if beds:
        gap, deep, tilt = beds; n = np.array((np.sin(tilt[0]), np.sin(tilt[1]), 1.)); n /= np.linalg.norm(n)
        t = Q @ n / gap + .55 * _noise(P, seed + 40, size * 1.3, 3); f = t - np.floor(t); keep = np.clip(.35 + 1.5 * _noise(P, seed + 41, size * 1.2, 2), 0, 1)
        F = F + deep * keep * np.where(f < .86, (f / .86) ** 2, ((1 - f) / .14)) * g.uniform(.45, 1.1, 64)[np.floor(t).astype(int) % 64]     # each bed stands out by its own amount and dies away along the rock
    for d, o, w, deep in joints:
        d = np.asarray(d, float) / np.linalg.norm(d); t = np.abs(Q @ d - o + .20 * size * _noise(P, seed + 50, size * 1.1, 4)); k = np.clip(.65 + 1.2 * _noise(P, seed + 51, size * 1.2, 2), .12, 1.3); F = F + deep * k * np.exp(-(t / (w * (.6 + 1.1 * k))) ** 1.4)
    F = F + rough * _noise(P, seed + 60, size * .8, 5, .55)
    F = gaussian_filter(F, .9)                      # no fin thinner than the grid can hold
    for a, b in cuts:                               # sawn faces stay straight: cut after the weather has been at the rest
        a, b = np.asarray(a, float), np.asarray(b, float); F = np.maximum(F, -np.max(np.abs(P - (a + b) / 2) - (b - a) / 2, -1))
    F = np.maximum(F, -(P[..., 2] + depth))
    for i in range(3):                              # closed at the block's own sides, however far a lump reaches
        E = np.moveaxis(F, i, 0); E[0] = np.maximum(E[0], h); E[-1] = np.maximum(E[-1], h)
    part, n = label(F < 0)
    if n > 1:                                       # a chip that hangs by nothing goes
        F = np.where((part > 0) & (part != np.bincount(part.ravel())[1:].argmax() + 1), h, F)
    hole, n = label(F >= 0)
    if n > 1:                                       # nor a bubble inside
        F = np.where((hole > 0) & (hole != np.bincount(hole.ravel())[1:].argmax() + 1), -h, F)
    hulls = follow_form(F, ax)                           # the solid to collide with comes from the finished rock: its ledges, splits and sawn faces are in it
    V, T, *_ = marching_cubes(F, 0, spacing=(h,) * 3); V = V + [a[0] for a in ax]
    base = V[T][:, :, 2].max(1) < -depth + 1.2 * h; T = T[~base]
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); G = np.stack(np.gradient(gaussian_filter(F, .7), h), -1)
    at = lambda A, p: map_coordinates(A, ((p - [a[0] for a in ax]) / h).T, order=1, mode='nearest')
    if (n * np.column_stack([at(G[..., i], V[T].mean(1)) for i in range(3)])).sum() < 0:
        T = T[:, ::-1]
    v0, t0 = V.astype('f4'), T.astype('i4')

    def skin(tris):
        if len(t0) > tris:
            V, T = v0, t0
            for agg in (3, 5, 7):                       # the gentlest cut that gets there
                V, T = fs.simplify(v0, t0, target_count=int(tris), agg=agg)
                if len(T) < tris * 1.1:
                    break
        else:
            V, T = v0, t0
        V = V.astype(float); used = np.unique(T); re = np.zeros(len(V), int); re[used] = np.arange(len(used)); V, T = V[used], re[T]
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); area = np.linalg.norm(fn, axis=1); ok = area > 1e-6; T, fn, area = T[ok], fn[ok], area[ok]; fu = fn / area[:, None]
        # a corner shades with the faces that lie near its own plane, so an edge stays an edge
        N = np.zeros((len(T), 3, 3)); by = [[] for _ in V]
        for i, t in enumerate(T):
            for v in t:
                by[v].append(i)
        for i, t in enumerate(T):
            for j, v in enumerate(t):
                q = np.array(by[v]); q = q[fu[q] @ fu[i] > .62]; s = (fn[q]).sum(0); N[i, j] = s / np.linalg.norm(s)
        # hollows dark, edges pale, moss where rain lies
        vn = np.zeros_like(V); np.add.at(vn, T.ravel(), np.repeat(fn, 3, 0)); vn /= np.linalg.norm(vn, axis=1, keepdims=True)
        curve = np.clip((at(F, V + vn * .16 * size) - at(F, V) - (at(F, V) - at(F, V - vn * .16 * size))) / (.09 * size), -1, 1)
        tone = .95 + .30 * curve + .10 * _noise(V, seed + 70, size * .9, 2)
        wet = np.clip((vn[:, 2] - .28 + .50 * _noise(V, seed + 71, size * .8, 3) + .25 * np.maximum(0, -curve)) / .30, 0, 1) * moss
        foot = .72 + .28 * np.clip((V[:, 2] + .1) / (.5 * size), 0, 1)
        col = (tone * foot)[:, None] * (1 + (MOSS - 1) * wet[:, None])
        # one flat picture a face, turned to the axis it faces; the sheet has no direction so the change of axis is lost in the grain
        axis = np.abs(fu * (1, 1, 1.15)).argmax(1); o = g.random(2); uv = np.empty((len(T), 3, 2)); p = V[T]
        for a, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            k = axis == a; uv[k] = np.stack((p[k][..., i], -p[k][..., j]), -1) / SPAN + o + a * .37
        return V, np.concatenate((p, N, uv, np.clip(col, .12, 1.25)[T]), -1)

    def torn(a):
        """Is there a hole to see through above the skirt? (A closed slit between three corners on one line is none.)"""
        P, i = np.unique(np.round(a[..., :3], 4).reshape(-1, 3), axis=0, return_inverse=True); i = i.reshape(-1, 3); E = i[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
        have = set(map(tuple, E.tolist())); e = np.array([q for q in have if q[::-1] not in have])
        if not len(e):
            return False
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        ring = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(P),) * 2), directed=False)[1][e[:, 0]]
        for r in np.unique(ring):
            q = P[e[ring == r]]
            if q[..., 2].min() > -depth + 2 * h and np.linalg.norm(np.cross(q[:, 0] - q[0, 0], q[:, 1] - q[0, 0]).sum(0)) / 2 > .001:
                return True
        return False
    for more in range(0, 160, 16):
        V, a = skin(tris + more)
        if not torn(a):
            break
    else:
        raise ValueError(f'{name} {seed}: a hole no thinning closes')
    def made(a):
        m = Mesh(); m._put(mat, a[..., :3], a[..., 6:8], a[..., 8:11], a[..., 3:6]); return m
    m = made(a); m.far = made(skin(max(40, tris * .16))[1]); m.depth = depth
    for q in hulls:
        m.hull(q)
    m.reach = float(np.percentile(np.hypot(V[:, 0], V[:, 1]), 96)); m.top = float(V[:, 2].max())
    return m
