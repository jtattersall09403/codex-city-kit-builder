"""Rooms hollowed out of something: the Orma's rounded vaults, tunnels through pressed books, a hall half cut. Say the hollows; the skin, its solids and its rail follow.

    R = Hollow('Gemin', DARK, voxel=.30)
    R.way([(0, 0, 0), (0, 8, 0), (3, 12, -1.2)], wide=2.6, high=2.7)       # a passage along its floor's middle line
    R.vault((0, 18, -1.2), (5, 4.2), 3.6)                                  # a chamber: half its width and depth, its height
    R.hole((x, y, z), r)                                                    # a round listening hole in a wall
    parts = R.pieces()

A hollow is a soft union, so every edge is round and every way runs into its vault without a joint. `rail` follows a wall at the height of a hand, round every corner.
"""
import math

import numpy as np

from bays import rng
from stock import DARK, WORN, sweep
from lite.mesh import TILE, Mesh


def smin(a, b, k):
    h = np.clip(.5+.5*(b-a)/k, 0, 1)
    return b*(1-h)+a*h-k*h*(1-h)


def smax(a, b, k):
    return -smin(-a, -b, k)


class Hollow:
    def __init__(self, name, mat=DARK, voxel=.30, soft=.55, rough=.06, seed=0, foot=.35, hand=0.):
        self.name, self.mat, self.h, self.soft, self.rough, self.seed, self.foot = name, mat, voxel, soft, rough, seed, foot
        self.shapes, self.sub, self.hand = [], [], hand

    def way(self, path, wide=2.6, high=2.7):
        P = np.asarray(path, float)
        self.shapes.append(("way", P, wide/2, high))
        return self

    def vault(self, at, half, high, square=3., turn=0.):
        self.shapes.append(("vault", np.asarray(at, float), np.asarray(half, float), high, square, turn))
        return self

    def hole(self, at, r):
        self.sub.append(("ball", np.asarray(at, float), r))
        return self

    def slot(self, at, half, turn=0., soft=.12):
        """A squared recess cut into a wall: a bed, a shelf, a seat. at: its middle."""
        self.sub.append(("box", np.asarray(at, float), np.asarray(half, float), turn, soft))
        return self

    def field(self, Q):
        """Below nought in the hollow. Q (n, 3)."""
        F = np.full(len(Q), 9.)
        for s in self.shapes:
            if s[0] == "way":
                _, P, w, high = s
                d = np.full(len(Q), 99.)
                z = np.zeros(len(Q))
                for a, b in zip(P, P[1:]):
                    e = b-a
                    L = e[:2] @ e[:2]
                    t = np.clip(((Q[:, :2]-a[:2]) @ e[:2])/max(L, 1e-9), 0, 1)
                    q = np.linalg.norm(Q[:, :2]-a[:2]-t[:, None]*e[:2], axis=1)
                    near = q < d
                    d = np.where(near, q, d)
                    z = np.where(near, a[2]+t*e[2], z)
                v = Q[:, 2]-z
                c = high*.52
                f = (((np.abs(d)/w)**3+(np.abs(v-c)/(high-c))**3)**(1/3)-1)*min(w, high-c)
                f = np.where(v < c, np.maximum((d/w-1)*w, 0*d-9), f)
                f = smax(f, -v, self.foot)
            else:
                _, o, half, high, p, turn = s
                c, k = math.cos(turn), math.sin(turn)
                x, y = (Q[:, 0]-o[0])*c+(Q[:, 1]-o[1])*k, -(Q[:, 0]-o[0])*k+(Q[:, 1]-o[1])*c
                v = Q[:, 2]-o[2]
                m = high*.42
                r = (np.abs(x/half[0])**p+np.abs(y/half[1])**p)**(1/p)
                f = np.where(v < m, r-1, (r**2.4+(np.abs(v-m)/(high-m))**2.4)**(1/2.4)-1)*min(*half, high)
                f = smax(f, -v, self.foot)
            F = smin(F, f, self.soft)
        for s in self.sub:
            if s[0] == "ball":
                f = np.linalg.norm(Q-s[1], axis=1)-s[2]
                F = smin(F, f, .10)
            else:
                _, o, half, turn, k = s
                c, q = math.cos(turn), math.sin(turn)
                D = Q-o
                L = np.column_stack((D[:, 0]*c+D[:, 1]*q, -D[:, 0]*q+D[:, 1]*c, D[:, 2]))
                e = np.abs(L)-half+k
                f = np.linalg.norm(np.maximum(e, 0), axis=1)+np.minimum(e.max(1), 0)-k
                F = smin(F, f, .08)
        if self.rough:
            w = 0
            for a, m in ((1.1, .6), (2.7, .28), (5.9, .12)):
                w = w+m*np.sin(Q[:, 0]*a+1.3*np.sin(Q[:, 1]*a*.7+self.seed))*np.sin(Q[:, 1]*a*1.1+1.1*np.sin(Q[:, 2]*a*.8))*np.sin(Q[:, 2]*a*1.2+Q[:, 0]*a*.4+self.seed*2)
            F = F+self.rough*w*2*self.keep(Q)
        return F

    def level(self, Q):
        """How high the floor lies under each point: that of the way or vault it is deepest in."""
        best, z = np.full(len(Q), 99.), np.zeros(len(Q))
        for s in self.shapes:
            if s[0] == "vault":
                d = np.maximum(np.abs((Q[:, :2]-s[1][:2])/s[2]).max(1), 0)*1.02
                e = np.full(len(Q), s[1][2])
            else:
                d, e = np.full(len(Q), 99.), np.zeros(len(Q))
                for a, b in zip(s[1], s[1][1:]):
                    v = b-a
                    t = np.clip(((Q[:, :2]-a[:2]) @ v[:2])/max(v[:2] @ v[:2], 1e-9), 0, 1)
                    q = np.linalg.norm(Q[:, :2]-a[:2]-t[:, None]*v[:2], axis=1)/s[2]
                    e = np.where(q < d, a[2]+t*v[2], e)
                    d = np.minimum(d, q)
            z = np.where(d < best, e, z)
            best = np.minimum(best, d)
        return z

    def keep(self, Q):
        """Where the rock stays rough: 1 out of reach, less where hands and feet have been."""
        return np.clip((Q[:, 2]-self.level(Q)-.35)/1.1, 0, 1) if self.hand else np.ones(len(Q))

    def bounds(self):
        P = [s[1] for s in self.shapes if s[0] == "way"]+[np.array([s[1]-(*s[2], 0), s[1]+(*s[2], s[3])]) for s in self.shapes if s[0] == "vault"]
        P = np.concatenate(P)
        return P.min(0)-(3, 3, 1.2), P.max(0)+(3, 3, 4.)

    def grid(self):
        lo, hi = self.bounds()
        ax = [np.arange(a, b+self.h, self.h) for a, b in zip(lo, hi)]
        X = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
        F = np.empty(X.shape[:3], "f4")
        for i in range(len(ax[0])):                         # a slice at a time: a cave is wide and the whole of it is a lot of numbers
            F[i] = self.field(X[i].reshape(-1, 3)).reshape(X.shape[1:3])
        return ax, F

    def pieces(self, tris=22000, chunk=12., tint=None, uvscale=1.):
        """{key: Mesh}: the skin in lengths of about `chunk` metres, each with its own solids. All stand at the origin."""
        import fast_simplification as fs
        from skimage.measure import marching_cubes
        ax, F = self.grid()
        self.ax, self.F = ax, F
        V, T, *_ = marching_cubes(F, 0, spacing=(self.h,)*3)
        V = V+[a[0] for a in ax]
        if len(T) > tris:
            V, T = fs.simplify(V.astype("f4"), T.astype("i4"), target_count=int(tris), agg=4)
            V = V.astype(float)
        if self.hand:                                       # cut the skin along the hand's height, so that the polished part ends on a clean line
            V, T = cut(V, T, V[:, 2]-self.level(V)-self.hand)
        n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
        ok = np.linalg.norm(n, axis=1) > 1e-7
        T, n = T[ok], n[ok]
        c = V[T].mean(1)
        u = n/np.linalg.norm(n, axis=1, keepdims=True)
        into = self.field(c+u*.08)-self.field(c-u*.08)       # towards the hollow the field falls
        if np.mean(into) > 0:
            T, n, u = T[:, ::-1], -n, -u
        vn = np.zeros_like(V)
        for k in range(3):
            np.add.at(vn, T[:, k], n)
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        deep = np.clip((self.field(V+vn*.7)+.7)/.7, 0, 1)     # a corner is nearer to other walls: darker
        col = np.repeat((1.-.45*deep)[:, None], 3, 1)
        if tint is not None:
            col = col*tint(V, vn)
        N = np.where((np.einsum("ijk,ik->ij", vn[T], u) > .55)[..., None], vn[T], u[:, None])
        k = TILE[self.mat]*uvscale
        P = V[T]
        side = np.abs(u*(1, 1, 1.1)).argmax(1)
        uv = np.empty((len(T), 3, 2))
        for a, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            q = side == a
            uv[q] = np.stack((P[q][..., i], P[q][..., j]), -1)/k+a*.31
        cell = np.floor((c[:, :2]-c[:, :2].min(0))/chunk).astype(int)
        out = {}
        for q in np.unique(cell, axis=0):
            on = (cell == q).all(1)
            m = Mesh()
            low = c[:, 2]-self.level(c) < self.hand if self.hand else np.zeros(len(c), bool)
            for mat, w in ((self.mat, on & ~low), (WORN, on & low)):
                if w.any():
                    m._put(mat, P[w], uv[w], np.clip(col[T[w]], 0, 1), N[w])
            out[f"{self.name}{q[0]}{q[1]}"] = m
        self._solids(out, cell, c)
        self.skin = P
        return out

    def _solids(self, out, cell, c):
        """Boxes: the floor by strips under what is drawn, the walls by blocks behind the hollow, 0.6 m a side."""
        from lite import collide
        low = c[:, :2].min(0)
        o = c.min(0)
        for name, m in out.items():
            P = np.concatenate([r[0] for rows in m.parts.values() for r in rows])
            n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            up = n[:, 2] > .55
            for h in collide.follow(P[up], skin=.10, pitch=.3, most=40) if up.any() else ():
                m.hull(h)
            wall = P[np.abs(n[:, 2]) < .8]
            nn = n[np.abs(n[:, 2]) < .8]
            q = wall.mean(1)
            s = .75
            g = np.floor(q/s).astype(int)
            for b in np.unique(g, axis=0):
                on = (g == b).all(1)
                d = nn[on].mean(0)
                d = d/max(np.linalg.norm(d), 1e-6)
                p = q[on].mean(0)-d*.20
                m.solid(p, (s*1.05, .36, s*1.05), math.atan2(d[1], d[0])+math.pi/2)
        return o, low

    def contours(self, z, least=2.):
        """The wall's line at height z over the datum: closed or open runs of points, the hollow on the left."""
        from skimage.measure import find_contours
        k = int(np.clip(round((z-self.ax[2][0])/self.h), 0, len(self.ax[2])-1))
        out = []
        for c in find_contours(self.F[..., k], 0.):
            P = np.column_stack((np.interp(c[:, 0], range(len(self.ax[0])), self.ax[0]), np.interp(c[:, 1], range(len(self.ax[1])), self.ax[1])))
            if np.hypot(*np.diff(P, axis=0).T).sum() > least:
                out.append(P)
        return out


