"""Rooms of clay: hollowed out by the same operator, their niches, shelves, beds, seats and hearths part of the wall they stand in.

    s = Room('PotterHouse', 21)
    home(s, 3.7, 3.3, door=-90)                                  # a round room, a dome over it, a way out at that angle (degrees)
    bed(s, 150); niche(s, 60, 1.1); kilns.hearth(s, (2.6, 2.), a)
    m = s.finish(14000)                                          # {name: Mesh} with its solids, cut from the very walls that are drawn

Angles are in degrees round the room's middle. A shape made for the outside (kilns.oven, yard.bench) works in here as it is.
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

import clay
import earth
from clay import Along, Round
from stock import BAND, BANDS, BRICK, CARVED, COIL, COAT, DARK, FIBRE, KIND, METAL, MUD, RED, SLIP, STRAW, TROD, WOOD, weather
from lite import collide, cover, craft, shade, ways, works
from lite.mesh import Mesh

DAY = 'RcDay'
INSIDE = weather.Climate(damp=.6, foot=.28, green=.05, runs=0., dust=.05, moss=0., bleach=0., depth=.75, soot=.75)
DEG = math.pi/180


class Room(earth.Site):
    """A hollow in the earth. floors: (outline or None, height); ways: lines with their heights and widths; reserves, lights, spots: rows for its record."""
    def __init__(self, name, seed=0, wall=RED, climate=INSIDE, uneven=(.05, 1.5), hand=(.021, .4)):
        super().__init__(name, seed, wall, climate, True, uneven, hand); self.hidden, self.late = [], []; self.age = {}; self.fit = Mesh(); self.reserves, self.lights, self.spots, self.levels, self.ways, self.chambers, self.waters, self.free, self.passes = [], [], [], set(), [], [], [], [], []

    def fire(self, kind, at, width=None, **k):
        r = super().fire(kind, at, width, **k)
        if kind == 'candle':          # a wick needs something to stand in: a pinched dish of clay, its oil dark
            from living import turned
            turned(self.fit, RED, [(.001, -.004), (.040, -.004), (.062, .012), (.066, .024), (.058, .025), (.046, .012), (.001, .008)], [.7, .75, .9, 1., .85, .3, .22], 14, r['at'], lump=.04, seed=len(self.fires))
        return r

    def hold(self, id, role, at, turn, size, z=0., built=True): self.reserves.append(dict(role=role, id=id, position=[*np.round(np.asarray(at, float)[:2], 3).tolist(), round(z, 3), round(turn, 4)], extent=[round(float(v), 3) for v in size], built=built)); return self

    def finish(self, tris, h=.09, solids=True, step=.8, reach=3.5, part=False, run=18., low=.52):
        [f() for f in self.late]; self.late = []          # what is pressed on the wall waits until the wall is as it will be
        m = self.b.skin(Mesh(), tris, self.wall, 1. if self.tint is None else self.tint, h=h, keep=(lambda C: ~np.any([f(C) for f in self.hidden], 0)) if self.hidden else None); self.shell = m
        if solids: self._solid(m, step)
        self.press(m)
        import living; living.drape(self, m)
        import age; age.wear(m, self.seed, self.depth, self.soot, **self.age)
        weather.apply(m, self.climate, KIND, foot=lambda x, y: self.depth(x, y), fires=self.soot, indoors=True); weather.apply(self.m, self.climate, KIND, foot=-9., fires=self.soot, indoors=True); m.add(self.m)
        if self.fit.count: weather.apply(self.fit, self.climate, KIND, foot=-9., fires=self.soot, indoors=True)          # what people brought in is a model of its own beside the shell
        P = {'all': m, **({'fit': self.fit} if self.fit.count else {})}; shade.place(P, [(k, (0, 0, 0), 0., 1.) for k in P], reach=reach, low=low, skip=(DAY, 'RcView')); return {**(earth.parted(self.name, m, run) if part else {self.name: m}), **({self.name+'Things': self.fit} if self.fit.count else {})}

    def depth(self, x, y):
        """The floor's height under a point: a chamber's, or a way's."""
        z, best = np.zeros(np.shape(x)), np.full(np.shape(x), 1e3)
        for c, r, f, _ in self.chambers: d = np.hypot(x-c[0], y-c[1])-r; z, best = np.where(d < best, f, z), np.minimum(d, best)
        P = np.column_stack((np.ravel(x), np.ravel(y), np.zeros(np.size(x)))).astype('f4')
        for L, w, _ in self.ways: d, _, _, f = clay._line(L, P); d = d.reshape(np.shape(x))-w/2; f = f.reshape(np.shape(x)); z, best = np.where(d < best, f, z), np.minimum(d, best)
        return z

    def _solid(self, m, step):
        """Upright solids along the walls as they are drawn, a course at a time, and the floors: what is a hole is a hole."""
        T = np.concatenate([r[0] for k, rows in m.parts.items() for r in rows if k != 'RcEdges']); q = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); T = T[np.abs(q[:, 2]) < .80*np.maximum(np.linalg.norm(q, axis=1), 1e-9)]          # walls alone: a floor or a crown that slopes through a course's middle would stand across its own way
        lo, hi = T[..., 2].min(), T[..., 2].max(); Z = sorted({round(v, 3) for v in self.levels if lo < v < hi} | {lo}); E = [Z[0]]
        for a, b in zip(Z, [*Z[1:], hi]): n = max(1, round((b-a)/step)); E += [a+(b-a)*(i+1)/n for i in range(n)]
        for a, b in zip(E, E[1:]):
            c = (a+b)/2; f = T[..., 2]-c; k = (f.max(1) > 0) & (f.min(1) < 0); t, g = T[k], f[k]; S = []
            for i in range(3): j = (i+1) % 3; x = g[:, i]*g[:, j] < 0; q = np.zeros((len(t), 2)); u = g[x, i]/(g[x, i]-g[x, j]); q[x] = t[x, i, :2]+(t[x, j, :2]-t[x, i, :2])*u[:, None]; S.append((x, q))
            segs = [];
            for r in range(len(t)):
                p = [q[r] for x, q in S if x[r]]
                if len(p) == 2 and math.dist(*p) > 1e-4: segs.append(np.round(p, 4))
            if not segs: continue
            for ln in shapely.get_parts(shapely.line_merge(shapely.multilinestrings([shapely.linestrings(q) for q in segs]))):
                q = np.array(ln.simplify(.17).coords)
                for p0, p1 in zip(q, q[1:]):
                    d = p1-p0; n = math.hypot(*d)
                    if n < .10: continue
                    o = np.array([-d[1], d[0]])/n; mid = (p0+p1)/2; probe = np.r_[mid+o*.2, c][None].astype('f4'); o = o if self.b.field(probe)[0] > 0 else -o; m.solid((*(mid+o*.15), c), (n+.10, .30, b-a), math.atan2(d[1], d[0]))
        for L, w, h in [*self.ways, *self.passes]: ways.clear(m, L, max(.8, min(w-.3, 1.2)), min(h-.06, 2.05), upright=.35)          # what the courses still hold of a way's own room
        low = []          # a hollow's floor ends where a way begins to fall from it: over the stair it would be a sill as high as a knee
        for L, w, _ in self.ways:
            for a, b in zip(L, L[1:]):
                n = max(1, math.ceil(math.dist(a[:2], b[:2])/.25)) if abs(a[2]-b[2]) > .05 else 1
                for i in range(n): p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; low.append((max(p[2], q[2]), LineString([p[:2], q[:2]]).buffer(w/2+.1, cap_style='flat') if math.dist(p[:2], q[:2]) > .01 else Polygon()))
        low += [(f, Polygon(q) if q is not None else shapely.Point(c).buffer(r, quad_segs=5)) for c, r, f, q in self.chambers]          # and where a deeper hollow opens beside it
        for c, r, z, poly in self.chambers: g = (Polygon(poly) if poly is not None else shapely.Point(c).buffer(r+.1, quad_segs=5))-shapely.union_all([q for h, q in low if h < z-.02]); collide.slab(m, g, lambda x, y, h=z: np.full(len(x), h))
        for L, w, _ in self.ways:
            for a, b in zip(L, L[1:]):
                d = b-a; n = math.hypot(d[0], d[1])
                if n < .05: continue
                u = np.array([d[0], d[1], 0])/n; v = np.array([-u[1], u[0], 0])*(w/2+.1); m.hull([p+o*v+e-[0, 0, t] for p, e in ((a, -u*.15), (b, u*.15)) for o in (-1, 1) for t in (0, .4)])


