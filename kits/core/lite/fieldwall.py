"""A wall or a floor of gathered stone, every stone a body of its own: fieldstone, rubble, flags in earth. For what a player stands close to.

    fieldwall.over(m, region, f, 'CbStone', size=.34)                     a wall: stones a forearm across, joints to put fingers in
    fieldwall.over(m, region, ground, 'CbStone', size=.62, proud=(-.012, .008), gap=.055, deep=.035, dome=.12, lean=.015)          flags sunk in earth

region: the outline (shapely, metres along and up, holes left open). f(s, v, d) -> points: the plain face, d metres out of it toward whoever looks. The sheet is plain stone with no joint painted on it.
A sheet with its joints painted on reads as paper beside a player, however well it is cut into a mesh. Here the plan is laid out in cells of unlike size, each cell drawn in and its corners worn, and each
stone then built: a skirt down into the joint, a broken shoulder, a face with a hollow or two that leans its own way, its own colour and its own piece of the sheet turned about. The joint is earth, dark, with moss where it is damp.
45 triangles a stone: 500 a square metre at .30, 130 for flags of .62. Farther off than 5 m take lite/relief.py or the sheet. Collision stays the plain face's. First made for the Kothringi."""
import math

import numpy as np
import shapely as sh

STONES = np.array([(.70, .63, .52), (.56, .55, .52), (.45, .48, .50), (.62, .55, .43), (.40, .39, .37), (.52, .47, .40)])          # tan, grey, blue, brown, dark, earth
EARTH, MOSS = (.27, .225, .165), np.array([.30, .36, .13])