def cut(V, T, f):
    """Split triangles along f = 0. f: a value for each corner."""
    f = np.where(np.abs(f) < 1e-3, 1e-3, f)
    V, new, out, seen = list(V), [], [], {}

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in seen:
            t = f[k[0]]/(f[k[0]]-f[k[1]])
            seen[k] = len(V)+len(new)
            new.append(V[k[0]]+(V[k[1]]-V[k[0]])*t)
        return seen[k]
    s = f[T] > 0
    whole = s.all(1) | ~s.any(1)
    for t, q in zip(T[~whole], s[~whole]):
        k = int(np.argmax(q == (q.sum() == 1)))
        a, b, c = t[k], t[(k+1) % 3], t[(k+2) % 3]
        d, e = mid(a, b), mid(a, c)
        out += [(a, d, e), (d, b, c), (d, c, e)]
    return np.array(V+new), np.concatenate([T[whole], np.array(out, int).reshape(-1, 3)])


def even(P, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, round(d[-1]/step)+1)
    s = np.linspace(0, d[-1], n)
    return np.column_stack([np.interp(s, d, P[:, i]) for i in range(P.shape[1])])


def rail(R, zs, out=.10, step=.45, keep=lambda p: True, chunk=12.):
    """The hand's way: a smooth band of stone that stands out of the wall 1.1 m up with a groove along it, following every wall. zs: heights over the datum, one for each level."""
    parts, lo = {}, R.bounds()[0]
    prof = np.array([(-.05, -.17), (.07, -.15), (.115, -.06), (.055, 0), (.115, .06), (.07, .15), (-.05, .17)])
    for z in zs:
        for P in R.contours(z):
            P = even(P, step)
            for _ in range(2):
                P[1:-1] = (P[:-2]+2*P[1:-1]+P[2:])/4
            t = np.gradient(P, axis=0)
            n = np.column_stack((-t[:, 1], t[:, 0]))
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            probe = R.field(np.column_stack((P+n*.25, np.full(len(P), z))))-R.field(np.column_stack((P-n*.25, np.full(len(P), z))))
            if np.mean(probe) > 0:
                P, n = P[::-1], -n[::-1]
            a = 0
            while a < len(P)-1:
                b = min(a+max(2, int(chunk/step/2)), len(P)-1)
                k = "".join(str(int(v)) for v in np.floor((P[a]-lo[:2])/chunk))
                m = parts.setdefault(k, Mesh())
                q = P[a:b+1]
                if keep((*q.mean(0), z)):
                    d = n[a:b+1]
                    G = np.stack([np.column_stack((q+d*o*out/.1, np.full(len(q), z+u))) for o, u in prof], 1)
                    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
                    uv = np.stack(np.broadcast_arrays((s/3.2)[:, None], np.linspace(0, .13, len(prof))[None]), -1)
                    c = np.broadcast_to(np.array([1.1, 1.35, 1.5, 1.05, 1.5, 1.4, 1.2])*.62, (len(q), len(prof)))
                    m.grid(WORN, G, uv, c, True)
                    if (m.parts[WORN][-1][3].reshape(-1, 3)[:, :2].mean(0)@d.mean(0)) < 0:
                        m.parts[WORN].pop()
                        m.grid(WORN, G, uv, c, True, back=True)
                a = b
    return {f"{R.name}Rail{k}": m for k, m in parts.items() if m.count}


