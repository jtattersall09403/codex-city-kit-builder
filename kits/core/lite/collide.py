"""Simple collision: convex blocks for walls, floors and ramps. No triangle collision is made."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box


def convex_parts(g, slack=.985, least=.03, out_=.15):
    """Cut a polygon into few convex ones: ear clip, then join while the join stays convex. A join may add slack of its area, and nowhere reach more than out_ metres
    past the polygon: by area alone a broad floor swallows a notch a man can stand in, solid and drawn nowhere."""
    import mapbox_earcut as e
    out = []; near = g.buffer(out_, quad_segs=2); fits = lambda u: near.covers(u.convex_hull)
    for p in sh.get_parts(g):
        if p.geom_type != 'Polygon' or p.area < least: continue
        if not p.interiors and p.area > slack*p.convex_hull.area and fits(p): out.append(p.convex_hull); continue
        p = sh.orient_polygons(p.simplify(.02)); r = [np.array(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]; P = np.concatenate(r); T = [Polygon(P[t]) for t in e.triangulate_float64(P, np.cumsum([len(q) for q in r]).astype('uint32')).reshape(-1, 3)]; T = [t for t in T if t.area > 1e-4]
        while True:
            best = None
            for i in range(len(T)):
                for j in range(i):
                    if T[i].distance(T[j]) > .001: continue
                    u = T[i].union(T[j]); k = u.area/u.convex_hull.area
                    if k > slack and (best is None or u.area > best[0]) and fits(u): best = (u.area, i, j, u.convex_hull)
            if best is None: break
            T = [t for k, t in enumerate(T) if k not in best[1:3]]+[best[3]]
        out += [t for t in T if t.area > least]
    return out


def ring(p): return np.array(p.simplify(.01).exterior.coords)[:-1, :2]


def slab(m, g, z, thick=.4, cell=None, slack=.985, level=True):
    """Walkable ground: blocks whose tops follow z(x, y). level: their under sides are level, for ground; False where people pass beneath: the under side follows the top."""
    if g.is_empty: return
    a, b, c, d = g.bounds; cells = [g] if cell is None else [g & box(x, y, x+cell, y+cell) for x in np.arange(math.floor(a/cell)*cell, c, cell) for y in np.arange(math.floor(b/cell)*cell, d, cell)]
    for q in cells:
        for p in convex_parts(q, slack):
            r = ring(p); t = np.asarray(z(r[:, 0], r[:, 1]), float); m.hull(np.concatenate([np.column_stack((r, t)), np.column_stack((r, np.full(len(r), t.min()-thick) if level else t-thick))]))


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


def tops(P, least=.64, level=1e-6, tol=2e-4):
    """The faces of a hull that are walked on, as rings of corners against the clock from above: (corners, whether it lies level)."""
    from scipy.spatial import ConvexHull
    P = np.unique(np.asarray(P, float), axis=0); H = ConvexHull(P); out, seen = [], []
    for e in H.equations[H.equations[:, 2] > least]:
        on = np.nonzero(np.abs(P @ e[:3]+e[3]) < tol)[0]
        if any(set(on) <= s for s in seen): continue
        seen.append(set(on)); q = P[on][ConvexHull(P[on][:, :2]).vertices]; out.append((q, np.ptp(q[:, 2]) < level))
    return out


def level_or_three(hulls):
    """Hulls whose walked faces are level or have three corners. A tilted face with four corners or more is not flat once its corners are rounded in the file, and
    the game's walking mesh then leaves it out. A gently tilted slab is cut into prisms, one under each triangle of its top; any other solid into tetrahedra about its middle, which fill it exactly."""
    from scipy.spatial import ConvexHull
    out = []
    for h in hulls:
        P = np.asarray(h, float); T = tops(P)
        if all(flat or len(q) == 3 for q, flat in T): out.append(h); continue
        q = T[0][0]; n = np.cross(q[1]-q[0], q[2]-q[0]); n /= np.linalg.norm(n); d = (q[0]-P) @ n; deep = d.max()
        if len(T) == 1 and n[2] > .87 and np.minimum(d, deep-d).max() < .02*deep+1e-3:
            for i in range(1, len(q)-1):
                t = q[[0, i, i+1]]
                if np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0])) > 1e-4: out.append(np.concatenate([t, t-n*deep]))
        else:
            H = ConvexHull(P); c = P[H.vertices].mean(0)
            out += [np.vstack([P[t], c]) for t in H.simplices if np.linalg.norm(np.cross(P[t[1]]-P[t[0]], P[t[2]]-P[t[0]])) > 1e-4]
    return out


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


def underfoot(m, tris, below=np.inf, above=-np.inf, skin=.05, thick=.2, reach=.1, **how):
    """Hulls for a light-kit mesh under every drawn floor that none of its own solids carries within `reach`: petals, roots, bundles, the bed of a lake. Between two heights. Call it last; how many were laid."""
    from contextlib import contextmanager
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    T = np.asarray(tris, float).reshape(-1, 3, 3); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); z = T[:, :, 2].mean(1); T = T[(n[:, 2] > .64*np.maximum(np.linalg.norm(n, axis=1), 1e-12)) & (z < below) & (z > above)]
    if not len(T): return 0
    if m.boxes or m.hulls:
        s = EmbreeScene(); TriangleMesh(s, np.concatenate(surface(m.boxes, m.hulls)).astype('f4')); P = np.concatenate([T.mean(1)[None], T.transpose(1, 0, 2)*.9+T.mean(1)*.1]).reshape(-1, 3)
        d = s.run((P+[.0013, .0007, .25]).astype('f4'), np.tile(np.array([0, 0, -1], 'f4'), (len(P), 1)), query='DISTANCE', dists=np.full(len(P), 1e3, 'f4')); T = T[(d.reshape(4, -1) > .25+reach).any(0)]

    class Hulls:                                                             # bed() asks for a fabric's two calls
        @contextmanager
        def at(self, x, y, z, axes): self.c, self.R = np.array([x, y, z]), axes; yield
        def hit(self, x, y, z, w, d, h):                                     # upright sides and three corners where it tilts: level_or_three has nothing left to cut
            q = np.array([self.c+self.R@np.array([i*w/2, j*d/2, h/2]) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for t in (q,) if np.ptp(q[:, 2]) < 1e-3 else (q[[0, 1, 2]], q[[0, 2, 3]]): m.hull(np.concatenate([t, t-[0, 0, h]]))
    return bed(Hulls(), T, skin=skin, thick=thick, **how) if len(T) else 0
