"""Simple collision: convex blocks for walls, floors and ramps. No triangle collision is made."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box


def convex_parts(g, slack=.985, least=.03):
    """Cut a polygon into few convex ones: ear clip, then join while the join stays convex."""
    import mapbox_earcut as e
    out = []
    for p in sh.get_parts(g):
        if p.geom_type != 'Polygon' or p.area < least: continue
        if not p.interiors and p.area > slack*p.convex_hull.area: out.append(p.convex_hull); continue
        p = sh.orient_polygons(p.simplify(.02)); r = [np.array(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]; P = np.concatenate(r); T = [Polygon(P[t]) for t in e.triangulate_float64(P, np.cumsum([len(q) for q in r]).astype('uint32')).reshape(-1, 3)]; T = [t for t in T if t.area > 1e-4]
        while True:
            best = None
            for i in range(len(T)):
                for j in range(i):
                    if T[i].distance(T[j]) > .001: continue
                    u = T[i].union(T[j]); k = u.area/u.convex_hull.area
                    if k > slack and (best is None or u.area > best[0]): best = (u.area, i, j, u.convex_hull)
            if best is None: break
            T = [t for k, t in enumerate(T) if k not in best[1:3]]+[best[3]]
        out += [t for t in T if t.area > least]
    return out


def ring(p): return np.array(p.simplify(.01).exterior.coords)[:-1, :2]


def slab(m, g, z, thick=.4, cell=None, slack=.985):
    """Walkable ground: blocks whose tops follow z(x, y)."""
    if g.is_empty: return
    a, b, c, d = g.bounds; cells = [g] if cell is None else [g & box(x, y, x+cell, y+cell) for x in np.arange(math.floor(a/cell)*cell, c, cell) for y in np.arange(math.floor(b/cell)*cell, d, cell)]
    for q in cells:
        for p in convex_parts(q, slack):
            r = ring(p); t = np.asarray(z(r[:, 0], r[:, 1]), float); m.hull(np.concatenate([np.column_stack((r, t)), np.column_stack((r, np.full(len(r), t.min()-thick)))]))


def prism(m, poly, z0, z1, lean=0., doors=()):
    """A leaning solid with a clear pocket at each door. doors: (at, outward, width, sill, height, depth)."""
    g = Polygon(poly).buffer(0); inner = lambda z: g.buffer(-lean*max(0., z-z0), join_style=2) if lean else g
    cuts = []
    for at, n, w, sill, h, dep in doors: at, n = np.asarray(at[:2], float), np.asarray(n[:2], float); u = np.array([-n[1], n[0]]); cuts.append((Polygon([at+u*w/2+n*.6, at-u*w/2+n*.6, at-u*w/2-n*dep, at+u*w/2-n*dep]), sill, sill+h))
    levels = sorted({z0, z1, *[z for _, a, b in cuts for z in (a, b) if z0+.05 < z < z1-.05]})
    for a, b in zip(levels, levels[1:]):
        q = sh.union_all([c for c, s, t in cuts if s < (a+b)/2 < t]) if cuts else Polygon()
        for p in convex_parts(inner(a) - q, .96):
            lo = ring(p); up = p & inner(b)
            if up.is_empty: continue
            up = ring(max(sh.get_parts(up), key=lambda k: k.area)); m.hull(np.concatenate([np.column_stack((lo, np.full(len(lo), a))), np.column_stack((up, np.full(len(up), b)))]))


def columns(m, tris, ground, cell=.8, fine=.1, spare=.16, bury=.5):
    """Convex blocks under a rock with hollows, read from the triangles that are drawn and from nothing else: `tris`, as made, before anything is stood on them.

    The rock is looked through from above every `fine` metres. A square of `cell` metres is one block over each stretch of rock. It is quartered, down to twice `fine`,
    where that block breaks what walked.py asks over more than `spare` square metres: a top with nothing drawn at it, a drawn floor with no top at it, a foot that hangs
    lower than the stone over somebody's head. So a notch, a lip or a doorway inside a square is left open, and the rest stays a few large blocks: the game tries every one.
    Blocks read from the field a rock was cut from, or at one size of square, fill what the cut left empty: a floor that nobody can see.
    ground(x, y): where the rock goes into the earth; what lies wholly under it is not made. Returns how many blocks."""
    from .walked import _drop, _scene, _up
    T = np.asarray(tris, 'f4').reshape(-1, 3, 3); lo, hi = T.min((0, 1)), T.max((0, 1)); up = _up(T)[0]; s = _scene(T); k = round(cell/fine); nx, ny = [int(math.ceil((hi[i]-lo[i])/cell-1e-6))*k for i in (0, 1)]
    X, Y = np.meshgrid(lo[0]+(np.arange(nx)+.5)*fine, lo[1]+(np.arange(ny)+.5)*fine, indexing='ij'); O = np.column_stack((X.ravel(), Y.ravel(), np.full(nx*ny, hi[2]+1.))); G = np.asarray(ground(O[:, 0], O[:, 1]), float); R = [[] for _ in range(nx*ny)]; live = np.arange(nx*ny)
    while len(live):                                                     # every stretch of rock over each point, from the top down
        d, t = _drop(s, O[live], 1e4); ok = t >= 0; live, d, t = live[ok], d[ok], t[ok]; O[live, 2] -= d
        for i, z, a in zip(live, O[live, 2], up[t]):
            r = R[i]
            if a > 0: r.append([None, z]) if not r or r[-1][0] is not None else None      # two tops with no underside between them are one rock
            elif r and r[-1][0] is None: r[-1][0] = z
        O[live, 2] -= .004
    R = [[(-99. if a is None else a, b) for a, b in r if b > g-.05 and (a is None or b-a > .05)] for r, g in zip(R, G)]; count = 0
    def plane(P, z):
        A = np.column_stack((P-P.mean(0), np.ones(len(P)))); c = np.linalg.lstsq(A, z, rcond=None)[0] if len(P) > 3 else np.array([0, 0, z.mean()]); c = c*np.array([*[min(1., 1.2/max(math.hypot(*c[:2]), 1e-9))]*2, 1.]); return c, P.mean(0), z-(P-P.mean(0))@c[:2]-c[2]
    def wrong(q, B):
        """Does this point of the plan break a rule, with these blocks (foot, top) over it?"""
        r, g = R[q], G[q]; over = lambda z: min((a for a, b in r if a > z), default=99.)
        for u, t in B:
            if t > g+.4 and not any(a-.05 <= t <= b+.4 for a, b in r) and over(t)-t > 1.: return True
            if u > g+.4 and over(u-.6) > u+.12 and not any(a < u < b for a, b in r): return True
        return any(b > g+.1 and over(b)-b > 1.8 and not any(b-.4 < t < b+.25 for _, t in B) for _, b in r)
    todo = [(i, j, k) for i in range(0, nx, k) for j in range(0, ny, k)]
    while todo:
        i, j, w = todo.pop(); at = [a*ny+b for a in range(i, i+w) for b in range(j, j+w)]; layers = []
        for q in at:
            for r in R[q]:
                L = next((L for L in layers if q not in L and min(r[1], L['z'][1])-max(r[0], L['z'][0]) > .05), None)
                if L is None: layers.append({'z': r, q: r})
                else: L[q] = r
        if not layers: continue
        made = []
        for L in layers:
            q = [a for a in L if a != 'z']; P = np.column_stack((X.ravel()[q], Y.ravel()[q])); a, b = np.array([L[v] for v in q]).T; g = G[q]; sunk = a < g-.2
            if len(q) < .5*w*w: continue
            top = plane(P, b); foot = (np.zeros(3), P[0], np.array([0.])) if sunk.mean() >= .5 else plane(P[~sunk], a[~sunk])
            if sunk.mean() >= .5: foot[0][2] = min(g.min(), b.min())-bury
            else: foot[0][2] += max(0., np.percentile(foot[2], 90)-.05)
            made.append([lambda p, f=f: (p-f[1])@f[0][:2]+f[0][2] for f in (foot, top)])
        P = np.column_stack((X.ravel()[at], Y.ravel()[at])); Z = [(u(P), np.maximum(t(P), u(P)+.05)) for u, t in made]
        if w > 2 and sum(wrong(q, [(u[n], t[n]) for u, t in Z]) for n, q in enumerate(at))*fine**2 > spare: h = w//2; todo += [(i+a, j+b, h) for a in (0, h) for b in (0, h)]; continue
        C = np.array([lo[:2]+np.array([a, b])*fine for a, b in ((i, j), (i+w, j), (i+w, j+w), (i, j+w))])
        for u, t in made: f = u(C); m.hull(np.concatenate((np.column_stack((C, f)), np.column_stack((C, np.maximum(t(C), f+.05)))))); count += 1
    return count


def surface(boxes, hulls):
    """Triangles of boxes and hulls, for the walk check and pictures."""
    from scipy.spatial import ConvexHull
    out = []; s = np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)])
    for b in boxes: c, q = math.cos(b[6]), math.sin(b[6]); P = s*b[3:6]; out.append(P @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]])+b[:3])
    return [P[ConvexHull(P, qhull_options='QJ').simplices] for P in out+[np.asarray(h) for h in hulls]]


def bare(tris, hulls, skin=.1, over=.25):
    """The up-turned triangles no box carries: under their middle no box has its top within a skin. hulls as Fabric keeps them."""
    T = np.asarray(tris, float).reshape(-1, 3, 3); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); T = T[n[:, 2] > .64*np.maximum(np.linalg.norm(n, axis=1), 1e-12)]; free = np.ones(len(T), bool); P = T.mean(1)
    for h in np.asarray(hulls, float).reshape(-1, 15):                  # a line straight down from .25 over the point, cut by the box's six faces
        near = np.flatnonzero(free & (np.abs(P[:, :2]-h[:2]) < np.linalg.norm(h[3:6])/2).all(1)); R = h[6:].reshape(3, 3)
        if not len(near): continue
        o, d, half = (P[near]+[0, 0, over]-h[:3])@R, -R[2], h[3:6]/2
        with np.errstate(divide='ignore', invalid='ignore'): a, b = (-half-o)/d, (half-o)/d
        flat = np.abs(d) < 1e-9; out = (np.abs(o) > half) & flat; a[:, flat], b[:, flat] = -np.inf, np.inf; first, last = np.minimum(a, b).max(1), np.maximum(a, b).min(1)
        free[near[(~out.any(1)) & (first <= last) & (last >= 0) & (np.maximum(first, 0) <= over+skin)]] = False
    return T[free]


def carry(f, below=np.inf, above=-np.inf, **how):
    """Boxes under every drawn floor of a finished piece that none of its own carries, between two heights. Call it last."""
    if f.lod: return 0
    T = [(p[0], p[i], p[i+1]) for rows in f.faces.values() for p, *_ in rows for i in range(1, len(p)-1)]; T = np.asarray(T, float).reshape(-1, 3, 3); z = T[:, :, 2].mean(1)
    left = bare(T[(z < below) & (z > above)], f.hulls); return bed(f, left, **how) if len(left) else 0


def bed(f, tris, skin=.03, pitch=.25, least=.6, thick=.4, level=.64):
    """Lay boxes under ground that is only drawn: the fewest whose tops stay within a skin of it.

    f takes the boxes (a Fabric, its frame the frame of tris). A plan rectangle gets one box tilted to its own best plane;
    where the ground leaves that plane by more than the skin, the rectangle is halved. Walls and banks carry nothing.
    """
    T = np.asarray(tris, float).reshape(-1, 3, 3); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); T = T[n[:, 2] > level*np.maximum(np.linalg.norm(n, axis=1), 1e-12)]
    if not len(T): return 0
    lo = T[:, :, :2].min((0, 1)); nx, ny = np.maximum(1, np.ceil((T[:, :, :2].max((0, 1))-lo)/pitch-1e-6)).astype(int); H = np.full((nx, ny), np.nan)
    for t in T:                                                          # heights at the middle of each square of the grid
        i, j = np.floor((t[:, :2].min(0)-lo)/pitch).astype(int); k, l = np.ceil((t[:, :2].max(0)-lo)/pitch).astype(int); X, Y = np.meshgrid(np.arange(i, min(k, nx)), np.arange(j, min(l, ny)), indexing='ij')
        a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d) < 1e-9: continue
        x, y = lo[0]+(X+.5)*pitch-a[0], lo[1]+(Y+.5)*pitch-a[1]; u, v = (x*(c[1]-a[1])-(c[0]-a[0])*y)/d, ((b[0]-a[0])*y-x*(b[1]-a[1]))/d; s = (u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6)
        H[X[s], Y[s]] = np.fmax(H[X[s], Y[s]], (a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))[s])
    todo = [(0, nx, 0, ny)]; count = 0
    while todo:
        i, k, j, l = todo.pop(); h = H[i:k, j:l]; ok = np.isfinite(h)
        if not ok.any(): continue
        r, c = np.flatnonzero(ok.any(1)), np.flatnonzero(ok.any(0)); i, k, j, l = i+r[0], i+r[-1]+1, j+c[0], j+c[-1]+1; h = H[i:k, j:l]; ok = np.isfinite(h); X, Y = np.meshgrid(np.arange(i, k), np.arange(j, l), indexing='ij')
        A = np.column_stack((X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(), np.ones(ok.sum()))); p = np.linalg.lstsq(A, h[ok], rcond=None)[0]; e = h[ok]-A@p; p[2] += (e.max()+e.min())/2; small = max(k-i, l-j)*pitch <= least+1e-6
        if not small and (np.ptp(e) > 2*skin or ok.mean() < .8):
            if k-i >= l-j: m = (i+k)//2; todo += [(i, m, j, l), (m, k, j, l)]
            else: m = (j+l)//2; todo += [(i, k, j, m), (i, k, m, l)]
            continue
        gx, gy = p[0]/pitch, p[1]/pitch; w, d = (k-i)*pitch, (l-j)*pitch; x, y = lo[0]+(i+k)/2*pitch, lo[1]+(j+l)/2*pitch
        z = p[2]+p[0]*((i+k-1)/2-X[ok].mean())+p[1]*((j+l-1)/2-Y[ok].mean()); U = np.array([1, 0, gx])/math.hypot(1, gx); N = np.cross(U, [0, 1, gy]); N /= np.linalg.norm(N); V = np.cross(N, U); q = np.array([x, y, z])-N*thick/2
        with f.at(*q, axes=np.stack([U, V, N], axis=1)): f.hit(0, 0, 0, w/math.sqrt(1-U[2]**2), d/math.sqrt(1-V[2]**2), thick)
        count += 1
    return count


def follow(tris, turn=0., pitch=.2, skin=.16, least=.5, below=.5, most=64):
    """Convex solids under a drawn open surface, a cliff's or a bank's: [points]. Their tops are the drawn surface itself, seen from above, never a
    line drawn over it: a block over a bay or past an edge is a floor nobody can see, and one under it lets a foot sink. A patch of the plan is halved
    where its solid would stand more than `skin` off the rock, the worst first, down to `least` metres or till there are `most`.
    turn: which way the surface runs, so that the patches lie along it."""
    import heapq
    from scipy.ndimage import minimum_filter
    from scipy.spatial import ConvexHull, QhullError
    from .walked import _drop, _scene
    T = np.asarray(tris, float).reshape(-1, 3, 3); c, s = math.cos(turn), math.sin(turn); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); T = T @ R.T; lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); T = T-lo
    nx, ny = np.maximum(1, np.ceil((hi-lo)[:2]/pitch).astype(int)); I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); X, Y = (I+.5)*pitch, (J+.5)*pitch; high = float((hi-lo)[2])+1.
    H = high-_drop(_scene(T), np.column_stack((X.ravel(), Y.ravel(), np.full(X.size, high))), 1e4)[0].reshape(X.shape); ok = np.isfinite(H); h_ = pitch*.45
    under = _drop(_scene(T*(1, 1, -1)), np.column_stack((X.ravel(), Y.ravel(), np.full(X.size, 1.))), 1e4)[0].reshape(X.shape)-1.; foot_ = minimum_filter(np.where(ok, H, np.inf), 3, mode='nearest'); foot_ = np.where(ok, np.minimum(foot_, under), np.inf)          # a step in the rock is solid down to its own foot, and an overhang to its underside: no way in below them
    rim = np.array([(-h_, -h_), (h_, -h_), (h_, h_), (-h_, h_)])
    def fit(i, k, j, l):
        """The solid over one patch and how far it stands off what is drawn; nothing where nothing is drawn."""
        f = ok[i:k, j:l]
        if not f.any(): return None
        r, q = np.flatnonzero(f.any(1)), np.flatnonzero(f.any(0)); i, k, j, l = i+r[0], i+r[-1]+1, j+q[0], j+q[-1]+1; f = ok[i:k, j:l]; x, y, h = X[i:k, j:l], Y[i:k, j:l], H[i:k, j:l]
        gx, gy = (np.clip(np.nan_to_num(np.gradient(np.where(f, h, np.nan), pitch, axis=a)), -1.2, 1.2) if h.shape[a] > 1 else np.zeros_like(h) for a in (0, 1))          # each look stands for its own square of the plan, which slopes as the rock does
        P = np.concatenate([np.column_stack((x[f]+a, y[f]+b, h[f]+a*gx[f]+b*gy[f])) for a, b in rim]); foot = min(P[:, 2].min(), foot_[i:k, j:l].min())-below; P = np.concatenate((P, np.column_stack((P[:, :2], np.full(len(P), foot)))))
        try: hull = ConvexHull(P)
        except QhullError: return None
        E = hull.equations[hull.equations[:, 2] > 1e-6]; z = -(np.column_stack((x.ravel(), y.ravel()))@E[:, :2].T+E[:, 3])/E[:, 2]; w = z.argmin(1); z = z[np.arange(len(z)), w].reshape(x.shape); up = E[w, 2].reshape(x.shape)
        flat = hull.equations[np.abs(hull.equations[:, 2]) < 1e-6]; within = ((np.column_stack((x.ravel(), y.ravel()))@flat[:, :2].T+flat[:, 3]) < -.02).all(1).reshape(x.shape)
        off = np.where(f, (z-np.where(f, h, 0))*up, np.where(within, .3, 0.)); return float(off.max()), (i, k, j, l), P[hull.vertices], off
    first = fit(0, nx, 0, ny); todo = [(-first[0], 0, first)] if first else []; done = []; n = 1; small = max(1, round(least/pitch))
    while todo:
        _, _, (off, (i, k, j, l), P, O) = heapq.heappop(todo)
        if off <= skin or max(k-i, l-j) <= small or len(done)+len(todo)+2 > most: done.append(P); continue
        best = None
        for a, b in [(0, v) for v in np.unique(np.linspace(i+1, k-1, 7).astype(int)) if k-i > 1]+[(1, v) for v in np.unique(np.linspace(j+1, l-1, 7).astype(int)) if l-j > 1]:
            two = [q for q in (fit(i, b, j, l), fit(b, k, j, l)) if q] if a == 0 else [q for q in (fit(i, k, j, b), fit(i, k, b, l)) if q]; cost = sum(np.maximum(q[3]-skin/2, 0).sum() for q in two)
            if best is None or cost < best[0]: best = (cost, two)
        for q in best[1] if best else (): heapq.heappush(todo, (-q[0], n, q)); n += 1
        if best is None: done.append(P)
    return [(P+lo) @ R for P in done]
