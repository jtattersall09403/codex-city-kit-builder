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
from stock import BAND, BANDS, BRICK, COAT, DARK, FIBRE, KIND, MUD, RED, SLIP, TROD, WOOD, weather
from lite import collide, cover, craft, shade, works
from lite.mesh import Mesh

DAY = 'RcDay'
INSIDE = weather.Climate(damp=.6, foot=.28, green=.05, runs=0., dust=.05, moss=0., bleach=0., depth=.75, soot=.75)
DEG = math.pi/180


class Room(earth.Site):
    """A hollow in the earth. floors: (outline or None, height); ways: lines with their heights and widths; reserves, lights, spots: rows for its record."""
    def __init__(self, name, seed=0, wall=RED, climate=INSIDE, uneven=(.05, 1.5), hand=(.014, .4)):
        super().__init__(name, seed, wall, climate, True, uneven, hand); self.reserves, self.lights, self.spots, self.levels, self.ways, self.chambers, self.waters, self.free = [], [], [], set(), [], [], [], []

    def hold(self, id, role, at, turn, size, z=0., built=True): self.reserves.append(dict(role=role, id=id, position=[*np.round(np.asarray(at, float)[:2], 3).tolist(), round(z, 3), round(turn, 4)], extent=[round(float(v), 3) for v in size], built=built)); return self

    def finish(self, tris, h=.09, solids=True, step=.8, reach=3.5, part=False, run=18., low=.52):
        m = self.b.skin(Mesh(), tris, self.wall, h=h); self.shell = m
        if solids: self._solid(m, step)
        weather.apply(m, self.climate, KIND, foot=lambda x, y: self.depth(x, y), fires=self.soot, indoors=True); weather.apply(self.m, self.climate, KIND, foot=-9., fires=self.soot, indoors=True); m.add(self.m)
        shade.place({'all': m}, [('all', (0, 0, 0), 0., 1.)], reach=reach, low=low, skip=(DAY,)); return earth.parted(self.name, m, run) if part else {self.name: m}

    def depth(self, x, y):
        """The floor's height under a point: a chamber's, or a way's."""
        z, best = np.zeros(np.shape(x)), np.full(np.shape(x), 1e3)
        for c, r, f, _ in self.chambers: d = np.hypot(x-c[0], y-c[1])-r; z, best = np.where(d < best, f, z), np.minimum(d, best)
        P = np.column_stack((np.ravel(x), np.ravel(y), np.zeros(np.size(x)))).astype('f4')
        for L, w, _ in self.ways: d, _, _, f = clay._line(L, P); d = d.reshape(np.shape(x))-w/2; f = f.reshape(np.shape(x)); z, best = np.where(d < best, f, z), np.minimum(d, best)
        return z

    def _solid(self, m, step):
        """Upright solids along the walls as they are drawn, a course at a time, and the floors: what is a hole is a hole."""
        T = np.concatenate([r[0] for rows in m.parts.values() for r in rows]); lo, hi = T[..., 2].min(), T[..., 2].max(); Z = sorted({round(v, 3) for v in self.levels if lo < v < hi} | {lo}); E = [Z[0]]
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
        for c, r, z, poly in self.chambers: g = Polygon(poly) if poly is not None else shapely.Point(c).buffer(r+.1, quad_segs=5); collide.slab(m, g, lambda x, y, h=z: np.full(len(x), h))
        for L, w, _ in self.ways:
            for a, b in zip(L, L[1:]):
                d = b-a; n = math.hypot(d[0], d[1])
                if n < .05: continue
                u = np.array([d[0], d[1], 0])/n; v = np.array([-u[1], u[0], 0])*(w/2+.1); m.hull([p+o*v+e-[0, 0, t] for p, e in ((a, -u*.15), (b, u*.15)) for o in (-1, 1) for t in (0, .4)])


def _out(a): return np.array([math.cos(a), math.sin(a), 0.])


def chamber(s, c, r, z, high, dome=.55, floor=TROD, seed=0, uneven=.06, chart=True):
    """A round hollow with a domed roof: c its middle, r its radius, z its floor, high to its crown. dome: where the wall begins to bend in, as a share."""
    y = high*dome; s.b.dig(clay.blob((*c, z+y), (r, r*1.0, high-y)), clay.drum(c, r, z-.4, z+y+.02, -.02, .0, seed=seed, uneven=uneven, soft=.02), k=.35); level(s, clay.Shape(lambda P: np.maximum(np.maximum(P[:, 2]-z, z-1.-P[:, 2]), np.hypot(P[:, 0]-c[0], P[:, 1]-c[1])-r-.5), (c[0]-r-.5, c[1]-r-.5, z-1.), (c[0]+r+.5, c[1]+r+.5, z)), z, floor)
    if chart: s.b.chart(Round(c, r, z-.5, z+high, r*.6))
    s.chambers.append((tuple(c), r, z, None)); s.levels |= {z, z+.02}; return s