def cells(region, size=.34, flat=1.15, unlike=.45, seed=0, wrap=None):
    """The plan: outlines of stones that fill the region. flat: how much wider than high they lie. unlike: 0 all of one size, .6 great ones with chinking between. wrap: the face closes on itself after so many metres."""
    g = np.random.default_rng([abs(int(seed)), 41]); x0, y0, x1, y1 = region.bounds; x0, x1 = (x0, x0+wrap) if wrap else (x0-size, x1+size); y0, y1 = y0-size, y1+size; k = np.array([flat**.5, flat**-.5]); w = np.array([x1-x0, y1-y0])/k
    n = int(w[0]*w[1]/size**2*14); q = g.random((n, 2))*w; r = size*np.clip(np.exp(g.normal(0, unlike, n)), .42, 1.7)*.80; r[np.argsort(-r, kind='stable')] = np.sort(r)[::-1]; got, R, grid = [], [], {}; c = size*1.4          # thrown one by one, each keeping its distance from those that lie there
    for p, s in zip(q, r):
        i, j = (p//c).astype(int); near = [a for di in (-1, 0, 1) for dj in (-1, 0, 1) for a in grid.get((i+di, j+dj), ())]
        if wrap and (p[0] < c or p[0] > w[0]-c): near += [a for a, o in enumerate(got) if min(o[0], w[0]-o[0]) < c]
        ok = True
        for a in near:
            d = np.abs(p-got[a]); d[0] = min(d[0], w[0]-d[0]) if wrap else d[0]
            if d @ d < (.5*(s+R[a]))**2: ok = False; break
        if ok: grid.setdefault((i, j), []).append(len(got)); got.append(p); R.append(s)
    P = np.array(got); m = len(P); Q = np.concatenate([P+[o*w[0], 0] for o in ((0, -1, 1) if wrap else (0,))]); box_ = sh.box(-w[0]*1.2, -size, w[0]*2.2, w[1]+size)
    V = sh.get_parts(sh.voronoi_polygons(sh.multipoints(Q), extend_to=box_)); T = sh.STRtree(V); own = T.query(sh.points(P), predicate='intersects'); at = np.zeros(m, int); at[own[0]] = own[1]
    return [sh.transform(V[i], lambda X: X*k+[x0, y0]) for i in at]


def _round(p, gap, corner):
    """A cell as the stone that lies in it: drawn in from its neighbours, its corners broken."""
    q = p.buffer(-gap/2-corner, join_style='mitre').buffer(corner, quad_segs=2)
    return max(sh.get_parts(q), key=lambda a: a.area) if not q.is_empty else None


def over(m, region, f, mat, size=.34, flat=1.15, unlike=.45, gap=.035, deep=.075, proud=(.0, .045), dome=.5, lean=.06, worn=.5, colours=STONES, vary=.16, earth=EARTH, moss=.3, damp=None, tint=None, tile=2.6, seed=0, flip=False, wrap=None, edge=.012, bed=True, sides=9, pale=1.28, grit=0):
    """gap: the joint's width; deep: its depth. proud: how far the faces stand before the plan. dome: 0 a flat face, 1 a cobble. lean: how unevenly they lie. worn: how broken the corners are. moss: share of joints that are green; damp(P) -> 0 to 1 says where.
    tint(P, s, v) -> shade over all of it. flip: seen from where they are looked at, s runs to the left (a wall seen from inside its ring). edge: how far stones keep from an opening's frame. bed: the earth behind them. sides: corners of a middling stone. pale: a shoulder rubbed bright. grit: pebbles and crumbs a square metre, lying in the earth between the stones."""
    g = np.random.default_rng([abs(int(seed)), 43]); way = -1. if flip else 1.; colours = np.asarray(colours, float); at = lambda s, v, d: np.asarray(f(s.ravel(), v.ravel(), d.ravel()), float).reshape(*s.shape, 3)
    lie = []; hold = region.buffer(-edge) if not wrap else region.buffer(0); sh.prepare(hold); A, B, UVs, Cs, Ns = [], [], [], [], []; region.bounds[0]
    if wrap: hold = sh.union_all([sh.transform(hold, lambda X, o=o: X+[o*wrap, 0]) for o in (-1, 0, 1)]).buffer(.004)
    for p in cells(region, size, flat, unlike, seed, wrap):
        p = p if sh.contains_properly(hold, p) else max(sh.get_parts(p & hold), key=lambda a: a.area, default=None)
        if p is None or p.geom_type != 'Polygon' or p.area < .0012: continue
        r = math.sqrt(p.area); q = _round(p, gap*g.uniform(.6, 1.4), min(.10*r*(.4+worn), .05))
        if q is None or q.area < .0008: continue
        n = int(np.clip(round(sides*(r/size)**.5), 7, 14)); t = (np.arange(n)+g.uniform(-.22, .22, n)+g.random())/n % 1; t.sort(); O = sh.get_coordinates(sh.line_interpolate_point(q.exterior, t, normalized=True)); O = O[::-1] if not q.exterior.is_ccw else O; c = sh.get_coordinates(sh.centroid(q))[0]
        h, turn, tip = g.uniform(*proud), g.uniform(0, math.tau), g.normal(0, lean, 2); D = O-c; far = np.hypot(*D.T)[:, None]; rim = min(.34, .030/max(r, .05)+.10)
        chip = (g.random(n) < .22*worn)*g.uniform(.3, 1., n)          # a corner knocked off
        S1, S2 = c+D*(1-.10*rim-.10*chip[:, None]), c+D*(1-rim*g.uniform(.75, 1.3, (n, 1))-.12*chip[:, None]); rough = .030*min(r, .5)
        plane = lambda X: h+(X-c) @ tip; top = dome*.16*r; d0 = np.full(n, -deep); d1 = plane(S1)-.42*min(.05, .16*r)*(1+1.4*chip)+g.normal(0, rough*.4, n); d2 = plane(S2)+top*.30+g.normal(0, rough, n); mid = c+g.normal(0, .10*r, 2); d3 = plane(mid[None])[0]+top*.62+g.normal(0, rough)
        ring = np.stack([O, S1, S2]); dd = np.stack([d0, d1, d2]); X = at(ring[..., 0], ring[..., 1], dd); M = at(mid[:1], mid[1:], np.array([d3]))[0]
        e = .02; E0 = at(np.array([c[0]-e, c[0]+e, c[0], c[0]]), np.array([c[1], c[1], c[1]-e, c[1]+e]), np.zeros(4)); nm = np.cross(E0[1]-E0[0], E0[3]-E0[2]); nm = nm/max(np.linalg.norm(nm), 1e-9)*way; es, ev = (E0[1]-E0[0])/(2*e), (E0[3]-E0[2])/(2*e); outw = (es*(D[:, :1]/far)+ev*(D[:, 1:]/far))
        N = np.stack([outw*.9+nm*.25, outw*.62+nm*.75, outw*.22*dome+nm*1.]); nt = nm-(es*tip[0]+ev*tip[1]); N[2] += nt-nm; N = N+g.normal(0, .07, N.shape); N /= np.linalg.norm(N, axis=-1, keepdims=True); NM = nt/np.linalg.norm(nt)
        run = np.stack([O+D/far*(deep+h)*.8, S1, S2])-c; ca, sa = math.cos(turn), math.sin(turn); off = g.random(2)*7; rot = lambda Y: np.stack([Y[..., 0]*ca-Y[..., 1]*sa, Y[..., 0]*sa+Y[..., 1]*ca], -1)/tile+off; U = rot(run); UM = rot(mid-c)          # the sheet runs on down the side: nothing is drawn out
        col = colours[int(g.integers(len(colours)))]*(1+g.normal(0, vary))*(1+g.normal(0, .03, 3)); low = .5-.5*D[:, 1]/far[:, 0]
        shade = np.stack([np.full(n, .16), .80*(pale-.28*low)*np.ones(n), 1.-.10*low]); C = shade[..., None]*col; C[0] = np.array(earth)*.95
        nx = np.roll(np.arange(n), -1)
        for a, b in ((0, 1), (1, 2)):
            A.append(np.stack([X[a], X[a][nx], X[b][nx]], 1)); UVs.append(np.stack([U[a], U[a][nx], U[b][nx]], 1)); Cs.append(np.stack([C[a], C[a][nx], C[b][nx]], 1)); Ns.append(np.stack([N[a], N[a][nx], N[b][nx]], 1)); A.append(np.stack([X[a], X[b][nx], X[b]], 1)); UVs.append(np.stack([U[a], U[b][nx], U[b]], 1)); Cs.append(np.stack([C[a], C[b][nx], C[b]], 1)); Ns.append(np.stack([N[a], N[b][nx], N[b]], 1))
        o = np.ones((n, 1)); A.append(np.stack([X[2], X[2][nx], M*o], 1)); UVs.append(np.stack([U[2], U[2][nx], UM*o], 1)); Cs.append(np.stack([C[2], C[2][nx], col*1.04*o], 1)); Ns.append(np.stack([N[2], N[2][nx], NM*o], 1)); B += [(ring[i][:, 0].mean(), ring[i][:, 1].mean()) for i in ()]
    if not A: return m
    X, UV, C, N = (np.concatenate(q) for q in (A, UVs, Cs, Ns)); n_ = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); bad = np.einsum('ij,ij->i', n_, N.mean(1)) < 0
    if bad.mean() > .5: X, UV, C, N = X[:, ::-1], UV[:, ::-1], C[:, ::-1], N[:, ::-1]
    green = _green(X.reshape(-1, 3), moss, seed, damp)[:, None]*np.clip(1.15-C.reshape(-1, 3).mean(1, keepdims=True)*1.9, 0, 1); C = C.reshape(-1, 3); C = C*(1-green)+MOSS*green*.8
    if tint is not None: s, v = np.zeros(len(C)), X.reshape(-1, 3)[:, 2]; C = C*np.asarray(tint(X.reshape(-1, 3), s, v), float).reshape(len(C), -1)
    m.tris(mat, X, UV, np.clip(C.reshape(-1, 3, 3), 0, 1), N)
    if grit: _grit(m, region, lie, f, mat, deep, grit, colours, tile, g)
    if bed: _bed(m, region, f, mat, -(deep-.012), earth, moss, damp, seed, flip, tile)
    return m


