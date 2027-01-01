"""The stones every xanmeer piece is laid from: single blocks, courses of them, swept mouldings, and the weather on them.

Metres. A run looks towards -y: x runs along it, left to right as you face it, z is up. `R` is a random.Random: the same seed lays the same stones.
"""
import math
import random

import numpy as np

import xanlook as look
from lite import mesh

U = 1.8288                      # the module: 128 game units
SLAB = 'XanSlab'
_C = np.array([(x, y, z) for z in (0, 1) for y in (-.5, .5) for x in (-.5, .5)])          # corners by bits: x 1, y 2, z 4
_AX = dict(l=(0, 0), r=(0, 1), f=(1, 0), k=(1, 1), d=(2, 0), u=(2, 1))                     # left, right, front, back, down, up


def _topology():
    """The faces, worn edges and corners of a block with the faces each belongs to."""
    F = {n: [i for i in range(8) if (i >> a & 1) == s] for n, (a, s) in _AX.items()}
    out = []
    for n, c in F.items():
        a, s = _AX[n]; o = [k for k in range(3) if k != a]; c = sorted(c, key=lambda i: math.atan2((i >> o[1] & 1)-.5, (i >> o[0] & 1)-.5)); out.append(([(i, n) for i in c], (n,)))
    names = list(_AX)
    for i, p in enumerate(names):
        for q in names[i+1:]:
            if _AX[p][0] == _AX[q][0]: continue
            e = [c for c in F[p] if c in F[q]]; out.append(([(e[0], p), (e[1], p), (e[1], q), (e[0], q)], (p, q)))
    for i in range(8): out.append(([(i, n) for n in names if i in F[n]], tuple(n for n in names if i in F[n])))
    return out


TOP = _topology()


def rot(yaw=0., pitch=0., roll=0.):
    """x along, turned by yaw about z, then nose up by pitch about its own y, then rolled about its length."""
    c, s = math.cos(yaw), math.sin(yaw); A = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    c, s = math.cos(pitch), math.sin(pitch); B = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    c, s = math.cos(roll), math.sin(roll); return A @ B @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def block(m, at, size, A=None, ch=.03, hide='', mat=SLAB, tone=1., R=None, rough=0., taper=0.):
    """One dressed stone standing on `at` (the middle of its foot). ch: how worn its edges are; rough: how far a corner may be gone; hide: faces nobody sees, of l r f k d u."""
    R = R or random.Random(repr(np.round(at, 2).tolist())); s = np.array(size, float); A = np.eye(3) if A is None else A
    C = _C*s; C[4:, :2] *= 1-taper
    if rough: C = C*(1-np.array([[R.random()**3*rough for _ in range(3)] for _ in range(8)]))
    ch = min(ch, .3*s.min()); I = {}
    for n, (a, side) in _AX.items():
        for i in range(8):
            if (i >> a & 1) != side: continue
            p = C[i].copy()
            for k in range(3):
                if k != a and not any(_AX[h] == (k, i >> k & 1) for h in hide): p[k] -= ch*(1 if i >> k & 1 else -1)*(.7+.6*R.random() if rough else 1)
            I[i, n] = p
    o = np.array([R.random(), R.random()]); tone = tone*(R.uniform(.86, 1.08) if np.ndim(tone) == 0 else np.ones(3)*R.uniform(.9, 1.06)); mid = np.array([0, 0, s[2]/2]); k = mesh.TILE.get(mat, 1.)
    flat = lambda n, p: (np.array([p[1], p[2]]) if n in 'lr' else np.array([p[0], p[2]]) if n in 'fk' else np.array([p[0], p[1]]))/k+o
    N = {n: np.eye(3)[a]*(1 if q else -1) for n, (a, q) in _AX.items()}
    P, UV, NN = [], [], []
    for c, ns in TOP:
        if any(n in hide for n in ns): continue
        q = [I[i, n] for i, n in c]; g = np.cross(q[1]-q[0], q[2]-q[0]); w = np.mean(q, 0)-mid
        if g @ np.sum([N[n] for n in ns], 0) < 0: c, q = c[::-1], q[::-1]
        uv = [flat(ns[0], v) for v in q]; nn = [N[n] for _, n in c]
        for t in ((0, 1, 2), (0, 2, 3))[:len(q)-2]: P.append([q[i] for i in t]); UV.append([uv[i] for i in t]); NN.append([nn[i] for i in t])
    if P: m.tris(mat, np.array(P) @ A.T+np.asarray(at, float), UV, np.ones(3)*tone, np.array(NN) @ A.T)
    return np.array([C[i] for i in range(8)]) @ A.T+np.asarray(at, float)


def cuts(R, L, long, jit=.18):
    n = max(1, round(L/long)); return [0.]+[L*(i+R.uniform(-jit, jit))/n for i in range(1, n)]+[L]


