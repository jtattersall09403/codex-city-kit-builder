"""Stormhold's three peoples in one place: square dressed stone on a shelf, a timber bridge between two shelves, a white arch behind. No stone and mud in one wall."""
import math

import numpy as np

import clay
import rooms
from stock import DARK, DUNMER, FIBRE, SLIP, TROD, WHITE, WOOD
from lite import cover, craft, works
from lite.mesh import Mesh


def stone(name, seed=0, mat=DUNMER, air=False, **k):
    """A site whose body is laid stone: straight faces, sharp corners."""
    import earth
    from stock import BORDER
    return earth.Site(name, seed, mat, BORDER, air, uneven=(.0, 1.), hand=(.006, .5), **k)


def _lean(c, size, lean, yaw=0.):
    co, si = math.cos(yaw), math.sin(yaw); c, b = np.asarray(c, 'f4'), np.asarray(size, 'f4')/2
    def f(P): x, y, z = (P-c-[0, 0, 0]).T; u, v, h = x*co+y*si, -x*si+y*co, P[:, 2]-c[2]; d = lean*h; return clay.smax(np.maximum(np.abs(u)-b[0]+d, np.abs(v)-b[1]+d), np.maximum(h-size[2], -h), .03)
    r = math.hypot(b[0], b[1])+abs(lean)*size[2]; return clay.Shape(f, (c[0]-r, c[1]-r, c[2]), (c[0]+r, c[1]+r, c[2]+size[2]))


def stone_block(s, c, w, d, high, z=0., lean=.05, yaw=0., course=(), crown=.5, steps=0, ribs=True, horns=False):
    """A square Dunmer mass: walls that draw in, a plinth, string courses, ribs at its corners and a stepped crown. course: heights of its strings."""
    s.b.put(_lean((*c, z-.8), (w, d, high+.8), lean, yaw), k=.0); s.b.put(_lean((*c, z-.8), (w+.5, d+.5, 1.35), .10, yaw), k=0.)
    for h in course: e = 2*lean*(h+.8); s.b.put(clay.block((*c, z+h), (w-e+.34, d-e+.34, .30), yaw, .03), k=0.)
    e = 2*lean*(high+.8); W, D = w-e, d-e; s.b.put(clay.block((*c, z+high+crown/2-.15), (W+.6, D+.6, crown), yaw, .04), k=0.); s.b.put(clay.block((*c, z+high-.35), (W+.32, D+.32, .34), yaw, .03), k=0.); s.b.dig(clay.block((*c, z+high+crown), (W-.9, D-.9, .7), yaw, .02), k=0.)
    co, si = math.cos(yaw), math.sin(yaw); at = lambda x, y: (c[0]+x*co-y*si, c[1]+x*si+y*co)
    if ribs:
        for x in (-1, 1):
            for y in (-1, 1): s.b.put(_lean((*at(x*(w/2-.30), y*(d/2-.30)), z-.8), (1.0, 1.0, high+.95), lean*.6, yaw), k=0.)
    for i in range(steps):          # the crown draws in by steps to a low dome: never a battlement
        q = 1-.27*(i+1); s.b.put(clay.block((*c, z+high+crown+.33+.62*i), ((W+.2)*q, (D+.2)*q, .72), yaw, .10), k=0.)
    if steps: q = min(W, D)*(1-.27*steps)*.46; s.b.put(clay.blob((*c, z+high+crown+.60*steps+.02), (q*max(1, W/D), q*max(1, D/W), q*.8)), k=.06); s.b.put(clay.drum(c, .16, z+high+crown+.6*steps+q*.6, z+high+crown+.6*steps+q*.8+.75, .10, .10, uneven=0., soft=.05), k=.05)
    if horns:          # the ribs run up past the crown and bend inward
        for x in (-1, 1):
            for y in (-1, 1):
                for n in range(5): f = n/4; s.b.put(clay.blob((*at(x*(W/2+.12-.55*f*f), y*(D/2+.12-.55*f*f)), z+high+crown-.3+1.5*f), (.42*(1-.62*f), .42*(1-.62*f), .52*(1-.3*f))), k=.10)
    s.m.solid((*c, z+high/2-.2), (w-lean*high, d-lean*high, high+.4), yaw); return at


def slit(s, at, a, w=.36, h=1.3, lit=True):
    """A narrow window under a pointed hood of two stones, lamplight in it."""
    o, v = rooms._out(a), rooms._out(a+math.pi/2); at = np.asarray(at, float); yaw = a+math.pi/2; s.b.put(clay.block(at+[0, 0, h/2], (w+.44, .34, h+.4), yaw, .03), k=0.); s.b.dig(clay.door(at+o*.2, yaw, w, h, 1.1), k=0.); b = at-o*.24
    s.m.quad('RcGlass', *[b-v*x*.6*w+[0, 0, z] for x, z in ((1, -.02), (-1, -.02), (-1, h), (1, h))][::-1], [(.2, .1), (.6, .1), (.6, .9), (.2, .9)], 1. if lit else .4)


