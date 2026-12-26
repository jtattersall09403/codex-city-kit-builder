"""A cliff cut to the hill it stands in: one skin along a line, broken into beds and blocks, thinned to a game mesh.

    face(m, line, brow, foot, seed, tris)       # line walked with the open air on its right hand; brow and foot: a height for each point

Lumps of carved rock set on a slope read as lumps on a lawn. Here the brow meets the grass and the foot goes under the fallen stone, and a
metre costs 35 to 60 triangles. The hill's own ground stands behind it: `behind(X, Y, z, ...)` cuts the game's grid back so that none comes through."""
import math
import numpy as np
from kit import *
from lite import collide
from lite.rock import _noise, MOSS

OUT = 2.1          # metres the foot stands out from the brow


def _line(line, step):
    P = np.array(line, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; S = np.linspace(0, s[-1], max(2, round(s[-1]/step))+1)
    from scipy.interpolate import PchipInterpolator
    Q = np.column_stack([PchipInterpolator(s, P[:, k])(S) for k in (0, 1)]) if len(P) > 2 else np.column_stack([np.interp(S, s, P[:, k]) for k in (0, 1)]); t = np.gradient(Q, axis=0); t /= np.hypot(*t.T)[:, None]; return s, S, Q, np.column_stack((t[:, 1], -t[:, 0]))


def face(m, line, brow, foot, seed=1, tris=1200, bed=.85, deep=.8, ends=(1, 1), moss=.8, step=.24, solid=True, dip=.05, lean=OUT, turf=0, back=0., land=None):
    import fast_simplification as fs
    r = np.random.default_rng(seed); s, S, Q, N = _line(line, step); B = np.interp(S, s, brow); F = np.interp(S, s, foot); L = S[-1]; end = np.clip(np.minimum(S/3. if ends[0] else 9., (L-S)/3. if ends[1] else 9.), 0, 1)**.7
    top = float(B.max()); low = float(F.min())-1.1; R = np.arange(0, 1.0001, step/max(top-low, 1.5)); H, X = np.meshgrid(R, S, indexing='ij'); z0 = F-1.1; Zz = z0+(B-z0)*H          # rows follow brow and foot
    W = Zz-dip*X+.35*_noise(np.stack([X, Zz*0, Zz*.3], -1), seed+3, 9., 3)                         # beds dip a little along the hill
    edges = np.cumsum(r.uniform(.55, 1.5, 60)*bed)+low-3-dip*L*(dip > 0); k = np.searchsorted(edges, W); t = (W-edges[k-1])/(edges[k]-edges[k-1]); out = np.zeros_like(W)
    for b in np.unique(k):                                                                        # each bed is a row of blocks, each block out by its own amount
        g = np.random.default_rng(seed*100+int(b)); c = np.cumsum(g.uniform(1.1, 3.8, int(L/1.1)+6))-3; j = np.searchsorted(c, X); a = g.uniform(0, 1, len(c)+2)**1.3*deep+g.uniform(-.25, .25)*deep; near = np.minimum(X-c[np.clip(j-1, 0, len(c)-1)], c[np.clip(j, 0, len(c)-1)]-X); q = k == b
        turn = g.uniform(-.16, .16, len(c)+2)[j]*(X-c[np.clip(j, 0, len(c)-1)]+1.2); out[q] = (a[j]+turn-.30*np.exp(-(near/.20)**2))[q]
    out -= .28*np.exp(-(np.minimum(t, 1-t)*(edges[k]-edges[k-1])/.13)**2)*np.clip(.6+_noise(np.stack([X, Zz, X*0], -1), seed+9, 4., 2), .1, 1.2)          # the soft bed joints weather back
    P3 = np.stack([X, Zz, X*0], -1); out += .55*_noise(P3, seed+11, 6., 3)+.10*_noise(P3, seed+12, .9, 2); stand = lean*(1-H)**1.15; d = (stand+.35+np.clip(out, -.25, 2.))*(.25+.75*end); d = np.where(H > .985, -.7, d); hgt = Zz-.42*np.clip(d-.2, 0, 2)*np.clip((H-.80)/.2, 0, 1)-(1-end)*(Zz-z0)*.45*H
    V = np.stack([Q[None, :, 0]+N[None, :, 0]*d, Q[None, :, 1]+N[None, :, 1]*d, hgt-np.where(H > .985, .12, 0)], -1); a, b = H.shape; i = np.arange(a*b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T_ = q[:, [0, 2, 1, 0, 3, 2]].reshape(-1, 3)
    if back:          # the rock goes on behind its brow to the wall that stands on it
        ex = [np.stack([Q[:, 0]-N[:, 0]*back*t, Q[:, 1]-N[:, 1]*back*t, B-.10+(.10+.45*np.abs(_noise(np.stack([S, S*0+t*3, S*0], -1), seed+21, 2.2, 2)))*(1 if t < 1 else .7)], -1) for t in (.28, .62, 1.)]; V = np.concatenate([V[:-1], np.stack(ex)]); a = len(V); i = np.arange(a*b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T_ = q[:, [0, 2, 1, 0, 3, 2]].reshape(-1, 3)
    if land:          # the rock's own back and its two ends, down into the ground behind them: a crest that ends in the air is a hole seen from the hill
        sunk = lambda e, x, y: np.stack([x, y, np.minimum(e[:, 2]-.12, land(x, y)-.35)], -1); V[-1 if not back else -3:, :, 2] -= ((1-end)*(B-z0)*.45*(1. if back else 0.)); e = V[-1]; V = np.concatenate([V, sunk(e, e[:, 0]-N[:, 0]*.16, e[:, 1]-N[:, 1]*.16)[None]])
        V[0, :, 2] = np.minimum(V[0, :, 2], land(V[0, :, 0], V[0, :, 1])-.4)          # and its foot, wherever the ground falls away before it
        t = np.column_stack((-N[:, 1], N[:, 0])); V = np.concatenate([sunk(V[:, 0], V[:, 0, 0]-.16*t[0, 0], V[:, 0, 1]-.16*t[0, 1])[:, None], V, sunk(V[:, -1], V[:, -1, 0]+.16*t[-1, 0], V[:, -1, 1]+.16*t[-1, 1])[:, None]], 1); N = N[np.r_[0, :len(N), -1]]
        a, b = V.shape[:2]; i = np.arange(a*b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T_ = q[:, [0, 2, 1, 0, 3, 2]].reshape(-1, 3)
    v0 = V.reshape(-1, 3); n = np.cross(v0[T_[:, 1]]-v0[T_[:, 0]], v0[T_[:, 2]]-v0[T_[:, 0]]); want = np.repeat(np.repeat(N[None, :-1], a-1, 0).reshape(-1, 2), 2, 0)
    if (n[:, :2]*want).sum() < 0: T_ = T_[:, ::-1]
    v, f = fs.simplify(v0.astype('f4'), T_.astype('i4'), target_count=int(tris), agg=8); v = v.astype(float); skin(m, v, f, seed, moss, top, turf=turf)
    if solid:          # as the thinned rock stands, bay by bay: a block drawn from brow to foot stood out over every bay as a floor nobody sees
        d = Q[-1]-Q[0]; p = v[f]; n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; c = p.mean(1)[:, :2]; w = N[np.argmin(((c[:, None]-np.concatenate((Q[:1], Q, Q[-1:]))[None])**2).sum(2), 1)] if land else None
        if land: p = p[((n[:, :2]*w).sum(1) > .15) | (n[:, 2] > .35)]          # the back and the ends go straight down into the hill: nothing to stand on, and they would use the solids up
        [m.hull(h) for h in collide.follow(p, math.atan2(d[1], d[0]), most=max(48, round(3*L)))]


def skin(m, V, T_, seed, moss, top, mat='rock', turf=0):
    """Corners shaded with the faces near their own plane; ledges green, hollows dark; one flat picture a face."""
    fn = np.cross(V[T_[:, 1]]-V[T_[:, 0]], V[T_[:, 2]]-V[T_[:, 0]]); a = np.linalg.norm(fn, axis=1); ok = a > 1e-5; T_, fn, a = T_[ok], fn[ok], a[ok]; fu = fn/a[:, None]; by = [[] for _ in V]
    for i, t in enumerate(T_): [by[q].append(i) for q in t]
    N = np.zeros((len(T_), 3, 3)); vn = np.zeros_like(V); np.add.at(vn, T_.ravel(), np.repeat(fn, 3, 0)); vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
    mean = np.zeros_like(V); c = np.zeros(len(V))
    for x, y in ((0, 1), (1, 2), (2, 0)): np.add.at(mean, T_[:, x], V[T_[:, y]]); np.add.at(c, T_[:, x], 1)
    hollow = np.clip((((mean/np.maximum(c, 1)[:, None])-V)*vn).sum(1)/.30, -1, 1)                  # above 0: neighbours stand out past it
    for i, t in enumerate(T_):
        for j, q in enumerate(t): b = np.array(by[q]); b = b[fu[b]@fu[i] > .72]; s = fn[b].sum(0); N[i, j] = s/max(np.linalg.norm(s), 1e-9)
    tone = .98-.34*hollow+.12*_noise(V, seed+70, 5., 2); wet = np.clip((vn[:, 2]-.34+.40*_noise(V, seed+71, 3., 3))/.35, 0, 1)*moss; low = np.clip(1-(V[:, 2]-.2)/1.3, 0, 1); C_ = tone[:, None]*(1+(MOSS-1)*wet[:, None])*(1-low[:, None]*np.array([.45, .32, .50]))
    if turf: k = np.clip((vn[:, 2]-.62)/.2, 0, 1)[:, None]*(.8+.3*_noise(V, seed+72, 1.5, 2))[:, None]; C_ = C_*(1-k)+np.array([.62, .66, .34])*k          # a cut bank's top is turf
    g = np.random.default_rng(seed); axis = np.abs(fu*(1, 1, 1.15)).argmax(1); uv = np.empty((len(T_), 3, 2)); p = V[T_]
    for x, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))): q = axis == x; uv[q] = np.stack((p[q][..., i], p[q][..., j]), -1)/4.+x*.37
    m.tris(mat, p, uv, np.clip(C_, .14, 1.25)[T_], N)


def behind(X, Y, z, line, brow, foot, wide=7.):
    """The game's grid behind and before a cliff: level with the brow at its line, down to its foot within the rock's own thickness, and easing to the slope beyond."""
    s, S, Q, N = _line(line, .5); from scipy.spatial import cKDTree
    d, i = cKDTree(Q).query(np.column_stack((X.ravel(), Y.ravel())), distance_upper_bound=wide+4); ok = np.isfinite(d); i = np.where(ok, i, 0); e = ((np.column_stack((X.ravel(), Y.ravel()))-Q[i])*N[i]).sum(1).reshape(X.shape); d = d.reshape(X.shape); ok = ok.reshape(X.shape); L = S[-1]; sm = S[i].reshape(X.shape); end = np.clip(np.minimum(sm, L-sm)/2.5, 0, 1); ok &= (sm > .01) & (sm < L-.01) | (d < 1.2)
    b, f = np.interp(sm, s, brow), np.interp(sm, s, foot); cut = np.where(e > -.3, np.minimum(z, b-(b-f+.35)*np.clip((e+.3)/1.7, 0, 1)), z); ease = np.clip((e-4.)/max(wide-4., .1), 0, 1); new = np.where(e > 0, cut*(1-ease)+np.minimum(z, np.maximum(cut, z))*ease, cut); up = np.where((e <= -.3) & (e > -4), np.maximum(z, np.where(e > -2.2, b-.1, z)), new); return np.where(ok, z+(up-z)*end, z)
