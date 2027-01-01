"""Heaped and cut earth: terraces, stairs, ramps, causeways, long walls with fins, bridges on arches, broken edges.

    s = Site('Hill', seed=1)                                    # one connected mass, with what stands on it
    top = terrace(s, (0, 0), 14, 0, 2.)                         # a heaped terrace: its flat top is 14 across from the middle
    stair(s, *climb((0, 0), 14, 2., a0=-2., way=1))             # a stair that winds up its flank
    pieces = s.finish(24000)                                    # {key: Mesh}, skinned, weathered, cut into runs of 18 m
"""
import math

import numpy as np

import clay
from clay import Along, Clay, Round
from stock import BAND, BANDS, COAT, GLAZE, HOT, KIND, RED, SLIP, TROD
from lite import collide, seat, shade, weather
from lite.mesh import Mesh

RISE, GOING, SLOPE = .2, .32, .2/.32


class Site:
    """One mass of earth and all that is joined to it. b: its body; m: what is not earth; fires, doors, plants, spots: rows in the place's metres."""
    def __init__(self, name, seed=0, wall=RED, climate=HOT, air=False, uneven=(.045, 1.7), hand=(.012, .42), rain=(0., .8)):
        self.frames = []; self.name, self.seed, self.wall, self.climate, self.b, self.m = name, seed, wall, climate, Clay(seed, air, uneven, hand, rain), Mesh(); self.fires, self.doors, self.soot, self.g, self.feet = [], [], [], np.random.default_rng(seed), []; self.tops = []; self.tint = None; self.age = {}

    def fire(self, kind, at, width=None, **k): r = dict(kind=kind, at=[round(float(v), 3) for v in at], light=True, fixture='built in', **k); r |= dict(width=width) if width else {}; r['id'] = f'{self.name.lower()}-{len(self.fires)}'; self.fires.append(r); return r

    def framed(self, out, foot=None):
        """A mesh of its own for a frame that will lie on the wall, which looks along `out`: it is pressed on when the wall is as it will be. foot: see seat.frame."""
        F = Mesh(); self.frames.append((F, np.asarray(out, float), foot)); return F

    def press(self, m):
        """Bends each kept frame to the finished skin m, its back in the clay."""
        T = np.concatenate([r[0] for rows in m.parts.values() for r in rows])
        for F, o, foot in self.frames:
            try: seat.frame(self.m, F, T, o, sink=.03, behind=.8, foot=foot)
            except ValueError: self.m.add(F)          # its wall is another body's: it stays where it was put, and the check looks at it there
        self.frames = []

    def foot(self, x, y):
        """Height of the ground a wall stands on: the highest terrace under it."""
        z = np.full(np.shape(x), 0., float)
        for c, r, h in self.tops: z = np.where((np.hypot(x-c[0], y-c[1]) < r+.6) & (z < h), h, z)
        return z

    def flooded(self, lines, tint=(.80, .68, .58), wide=.055):
        """The lines where one flood after another stood, pale and never quite level."""
        for i, z in enumerate(lines): self.b.rule(lambda C, n, z=z, i=i: (np.abs(C[:, 2]-z-.05*np.sin(C[:, 0]*.9+i)-.03*np.sin(C[:, 0]*2.3+C[:, 1]*1.7+i*2)) < wide*(1+.25*np.sin(C[:, 0]*1.3+i*4))) & (np.abs(n[:, 2]) < .7), SLIP, tint)
        return self

    def finish(self, tris, h=.13, run=18., tint=1., part=True, sills=(), keep=None, reach=5., flood=None, **k):
        """Skin the mass, weather it, shade its corners, and cut it into models no wider than `run`."""
        m = self.b.skin(Mesh(), tris, self.wall, self.tint or tint, h=h, keep=keep, **k)
        seat.crumbs(m); self.press(m)
        import age; age.wear(m, self.seed, self.foot, self.soot, **{'damp': .55, 'high': .5, 'stain': .4, **self.age})
        weather.apply(m, self.climate, KIND, foot=self.foot, fires=self.soot, sills=sills)
        weather.apply(self.m, self.climate, KIND, foot=lambda x, y: self.foot(x, y)-2., fires=self.soot); m.add(self.m)
        if flood: m.shade(lambda P, N: np.where(P[:, 2:] < flood, np.array([.70, .66, .60]), 1.)*np.where(np.abs(P[:, 2:]-flood-.05) < .07, 1.22, 1.))
        shade.place({'all': m}, [('all', (0, 0, 0), 0., 1.)], reach=reach, low=.42)
        return parted(self.name, m, run) if part else {self.name: m}