def _green(P, moss, seed, damp=None):
    w = np.sin(P @ [2.1, 1.3, .7]+seed)+np.sin(P @ [-1.1, 2.3, 1.9]+1.7*seed)+.8*np.sin(P @ [3.9, -2.7, 3.1]+.3*seed); k = np.clip(w*.30-.55+1.5*moss, 0, 1)*min(1., moss*3)
    return k if damp is None else np.clip(k*np.asarray(damp(P), float)*1.6, 0, 1)


def _grit(m, region, lie, f, mat, deep, many, colours, tile, g):
    """Pebbles and crumbs of stone in the joints, each five faces."""
    x0, y0, x1, y1 = region.bounds; n = int(region.area*many*6); q = np.column_stack((g.uniform(x0, x1, n), g.uniform(y0, y1, n))); T = sh.STRtree(lie); on = np.zeros(n, bool); on[T.query(sh.points(q), predicate='intersects')[0]] = True; q = q[~on & sh.contains_xy(region, q[:, 0], q[:, 1])][:int(region.area*many)]; n = len(q)
    if not n: return
    r = .010+.030*g.beta(1.2, 3.5, n); A = np.arange(5)*math.tau/5+g.uniform(0, 6, (n, 1)); R = r[:, None]*g.uniform(.7, 1.25, (n, 5)); X = q[:, :1]+R*np.cos(A); Y = q[:, 1:]+R*np.sin(A); at = lambda s, v, d: np.asarray(f(s.ravel(), v.ravel(), d.ravel()), float).reshape(*s.shape, 3)
    O, I, M = at(X, Y, np.full(X.shape, -deep)), at(q[:, :1]+.62*(X-q[:, :1]), q[:, 1:]+.62*(Y-q[:, 1:]), np.repeat((-deep+.014+r*.9)[:, None], 5, 1)), at(q[:, :1], q[:, 1:], (-deep+.014+r*1.1)[:, None]); c = colours[g.integers(len(colours), size=n)]*g.uniform(.75, 1.25, (n, 1)); j = [1, 2, 3, 4, 0]; W = np.concatenate([np.stack([O, O[:, j], I[:, j]], 2), np.stack([O, I[:, j], I], 2), np.stack([I, I[:, j], np.repeat(M, 5, 1)], 2)], 1).reshape(-1, 3, 3); C = np.repeat(c, 15, 0)[:, None]*np.ones((1, 3, 1))
    N = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]); up = np.repeat((M[:, 0]-at(q[:, :1], q[:, 1:], np.full((n, 1), -deep))[:, 0]), 15, 0); back = np.einsum('ij,ij->i', N, up) < -1e-12
    if back.mean() > .3: W = W[:, ::-1]; N = -N
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); m.tris(mat, W, (W[..., :2]+W[..., 2:])/tile*2, np.clip(C, 0, 1), np.repeat(N[:, None], 3, 1))


