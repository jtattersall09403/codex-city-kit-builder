"""Low cost construction. Metres. Flat faces stay two triangles; only outlines and touched edges get more.

U is the cell, 64 game units. A tiling sheet repeats every four cells, so a four cell piece meets its neighbour.
"""
from math import atan2, cos, hypot, pi, sin
import random
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
import shapely

UNIT = 70.0
U = 64 / UNIT
T = 4 * U
SIZE = dict(mat=2 * U, screen=U, bits=2 * U)
WHITE = (1., 1., 1.)


def bands(table):
    """Texture v of a trim band, top and bottom, from pixel rows of a 2048 sheet."""
    return {k: (1 - y / 2048, 1 - (y + h) / 2048, h / 2048 * T) for k, (y, h) in table.items()}


@lru_cache(None)
def _raised():
    return json.loads((Path(__file__).resolve().parents[1] / 'sheets/raised.json').read_text())


@lru_cache(None)
def shapes(name):
    """The outlines of one band, panel or masonry sheet, as polygons in sheet pixels."""
    return [q.buffer(0) for q in (shapely.Polygon(p[0], p[1:]) for p in _raised()[name]) if q.area > 0]


def _cut(g):
    """A shape's triangles and its rings, all counter clockwise seen from its front, with holes the other way."""
    T3, R = [], []
    for part in shapely.get_parts(g):
        if part.geom_type != 'Polygon' or part.area < 1e-6:
            continue
        c = shapely.get_coordinates(shapely.constrained_delaunay_triangles(part)).reshape(-1, 4, 2)[:, :3]
        a = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 1, 1] - c[:, 0, 1]) * (c[:, 2, 0] - c[:, 0, 0])
        c[a < 0] = c[a < 0][:, ::-1]
        T3.append(c)
        for k, ring in enumerate((part.exterior, *part.interiors)):
            q = np.array(ring.coords)
            R.append(q if ring.is_ccw == (k == 0) else q[::-1])
    return np.concatenate(T3) if T3 else np.zeros((0, 3, 2)), R


@lru_cache(None)
def _whole(name, i):
    return _cut(shapely.transform(shapes(name)[i], lambda p: p * (1, -1)))


WORN = ('slab', 'ashlar', 'basalt', 'ivory', 'timber')


# picture: where its strip starts on the sheet `reed`, how wide it is, and how much of the picture's own u one strip holds
SHARED = dict(tree=(0., .5, 1.), screen=(.5, .25, 1.), mat=(.75, .25, .5))


def _between(q, a, b, c=3):
    """A convex polygon of rows (x, y, z, u, v) cut to a <= u <= b, or v where c is 4."""
    for s, e in ((1, a), (-1, -b)):
        d = q[:, c] * s - e
        out = []
        for i in range(len(q)):
            j = (i + 1) % len(q)
            if d[i] >= -1e-9:
                out.append(q[i])
            if (d[i] > 1e-9 and d[j] < -1e-9) or (d[i] < -1e-9 and d[j] > 1e-9):
                out.append(q[i] + (q[j] - q[i]) * d[i] / (d[i] - d[j]))
        q = np.array(out)
        if len(q) < 3:
            return q
    return q