def _out(a): return np.array([math.cos(a), math.sin(a), 0.])


def chamber(s, c, r, z, high, dome=.55, floor=TROD, seed=0, uneven=.06, chart=True):
    """A round hollow with a domed roof: c its middle, r its radius, z its floor, high to its crown. dome: where the wall begins to bend in, as a share."""
    y = high*dome; s.b.dig(clay.blob((*c, z+y), (r, r*1.0, high-y)), clay.drum(c, r, z-.4, z+y+.02, -.02, .0, seed=seed, uneven=uneven, soft=.02), k=.35); level(s, clay.Shape(lambda P: np.maximum(np.maximum(P[:, 2]-z, z-1.-P[:, 2]), np.hypot(P[:, 0]-c[0], P[:, 1]-c[1])-r-.5), (c[0]-r-.5, c[1]-r-.5, z-1.), (c[0]+r+.5, c[1]+r+.5, z)), z, floor)
    if chart: s.b.chart(Round(c, r, z-.5, z+high+.3, .8, dome=True))
    s.chambers.append((tuple(c), r, z, None)); s.levels |= {z, z+.02}; return s


def level(s, shape, z, mat=TROD, tint=1.): s.b.flat(shape, cut=True, k=.0); s.b.rule(lambda C, n: (C[:, 2] < z+.05) & (C[:, 2] > z-.25) & (n[:, 2] > .1) & (shape(C.astype('f4')-np.array([0, 0, .1], 'f4')) < .1), mat, tint, clay.slab(z-1, z+.05, shape.lo[:2], shape.hi[:2]))


def gallery(s, line, w=1.7, h=2.2, p=2.8, mat=TROD, chart=True, steps=False):
    """A way dug along any line of points with their heights. steps: where it is steeper than a ramp, treads are cut in its floor."""
    L = np.asarray(line, float); s.b.dig(clay.tunnel(L, w, h, p), k=.25); s.ways.append((L, w, h)); s.b.rule(lambda C, n: (n[:, 2] > .75) & (clay._line(L, C.astype('f4'))[0] < w/2) & (np.abs(C[:, 2]-clay._line(L, C.astype('f4'))[3]) < .2), mat)
    if chart: s.b.chart(Along(L, w/2+.6, L[:, 2].min()-.5, L[:, 2].max()+h+.5, vault=w/2))
    if steps:
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; q = L if L[-1, 2] > L[0, 2] else L[::-1]; earth.steps(s.m, q, w*.86, mat, .95, s.g)
    s.levels |= {round(float(v), 2) for v in L[:, 2]}; return s


def apart(s, make, tris=2600, h=.05, seed=0, wall=None):
    """A thing of clay that stands in a room with a skin of its own, as fine as hands need: make(site) with the room's own calls."""
    b = earth.Site(s.name+'-part', seed or s.seed+7, wall or s.wall); make(b); m = b.b.skin(Mesh(), tris, b.wall, h=h); m.add(b.m); s.m.add(m); s.fires += b.fires; s.soot += b.soot; return s


def way_out(s, at, a, w=1.5, h=2.3, deep=.9, leaf='Leaf', slot=None, trim=SLIP, z=None):
    """The room's own door: its reveal through the thickness of the wall, its painted jamb, and its leaf. at: the middle of its foot on the wall's face, a the way out."""
    at = np.asarray(at, float); z = at[2] if len(at) > 2 else z or 0.; o = _out(a); at = np.r_[at[:2], z]; yaw = a-math.pi/2; s.b.put(clay.door(at-o*.02, yaw, w+.46, h+.24, .36, low=.3), k=.10); e = clay.door(at+o*.15, yaw, w+.58, h+.30, .95, low=.05); s.b.rule(lambda C, n: (e(C.astype('f4')) < 0) & ((n @ o < .5) | True) & (n[:, 2] < .8), trim, 1., e)
    s.b.dig(clay.door(at+o*(deep/2-.25), yaw, w, h, deep+.5), k=.07); level(s, clay.block(at+o*(deep/2-.2)-[0, 0, .5], (w+.6, deep+.9, 1.), yaw, .01), z); p = at+o*(deep-.10); v = np.array([-o[1], o[0], 0]); s.passes.append((np.array([at-o*1.1, at+o*(deep-.25)]), w, h)); s.m.quad(DARK, *[at+o*(deep+.05)+v*x+[0, 0, t] for x, t in ((w*.7, -.2), (-w*.7, -.2), (-w*.7, h+.2), (w*.7, h+.2))], None, .1)
    s.doors.append(dict(id=slot or f'{s.name.lower()}/door-{len(s.doors)+1}', key=leaf, at=p.round(3).tolist(), yaw=yaw+math.pi, inward=(at-o*.95).round(3).tolist(), face=a+math.pi, clear=[w, h])); s.m.solid((*(p+o*.2)[:2], z+h/2), (w+.4, .2, h), yaw); s.m.solid((*(at+o*deep/2)[:2], z-.2), (w+.2, deep+.6, .4), yaw); return s


def wall_at(s, a, z, c=(0, 0), r0=.5, far=12.):
    """Where the wall stands in a direction from a middle, at a height: read off the body as it is so far."""
    R = np.arange(r0, far, .04); P = np.column_stack((c[0]+R*math.cos(a), c[1]+R*math.sin(a), np.full(len(R), z))).astype('f4'); f = s.b.field(P); i = np.argmax(f > 0); return np.array([P[i, 0], P[i, 1], z], float)


def niche(s, a, z=1.05, w=.75, h=.72, deep=.42, c=(0, 0), id=None, trim=None, board=False, at=None):
    """A round-topped recess in the wall to keep things in, its sill level. board: a plank shelf half way up it."""
    a = a*DEG; p = wall_at(s, a, z+.2, c) if at is None else np.asarray(at, float); p = np.r_[p[:2], z]; o = _out(a); yaw = a-math.pi/2; s.b.dig(clay.door(p+o*(deep/2-.15), yaw, w, h, deep+.3), k=.07); sill = clay.block(p+o*(deep/2-.05)-[0, 0, .1], (w+.1, deep+.2, .2), yaw, .005); s.b.flat(sill, cut=True, k=0.); s.levels |= {round(z, 3), round(z+h, 3)}
    if trim: e = clay.door(p+o*.0, yaw, w+.22, h+.10, .9+2*deep, low=.10); s.b.rule(lambda C, n: (e(C.astype('f4')) < 0) & (np.abs(n[:, 2]) < .7), trim, 1., e)
    if trim: from houses import rim; rim(s.framed(-o), p-o*.035, a+math.pi, w+.06, h+.03, .05, SLIP if trim == SLIP else trim, seed=int(abs(a*9)) % 90, foot=True)
    s.m.solid((*(p+o*(deep/2-.02))[:2], z-.08), (w+.02, deep+.02, .16), yaw)
    if board: b = Mesh(); cover.boards(b, (-w/2-.03, .02), (1, 0), (0, 1), w+.06, deep-.06, 0, WOOD, wide=.2, thick=.035); s.m.add(b, p+[0, 0, h*.5], a-math.pi/2); import takes; g = np.random.default_rng(int(abs(a)*31)+int(z*7)); [takes.pot(s.m, p+np.r_[_out(a+math.pi/2)[:2], 0]*w*x+o*(deep*.5-.03)+[0, 0, h*.5+.004], r, r*q, False, int(g.integers(99))) for x, r, q in zip((-.27, 0, .27), g.uniform(.085, .115, 3), g.choice([1., 1.7, 2.4], 3)) if g.random() < .85]; s.m.solid((*(p+o*(deep/2))[:2], z+h*.5-.02), (w, deep-.05, .04), yaw)
    if id: s.hold(id, 'top', p+o*(deep/2-.06), a+math.pi/2, (w-.10, deep-.12, .02), z)
    return p


