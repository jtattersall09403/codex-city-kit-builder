"""Rock salt cut from a solid. It lies in level beds and breaks in cubes, so a hollow in it has square steps, square pockets and square corners, whatever its shape.

    U = Hollow(lo, hi, h)                       a block of rock, in points h apart
    U.cut(wall, floor, box, rough)              takes a hollow out of it. wall(x, y, z): metres past the hollow's side; floor(x, y): its floor. rough: 0 gnawed smooth .. 1 all cubes
    V, T, col = U.skin(tris, tone)              corners, faces, colour; then lay() of this file puts them in a mesh
Each hollow is asked at the middle of the block a point lies in, not at the point: so a block stands or has gone as a whole.
"""
import math

import numpy as np

from stock import CRUST, SALT, unit


def noise(P, seed, wave, octaves=2):
    from lite.rock import _noise
    return _noise(P, seed, wave, octaves, .5).astype("f4")


def hashed(key, m):
    return ((np.sin((key % 1000003).astype("f8")*12.9898+m*78.233)*43758.5453) % 1).astype("f4")


def blocks(x, y, z, seed, thick, block, turn=.35):
    """For each point the middle of its block, the block's own number, and how near the point is to the block's side."""
    g = np.random.default_rng(seed)
    n = 160
    at = np.cumsum(g.uniform(*thick, n))
    at = (at-at[n//2]).astype("f4")
    c, s = np.cos(turn), np.sin(turn)
    lean = .018*x-.012*y+.10*np.sin(x*.23+y*.17+seed)
    w = z+lean
    b = np.clip(np.searchsorted(at, w), 1, n-1)
    lo, hi = at[b-1], at[b]
    near = np.minimum(w-lo, hi-w)
    key = b.astype(np.int64)
    out = []
    for q in (x*c+y*s, -x*s+y*c):
        d, o = g.uniform(*block, n)[b].astype("f4"), g.uniform(0, 9, n)[b].astype("f4")
        i = np.floor(q/d+o)
        f = q/d+o-i
        near = np.minimum(near, np.minimum(f, 1-f)*d)
        out.append((i+.5-o)*d)
        key = key*1009+i.astype(np.int64)+500
    u, v = out
    return u*c-v*s, u*s+v*c, (lo+hi)/2-lean, key, near, b


class Hollow:
    def __init__(self, lo, hi, h):
        self.ax = [np.arange(a, b+h, h, dtype="f4") for a, b in zip(lo, hi)]
        self.h, self.lo = h, np.array([a[0] for a in self.ax], float)
        self.F = np.full([len(a) for a in self.ax], .9, "f4")

    def cut(self, wall, floor, box, rough=1., seed=3, own=.55, wear=.05):
        i = [slice(max(0, int((a-o)/self.h)), max(1, int((b-o)/self.h)+2)) for a, b, o in zip(box[0], box[1], self.lo)]
        X, Y, Z = np.meshgrid(*[a[s] for a, s in zip(self.ax, i)], indexing="ij")
        w = wall(X, Y, Z).astype("f4")
        near = np.abs(w) < 1.7
        x, y, z = X[near], Y[near], Z[near]
        P = np.stack([x, y, z], -1)
        n = noise(P, seed, 2.6)
        if rough > 0:
            a = blocks(x, y, z, seed+10, (.42, 1.05), (.7, 1.9))
            b = blocks(x, y, z, seed+20, (.20, .44), (.28, .75), .35)
            A = wall(*a[:3])-own*(hashed(a[3], 1)**1.6)-np.where(hashed(a[3], 2) < .10, .55, 0)
            B = wall(*b[:3])-own*.55*hashed(b[3], 3)
            v = np.where(hashed(a[3], 4) < .42, A, .45*A+.55*B)             # some blocks are whole, some have crumbled into small ones
            v = v+.14*np.clip(1-a[4]/.10, 0, 1)*-1
            q = np.clip(v/(self.h*.9), -1, 1)*self.h*.9                     # square: in or out, with one step between
            v = rough*q+(1-rough)*(w[near]+wear*n*2)
        else:
            v = w[near]+wear*n*2
        w[near] = v
        w = np.maximum(w, floor(X, Y)-Z+.0)
        f = self.F[tuple(i)]
        self.F[tuple(i)] = np.minimum(f, np.clip(w, -2, 2))

    def stand(self, solid, box, seed=3, own=.5):
        """Rock that stands in the open air, in the same beds and blocks: solid(x, y, z) metres outside it."""
        i = [slice(max(0, int((a-o)/self.h)), max(1, int((b-o)/self.h)+2)) for a, b, o in zip(box[0], box[1], self.lo)]
        X, Y, Z = np.meshgrid(*[a[s] for a, s in zip(self.ax, i)], indexing="ij")
        w = solid(X, Y, Z).astype("f4")
        near = np.abs(w) < 1.6
        x, y, z = X[near], Y[near], Z[near]
        a = blocks(x, y, z, seed+10, (.45, 1.0), (.9, 2.3))
        b = blocks(x, y, z, seed+20, (.22, .48), (.35, .9), .35)
        A, B = solid(*a[:3])+own*hashed(a[3], 1)**1.5, solid(*b[:3])+own*.6*hashed(b[3], 3)
        v = np.where(hashed(a[3], 4) < .5, A, .5*A+.5*B)+.16*np.clip(1-a[4]/.10, 0, 1)
        w[near] = .7*np.clip(v, -.3, .3)+.3*np.clip(w[near], -1, 1)
        self.F[tuple(i)] = np.maximum(self.F[tuple(i)], np.clip(-w, -2, 2))

    def fill(self, solid, box):
        """Rock put back: solid(x, y, z) metres outside it."""
        i = [slice(max(0, int((a-o)/self.h)), max(1, int((b-o)/self.h)+2)) for a, b, o in zip(box[0], box[1], self.lo)]
        X, Y, Z = np.meshgrid(*[a[s] for a, s in zip(self.ax, i)], indexing="ij")
        self.F[tuple(i)] = np.maximum(self.F[tuple(i)], -solid(X, Y, Z))

    def at(self, P, mode="nearest"):
        from scipy.ndimage import map_coordinates
        return map_coordinates(self.F, ((np.asarray(P)-self.lo)/self.h).T, order=1, mode=mode)

    def reach(self, o, d, far=30., step=.06):
        """How far from o along d until rock."""
        t = np.arange(0, far, step)
        q = self.at(np.asarray(o)+np.asarray(d)*t[:, None])
        k = np.argmax(q > 0)
        return float(t[k]) if q.max() > 0 else far

    def skin(self, tris, keep=None, agg=4, rim=True):
        import fast_simplification as fs
        from scipy.ndimage import gaussian_filter, label
        from skimage.measure import marching_cubes
        F = gaussian_filter(self.F, .42)
        if rim:
            for i in range(3):
                E = np.moveaxis(F, i, 0)
                E[0], E[-1] = .2, .2
        part, n = label(F < 0)
        big = np.bincount(part.ravel())[1:].argmax()+1
        F = np.where((part > 0) & (part != big), .05, F)
        V, T, *_ = marching_cubes(F, 0, spacing=(self.h,)*3)
        G = np.stack(np.gradient(F, self.h), -1)
        from scipy.ndimage import map_coordinates
        m = V[T].mean(1)
        n_ = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
        g = np.stack([map_coordinates(G[..., i], (m/self.h).T, order=1, mode="nearest") for i in range(3)], -1)
        if (n_*g).sum() > 0:
            T = T[:, ::-1]
        V, T = V+self.lo, T
        if keep is not None:
            T = T[keep(V[T].mean(1))]
        V, T = fs.simplify(V.astype("f4"), T.astype("i4"), target_count=int(tris), agg=agg)
        V = V.astype(float)
        n_ = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
        ok = np.linalg.norm(n_, axis=1) > 1e-6
        T, n_ = T[ok], n_[ok]
        N = np.zeros_like(V)
        np.add.at(N, T.ravel(), np.repeat(n_, 3, 0))
        N = unit(N)
        deep = sum(np.clip(1+map_coordinates(F, ((V+N*d-self.lo)/self.h).T, order=1, mode="nearest")/d, 0, 1)/3 for d in (.2, .5, 1.))
        return V, T, np.clip(deep, 0, 1), N


TINTS = np.array([(.80, .82, .86), (.70, .72, .76), (.92, .74, .52), (.88, .66, .60), (.95, .93, .90), (.62, .63, .66)])        # smoke, slate, honey, rose, clear, dark
SHARE = np.array([.30, .20, .17, .13, .12, .08])


def colour(V, N, deep, seed=5):
    """Bed by bed its own tint; the corners that stand out catch the light, the pockets lie dark."""
    x, y, z = V.T.astype("f4")
    a = blocks(x, y, z, seed+10-2, (.30, .85), (2.5, 5.))
    k = np.searchsorted(np.cumsum(SHARE), hashed(a[5].astype(np.int64)*7+1, 9))
    k2 = np.searchsorted(np.cumsum(SHARE), hashed(a[3], 5))
    t = TINTS[np.where(hashed(a[3], 6) < .3, k2, k).clip(0, 5)]
    tone = np.interp(deep, [0, .08, .28, .5, .8], [1.22, 1.06, .80, .52, .26])*np.interp(N[:, 2], [-1, -.3, .4, .95], [.78, .9, 1., 1.05])
    return t*(tone*(1+.10*noise(V.astype("f4"), 31, 2.2)))[:, None]


def lay(M, V, T, col, metres=4., mat=SALT, crease=.80, calm=0):
    """Triangles with their picture laid flat from the side each looks to; sharp where they meet at a corner.
    calm: how many rounds a facet asks its neighbours which side the picture comes from, so that it breaks along an edge of the rock and not facet by facet."""
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    u = unit(n)
    order = np.argsort(T.ravel(), kind="stable")
    owner = np.repeat(np.arange(len(T)), 3)[order]
    start = np.searchsorted(T.ravel()[order], np.arange(len(V)+1))
    N = np.zeros((len(T), 3, 3))
    for a, t in enumerate(T):
        for b, v in enumerate(t):
            q = owner[start[v]:start[v+1]]
            N[a, b] = n[q[u[q] @ u[a] > crease]].sum(0)
    axis = np.abs(u*(1, 1, .95)).argmax(1)
    if calm:
        w = n.copy()
        for _ in range(calm):
            at = np.zeros((len(V), 3))
            for b in range(3):
                np.add.at(at, T[:, b], np.abs(w))
            w = unit(at[T].sum(1))*np.linalg.norm(n, axis=1)[:, None]
        side = np.abs(w*(1, 1, .95)).argmax(1)
        axis = np.where(np.abs(u)[np.arange(len(T)), side] > .5, side, axis)      # never so far aslant that the picture is drawn out to twice its length
    P = V[T]
    uv = np.empty((len(T), 3, 2))
    for a, (x, y) in enumerate(((1, 2), (0, 2), (0, 1))):
        k = axis == a
        uv[k] = np.stack([P[k][..., x], P[k][..., y]], -1)/metres+a*.37
    M.tris(mat, P, uv, np.clip(col, 0, 1)[T], unit(N))


def _broken(n=36):
    """Shapes a blow leaves of rock salt: a crooked block, two or three corners gone, no two faces square to each other."""
    from scipy.spatial import ConvexHull
    g = np.random.default_rng(77)
    out = []
    for _ in range(n):
        P = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
        P[:, 0] += P[:, 2]*g.uniform(-.28, .28)
        P[:, 1] += P[:, 2]*g.uniform(-.25, .25)
        P += g.uniform(-.20, .20, P.shape)
        gone = g.choice(8, g.integers(2, 5), replace=False)
        Q = [p for k, p in enumerate(P) if k not in gone]
        for k in gone:                                      # each lost corner leaves a slanting face
            c = g.uniform(.35, 1.2, 3)
            Q += [P[k]-np.sign(P[k])*c*e for e in np.eye(3)]
        Q = np.array(Q)
        H = ConvexHull(Q)
        T = H.simplices.copy()
        m = np.cross(Q[T[:, 1]]-Q[T[:, 0]], Q[T[:, 2]]-Q[T[:, 0]])
        T[(m*H.equations[:, :3]).sum(1) < 0] = T[(m*H.equations[:, :3]).sum(1) < 0][:, ::-1]
        out.append((Q, T, H.equations[:, :3]))
    return out


_BROKEN = []


def cubes(M, spots, g, mat=SALT, tint=None):
    """Broken salt, each lump lying as it fell and settled by its own weight. spots: (x, y, ground's z, size)."""
    if not _BROKEN:
        _BROKEN.extend(_broken())
    for x, y, z, s in spots:
        Q, T, E = _BROKEN[g.integers(len(_BROKEN))]
        d = s*np.array([1, g.uniform(.55, .95), g.uniform(.42, .78)])*.5
        a, b, c = g.uniform(0, 6.28), g.uniform(-.11, .11), g.uniform(-.11, .11)
        ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
        R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, 0, sc], [0, 1, 0], [-sc, 0, cc]])
        t = (TINTS[g.choice(6, p=SHARE)] if tint is None else np.asarray(tint))*g.uniform(.8, 1.1)
        P = (Q*d) @ R.T
        n = unit((E/d) @ R.T)
        keep = n[:, 2] > -.72                                # what it lies on is not made
        P = P+[x, y, z-P[:, 2].min()-.42*d[2]*2]              # two fifths of it are in the ground
        F = P[T[keep]]
        n = n[keep]
        axis = np.abs(n).argmax(1)
        uv = np.empty((len(F), 3, 2))
        o = g.random(2)
        for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
            q = axis == k
            uv[q] = F[q][..., [i, j]]/2.6+o
        sh = np.clip(.42+.72*(F[..., 2]-z)/max(d[2]*1.4, .03), .36, 1.08)
        M.tris(mat, F, uv, np.clip(t[None, None]*sh[..., None], 0, 1))