def level(s, shape, z, mat=TROD, tint=1.): s.b.flat(shape, cut=True, k=.0); s.b.rule(lambda C, n: (C[:, 2] < z+.05) & (C[:, 2] > z-.25) & (n[:, 2] > .1) & (shape(C.astype('f4')-np.array([0, 0, .1], 'f4')) < .1), mat, tint, clay.slab(z-1, z+.05, shape.lo[:2], shape.hi[:2]))


def gallery(s, line, w=1.7, h=2.2, p=2.8, mat=TROD, chart=True, steps=False):
    """A way dug along any line of points with their heights. steps: where it is steeper than a ramp, treads are cut in its floor."""
    L = np.asarray(line, float); s.b.dig(clay.tunnel(L, w, h, p), k=.25); s.ways.append((L, w, h)); s.b.rule(lambda C, n: (n[:, 2] > .75) & (clay._line(L, C.astype('f4'))[0] < w/2) & (np.abs(C[:, 2]-clay._line(L, C.astype('f4'))[3]) < .2), mat)
    if chart: s.b.chart(Along(L, w/2+.6, L[:, 2].min()-.5, L[:, 2].max()+h+.5))
    if steps:
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; q = L if L[-1, 2] > L[0, 2] else L[::-1]; earth.steps(s.m, q, w*.86, mat, .95, s.g)
    s.levels |= {round(float(v), 2) for v in L[:, 2]}; return s


def way_out(s, at, a, w=1.5, h=2.3, deep=.9, leaf='Leaf', slot=None, trim=SLIP, z=None):
    """The room's own door: its reveal through the thickness of the wall, its painted jamb, and its leaf. at: the middle of its foot on the wall's face, a the way out."""
    at = np.asarray(at, float); z = at[2] if len(at) > 2 else z or 0.; o = _out(a); at = np.r_[at[:2], z]; yaw = a-math.pi/2; s.b.put(clay.door(at-o*.02, yaw, w+.46, h+.24, .36, low=.3), k=.10); e = clay.door(at+o*.15, yaw, w+.58, h+.30, .95, low=.05); s.b.rule(lambda C, n: (e(C.astype('f4')) < 0) & ((n @ o < .5) | True) & (n[:, 2] < .8), trim, 1., e)
    s.b.dig(clay.door(at+o*(deep/2-.25), yaw, w, h, deep+.5), k=.07); level(s, clay.block(at+o*(deep/2-.2)-[0, 0, .5], (w+.6, deep+.9, 1.), yaw, .01), z); p = at+o*(deep-.10); v = np.array([-o[1], o[0], 0]); s.m.quad(DARK, *[at+o*(deep+.05)+v*x+[0, 0, t] for x, t in ((w*.7, -.2), (-w*.7, -.2), (-w*.7, h+.2), (w*.7, h+.2))], None, .1)
    s.doors.append(dict(id=slot or f'{s.name.lower()}/door-{len(s.doors)+1}', key=leaf, at=p.round(3).tolist(), yaw=yaw+math.pi, inward=(at-o*.95).round(3).tolist(), face=a+math.pi, clear=[w, h])); s.m.solid((*(p+o*.2)[:2], z+h/2), (w+.4, .2, h), yaw); s.m.solid((*(at+o*deep/2)[:2], z-.2), (w+.2, deep+.6, .4), yaw); return s


def wall_at(s, a, z, c=(0, 0), r0=.5, far=12.):
    """Where the wall stands in a direction from a middle, at a height: read off the body as it is so far."""
    R = np.arange(r0, far, .04); P = np.column_stack((c[0]+R*math.cos(a), c[1]+R*math.sin(a), np.full(len(R), z))).astype('f4'); f = s.b.field(P); i = np.argmax(f > 0); return np.array([P[i, 0], P[i, 1], z], float)