def parted(name, m, run=18.):
    """One mesh cut into models no wider than `run`, each with the solids that lie in it."""
    lo, hi = m.bounds(); n = np.maximum(1, np.ceil((hi-lo)[:2]/run)).astype(int)
    if n.prod() == 1: return {name: m}
    size = (hi-lo)[:2]/n; out = {}; cell = lambda C: tuple(np.clip(((np.asarray(C)[:2]-lo[:2])/size).astype(int), 0, n-1)); get = lambda c: out.setdefault(name+'ABCDEFGHJKLMNPQRSTUVWXYZ'[c[0]*n[1]+c[1]], Mesh())
    for k, rows in m.parts.items():
        P, U, C, N = (np.concatenate([r[i] for r in rows]) for i in range(4)); w = np.clip(((P.mean(1)[:, :2]-lo[:2])/size).astype(int), 0, n-1)
        for c in {tuple(q) for q in w}: i = (w == c).all(1); get(c)._put(k, P[i], U[i], C[i], N[i])
    for b in m.boxes: get(cell(b[:3])).boxes.append(b)
    for h in m.hulls: get(cell(np.mean(h, 0))).hulls.append(h)
    return out


def ring(m, c, R, z0, z1, thick=.8, gaps=(), n=14, lean=0.):
    """Upright solids round a plan R(angle), out to its face, with a gap for each (angle, width)."""
    A = [0., math.tau]; [A.extend(((a-w/2/R(a)) % math.tau, (a+w/2/R(a)) % math.tau)) for a, w in gaps]; A = np.unique(np.r_[A, np.arange(n)*math.tau/n])
    for a, b in zip(A, A[1:]):
        q = (a+b)/2
        if b-a < 1e-3 or any(abs((q-g+math.pi) % math.tau-math.pi) < w/2/R(g) for g, w in gaps): continue
        m.hull([(c[0]+(R(t)-d-lean*(z-z0))*math.cos(t), c[1]+(R(t)-d-lean*(z-z0))*math.sin(t), z) for t in (a, b) for d in (0, thick) for z in (z0, z1)])


def terrace(s, c, r, z0, z1, fall=.22, seed=None, uneven=.07, mat=None, tint=1., band=None, top=TROD, lip=0., ribs=0.):
    """A heaped terrace with a trodden top at z1, r from its middle to its edge. mat: its own clay (Aroxhu's seven). band: a frieze under its edge.
    lip: how high the rolled edge of its top stands. ribs: how deep the hands and the rains have drawn its flank into ribs."""
    seed = s.seed*13+len(s.tops) if seed is None else seed; R = clay.outline(r, seed, uneven); s.b.put(clay.drum(c, r, z0-.8, z1, 0., .0, plan=lambda a: R(a), soft=.35) if fall == 0 else _heap(c, R, r, z0-.8, z1, fall, ribs, seed), k=.5)
    if lip: s.b.put(_rolled(c, R, r, z1, lip, seed), k=.14)
    s.tops.append((c, r, z1)); s.b.chart(Round(c, r+fall*(z1-z0)/2, z0-.8, z1+.1, 1.2+fall*(z1-z0)))
    s.b.rule(lambda C, n, c=c, z1=z1, R=R: (n[:, 2] > .45) & (np.abs(C[:, 2]-z1) < .35) & (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < R(np.arctan2(C[:, 1]-c[1], C[:, 0]-c[0]))+.2), top)
    if mat: s.b.rule(lambda C, n: (C[:, 2] < z1+.05) & (C[:, 2] > z0+.14) & (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < r*1.12+fall*(z1-C[:, 2])+.5) & (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) > r*.9), mat, tint, clay.slab(z0-3, z0+.14, (c[0]-r-3, c[1]-r-3), (c[0]+r+3, c[1]+r+3)))
    if band: s.b.band(Round(c, r+fall*.5, z0, z1, .9), z1-.72, .5, BANDS[band], BAND)
    A = np.linspace(0, math.tau, 17)[:-1]; s.m.hull([(c[0]+(R(a)+d)*math.cos(a), c[1]+(R(a)+d)*math.sin(a), z) for a in A for d, z in ((-.05, z1), (fall*(z1-z0+.8), z0-.8))]); return R