def bed(s, a, c=(0, 0), z=0., w=2.35, h=1.5, deep=.92, high=.0, id='bed', small=True, trim=SLIP, lamp=False):
    """A sleeping place hollowed out of the wall: a bed-place for a mat, a low kerb's height over the floor, a low arch over it, a niche by the head. lamp: one burns in that niche."""
    a = a*DEG; p = wall_at(s, a, z+high+.3, c); p = np.r_[p[:2], z]; o = _out(a); v = np.array([-o[1], o[0], 0]); yaw = a-math.pi/2; q = lambda P: _arch(P, p, yaw, w, high, h); s.b.dig(clay.Shape(lambda P: np.maximum(q(P), np.abs((P-(p+o*(deep/2-.35)).astype('f4')) @ o.astype('f4'))-(deep+.7)/2), p-[w, w, 0], p+[w, w, high+h], True), k=.10)
    ledge = high > .02 and clay.block(p+o*(deep/2-.09)+[0, 0, high/2-.2], (w+.3, deep+.35, high+.4), yaw, .06); (s.b.flat(ledge, cut=True, k=.03) if ledge else level(s, clay.block(p+o*(deep/2)-[0, 0, .5], (w+.3, deep+.6, 1.), yaw, .01), z)); s.levels |= {z+high}; s.m.solid((*(p+o*(deep/2-.09))[:2], z+high/2-(.01 if high < .02 else 0)), (w+.1, deep+.35, max(high, .02)), yaw)
    if trim: e = clay.Shape(lambda P: np.maximum(_arch(P, p, yaw, w+.26, high-.2, h+.33), np.abs((P-p.astype('f4')) @ o.astype('f4'))-.30), p-[w, w, .1], p+[w, w, high+h+.3]); s.b.rule(lambda C, n: (e(C.astype('f4')) < 0) & (C[:, 2] > z+high+.03) & (n[:, 2] < .6), trim, 1., e)
    if small: t = p+v*(w*.24)+o*(deep+.02)+[0, 0, high+.62]; s.b.dig(clay.door(t, yaw, .42, .42, .5), k=.05); s.b.flat(clay.block(t+o*.05-[0, 0, .1], (.5, .4, .2), yaw, .005), cut=True, k=0.); s.levels |= {round(z+high+.62, 3)}; lamp and s.fire('candle', t+o*.04+[0, 0, .01], id=f'{id}-lamp', light_at=[round(float(q), 3) for q in t-o*.30+[0, 0, .16]])
    s.hold(id, 'berth', p+o*(deep/2-.16), a+math.pi/2, (2.12, .98, 1.1), z+high); return p


def _arch(P, p, yaw, w, z, h):
    c, q = math.cos(yaw), math.sin(yaw); u, t = (P[:, 0]-p[0])*c+(P[:, 1]-p[1])*q, P[:, 2]-p[2]-z; return np.maximum(((np.abs(u)/(w/2))**2.5+(np.maximum(t, 0)/h)**2.5)**.4*min(w/2, h)-min(w/2, h), -t)


def bench(s, line, z=0., high=.44, deep=.46, id=None, seat=False, face=(0, 0)):
    """A built seat, or at .9 a counter, along a line; its top level."""
    L = np.asarray(line, float)[:, :2]; s.b.put(clay.wall(L, deep, z-.3, z+high, 0., .04, .10), k=.10); s.levels |= {round(z+high, 3)}
    for a, b in zip(L, L[1:]): d = b-a; n = np.hypot(*d); s.m.solid((*((a+b)/2), z+high/2), (n+.05, deep, high), math.atan2(d[1], d[0]))
    if id: a, b = L[0], L[-1]; d = b-a; s.hold(id, 'seat' if seat else 'top', L.mean(0), math.atan2(d[1], d[0])+(math.pi if face is not None and (lambda q: d[0]*q[1]-d[1]*q[0])(np.asarray(face, float)-(a+b)/2) < 0 else 0), (float(np.hypot(*d))-.05, deep-.08, high), z)


def smoke_hole(s, at, z, r=.42, up=.42, day=(.62, .74, .86), strength=1.):
    """The hole in the roof: smoke out, day in. The pale disc over it is what is seen of the sky. It is cut through a roof no thicker than an arm, and its lip is fat and broken, so that it is seen to be a hole from across the room."""
    Z_ = np.arange(z-1.6, z+.8, .02); f_ = s.b.field(np.column_stack((np.full(len(Z_), at[0]+r+.12), np.full(len(Z_), at[1]), Z_)).astype('f4')); top = float(Z_[int(np.argmax(f_ > 0))]) if (f_ > 0).any() else z-.1
    s.b.put(clay.Shape(lambda P: np.hypot(np.hypot(P[:, 0]-at[0], P[:, 1]-at[1])-r-.13-.03*np.sin(np.arctan2(P[:, 1]-at[1], P[:, 0]-at[0])*3+z), (P[:, 2]-top-.02)*1.15)-.12-.035*np.sin(np.arctan2(P[:, 1]-at[1], P[:, 0]-at[0])*7+at[0]*5), (at[0]-r-.4, at[1]-r-.4, top-.3), (at[0]+r+.4, at[1]+r+.4, top+.3)), k=.10); z = max(z, top+.05)
    s.b.dig(clay.Shape(lambda P: np.maximum(np.hypot(P[:, 0]-at[0], P[:, 1]-at[1])-r+.10*np.clip((P[:, 2]-z)/up, 0, 1), np.abs(P[:, 2]-z-up/2+.2)-up/2-.2), (at[0]-r, at[1]-r, z-.4), (at[0]+r, at[1]+r, z+up)), k=.18); A = np.linspace(0, math.tau, 15)[:-1]; s.m.poly(DAY, [(at[0]+r*math.cos(t), at[1]+r*math.sin(t), z+up-.06) for t in A[::-1]], [(.5+.4*math.cos(t), .5+.4*math.sin(t)) for t in A[::-1]], 1.)
    s.lights.append(dict(kind='daylight', id=f'day-{len(s.lights)}', at=[round(float(at[0]), 3), round(float(at[1]), 3), round(z-.35, 3)], radius=5.2, strength=strength, colour=list(day), shadow=False, fixture='the hole in the roof')); s.soot.append((*at, z-.9, .8))


def window(s, a, z=1.65, r=.30, c=(0, 0), day=(.70, .78, .84), strength=.6):
    """The inside of a round window: its splayed reveal and its slats, the day behind them."""
    a = a*DEG; p = wall_at(s, a, z, c); o = _out(a); v = np.array([-o[1], o[0], 0])
    def f(P): q = P-p.astype('f4'); t = q @ o.astype('f4'); return np.maximum(np.hypot(q @ v.astype('f4'), q[:, 2])-r-.16*np.clip(.45-t, 0, .6), np.abs(t-.15)-.42)
    s.b.dig(clay.Shape(f, p-.9, p+.9, True), k=.06); A = np.linspace(0, math.tau, 13)[:-1]; b = p+o*.50; s.m.poly('RcGlass', [b+(-v*math.cos(t)+np.array([0, 0, math.sin(t)]))*(r+.06) for t in A], [(.5+.42*math.cos(t), .5+.42*math.sin(t)) for t in A], 1.)
    for x in (-.4, 0, .4): works.pole(s.m, b-o*.07+v*x*r-[0, 0, r], b-o*.07+v*x*r+[0, 0, r], .02, WOOD, sides=5, caps=(False, False))
    s.lights.append(dict(kind='daylight', id=f'day-{len(s.lights)}', at=(p-o*.4).round(3).tolist(), radius=3.4, strength=strength, colour=list(day), shadow=False, fixture='the round window')); return p


