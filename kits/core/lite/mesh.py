"""Triangles by material, with metres, UVs and vertex colour. The one mesh type of the light kit.

A piece is a Mesh: {material: arrays}. One material is one shape in the game file. UVs are metres divided
by the sheet's tile size unless a face names a strip or a cell of an atlas sheet.
"""
import math
import numpy as np
import mapbox_earcut as earcut

# Set by the city: material -> metres one repeat covers. Atlas sheets use 1.
TILE = {}


def cross(a, b):
    """np.cross for rows of three, several times quicker on small arrays."""
    x, y, z = a[..., 0], a[..., 1], a[..., 2]; u, v, w = b[..., 0], b[..., 1], b[..., 2]; n = np.empty(np.broadcast_shapes(a.shape, b.shape)); n[..., 0] = y*w-z*v; n[..., 1] = z*u-x*w; n[..., 2] = x*v-y*u; return n


class Mesh:
    def __init__(self):
        self.parts = {}
        self.boxes = []     # collision: centre3, size3, yaw
        self.hulls = []     # collision: convex blocks as point lists

    def _put(self, mat, P, UV, C, N):
        self.parts.setdefault(mat, []).append((P, UV, C, N))

    def tris(self, mat, P, UV, col=1., N=None):
        P = np.asarray(P, float).reshape(-1, 3, 3); UV = np.asarray(UV, float).reshape(-1, 3, 2)
        n = cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(n, axis=1)
        keep = a > 1e-7
        if N is None: N = np.repeat((n/np.maximum(a, 1e-12)[:, None])[:, None], 3, 1)
        else: N = np.asarray(N, float).reshape(-1, 3, 3)
        C = np.asarray(col, float)
        if C.ndim == 0: C = np.full(P.shape, float(C))
        elif C.ndim == 1: C = np.broadcast_to(C, P.shape).copy()
        else: C = C.reshape(P.shape)
        self._put(mat, P[keep], UV[keep], C[keep], N[keep])

    def quad(self, mat, a, b, c, d, uv=None, col=1., N=None):
        """a b c d counter-clockwise from outside. uv: four pairs, or None for planar metres."""
        P = np.array([a, b, c, d], float)
        if uv is None: uv = planar(P, mat)
        uv = np.asarray(uv, float); i = [0, 1, 2, 0, 2, 3]
        C = np.asarray(col, float)
        if C.ndim == 2: C = C[i]
        elif C.ndim == 1 and len(C) == 4: C = np.repeat(C[i][:, None], 3, 1)
        self.tris(mat, P[i], uv[i], C, None if N is None else np.asarray(N, float)[i])

    def grid(self, mat, P, UV, col=1., smooth=True, flip=False, back=False):
        """P[r, c, 3], UV[r, c, 2]. Smooth normals from the grid itself. back=True faces the other way along the same cuts, for the
        inside of a twisted skin: flip cuts each panel along its other diagonal, and two such skins laid close cross each other."""
        P = np.asarray(P, float); UV = np.asarray(UV, float); r, c = P.shape[:2]
        i = np.arange(r*c).reshape(r, c)
        q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        if flip: q = q[:, ::-1]
        t = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3); t = t[:, ::-1] if back else t; X = P.reshape(-1, 3); T = X[t]
        n = cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); N = None
        if smooth:
            acc = np.zeros_like(X)
            for k in range(3): np.add.at(acc, t[:, k], n)
            key = np.round(X, 4); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
            s = np.zeros((inv.max()+1, 3)); np.add.at(s, inv, acc); acc = s[inv]
            acc /= np.maximum(np.linalg.norm(acc, axis=1), 1e-12)[:, None]; N = acc[t]
        C = np.asarray(col, float)
        if C.ndim >= 2:
            C = (np.repeat(C.reshape(-1, 1), 3, 1) if C.size == len(X) else C.reshape(-1, 3))[t]
        self.tris(mat, T, UV.reshape(-1, 2)[t], C, N)

    def poly(self, mat, pts, uv=None, col=1., holes=()):
        """Planar polygon (3D points, ccw from outside), optional holes, by ear clipping."""
        rings = [np.asarray(pts, float)]+[np.asarray(h, float) for h in holes]
        P = np.concatenate(rings); n = normal(rings[0]); k = int(np.argmax(np.abs(n)))
        ax = [(1, 2), (2, 0), (0, 1)][k]; flat = P[:, ax].copy()
        if n[k] < 0: flat = flat[:, ::-1]
        t = earcut.triangulate_float64(np.ascontiguousarray(flat), np.cumsum([len(r) for r in rings]).astype('uint32')).reshape(-1, 3)
        T = P[t]; m = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]) @ n; t = np.where((m < 0)[:, None], t[:, ::-1], t)
        uv = planar(P, mat, n) if uv is None else np.asarray(uv, float)
        C = np.asarray(col, float)
        if C.ndim == 1 and len(C) == len(P) and len(P) != 3: C = np.repeat(C[:, None], 3, 1)
        if C.ndim == 2: C = C[t]
        self.tris(mat, P[t], uv[t], C)

    def box(self, mat, c, size, yaw=0., col=1., top=1., skip='', uv=None):
        """Box standing on c (base centre). top scales the upper face. skip: letters of nsewtb."""
        w, d, h = np.array(size, float); u = np.array([math.cos(yaw), math.sin(yaw), 0]); v = np.array([-u[1], u[0], 0])
        c = np.asarray(c, float); s = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        lo = [c+u*i*w/2+v*j*d/2 for i, j in s]; hi = [c+u*i*w/2*top+v*j*d/2*top+[0, 0, h] for i, j in s]
        for k, name in enumerate('senw'):
            if name in skip: continue
            a, b = k, (k+1) % 4; W = w if k % 2 == 0 else d; t = TILE.get(mat, 1.); v = .17*k
            along = [(0, v), (0, v+W/t), (h/t, v+W/t), (h/t, v)] if mat == 'wood' and uv is None and h > 1.3*max(w, d) else uv     # grain runs up a post
            self.quad(mat, lo[a], lo[b], hi[b], hi[a], along, col)
        if 't' not in skip: self.quad(mat, *hi, uv, col)
        if 'b' not in skip: self.quad(mat, *lo[::-1], uv, col)

    def beam(self, mat, a, b, w, h=None, col=1., uvrow=None, ends=False, up=(0, 0, 1)):
        """Rectangular bar between two points, four sides."""
        h = h or w; a, b = np.asarray(a, float), np.asarray(b, float); f = b-a; L = np.linalg.norm(f); f = f/L
        up = np.asarray(up, float)
        if abs(f@up) > .95: up = np.array([1., 0, 0])
        r = np.cross(f, up); r /= np.linalg.norm(r); q = np.cross(r, f)
        o = [(-r*w-q*h)/2, (r*w-q*h)/2, (r*w+q*h)/2, (-r*w+q*h)/2]
        k = TILE.get(mat, 1.)
        for i in range(4):
            j = (i+1) % 4; W = w if i % 2 == 0 else h
            v0, v1 = (uvrow if uvrow else (i*.13, i*.13+W/k))
            self.quad(mat, a+o[i], b+o[i], b+o[j], a+o[j], [(0, v0), (L/k, v0), (L/k, v1), (0, v1)], col)
        if ends:
            self.quad(mat, *[a+o[i] for i in (0, 1, 2, 3)], None, col)
            self.quad(mat, *[b+o[i] for i in (3, 2, 1, 0)], None, col)

    def lathe(self, mat, c, profile, n=12, col=1., squash=1., phase=0., smooth=True, vscale=None, wraps=None, a0=0., a1=math.tau):
        """Revolve (radius, height) pairs, bottom to top, about c."""
        c = np.asarray(c, float); r, z = np.array(profile, float).T; k = TILE.get(mat, 1.)
        A = phase+np.linspace(a0, a1, n+1); R = max(r.max(), .01)
        P = np.stack([c[0]+r[:, None]*np.cos(A), c[1]+r[:, None]*np.sin(A)*squash, np.broadcast_to(c[2]+z[:, None], (len(r), n+1))], -1)
        run = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
        wrap = wraps or max(1, round((a1-a0)*R/k)); UV = np.stack(np.broadcast_arrays(np.linspace(0, wrap, n+1)[None], (run/(vscale or k))[:, None]), -1)
        C = col if np.ndim(col) == 0 else np.repeat(np.asarray(col)[:, None], n+1, 1)
        self.grid(mat, P, UV, C, smooth)

    def add(self, other, at=(0, 0, 0), yaw=0., scale=1., tint=1.):
        c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        S = np.broadcast_to(np.asarray(scale, float), 3)
        for mat, rows in other.parts.items():
            for P, UV, C, N in rows:
                M = N/S @ R.T; M = M/np.maximum(np.linalg.norm(M, axis=-1, keepdims=True), 1e-12)
                self._put(mat, P*S @ R.T+np.asarray(at, float), UV, C*tint, M)
        for b in other.boxes:
            p = R @ (np.array(b[:3])*S)+at; self.boxes.append([*p, *(np.array(b[3:6])*S), b[6]+yaw])
        for h in other.hulls: self.hulls.append(h*S @ R.T+np.asarray(at, float))
        return self

    def hull(self, P):
        """Convex collision block over these points."""
        self.hulls.append(np.asarray(P, float).round(3))

    def solid(self, c, size, yaw=0.):
        """Collision box, centred on c."""
        self.boxes.append([*map(float, c), *map(float, size), float(yaw)])

    def merged(self):
        return {m: [np.concatenate([r[i] for r in rows]) for i in range(4)] for m, rows in self.parts.items() if sum(len(r[0]) for r in rows)}

    @property
    def count(self): return sum(len(r[0]) for rows in self.parts.values() for r in rows)

    def bounds(self):
        P = np.concatenate([r[0].reshape(-1, 3) for rows in self.parts.values() for r in rows]); return P.min(0), P.max(0)

    def shade(self, f):
        """Multiply vertex colour by f(points, normals) -> [n] or [n,3]."""
        for rows in self.parts.values():
            for i, (P, UV, C, N) in enumerate(rows):
                k = np.asarray(f(P.reshape(-1, 3), N.reshape(-1, 3)))
                if k.ndim == 1: k = k[:, None]
                rows[i] = (P, UV, np.clip(C*(k*np.ones(3)).reshape(P.shape), 0, 1), N)