def _rolled(c, R, r, z, h, seed):
    """A fat coil laid along a terrace's edge, never of one thickness."""
    def f(P): x, y = P[:, 0]-c[0], P[:, 1]-c[1]; a = np.arctan2(y, x); q = h*(1+.16*np.sin(a*r*.9+seed)+.10*np.sin(a*r*2.3+seed*2)); return np.hypot(np.hypot(x, y)-R(a)+h*.9, P[:, 2]-z-h*.05)-q*.95
    return clay.Shape(f, (c[0]-r*1.1-h, c[1]-r*1.1-h, z-h), (c[0]+r*1.1+h, c[1]+r*1.1+h, z+h*1.3))


def _heap(c, R, r, z0, z1, fall, ribs=0., seed=0):
    k = max(3, round(r*math.tau/1.05))
    top = r*1.12+fall*(z1-z0); c = np.asarray(c, 'f4')
    def f(P): x, y = P[:, 0]-c[0], P[:, 1]-c[1]; a = np.arctan2(y, x); d = np.clip((z1-P[:, 2])/.7, 0, 1); rib = ribs*d*(np.abs(np.sin(a*k/2+.7*np.sin(a*5+seed)+.25*P[:, 2]))**.7-.5)*(.6+.4*np.sin(a*3+seed)) if ribs else 0.; return clay.smax((np.hypot(x, y)-R(a).astype('f4')-rib-fall*(z1-P[:, 2]))*(.97 if not ribs else .85), np.maximum(P[:, 2]-z1, z0-P[:, 2]), .32)
    return clay.Shape(f, (c[0]-top, c[1]-top, z0), (c[0]+top, c[1]+top, z1))


def climb(c, r, z1, a0, way=1, z0=0., fall=.22, w=1.6, out=.15, steep=SLOPE):
    """The line of a stair up a terrace's flank, from its foot at angle a0, and its landing on top. way: 1 goes round to the left."""
    P, a, z = [], a0, z0
    while z < z1-1e-6: q = r+fall*(z1-z)+w/2+out-.3*(z1-z)/max(z1-z0, .1); P.append((c[0]+q*math.cos(a), c[1]+q*math.sin(a), z)); d = min(.8, (z1-z)/steep); a += way*d/q; z += d*steep
    P.append((c[0]+(r+w/2+out)*math.cos(a), c[1]+(r+w/2+out)*math.sin(a), z1)); e = a+way*1.3/r; P.append((c[0]+(r+w/2+out-.1)*math.cos(e), c[1]+(r+w/2+out-.1)*math.sin(e), z1)); return P, w


def stair(s, line, w=1.6, z0=None, kerb=.22, mat=TROD, tint=.92, fall=.25, solid=True, lip=None, logs=True):
    """A stair of trodden clay along any line of points with their heights: each step its own, worn low in the middle; a level run of the line is a landing."""
    L = np.asarray(line, float); low = L[:, 2].min()-.8 if z0 is None else z0; b = L.copy(); b[:, 2] += kerb*.35
    s.b.put(clay.bank(b, w+2*kerb, low, .2, fall), k=.3); up = L.copy(); up[:, 2] += .0
    if lip:          # its edge limed, so that nobody misses it in the dark
        f = lambda P, L=L: np.maximum(np.abs(P[:, 2]-clay._line(L, P)[3]-.06)-.15, np.abs(clay._line(L, P)[0]-w/2-kerb/2)-kerb); lo, hi = L.min(0)-w, L.max(0)+w; band = clay.Shape(f, lo, hi); s.b.rule(lambda C, n: band(C.astype('f4')) < 0, lip, 1., band)
    s.b.flat(_over(up, w), cut=True, k=.05); steps(s.m, L, w, mat, tint, s.g, logs=logs)
    if solid:
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]
        for i in range(len(L)-1):
            d = L[i+1]-L[i]; n = math.hypot(d[0], d[1])
            if n < 1e-3: continue
            u = np.array([d[0]/n, d[1]/n, 0]); v = np.array([-u[1], u[0], 0])*(w/2+kerb*.6); e = u*.12; s.m.hull([p+o*v+t for p, t in ((L[i], -e), (L[i+1], e)) for o in (-1, 1) for z in (0,)]+[np.r_[(p+o*v+t)[:2], low] for p, t in ((L[i], -e), (L[i+1], e)) for o in (-1, 1)])
        del run


