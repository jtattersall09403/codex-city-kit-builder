"""Shaped earth: mud, clay, adobe, a mound. Parts are added to a body and openings are cut from it, and it is skinned once, so no joint shows.

    b = Clay(seed=3)
    b.add(drum((0, 0), 3.4, 0, 2.6))            # a wall of a house, joined to whatever it touches by a fillet k metres wide
    b.cut(door((0, -3.4), 0., 1.5, 2.3, 1.2))   # an opening with a rounded edge
    b.chart(Round((0, 0), 3.4))                 # how the sheet runs: round it, along a path, or (nothing said) from the nearest side
    b.band(Round((0, 0), 3.4), 1.5, .5, 'step', 'RcBand')
    b.mark(at, out, .6, .6, 'hands-red')        # a stain or a print of sheets/stains.py, a copy of the skin itself
    b.skin(m, 9000, 'RcRed')                    # so many triangles, into a lite.Mesh

A room is the same thing the other way about: Clay(air=True). Then `add` hollows out and `cut` puts clay back, and the faces look inward.
A kit names its own sheets once: `class Clay(clay.Clay): courses = {'MyBrick'}; stain = 'MyStains'`. Rock with beds and joints is `lite/hollow.py`.
Every shape is a function of points [n,3] that gives metres from its skin, below 0 inside; each says where it ends, so only that is worked out.
"""
import math

import numpy as np

BIG = 9.
CREASE = math.cos(math.radians(48))


def smin(a, b, k):
    """The lesser of two, with a fillet k wide where they meet."""
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k-np.abs(a-b), 0)/k
    return np.minimum(a, b)-h*h*k*.25


def smax(a, b, k): return -smin(-a, -b, k)


def _wave(seed):
    g = np.random.default_rng(seed); return g.normal(size=(5, 3)), g.uniform(0, math.tau, 5)


def waves(P, seed, size):
    """Slow hand-made unevenness, about -1 to 1, its swells `size` metres long."""
    D, a = _wave(seed); D = D/np.linalg.norm(D, axis=1)[:, None]*math.tau/size*np.array([.6, .8, 1., 1.25, 1.6])[:, None]
    out = np.zeros(len(P), 'f4'); w = 0.
    for i, (d, b) in enumerate(zip(D, a)): w = np.sin(P @ d.astype('f4')+b+1.3*w).astype('f4'); out += w
    return out/2.6


class Shape:
    """A distance and the box it lies in. hole: an opening, which no painted band crosses."""
    def __init__(self, f, lo, hi, hole=False): self.f, self.lo, self.hi, self.hole = f, np.asarray(lo, float), np.asarray(hi, float), hole
    def __call__(self, P): return self.f(P)


def blob(c, r, flat=None):
    """An egg: r its three half lengths. flat: cut level at that height."""
    c, r = np.asarray(c, 'f4'), np.broadcast_to(np.asarray(r, 'f4'), 3)
    def f(P):
        q = (P-c)/r; n = np.linalg.norm(q, axis=1); d = (n-1)*n/np.maximum(np.linalg.norm(q/r, axis=1), 1e-6); d = np.where(n < .3, -r.min()*.7, d)
        return d if flat is None else smax(d, flat-P[:, 2], .12)
    return Shape(f, c-r, c+r)


def outline(r, seed, uneven):
    """A round plan that nobody drew with a compass: radius by angle."""
    g = np.random.default_rng(seed); k = [(n, g.uniform(0, math.tau), g.uniform(.5, 1)/n) for n in (2, 3, 5)]
    return lambda a: r*(1+uneven*sum(w*np.sin(n*a+p) for n, p, w in k))


def drum(c, r, z0, z1, lean=1/12, foot=.25, seed=0, uneven=.05, soft=.3, plan=None):
    """An upright round body. lean: how far it draws in for each metre up; foot: how it swells at the ground; soft: the roundness of its top edge."""
    R = plan or outline(r, seed, uneven); c = np.asarray(c, 'f4'); top = r*1.12+foot+max(0, -lean)*(z1-z0)
    def f(P):
        x, y, z = P[:, 0]-c[0], P[:, 1]-c[1], P[:, 2]; h = z-z0
        d = np.hypot(x, y)-R(np.arctan2(y, x)).astype('f4')+lean*h-foot*np.exp(-np.maximum(h, 0)/.35)
        return smax(d, np.maximum(z-z1, z0-z), soft)
    return Shape(f, (c[0]-top, c[1]-top, z0), (c[0]+top, c[1]+top, z1))


def _line(path, P):
    """Nearest point of a line: (distance in plan, side, metres along, height of the line there)."""
    L = np.asarray(path, 'f4'); L = np.column_stack((L, np.zeros(len(L), 'f4'))) if L.shape[1] == 2 else L; run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]
    best = np.full(len(P), 1e9, 'f4'); side = np.zeros(len(P), 'f4'); s = np.zeros(len(P), 'f4'); z = np.zeros(len(P), 'f4')
    for i in range(len(L)-1):
        a, d = L[i], L[i+1]-L[i]; n = max(d[0]**2+d[1]**2, 1e-9); q = P[:, :2]-a[:2]; t = np.clip((q @ d[:2])/n, 0, 1); e = np.hypot(q[:, 0]-t*d[0], q[:, 1]-t*d[1]); k = e < best
        best = np.where(k, e, best); side = np.where(k, np.sign(d[0]*q[:, 1]-d[1]*q[:, 0]), side); s = np.where(k, run[i]+t*math.sqrt(n), s); z = np.where(k, a[2]+t*d[2], z)
    return best, side, s, z


