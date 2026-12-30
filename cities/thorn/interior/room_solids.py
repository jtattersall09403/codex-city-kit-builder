"""The room's solids as turned boxes, for kits/core/furnish: rows of middle, size, turn matrix. From the same shapes the models carry."""
import json, math
import numpy as np
from shapely.geometry import MultiPoint, box
from scipy.spatial import ConvexHull
from shapely import affinity
STRIP = .25


def prism(P):
    """A flat-topped convex solid as boxes: one where its plan is a rectangle, strips along its longest edge where it is not."""
    P = np.asarray(P, float); g = MultiPoint(P[:, :2]).convex_hull; z0, z1 = P[:, 2].min(), P[:, 2].max()
    if g.geom_type != 'Polygon' or g.area < 1e-4: return []
    R = np.array(g.minimum_rotated_rectangle.exterior.coords)[:-1]; e = R[1]-R[0]; a = math.atan2(e[1], e[0]); c, s = math.cos(a), math.sin(a); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    row = lambda x0, y0, x1, y1: (np.append(np.array([[c, -s], [s, c]]) @ [(x0+x1)/2, (y0+y1)/2], (z0+z1)/2), np.array([x1-x0, y1-y0, z1-z0]), M)
    if len(np.unique(P[:, 2].round(3))) > 2: return ramp(P)
    q = affinity.rotate(g, -a, origin=(0, 0), use_radians=True); x0, y0, x1, y1 = q.bounds
    if q.area > .97*(x1-x0)*(y1-y0): return [row(x0, y0, x1, y1)]
    n = max(2, math.ceil((y1-y0)/STRIP)); Y = np.linspace(y0, y1, n+1); out = []
    for a0, a1 in zip(Y, Y[1:]):
        k = q & box(x0-1, a0, x1+1, a1)
        if k.area > 1e-4: m = k.area/(a1-a0); mid = k.centroid.x; out.append(row(mid-m/2, a0, mid+m/2, a1))
    return out


def ramp(P):
    """A sloped solid (a stair's walking surface) as thin steps that follow its top and its foot."""
    H = ConvexHull(P, qhull_options='QJ'); up = H.equations[H.equations[:, 2] > .2]; k = up[np.argmin(up[:, 2])]; d = -k[:2]/k[2]; L = np.hypot(*d)
    if L < 1e-3: return []
    d = d/L; t = P[:, :2] @ d; w = P[:, :2] @ [-d[1], d[0]]; n = max(1, math.ceil((t.max()-t.min())*L/.06)); T = np.linspace(t.min(), t.max(), n+1); out = []; E = H.equations; M = np.array([[d[0], -d[1], 0], [d[1], d[0], 0], [0, 0, 1.]])
    for a, b in zip(T, T[1:]):
        m = (a+b)/2; mid = (w.min()+w.max())/2; p = np.array([d[0]*m-d[1]*mid, d[1]*m+d[0]*mid]); r = -(E[:, :2] @ p+E[:, 3])/np.where(np.abs(E[:, 2]) < 1e-6, 1, E[:, 2]); hi = r[E[:, 2] > 1e-6].min(); lo = r[E[:, 2] < -1e-6].max()
        if hi > lo+.01: out.append((np.append(p, (lo+hi)/2), np.array([b-a, w.max()-w.min(), hi-lo]), M))
    return out


def rows(c):
    out = []
    for q in c.refs:
        m = c.pieces[q['piece']]; a = q['yaw']; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); at = np.array(q['at']); k = q['scale']
        for x, y, z, w, d, h, t in m.boxes: b = a+t; out.append((R @ np.array([x, y, z])*k+at, np.array([w, d, h])*k, np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1.]])))
        for h in getattr(m, 'hulls', []): out += [(R @ p*k+at, s*k, R @ M) for p, s, M in prism(h)]
    return out


def write(path, c): path.write_text(json.dumps([[*np.round(p, 3).tolist(), *np.round(s, 3).tolist(), *np.round(M, 4).ravel().tolist()] for p, s, M in rows(c)], separators=(',', ':'))+'\n')
