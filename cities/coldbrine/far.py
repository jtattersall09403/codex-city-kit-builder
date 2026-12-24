"""python cities/coldbrine/far.py     The far model of every outdoor piece over 7.3 metres (512 units), both places.

Each is worked out from the near one. Big skins (rock, crown, roof, wall, floor) are melted down with their edges held; long members become four flat sides;
whatever is too small to be seen from where far models are drawn is left out. A far model has no colour of its own in the game, so the seven floors take theirs from one sheet, CbPans.
"""
import hashlib
import pickle
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import models
import paint
from stock import HERE, LEAF, PANE, PANS, mesh

OVER = 512/70
SHARE = 7.5
NOT = ("Bed", "PanSteps")                                    # under black water; and steps a hand high


def lumps(P):
    """Which body each triangle belongs to, by the corners they share."""
    _, i = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    i = i.reshape(-1, 3)
    e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]]])
    _, of = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (i.max()+1,)*2), directed=False)
    return of[i[:, 0]]


def area(P):
    return np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1)/2


def carried(P, UV, N, Q):
    """The picture's place on new triangles: each reads it off the old triangle nearest its middle, carried on past that one's edge."""
    m = Q.mean(1)
    _, near = cKDTree(P.mean(1)).query(m, k=min(8, len(P)))
    near = near.reshape(len(m), -1)
    n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])
    pn = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    pn /= np.maximum(np.linalg.norm(pn, axis=1), 1e-12)[:, None]
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    a = area(P)[near]
    k = near[np.arange(len(m)), np.argmax((pn[near]*n[:, None]).sum(-1)+.5*(a/np.maximum(a.max(1, keepdims=True), 1e-9)), 1)]
    A, B, C = P[k, 0], P[k, 1]-P[k, 0], P[k, 2]-P[k, 0]
    bb, bc, cc = (B*B).sum(1), (B*C).sum(1), (C*C).sum(1)
    det = np.maximum(bb*cc-bc*bc, 1e-12)
    d = Q-A[:, None]
    p, q = (d*B[:, None]).sum(-1), (d*C[:, None]).sum(-1)
    u, v = (cc[:, None]*p-bc[:, None]*q)/det[:, None], (bb[:, None]*q-bc[:, None]*p)/det[:, None]
    u, v = np.clip(u, -30, 30), np.clip(v, -30, 30)
    return UV[k, 0][:, None]+u[..., None]*(UV[k, 1]-UV[k, 0])[:, None]+v[..., None]*(UV[k, 2]-UV[k, 0])[:, None]


def melt(P, UV, N, want):
    import fast_simplification as fs
    V, i = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    F = i.reshape(-1, 3)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    if len(F) <= want:
        return P, UV, N
    v, f = fs.simplify(V.astype("f4"), F.astype("i4"), target_count=int(max(want, 4)), agg=5)
    Q = v[f].astype(float)
    Q = Q[area(Q) > 1e-5]
    _, k = cKDTree(P.reshape(-1, 3)).query(Q.reshape(-1, 3))
    return Q, carried(P, UV, N, Q), N.reshape(-1, 3)[k].reshape(-1, 3, 3)


def stick(P, UV):
    """Four flat sides from end to end."""
    X = P.reshape(-1, 3)
    c = X.mean(0)
    ax = np.linalg.svd(X-c, full_matrices=False)[2]
    t = (X-c) @ ax.T
    lo, hi = t.min(0), t.max(0)
    c = c+ax.T @ ((lo+hi)/2)
    h = (hi-lo)/2
    a, b = c-ax[0]*h[0], c+ax[0]*h[0]
    R = np.array([ax[0], ax[1], np.cross(ax[0], ax[1])])
    u0, u1 = np.quantile(UV[..., 0], (.05, .95))
    v0, v1 = np.quantile(UV[..., 1], (.2, .8))
    Q, W = [], []
    for n, m, hn, hm in ((R[1], R[2], h[1], h[2]), (R[2], -R[1], h[2], h[1]), (-R[1], -R[2], h[1], h[2]), (-R[2], R[1], h[2], h[1])):
        q = [a+n*hn-m*hm, a+n*hn+m*hm, b+n*hn+m*hm, b+n*hn-m*hm]
        w = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
        if np.cross(q[1]-q[0], q[2]-q[0]) @ n < 0:
            q, w = q[::-1], w[::-1]
        Q += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        W += [[w[0], w[1], w[2]], [w[0], w[2], w[3]]]
    return np.array(Q), np.array(W), h[1] > .16*h[0]


def cut(name, m):
    for share in (SHARE, 9., 11., 14.):                       # until it is a seventh or less
        out = _once(name, m, share)
        if out.count <= m.count/7:
            break
    return out