def _over(L, w):
    """The air over a stair: what is cut so that nothing stands on its treads."""
    def f(P): d, _, _, z = clay._line(L, P); return np.maximum(d-w/2, np.maximum(z-.30-P[:, 2], P[:, 2]-z-2.4))
    lo, hi = L.min(0), L.max(0); return clay.Shape(f, (lo[0]-w/2, lo[1]-w/2, lo[2]-.3), (hi[0]+w/2, hi[1]+w/2, hi[2]+2.4))


def steps(m, L, w, mat, tint, g, rise=RISE, logs=False):
    """The treads alone, over any line. logs: a split pole pegged along the edge of each, worn where feet fall."""
    from lite.mesh import TILE
    D = np.diff(L, axis=0); n = np.hypot(D[:, 0], D[:, 1]); run = np.r_[0, np.cumsum(n)]; Z = L[:, 2]; k = TILE[mat]; cuts = [0.]; zs = []
    s0, z = 0., Z[0]; N = max(1, round((Z[-1]-Z[0])/rise)) if Z[-1] > Z[0]+.05 else 0
    at = lambda q: np.array([np.interp(q, run, L[:, 0]), np.interp(q, run, L[:, 1])])
    def side(q): e = at(min(q+.15, run[-1]))-at(max(q-.15, 0)); e /= max(np.hypot(*e), 1e-9); return np.array([-e[1], e[0]])
    level = [float(np.interp(Z[0]+(j+.02)*(Z[-1]-Z[0])/max(N, 1), *_rising(Z, run))) for j in range(N)] if N else []
    E = np.r_[level, run[-1]] if N else np.r_[0., run[-1]]; H = [Z[0]+(j+1)*(Z[-1]-Z[0])/N for j in range(N)] if N else [Z[0]]
    X = np.array([-.5, -.22, .22, .5])*w; before = Z[0]-.3
    for j, h in enumerate(H):
        a, b = E[j], E[j+1]; c = tint*g.uniform(.88, 1.05); q = np.r_[a+g.uniform(-.02, .02, 4)]; dip = np.array([0, -.024, -.03, 0])*g.uniform(.6, 1.3); nose = .035
        rows = [(np.full(4, before), q+.02, .62), (h-nose+dip, q, .95), (h+dip, q+nose, 1.12)]; m_ = np.arange(a+.5, b-.2, .6); rows += [(h+dip*.6, np.full(4, t), 1.) for t in m_]+[(np.full(4, h), np.full(4, b+.04), .86)]
        P = np.array([[np.r_[at(t)+side(t)*x, z_] for x, t, z_ in zip(X, T, np.broadcast_to(zz, 4))] for zz, T, _ in rows]); UV = np.stack((np.broadcast_to(X/k, P.shape[:2]), np.stack([(T+zz) for zz, T, _ in rows])/k), -1); C = np.repeat(np.array([r[2] for r in rows])[:, None], 4, 1)*c
        flip = np.cross(P[2, 1]-P[2, 0], P[-1, 0]-P[2, 0])[2] < 0; m.grid(mat, P, UV, np.minimum(C, 1.), True, flip=flip)
        if logs and N: from lite import works; from stock import WOOD; e = [np.r_[at(a)+side(a)*x, h-.052-.012*(abs(x) < .3*w)] for x in (-w*.52, w*g.uniform(-.1, .1), w*.52)]; [works.pole(m, e[i], e[i+1], .058*g.uniform(.9, 1.1), WOOD, sides=7, seed=j*2+i, taper=1., col=g.uniform(.5, .8), caps=(i == 0, i == 1)) for i in (0, 1)]
        before = h


def _rising(Z, run):
    """Heights and lengths of the part of a line that climbs, for reading length off height."""
    z = Z+np.arange(len(Z))*1e-7; return z, run


def ramp(s, line, w=2.4, z0=None, fall=.45, top=TROD):
    """A bank of earth to walk or cart up."""
    L = np.asarray(line, float); low = L[:, 2].min()-.8 if z0 is None else z0; s.b.put(clay.bank(L, w, low, .3, fall), k=.5); s.b.rule(lambda C, n: (n[:, 2] > .8) & (clay._line(L, C.astype('f4'))[0] < w/2+.1) & (np.abs(C[:, 2]-clay._line(L, C.astype('f4'))[3]) < .3), top)
    for a, b in zip(L, L[1:]):
        d = b-a; n = math.hypot(d[0], d[1]); u = np.array([d[0]/n, d[1]/n]); v = np.array([-u[1], u[0]])*w/2; e = u*.2; s.m.hull([np.r_[p[:2]+o*v*(1 if t else 1+2*fall*(p[2]-low)/w)+k, p[2] if t else low] for p, k in ((a, -e), (b, e)) for o in (-1, 1) for t in (0, 1)])