def stone_door(s, at, a, w=1.5, h=2.3, deep=.75, id=None):
    """A Dunmer doorway: a round head between two square piers, a flat hood over them."""
    from houses import opening
    o, v = rooms._out(a), rooms._out(a+math.pi/2); at = np.asarray(at, float); yaw = a+math.pi/2; s.b.put(clay.block(at+[0, 0, 1.5]-o*.1, (w+1.1, 1.0, 3.3), yaw, .03), clay.block(at+[0, 0, 3.15]+o*.05, (w+1.7, 1.35, .34), yaw, .03), k=0.)
    for x in (-1, 1): s.b.put(_lean(at+v*x*(w/2+.42)+o*.25-[0, 0, .3], (.55, .75, 3.2), .03, yaw), k=0.)
    return opening(s, at+o*.40, a, w, h, deep, frame=0, id=id, k=0.)


def stone_stair(s, a, b, w=2., wall=True):
    """A straight flight of dressed steps between two points at two heights, on a solid ramp of the same stone."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = math.hypot(d[0], d[1]); n = max(2, round(d[2]/.2)); u = np.array([d[0]/L, d[1]/L, 0]); yaw = math.atan2(u[1], u[0]); m = s.m
    for i in range(n): x0 = a+u*L*i/n; h = a[2]+d[2]*(i+1)/n; c = x0+u*L/n/2; m.box(DUNMER, (*c[:2], h-.24), (L/n+.05, w, .24), yaw, .95-.1*(i % 2), skip='b')
    r = lambda P: ((P[:, 0]-a[0])*u[0]+(P[:, 1]-a[1])*u[1]); v = np.array([-u[1], u[0]])
    def body(P): t = r(P); q = (P[:, 0]-a[0])*v[0]+(P[:, 1]-a[1])*v[1]; return np.maximum(np.maximum(np.abs(q)-w/2+.02, np.maximum(t-L, -t)), np.maximum((P[:, 2]-(a[2]+d[2]*np.clip(t/L, 0, 1)-.10))*.85, a[2]-.6-P[:, 2]))
    lo, hi = np.minimum(a, b)-w, np.maximum(a, b)+w; s.b.put(clay.Shape(body, (*lo[:2], a[2]-.6), (*hi[:2], b[2])), k=0.); m.hull([p+np.r_[v, 0]*o*w/2+[0, 0, -t] for p in (a, b) for o in (-1, 1) for t in (0, .3)]+[np.r_[(b+np.r_[v, 0]*o*w/2)[:2], a[2]-.3] for o in (-1, 1)])
    if wall:
        for o in (-1, 1): p, q = a+np.r_[v, 0]*o*(w/2+.18), b+np.r_[v, 0]*o*(w/2+.18); craft.member(m, p+[0, 0, .42], q+[0, 0, .62], .34, 1.25, craft.Stock(DUNMER, {'beam0': (0., .32), 'end': (.4, .5)}, 4., 'stone'), 'beam0', col=.9, arris=.02); m.hull([e+[0, 0, t]+np.r_[v, 0]*k*.17 for e, z in ((p, .42), (q, .62)) for t in (z-.6, z+.6) for k in (-1, 1)])


def span(a, b, w=1.7, sag=.35, seed=0):
    """A timber footway between two heights: two bearers, crossways boards, roped hand-rails."""
    m = Mesh(); a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d[:2]); u = d/np.linalg.norm(d); v = np.array([-u[1], u[0], 0]); v /= np.linalg.norm(v); at = lambda t: a+d*t-np.array([0, 0, sag*4*t*(1-t)]); T = np.linspace(0, 1, max(4, round(L/1.8))+1); g = np.random.default_rng(seed)
    for k in (-1, 1):
        for t0, t1 in zip(T, T[1:]): craft.member(m, at(t0)+v*k*w*.36-[0, 0, .16], at(t1)+v*k*w*.36-[0, 0, .16], .16, .22, WOOD, 'beam0', col=.75, seed=int(t0*90), arris=.012)
        P = [at(t)+v*k*(w/2-.05) for t in T]; [works.pole(m, p-[0, 0, .25], p+[0, 0, 1.05], .05, WOOD, seed=i, sides=6) for i, p in enumerate(P)]
        for z in (.98, .55): craft.rope(m, [q+[0, 0, z-(.05 if j % 2 else 0)] for p, r in zip(P, P[1:]) for j, q in enumerate((p, (p+r)/2))]+[P[-1]+[0, 0, z]], .022, FIBRE, sides=5)
    n = round(L/.27)
    for i in range(n): t = (i+.5)/n; c = at(t)+[0, 0, -.02+g.uniform(-.008, .008)]; k = g.uniform(-.05, .05); craft.member(m, c-v*(w/2+k), c+v*(w/2-k), L/n-.02, .05, WOOD, f'board{i % 3}', col=g.uniform(.72, 1.), seed=i, arris=0., up=(0, 0, 1))
    for t0, t1 in zip(T, T[1:]): m.hull([at(t)+v*k*w/2+[0, 0, z] for t in (t0, t1) for k in (-1, 1) for z in (0, -.2)]); [m.hull([at(t)+v*k*(w/2-.05)+v*e+[0, 0, z] for t in (t0, t1) for e in (-.04, .04) for z in (0, 1.05)]) for k in (-1, 1)]
    return m


def white_arch(s, at, a, w=5., h=7.5, thick=1.1, broken=False):
    """A pale arch of the elves, tall and round-shouldered, on slender paired piers. It holds the place of the Ayleid lane's own."""
    o, v = rooms._out(a), rooms._out(a+math.pi/2); at = np.asarray(at, float); yaw = a+math.pi/2; s.b.put(clay.door(at-[0, 0, .5], yaw, w+2.4, h+1.5, thick), k=0.); s.b.dig(clay.door(at-[0, 0, .6], yaw, w, h+.6, thick+1), k=0.); s.b.dig(clay.door(at-[0, 0, .6], yaw, w+.5, h+.95, .30, low=0), k=0.) if False else None
    ring = clay.door(at-[0, 0, .5], yaw, w+.7, h+.85, thick+.34); s.b.put(clay.Shape(lambda P: np.maximum(ring(P), -clay.door(at-[0, 0, .6], yaw, w, h+.6, 9.)(P)), ring.lo, ring.hi), k=0.)
    for x in (-1, 1):
        for y in (-.4, .4): p = at+v*x*(w/2+1.45)+o*y*thick*1.6; s.b.put(clay.drum(p[:2], .32, at[2]-.5, at[2]+h*.62, .0, .10, uneven=0., soft=.03), clay.block((*p[:2], at[2]+h*.62+.12), (.95, .95, .28), yaw, .03), clay.block((*p[:2], at[2]-.1), (1., 1., .5), yaw, .03), k=0.)
        s.m.solid(at+v*x*(w/2+.7)+[0, 0, h*.4], (1.6, thick+.6, h*.8+1), yaw)
    if broken: q = clay.ragged(clay.blob(at+v*(w/2+.6)+[0, 0, h+.4], (2.4, 2.4, 2.6)), 5, .7, .3); s.b.dig(q, k=0.)