def _bed(m, region, f, mat, d, earth, moss, damp, seed, flip, tile):
    """The earth the stones lie in."""
    from mapbox_earcut import triangulate_float64
    x0, y0, x1, y1 = region.bounds; c = .45; S, sg = [], -1 if flip else 1
    for a in np.arange(x0, x1, c):
        for b in np.arange(y0, y1, c):
            for p in sh.get_parts(region & sh.box(a, b, a+c, b+c)):
                if p.geom_type != 'Polygon' or p.area < 1e-5: continue
                p = sh.orient_polygons(p); R = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]; V = np.ascontiguousarray(np.concatenate(R)); t = triangulate_float64(V, np.cumsum([len(r) for r in R]).astype('uint32')).reshape(-1, 3); w = V[t]; e, h = w[:, 1]-w[:, 0], w[:, 2]-w[:, 0]; S.append(np.where((e[:, 0]*h[:, 1]-e[:, 1]*h[:, 0] < 0)[:, None, None], w[:, ::-1], w))
    if not S: return
    w = np.concatenate(S); X = np.asarray(f(w[..., 0].ravel(), w[..., 1].ravel(), np.full(w[..., 0].size, d)), float).reshape(*w.shape[:2], 3); X = X if sg > 0 else X[:, ::-1]; uv = (w if sg > 0 else w[:, ::-1])/tile*1.7; k = _green(X.reshape(-1, 3), moss*1.2, seed, damp)[:, None]; C = np.array(earth)*(1-k)+MOSS*k*.75; n = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    m.tris(mat, X, uv, C.reshape(-1, 3, 3), np.repeat(n[:, None], 3, 1))
