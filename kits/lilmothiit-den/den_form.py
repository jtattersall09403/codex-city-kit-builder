"""The dug forms of the Lilmothiit den: chambers, runs, niches, ledges. Metres; +z up; a turn is counter-clockwise from +x.

    c = Chamber((0, 0, 0), R=3.6, H=3.4, skin="earth", seed=3)
    r = Run([c.gate(a, "way"), (9, 2, .5), d.gate(b, "one")], "way", "one")        # a line from one chamber's gate to another's
    c.build(m); r.build(m)

THE SNAP RULE. Every opening is one horseshoe arch in one of the five widths of WIDTHS. A chamber is cut open by `gate`, a run ends in the same arch, so any
run fits any chamber, any other run, and any den mouth of its width. Chambers come in the sizes of ROUND; between them any line may be drawn. A skin (SKINS)
changes what the walls are made of and never where the pieces meet: earth, painted plaster, shell, mould, stone.
Every wall may be cut by any outline (`cut`), so sleeping-holes, shelves, windows and doors are one thing: an opening with a niche behind it or without.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import mapbox_earcut as earcut

TAU = math.tau
# name: (wide, high). "kit" is for children of the fox-folk: no grown player passes it. "one" is as narrow as the game's own walker can go
WIDTHS = dict(kit=(.62, .78), one=(1.12, 2.08), two=(1.5, 2.2), way=(2.0, 2.45), broad=(2.8, 2.9))
ROUND = dict(cell=(1.8, 2.45), den=(2.7, 2.85), hearth=(4.0, 3.6), hall=(6.0, 5.2))          # name: (radius, height)
THICK = .55                                                 # of earth between a chamber and what joins it


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def noise3(P, seed, wave=1.6, octaves=3):
    """Slow wander of points, about -1 to 1: the same at one place whichever piece asks, so two pieces meet."""
    P = np.asarray(P, float)
    g = np.random.default_rng(seed)
    out = np.zeros(P.shape[:-1])
    for o in range(octaves):
        for _ in range(4):
            d = g.normal(size=3)
            d /= np.linalg.norm(d)
            out += .55**o*np.sin(P @ d*TAU/wave*1.9**o*g.uniform(.75, 1.3)+g.uniform(0, TAU))
    return out/3.1


def arch(w, h, n=15):
    """The horseshoe: right foot to left foot, a little wider at the hip than at the ground, as a burrow is."""
    t = np.linspace(0, math.pi, n)
    c, s = np.cos(t), np.sin(t)
    x = w/2*np.sign(c)*np.abs(c)**.62*(.93+.16*np.abs(np.sin(2*t))*(np.abs(c) > .3)+.07*np.abs(s))
    z = h*np.abs(s)**.74
    return np.stack([x, z], -1)


def hole(w, h, n=14, flat=.5):
    """A sleeping-hole's mouth, wider than high, its sill nearly level. Counter-clockwise from its right."""
    t = np.linspace(0, TAU, n, endpoint=False)
    z = np.sin(t)
    return np.stack([w/2*np.sign(np.cos(t))*np.abs(np.cos(t))**.7, h/2+h/2*np.where(z < 0, -np.abs(z)**flat, np.abs(z)**.85)], -1)