def niche(s, a, z=1.05, w=.75, h=.72, deep=.42, c=(0, 0), id=None, trim=None, board=False, at=None):
    """A round-topped recess in the wall to keep things in, its sill level. board: a plank shelf half way up it."""
    a = a*DEG; p = wall_at(s, a, z+.2, c) if at is None else np.asarray(at, float); p = np.r_[p[:2], z]; o = _out(a); yaw = a-math.pi/2; s.b.dig(clay.door(p+o*(deep/2-.15), yaw, w, h, deep+.3), k=.07); sill = clay.block(p+o*(deep/2-.05)-[0, 0, .1], (w+.1, deep+.2, .2), yaw, .005); s.b.flat(sill, cut=True, k=0.); s.levels |= {round(z, 3), round(z+h, 3)}
    if trim: e = clay.door(p+o*.0, yaw, w+.22, h+.10, .5, low=.10); s.b.rule(lambda C, n: (e(C.astype('f4')) < 0) & (np.abs(n[:, 2]) < .8), trim, 1., e)
    s.m.solid((*(p+o*(deep/2-.02))[:2], z-.08), (w+.02, deep+.02, .16), yaw)
    if board: b = Mesh(); cover.boards(b, (-w/2-.03, -deep+.04), (1, 0), (0, 1), w+.06, deep-.06, 0, WOOD, wide=.2, thick=.035); s.m.add(b, p+[0, 0, h*.5], a-math.pi/2); s.m.solid((*(p+o*(deep/2))[:2], z+h*.5-.02), (w, deep-.05, .04), yaw)
    if id: s.hold(id, 'top', p+o*(deep/2-.06), a+math.pi/2, (w-.10, deep-.12, min(h*.66, .5)), z)
    return p


def bed(s, a, c=(0, 0), z=0., w=2.35, h=1.5, deep=.92, high=.0, id='bed', small=True, trim=SLIP):
    """A sleeping place hollowed out of the wall: a bed-place for a mat, a low kerb's height over the floor, a low arch over it, a niche by the head."""
    a = a*DEG; p = wall_at(s, a, z+high+.3, c); p = np.r_[p[:2], z]; o = _out(a); v = np.array([-o[1], o[0], 0]); yaw = a-math.pi/2; q = lambda P: _arch(P, p, yaw, w, high, h); s.b.dig(clay.Shape(lambda P: np.maximum(q(P), np.abs((P-(p+o*(deep/2-.35)).astype('f4')) @ o.astype('f4'))-(deep+.7)/2), p-[w, w, 0], p+[w, w, high+h]), k=.10)
    ledge = high > .02 and clay.block(p+o*(deep/2-.09)+[0, 0, high/2-.2], (w+.3, deep+.35, high+.4), yaw, .06); (s.b.flat(ledge, cut=True, k=.03) if ledge else level(s, clay.block(p+o*(deep/2)-[0, 0, .5], (w+.3, deep+.6, 1.), yaw, .01), z)); s.levels |= {z+high}; s.m.solid((*(p+o*(deep/2-.09))[:2], z+high/2-(.01 if high < .02 else 0)), (w+.1, deep+.35, max(high, .02)), yaw)
    if trim: e = clay.Shape(lambda P: np.maximum(_arch(P, p, yaw, w+.26, high-.2, h+.33), np.abs((P-p.astype('f4')) @ o.astype('f4'))-.30), p-[w, w, .1], p+[w, w, high+h+.3]); s.b.rule(lambda C, n: (e(C.astype('f4')) < 0) & (C[:, 2] > z+high+.03), trim, 1., e)
    if small: t = p+v*(w*.24)+o*(deep+.02)+[0, 0, high+.62]; s.b.dig(clay.door(t, yaw, .42, .42, .5), k=.05); s.b.flat(clay.block(t+o*.05-[0, 0, .1], (.5, .4, .2), yaw, .005), cut=True, k=0.); s.levels |= {round(z+high+.62, 3)}
    s.hold(id, 'berth', p+o*(deep/2-.16), a+math.pi/2, (2.12, .98, 1.1), z+high); return p


def _arch(P, p, yaw, w, z, h):
    c, q = math.cos(yaw), math.sin(yaw); u, t = (P[:, 0]-p[0])*c+(P[:, 1]-p[1])*q, P[:, 2]-p[2]-z; return np.maximum(((np.abs(u)/(w/2))**2.5+(np.maximum(t, 0)/h)**2.5)**.4*min(w/2, h)-min(w/2, h), -t)


def bench(s, line, z=0., high=.44, deep=.46, id=None, seat=False, face=(0, 0)):
    """A built seat, or at .9 a counter, along a line; its top level."""
    L = np.asarray(line, float)[:, :2]; s.b.put(clay.wall(L, deep, z-.3, z+high, 0., .04, .10), k=.10); s.levels |= {round(z+high, 3)}
    for a, b in zip(L, L[1:]): d = b-a; n = np.hypot(*d); s.m.solid((*((a+b)/2), z+high/2), (n+.05, deep, high), math.atan2(d[1], d[0]))
    if id: a, b = L[0], L[-1]; d = b-a; s.hold(id, 'seat' if seat else 'top', L.mean(0), math.atan2(d[1], d[0])+(math.pi if face is not None and (lambda q: d[0]*q[1]-d[1]*q[0])(np.asarray(face, float)-(a+b)/2) < 0 else 0), (float(np.hypot(*d))-.05, deep-.08, .5), z+high)