def _blunt(S, T, n, turn=.48):
    """Normals for a stone's faces that run round its small bevels, so that an edge reads as worn and a great face stays flat: each corner takes the faces within about sixty degrees of its own, each by its size."""
    a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1); N = np.empty((len(S), 3, 3))
    for i, c in enumerate(S):
        for j in range(3): v = T[i, j]; k = np.flatnonzero((np.abs(T-v).max(-1) < 1e-7).any(1) & (n @ n[i] > turn)); q = (n[k]*a[k, None]).sum(0); N[i, j] = q/np.linalg.norm(q)
    return N


def broken(m, at, size, A=None, R=None, mat=SLAB, tone=1., worn=.10, snaps=2):
    """A stone that fell or was torn off: no face square to another, its edges blunt, one to three corners gone with a fresh paler break. It stands on `at` as `block` does. Returns its corners, for a solid. 30 to 60 triangles."""
    from scipy.spatial import ConvexHull
    R = R or random.Random(repr(np.round(at, 2).tolist())); s = np.array(size, float); A = np.eye(3) if A is None else A; Q = []; gone_ = {R.randrange(8) for _ in range(snaps)}
    for i, c in enumerate(_C):
        c = np.array(c, float); side = np.where([i >> k & 1 for k in range(3)], 1., -1.); p = c*(1-np.array([R.uniform(0, .26) for _ in range(3)]))
        for k in range(3): q = p.copy(); q[k] -= side[k]*(R.uniform(.30, .66) if i in gone_ else worn*R.uniform(.5, 1.5)); Q.append(q)
    Q = np.array(Q); Q[:, 2] -= Q[:, 2].min(); Q = Q*s; h = ConvexHull(Q); T = Q[h.simplices]; n = h.equations[:, :3]; turn = (np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])*n).sum(1) < 0; T[turn] = T[turn][:, ::-1]; k = mesh.TILE.get(mat, 1.); o = np.array([R.random(), R.random()])
    if max(s) > .34:                                            # a great one is seen close: its faces are broken again, and dip and swell
        A1, B1, C1 = T[:, 0], T[:, 1], T[:, 2]; big = np.linalg.norm(np.cross(B1-A1, C1-A1), axis=1) > .035*max(s)**2
        if big.any():
            o_ = R.uniform(0, 40); E = [np.stack([x[big] for x in q], 1) for a, b, c, in ((A1, B1, C1),) for q in ((a, (a+b)/2, (a+c)/2), ((a+b)/2, b, (b+c)/2), ((a+c)/2, (b+c)/2, c), ((a+b)/2, (b+c)/2, (a+c)/2))]; near_ = np.round(np.concatenate([(A1+B1)/2, (B1+C1)/2, (A1+C1)/2]), 5); own = {tuple(v) for v in np.round(np.concatenate([(A1[big]+B1[big])/2, (B1[big]+C1[big])/2, (A1[big]+C1[big])/2]), 5)}; cnt = {}
            for v in np.round(np.concatenate([(A1[big]+B1[big])/2, (B1[big]+C1[big])/2, (A1[big]+C1[big])/2]), 5): cnt[tuple(v)] = cnt.get(tuple(v), 0)+1
            G = np.concatenate(E); mid = T.reshape(-1, 3).mean(0); flat = G.reshape(-1, 3); key_ = [tuple(v) for v in np.round(flat, 5)]; w_ = np.array([cnt.get(v, 0) == 2 for v in key_]); d_ = (flat-mid)/np.maximum(np.linalg.norm(flat-mid, axis=1), 1e-9)[:, None]; flat = flat+d_*(w_*max(s)*(.050*noise(flat+o_, 4./max(s))-.012))[:, None]
            G = flat.reshape(-1, 3, 3); T = np.concatenate([T[~big], G]); q_ = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); l_ = np.linalg.norm(q_, axis=1); T, n = T[l_ > 1e-9], (q_/np.maximum(l_, 1e-12)[:, None])[l_ > 1e-9]
    g = np.abs(n); ax = g.argmax(1); uv = np.stack([T[np.arange(len(T)), :, :][..., [1, 2]], T[..., [0, 2]], T[..., [0, 1]]])[ax, np.arange(len(T))]/k+o; fresh = g.max(1) < .80; col = tone*np.where(fresh, 1.12, 1.)*(.94+.10*n[:, 2])*np.array([R.uniform(.96, 1.04) for _ in range(len(T))]); W = T @ A.T+np.asarray(at, float); N = _blunt(T, T, n) @ A.T; m.tris(mat, W, uv, np.repeat(col[:, None, None], 3, 1)*np.ones(3), N)
    return Q @ A.T+np.asarray(at, float)


