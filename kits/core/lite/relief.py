"""A painted wall of stones given the shape it is painted with: every stone a face of its own, standing out of deep joints, cut from the sheet itself.

    T = relief.tile(masonry.Stone(lay='slabs', ...), 'draft/maps/CbField_tile.npz')       # once a sheet; about 20 seconds, then read from the file
    for P, UV, C, N in relief.lay(T, region, f, metres=4.): m.tris('CbField', P, UV, C, N)

region: a flat outline (shapely, metres along and up, holes allowed); f(s, z) -> points, the face it is laid over, as in the kits' `skin`.
A fieldstone wall that is one flat sheet reads as paving stood on end: no edge against the light, no joint a hand could go in. Single stones stuck on it help and read as stuck on.
Here the corners of the mesh lie where the picture's stones lie: a ring and a middle on each, and the joints between them, so colour and shape agree to the centimetre.
The shade of a stone's round comes from the sheet's normal map, so the mesh keeps the wall's own normals (`round_` mixes in its own) and nothing is shaded twice.
About 320 triangles a square metre of stones a hand and a half across; 170 with a tile of fine=False, for what stands over 5 m up or 10 m off."""
import math
from pathlib import Path

import numpy as np
import shapely as sh


def tile(look, store=None, fine=True, n=2048, sheet=True, coarse=1.):
    """The mesh of one repeat of a sheet of stones: {x [n,2] 0 to 1 across and up, d metres out, lit 0 to 1, t triangles}.
    sheet=False: the look gives the cracks alone, and the face wears a sheet that has none (a rock scan): living rock, broken along its joints into slabs that stand and lean (`proud`, `tilt`, `deep`)."""
    p = Path(store) if store else None
    if p and p.exists():
        q = np.load(p)
        if str(q['look']) == repr((look, fine, sheet, 9)+((coarse,) if coarse != 1 else ())): return {k: q[k] for k in ('x', 'd', 'lit', 't')}
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import Delaunay, cKDTree
    from sheets import masonry
    I, D, _, count = masonry._slabs(look.seed*1000, look.slabs, n, look.crooked, look.flat, look.even)
    M = masonry.METRES; D = D*M/n; g = np.random.default_rng(look.seed)
    if sheet: H = gaussian_filter(masonry.stone(look, n)[1].astype(float), 5, mode='wrap')
    else:
        y = (np.arange(n)+.5)/n; a, b, c = (g.normal(0, 1, count)[I] for _ in range(3)); own = masonry._slabs(look.seed*1000, look.slabs, n, look.crooked, look.flat, look.even)[2]; X_, Y_ = np.meshgrid(y, y)
        H = look.proud*a.clip(-1.6, 1.6)+look.tilt*(b*own[..., 0]+c*own[..., 1])+look.rough*sum(np.sin(math.tau*(i*X_+j*Y_)+q) for i, j, q in ((7, 3, 1), (-5, 8, 2), (11, 6, 4), (4, -13, 5)))
    H = H-np.median(H[D > .05])
    at = lambda A, q: A[np.floor(q[:, 1] % 1*n).astype(int) % n, np.floor(q[:, 0] % 1*n).astype(int) % n]          # q: across and DOWN the picture, 0 to 1
    X, K = [], []
    # the joints: where three stones meet, and along each edge between them
    S = np.stack([I, np.roll(I, -1, 0), np.roll(I, -1, 1), np.roll(I, (-1, -1), (0, 1))], -1); S.sort(-1); kinds = 1+(np.diff(S, axis=-1) != 0).sum(-1)
    def spread(q, near, have=None):
        """The points of q no two of which lie closer than `near` metres, nor to `have`."""
        q = q[g.permutation(len(q))]; keep = np.ones(len(q), bool)
        if have is not None and len(have): keep &= cKDTree(have % 1, boxsize=1.).query(q % 1)[0] > near/M
        T = cKDTree(q % 1, boxsize=1.)
        for i in range(len(q)):
            if keep[i]:
                j = T.query_ball_point(q[i] % 1, near/M); keep[j] = False; keep[i] = True
        return q[keep]
    px = lambda w: (np.argwhere(w)[:, ::-1]+1.)/n
    J = spread(px(kinds >= 3), .035 if fine else .08*coarse); E = spread(px(kinds == 2), (.095 if fine and sheet else .19 if fine else .30)*coarse, J); joints = np.concatenate([J, E]); X.append(joints); K.append(np.zeros(len(joints)))
    # each stone: a ring where its face begins to fall, and its middle
    own = [(np.argwhere(I == i), i) for i in range(count)]
    for w, i in own:
        if not len(w): continue
        w = w.astype(float); w = (w-w[0]+n/2) % n-n/2+w[0]; c = w.mean(0); deep = D[(w[:, 0] % n).astype(int), (w[:, 1] % n).astype(int)]; area = len(w)*(M/n)**2; ring = min(.030 if sheet else .038, .45*deep.max()); q = w[np.abs(deep-ring) < .0022]
        if area < .004 or len(q) < 8: X.append(c[None, ::-1]/n); K.append(np.ones(1)); continue
        def round_(q, step, least):                             # points round the stone, evenly along its edge (.55: read pixel by pixel it is nearly twice as long as it is): a corner too few is a tooth against the light
            a = np.arctan2(*(q-c).T); q = q[np.argsort(a)]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1).clip(0, 12))]; k = max(least, round(.55*L[-1]*M/n/step)); return q[np.searchsorted(L, L[-1]*(np.arange(k)+g.uniform(0, 1))/k).clip(0, len(q)-1)]
        b = round_(q, (.10 if sheet else .16) if fine else (.19 if sheet else .32)*coarse, 6 if fine else 4); X.append(b[:, ::-1]/n); K.append(np.full(len(b), 1.))
        inner = w[deep > ring+.06] if area > .16 else w[:0]; inner = spread(inner[:, ::-1]/n, .24 if fine else .40) if len(inner) > 20 else inner
        if len(inner): X.append(inner); K.append(np.ones(len(inner)))          # a slab is more than a cushion: its face has its own hollows
        elif fine or area > .12: X.append(c[None, ::-1]/n); K.append(np.ones(1))
    X, K = np.concatenate(X) % 1, np.concatenate(K); top = at(H, X); low = np.clip(at(gaussian_filter(H, 3, mode='wrap'), X), -1.15*look.deep, -.75*look.deep); d = np.where(K > .7, top, np.where(K > 0, low+(top-low)*.55, low))
    Y = np.concatenate([X+[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); who = np.tile(np.arange(len(X)), 9); ok = (Y > -.25).all(1) & (Y < 1.25).all(1); Y, who = Y[ok], who[ok]; T = Delaunay(Y).simplices; c = Y[T].mean(1); T = T[(c >= 0).all(1) & (c < 1).all(1)]
    w = Y[T]; e1, e2 = w[:, 1]-w[:, 0], w[:, 2]-w[:, 0]; area = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]; T = np.where((area > 0)[:, None], T[:, ::-1], T)[np.abs(area) > 1e-9]          # the picture runs down: turned so, it runs round the right way with y up
    out = dict(x=np.column_stack((Y[:, 0], 1-Y[:, 1])), d=d[who], lit=np.where(K > .7, 1., K)[who], t=T)
    used, back = np.unique(out['t'], return_inverse=True); out = dict(x=out['x'][used], d=out['d'][used], lit=out['lit'][used], t=back.reshape(-1, 3))
    if p: p.parent.mkdir(parents=True, exist_ok=True); np.savez_compressed(p, look=repr((look, fine, sheet, 9)+((coarse,) if coarse != 1 else ())), **out)
    return out


def lay(T, region, f, metres=4., uv0=(0., 0.), flip=False, tint=None, col=1., round_=.35, joint=.34, edge=.07, sink=.012, scale=None, free=(), wears=None):
    """The tile laid over a face and cut to an outline. metres: how many of the face one repeat covers. flip: the face looks the other way than ds x dz. tint(P, s, z) -> shade, as in `skin`.
    joint: how dark the bottom of a joint is. edge: within so much of a cut it comes back to the face, so that what frames an opening still meets it. sink: how far the faces lie behind the plan. wears: metres one repeat of the sheet covers, where that is not the tile's own.
    scale: how much of the painted depth is built, 1 at metres=4. Where a player walks along the wall take a quarter of it (scale=.25*metres/4): a side steeper than 50 degrees draws the picture out, and seen along the wall the stones have torn, smeared edges.
    wears is for a sheet with no joints painted on it: on a painted wall it slides the joints off the stones.
    free: heights at which a cut is no edge, because another tile runs on from there."""
    from mapbox_earcut import triangulate_float64
    k, sg = metres, -1. if flip else 1.; region = region.buffer(0)
    if region.is_empty: return []
    sh.prepare(region); x0, z0, x1, z1 = region.bounds; u = sorted(((sg*x0+uv0[0])/k, (sg*x1+uv0[0])/k)); v = ((z0+uv0[1])/k, (z1+uv0[1])/k); scale = scale or k/4.
    W, D, L, Q = [], [], [], []
    for i in range(math.floor(u[0])-1, math.ceil(u[1])+1):
        for j in range(math.floor(v[0])-1, math.ceil(v[1])+1):
            uv = T['x']+[i, j]; q = np.column_stack(((uv[:, 0]*k-uv0[0])*sg, uv[:, 1]*k-uv0[1])); t = T['t'] if not flip else T['t'][:, ::-1]; w = q[t]; ok = (w[..., 0].max(1) > x0) & (w[..., 0].min(1) < x1) & (w[..., 1].max(1) > z0) & (w[..., 1].min(1) < z1)
            if ok.any(): W.append(w[ok]); D.append(T['d'][t[ok]]*scale); L.append(T['lit'][t[ok]]); Q.append(uv[t[ok]])
    if not W: return []
    W, D, L = np.concatenate(W), np.concatenate(D), np.concatenate(L); tri = sh.polygons(W); whole = sh.covers(region, tri); cut = np.flatnonzero(~whole & sh.intersects(region, tri)); S, DD, LL = [W[whole]], [D[whole]], [L[whole]]
    for i, part in zip(cut, sh.intersection(tri[cut], region)):
        a, b, c = W[i]; M = np.linalg.inv(np.column_stack((b-a, c-a)))
        for p in sh.get_parts(part):
            if p.geom_type != 'Polygon' or p.area < 2e-6: continue
            rings = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]; V = np.ascontiguousarray(np.concatenate(rings)); t = triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype('uint32')).reshape(-1, 3); w = V[t]; e, h = w[:, 1]-w[:, 0], w[:, 2]-w[:, 0]; w = np.where((e[:, 0]*h[:, 1]-e[:, 1]*h[:, 0] < 0)[:, None, None], w[:, ::-1], w); o = (w-a) @ M.T; at = lambda A: A[i][0]*(1-o.sum(-1))+A[i][1]*o[..., 0]+A[i][2]*o[..., 1]; S.append(w); DD.append(at(D)); LL.append(at(L))
    S, D, L = (np.concatenate(q).reshape(-1, *q[0].shape[2:]) for q in (S, DD, LL)); s, z = S[:, 0], S[:, 1]
    B = [l for r in sh.get_parts(sh.get_rings(region)) for l in [np.array(r.coords)]]; segs = [sh.LineString(p) for l in B for p in zip(l, l[1:]) if not (abs(p[0][0]-p[1][0]) < 1e-6 and min(abs(p[0][0]-x0), abs(p[0][0]-x1)) < 1e-6) and not (abs(p[0][1]-p[1][1]) < 1e-6 and any(abs(p[0][1]-q) < 1e-6 for q in free))]
    d = (D-sink)*(np.clip(sh.distance(sh.union_all(segs), sh.points(s, z))/edge, 0, 1) if segs and edge else 1.); P = np.asarray(f(s, z), float); e = .02; N = np.cross(np.asarray(f(s+e, z))-np.asarray(f(s-e, z)), np.asarray(f(s, z+e))-np.asarray(f(s, z-e))); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)*sg
    X = P+N*d[:, None]; C = np.broadcast_to(np.asarray(col, float) if np.ndim(col) else np.full(3, float(col)), P.shape).copy()
    if tint is not None: t = np.asarray(tint(P, s, z)); C = C*(t if t.ndim == 2 else t[:, None])
    C = C*(joint+(1-joint)*L)[:, None]; UV = np.column_stack((s*sg+uv0[0], z+uv0[1]))/(wears or k)+(d[:, None]*[.8, .6]/wears if wears else 0.);          # a free sheet runs on down the side of a step and is not drawn out over it
    X, UV, C, N = (q.reshape(-1, 3, q.shape[-1]) for q in (X, UV, np.clip(C, 0, 1), N))
    if flip: X, UV, C, N = X[:, ::-1], UV[:, ::-1], C[:, ::-1], N[:, ::-1]
    if round_: own = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); own /= np.maximum(np.linalg.norm(own, axis=1, keepdims=True), 1e-12); Q = N*(1-round_)+own[:, None]*round_; l = np.linalg.norm(Q, axis=-1, keepdims=True); N = np.where(l > .05, Q/np.maximum(l, 1e-9), N)
    return [(X, UV, C, N)]