def smoke_hole(s, at, z, r=.42, up=1.1, day=(.62, .74, .86), strength=1.):
    """The hole in the roof: smoke out, day in. The pale disc over it is what is seen of the sky."""
    s.b.dig(clay.Shape(lambda P: np.maximum(np.hypot(P[:, 0]-at[0], P[:, 1]-at[1])-r+.10*np.clip((P[:, 2]-z)/up, 0, 1), np.abs(P[:, 2]-z-up/2+.2)-up/2-.2), (at[0]-r, at[1]-r, z-.4), (at[0]+r, at[1]+r, z+up)), k=.18); A = np.linspace(0, math.tau, 15)[:-1]; s.m.poly(DAY, [(at[0]+r*math.cos(t), at[1]+r*math.sin(t), z+up-.06) for t in A[::-1]], [(.5+.4*math.cos(t), .5+.4*math.sin(t)) for t in A[::-1]], 1.)
    s.lights.append(dict(kind='daylight', id=f'day-{len(s.lights)}', at=[round(float(at[0]), 3), round(float(at[1]), 3), round(z-.35, 3)], radius=5.2, strength=strength, colour=list(day), shadow=False, fixture='the hole in the roof')); s.soot.append((*at, z-.9, .8))


def window(s, a, z=1.65, r=.30, c=(0, 0), day=(.70, .78, .84), strength=.6):
    """The inside of a round window: its splayed reveal and its slats, the day behind them."""
    a = a*DEG; p = wall_at(s, a, z, c); o = _out(a); v = np.array([-o[1], o[0], 0])
    def f(P): q = P-p.astype('f4'); t = q @ o.astype('f4'); return np.maximum(np.hypot(q @ v.astype('f4'), q[:, 2])-r-.16*np.clip(.45-t, 0, .6), np.abs(t-.15)-.42)
    s.b.dig(clay.Shape(f, p-.9, p+.9), k=.06); A = np.linspace(0, math.tau, 13)[:-1]; b = p+o*.50; s.m.poly('RcGlass', [b+(-v*math.cos(t)+np.array([0, 0, math.sin(t)]))*(r+.06) for t in A], [(.5+.42*math.cos(t), .5+.42*math.sin(t)) for t in A], 1.)
    for x in (-.4, 0, .4): works.pole(s.m, b-o*.07+v*x*r-[0, 0, r], b-o*.07+v*x*r+[0, 0, r], .02, WOOD, sides=5, caps=(False, False))
    s.lights.append(dict(kind='daylight', id=f'day-{len(s.lights)}', at=(p-o*.4).round(3).tolist(), radius=3.4, strength=strength, colour=list(day), shadow=False, fixture='the round window')); return p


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
    o, v = _out(a), _out(a+math.pi/2); at = np.r_[np.asarray(at, float)[:2], z]; g = np.random.default_rng(seed); q = clay.block(at+[0, 0, h/2], (w+.5, .34, h+.5), a+math.pi/2, .02); b = clay.ragged(clay.blob(at+v*hole[0]+[0, 0, hole[1]+.35], (abs(o[0])*.6+abs(v[0])*size, abs(o[1])*.6+abs(v[1])*size, .85)), seed+3, .4, .16)
    s.b.flat(clay.Shape(lambda P: np.maximum(q(P), -b(P)), q.lo, q.hi), cut=True, k=.02); s.b.rule(lambda C, n: np.abs(q(C.astype('f4'))) < .05, BRICK)
    for i in range(16): p = at+v*(hole[0]+g.normal()*.5)+o*g.uniform(-1.1, 1.1); s.m.box(BRICK, p-[0, 0, .02], (.32, .17, .11), g.uniform(0, 6), g.uniform(.7, 1.), skip='b')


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


def bunch(m, at, long=.55, r=.10, col=(.62, .46, .24), seed=0):
    """A bunch tied to a drying pole, dye-weed or herb, by its own cord: part of the pole. Tried: the game's herb bunches; at their length a tall visitor walks into them."""
    g = np.random.default_rng(seed); at = np.asarray(at, float); craft.bind(m, at-[0, 0, .02], (0, 0, 1), .035, 3, FIBRE, .010)
    for i in range(7): a = g.uniform(0, math.tau); o = _out(a); v = np.array([-o[1], o[0], 0]); L = long*g.uniform(.75, 1.1); p, q = at-v*r*.5+o*.01, at+v*r*.5+o*.01; e = o*r*g.uniform(.6, 1.5); u = .2*int(g.integers(5))+.004; v0 = g.uniform(.02, .6); y0, y1 = FIBRE.v('fringe', v0), FIBRE.v('fringe', v0+.35); c = np.asarray(col)*g.uniform(.7, 1.15); m.quad(FIBRE.mat, p+e+v*-r*.7-[0, 0, L], q+e+v*r*.7-[0, 0, L], q, p, [(u+.168, y0), (u+.168, y1), (u, y1), (u, y0)], c)