class Piece:
    def __init__(self, key, phase=0.0, seed=None):
        self.key = key
        self.tri = {}                                  # material -> list of (3 positions, 3 uvs, 3 normals, 3 colours)
        self.boxes = []                                # collision: centre, full size, rotation about z, pitch about x
        self.sockets = []
        self.phase = phase                             # texture offset along x and y in cells
        self.shade = None                              # function(position, normal) -> multiplier
        self.rng = random.Random(seed if seed is not None else key)
        self._m = [np.eye(4)]
        self._run = None                               # which way the timber now being cut runs, its place in the log, its row

    # ---- frames
    def at(self, x=0, y=0, z=0, a=0, rx=0, ry=0):
        p = self

        class Frame:
            def __enter__(s):
                ca, sa, cx, sx, cy, sy = cos(a), sin(a), cos(rx), sin(rx), cos(ry), sin(ry)
                rz = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
                rr = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
                ry_ = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
                m = np.eye(4)
                m[:3, :3] = rz @ rr @ ry_
                m[:3, 3] = x, y, z
                p._m.append(p._m[-1] @ m)

            def __exit__(s, *_):
                p._m.pop()
        return Frame()

    def _put(self, pts):
        m = self._m[-1]
        return np.asarray(pts, 'f8') @ m[:3, :3].T + m[:3, 3]

    # ---- faces
    def uv(self, mat, P, n, turn=0):
        """Plane mapping in piece metres. Walls: u along the face, v up. Floors: u east, v north."""
        s = SIZE.get(mat, T)
        a = np.abs(n)
        if a[2] > .75:
            q = P[:, [0, 1]]
            q = q + self.phase * U if np.isscalar(self.phase) else q + np.asarray(self.phase) * U
        else:
            t = np.array([-n[1], n[0], 0.]) / max(hypot(n[0], n[1]), 1e-9)     # rightwards when facing the wall
            t = -t if False else t
            q = np.stack([P @ t, P[:, 2]], 1)
            ph = self.phase if np.isscalar(self.phase) else self.phase[0]
            q[:, 0] += ph * U
        if turn:
            q = q[:, ::-1]
        return q / s

    def _wood(self, pts, turn):
        """Pieces of a timber face with their place on the shared timber sheet: grain always along the member.

        A box says which way it runs. A bare field runs along x, or with turn upright, and is sawn into boards, four to a cell.
        """
        Q = np.asarray(pts, 'f8')
        n = np.zeros(3)
        for i in range(1, len(Q) - 1):
            n += np.cross(Q[i] - Q[0], Q[i + 1] - Q[0])
        L = np.linalg.norm(n)
        if L < 1e-9:
            return []
        n /= L
        if self._run is None:                          # a field: boards from the sheet's first metre
            ax = 2 if turn and abs(n[2]) < .75 else 1 if turn else 0
            d = np.eye(3)[ax] if ax != 0 or abs(n[2]) > .75 else np.array([-n[1], n[0], 0.]) / max(hypot(n[0], n[1]), 1e-9)
            c = np.cross(n, d)
            u, v = Q @ d, Q @ c / U
            ph = self.phase if np.isscalar(self.phase) else self.phase[1 if ax == 0 else 0]
            v = v * (1 if v[np.argmax(np.abs(v))] >= 0 else -1) + ph
            out = []
            for k in range(int(np.floor(v.min() + 1e-6)), int(np.ceil(v.max() - 1e-6))):
                q = [(*p, a, b) for p, a, b in zip(Q, u, v)]
                for lim, sg in ((k, 1), (k + 1, -1)):  # keep what lies in this metre of boards
                    r = []
                    for i in range(len(q)):
                        p0, p1 = np.array(q[i]), np.array(q[(i + 1) % len(q)])
                        d0, d1 = sg * (p0[4] - lim), sg * (p1[4] - lim)
                        if d0 >= -1e-9:
                            r.append(tuple(p0))
                        if d0 * d1 < -1e-14:
                            r.append(tuple(p0 + (p1 - p0) * d0 / (d0 - d1)))
                    q = r
                    if len(q) < 3:
                        break
                if len(q) >= 3:
                    out.append((np.array(q)[:, :3], [(a / 2 + .37 * k, 1 - min(max(b - k, .002), .998) / 2) for *_, a, b in q]))
            return out
        ax, off, row = self._run
        o = [i for i in range(3) if i != ax]
        if abs(n[ax]) > .75:                           # a cut end: one square of rings
            w = max(np.ptp(Q[:, o[0]]), np.ptp(Q[:, o[1]]), 1e-6)
            k = row % 8
            m = Q.min(0)
            return [(Q, [((k + .06 + .88 * (p[o[0]] - m[o[0]]) / w) / 8, .125 - .125 * (.06 + .88 * (p[o[1]] - m[o[1]]) / w)) for p in Q])]
        b = o[0] if abs(n[o[0]]) < abs(n[o[1]]) else o[1]  # across the grain
        lo, w = Q[:, b].min(), np.ptp(Q[:, b])
        top, h = ((1.6, .15) if w <= .10 else ((1.0, .3), (1.3, .3))[(row + (b == o[0])) % 2])
        k = max(w, h) if w > h - .02 else 0            # a wide face is fitted to the row, a narrow one takes its own width from it
        f = lambda x: top + .01 + (h - .02) * (x - lo) / k if k else top + .01 + (h - .02 - w) * ((row * .37) % 1) + (x - lo)
        return [(Q, [((p[ax] + off) / 2, 1 - f(p[b]) / 2) for p in Q])]

    def face(self, mat, pts, uv=None, normals=None, tint=WHITE, turn=0, two=False):
        """A convex polygon, counter clockwise seen from its front."""
        if mat == 'timber' and uv is None:
            for q, w in self._wood(pts, turn):
                self.face(mat, q, w, normals if len(q) == len(pts) else None, tint, 0, two)
            return
        if mat in SHARED:                              # one of the pictures on a shared sheet: cut where its strip ends, and laid again
            u0, wide, per = SHARED[mat]
            if uv is None:
                Q = self._put(pts)
                n = np.cross(Q[1] - Q[0], Q[2] - Q[0])
                uv = self.uv(mat, Q, n / np.linalg.norm(n), turn)
            q = np.c_[np.asarray(pts, 'f8'), np.asarray(uv, 'f8') / (per, 1)]
            turns = lambda a: range(int(np.floor(a.min() + 1e-6)), max(int(np.ceil(a.max() - 1e-6)), int(np.floor(a.min() + 1e-6)) + 1))
            for k in turns(q[:, 3]):
                s = _between(q, k, k + 1)
                for j in turns(s[:, 4]) if len(s) > 2 else ():
                    r = _between(s, j, j + 1, 4)
                    if len(r) > 2:
                        self.face('reed', r[:, :3], np.c_[u0 + wide * np.clip(r[:, 3] - k, .003, .997), .5 * np.clip(r[:, 4] - j, .002, .998)], None, tint, 0, two)
            return
        if mat == 'relief':                            # the carved panels are the upper half of the same sheet
            mat, uv = 'reed', np.asarray(uv, 'f8') * (1, .5) + (0, .5)
        P = self._put(pts)
        n = np.zeros(3)
        for i in range(1, len(P) - 1):
            n += np.cross(P[i] - P[0], P[i + 1] - P[0])
        L = np.linalg.norm(n)
        if L < 1e-9:
            return
        n /= L
        UV = self.uv(mat, P, n, turn) if uv is None else np.asarray(uv, 'f8')
        N = np.tile(n, (len(P), 1)) if normals is None else np.asarray(normals, 'f8') @ self._m[-1][:3, :3].T
        tint = np.asarray(tint, 'f8')
        C = np.tile(tint, (len(P), 1)) if tint.ndim == 1 else tint
        if self.shade:
            C = C * np.array([np.ones(3) * self.shade(p, k) for p, k in zip(P, N)])
        C = np.minimum(C, 1.)                          # the game's vertex colour only darkens
        out = self.tri.setdefault(mat, [])
        for i in range(1, len(P) - 1):
            j = [0, i, i + 1]
            out.append((P[j], UV[j], N[j], C[j]))
        if two:
            j = list(range(len(P)))[::-1]
            for i in range(1, len(P) - 1):
                k = [j[0], j[i], j[i + 1]]
                out.append((P[k], UV[k], -N[k], C[k]))

    def rect(self, mat, x0, x1, z0, z1, y=0., cuts=(), **k):
        """Upright face looking to -y."""
        zs = [z0, *[c for c in cuts if z0 < c < z1], z1]
        for a, b in zip(zs, zs[1:]):
            self.face(mat, [(x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b)], **k)

    def strip(self, mat, band, x0, x1, profile, u0=0., tint=WHITE, uscale=1.0, smooth=False):
        """Extrude a profile of (y, z), listed from the bottom up, along x. band maps its whole length to a trim row."""
        top, bot, _ = band
        d = [0.]
        for a, b in zip(profile, profile[1:]):
            d.append(d[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        ph = self.phase if np.isscalar(self.phase) else self.phase[0]
        for i in range(len(profile) - 1):
            (ya, za), (yb, zb) = profile[i:i + 2]
            va, vb = (bot + (top - bot) * q / d[-1] for q in d[i:i + 2])
            ua, ub = ((x * uscale + u0 + ph * U) / T for x in (x0, x1))
            self.face(mat, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], uv=[(ua, va), (ub, va), (ub, vb), (ua, vb)], tint=tint)

    def box(self, mat, x0, y0, z0, x1, y1, z1, c=.02, skip='', tint=WHITE, turn=0, jit=0., taper=0., cap=None):
        """A dressed block. c is the arris, soft shaded as one bevel. skip names hidden sides: x X y Y z Z."""
        r = self.rng
        if mat == 'timber' and self._run is None:
            self._run = (int(np.argmax((x1 - x0, y1 - y0, z1 - z0))), r.random() * 2, r.randrange(8))
            self.box(mat, x0, y0, z0, x1, y1, z1, c, skip, tint, turn, jit, taper, cap)
            self._run = None
            return
        j = lambda: r.uniform(-jit, jit) if jit else 0.
        t = taper
        c = c0 = min(c, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
        lo = [(x0 + j(), y0 + j()), (x1 + j(), y0 + j()), (x1 + j(), y1 + j()), (x0 + j(), y1 + j())]
        hi = [(x0 + t + j(), y0 + t + j()), (x1 - t + j(), y0 + t + j()), (x1 - t + j(), y1 - t + j()), (x0 + t + j(), y1 - t + j())]
        zt = [z1 + j() * .5 + (c0 if 'Z' in skip else 0) for _ in range(4)]
        side = ('y', 'X', 'Y', 'x')
        nrm = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)]

        def inset(p, i, k):                            # slide a corner along side i away from corner k
            a, b = (p[i], p[(i + 1) % 4])
            L = hypot(b[0] - a[0], b[1] - a[1]) or 1
            f = 0 if side[(i + (1 if k else 3)) % 4] in skip else c / L      # a hidden neighbour: run right to the end
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) if k == 0 else (b[0] - (b[0] - a[0]) * f, b[1] - (b[1] - a[1]) * f)
        zb0 = z0 if 'z' in skip else z0 + c
        flat = tuple(np.asarray(tint, 'f8') * (.86 if c > 0 and mat in WORN else 1.))       # an arris is rubbed paler than its faces
        for i in range(4):
            if side[i] in skip:
                continue
            i1 = (i + 1) % 4
            a, b = inset(lo, i, 0), inset(lo, i, 1)
            d, e = inset(hi, i, 0), inset(hi, i, 1)
            self.face(mat, [(*a, zb0), (*b, zb0), (*e, zt[i1] - c), (*d, zt[i] - c)], tint=flat, turn=turn)
        if c > 0:
            for i in range(4):                         # upright arrises
                k = (i + 1) % 4
                if side[i] in skip or side[k] in skip:
                    continue
                a, b = inset(lo, i, 1), inset(lo, k, 0)
                d, e = inset(hi, i, 1), inset(hi, k, 0)
                self.face(mat, [(*a, zb0), (*b, zb0), (*e, zt[k] - c), (*d, zt[k] - c)], normals=[nrm[i], nrm[k], nrm[k], nrm[i]], tint=tint, turn=turn)
        cc = {k: 0 if k in skip else c for k in 'xXyY'}
        ins = lambda p, i: (p[i][0] + (cc['x'] if i in (0, 3) else -cc['X']), p[i][1] + (cc['y'] if i < 2 else -cc['Y']))
        if 'Z' not in skip:
            q = [ins(hi, i) for i in range(4)]
            self.face(cap or mat, [(*q[i], zt[i]) for i in range(4)], tint=tint if cap else flat, turn=turn)
            for i in range(4):
                if side[i] in skip or c <= 0:
                    continue
                k = (i + 1) % 4
                d, e = inset(hi, i, 0), inset(hi, i, 1)
                self.face(mat, [(*d, zt[i] - c), (*e, zt[k] - c), (*q[k], zt[k]), (*q[i], zt[i])], normals=[nrm[i], nrm[i], (0, 0, 1), (0, 0, 1)], tint=tint, turn=turn)
                if side[k] not in skip:
                    f = inset(hi, k, 0)
                    self.face(mat, [(*e, zt[k] - c), (*f, zt[k] - c), (*q[k], zt[k])], normals=[nrm[i], nrm[k], (0, 0, 1)], tint=tint, turn=turn)
        if 'z' not in skip:
            q = [ins(lo, i) for i in range(4)]
            self.face(mat, [(*q[i], z0) for i in (3, 2, 1, 0)], tint=tint, turn=turn)
            for i in range(4):
                if side[i] in skip or c <= 0:
                    continue
                k = (i + 1) % 4
                d, e = inset(lo, i, 0), inset(lo, i, 1)
                self.face(mat, [(*q[i], z0), (*q[k], z0), (*e, zb0), (*d, zb0)], normals=[(0, 0, -1), (0, 0, -1), nrm[i], nrm[i]], tint=tint, turn=turn)
                if side[k] not in skip:
                    f = inset(lo, k, 0)
                    self.face(mat, [(*e, zb0), (*q[k], z0), (*f, zb0)], normals=[nrm[i], (0, 0, -1), nrm[k]], tint=tint, turn=turn)

    def tube(self, mat, p0, p1, r0, r1=None, n=7, caps=True, tint=WHITE, a0=0., v0=0., span=2 * pi, uvw=None):
        """A pole from p0 to p1, grain along it."""
        r1 = r0 if r1 is None else r1
        p0, p1 = np.asarray(p0, 'f8'), np.asarray(p1, 'f8')
        d = p1 - p0
        L = np.linalg.norm(d)
        d /= L
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        t = [a0 + span * i / n for i in range(n + 1)]
        ring = [np.cos(q) * a + np.sin(q) * b for q in t]
        s = SIZE.get(mat, T)
        per = span * max(r0, r1)
        for i in range(n):
            q0, q1 = ring[i], ring[i + 1]
            va, vb = (v0 + per * i / n) / s, (v0 + per * (i + 1) / n) / s
            ua, ub = 0, L / s
            if mat == 'timber':                        # round the pole and back, so no seam shows
                m = (n + 1) // 2                        # turned back at a corner, or an odd pole has one side drawn from a single row
                f = lambda k: 1 - (1.01 + .3 * (v0 * 7 % 1 > .5) + .28 * (k / m if k <= m else (n - k) / (n - m))) / 2
                va, vb, ua, ub = f(i), f(i + 1), v0, v0 + L / 2
            uv = [(ua, va), (ua, vb), (ub, vb), (ub, va)]
            if uvw:
                uv = [uvw(k, w) for k, w in ((0, i / n), (0, (i + 1) / n), (1, (i + 1) / n), (1, i / n))]
            self.face(mat, [p0 + q0 * r0, p0 + q1 * r0, p1 + q1 * r1, p1 + q0 * r1], uv=uv, normals=[q0, q1, q1, q0], tint=tint)
        if caps and span > 6:
            for p, r, sgn in ((p0, r0, -1), (p1, r1, 1)):
                pts = [p + ring[i] * r for i in range(n)]
                w = [((.5 + .44 * cos(q)) / 8, .0625 + .055 * sin(q)) for q in t[:n]] if mat == 'timber' else None
                self.face(mat, pts if sgn > 0 else pts[::-1], uv=w if w is None or sgn > 0 else w[::-1], tint=tint)

    def lathe(self, mat, profile, n=12, tint=WHITE, a0=0., span=2 * pi, uv0=(0, 0), w=None, inward=False):
        """Turn (r, z), listed so the outside is on the right going up, about z."""
        s = SIZE.get(mat, T)
        d = [0.]
        for a, b in zip(profile, profile[1:]):
            d.append(d[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        nn = []
        for i in range(len(profile)):
            a, b = profile[max(i - 1, 0)], profile[min(i + 1, len(profile) - 1)]
            L = hypot(b[0] - a[0], b[1] - a[1]) or 1
            nn.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))
        rmax = max(p[0] for p in profile)
        w = w or span * rmax / s
        for i in range(n):
            A, B = a0 + span * i / n, a0 + span * (i + 1) / n
            for k in range(len(profile) - 1):
                (ra, za), (rb, zb) = profile[k:k + 2]
                pts = [(ra * cos(A), ra * sin(A), za), (ra * cos(B), ra * sin(B), za), (rb * cos(B), rb * sin(B), zb), (rb * cos(A), rb * sin(A), zb)]
                no = [(nn[k][0] * cos(A), nn[k][0] * sin(A), nn[k][1]), (nn[k][0] * cos(B), nn[k][0] * sin(B), nn[k][1]),
                      (nn[k + 1][0] * cos(B), nn[k + 1][0] * sin(B), nn[k + 1][1]), (nn[k + 1][0] * cos(A), nn[k + 1][0] * sin(A), nn[k + 1][1])]
                uv = [(uv0[0] + w * i / n, uv0[1] + d[k] / s), (uv0[0] + w * (i + 1) / n, uv0[1] + d[k] / s), (uv0[0] + w * (i + 1) / n, uv0[1] + d[k + 1] / s), (uv0[0] + w * i / n, uv0[1] + d[k + 1] / s)]
                keep = [j for j in range(4) if not ((j == 1 and ra < 1e-6) or (j == 3 and rb < 1e-6))]
                q = [[v[j] for j in keep] for v in (pts, uv, no)]
                if inward:
                    q = [v[::-1] for v in q]
                    q[2] = [(-x, -y, -z) for x, y, z in q[2]]
                self.face(mat, q[0], uv=q[1], normals=q[2], tint=tint)

    # ---- what the sheets show standing out, stood out
    def relief(self, mat, name, x0, x1, z0, z1, *, u0, v0, lift, s=T / 2048, y=0., skip=(), side=.72, wrap=2048, tall=2048, tint=WHITE, most=99):
        """Stand a sheet's own shapes off an upright face that looks to -y.

        u0 and v0 are the sheet pixels at x 0 and z 0, s metres a pixel. Shapes cut by the stretch are cut; lift is metres, or a pair to draw between.
        skip lists (x0, x1, z0, z1) no shape may touch.
        """
        clip = shapely.box(x0, z0, x1, z1)
        n = 0
        for k in range(int((u0 + x0 / s) // wrap), int((u0 + x1 / s) // wrap) + 1) if wrap else (0,):
            for iq, q in enumerate(shapes(name)):
                a, b, c, d = q.bounds
                X0, X1, Z0, Z1 = (a + k * wrap - u0) * s, (c + k * wrap - u0) * s, (v0 - d) * s, (v0 - b) * s
                kz = round((z0 + z1 - Z0 - Z1) / 2 / (2048 * s)) if wrap and mat in ('ashlar', 'rubble', 'basalt') else 0
                Z0, Z1 = Z0 + kz * 2048 * s, Z1 + kz * 2048 * s
                if X1 <= x0 or X0 >= x1 or Z1 <= z0 or Z0 >= z1 or n >= most:
                    continue
                whole = mat in ('ashlar', 'rubble', 'basalt')
                if whole and (X0 < x0 + .01 or X1 > x1 - .01 or Z0 < z0 + .02 or Z1 > z1 - .02 or any(X0 < h[1] and X1 > h[0] and Z0 < h[3] and Z1 > h[2] for h in skip)):
                    continue
                h = lift if np.isscalar(lift) else self.rng.uniform(*lift)
                n += 1
                move = lambda p: (p + (k * wrap - u0, v0 + kz * 2048)) * s
                if X0 >= x0 - 1e-6 and X1 <= x1 + 1e-6 and Z0 >= z0 - 1e-6 and Z1 <= z1 + 1e-6:
                    tri, rings = _whole(name, iq)
                    tri, rings = move(tri), [move(c) for c in rings]
                else:
                    tri, rings = _cut(shapely.transform(q, lambda p: move(p * (1, -1))) & clip)
                q3 = np.stack([tri[..., 0], np.full(tri.shape[:2], y - h), tri[..., 1]], -1)
                self._many(mat, q3, tri, u0, v0, s, tall, tint)
                for c in rings:
                    e = np.stack([c[:-1], c[1:]], 1)
                    e = e[~((np.abs(e[:, 0, 0] - e[:, 1, 0]) < 1e-6) & ((np.abs(e[:, 0, 0] - x0) < 1e-6) | (np.abs(e[:, 0, 0] - x1) < 1e-6)))]    # a cut end meets its neighbour
                    i, dy = np.array([[0, 0, 1], [0, 1, 1]]), np.array([[-h, 0, 0], [-h, 0, -h]]) + y
                    f = e[:, i]                                # two triangles a side: (n, 2, 3, 2)
                    w = np.stack([f[..., 0], np.broadcast_to(dy, f.shape[:3]), f[..., 1]], -1).reshape(-1, 3, 3)
                    d = (e[:, 1] - e[:, 0])[:, ::-1] * (-1, 1)          # its picture has a little width from front to back, or the light on it has no direction
                    d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * min(h, .012)
                    f = f + d[:, None, None] * np.array([[0, 1, 1], [0, 1, 0]])[None, :, :, None]
                    self._many(mat, w, f.reshape(-1, 3, 2), u0, v0, s, tall, tuple(side * v for v in tint))

    def _many(self, mat, P, xz, u0, v0, s, tall, tint):
        """Many triangles at once, their texture read from the sheet under them."""
        if not len(P):
            return
        m = self._m[-1]
        P = P @ m[:3, :3].T + m[:3, 3]
        N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        L = np.linalg.norm(N, axis=1)
        ok = L > 1e-10
        P, N, xz = P[ok], N[ok] / L[ok, None], xz[ok]
        UV = np.stack([(xz[..., 0] / s + u0) / 2048, 1 - (v0 - xz[..., 1] / s) / tall], -1)
        if mat == 'relief':
            mat, UV = 'reed', UV * (1, .5) + (0, .5)
        C = np.ones_like(P) * tint
        if self.shade:
            seen = {}
            for i in range(len(P)):
                for k in range(3):
                    key = round(P[i, k, 2], 2), round(N[i, 2], 1)
                    if key not in seen:
                        seen[key] = self.shade(P[i, k], N[i])
                    C[i, k] *= seen[key]
        C = np.minimum(C, 1.)
        self.tri.setdefault(mat, []).extend(zip(P, UV, np.repeat(N[:, None], 3, 1), C))

    # ---- records
    def solid(self, x0, y0, z0, x1, y1, z1):
        self.hull((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)

    def hull(self, x, y, z, w, d, h, a=0., rx=0.):
        m = self._m[-1]
        ca, sa, cx, sx = cos(a), sin(a), cos(rx), sin(rx)
        r = m[:3, :3] @ np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        self.boxes.append((m[:3, :3] @ (x, y, z) + m[:3, 3], (w, d, h), r))

    def socket(self, role, x, y, z, yaw=0., **k):
        p = self._put([(x, y, z)])[0]
        m = self._m[-1]
        self.sockets.append(dict(role=role, at=p.tolist(), yaw=yaw + atan2(m[1, 0], m[0, 0]), **k))

    def arrays(self):
        """Welded arrays a material: positions, uvs, normals, colours, triangles."""
        out = {}
        for mat, tris in self.tri.items():
            P, V, N, C = (np.concatenate([t[i] for t in tris]).astype('f4') for i in range(4))
            key = np.concatenate([np.round(P, 4), np.round(V, 4), np.round(N, 2), np.round(C, 2)], 1)
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            F = inv.reshape(-1, 3)
            F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
            n = N[first]
            n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
            out[mat] = dict(P=P[first], UV=V[first], N=n, C=np.clip(C[first], 0, 1), F=F)
        return out