def tall_window(s, a, z=.85, w=.86, h=1.15, c=(0, 0), day=(.86, .82, .72), strength=.8, deep=.62):
    """The inside of a round-topped window: a deep sill to set a jar on, splayed sides, a reed blind half down, the day behind it. Its place outside is houses.window(tall=)."""
    a = a*DEG; p = wall_at(s, a, z+.4, c); p = np.r_[p[:2], z]; o = _out(a); v = np.array([-o[1], o[0], 0]); yaw = a-math.pi/2; co, si = math.cos(yaw), math.sin(yaw)
    def f(P): q = P-p.astype('f4'); t = q @ o.astype('f4'); u = np.abs(q @ v.astype('f4')); g = .20*np.clip(.5-t, 0, .7); W = w/2+g; top = q[:, 2]-(h+g*.7); return np.maximum(np.maximum(np.where(top > -W, np.hypot(u, top+W)-W, u-W), -q[:, 2]), np.abs(t-deep/2+.2)-deep/2-.2)
    s.b.dig(clay.Shape(f, p-1.1, p+1.5, True), k=.09); s.b.flat(clay.block(p+o*(deep/2-.02)-[0, 0, .1], (w+.4, deep+.1, .2), yaw, .01), cut=True, k=.02); s.levels |= {round(z, 3), round(z+h, 3)}; b = p+o*(deep-.03); g_ = (a*.37) % .5; s.m.quad('RcView', *[b-v*x*(w/2+.10)+[0, 0, y] for x, y in ((-1, -.06), (1, -.06), (1, h+.08), (-1, h+.08))], [(g_, .02), (g_+.5, .02), (g_+.5, .98), (g_, .98)], 1.)          # the day beyond it, a picture of the lake
    cover.reed_wall(s.m, tuple((b-o*.09-v*w*.5)[:2]), tuple((b-o*.09+v*w*.5)[:2]), z+h*.42, h*.56, FIBRE, ragged=.02, seed=int(abs(a*9))); works.pole(s.m, b-o*.10-v*w*.52+[0, 0, h*.42], b-o*.10+v*w*.52+[0, 0, h*.42], .024, WOOD, sides=6, seed=5); del co, si
    s.lights.append(dict(kind='daylight', id=f'day-{len(s.lights)}', at=(p-o*.45+[0, 0, h*.5]).round(3).tolist(), radius=4.2, strength=strength, colour=list(day), shadow=False, fixture='the window')); return p


def thatch_inside(s, c, r, z, high, hole=.36, seed=0, rafters=14):
    """The underside of a round reed roof in place of a dome: rafters to a ring at the top, ring poles roped to them, reed over all, black with smoke near the hole. r: the wall's head."""
    top = z+high; f = lambda a, t, d=0.: np.array([c[0]+(r*(1-t)+hole*t)*math.cos(a), c[1]+(r*(1-t)+hole*t)*math.sin(a), z+high*max(t, 0.)**.92+high*min(t, 0.)-d]); s.b.dig(clay.Shape(lambda P: np.maximum(np.hypot(P[:, 0]-c[0], P[:, 1]-c[1])-(r+.35-(r-hole)*np.clip((P[:, 2]-z)/high, 0, 1)), np.maximum(z-.25-P[:, 2], P[:, 2]-top-.6)), (c[0]-r-.4, c[1]-r-.4, z-.25), (c[0]+r+.4, c[1]+r+.4, top+.6)), k=.03); s.hidden.append(lambda C: C[:, 2] > z+.10)
    g = np.random.default_rng(seed); t_ = Mesh(); cuts = [0., .20, .42, .63, .82, 1.]; cover.thatch(t_, lambda u, t: f(math.tau*u, 1.06*t-.03, -.02), FIBRE, seed=seed, under=lambda m, q, n: cover.soffit(m, q, n, STRAW, cuts, seed=seed, step=.17, sheaf=.42, loose=.9), out=lambda u, t: (.6*math.cos(math.tau*u), .6*math.sin(math.tau*u), 1.))
    for k, rows in t_.parts.items():          # only what is seen from below
        for P, U, C, N in rows: C_ = P.mean(1); i = np.ones(len(P), bool); i.any() and s.m._put(k, P[i], U[i], C[i]*np.clip(1.15-.55*(C_[i, 2]-z)/high, .4, 1.15)[:, None, None], N[i])
    A_ = np.linspace(0, math.tau, 19); K_ = np.linspace(-.04, 1.04, 5); G_ = np.array([[f(a, t, -.075) for a in A_] for t in K_]); s.m.grid(TROD, G_, G_[..., :2]/4, np.array([.34, .28, .20]), True, flip=np.cross(G_[0, 1]-G_[0, 0], G_[1, 0]-G_[0, 0])[2] > 0)          # old, sooted reed behind it: no gap between two sheaves shows the dark
    B = [math.tau*(i+g.uniform(-.10, .10))/rafters for i in range(rafters)]
    for i, a in enumerate(B): works.pole(s.m, f(a, -.03, .12), f(a, .99, .10), .058, WOOD, sides=6, seed=seed+i, taper=.7, col=.62)
    for j, t in enumerate((.20, .42, .63, .82)):
        for i, (a, b) in enumerate(zip(B, [*B[1:], B[0]+math.tau])): works.pole(s.m, f(a-.02, t, .20-.03*j), f(b+.02, t, .20-.03*j), .034, WOOD, sides=5, seed=i+j*31, taper=1., col=.66, caps=(False, False)); craft.bind(s.m, f(a, t, .16-.02*j), f(a, t+.05)-f(a, t), .082, 3, FIBRE, .015)
    for d, q in ((.10, .05), (.17, .04)): K = [f(a, 1., d) for a in np.linspace(0, math.tau, 15)]; [works.pole(s.m, a, b, q, WOOD, sides=6, seed=i, taper=1., col=.5, caps=(False, False)) for i, (a, b) in enumerate(zip(K, K[1:]))]
    head = [(c[0]+(r+.06)*math.cos(a), c[1]+(r+.06)*math.sin(a), z-.02) for a in np.linspace(0, math.tau, 19)]; [works.pole(s.m, a, b, .075, WOOD, sides=6, seed=i+60, taper=1., col=.6, caps=(False, False)) for i, (a, b) in enumerate(zip(head, head[1:]))]
    d = np.linspace(0, math.tau, 15)[:-1]; s.m.poly('RcDay', [(c[0]+(hole+.06)*math.cos(t), c[1]+(hole+.06)*math.sin(t), top+.10) for t in d[::-1]], [(.5+.4*math.cos(t), .5+.4*math.sin(t)) for t in d[::-1]], 1.); s.lights.append(dict(kind='daylight', id=f'day-{len(s.lights)}', at=[round(c[0], 3), round(c[1], 3), round(top-.7, 3)], radius=6., strength=1.1, colour=[.70, .76, .80], shadow=False, fixture='the hole in the roof')); return f