def ways(name, lines, floor, mat=WORN, high=.035, wide=.075, step=.3, col=.95):
    """Low ridges in a floor for a foot to follow: each a line of points; floor(x, y) says how high the floor lies. dots: short ridges are knobs."""
    m = Mesh()
    ring = np.array([(-wide/2-.03, -.012), (wide/2+.03, -.012), (wide/2, high), (-wide/2, high)])
    for L in lines:
        P = even(np.asarray(L, float), step) if len(L) > 1 else np.array([L[0], (L[0][0]+.10, L[0][1])])
        Q = np.column_stack((P, [floor(*p) for p in P]))
        sweep(m, mat, Q, ring, col=col, caps=(True, True))
    return {name: m}


def loose_books(m, at, n, spread, seed=0, floor=None, mat=None):
    """Books that slid out: closed, open and lying anyhow. They are part of the heap; the ones a player can take are the game's."""
    from stock import BOOK
    g = rng(f"books{seed}")
    k = 2.
    for i in range(n):
        x, y = at[0]+g.normal(0, spread[0]), at[1]+g.normal(0, spread[1])
        z = at[2] if floor is None else floor(x, y)
        w, d, h = g.uniform(.17, .24), g.uniform(.24, .32), g.uniform(.03, .075)
        a, b, e = g.uniform(0, math.tau), g.uniform(-.35, .35), g.uniform(-.35, .35)
        X = np.array([(p*w/2, q*d/2, r*h) for r in (0, 1) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        X[:, 2] += X[:, 0]*math.tan(b)+X[:, 1]*math.tan(e)
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        X = X @ R.T+(x, y, z-.01)
        o = g.uniform(0, 1, 2)
        for q, s in (((4, 5, 6, 7), (w, d)), ((0, 1, 5, 4), (w, h)), ((1, 2, 6, 5), (d, h)), ((2, 3, 7, 6), (w, h)), ((3, 0, 4, 7), (d, h))):
            cover = q == (4, 5, 6, 7) or q == (3, 0, 4, 7)
            uv = [(o[0], o[1]), (o[0]+.012, o[1]), (o[0]+.012, o[1]+.012), (o[0], o[1]+.012)] if cover else [(o[0], o[1]), (o[0]+s[0]/k, o[1]), (o[0]+s[0]/k, o[1]+s[1]/k), (o[0], o[1]+s[1]/k)]
            m.quad(mat or BOOK, *X[list(q)], uv, g.uniform(.6, 1.2) if cover else 1.)
    return m
