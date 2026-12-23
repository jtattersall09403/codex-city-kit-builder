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


def surface(boxes, hulls):
    """Triangles of boxes and hulls, for the walk check and pictures."""
    from scipy.spatial import ConvexHull
    out = []; s = np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)])
    for b in boxes: c, q = math.cos(b[6]), math.sin(b[6]); P = s*b[3:6]; out.append(P @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]])+b[:3])
    return [P[ConvexHull(P, qhull_options='QJ').simplices] for P in out+[np.asarray(h) for h in hulls]]