def _box(path, w, z0, z1):
    L = np.asarray(path, float)[:, :2]; return (*(L.min(0)-w), z0), (*(L.max(0)+w), z1)


def wall(path, thick, z0, z1, lean=1/24, foot=.2, soft=.2, top=None):
    """A wall along a path of points in plan. top(s): its height at s metres along, where it steps down; else z1 all along."""
    def f(P):
        d, _, s, _ = _line(path, P); h = P[:, 2]-z0; t = z1 if top is None else top(s)
        return smax(d-thick/2+lean*h-foot*np.exp(-np.maximum(h, 0)/.4), np.maximum(P[:, 2]-t, z0-P[:, 2]), soft)
    return Shape(f, *_box(path, thick/2+foot, z0, z1))


def bank(path, w, z0, lip=.25, fall=.2):
    """A causeway or a ramp: a level top w wide along a path of points with their heights, its sides falling outward."""
    L = np.asarray(path, float)
    def f(P): d, _, _, z = _line(L, P); return smax((d-w/2-fall*(z-P[:, 2]))*.95, np.maximum(P[:, 2]-z, z0-P[:, 2]), lip)
    return Shape(f, *_box(L, w/2+fall*(L[:, 2].max()-z0)+.2, z0, L[:, 2].max()))


def tunnel(path, w, h, p=2.8, floor=True):
    """A way dug along a path of points with their heights: w wide, h high at its crown, its floor level across."""
    L = np.asarray(path, float)
    def f(P):
        d, _, _, z = _line(L, P); y = P[:, 2]-z; q = ((d/(w/2))**p+(np.abs(y-.4*h)/(.6*h))**p)**(1/p); e = (q-1)*min(w/2, h/2)
        return smax(e, -y, .08) if floor else e
    return Shape(f, *_box(L, w/2, L[:, 2].min()-.2*h*(not floor), L[:, 2].max()+h))


def door(at, yaw, w=1.5, h=2.3, deep=1.2, z=None, square=False, low=0., point=False):
    """A round-topped opening through a face that looks along -y when yaw is 0. low: how far it goes below its own foot. point: a pointed head, of two arcs."""
    c, s = math.cos(yaw), math.sin(yaw); x0, y0 = at[:2]; z0 = at[2] if len(at) > 2 else 0. if z is None else z
    def f(P):
        x, y = P[:, 0]-x0, P[:, 1]-y0; u, v, t = x*c+y*s, -x*s+y*c, P[:, 2]-z0
        if point: g = h-.95*w; e = np.where(t > g, np.hypot(np.abs(u)+.70*w, t-g)-1.20*w, np.abs(u)-w/2); return np.maximum(np.maximum(e, -t-low), np.abs(v)-deep/2)
        e = np.maximum(np.abs(u)-w/2, t-h) if square else np.where(t > h-w/2, np.hypot(u, t-h+w/2)-w/2, np.abs(u)-w/2)
        return np.maximum(np.maximum(e, -t-low), np.abs(v)-deep/2)
    r = math.hypot(w, deep)/2; return Shape(f, (x0-r, y0-r, z0-low), (x0+r, y0+r, z0+h), True)


def block(c, size, yaw=0., soft=.06):
    """A box with worn edges, centred on c."""
    co, si = math.cos(yaw), math.sin(yaw); c = np.asarray(c, 'f4'); b = np.asarray(size, 'f4')/2; r = math.hypot(b[0], b[1])
    def f(P):
        q = P-c; q = np.abs(np.column_stack((q[:, 0]*co+q[:, 1]*si, -q[:, 0]*si+q[:, 1]*co, q[:, 2])))-b; return smax(smax(q[:, 0], q[:, 1], soft*2), q[:, 2], soft*2)
    return Shape(f, c-[r, r, b[2]], c+[r, r, b[2]])


def limb(points, r, k=.06):
    """A rolled limb of clay along points: r its thickness at each."""
    P0 = np.asarray(points, 'f4'); r = np.broadcast_to(np.asarray(r, 'f4'), len(P0))
    def f(P):
        out = None
        for a, b, r0, r1 in zip(P0, P0[1:], r, r[1:]): d = b-a; t = np.clip(((P-a) @ d)/max(float(d @ d), 1e-9), 0, 1); e = np.linalg.norm(P-a-t[:, None]*d, axis=1)-(r0+(r1-r0)*t); out = e if out is None else smin(out, e, k)
        return out
    return Shape(f, P0.min(0)-r.max(), P0.max(0)+r.max())


def slab(z0, z1, lo, hi):
    """Everything between two heights: the ground, a floor."""
    return Shape(lambda P: np.maximum(P[:, 2]-z1, z0-P[:, 2]), (*lo, z0), (*hi, z1))


def ragged(shape, seed, size=.7, deep=.35):
    """The same shape with a broken skin: what is left where a piece has fallen."""
    return Shape(lambda P: shape(P)+deep*(np.abs(waves(P, seed, size))-.4)+.3*deep*waves(P, seed+1, size*.35), shape.lo-deep, shape.hi+deep)