def tiles(region, us, vs):
    """The region cut on a grid and into triangles: (n, 3, 2). Neighbouring cells cut one line at the same points, so nothing gapes."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    U0, V0 = np.meshgrid(us[:-1], vs[:-1])
    U1, V1 = np.meshgrid(us[1:], vs[1:])
    a = np.stack([U0, V0, U1, V1], -1).reshape(-1, 4)
    B = shapely.box(*a.T)
    shapely.prepare(region)
    full, touch = shapely.contains_properly(region, B), shapely.intersects(region, B)
    q = a[full]
    out = []
    if len(q):
        x0, y0, x1, y1 = q.T
        alt = (np.arange(len(q)) % 2).astype(bool)          # the diagonal turns about, so no grain runs through the cuts
        A, B_, C, D = (np.stack(p, -1) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
        out.append(np.where(alt[:, None, None], np.stack([A, B_, C], 1), np.stack([A, B_, D], 1)))
        out.append(np.where(alt[:, None, None], np.stack([A, C, D], 1), np.stack([B_, C, D], 1)))
    for g in shapely.intersection(B[touch & ~full], region):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type != "Polygon" or p.area < 1e-6:
                continue
            rings = [np.array(p.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in p.interiors]
            X = np.concatenate(rings)
            t = earcut.triangulate_float64(X, np.cumsum([len(r) for r in rings]).astype("uint32")).reshape(-1, 3)
            out.append(X[t])
    return np.concatenate(out) if out else np.zeros((0, 3, 2))


def skin(m, mat, T, f, uv, inward, colour=None, e=.02, planar=None):
    """Triangles T of a surface f(u, v) -> xyz, with its own smooth normals. inward(P) says which way it is seen from. planar(P) -> uv, or None, a triangle at a time."""
    u, v = T[..., 0], T[..., 1]
    P = f(u, v)
    n = np.cross(f(u+e, v)-f(u-e, v), f(u, v+e)-f(u, v-e))
    way = inward(P)
    flat = np.linalg.norm(n, axis=-1) < 1e-9
    n = np.where(flat[..., None], way, n)
    n = unit(n)
    n = np.where((np.sum(n*way, -1) < 0)[..., None], -n, n)
    g = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    turn = np.sum(g*n.mean(1), -1) < 0
    UV = uv(P, u, v)
    C = np.ones(P.shape) if colour is None else colour(P, n)
    for X in (P, UV, C, n):
        X[turn] = X[turn][:, ::-1]
    m.tris(mat, P, UV, C, n)


def loft(m, mat, A, B, tile, col=1., rows=1, away=None, u0=0., mid=None, inside=True):
    """A skin between two lines of the same number of points: a reveal, a collar. Seen from the side `away` points from (its middle, by default)."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    t = np.linspace(0, 1, rows+1)[:, None, None]
    G = A[None]*(1-t)+B[None]*t
    if mid is not None:
        G = mid(G, t)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
    deep = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=-1).mean(1))]
    UV = np.stack(np.broadcast_arrays((u0+deep[:, None])/tile, run[None]/tile), -1)
    c = np.asarray(col, float)
    C = np.broadcast_to(c if c.ndim > 1 else np.broadcast_to(c, 3), G.shape).copy()
    from_ = G.mean((0, 1)) if away is None else np.asarray(away, float)
    k = np.cross(G[0, 1:]-G[0, :-1], G[1, :-1]-G[0, :-1])
    s = np.sum(k*(from_-(G[0, 1:]+G[1, :-1])/2), -1).sum()
    m.grid(mat, G, UV, C, True, back=bool((s < 0) == inside))


class Look:
    """What a skin is made of. wall, floor: sheets. tile: metres a repeat. rough: how far the wall wanders. bands: the picture lies in level beds, so each course takes a whole number of repeats."""
    def __init__(self, wall, floor, tile=4., ftile=4., rough=.05, wave=1.7, bands=False, tint=(1, 1, 1), ftint=(1, 1, 1), soot=.45, foot=.55, back=None):
        self.wall, self.floor, self.tile, self.ftile, self.rough, self.wave, self.bands, self.tint, self.ftint, self.soot, self.foot = wall, floor, tile, ftile, rough, wave, bands, np.array(tint, float), np.array(ftint, float), soot, foot
        self.back = back or wall


SKINS = {}                                                  # filled by den_stock.py