def fall(at, a, w, z0, z1, mat='RcWater'):
    """Falling water in three bent sheets. The game's own effect takes its place."""
    m = Mesh(); o, v = rooms._out(a), rooms._out(a+math.pi/2); at = np.asarray(at, float); g = np.random.default_rng(3)
    for i in range(3):
        T, X = np.linspace(0, 1, 9), np.linspace(-.5, .5, 9); P = np.array([[np.r_[at[:2], 0]+v*x*w*(1+.18*t)*(.8+.1*i)+o*(1.3*math.sqrt(t)+.2*i+.10*math.sin(9*x+4*t+i))+[0, 0, z1-(z1-z0)*t] for x in X] for t in T]); UV = np.stack(np.broadcast_arrays(X[None]*w/3+.3*i, -T[:, None]*(z1-z0)/4), -1); m.grid(mat, P, UV, .9); m.grid(mat, P-o*.02, UV, .9, back=True)
    return m


def hall(s, w=9., d=7., high=3.6):
    """The inside of a square stone hall: ribs that lean in to a flat ceiling of beams, a dais at its end. A room: rooms.Room with DUNMER walls."""
    s.b.dig(clay.block((0, 0, high/2), (w, d, high), 0, .01), k=0.); s.chambers.append(((0, 0), min(w, d)/2, 0., [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)])); s.b.rule(lambda C, n: (n[:, 2] > .9) & (C[:, 2] < .1), DUNMER, (.80, .76, .72)); s.levels |= {0.}
    for x in np.linspace(-w/2, w/2, 4)[1:-1]:
        for y in (-1, 1): s.b.put(_lean((x, y*(d/2-.12), -.1), (.62, .62, high+.2), -.05), k=0.); s.b.put(clay.block((x, y*(d/2-.15), .2), (.86, .86, .42), 0, .03), k=0.)
    for x in np.linspace(-w/2, w/2, 7)[1:-1]: craft.member(s.m, (x, -d/2-.05, high-.16), (x, d/2+.05, high-.16), .24, .30, WOOD, 'beam0', col=.62, seed=int(x*9), arris=.014); s.m.solid((x, 0, high-.16), (.24, d, .30))
    for i in range(24): q = -d/2+d*(i+.5)/24; craft.member(s.m, (-w/2-.05, q, high-.0), (w/2+.05, q, high-.0), d/24-.01, .04, WOOD, f'board{i % 4}', col=.50+.1*(i % 3), seed=i, arris=0.)
    s.b.put(clay.block((0, 0, .5), (w-.02, .001, .001), 0, 0), k=0.) if False else None; return s