def shells(s, line, z0, z1, out, n=14, seed=0, off=.0):
    """Shells and river pebbles pressed into the wet clay of a counter's front. line: its middle in plan, out: which way its front looks, off: from the middle to the front."""
    from stock import moved
    g = np.random.default_rng(seed); L = np.asarray(line, float)[:, :2]; run = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    for i in range(n):
        q = g.uniform(.12, run[-1]-.12); p = np.array([np.interp(q, run, L[:, j]) for j in (0, 1)]); e = np.array([np.interp(min(q+.1, run[-1]), run, L[:, j])-np.interp(max(q-.1, 0), run, L[:, j]) for j in (0, 1)]); e /= np.hypot(*e); o = np.array([-e[1], e[0]]); o = o if o @ np.asarray(out, float)[:2] > 0 else -o; z = g.uniform(z0, z1); f = np.r_[p+o*(off-.06), z][None].astype('f4'); t = 0
        while s.b.field(f+np.r_[o, 0].astype('f4')*t)[0] > 0 and t < .25: t += .01
        r = g.uniform(.030, .058); m = Mesh(); A_ = np.linspace(-2.2, 2.2, 11); R_ = np.linspace(0, 1, 4); G_ = np.array([[(r*q_*math.sin(t_)*(1+.05*(k_ % 2)), r*q_*math.cos(t_)-r*.35, r*(.10+.52*(1-q_**2)**.7*(1+.5*(q_ < .4)))+r*.045*q_*(-1)**k_) for k_, t_ in enumerate(A_)] for q_ in R_]); m.grid(SLIP, G_, G_[:, :, :2]*2, (np.array([.92, 1.05, 1.08, .62])[:, None]*(1+.16*np.where(np.arange(11) % 2, -1, 1))*g.uniform(.85, 1.15))[..., None]*np.array([1.08, 1.04, 1.02]), True); a = math.atan2(o[1], o[0]); R = np.stack((np.r_[-o[1], o[0], 0]*1.0, [0, 0, 1.], np.r_[o, 0]), 1); c, d = math.cos(i*1.3), math.sin(i*1.3); s.m.add(moved(m, R @ np.array([[c*1.35, -d, 0], [d*1.35, c, 0], [0, 0, 1]])), f[0]+np.r_[o, 0]*(t+.010)); del a


def ribs(s, line, w, h, every=1.2, r=.035, seed=0):
    """Bent reed ribs that show through a mud vault, tied to it from end to end. line: the middle of the room's floor, w and h: how wide and high the vault is there."""
    L = np.asarray(line, float); run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; g = np.random.default_rng(seed)
    for q in np.arange(every*.5, run[-1], every):
        p = np.array([np.interp(q, run, L[:, j]) for j in range(3)]); e = np.array([np.interp(min(q+.1, run[-1]), run, L[:, j])-np.interp(max(q-.1, 0), run, L[:, j]) for j in (0, 1)]); e /= max(np.hypot(*e), 1e-9); v = np.array([-e[1], e[0], 0]); K = []
        for t in np.linspace(.12, math.pi-.12, 13):
            d = v*math.cos(t)+np.array([0, 0, math.sin(t)]); b = p+[0, 0, h*.35]; R = np.arange(.4, max(w, h)*1.3, .03); f = s.b.field((b+R[:, None]*d).astype('f4')); i = np.argmax(f > 0); K.append((b, d, R[i] if f[i] > 0 else np.nan))
        X = np.array([e[2] for e in K]); Y = np.r_[X[:1], X, X[-1:]]; low = np.nanmin(np.where(np.isnan(np.stack((Y[:-2], Y[1:-1], Y[2:]))), 99., np.stack((Y[:-2], Y[1:-1], Y[2:]))), 0); X = np.where(np.isnan(X) | (low < X-.55), np.nan, .5*X+.5*low); K = [None if np.isnan(x) else b+d*(x-r*1.5) for (b, d, _), x in zip(K, X)]          # it bends as a pole bends: over the hollows of the mud, not into them
        up = [i for i, e in enumerate(K) if e is not None]; top = min(up, key=lambda i: abs(i-6)) if up else 0; lo = hi = top          # one bow, whole: each foot goes into the mud
        while up and lo > 0 and K[lo-1] is not None: lo -= 1
        while up and hi < len(K)-1 and K[hi+1] is not None: hi += 1
        K = K[lo:hi+1]
        if len(K) < 5: continue
        for i in (0, -1): K.insert(0 if i == 0 else len(K), np.r_[p[:2]+(K[i][:2]-p[:2])*.90, p[2]-.12])          # and stands on the floor
        for a, b in zip(K, K[1:]):
            if a is not None and b is not None and math.dist(a, b) < 2.4: works.pole(s.m, a, b, r, WOOD, sides=6, seed=int(g.integers(99)), taper=1., col=.62, caps=(False, False)); craft.rope(s.m, [a+(b-a)*.02, a+(b-a)*.09], r*1.35, FIBRE, sides=6, tail=False)


def street_front(s, a, b, side, z=0., out=.22, mat=None, low=RED, line=1.25, doors=(), windows=(), beams=2.5, seed=0):
    """One house of a street that is roofed over: an upright front between two points of a wide gallery's wall, standing out from its neighbours, in two earths, with its door sunk in
    silt, its small windows and its beam ends. side: the way it looks. doors, windows: metres along (and height)."""
    a, b, o = np.asarray(a, float), np.asarray(b, float), np.asarray(side, float); o = o/np.hypot(*o); d = b-a; L = np.hypot(*d); u = d/L; yaw = math.atan2(u[1], u[0]); mid = (a+b)/2; s.b.put(clay.block((*(mid-o*(.8-out)), z+1.9), (L, 1.6, 4.4), yaw, .16), k=.10); at = lambda q, h, e=0.: np.r_[a+u*q+o*(out+e), z+h]; near = lambda C: (np.abs((C[:, :2]-mid) @ u) < L/2+.06) & (np.abs((C[:, :2]-mid) @ o-out) < .55) & (C[:, 2] < z+3.6)
    s.b.chart(clay.Along([a-o*.6, b-o*.6], 1.4, first=True)); way = math.atan2(o[1], o[0]); g = np.random.default_rng(seed)          # its line runs behind the face: on the face the sheet would turn over at every bump
    for q, sink in doors:
        p = at(q, -sink); w = 1.12; s.b.put(clay.door(p+np.r_[o, 0]*.02, yaw, w+.44, 2.24, .20, low=.3), k=.10); s.b.dig(clay.door(p-np.r_[o, 0]*.5, yaw, w, 2.02, 1.8), k=.05); from houses import rim; s.late.append(lambda p=p, q=q: rim(s.m, p, way, w+.24, 2.13, .165, SLIP, .92, False, int(q*17) % 90, down=.7, on=s.b)); s.b.rules.insert(0, (lambda C, n, p=p: (np.abs((C[:, :2]-p[:2]) @ u) < w/2+.03) & (C[:, 2] < z+2.) & (C[:, 2] > z+.05) & (((C[:, :2]-p[:2]) @ o) < -.12) & (((C[:, :2]-p[:2]) @ o) > -1.5), TROD, .20))
    for q, h, r in windows: p = at(q, h); s.b.dig(clay.Shape(lambda P, p=p, r=r: np.maximum(np.hypot((P[:, :2]-p[:2].astype('f4')) @ u.astype('f4'), P[:, 2]-p[2])-r, np.abs((P[:, :2]-p[:2].astype('f4')) @ o.astype('f4'))-.42), p-.9, p+.9, True), k=.05); from houses import rim; s.b.rules.insert(0, (lambda C, n, p=p, r=r: (np.hypot((C[:, :2]-p[:2]) @ u, C[:, 2]-p[2]) < r+.02) & (((C[:, :2]-p[:2]) @ o) < -.10) & (((C[:, :2]-p[:2]) @ o) > -.8), TROD, .16)); rim(s.framed(np.r_[o, 0]), p-[0, 0, r]-np.r_[o, 0]*.015, way, 2*r+.07, 2*r+.07, .055, tint=.85, seed=int(q*31) % 90); s.soot.append((*(p-np.r_[o, 0]*.25), .22))
    from lite.rock import _noise          # where the upper earth has dropped off, the lower one shows
    s.b.rule(lambda C, n: near(C) & (C[:, 2] > z+line-.3) & (_noise(np.asarray(C, float)*[1, 1, 1.3], seed+5, 1.5, 3) > .85), low, (.92, .86, .80))
    s.b.band(clay.Along([a+o*out, b+o*out], .55), z+.70, .42, BANDS['stripes' if seed % 2 else 'teeth'], BAND, (.80, .74, .70), where=lambda C, n: near(C) & (np.abs((C[:, :2]-mid) @ u) < L/2-.16) & ((n[:, :2] @ o) > .72) & (_noise(np.asarray(C, float), seed+9, .8, 2) > -.55) & np.all([np.abs((C[:, :2]-a) @ u-q) > .95 for q, _ in doors] or [np.ones(len(C), bool)], 0))
    if mat: s.b.rule(lambda C, n: near(C) & (C[:, 2] > z+line+.05*np.sin((C[:, :2] @ u)*5)), mat)
    s.b.rule(lambda C, n: near(C) & (C[:, 2] > z+.10) & (n[:, 2] < .45), low)
    s.b.put(clay.block((*(mid-o*(.8-out-.15)), z+3.42), (L-.06, 1.6, 1.62), yaw, .12), k=.06)          # the upper floor stands out over its beams
    for q in ((L*.5,) if L < 2.8 else (L*.27, L*.74)):          # and has its own lights, each with a shutter
        p = at(q, 2.86, .15); s.b.dig(clay.block(p+[0, 0, .27]-np.r_[o, 0]*.1, (.40, .9, .54), yaw, .03), k=.03); import yard; yard.shutter(s.m, p+np.r_[u, 0]*.43+[0, 0, -.03], np.r_[o, 0], .60, .38, seed+int(q*9))
        for e, h_ in ((-.02, 0.), (.0, .54)): craft.member(s.m, p-np.r_[u, 0]*.27+[0, 0, h_]+np.r_[o, 0]*.02, p+np.r_[u, 0]*.27+[0, 0, h_]+np.r_[o, 0]*.02, .07, .09, WOOD, 'beam0', col=.5, seed=int(q*7), arris=.008)
    for q in np.arange(.35, L-.2, .62): p = at(q, beams+.04*math.sin(q*9)); works.pole(s.m, p-np.r_[o, 0]*.3, p+np.r_[o, 0]*(.22+.12*math.sin(q*5)), .075, WOOD, sides=10, seed=int(q*31)+seed, taper=1., col=.6)
    a_, b_ = (at(q, beams+.15, .07) for q in (.12, L-.12)); works.pole(s.m, a_, b_, .055, WOOD, sides=9, seed=seed+3, taper=1., col=.55)          # the plate the beams carried
    return at