class Chamber:
    """A round room dug from below: steep walls that close to a crown. gate() and cut() before build()."""
    def __init__(self, at, R=None, H=None, skin="earth", seed=0, size=None, open_=0., up=0., step=.5, steep=.52, floor=True, crown=True, name="", tint=1., outer=False):
        if size:
            R, H = ROUND[size]
        self.at, self.R, self.H, self.look, self.seed, self.step = np.asarray(at, float), float(R), float(H), SKINS[skin], seed, step
        self.outer = outer                                   # seen from outside: a dome of stone standing on the ground
        self.skin, self.open, self.up, self.floor, self.crown, self.name, self.tint = skin, open_, up, floor, crown, name, tint
        t = np.linspace(0, 1, 60)
        r, z = R*np.cos(t*math.pi/2)**steep*(1+.035*np.sin(math.pi*np.clip(t*2.2, 0, 1))), H*np.sin(t*math.pi/2)
        r[-1] = 0.
        if open_:                                           # a pit: the crown is open, and a throat goes on up to the ground
            k = np.argmax(r < open_)
            r, z = np.r_[r[:k], open_, open_*1.02, open_*1.12], np.r_[z[:k], np.interp(-open_, -r, z), z[k]+up*.6, z[k]+up]
        self.r_, self.z_ = r, z
        self.v_ = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
        self.cuts, self.gates, self.niches = [], [], []

    def rz(self, z):
        return float(np.interp(z, self.z_, self.r_))

    def turn_v(self):
        """How far up the wall its picture changes from running round to lying flat over the crown: the top of a course, so one hoop hides it."""
        k = max(4, round(self.v_[-1]/self.step))
        want = max(float(np.interp(-.55*self.R, -self.r_, self.v_)), self.v_[-1]*.5)
        return round(want/self.v_[-1]*k)/k*self.v_[-1]

    def f(self, u, v):
        """A point of the wall: u metres round at the foot, v metres up along it."""
        a, r, z = np.asarray(u)/self.R, np.interp(v, self.v_, self.r_), np.interp(v, self.v_, self.z_)
        z = np.where(np.asarray(v) < 0, v, z)
        d = np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], -1)
        P = self.at+d*r[..., None]+np.stack([0*z, 0*z, z], -1)
        k = self.look.rough*noise3(P, self.seed, self.look.wave)*np.clip(r/.6, 0, 1)
        return P+d*k[..., None]

    def dir(self, a):
        return np.array([math.cos(a), math.sin(a), 0.])

    def side(self, a):
        return np.array([-math.sin(a), math.cos(a), 0.])

    def lay(self, a, shape, z=0.):
        """An outline (x along the wall, height) as the wall's own u, v, so that what is drawn straight out from it fits."""
        x, h = np.asarray(shape, float).T
        h = h+z
        r = np.interp(h, self.z_, self.r_)
        return np.stack([self.R*(a+np.arcsin(np.clip(x/np.maximum(r, .05), -.98, .98))), np.interp(h, self.z_, self.v_)], -1)

    def slice(self, a, d):
        """Cuts the dome by an upright plane, d from its middle towards the turn a: what lies beyond is gone. Returns the cut's line, foot to foot, as (across, height)."""
        v = np.linspace(0, float(np.interp(-d, -self.r_, self.v_)), 24)
        r, z = np.interp(v, self.v_, self.r_), np.interp(v, self.v_, self.z_)
        h = np.arccos(np.clip(d/np.maximum(r, 1e-6), -1, 1))
        a = a % TAU
        self.cuts.append((Polygon(np.r_[np.stack([self.R*(a+h), v], -1), np.stack([self.R*(a-h), v], -1)[::-1], [[self.R*(a-h[0]), -.4], [self.R*(a+h[0]), -.4]]]).buffer(0), a, None))
        x = np.sqrt(np.maximum(r*r-d*d, 0))
        return np.r_[np.stack([-x, z], -1), np.stack([x, z], -1)[::-1][1:]]

    def cut(self, a, shape, z=0., foot=False):
        a = a % TAU
        q = self.lay(a, shape, z)
        ring = np.r_[q, [[q[-1, 0], -.4], [q[0, 0], -.4]]] if foot else q
        self.cuts.append((Polygon(ring).buffer(0), a, q))
        return q

    def gate(self, a, width="way", z=0., reach=None, h=None):
        """Opens the wall at the turn a for a run of that width, and says where the run begins and which way it goes: (point, direction)."""
        w, hh = WIDTHS[width] if isinstance(width, str) else width
        s = arch(w, h or hh)
        q = self.cut(a, s, z, foot=z < .05)
        far = (reach or self.R+THICK)
        self.gates.append((a, s, z, q, far, w))
        return (*(self.at+self.dir(a)*far+[0, 0, z]), a)

    def niche(self, a, z, w=.95, h=.66, deep=1.5, back=.8, tint=.8, shape=None, mat=None, solid=True):
        """A hole in the wall with its own floor, walls and back. Returns its floor's middle and the turn it looks out by."""
        s = hole(w, h) if shape is None else np.asarray(shape, float)
        q = self.cut(a, s, z)
        self.niches.append((a, z, s, q, deep, back, tint, mat, solid))
        r = self.rz(z+h/2)
        return self.at+self.dir(a)*(r+deep*.5)+[0, 0, z+.02], a

    def _seam(self):
        """A turn no cut crosses, where the wall's picture begins."""
        A = np.linspace(0, TAU, 73)[:-1]
        g = unary_union([c[0] for c in self.cuts]) if self.cuts else None
        if g is None:
            return 0.
        def far(a):
            return min(shapely.LineString([((a+k*TAU)*self.R, -1), ((a+k*TAU)*self.R, 99)]).distance(g) for k in (-1, 0, 1))
        return max(A, key=far)

    def colour(self, P, n):
        L = self.look
        h = P[..., 2]-self.at[2]
        c = np.interp(h/self.H, [0, .10, .45, .8, 1.15], [L.foot, .86, 1., .92, 1-L.soot])
        c = c*(1+.10*noise3(P, self.seed+5, 1.1, 2))
        return np.clip(c[..., None]*L.tint*self.tint, 0, 1)

    def uv(self, P, u, v):
        L = self.look
        r = np.interp(v, self.v_, self.r_)
        if L.bands:                                         # each course as many whole repeats as its own round takes
            rr = np.interp(np.floor(v.mean(1, keepdims=True)/self.step)*self.step+self.step/2, self.v_, self.r_)
            k = np.maximum(1, np.round(TAU*rr/L.tile))
            return np.stack([u/(TAU*self.R)*k, v/L.tile], -1)
        top = (np.repeat(v.mean(1, keepdims=True), 3, 1)[:, 0] > self.turn_v()) & (self.open == 0)      # whole courses, so the change is one level line
        k = max(1, round(TAU*self.R/L.tile))
        side = np.stack([u/(TAU*self.R)*k, v/L.tile], -1)
        return np.where(top[:, None, None], P[..., :2]/L.tile, side)

    def build(self, m, solid=True):
        s, L = self._seam()*self.R, self.look
        R2 = TAU*self.R
        n = max(12, round(R2/self.step))
        region = box(s, -.12, s+R2, self.v_[-1])
        if self.cuts:
            import shapely.affinity as af
            region = region.difference(unary_union([af.translate(c[0], k*R2) for c in self.cuts for k in (-1, 0, 1)]))
        vs = np.r_[-.12, np.linspace(0, self.v_[-1], max(4, round(self.v_[-1]/self.step))+1)]
        if L.bands:
            vs = np.r_[-.12, np.arange(0, self.v_[-1]-.2*self.step, self.step), self.v_[-1]]
        T = tiles(region, np.linspace(s, s+R2, n+1), vs)
        if len(T):
            core = self.at+[0, 0, self.H*.35]
            into = lambda P: unit(np.stack([core[0]-P[..., 0], core[1]-P[..., 1], .6*(core[2]-P[..., 2])], -1))
            skin(m, L.wall, T, self.f, self.uv, (lambda P: -into(P)) if self.outer else into, self.colour)
        for a, shape, z, q, far, w in self.gates:           # the thickness of the earth, from the wall as it is to the run's true arch
            A = self.f(q[:, 0], q[:, 1])
            B = self.at+self.dir(a)*far+self.side(a)*shape[:, :1]+np.array([0, 0, 1.])*(shape[:, 1:]+z)
            loft(m, L.back, A, B, L.tile, .82*L.tint*self.tint, 1, away=(A.mean(0)+B.mean(0))/2)
        for row in self.niches:
            self._niche(m, *row)
        if self.floor:
            self._floor(m)
        if solid:
            self._solid(m)
        return m

    def _niche(self, m, a, z, s, q, deep, back, tint, mat, solid):
        L = self.look
        mat = mat or L.back
        A = self.f(q[:, 0], q[:, 1])
        r = self.rz(z+np.ptp(s[:, 1])/2)
        c = np.array([0, (s[:, 1].min()+s[:, 1].max())/2])
        rows = []
        for t, k in ((.45, 1.03), (.86, .97), (1., back)):
            p = c+(s-c)*[k, k if t < 1 else back]
            if t < 1:
                p[:, 1] = np.maximum(p[:, 1], s[:, 1].min()+.01)
            rows.append(self.at+self.dir(a)*(r+deep*t)+self.side(a)*p[:, :1]+np.array([0, 0, 1.])*(p[:, 1:]+z))
        G = np.stack([A, *rows])
        G = np.concatenate([G, G[:, :1]], 1)
        o = np.array([1., .74, .52, .42])[:, None, None]*L.tint*self.tint*tint
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[1], axis=0), axis=1))]
        UV = np.stack(np.broadcast_arrays(np.array([0, .45, .86, 1.])[:, None]*deep/L.tile, run[None]/L.tile), -1)
        mid = G.mean((0, 1))
        k = np.cross(G[0, 1:]-G[0, :-1], G[1, :-1]-G[0, :-1])
        s_ = np.sum(k*(mid-(G[0, 1:]+G[1, :-1])/2), -1).sum()
        m.grid(mat, G, UV, np.broadcast_to(o, G.shape), True, back=bool(s_ < 0))
        E = rows[-1]
        nn = np.cross(E[4]-E[0], E[8]-E[0])
        m.poly(mat, E if nn @ self.dir(a) < 0 else E[::-1], None, np.clip(.40*L.tint*self.tint*tint, 0, 1))
        if solid:
            w = np.ptp(s[:, 0])
            m.solid(self.at+self.dir(a)*(r+deep/2)+[0, 0, z-.15], (deep, w, .3), a)

    def _floor(self, m):
        L = self.look
        n = max(12, round(TAU*self.R/.8))
        k = max(2, round(self.R/.8))
        rr = np.linspace(0, 1, k+1)
        A = np.linspace(0, TAU, n+1)
        edge = self.f(A*self.R, 0*A)
        rad = np.linalg.norm((edge-self.at)[:, :2], axis=1)+.14
        P = np.stack([self.at[0]+rr[:, None]*rad*np.cos(A), self.at[1]+rr[:, None]*rad*np.sin(A), np.full((k+1, n+1), self.at[2])], -1)
        P[..., 2] += .022*noise3(P, self.seed+9, 2.2, 2)*(rr[:, None] < .99)
        c = np.interp(rr, [0, .5, .85, 1.], [1., .97, .78, .5])[:, None]*(1+.08*noise3(P, self.seed+7, 1.3, 2))
        m.grid(L.floor, P, P[..., :2]/L.ftile, np.clip(c[..., None]*L.ftint*self.tint, 0, 1), True, back=True)
        self.floor_at = lambda x, y: self.at[2]

    def _solid(self, m):
        if self.floor:
            A = np.linspace(0, TAU, 13)[:-1]
            q = [(self.at[0]+(self.R+.1)*math.cos(a), self.at[1]+(self.R+.1)*math.sin(a)) for a in A]
            m.hull([(*p, self.at[2]-d) for p in q for d in (0., .4)])
        n = max(10, round(TAU*self.R/.9))
        for i in range(n):
            a = (i+.5)*TAU/n
            half = math.pi/n
            lo, hi = a-half, a+half
            for g in self.gates:
                if g[2] > .3:
                    continue
                d = math.remainder(a-g[0], TAU)
                h = math.asin(min(.95, (g[5]/2+.02)/self.R))
                if abs(d) < h+half:                         # trimmed where a way goes through
                    if d > 0:
                        lo = max(lo, g[0]+h+(a-d-g[0]))
                    else:
                        hi = min(hi, g[0]-h+(a-d-g[0]))
            if hi-lo < .02:
                continue
            c, w = (lo+hi)/2, 2*(self.R+.14)*math.tan((hi-lo)/2)
            low = [r for r in self.niches if abs(math.remainder(c-r[0], TAU)) < np.ptp(r[2][:, 0])/2/self.R+.05 and r[1] < 1.9]
            top = min([r[1] for r in low], default=2.6)
            m.solid(self.at+self.dir(c)*(self.R+.14)+[0, 0, top/2], (.28, w, top), c)