# ---- how a sheet runs over a body
class Round:
    """Round an upright axis, with no seam: the sheet is stretched by a few parts in a hundred to come out even. dome: it runs on over the shoulder to near the crown."""
    def __init__(self, c, r, z0=-1e3, z1=1e3, reach=1., dome=False): self.c, self.r, self.z0, self.z1, self.reach, self.dome = np.asarray(c[:2], float), r, z0, z1, reach, dome
    def off(self, P):
        q = np.hypot(*(P[:, :2]-self.c).T); d = np.abs(q-self.r); return np.where((P[:, 2] > self.z0) & (P[:, 2] < self.z1), np.where((q > self.r*.42) & (q < self.r), 0, d) if self.dome else d, 1e3)-self.reach
    def away(self, P): v = P[:, :2]-self.c; return np.column_stack((v/np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None], np.zeros(len(P))))
    def uv(self, T, k):
        n = max(1, round(math.tau*self.r/k)); a = np.arctan2(T[..., 1]-self.c[1], T[..., 0]-self.c[0]); a = a[:, :1]+(a-a[:, :1]+math.pi) % math.tau-math.pi; q = np.hypot(T[..., 0]-self.c[0], T[..., 1]-self.c[1]); return np.stack((a/math.tau*n, (T[..., 2]+self.dome*.75*np.maximum(self.r-.10-q, 0)*np.clip((T[..., 2]-self.z0-.45*(self.z1-self.z0))/.6, 0, 1))/k), -1)


class Along:
    """Along a path of points. vault: half the width of a way, whose roof the sheet runs over to the crown."""
    def __init__(self, path, reach=1.5, z0=-1e3, z1=1e3, vault=0., spring=1., first=False):
        """spring: how high over the way its walls begin to bend in: below that the sheet hangs straight, however uneven the wall.
        first: it lays what it reaches, whatever wider chart lies about it (a house front in a street)."""
        self.first = first
        L = np.asarray(path, float)
        if len(L) > 2: from . import craft; L = craft.smooth_path(np.column_stack((L, np.zeros(len(L)))) if L.shape[1] == 2 else L, .45)
        self.path, self.reach, self.z0, self.z1, self.dome, self.spring = L, reach, z0, z1, vault, spring
    def off(self, P):
        L = np.asarray(self.path, float)[:, :2]; past = lambda a, b: (P[:, :2]-a) @ ((a-b)/max(np.hypot(*(a-b)), 1e-9)); end = np.maximum(past(L[0], L[1]), past(L[-1], L[-2])); return np.where((P[:, 2] > self.z0) & (P[:, 2] < self.z1) & (end < .05), _line(self.path, P.astype('f4'))[0], 1e3)-self.reach
    def away(self, P):
        L = np.asarray(self.path, float)[:, :2]; best = np.full(len(P), 1e9); out = np.zeros((len(P), 3))
        for a, b in zip(L, L[1:]): d = b-a; n = max(d @ d, 1e-9); t = np.clip(((P[:, :2]-a) @ d)/n, 0, 1); v = P[:, :2]-a-t[:, None]*d; e = np.hypot(*v.T); k = e < best; best = np.where(k, e, best); out[k, :2] = np.array([-d[1], d[0]])/math.sqrt(n)
        return out
    def uv(self, T, k): Q = T.reshape(-1, 3).astype('f4'); d, side, s, z = _line(self.path, Q); return np.stack(((1. if self.dome else np.where(side > 0, 1, -1))*s/k, (Q[:, 2]+(.75*np.maximum(self.dome-.12-d, 0)*np.clip((Q[:, 2]-z-self.spring)/.6, 0, 1) if self.dome else 0))/k), -1).reshape(*T.shape[:2], 2)


def cut(T, G, N, f):
    """Triangles cut where f(points, their ways out), true or false, changes: the line is found on each edge by halving, so whatever is painted ends in a clean edge.
    T, G, N: [n,3,3]. Returns the same three, and which triangles hold."""
    s = f(T.reshape(-1, 3), G.reshape(-1, 3)).reshape(-1, 3); m = s.any(1) & ~s.all(1); keep = [(T[~m], G[~m], N[~m], s[~m, 0])]
    if not m.any(): return keep[0]
    T, G, N, s = T[m], G[m], N[m], s[m]; lone = np.where(s.sum(1) == 1, s.argmax(1), (~s).argmax(1)); i = np.arange(len(T))[:, None]; o = (lone[:, None]+[0, 1, 2]) % 3; T, G, N = T[i, o], G[i, o], N[i, o]; yes = s[i[:, 0], lone]; ends = []
    for j in (1, 2):
        lo, hi = np.zeros(len(T)), np.ones(len(T))
        for _ in range(6): t = (lo+hi)/2; w = f(T[:, 0]+(T[:, j]-T[:, 0])*t[:, None], G[:, 0]+(G[:, j]-G[:, 0])*t[:, None]) == yes; lo, hi = np.where(w, t, lo), np.where(w, hi, t)
        ends.append(np.clip((lo+hi)/2, .02, .98)[:, None])
    def three(X): p, q = X[:, 0]+(X[:, 1]-X[:, 0])*ends[0], X[:, 0]+(X[:, 2]-X[:, 0])*ends[1]; return np.concatenate((np.stack((X[:, 0], p, q), 1), np.stack((p, X[:, 1], X[:, 2]), 1), np.stack((p, X[:, 2], q), 1)))
    keep.append((three(T), three(G), three(N), np.r_[yes, ~yes, ~yes])); return tuple(np.concatenate(v) for v in zip(*keep))


def neighbours(T):
    """Pairs of triangles that share an edge."""
    E = np.sort(np.concatenate((T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]])), 1); f = np.tile(np.arange(len(T)), 3); o = np.lexsort((E[:, 1], E[:, 0])); E, f = E[o], f[o]; s = (E[1:] == E[:-1]).all(1); return np.stack((f[:-1][s], f[1:][s]), 1)