def course(m, a, b, z, high, out, deep, R, long=1.3, ch=.035, hide='kd', loose=.012, gone=0., mat=SLAB, tone=1., rough=0., pitch=0., gap=.006, signs=None):
    """A run of stones from a to b (xy), their face `out` metres in front of the line and `deep` thick. gone: the share that has fallen. signs: a band of the trim sheet cut into the face of each, its own piece of it."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.hypot(*d); d = d/L; n = np.array([d[1], -d[0]]); y = math.atan2(d[1], d[0]); q = cuts(R, L, long); left = []
    for i, (s, e) in enumerate(zip(q, q[1:])):
        if gone and R.random() < gone: left.append((s, e)); continue
        w = e-s-gap; c = a+d*(s+e)/2+n*(out-deep/2+R.uniform(-1, 1)*loose)
        zz = z+R.uniform(-.4, .2)*loose; A = rot(y+R.uniform(-1, 1)*loose*.8); block(m, (*c, zz), (w, deep, high+R.uniform(-1, 1)*loose), A, ch, hide, mat, tone, R, rough)
        if signs: import xanlook as look; v0, v1, t = look.BAND[signs]; o = ch+.006; hh = high-2*o; k = t/hh/4; u = R.random(); m.quad('XanTrim', *[np.array((*c, zz))+A @ np.array((g*(w/2-o), -deep/2-.004, o+hh*t_)) for g, t_ in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(u, v0), (u+(w-2*o)*k, v0), (u+(w-2*o)*k, v1), (u, v1)], .95)
    return left


def off(path, d, closed=False):
    """A path moved out by d, to the right of the way it runs, its corners mitred."""
    p = np.asarray(path, float)
    if closed: return mesh.inset(p, -d)
    e = np.diff(p, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); q = p.copy()
    q[0] += n[0]*d; q[-1] += n[-1]*d
    for i in range(1, len(p)-1): w = n[i-1]+n[i]; q[i] += w*d/max((w @ w)/2, .2)
    return q


def sweep(m, path, rows, closed=False, tone=1., every=1.9):
    """A moulding: rows of (out0, z0, out1, z1, sheet, how) along a path. how: None for the sheet by the metre, a name of look.BAND to fit that band between the two edges, or a number that darkens it."""
    P = np.asarray(path, float); P = np.vstack([P, P[:1]]) if closed else P; run = 0.
    for i in range(len(P)-1):
        L = np.hypot(*(P[i+1]-P[i])); n = max(1, round(L/every))
        for d0, z0, d1, z1, mat, how in rows:
            a, b = off(path, d0, closed), off(path, d1, closed); a, b = [np.vstack([q, q[:1]]) if closed else q for q in (a, b)]; dark = how if isinstance(how, float) else 1.; high = math.hypot(z1-z0, d1-d0)
            for j in range(n):
                s, e = j/n, (j+1)/n; A = [np.r_[a[i]+(a[i+1]-a[i])*t, z0] for t in (s, e)]; B = [np.r_[b[i]+(b[i+1]-b[i])*t, z1] for t in (s, e)]
                if isinstance(how, str): v0, v1, tall = look.BAND[how]; k = tall/high/4; uv = [((run+L*s)*k, v0), ((run+L*e)*k, v0), ((run+L*e)*k, v1), ((run+L*s)*k, v1)]
                else: k = mesh.TILE.get(mat, 1.); f = lambda q, t: ((run+L*t)/k, q/k); uv = [f(z0+d0, s), f(z0+d0, e), f(z0+d0+high, e), f(z0+d0+high, s)]
                m.quad(mat, A[0], A[1], B[1], B[0], uv, tone*dark)
        run += L


def noise(P, k=1., s=0.):
    x, y, z = np.asarray(P, float).reshape(-1, 3).T*k
    return (np.sin(.71*x+1.13*z+s)+np.sin(.93*y-.57*z+1.7*s)+np.sin(.37*x-.61*y+.83*z+2.3+s)+.6*np.sin(1.9*x+2.3*y-1.1*z+s))/3.6


def weather(m, foot=0., damp=.9, green=.7, skip=('XanGlow', 'XanMetal', 'XanLeaf', 'XanMoss', 'XanCloth', 'XanGoods')):
    """Damp climbing from the foot, moss where rain lies, tone that drifts across the stones."""
    for k, rows in m.parts.items():
        if k in skip: continue
        for i, (P, UV, C, N) in enumerate(rows):
            p, n = P.reshape(-1, 3), N.reshape(-1, 3); d = np.clip((p[:, 2]-foot)/damp, 0, 1)**.7; g = green*np.clip(n[:, 2]*.9-.25+.5*noise(p, .9, 3.), 0, 1)+green*.7*(1-d)
            c = (1+.09*noise(p, .55))[:, None]*(1-(1-d[:, None])*(.34, .28, .42))*(1-np.clip(g, 0, 1)[:, None]*(.34, .14, .52)); rows[i] = (P, UV, np.clip(C*c.reshape(P.shape), 0, 1), N)
    return m


def hull(m, P): m.hull(np.asarray(P, float).reshape(-1, 3))


def prism(m, xy, z0, z1):
    """A solid to stand on or be stopped by, over a convex outline."""
    q = np.asarray(xy, float); hull(m, np.vstack([np.column_stack((q, np.full(len(q), z))) for z in (z0, z1)]))