def causeway(s, line, w=2.2, z0=-1.5, top=TROD, logs=.62):
    """A way of heaped mud through water. logs: metres between the split logs laid across it, trodden half under, that give it a hold and an edge; 0 leaves them out."""
    from stock import WOOD
    from lite import works
    r = ramp(s, line, w, z0, .6, top)
    if logs:
        L = np.asarray(line, float); run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; at = lambda q: np.array([np.interp(q, run, L[:, j]) for j in range(3)])
        for i, q in enumerate(np.arange(.3, run[-1]-.9, logs)): d = at(min(q+.4, run[-1]))-at(max(q-.4, 0)); v = np.array([-d[1], d[0], 0])/np.hypot(*d[:2]); v = v+d/np.linalg.norm(d)*s.g.uniform(-.12, .12); p = at(q)-[0, 0, .045]; a, b = (w/2+s.g.uniform(-.12, .22) for _ in range(2)); works.pole(s.m, p-v*a, p+v*b, s.g.uniform(.07, .10), WOOD, sides=7, seed=i*3, taper=.92, col=s.g.uniform(.45, .7))
    return r


def long_wall(s, line, thick, z0, z1, top=None, lean=1/30, fins=(), mat=None, bands=(), chart=True, solid=True, gaps=(), ledges=(), stout=1., left=1.5):
    """A great wall of rooms along any line, of any number of floors. top(metres along): where it steps down. fins: metres along, on the side the line's left hand
    is not on. bands: (height, frieze). gaps: (metres along, width) left out of its solids for a door."""
    L = np.asarray(line, float)[:, :2]; s.b.put(clay.wall(L, thick, z0-.8, z1, lean, .3, .3, top), k=.35); run = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    if chart: s.b.chart(Along(L, thick/2+1.2))
    for h in ledges: t = (lambda q, h=h, T=top: np.where(T(q) > h+.5, h+.13, -9.)) if top else None; s.b.put(clay.wall(L, thick+.20-2*lean*(h-z0), h-.16, h+.13, 0., .0, .13, t), k=.16)          # each new floor was begun a hand wider than the old
    for h, row in bands: s.b.band(Along(L, thick/2+.5), h, .5, BANDS[row], BAND)
    at = lambda q: np.array([np.interp(q, run, L[:, 0]), np.interp(q, run, L[:, 1])]); T = top or (lambda q: np.full(np.shape(q), z1))
    way = lambda q: (lambda e: e/np.hypot(*e))(at(min(q+.3, run[-1]))-at(max(q-.3, 0)))
    for q in fins: d = way(q); fin(s, at(q)+np.array([d[1], -d[0]])*(thick/2-.2), math.atan2(-d[0], d[1]), z0, float(T(np.float64(q)))+left*(.8+.4*math.sin(q*2.7)), .75*stout, 1.5*stout)
    if solid:
        E = np.unique(np.r_[np.linspace(0, run[-1], max(2, math.ceil(run[-1]/3)+1)), [g+o*w/2 for g, w in gaps for o in (-1, 1)]])
        for a, b in zip(E, E[1:]):
            if any(abs((a+b)/2-g) < w/2 for g, w in gaps): continue
            t = float(min(T(np.float64(a+.01)), T(np.float64(b-.01)))); s.m.hull([np.r_[at(q)+np.array([-way(q)[1], way(q)[0]])*o*(thick/2-(lean*(z-z0))), z] for q in (a, b) for o in (-1, 1) for z in (z0-.8, t)])
    return at, way