def spread(X, pairs, w, times):
    """A value of each triangle shared with those about it, by their size."""
    from scipy.sparse import coo_matrix
    n = len(X); i, j = pairs.T; A = coo_matrix((np.r_[w[j], w[i]], (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); d = np.maximum(np.asarray(A.sum(1)).ravel()+w, 1e-9)
    for _ in range(times): X = (A @ X+X*w[:, None])/d[:, None]
    return X


class Clay:
    courses = frozenset()          # sheets laid in courses: never bent round a body
    stain = 'Stains'               # the sheet marks are cut from
    hollows, seams = 0., 1.        # how dark a corner of the body is (.62 for a room of clay), and how dark the edge where two sheets meet (.66): both cost nothing, and give a bare wall its depth
    ragged_edge = None             # (a cut-out sheet, how wide, {sheet: (v at the coat's own edge, v where it has crumbled away)}): the coats that lie over others, uppermost first, end in crumbled plaster and not in a line
    cells = None                   # {name: (u0, v0, u1, v1)} of it; none: those of sheets/stains.py
    hollows, seams = 0., 1.        # how dark a corner of the body is (.62 for a room of clay), and how dark the edge where two sheets meet (.66): both cost nothing, and give a bare wall its depth

    def __init__(self, seed=0, air=False, uneven=(.045, 1.7), hand=(.012, .42), rain=(0., .8)):
        """uneven, hand: how far and at what size the skin wanders: the builder's eye, and his palm. rain: how deep the rain has cut its runnels, and how far apart."""
        self.seed, self.air, self.waves, self.rain = seed, air, (uneven, hand), rain; self.ops, self.last, self.charts, self.bands, self.rules, self.holes, self.marks = [], [], [], [], [], [], []

    def add(self, *shapes, k=.25): self.ops += [(q, k, 1) for q in shapes]; return self
    def cut(self, *shapes, k=.10): self.ops += [(q, k, -1) for q in shapes]; return self
    def put(self, *shapes, k=.25): return (self.cut if self.air else self.add)(*shapes, k=k)       # clay, in a house or in a room
    def dig(self, *shapes, k=.10): self.holes += [q for q in shapes if q.hole]; return (self.add if self.air else self.cut)(*shapes, k=k)       # air, the same
    def flat(self, *shapes, k=.05, cut=False):
        """Added (or cut) last and left true: a floor, a stair's bed, a sill."""
        self.last += [(q, k, -1 if cut else 1) for q in shapes]; return self
    def chart(self, *c): self.charts += c; return self
    def rule(self, where, mat, tint=1., edge=None):
        """where(points, ways out): what wears another sheet, cut along its edge. The first rule that holds counts. tint: a colour or a function of points.
        edge: no longer needed."""
        self.rules.append((where, mat, tint)); return self
    def band(self, chart, z, high, row, mat, tint=1., where=None): self.bands.append((chart, z, high, row, mat, tint, where)); return self

    def mark(self, at, out, w, h, cell, turn=0., tint=1., mat=None, deep=.45):
        """A stain, a hand print, a patch of moss: a copy of the skin itself, a finger's breadth of nothing over it, so it bends with the wall. cell: a name in `cells`. mat: another sheet than `stain`.
        at: its middle, near the skin; out: the way that skin looks."""
        self.marks.append((np.asarray(at, float), np.asarray(out, float), w, h, cell, turn, tint, mat or self.stain, deep)); return self

    def field(self, P, pad=.7):
        P = np.asarray(P, 'f4'); d = np.full(len(P), BIG, 'f4')
        def run(ops, d):
            for q, k, way in ops:
                i = np.flatnonzero(((P > q.lo-pad-k) & (P < q.hi+pad+k)).all(1))
                if len(i): d[i] = smin(d[i], q(P[i]), k) if way > 0 else smax(d[i], -q(P[i]), k)
            return d
        d = run(self.ops, d); near = np.abs(d) < .6
        for n, (a, s) in enumerate(self.waves):
            if a: d[near] += a*waves(P[near], self.seed*7+n, s)
        if self.rain[0]: Q = P[near]*np.array([1, 1, .14], 'f4'); w = waves(Q, self.seed*7+5, self.rain[1]); d[near] += self.rain[0]*np.exp(-(w/.30)**2)
        return run(self.last, d)

    def solve(self, h=.12, lo=None, hi=None):
        """The skin as points and triangles, each point laid on it to a millimetre or two."""
        grow = [q for q, _, w in self.ops+self.last if w > 0]; lo = np.min([q.lo for q in grow], 0)-3*h if lo is None else np.asarray(lo, float); hi = np.max([q.hi for q in grow], 0)+3*h if hi is None else np.asarray(hi, float)
        n = np.ceil((hi-lo)/h).astype(int)+1; X = [lo[i]+h*np.arange(n[i]) for i in range(3)]; D = np.empty(n, 'f4')
        for a in range(0, n[0], 24): G = np.stack(np.meshgrid(X[0][a:a+24], X[1], X[2], indexing='ij'), -1).reshape(-1, 3); D[a:a+24] = self.field(G).reshape(-1, n[1], n[2])
        inside = D < 0; c = np.zeros(n-1, 'i1')
        for i in range(8): c += inside[i & 1:n[0]-1+(i & 1), i >> 1 & 1:n[1]-1+(i >> 1 & 1), i >> 2:n[2]-1+(i >> 2)]
        on = (c > 0) & (c < 8); cell = np.argwhere(on); ident = np.full(n-1, -1, 'i4'); ident[on] = np.arange(len(cell)); tot, cnt = np.zeros((len(cell), 3)), np.zeros(len(cell))
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for p in (0, 1):
                for q in (0, 1):
                    a = cell.copy(); a[:, o[0]] += p; a[:, o[1]] += q; b = a.copy(); b[:, ax] += 1; u, v = D[tuple(a.T)], D[tuple(b.T)]; k = (u < 0) != (v < 0); e = a.astype(float); e[k, ax] += (u[k]/(u[k]-v[k])); tot[k] += e[k]; cnt[k] += 1
        V = lo+h*tot/cnt[:, None]; T = []
        for ax in range(3):
            b, c_ = (ax+1) % 3, (ax+2) % 3; s0 = [slice(1, n[i]-1) for i in range(3)]; s0[ax] = slice(0, n[ax]-1); s1 = list(s0); s1[ax] = slice(1, n[ax]); A, B = inside[tuple(s0)], inside[tuple(s1)]
            for way in (0, 1):
                e = np.argwhere(A & ~B if way == 0 else ~A & B)+[int(i != ax) for i in range(3)]; q = []
                for p, r in ((-1, -1), (0, -1), (0, 0), (-1, 0)): w = e.copy(); w[:, b] += p; w[:, c_] += r; q.append(ident[tuple(w.T)])
                q = np.stack(q, 1); q = q if way == 0 else q[:, ::-1]; q = q[(q >= 0).all(1)]; T += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        T = np.concatenate(T)
        for _ in range(2): g, f = self.slope(V, h*.4); V = V-np.clip(f/np.maximum((g*g).sum(1), .25), -h*.5, h*.5)[:, None]*g
        return V, (T[:, ::-1] if self.air else T)

    def slope(self, V, e=.03):
        """The way out of the body at each point, not made one long, and how far off the skin it is."""
        g = np.stack([self.field(V+d)-self.field(V-d) for d in np.eye(3, dtype='f4')*e], 1)/(2*e); return g, self.field(V)

    def faces(self, tris, h=.12, lo=None, hi=None, keep=None, weight=None):
        """Corner points and normals [n,3,3], cut down to so many. keep(middles): what is made at all."""
        from . import cliff
        V, T = self.solve(h, lo, hi)
        if keep is not None: T = T[keep(V[T].mean(1))]
        V, T = cliff.simplify(V, T, tris); g, _ = self.slope(V); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); g = -g if self.air else g; P = V[T]
        n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 1e-9; T, P, n, a = T[ok], P[ok], n[ok], a[ok]; n /= a[:, None]; near = neighbours(T); self.way = spread(n, near, a, 10); self.way /= np.maximum(np.linalg.norm(self.way, axis=1, keepdims=True), 1e-9)
        # each corner is lit as the mean of the faces that meet there and turn less than CREASE from its own: a bend is round, an edge is an edge
        c = np.argsort(T.ravel(), kind='stable'); v = T.ravel()[c]; face = c//3; start = np.r_[0, np.flatnonzero(np.diff(v))+1, len(v)]; N = np.zeros((len(T)*3, 3)); size = np.diff(start)
        for m in np.unique(size):
            i = start[:-1][size == m][:, None]+np.arange(m); F = face[i]; q = n[F]; turn = np.einsum('aik,ajk->aij', q, q) > CREASE; N[c[i]] = np.einsum('aij,aj,ajk->aik', turn, a[F], q)
        N = N.reshape(-1, 3, 3); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        # the body itself says which way it looks: where that agrees with the faces about it, a lip or a dome of few triangles is lit as round as it was shaped
        G = g[T]; q = np.clip(((G*n[:, None]).sum(-1)-.62)/.2, 0, 1)[..., None]; N = N*(1-q)+G*q; return P, N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9), G

    def skin(self, m, tris, mat, tint=1., **k):
        """The body into a Mesh, in its sheets."""
        from .mesh import TILE
        P, N, G = self.faces(tris, **k); lay = self.lay(P); A = (P, G, N)
        L = np.repeat(lay[:, None], 3, 1).astype(float)[..., None]; out = []
        if self.marks and self.cells is None:
            from sheets.stains import cells
            self.cells = cells()
        for at, o, w, h, cell, turn, mtint, mmat, deep in self.marks:
            o = o/np.linalg.norm(o); u = np.array([-o[1], o[0], 0.]) if abs(o[2]) < .9 else np.array([1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(o, u); u, v = u*math.cos(turn)+v*math.sin(turn), v*math.cos(turn)-u*math.sin(turn); r = math.hypot(w, h)/2+deep
            i = np.flatnonzero(((P.max(1) > at-r) & (P.min(1) < at+r)).all(1))
            if not len(i): continue
            T, _, B, hold = cut(P[i], G[i], N[i], lambda C, n: (np.abs((C-at) @ u) < w/2) & (np.abs((C-at) @ v) < h/2) & (np.abs((C-at) @ o) < deep) & (n @ o > .30)); T, B = T[hold], B[hold]
            if not len(T): continue
            u0, v0, u1, v1 = self.cells[cell]; UV = np.stack((u0+(u1-u0)*np.clip(((T-at) @ u)/w+.5, 0, 1), v0+(v1-v0)*np.clip(((T-at) @ v)/h+.5, 0, 1)), -1); m.tris(mmat, T+B*.008, UV, mtint, B)
        def take(f):
            nonlocal A, L
            box = np.concatenate((A[2], L), -1); T, G_, B, hold = cut(A[0], A[1], box, f); A, L = (T[~hold], G_[~hold], B[~hold][..., :3]), B[~hold][..., 3:]; return T[hold], B[hold][..., :3], B[hold][:, 0, 3].astype(int)
        for chart, z, high, row, bmat, btint, where in self.bands:
            def f(C, n, chart=chart, where=where):
                ok = (chart.off(C) < 0) & (C[:, 2] > z) & (C[:, 2] < z+high) & (np.abs((n*chart.away(C)).sum(1)) > .5)
                for q in self.holes:
                    i = np.flatnonzero(ok & ((C > q.lo-.1) & (C < q.hi+.1)).all(1)); ok[i] &= q(C[i].astype('f4')) > .05 if len(i) else True
                return ok if where is None else ok & where(C, n)
            A, L = _levels(A, L, chart, z, high); T, N_, w = take(f)
            if len(T): uv = chart.uv(T, TILE.get(bmat, 1.)); v0, v1 = row; uv[..., 1] = v0+(v1-v0)*np.clip((T[..., 2]-z)/high, 0, 1); out.append((bmat, T, uv, btint, N_))
        for where, rmat, rtint in [*self.rules, (lambda C, n: np.ones(len(C), bool), mat, tint)]:
            T, N_, w = take(where)
            if len(T): out.append((rmat, T, self.uv(T, w, TILE.get(rmat, 1.), rmat in self.courses), rtint, N_))
        if self.seams == 1. and not self.hollows and not self.ragged_edge:
            for rmat, T, uv, rtint, N_ in out: m.tris(rmat, T, uv, _tint(rtint, T, N_), N_)
            return m
        dark = _seams([(q[0], q[1]) for q in out], self.seams)
        for (rmat, T, uv, rtint, N_), d in zip(out, dark):
            c = np.broadcast_to(np.asarray(_tint(rtint, T, N_), float), T.shape) if np.size(rtint) != 1 or callable(rtint) else np.full(T.shape, float(rtint)); m.tris(rmat, T, uv, c*((self.hollow(T, N_, self.hollows) if self.hollows else 1.)*d)[..., None], N_)
        if self.ragged_edge: _crumble(m, [(q[0], q[1], np.broadcast_to(np.asarray(_tint(q[3], q[1], q[4]), float), q[1].shape) if np.size(q[3]) != 1 or callable(q[3]) else np.full(q[1].shape, float(q[3]))) for q in out], *self.ragged_edge)
        return m

    def hollow(self, T, N, deep):
        """How open the skin lies at each corner: dark in a corner, under a lip and behind a shelf, a little pale on an edge that hands and rain have rubbed."""
        P, n = T.reshape(-1, 3), N.reshape(-1, 3); s = -1. if self.air else 1.; k = np.zeros(len(P))
        for d, w in ((.07, .35), (.20, .40), (.50, .25)): k += w*np.clip(1-s*self.field(P+n*d)/d, 0, 1.2)
        rub = np.clip(-s*self.field(P-n*.09)/.09, 0, 1); return np.clip(1-deep*k, .3, 1).reshape(T.shape[:2])*(1+.22*(1-rub)).reshape(T.shape[:2])

    def lay(self, P):
        """How the sheet is laid on each triangle, chosen by the way its whole neighbourhood looks and never by its own: 0 from above, 1 to 8 from a side,
        101 to 108 from a side and half above, 201 to 208 from a side and half below, 9 on by a chart. A slope laid from the side or from above is drawn out into streaks."""
        w = self.way; C = P.mean(1); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); out = _way(w); bad = np.abs((n*_look(out)).sum(1)) < .55; out[bad] = _way(n[bad])
        if self.charts:
            d = np.stack([c.off(C) for c in self.charts]); d = np.where((d < 0) & np.array([getattr(c, 'first', False) for c in self.charts])[:, None], d-9., d); near = d.argmin(0); hit = d.min(0) < 0
            for i, c in enumerate(self.charts):
                roof = (w[:, 2] < .3) if self.air else np.ones(len(C), bool); q = np.flatnonzero(hit & (near == i) & ((np.abs(w[:, 2]) <= .80) | (bool(c.dome) & roof))); v = np.abs((n[q]*c.away(C[q])).sum(1)); on = 1-n[q, 2]**2-v**2 < .36; mid = c.off(C[q])+c.reach+(c.r if hasattr(c, 'r') else 0.) < (c.r if hasattr(c, 'r') else c.dome or 0.)-.40; out[q[on & ((v > .66) | (bool(c.dome) & (np.abs(n[q, 2]) > .4) & mid))]] = 9+i          # never where the skin looks along the line: over the mouth of a way the sheet would open like a fan
                                            # a roof runs by the chart only inside its curve: over a door's head, at the wall, the sheet would be drawn into streaks
        return _together(P, n, out)

    def uv(self, T, lay, k, flat=False):
        lay = np.asarray(lay); out = np.zeros((*T.shape[:2], 2))
        if flat: n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); lay = np.where(np.abs(n[:, 2]) > .74, 0, 1+np.round(np.arctan2(n[:, 1], n[:, 0])/(math.pi/4)).astype(int) % 8)
        for q in np.unique(lay):
            i = lay == q
            if q == 0: out[i] = T[i][..., :2]/k
            elif q > 100: a = (q % 100-1)*math.pi/4; h = T[i][..., 0]*math.cos(a)+T[i][..., 1]*math.sin(a); out[i] = np.stack((T[i][..., 0]*-math.sin(a)+T[i][..., 1]*math.cos(a), (T[i][..., 2]+(h if q > 200 else -h))*math.sqrt(.5)), -1)/k
            elif q < 9: a = (q-1)*math.pi/4; out[i] = np.stack((T[i][..., 0]*-math.sin(a)+T[i][..., 1]*math.cos(a), T[i][..., 2]), -1)/k
            else: out[i] = self.charts[q-9].uv(T[i], k)
        return out