def _once(name, m, SHARE):
    out = mesh.Mesh()
    whole = m.count
    parts = m.merged()
    T = {}
    for mat, (P, UV, C, N) in parts.items():
        of = lumps(P)
        order = np.argsort(of, kind="stable")
        T[mat] = [(P[g], UV[g], N[g]) for g in np.split(order, np.flatnonzero(np.diff(of[order]))+1)]
    # each body's worth: how much of it is seen from far off
    rows = []
    for mat, L in T.items():
        for P, UV, N in L:
            X = P.reshape(-1, 3)
            e = np.sort(np.ptp(X, 0))[::-1]
            rows.append((mat, P, UV, N, area(P).sum(), float(np.linalg.norm(e))))
    if any(r[0] == LEAF for r in rows):                       # leaves: one in nine, thrice the breadth
        cards = [r for r in rows if r[0] == LEAF]
        rows = [r for r in rows if r[0] != LEAF]
        cards.sort(key=lambda r: hashlib.sha1(r[1].mean((0, 1)).round(2).tobytes()).digest())
        room = int(whole/SHARE*.42)
        n = 0
        for mat, P, UV, N, *_ in cards:
            if n+2 > room:
                break
            c = P.mean((0, 1))
            Q = P[np.argsort(-area(P))[:2]]                  # its two broadest faces
            k = np.argsort(-area(P))[:2]
            out.tris(mat, c+(Q-c)*1.9, UV[k], 1., N[k])
            n += 2
    left = whole/SHARE-out.count
    big = [r for r in rows if r[4] > 6. and len(r[1]) > 40]
    small = [r for r in rows if not (r[4] > 6. and len(r[1]) > 40)]
    small = [r for r in small if r[5] > 1.6 and r[4] > .25]
    small.sort(key=lambda r: -r[4])
    used = 0
    share = .38 if big else .95
    for mat, P, UV, N, a, d in small:
        n = min(len(P), 8)
        if used+n > left*share:
            break
        if len(P) <= 8:
            out.tris(mat, P, UV, 1., N)
        else:
            Q, W, flat = stick(P, UV)
            if flat:                                          # not a pole but several joined, or a board as broad as long: melted instead
                Q, W, _ = melt(P, UV, N, 14)
            out.tris(mat, Q, W, 1.)
        used += n
    left -= used
    tot = sum(r[4]**.75 for r in big)
    for mat, P, UV, N, a, d in big:
        out.tris(mat, *melt(P, UV, N, max(left*a**.75/tot, 6))[:2], 1.)
    if name.startswith("PanFloor"):
        out.parts = {PANS: [(P, None, C, N) for rows in out.parts.values() for P, _, C, N in rows]}
    return out


def _cut(a):
    k, parts = a
    m = mesh.Mesh()
    m.parts = parts
    q = cut(k, m)
    return k, q.parts


def pieces(place):
    P = models.pieces(place)
    R = {r[0]: r for r in models.refs(place)}
    sig = hashlib.sha1((HERE/"far.py").read_bytes()+b"".join((HERE/"draft"/"maps"/f"{k}.pkl").read_bytes()[:60] for k in models.FILES[place])).hexdigest()
    f = HERE/"draft"/"maps"/f"far-{place}.pkl"
    if f.exists():
        s, out = pickle.loads(f.read_bytes())
        if s == sig:
            return _mesh(out)
    jobs = []
    for k, m in P.items():
        lo, hi = m.bounds()
        if max(hi-lo) > OVER and not k.startswith(NOT) and k in R:
            jobs.append((k, m.parts))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        out = dict(ex.map(_cut, jobs))
    for k, parts in out.items():
        if PANS in parts:                                    # the floor's place in the sheet that shows them all
            o = np.array(R[k][1:3], float)
            parts[PANS] = [(p, (p[..., :2]+o-(paint.WEST, paint.SOUTH))/paint.SIDE, c, n) for p, _, c, n in parts[PANS]]
    f.write_bytes(pickle.dumps((sig, out)))
    return _mesh(out)


def _mesh(out):
    q = {}
    for k, parts in out.items():
        q[k] = mesh.Mesh()
        q[k].parts = parts
    return q


if __name__ == "__main__":
    for place in ("coldbrine", "marshgate"):
        near = models.pieces(place)
        for k, m in pieces(place).items():
            lo, hi = m.bounds()
            a, b = near[k].bounds()
            print(f"{k:12} {near[k].count:6} -> {m.count:5}  1/{near[k].count/m.count:.1f}  off by {np.abs(np.r_[lo-a, hi-b]).max():.2f} m, sheets {len(m.merged())}")
