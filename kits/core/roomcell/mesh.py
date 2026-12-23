"""Low cost construction. Metres. Flat faces stay two triangles; only outlines and touched edges get more.

U is the cell, 64 game units. A tiling sheet repeats every four cells, so a four cell piece meets its neighbour.
"""
from math import atan2, cos, hypot, pi, sin
import random
import numpy as np

UNIT = 70.0
U = 64 / UNIT
T = 4 * U
SIZE = dict(mat=2 * U, screen=U, bits=2 * U)
WHITE = (1., 1., 1.)


def bands(table):
    """Texture v of a trim band, top and bottom, from pixel rows of a 2048 sheet."""
    return {k: (1 - y / 2048, 1 - (y + h) / 2048, h / 2048 * T) for k, (y, h) in table.items()}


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

    def face(self, mat, pts, uv=None, normals=None, tint=WHITE, turn=0, two=False):
        """A convex polygon, counter clockwise seen from its front."""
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
        j = lambda: r.uniform(-jit, jit) if jit else 0.
        t = taper
        lo = [(x0 + j(), y0 + j()), (x1 + j(), y0 + j()), (x1 + j(), y1 + j()), (x0 + j(), y1 + j())]
        hi = [(x0 + t + j(), y0 + t + j()), (x1 - t + j(), y0 + t + j()), (x1 - t + j(), y1 - t + j()), (x0 + t + j(), y1 - t + j())]
        zt = [z1 + j() * .5 for _ in range(4)]
        side = ('y', 'X', 'Y', 'x')
        nrm = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)]
        c = min(c, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)

        def inset(p, i, k):                            # slide a corner along side i away from corner k
            a, b = (p[i], p[(i + 1) % 4])
            L = hypot(b[0] - a[0], b[1] - a[1]) or 1
            f = c / L
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) if k == 0 else (b[0] - (b[0] - a[0]) * f, b[1] - (b[1] - a[1]) * f)
        zb0 = z0 if 'z' in skip else z0 + c
        for i in range(4):
            if side[i] in skip:
                continue
            i1 = (i + 1) % 4
            a, b = inset(lo, i, 0), inset(lo, i, 1)
            d, e = inset(hi, i, 0), inset(hi, i, 1)
            self.face(mat, [(*a, zb0), (*b, zb0), (*e, zt[i1] - c), (*d, zt[i] - c)], tint=tint, turn=turn)
        if c > 0:
            for i in range(4):                         # upright arrises
                k = (i + 1) % 4
                if side[i] in skip or side[k] in skip:
                    continue
                a, b = inset(lo, i, 1), inset(lo, k, 0)
                d, e = inset(hi, i, 1), inset(hi, k, 0)
                self.face(mat, [(*a, zb0), (*b, zb0), (*e, zt[k] - c), (*d, zt[k] - c)], normals=[nrm[i], nrm[k], nrm[k], nrm[i]], tint=tint, turn=turn)
        ins = lambda p, i: (p[i][0] + (c if i in (0, 3) else -c), p[i][1] + (c if i < 2 else -c))
        if 'Z' not in skip:
            q = [ins(hi, i) for i in range(4)]
            self.face(cap or mat, [(*q[i], zt[i]) for i in range(4)], tint=tint, turn=turn)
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
            uv = [(ua, va), (ua, vb), (ub, vb), (ub, va)]
            if uvw:
                uv = [uvw(k, w) for k, w in ((0, i / n), (0, (i + 1) / n), (1, (i + 1) / n), (1, i / n))]
            self.face(mat, [p0 + q0 * r0, p0 + q1 * r0, p1 + q1 * r1, p1 + q0 * r1], uv=uv, normals=[q0, q1, q1, q0], tint=tint)
        if caps and span > 6:
            for p, r, sgn in ((p0, r0, -1), (p1, r1, 1)):
                pts = [p + ring[i] * r for i in range(n)]
                self.face(mat, pts if sgn > 0 else pts[::-1], tint=tint)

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