def _crumble(m, parts, sheet, wide, rows):
    """Along every edge where an upper coat meets a lower one, a strip of the upper runs out over the lower, cut ragged by its sheet. rows: where each lies in that sheet, the upper first; None for a coat that ends plainly, as a floor does in the dirt of its corner."""
    rank = {k: i for i, k in enumerate(rows)}; bare = [k for k, v in rows.items() if v is None]; size = [len(T) for _, T, _ in parts]
    if not size: return
    P = np.concatenate([T for _, T, _ in parts]); C = np.concatenate([c for *_, c in parts]); w = np.repeat([rank.get(k, 99) for k, _, _ in parts], size); own = np.repeat([k for k, _, _ in parts], size)
    ident = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True)[1].reshape(-1, 3); E = np.concatenate([ident[:, [i, (i+1) % 3]] for i in range(3)]); f, side = np.tile(np.arange(len(P)), 3), np.repeat(np.arange(3), len(P)); key = np.sort(E, 1); o = np.lexsort((key[:, 1], key[:, 0])); k0 = key[o]; same = np.flatnonzero((k0[1:] == k0[:-1]).all(1)); a, b = o[same], o[same+1]; up = w[f[a]] < w[f[b]]; a, b = np.where(up, a, b), np.where(up, b, a); hold = (own[f[a]] != own[f[b]]) & (w[f[a]] < 99) & (w[f[a]] != w[f[b]]) & ~np.isin(own[f[a]], bare) & ~np.isin(own[f[b]], bare) & (key[a, 0] != key[a, 1]); a, b = a[hold], b[hold]
    if not len(a): return
    fa, sa, fb = f[a], side[a], f[b]; p, q = P[fa, sa], P[fa, (sa+1) % 3]; n = np.cross(P[fb, 1]-P[fb, 0], P[fb, 2]-P[fb, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); e = q-p; long = np.linalg.norm(e, axis=1); e = e/np.maximum(long, 1e-9)[:, None]; d = np.cross(n, e); d *= np.sign((d*(P[fb].mean(1)-(p+q)/2)).sum(1))[:, None]; i, j = ident[fa, sa], ident[fa, (sa+1) % 3]; top = ident.max()+1; D, N, col, cnt = np.zeros((top, 3)), np.zeros((top, 3)), np.zeros((top, 3)), np.zeros(top)
    for v, c in ((i, C[fa, sa]), (j, C[fa, (sa+1) % 3])): np.add.at(D, v, d); np.add.at(N, v, n); np.add.at(col, v, c); np.add.at(cnt, v, 1)
    good = (np.linalg.norm(N, axis=1) > .35*cnt) & (np.linalg.norm(D, axis=1) > .35*cnt); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); col /= np.maximum(cnt, 1)[:, None]; good &= col.mean(1) > .30          # where a line doubles back, and in what is painted black, there is none
    run = np.full(top, np.nan); near = {}
    for r, (x, y) in enumerate(zip(i, j)): near.setdefault(x, []).append((y, r)); near.setdefault(y, []).append((x, r))
    at = np.zeros((top, 3)); at[i], at[j] = p, q; done = np.zeros(len(i), bool); line = []; mine = own[fa]
    for s in sorted(near, key=lambda v: len(near[v])):          # each line is walked from its end, so that the crumbling runs on; points a hand apart are enough for it
        while True:
            x, t, last, kind = s, 0., None, None
            while True:
                nxt = next(((y, r) for y, r in near[x] if not done[r] and (kind is None or mine[r] == kind)), None)
                if nxt is None: break
                y, r = nxt; done[r] = True; kind = mine[r]; last = (x, t) if last is None else last; t += long[r]; x = y
                if t-last[1] > wide*.7: line.append((*last, x, t, kind)); last = (x, t)
            if last is not None and last[0] != x: line.append((*last, x, t, kind))
            if kind is None: break
    if not line: return
    line = [r for r in line if good[r[0]] and good[r[2]] and D[r[0]] @ D[r[2]] > .35 and N[r[0]] @ N[r[2]] > .4]          # nor where a strip would twist on itself
    if not line: return
    from .mesh import TILE
    i, j = (np.array([r[k] for r in line]) for k in (0, 2)); u = np.array([(r[1], r[3]) for r in line]); v = np.array([rows[r[4]] for r in line]); k = TILE.get(sheet, 4.); lift = .006; A, B = at[i]+N[i]*lift-D[i]*wide*.3, at[j]+N[j]*lift-D[j]*wide*.3; A2, B2 = A+D[i]*wide*1.3, B+D[j]*wide*1.3; ca, cb = col[i], col[j]
    Q = np.stack((A, B, B2, A2), 1); U = np.stack((np.stack((u[:, 0]/k, v[:, 0]), -1), np.stack((u[:, 1]/k, v[:, 0]), -1), np.stack((u[:, 1]/k, v[:, 1]), -1), np.stack((u[:, 0]/k, v[:, 1]), -1)), 1); S = np.stack((ca, cb, cb, ca), 1)*.92; M = np.stack((N[i], N[j], N[j], N[i]), 1); c = [0, 1, 2, 0, 2, 3]; T, U, S, M = (x[:, c].reshape(-1, 2, 3, x.shape[-1]) for x in (Q, U, S, M))
    face = (np.cross(T[:, :, 1]-T[:, :, 0], T[:, :, 2]-T[:, :, 0])*M.mean(2)).sum(-1); whole = face[:, 0]*face[:, 1] > 0; back = face[whole, 0] < 0          # a strip whose two halves look opposite ways is folded, and is left out
    out = []
    for x in (T, U, S, M): x = x[whole].copy(); x[back] = x[back][:, :, ::-1]; out.append(x.reshape(-1, 3, x.shape[-1]))
    if len(out[0]): m.tris(sheet, *out)