def fin(s, at, yaw, z0, z1, w=.75, deep=1.5):
    """A buttress that stands out from a wall's foot and draws in as it climbs, left long above the roof for the next storey. yaw: the way it stands out."""
    c, q = math.cos(yaw), math.sin(yaw); a = np.asarray(at, float)[:2]; H = z1-z0
    def f(P):
        x, y = P[:, 0]-a[0], P[:, 1]-a[1]; u, v, h = x*c+y*q, -x*q+y*c, np.clip((P[:, 2]-z0)/H, 0, 1); d = deep*(1-.62*h)+.35*np.exp(-h*H/.5); return clay.smax(clay.smax(np.abs(v)-w/2*(1-.25*h), np.maximum(u-d, -u-.9), .28), np.maximum(P[:, 2]-z1, z0-.8-P[:, 2]), .5)
    r = deep+.8; s.b.put(clay.Shape(f, (a[0]-r, a[1]-r, z0-.8), (a[0]+r, a[1]+r, z1)), k=.35); s.m.hull([(*(a+np.array([c*u-q*v, q*u+c*v])), z) for z, d in ((z0-.5, deep), (z1, deep*.38)) for u in (-.5, d) for v in (-w/2, w/2)])


def bridge(s, a, b, w, z, hump=1.2, arches=3, thick=.5, pier=1.3, water=0., foot=-2., level=0.):
    """A humped bridge of fired clay on round arches: the way over it w wide, z over the water at its ends. level: metres at its start that do not rise yet, where a stair or a door comes in. Returns its line."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); u = (b-a)/L; T = np.r_[0, np.linspace(level/L, 1, 12)] if level else np.linspace(0, 1, 13); rise = lambda t: hump*math.sin(math.pi*max(0., (t*L-level)/(L-level))); line = [(*(a+(b-a)*t), z+rise(t)) for t in T]
    def body(P): d, _, _, h = clay._line(line, P); return clay.smax(d-w/2, np.maximum(P[:, 2]-h, foot-P[:, 2]), .3)
    lo, hi = np.minimum(a, b)-w/2, np.maximum(a, b)+w/2; s.b.put(clay.Shape(body, (*lo, foot), (*hi, z+hump)), k=.4); span = (L-pier*(arches+1))/arches; yaw = math.atan2(u[1], u[0])
    for i in range(arches): t = (pier*(i+1)+span*(i+.5))/L; p = a+(b-a)*t; top = z+rise(t)-thick; s.b.dig(_arch(p, foot-.5, yaw, span, top, w+2, water), k=.25)
    s.b.chart(Along([a, b], w/2+1.5)); v = np.array([-u[1], u[0]])
    for i in range(12):
        p, q = np.array(line[i]), np.array(line[i+1]); s.m.hull([np.r_[r[:2]+o*v*(w/2-.25), r[2]-.02-d] for r in (p, q) for o in (-1, 1) for d in (0, thick*.9)])
    for i in range(arches+1): p = a+u*(pier*(i+.5)+span*i); s.m.solid((*p, (z+foot)/2), (pier, w, z-foot), yaw)
    return line


def _arch(p, z0, yaw, span, top, deep, spring):
    """A long low arch: upright to where it springs, then half an egg."""
    c, q = math.cos(yaw), math.sin(yaw); h = top-spring
    def f(P): x, y = P[:, 0]-p[0], P[:, 1]-p[1]; u, v, t = x*c+y*q, -x*q+y*c, P[:, 2]-spring; e = np.where(t > 0, (np.sqrt((u/(span/2))**2+(t/h)**2)-1)*min(h, span/2), np.abs(u)-span/2); return np.maximum(np.maximum(e, z0-P[:, 2]), np.abs(v)-deep/2)
    r = math.hypot(span, deep)/2; return clay.Shape(f, (p[0]-r, p[1]-r, z0), (p[0]+r, p[1]+r, top), True)


def broken(s, shape, seed=1, size=.8, deep=.4, k=.02, tint=1.):
    """A bite out of the mass, its edge ragged and its coats showing like the rings of a cut tree."""
    q = clay.ragged(shape, seed, size, deep); s.b.dig(q, k=k); s.b.rules.insert(0, (lambda C, n: np.abs(q(C.astype('f4'))) < .16, COAT, tint)); return s


def glaze(s, colour, where=None):
    """The whole mass, or a part of it, fired with glaze. colour: brown (.62,.40,.22), green (.36,.52,.34), blue (.30,.48,.58)."""
    s.b.rule(where or (lambda C, n: n[:, 2] < .85), GLAZE, colour)


def apron(ground, c, rx, ry, turn=0., seed=0, mat=TROD, tint=(1., 1., 1.), ways=(), wet=(), step=.20, stones=50, lift=.085, clods=.022, slick=None, deep=1.):
    """The trodden ground of a yard, laid over the game's own land where people work and walk: troughs along the ways they take, clods thrown up beside them, hollows where the wet stands, stones half sunk in it.
    ground(x, y): the land's height. c, rx, ry, turn: the oval it covers; its ragged edge dives under the land. ways: (points, width). wet: (x, y, reach). deep: how churned it is, 1 for a swept yard, 2 for a wallow. slick: the sheet that lies where it is wettest and shines. A Mesh in the scene's metres, with no solids: the land is what one stands on."""
    from lite.rock import _noise
    from living import turned
    g = np.random.default_rng(seed); nx, ny = int(2*rx/step)+1, int(2*ry/step)+1; U, V = np.meshgrid(np.linspace(-1.04, 1.04, nx), np.linspace(-1.04, 1.04, ny)); U, V = U+g.uniform(-.25, .25, U.shape)*2/nx, V+g.uniform(-.25, .25, U.shape)*2/ny; co, si = math.cos(turn), math.sin(turn); X, Y = c[0]+U*rx*co-V*ry*si, c[1]+U*rx*si+V*ry*co; P = np.column_stack((X.ravel(), Y.ravel(), np.zeros(X.size))); n = lambda k, size, o=2: _noise(P, seed+k, size, o).reshape(X.shape); r = np.hypot(U, V)+.07*n(1, 1.6)+.04*n(2, .6)
    lift = lift*deep; H = lift+.030*deep*n(3, 1.3)+clods*n(4, .42)+.55*clods*np.maximum(n(5, .26), 0); W = np.zeros_like(X)
    for L, w in ways: d, _, _, _ = clay._line(np.column_stack((np.asarray(L, float)[:, :2], np.zeros(len(L)))), P.astype('f4')); d = d.reshape(X.shape)/(w/2)*(1+.18*n(6, .7)); H += deep*(-.070*np.exp(-d**2)+.055*np.exp(-((d-1.35)/.30)**2)*(1+.8*n(7, .30))); W = np.maximum(W, .45*np.exp(-d**2))
    for x, y, q in wet: d = np.hypot(X-x, Y-y)/q*(1+.2*n(8, .8)); H += deep*(-.045*np.exp(-d**4)+.025*np.exp(-((d-1.15)/.2)**2)); W = np.maximum(W, .9*np.exp(-d**4))
    H = .045+.03*np.logaddexp(0, (H-.045)/.03)          # however deep a trough, the land beneath never shows through it
    edge = np.clip((1-r)/.10, 0, 1); Z = ground(X, Y)+H*edge-.10*(1-edge)**1.5; W = np.clip(W+.35*np.clip((lift-.05-H)/.05, 0, 1), 0, 1)
    col = np.asarray(tint)*((1+.12*n(9, 2.2)+.10*n(10, .35))*(1-.66*W)*(1+.9*np.clip(H-lift, -.05, .06)*6*.4))[..., None]; G = np.stack((X, Y, Z), -1); keep = r < 1.04; m = Mesh(); Q = np.zeros((ny+2, nx+2, 3)); del Q
    dx, dy = np.gradient(G, axis=1), np.gradient(G, axis=0); N = np.cross(dx, dy); N /= np.linalg.norm(N, axis=-1, keepdims=True); from lite.mesh import TILE; k = TILE.get(mat, 4.)
    i, j = np.nonzero(keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]); A = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; tri = [(0, 1, 2), (0, 2, 3)]
    T, UV, C, NN, WW = (np.concatenate([np.stack([F[A[q]] for q in t], 1) for t in tri]) for F in (G, G[..., :2]/k, col, N, W[..., None])); on = WW.mean((1, 2)) > .50 if slick else np.zeros(len(T), bool)
    for q, sheet in ((~on, mat), (on, slick)): q.any() and m.tris(sheet, T[q], UV[q], C[q], NN[q])
    for _ in range(stones):
        a, q = g.uniform(0, math.tau), math.sqrt(g.random())*.95; u, v = q*math.cos(a), q*math.sin(a); x, y = c[0]+u*rx*co-v*ry*si, c[1]+u*rx*si+v*ry*co; e = g.choice((.03, .05, .08, .13), p=(.4, .35, .2, .05))*g.uniform(.8, 1.2); turned(m, SLIP, [(e*.9, -e*.3), (e, e*.15), (e*.7, e*.5), (.001, e*.62)], np.array([.62, .58, .55])*g.uniform(.7, 1.15), 8, (x, y, float(ground(np.float64(x), np.float64(y)))+.02), lump=.14, seed=int(g.integers(999)))
    return m