class Run:
    """A dug passage along any line. Its ends are arches of WIDTHS; between them it bends, climbs and narrows as the line says."""
    def __init__(self, line, a="way", b=None, skin="earth", seed=0, step=.55, smooth=True, floor=True, tint=1.):
        wa, wb = (WIDTHS[q] if isinstance(q, str) else q for q in (a, b or a))
        self.look, self.seed, self.tint, self.floor, self.skin = SKINS[skin], seed, tint, floor, skin
        P = [np.asarray(p[:3], float) for p in line]
        if len(line[0]) > 3:                                # straight out of a chamber before it bends
            P.insert(1, P[0]+np.array([math.cos(line[0][3]), math.sin(line[0][3]), 0])*min(.8, .3*np.linalg.norm(P[1]-P[0])))
        if len(line[-1]) > 3:
            P.insert(-1, P[-1]+np.array([math.cos(line[-1][3]), math.sin(line[-1][3]), 0])*min(.8, .3*np.linalg.norm(P[-2]-P[-1])))
        P = np.array(P)
        if smooth and len(P) > 2:
            Q = np.r_[2*P[:1]-P[1:2], P, 2*P[-1:]-P[-2:-1]]
            out = []
            for i in range(1, len(Q)-2):
                p0, p1, p2, p3 = Q[i-1:i+3]
                n = max(2, round(np.linalg.norm(p2-p1)/.12))
                t = np.linspace(0, 1, n, endpoint=False)[:, None]
                out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
            D = np.concatenate([*out, P[-1:]])
        else:
            D = P
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]
        self.length = s[-1]
        n = max(2, round(s[-1]/step))
        self.s = np.linspace(0, s[-1], n+1)
        self.P = np.stack([np.interp(self.s, s, D[:, i]) for i in range(3)], -1)
        T = np.gradient(self.P, axis=0)
        T[:, 2] = 0
        T = unit(T)
        if len(line[0]) > 3:
            T[0] = [math.cos(line[0][3]), math.sin(line[0][3]), 0]
        if len(line[-1]) > 3:
            T[-1] = [-math.cos(line[-1][3]), -math.sin(line[-1][3]), 0]
        self.T, self.S = T, np.stack([-T[:, 1], T[:, 0], 0*T[:, 0]], -1)
        t = np.linspace(0, 1, n+1)
        t = t*t*(3-2*t)
        self.w, self.h = wa[0]+(wb[0]-wa[0])*t, wa[1]+(wb[1]-wa[1])*t
        self.n, self.holes = n, []

    def hole(self, t, k, z=.95, high=.5, wide=.55, deep=.38):
        """A hollow in a passage's wall, cut before build: k 1 for the left of the way it runs, -1 for the right. Returns (the middle of its floor, the turn it looks out by, (wide, deep, high)) as Room.top takes it."""
        n = max(1, round(wide/(self.length/self.n)))
        i = int(np.clip(round(t*self.n-n/2), 1, self.n-1-n))
        G = self.ring(i)
        zz = G[:, 2]-self.P[i, 2]
        J = [j for j in range(len(zz)-1) if ((j < len(zz)//2) == (k < 0))]
        a = min(J, key=lambda j: abs(min(zz[j], zz[j+1])-z)+(0 if min(zz[j], zz[j+1]) > z-.35 else 9))
        J = [a]
        step = -1 if zz[a] > zz[a+1] else 1
        while abs(zz[J[-1]+(step > 0)]-min(zz[a], zz[a+1])) < high*.8 and 0 < J[-1]+step < len(zz)-1:
            J.append(J[-1]+step)
        j0, j1 = min(J), max(J)+1
        self.holes.append((i, i+n, j0, j1, deep))
        Q = [self.ring(q)[[j0, j1]] for q in (i, i+n)]
        lo = min((0, 1), key=lambda q: Q[0][q][2]+Q[1][q][2])
        foot = (Q[0][lo]+Q[1][lo])/2
        o = -self.S[i]*k
        top = (Q[0][1-lo]+Q[1][1-lo])/2
        w = float(np.linalg.norm(self.P[i+n]-self.P[i]))
        return foot-o*deep*.42+[0, 0, .10*(top[2]-foot[2])+.012], math.atan2(-o[1], -o[0]), (w*.62, deep*.7, (top[2]-foot[2])*.72)

    def _holed(self, m, G, UV, C):
        """The wall with its hollows: each a round mouth in the place of some of its faces, a floor, cheeks and a back."""
        N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
        mid = (self.P+[0, 0, 1.]*(self.h*.45)[:, None])[:, None]
        N = unit(np.where(np.sum(N*(mid-G), -1, keepdims=True) < 0, -N, N))
        keep = np.ones((G.shape[0]-1, G.shape[1]-1), bool)
        for a, b, c, d, _ in self.holes:
            keep[a:b, c:d] = False
        q = np.arange(G.shape[0]*G.shape[1]).reshape(G.shape[:2])
        T = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], -1)[keep], np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], -1)[keep]])
        P, NN = G.reshape(-1, 3)[T], N.reshape(-1, 3)[T]
        U, CC = UV.reshape(-1, 2)[T], C.reshape(-1, 3)[T]
        f = np.sum(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])*NN.mean(1), -1) < 0
        for X in (P, NN, U, CC):
            X[f] = X[f][:, ::-1]
        m.tris(self.look.wall, P, U, CC, NN)
        from den_room import CLAY
        for h, (a, b, c, d, deep) in enumerate(self.holes):
            e = np.r_[G[a:b, c], G[b, c:d], G[b:a:-1, d], G[a, d:c:-1]]
            e = np.r_[e, e[:1]]
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
            s = s/s[-1]
            K_ = np.unique(np.r_[s, np.linspace(0, 1, 21)])
            E = np.stack([np.interp(K_, s, e[:, i]) for i in range(3)], -1)      # every corner of the wall's own edge, and more between
            mid_ = E[:-1].mean(0)
            o = unit(self.P[(a+b)//2]+[0, 0, mid_[2]-self.P[(a+b)//2][2]]-mid_)
            side_ = unit(np.cross([0, 0, 1.], o))
            x, y = (E-mid_) @ side_, E[:, 2]-mid_[2]
            wx, wy = np.ptp(x)/2, np.ptp(y)/2
            ang = np.arctan2(y/wy, x/wx)
            R = lambda k: mid_+side_*(np.cos(ang)*wx*k)[:, None]+np.array([0, 0, 1.])*(np.where(np.sin(ang) < 0, np.sin(ang)*.93, np.sin(ang))*wy*k)[:, None]
            flat = (E-mid_) @ o
            rows = [E, R(.86)+o*(flat*.8+.015)[:, None], R(.80)-o*.03, R(.86)-o*deep*.45, R(.78)-o*deep*.86, R(.4)-o*deep, R(.02)-o*deep*1.02]
            H = np.array(rows)
            H[2:5] += noise3(H[2:5], self.seed+h, .5, 2)[..., None]*.03
            H[:, -1] = H[:, 0]
            uv = np.stack(np.broadcast_arrays(K_[None]*2*(wx+wy)*2/self.look.tile, np.array([0, .1, .16, .4, .7, 1., 1.2])[:, None]*max(wx, deep)/self.look.tile+.3*h), -1)
            t_ = np.cross(H[3, 5]-H[3, 4], H[4, 4]-H[3, 4]) @ (mid_-o*deep*.4-H[3, 4])
            m.grid(self.look.back, H, uv, np.array([.9, 1.02, .85, .62, .46, .36, .32])[:, None, None]*self.look.tint*np.ones(H.shape), True, back=bool(t_ < 0))
            L_ = R(.84)+o*(flat*.8+.012)[:, None]
            low = np.clip(-np.sin(ang), 0, 1)
            L_[-1] = L_[0]
            limb(m, L_, .040+.030*low+.006*np.sin(np.arange(len(L_))*2.1)*(np.arange(len(L_)) % (len(L_)-1) > 0), CLAY[self.look.back], "all", 6, .92+.2*low[:, None]*np.ones(3), tip=False, up=(0, 0, 1))

    def ring(self, i, grow=0., wander=True):
        a = arch(self.w[i]+2*grow, self.h[i]+grow)
        P = self.P[i]+self.S[i]*a[:, :1]*-1+np.array([0, 0, 1.])*a[:, 1:]
        if wander and 0 < i < self.n:
            out = unit(P-(self.P[i]+[0, 0, self.h[i]*.45]))
            P = P+out*(self.look.rough*noise3(P, self.seed, self.look.wave)*1.1+.03)[:, None]*np.clip(a[:, 1:]/.2, .3, 1)
        return P

    def build(self, m, solid=True):
        L = self.look
        G = np.stack([self.ring(i) for i in range(self.n+1)])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[self.n//2], axis=0), axis=1))]
        k = max(1, round(self.s[-1]/L.tile))*L.tile/self.s[-1] if self.s[-1] > 1.5*L.tile else 1.      # a short way takes a piece of the picture as it is
        # the wall's beds stay level: the picture's upright is height on the walls, and runs over the roof
        UV = np.stack(np.broadcast_arrays(self.s[:, None]*k/L.tile, run[None]/L.tile), -1)
        hz = (G[..., 2]-self.P[:, None, 2])/self.h[:, None]
        c = np.interp(hz, [0, .12, .5, 1.], [L.foot, .84, .98, .74])*(1+.10*noise3(G, self.seed+5, 1.1, 2))
        C = np.clip(c[..., None]*L.tint*self.tint, 0, 1)
        mid = self.P[self.n//2]+[0, 0, self.h[self.n//2]*.45]
        i = self.n//2
        q = np.cross(G[i, 1:]-G[i, :-1], G[min(i+1, self.n), :-1]-G[i, :-1]) if i < self.n else 0
        s = np.sum(q*(mid-(G[i, 1:]+G[i, :-1])/2), -1).sum()
        if self.holes:
            self._holed(m, G, UV, C)
        else:
            m.grid(L.wall, G, UV, C, True, back=bool(s < 0))
        if self.floor:
            X = np.linspace(-1, 1, 5)
            P0, P1 = self.P[0]-self.T[0]*(THICK+.35)-[0, 0, .015], self.P[-1]+self.T[-1]*(THICK+.35)-[0, 0, .015]
            PP, SS, WW = np.r_[P0[None], self.P, P1[None]], np.r_[self.S[:1], self.S, self.S[-1:]], np.r_[self.w[:1], self.w, self.w[-1:]]
            F = PP[:, None]+SS[:, None]*(X[None, :, None]*(WW/2+.10)[:, None, None])
            F[1:-1, :, 2] += .018*noise3(F[1:-1], self.seed+9, 1.7, 2)
            F[1:-1, :, 2] -= .03*(1-np.abs(X))**1.5       # trodden down the middle
            c = np.interp(np.abs(X), [0, .6, 1.], [1., .84, .5])[None]*(1+.07*noise3(F, self.seed+7, 1.2, 2))
            m.grid(L.floor, F, F[..., :2]/L.ftile, np.clip(c[..., None]*L.ftint*self.tint, 0, 1), True, back=bool(np.cross(F[1, 1]-F[1, 0], F[2, 0]-F[1, 0])[2] < 0))
        if solid:
            self._solid(m)
        return m

    def _solid(self, m):
        k = max(1, round(self.n/max(1, self.length/1.1)))
        I = [*range(0, self.n, k), self.n]
        for a, b in zip(I, I[1:]):
            p, q = self.P[a], self.P[b]
            wa, wb = self.w[a]/2, self.w[b]/2
            if a == 0:
                p = p-self.T[0]*THICK
            if b == self.n:
                q = q+self.T[-1]*THICK
            f = [p+self.S[a]*wa, p-self.S[a]*wa, q+self.S[b]*wb, q-self.S[b]*wb]
            m.hull([v-[0, 0, d] for v in f for d in (0., .4)])
            for s in (-1, 1):
                x, y = p+self.S[a]*s*(wa+.13), q+self.S[b]*s*(wb+.13)
                d = y-x
                c = (x+y)/2
                m.solid((c[0], c[1], c[2]+1.1), (float(np.hypot(*d[:2]))+.05, .26, 2.3+abs(d[2])), math.atan2(d[1], d[0]))

    def at(self, t):
        """(point, turn along it, half its width, its height) at t from 0 to 1."""
        i = t*self.n
        g = lambda A: np.array([np.interp(i, np.arange(self.n+1), A[:, k]) for k in range(A.shape[1])])
        p, d = g(self.P), g(self.T)
        return p, math.atan2(d[1], d[0]), float(np.interp(i, np.arange(self.n+1), self.w))/2, float(np.interp(i, np.arange(self.n+1), self.h))


def ledge(m, c, a0, a1, z0, z1, wide=1.9, deep=1.0, seed=0, kerb=None, step=.7):
    """A ramp left standing along a chamber's wall, from the turn a0 at height z0 to a1 at z1: a way with an earth belly under it. Solid, and walked."""
    L = c.look
    n = max(3, round(abs(a1-a0)*c.R/step))
    A, Z = np.linspace(a0, a1, n+1), np.linspace(z0, z1, n+1)
    sec = []
    for a, z in zip(A, Z):
        R = c.rz(min(max(z, 0), c.H*.9))+.12
        r = R-wide-.12
        d = c.dir(a)
        q = [(R, 0.), (R-.5*wide, -.015), (r+.18, .0), (r, -.05), (r-.02, -.30), (r+.35*wide, -.30-deep*.55), (R, -.34-deep)]
        w = noise3(np.array([c.at+d*x+[0, 0, z+h] for x, h in q]), seed+3, 1.5)*.05
        sec.append([c.at+d*(x+(k if i > 3 else 0))+[0, 0, max(z+h, -.1)] for i, ((x, h), k) in enumerate(zip(q, w))])
    G = np.array(sec)
    run = np.abs(A-a0)*c.R
    for i0, i1, mat, tile, tint in ((0, 4, L.floor, L.ftile, L.ftint), (3, 7, L.wall, L.tile, L.tint)):
        g = G[:, i0:i1]
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g[0], axis=0), axis=1))]
        UV = g[..., :2]/tile if i0 == 0 else np.stack(np.broadcast_arrays(run[:, None]/tile, w[None]/tile), -1)
        col = (np.array([.55, .95, .9, .7]) if i0 == 0 else np.array([.8, .8, .55, .34]))[None, :, None]*np.ones(g.shape)*tint
        k = np.cross(g[0, 1]-g[0, 0], g[1, 0]-g[0, 0])
        up = k[2] > 0 if i0 == 0 else k @ (c.at+[0, 0, g[0, 0, 2]]-g[0, 0]) > 0
        m.grid(mat, g, UV, np.clip(col, 0, 1), True, back=not up)
    for e, s in ((0, -1), (-1, 1)):                         # its two ends
        q = G[e]
        nn = np.cross(q[2]-q[0], q[6]-q[0])
        t = c.side(A[e])*s*(1 if a1 > a0 else -1)
        m.poly(L.wall, q if nn @ t > 0 else q[::-1], None, np.clip(.7*L.tint, 0, 1))
    for i in range(n):
        q = [G[j, k]-[0, 0, d] for j in (i, i+1) for k in (0, 3) for d in (0., .35)]
        m.hull(q)
    return G