def silt(s, line, side, z=0., high=.55, wide=.95, seed=0, mat=TROD):
    """A drift of dried mud against a wall, higher in some places than in others."""
    L = np.asarray(line, float)[:, :2]; run = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; g = np.random.default_rng(seed); o = np.asarray(side, float); o = o/np.hypot(*o); K = []
    for q in np.arange(0, run[-1]+.1, .8): p = np.array([np.interp(q, run, L[:, j]) for j in (0, 1)])+o*g.uniform(-.05, .15); h = high*g.uniform(.45, 1.15); b = clay.blob((*p, z-.06), (wide*g.uniform(.8, 1.15), wide*g.uniform(.8, 1.15), h)); K.append(b); s.b.put(b, k=.45); s.m.hull([(p[0]+wide*c_*math.cos(t), p[1]+wide*c_*math.sin(t), z+h_) for c_, h_ in ((.80, -.08), (.5, h*.60), (.2, h*.86)) for t in np.linspace(0, math.tau, 9)[:-1]])
    s.b.rules.insert(0, (lambda C, n: (C[:, 2] < z+high*1.4) & (n[:, 2] > -.1) & (np.min([q(C.astype('f4')) for q in K], 0) < .11), mat, 1.)); return s


def frieze(s, row, z=1.85, c=(0, 0), r=None, reach=.9, where=None, tint=1.):
    s.b.band(Round(c, r or 3.5, z-.2, z+.7, reach), z, .5, BANDS[row], BAND, tint, where); return s


def wash(s, z, mat, tint=1., c=(0, 0), r=6.):
    """The dome of a room washed in another earth, from a height up."""
    s.b.rule(lambda C, n: (C[:, 2] > z) & (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < r), mat, tint, clay.slab(z, z+9, (c[0]-r, c[1]-r), (c[0]+r, c[1]+r))); return s


def props(s, line, every=2.4, w=1.7, h=2.2, skip=()):
    """Pit props along a gallery: two posts, a cap wedged on them, lagging behind it."""
    L = np.asarray(line, float); run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; at = lambda q: np.array([np.interp(q, run, L[:, i]) for i in range(3)])
    for i, q in enumerate(np.arange(every*.6, run[-1], every)):
        if i in skip: continue
        p = at(q); d = at(min(q+.2, run[-1]))-at(max(q-.2, 0)); d[2] = 0; d /= np.linalg.norm(d); v = np.array([-d[1], d[0], 0]); k = w/2-.20
        for sg in (-1, 1): works.pole(s.m, p+v*sg*(k+.05)-[0, 0, .15], p+v*sg*(k-.06)+[0, 0, h-.36], .10, WOOD, seed=i*2+sg, sides=7); s.m.solid(p+v*sg*k+[0, 0, h/2-.2], (.18, .18, h-.3), 0)
        craft.member(s.m, p-v*(k+.22)+[0, 0, h-.28], p+v*(k+.22)+[0, 0, h-.26], .20, .17, WOOD, 'beam0', col=.75, seed=i, arris=.014); [craft.member(s.m, p+v*sg*k*x-d*.75+[0, 0, h-.16], p+v*sg*k*x+d*.75+[0, 0, h-.15], .17, .04, WOOD, 'board2', col=.62, seed=i*5+j, arris=.0) for j, (sg, x) in enumerate(((-1, .75), (1, .1), (1, .85)))]


def stopping(s, at, a, w=1.9, h=2.3, z=0., hole=(.2, .7), seed=0, size=.62):
    """A wall of mud brick across a way, broken through by whoever wanted what is behind it; its bricks lie where they fell."""
    o, v = _out(a), _out(a+math.pi/2); at = np.r_[np.asarray(at, float)[:2], z]; g = np.random.default_rng(seed); q = clay.block(at+[0, 0, h/2], (w+.5, .34, h+.5), a+math.pi/2, .02); b = clay.ragged(clay.blob(at+v*hole[0]+[0, 0, hole[1]+.35], (abs(o[0])*.6+abs(v[0])*size, abs(o[1])*.6+abs(v[1])*size, .85)), seed+3, .5, .08)
    s.b.flat(clay.Shape(lambda P: np.maximum(q(P), -b(P)), q.lo, q.hi), cut=True, k=.02); T_ = np.linspace(0, math.tau, 23)[:-1]; [s.m.box(BRICK, at+v*(hole[0]+(size+.02+.05*math.sin(t*5))*math.cos(t))+o*.05*math.sin(t*7)+[0, 0, round((hole[1]+.35+(.87+.05*math.cos(t*4))*math.sin(t))/.12)*.12-.055], (.17, .28+.05*math.sin(t*3), .105), a+.12*math.sin(t*9), .72+.2*math.sin(t*4)) for t in T_ if hole[1]+.35+.87*math.sin(t) > .05];          # the bricks its edge broke at
    s.b.rule(lambda C, n: np.abs(q(C.astype('f4'))) < .05, BRICK)
    from kilns import BRICKS
    for i in range(44):          # some lie on others, most by the foot of the hole, each as it fell; halves among them
        x, y = g.normal()*.52, g.uniform(.10, 1.)**1.6*1.25*(1 if i % 3 else -1); h = .05+.24*math.exp(-(x/.45)**2-((abs(y)-.25)/.30)**2)*g.random(); p = at+v*(hole[0]+x)+o*y+[0, 0, h]; a_, t_ = g.uniform(0, 6.2), g.normal()*(.12 if h < .09 else .5); d = np.array([math.cos(a_)*math.cos(t_), math.sin(a_)*math.cos(t_), math.sin(t_)]); L = .15 if i % 4 else .08; craft.member(s.m, p-d*L, p+d*L, .165, .105, BRICKS, f'b{i % 6}', col=g.uniform(.55, 1.), arris=.013, seed=i)
    from living import litter; litter(s, at[:2]+(v*hole[0])[:2], 1.2, z, 40, seed, ('crumb', 'shard'))