def crust(M, P, out, w, thick, mat=CRUST, sides=7, sink=.10, seed=0, col=(1., .985, .96)):
    """Salt that has run and set, along a line of points that lie on what it runs on: thick, knobbly, its sides let into the surface, its end a drop.
    out: the way off the surface, one or one a point; w: half its width at each point; thick: how far it stands off."""
    P = np.asarray(P, float)
    n = len(P)
    out = unit(np.broadcast_to(np.asarray(out, float), (n, 3)))
    w, thick = np.broadcast_to(np.asarray(w, float), n), np.broadcast_to(np.asarray(thick, float), n)
    d = unit(np.gradient(P, axis=0))
    s = unit(np.cross(d, out))
    A = np.linspace(-1, 1, sides)
    g = np.random.default_rng(seed)
    k = 1+g.uniform(-.24, .24, (n, sides))
    k[:, 0] = k[:, -1] = 1
    h = np.sqrt(np.maximum(0, 1-A**2))
    G = P[:, None]+s[:, None]*(w[:, None]*A*(1+.12*np.sin(np.arange(n)*2.3+seed))[:, None])[..., None]+out[:, None]*((thick[:, None]*h*k)-sink*(np.abs(A) > .99))[..., None]
    end = P[-1]+d[-1]*w[-1]*.9-out[-1]*sink*.3
    G = np.concatenate([(P[0]-d[0]*w[0]*.3-out[0]*sink)[None, None].repeat(sides, 1), G, end[None, None].repeat(sides, 1)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, sides//2], axis=0), axis=1))]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[1+n//2], axis=0), axis=1))]
    UV = np.stack(np.broadcast_arrays(run[None]/1.6+seed*.37, L[:, None]/1.6), -1)
    c = np.array([.55, .80, .97, 1., .97, .80, .55]) if sides == 7 else np.interp(np.abs(A), [0, .6, 1], [1., .92, .58])
    C = (c[None]*np.r_[.9, np.ones(n), .8][:, None])[..., None]*np.asarray(col)
    i = 1+n//2
    q = np.cross(G[i, 3]-G[i, 2], G[i+1, 2]-G[i, 2]) @ out[n//2]
    M.grid(mat, G, UV, np.clip(C, 0, 1), True, flip=bool(q < 0))


def heads(M, spots, mat=CRUST, seed=0, col=(1., .985, .96)):
    """Knobs of grown salt, like the heads of a cauliflower, half in what they grow on. spots: (point, the way out, radius)."""
    g = np.random.default_rng(seed)
    for p, o, r in spots:
        o = unit(np.asarray(o, float))
        x = unit(np.cross(o, (0, 0, 1.) if abs(o[2]) < .8 else (1., 0, 0)))
        y = np.cross(o, x)
        a = g.uniform(0, 6.28)
        A = np.linspace(0, math.tau, 7)
        rows = []
        for q, h in ((1.05, -.25), (1.0, .22), (.62, .62), (.02, .78)):
            j = 1+g.uniform(-.20, .20, 7)
            j[-1] = j[0]
            rows.append([np.asarray(p)+(x*math.cos(t+a)+y*math.sin(t+a))*r*q*k+o*r*h for t, k in zip(A, j)])
        G = np.array(rows)
        u = g.random(2)
        UV = np.array([[(u[0]+math.cos(t)*r*q/1.6, u[1]+math.sin(t)*r*q/1.6) for t in A] for q in (1.2, 1., .6, 0)])
        q = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ (G[1, 0]-np.asarray(p))
        M.grid(mat, G, UV, np.array([.6, .82, 1., 1.])[:, None, None]*np.ones((1, 7, 1))*np.asarray(col), True, flip=bool(q < 0))