def limb(m, path, r, stock, row, sides=6, col=1., tip=True, up=None):
    """A grown round thing along a path, its grain along it: a root, a carved tail, a bundle of reed. r: a number or one a point. craft.turned is for what is straight."""
    X = np.asarray(path, float)
    r = np.broadcast_to(np.asarray(r, float), len(X))
    T = unit(np.gradient(X, axis=0))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    A = np.linspace(0, TAU, sides+1)
    x = np.cross(T[0], [0, 0, 1.] if abs(T[0][2]) < .85 else [1., 0, 0]) if up is None else np.cross(T[0], up)
    G = []
    for p, t, q in zip(X, T, r):
        x = unit(x-t*(x @ t))
        y = np.cross(t, x)
        G.append(p+q*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y))
    G = np.array(G)
    half = sides//2
    h = np.r_[np.linspace(0, 1, half+1), np.linspace(1, 0, sides-half+1)[1:]]
    wide = min(.96, math.pi*max(r.max(), .01)/stock.tall(row))
    o = float(np.random.default_rng([int(abs(v)*97) % 65521 for v in X[0]]).random())
    UV = np.stack(np.broadcast_arrays((o+s/stock.metres)[:, None], stock.v(row, .02+(o*7 % 1)*(.96-wide)+wide*h)[None]), -1)
    c = np.asarray(col, float)
    c = c[:, None]*np.ones(3) if c.ndim == 1 and len(c) == len(X) != 3 else c      # one shade a point, or one colour a point
    C = np.broadcast_to(c[:, None] if c.ndim == 2 else c, G.shape)
    k = np.cross(G[1, 1]-G[1, 0], G[2 if len(G) > 2 else 0, 0]-G[1, 0])*(1 if len(G) > 2 else -1) @ (G[1, 0]-X[1])
    m.grid(stock.mat, G, UV, C, True, back=k < 0)
    if tip:
        for i, d in ((0, -1), (-1, 1)):
            if r[i] > .012:
                q = G[i, :-1]
                m.poly(stock.mat, q if np.cross(q[1]-q[0], q[2]-q[0]) @ T[i]*d > 0 else q[::-1], [(float(UV[i, 0, 0])+.02*math.cos(a), float(stock.v(row, .5+.2*math.sin(a)))) for a in A[:-1]], np.clip(np.asarray(C[i, 0])*.7, 0, 1))
    return G


def disc(m, mat, at, r0, r1, tile, n=24, col=1., lift=None, k=3):
    """Flat ground round a point, for what stands outside a wall."""
    A, rr = np.linspace(0, TAU, n+1), np.linspace(r0, r1, k+1)
    P = np.stack([at[0]+rr[:, None]*np.cos(A), at[1]+rr[:, None]*np.sin(A), np.full((k+1, n+1), float(at[2]))], -1)
    if lift is not None:
        P[..., 2] = lift(P[..., 0], P[..., 1])
    m.grid(mat, P, P[..., :2]/tile, np.broadcast_to(np.asarray(col, float), P.shape), True, back=True)