def _seams(parts, dark):
    """Where two sheets meet, the corners of both are darkened: dirt lies along the broken edge of a coat of plaster, and no colour ends like cut paper."""
    if not parts: return []
    size = [len(T) for _, T in parts]; P = np.concatenate([T.reshape(-1, 3) for _, T in parts]); w = np.repeat([sorted({m for m, _ in parts}).index(m) for m, _ in parts], np.array(size)*3); _, i = np.unique(np.round(P, 3), axis=0, return_inverse=True); i = i.ravel(); lo, hi = np.full(i.max()+1, 999), np.full(i.max()+1, -1); np.minimum.at(lo, i, w); np.maximum.at(hi, i, w)
    out = np.where((lo != hi)[i], dark, 1.).reshape(-1, 3); return np.split(out, np.cumsum(size)[:-1])


def _together(P, n, q, times=4):
    """A face that is laid otherwise than two of the three beside it takes their lay, where that does not draw it out."""
    pairs = neighbours(np.unique(np.round(P, 4).reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(-1, 3)); i, j = np.concatenate((pairs, pairs[:, ::-1])).T; o = np.argsort(i, kind='stable'); i, j = i[o], j[o]; nth = np.arange(len(i))-np.searchsorted(i, i); k = nth < 3; i, j, nth = i[k], j[k], nth[k]; B = np.full((len(q), 3), -1); B[i, nth] = j
    for _ in range(times):
        N = np.where(B >= 0, q[B], -1-np.arange(3)); two = np.where((N[:, 0] == N[:, 1]) | (N[:, 0] == N[:, 2]), N[:, 0], np.where(N[:, 1] == N[:, 2], N[:, 1], -9)); m = (two >= 0) & (two != q); chart = (two > 8) & (two < 100); fits = np.abs((n*_look(np.where(chart | (two < 0), 0, two))).sum(1)) > .55; m &= np.where(chart, np.abs(n[:, 2]) < .72, fits); q = np.where(m, two, q)
        if not m.any(): break
    return q


def _way(n):
    """The nearest of the ways a sheet is laid from, for each way of looking: level, eight sides, and the eight halfway up and halfway down."""
    side = 1+np.round(np.arctan2(n[:, 1], n[:, 0])/(math.pi/4)).astype(int) % 8; z = n[:, 2]/np.maximum(np.linalg.norm(n, axis=1), 1e-9); return np.where(np.abs(z) > .90, 0, np.where(np.abs(z) > .45, np.where(z > 0, 100, 200)+side, side))


def _look(q):
    """The way each of them looks."""
    a = (q % 100-1)*math.pi/4; up = np.where(q > 200, -1., np.where(q > 100, 1., 0.)); D = np.column_stack((np.cos(a), np.sin(a), up))/np.sqrt(1+up**2)[:, None]; D[q == 0] = (0, 0, 1.); return D


def _sides(T, n, k):
    """From the nearest of eight sides."""
    a = np.round(np.arctan2(n[:, 1], n[:, 0])/(math.pi/4))*math.pi/4; t = np.column_stack((-np.sin(a), np.cos(a))); return np.stack(((T[..., :2]*t[:, None]).sum(-1)/k, T[..., 2]/k), -1)


def _levels(A, L, chart, z, high):
    """The faces about a painted band cut level at its two edges, however large they are."""
    for level in (z, z+high):
        near = (np.min([chart.off(A[0][:, i]) for i in range(3)], 0) < .3) & (A[0][..., 2].min(1) < level) & (A[0][..., 2].max(1) > level)
        if near.any(): T, G, B, _ = cut(A[0][near], A[1][near], np.concatenate((A[2][near], L[near]), -1), lambda C, n: C[:, 2] > level); A, L = tuple(np.concatenate((a[~near], b)) for a, b in zip(A, (T, G, B[..., :3]))), np.concatenate((L[~near], B[..., 3:]))
    return A, L


def _tint(t, P, N):
    if callable(t): t = np.asarray(t(P.reshape(-1, 3), N.reshape(-1, 3)), float)
    else: t = np.asarray(t, float)
    return (np.repeat(t[:, None], 3, 1) if t.ndim == 1 and len(t) == 3*len(P) and len(t) != 3 else t).reshape(P.shape) if t.ndim and t.size != 3 else t


def _seams(parts, dark):
    """Where two sheets meet, the corners of both are darkened: dirt lies along the broken edge of a coat of plaster, and no colour ends like cut paper."""
    if not parts: return []
    size = [len(T) for _, T in parts]; P = np.concatenate([T.reshape(-1, 3) for _, T in parts]); w = np.repeat([sorted({m for m, _ in parts}).index(m) for m, _ in parts], np.array(size)*3); _, i = np.unique(np.round(P, 3), axis=0, return_inverse=True); i = i.ravel(); lo, hi = np.full(i.max()+1, 999), np.full(i.max()+1, -1); np.minimum.at(lo, i, w); np.maximum.at(hi, i, w)
    out = np.where((lo != hi)[i], dark, 1.).reshape(-1, 3); return np.split(out, np.cumsum(size)[:-1])