def egg_pit(s, c, z, r=.95, n=7, seed=0):
    """A ring of warm clay with straw in it, and the hollows where eggs lie."""
    s.b.put(clay.drum(c, r+.26, z-.2, z+.36, .10, .10, seed=seed, uneven=.05, soft=.16), k=.12); s.b.dig(clay.blob((*c, z+.42), (r, r, .42)), k=.06); s.levels |= {z+.36}; g = np.random.default_rng(seed)
    for i in range(12): a, q = g.uniform(0, math.tau), g.uniform(.15, .8)*r; p = np.array([c[0]+q*math.cos(a), c[1]+q*math.sin(a), z+.05+.16*(q/r)**2]); t = g.uniform(0, 6); L = .42*np.array([math.cos(t), math.sin(t), 0]); cover.mat_over(s.m, [[p-L*x+np.array([-L[1], L[0], 0])*y*.42+[0, 0, .05+.03*math.sin(i+x*3+y*2)] for x in (-1, 0, 1)] for y in (1, 0, -1)], FIBRE, 0, .12, hem=False, seed=i, col=.8)
    s.m.hull([(c[0]+(r+.26)*math.cos(a), c[1]+(r+.26)*math.sin(a), z+h) for a in np.linspace(0, math.tau, 11)[:-1] for h in (0, .34)])


def home(s, r=3.6, high=3.4, door=-90., z=0., **k):
    """One round room under a dome, its way out at an angle."""
    chamber(s, (0, 0), r, z, high, **k); a = door*DEG; p = wall_at(s, a, z+1.); way_out(s, (*p[:2], z), a); return s


def egg(m, at, seed=0, r=.13):
    """An egg in the pit is the story's and no loose thing: it is laid by the game's side. This marks nothing."""
    raise NotImplementedError('eggs are placed by the game: leave a spot')


def spot(s, id, role, a, w, d, h=1., c=(0, 0), z=0., off=.04):
    """A place kept for a piece with its back to the wall at an angle: as near as its corners let it stand. The room is measured, never guessed."""
    a = a*DEG; o, v = _out(a), _out(a+math.pi/2); R = min(np.dot(wall_at(s, a+k*w/2/3., z+q, c)[:2]-c, o[:2]) for k in (-1, -.5, 0, .5, 1) for q in (.12, .5, min(h, 1.2))); far = R-off
    while far > d and any(s.b.field((np.r_[c, 0]+o*far+v*x*w/2+[0, 0, z+q])[None].astype('f4'))[0] > -.03 for x in (-1, -.5, 0, .5, 1) for q in (.12, .5, h)): far -= .03
    s.hold(id, role, np.asarray(c, float)+o[:2]*(far-d/2), a+math.pi/2, (w, d, h), z, built=False); return s


def wheel(s, at, a, z=0., id='wheel'):
    """A potter's kick wheel on a clay kerb, a board seat behind it. Tried: the grindstone and the small table; neither turns under two hands."""
    o, v = _out(a), _out(a+math.pi/2); p = np.r_[np.asarray(at, float)[:2], z]; m = s.m; clayed = [(.0, .74), (.29, .74), (.31, .72), (.31, .68), (.10, .665)]; m.lathe(SLIP, p, clayed[::-1], 16, .72); works.pole(m, p+[0, 0, .05], p+[0, 0, .70], .055, WOOD, sides=8, taper=1., seed=3)
    m.lathe(WOOD.mat, p, [(.06, .26), (.46, .25), (.47, .22), (.46, .18), (.06, .17)][::-1], 16, .8, vscale=1.4); s.b.put(clay.drum(p[:2], .62, z-.2, z+.12, .1, .08, soft=.08), k=.1); m.lathe(MUD, p+[0, 0, .74], [(.10, 0), (.13, .05), (.09, .13), (.13, .21), (.115, .215), (.07, .12)], 12, .95)
    b = p-o*.62; cover.boards(m, (*(b-v*.42-o*.14)[:2],), tuple(v[:2]), tuple(o[:2]), .84, .30, z+.56, WOOD, wide=.16, thick=.045)
    for x in (-.36, .36): craft.member(m, b+v*x+[0, 0, 0], b+v*x+[0, 0, .52], .07, .26, WOOD, 'beam1', col=.7, seed=int(x*9)+5, up=tuple(o))
    m.solid((*(p[:2]), z+.37), (.9, .9, .74), a); m.solid((*b[:2], z+.28), (.3, .84, .56), a); s.hold(id, 'station', p-o*.18, a-math.pi/2, (1.0, 1.36, .8), z)


def dry_pole(s, a, b, z, r=.045):
    """A pole across the dome from wall to wall, for herbs, dye-weed and wet cloth to hang from. a, b: angles where its ends go into the clay."""
    p, q = (wall_at(s, t*DEG, z)+_out(t*DEG)*.15 for t in (a, b)); works.pole(s.m, p, q, r, WOOD, sides=7, taper=1., seed=int(a)); d = q-p; n = np.linalg.norm(d); s.m.solid((p+q)/2, (n, 2*r, 2*r), math.atan2(d[1], d[0])); return (p+q)/2


def roof_light(s, f, a, t=.36, r=.27, seed=0):
    """A round light in a reed roof, a wicker ring bound into it, the day behind. f: what thatch_inside gives back; a: which way (degrees), t: how far up."""
    a = a*DEG; p, u = f(a, t, .13), f(a, t+.12, .13)-f(a, t-.12, .13); u /= np.linalg.norm(u); v = np.array([-math.sin(a), math.cos(a), 0.]); T = np.linspace(0, math.tau, 21); C = [p+r*(v*math.cos(q)+u*math.sin(q)) for q in T]
    n = np.cross(v, u); n = n if n[2] < 0 else -n; F = C[:-1] if np.cross(C[1]-C[0], C[2]-C[1]) @ n > 0 else C[:-1][::-1]; s.m.poly(DAY, F, [(.5+.4*math.cos(q), .5+.4*math.sin(q)) for q in T[:-1]], 1.)
    for i, (k, d) in enumerate(((1.02, .02), (1.10, .035), (1.04, .055))): craft.rope(s.m, [p+n*d+k*r*(v*math.cos(q)+u*math.sin(q)) for q in T], .022, FIBRE, 'cane', sides=6, col=.7+.1*i, tail=False)
    for q in (-.33, .33): works.pole(s.m, p+n*.03+v*q*r-u*r*.95, p+n*.03+v*q*r+u*r*.95, .010, WOOD, sides=5, seed=i, taper=1.)


def herb_rail(s, a, z=1.5, w=1.0, c=(0, 0), n=5, seed=0, kinds=('BunchReed', 'BunchMadder', 'BunchBush', 'BunchBeard')):
    """A short pole on two pegs along a wall, small bunches hung close along it. a: the angle of its middle."""
    import takes
    a = a*DEG; o = _out(a); v = _out(a+math.pi/2); p = wall_at(s, a, z, c); ends = []
    for sg in (-1, 1): e = np.r_[p[:2], z]+v*sg*w*.5; f = s.b.field((e-o*.6+o*np.linspace(0, 1.2, 60)[:, None]).astype('f4')); i = int(np.argmax(f > 0)); q = e-o*.6+o*1.2*i/59; works.pole(s.m, q+o*.15, q-o*.17+[0, 0, .02], .022, WOOD, sides=6, seed=seed+sg+3); ends.append(q-o*.14)
    works.pole(s.m, ends[0]-v*.10, ends[1]+v*.10, .024, WOOD, sides=6, seed=seed+7, taper=1.); g = np.random.default_rng(seed+17)
    for i in range(n): takes.lay(s.m, kinds[(i+seed) % len(kinds)], ends[0]+(ends[1]-ends[0])*(i+.5+g.uniform(-.2, .2))/n-[0, 0, .02], g.uniform(0, 6), g.uniform(.55, .82))