def normal(P):
    P = np.asarray(P, float); Q = np.roll(P, -1, 0); n = np.cross(P, Q).sum(0); return n/max(np.linalg.norm(n), 1e-12)


def planar(P, mat, n=None):
    """World-anchored metres: walls run along the wall and up, floors run east and north."""
    P = np.asarray(P, float); n = normal(P) if n is None else n; k = TILE.get(mat, 1.)
    if abs(n[2]) > .8: return P[:, :2]/k
    t = np.array([-n[1], n[0], 0]); t /= np.linalg.norm(t); up = np.cross(n, t)
    return np.stack([P @ t, P @ up], 1)/k


class Face:
    """A wall face seen from outside: s metres along, h metres up, d metres out. The top may be drawn in."""
    def __init__(self, bl, br, tl, tr):
        self.bl, self.br, self.tl, self.tr = (np.asarray(v, float) for v in (bl, br, tl, tr))
        self.L = np.linalg.norm(self.br-self.bl); self.H = self.tl[2]-self.bl[2]
        self.n = normal([self.bl, self.br, self.tr, self.tl]); self.u0 = 0.
        self.out = np.array([self.n[0], self.n[1], 0]); self.out /= np.linalg.norm(self.out)

    def at(self, s, h, d=0.):
        s, h, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float), np.asarray(d, float)); t = (s/self.L)[..., None]; v = (h/self.H)[..., None]
        return (1-v)*((1-t)*self.bl+t*self.br)+v*((1-t)*self.tl+t*self.tr)+self.out*d[..., None]

    def uv(self, s, h, mat):
        k = TILE.get(mat, 1.); s, h = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float))
        return np.stack([(s+self.u0)/k, (h+self.bl[2])/k], -1)

    def yaw(self): return math.atan2(self.out[1], self.out[0])+math.pi/2


def inset(poly, d):
    """Move edge i of a ccw ring inward by d[i]; mitred corners. Same vertex count."""
    p = np.asarray(poly, float); n = len(p); d = np.broadcast_to(np.asarray(d, float), n)
    e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1)[:, None]; m = np.stack([-e[:, 1], e[:, 0]], 1); q = p+m*d[:, None]; out = []
    for i in range(n):
        a, b = i-1, i; den = e[a, 0]*e[b, 1]-e[a, 1]*e[b, 0]
        if abs(den) < .12: out.append(p[i]+(m[a]*d[a]+m[b]*d[b])/2); continue
        w = q[b]-q[a]; t = (w[0]*e[b, 1]-w[1]*e[b, 0])/den; v = q[a]+e[a]*t; off = v-p[i]; L = np.linalg.norm(off); cap = 2.5*max(abs(d[a]), abs(d[b]), 1e-9)
        out.append(p[i]+off*min(1, cap/max(L, 1e-9)))
    return np.array(out)