def tool_shelf(s, a, z=1.45, w=1.1, c=(0, 0), seed=0, pots=True):
    """A plank on two brackets let into the wall, small ware on it, the tools of the trade on pegs under it: ribs, paddles and loops of a potter. Hung tools are part of the room."""
    import takes
    a = a*DEG; o = _out(a); v = _out(a+math.pi/2); p = np.r_[wall_at(s, a, z, c)[:2], z]; g = np.random.default_rng(seed); b = Mesh(); cover.boards(b, (-w/2, -.30), (1, 0), (0, 1), w, .36, 0, WOOD, wide=.17, thick=.035, seed=seed); s.m.add(b, p, a-math.pi/2); s.m.solid((*(p-o*.12)[:2], z-.02), (w, .36, .05), a-math.pi/2)
    for x in (-w*.36, w*.36): works.pole(s.m, p+v*x+o*.2-[0, 0, .07], p+v*x-o*.27-[0, 0, .055], .03, WOOD, sides=6, seed=int(x*9)); works.pole(s.m, p+v*x+o*.12-[0, 0, .34], p+v*x-o*.22-[0, 0, .08], .022, WOOD, sides=6, seed=int(x*9)+3)
    if pots:
        x = -w/2+.12
        while x < w/2-.1: r = g.uniform(.085, .125); takes.pot(s.m, p+v*(x+r)-o*.13+[0, 0, .004], r, r*g.choice([1., 1.7, 2.4]), g.random() < .3, int(g.integers(99))); x += 2*r+g.uniform(.02, .08)
    for i, k in enumerate(('paddle', 'loop', 'rib', 'knife', 'paddle', 'loop', 'brush')):          # what a potter's hand reaches for, each hung by its cord
        q = p+v*(-w*.42+w*.84*i/6)-o*.05-[0, 0, .15]; works.pole(s.m, q+o*.12, q-o*.045, .009, WOOD, sides=6, seed=i); e = q-o*.036-[0, 0, .05]; craft.rope(s.m, [e-[0, 0, .01], q-o*.03+[0, 0, .012], e-[0, 0, .01]+v*.006], .003, FIBRE, sides=4, tail=False); L = g.uniform(.15, .22); f = e-[0, 0, L]; col = g.uniform(.6, .95)
        works.pole(s.m, e, f, .0095, WOOD, sides=8, seed=i+20, taper=1.2, col=col)
        if k == 'loop': craft.rope(s.m, [f+v*.030*math.sin(t)-[0, 0, .034-.034*math.cos(t)] for t in np.linspace(0, math.tau, 13)], .0035, METAL, 'bar', sides=5, col=.7, tail=False)
        elif k == 'brush': [craft.rope(s.m, [f+v*.004*j, f+v*.007*j-[0, 0, .03], f+v*.009*j-[0, 0, .05]], .003, FIBRE, 'bark', sides=4, col=.35, tail=False) for j in range(-2, 3)]; craft.bind(s.m, f, (0, 0, 1), .012, 3, FIBRE, .003)
        else:
            A = dict(paddle=[(.012, 0), (.034, .03), (.040, .08), (.036, .13), (.018, .15)], rib=[(.010, 0), (.036, .02), (.042, .05), (.030, .08), (.012, .09)], knife=[(.011, 0), (.015, .02), (.017, .10), (.010, .14), (.002, .16)])[k]; G = np.array([[f+v*sg*x*(1 if k != 'knife' or sg > 0 else .4)-[0, 0, y] for sg in (-1, -.5, 0, .5, 1)] for x, y in A]); G = G-o*.006*np.array([0, .8, 1, .8, 0])[None, :, None]; mt = METAL if k == 'knife' else WOOD; row = float(mt.v('bar' if k == 'knife' else 'beam0', .5)); U = np.stack((np.array([[y*.5+i*.1 for _ in range(5)] for _, y in A]), np.array([[row+.012*j for j in range(5)] for _ in A])), -1)
            for back in (0, 1): m_ = Mesh(); H_ = G+o*.010*back; m_.grid(mt.mat, H_, U, col*(1-.4*back), True, flip=(np.cross(H_[1, 1]-H_[1, 0], H_[2, 0]-H_[1, 0]) @ o > 0) != bool(back)); s.m.add(m_)

def bunch(m, at, long=.55, r=.10, col=(.62, .46, .24), seed=0, kind='reed'):
    """A bunch tied up to dry, its zero where it hangs. In a room it is laid by takes.lay, so that it can be harvested there. kind: reed, or leaf: a sprig of the kit's own leaves. Tried: the game's herb bunches; at their length a tall visitor
    walks into them."""
    g = np.random.default_rng(seed); at = np.asarray(at, float)+[0, 0, -.05*g.random()]; craft.bind(m, at-[0, 0, .02], (0, 0, 1), .032, 3, FIBRE, .010)
    if kind == 'leaf':
        from stock import GREEN, LEAF
        from sheets import leaf
        C = leaf.cells(GREEN); u0, w0, u1, w1 = C[('mat', 'fern', 'bush', 'beard')[seed % 4]]
        for i in range(9):          # sprigs, narrow, each at its own height and turned its own way
            a = 2.4*i+g.uniform(-.3, .3); v, n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); W, L, off = r*g.uniform(.36, .56), long*g.uniform(.55, 1.0), r*.62*math.sqrt(i/9); P = np.array([[at+n*(off*t*1.3+.012*math.sin(3*t))+v*x*W*q-[0, 0, L*t] for x in (-1, 0, 1)] for t, q in ((0, .15), (.35, .8), (.75, 1.), (1., .45))]); UV = np.stack(np.broadcast_arrays(np.array([u0, (u0+u1)/2, u1])[None], (1-(w1+(w0-w1)*np.array([0, .35, .75, 1.])))[:, None]), -1); m.grid(LEAF, P, UV, np.asarray(col)*g.uniform(.55, 1.05), True)
        for i in range(4): a = g.uniform(0, math.tau); craft.rope(m, [at+[0, 0, .07], at-[0, 0, .10]+_out(a)*.015, at-[0, 0, long*.5]+_out(a)*r*.4], .005, FIBRE, 'cane', sides=4, col=.7, tail=False)
        return
    import living
    top, tie, mean = 2+seed % 3, .06, np.asarray(col, float)*(.80, .78, .70)          # dried stalks, thin as they grow, splayed from the tie; seed heads, or buds, or bare ends
    for i in range(30):
        a = 2.4*i+g.uniform(-.3, .3); o = _out(a); L = long*g.uniform(.62, 1.05); e = r*math.sqrt((i+.5)/30)*g.uniform(.8, 1.15); q = [at+o*.010+[0, 0, tie*g.uniform(.6, 1.5)*(i % 3 == 0)], at+o*.013, at+o*e*.35-[0, 0, L*.40], at+o*e*.8-[0, 0, L*.8], at+o*e+[g.uniform(-.012, .012), g.uniform(-.012, .012), -L]]; t = mean*g.uniform(.70, 1.2); craft.rope(m, q, .0030, FIBRE, 'thatch', sides=3, col=t, tail=False); d = craft.unit(q[4]-q[3])
        if i % 4 == 3: continue
        if top == 2: [cover._spike(m, q[4]-d*(.012*k), q[4]-d*(.012*k)+(d*.6+_out(a+2.1*k)*.55)*.05, .006, FIBRE, g, t*g.uniform(.9, 1.3)) for k in range(6)]          # an ear with its awns
        elif top == 3: living.turned(m, FIBRE.mat, [(.001, -.012), (.011, -.002), (.012, .010), (.005, .020), (.001, .022)], t*(1.15, .62, .5), 6, q[4]-[0, 0, .012])          # a bud
        else: [cover._spike(m, q[4]-d*.03*k, q[4]-d*.03*k+(d+_out(a+2.4*k)*.8)*.034, .009, FIBRE, g, t*(.9, .8, .6)) for k in range(4)]
