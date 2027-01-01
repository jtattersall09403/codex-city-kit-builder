"""Stormhold's three peoples in one place: square dressed stone on a shelf, a timber bridge between two shelves, a white arch behind. No stone and mud in one wall."""
import math

import numpy as np

import clay
import rooms
from stock import CHAR, CARVED, DARK, DUNMER, FIBRE, METAL, SLIP, TROD, WHITE, WOOD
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
    s.m.quad('RcSilk' if lit else 'RcGlass', *[b-v*x*.6*w+[0, 0, z] for x, z in ((1, -.02), (-1, -.02), (-1, h), (1, h))], [(.05, .2), (.27, .2), (.27, .8), (.05, .8)], 1. if lit else .4); [works.pole(s.m, b+o*.05+v*x*w-[0, 0, .02], b+o*.05+v*x*w+[0, 0, h], .012, WOOD, sides=5, seed=3, col=.35) for x in (-.17, .17)]          # oiled silk with a lamp behind it, two bars before it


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
    o, v = rooms._out(a), rooms._out(a+math.pi/2); at = np.asarray(at, float); yaw = a+math.pi/2; s.b.put(clay.door(at-[0, 0, .5], yaw, w+2.4, h+2.4, thick, point=True), k=0.); s.b.dig(clay.door(at-[0, 0, .6], yaw, w, h+.6, thick+1, point=True), k=0.); s.b.dig(clay.door(at-[0, 0, .6], yaw, w+.5, h+.95, .30, low=0), k=0.) if False else None
    ring = clay.door(at-[0, 0, .5], yaw, w+.7, h+1.15, thick+.34, point=True); outer = clay.door(at-[0, 0, .5], yaw, w+1.7, h+1.9, thick+.16, point=True); mid_ = clay.door(at-[0, 0, .5], yaw, w+1.25, h+1.55, 9., point=True); s.b.put(clay.Shape(lambda P: np.maximum(outer(P), -mid_(P)), outer.lo, outer.hi), k=0.); s.b.put(clay.Shape(lambda P: np.maximum(ring(P), -clay.door(at-[0, 0, .6], yaw, w, h+.6, 9., point=True)(P)), ring.lo, ring.hi), k=0.)
    for x in (-1, 1):
        for y in (-.4, .4): p = at+v*x*(w/2+1.45)+o*y*thick*1.6; s.b.put(clay.drum(p[:2], .32, at[2]-.5, at[2]+h*.62, .0, .10, uneven=0., soft=.03), clay.block((*p[:2], at[2]+h*.62+.12), (.95, .95, .28), yaw, .03), clay.block((*p[:2], at[2]-.1), (1., 1., .5), yaw, .03), k=0.)
        s.m.solid(at+v*x*(w/2+.7)+[0, 0, h*.4], (1.6, thick+.6, h*.8+1), yaw)
    if broken: q = clay.ragged(clay.blob(at+v*(w/2+.6)+[0, 0, h+.4], (2.4, 2.4, 2.6)), 5, .7, .3); s.b.dig(q, k=0.)


DARKER = (.17, .225, .37)          # Dunmer plaster: the pale sheet with soot and ash in it


def hall(s, w=9., d=7., high=3.6, piers=(4, 3)):
    """The inside of a square stone hall: round piers with stepped heads along its walls and in its corners, dark plaster between them over a carved band, beams and a coffered
    ceiling. A room: rooms.Room with DUNMER walls. piers: how many along its length and its depth, corners too."""
    s.b.dig(clay.block((0, 0, high/2), (w, d, high), 0, .01), k=0.); s.chambers.append(((0, 0), min(w, d)/2, 0., [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)])); s.b.rule(lambda C, n: (n[:, 2] > .9) & (C[:, 2] < .1), DUNMER, (.74, .70, .67)); s.levels |= {0.}
    X, Y = np.linspace(-w/2, w/2, piers[0]), np.linspace(-d/2, d/2, piers[1]); at = [(x, y*(d/2)) for x in X for y in (-1, 1)]+[(x*(w/2), y) for y in Y[1:-1] for x in (-1, 1)]; at = [(x*(1-.10/(w/2)), y*(1-.10/(d/2))) for x, y in at]; at = [q for q in at if not (abs(q[0]) < 1.6 and q[1] < 0)]
    for x, y in at: pier(s, (x, y), 0., high)
    flat = lambda C, n: (np.minimum(np.abs(np.abs(C[:, 0])-w/2), np.abs(np.abs(C[:, 1])-d/2)) < .05) & (np.abs(n[:, 2]) < .5) & (C[:, 2] > 1.42) & (C[:, 2] < high-.42) & (np.min([np.hypot(C[:, 0]-x, C[:, 1]-y) for x, y in at], 0) > .50); s.b.rule(flat, SLIP, lambda P, N: np.array(DARKER)*(1-.25*np.clip((P[:, 2:]-2.2)/1.4, 0, 1)))
    for z0 in (.72, high-.44):          # a course that stands proud, with running curls cut in it
        for sg in (-1, 1): s.b.put(clay.block((0, sg*d/2, z0+.31), (w, .16, .66), 0, .02), clay.block((sg*w/2, 0, z0+.31), (.16, d, .66), 0, .02), k=0.)
        for sg in (-1, 1):
            for path in ([(-w/2, sg*d/2), (w/2, sg*d/2)], [(sg*w/2, -d/2), (sg*w/2, d/2)]): s.b.band(clay.Along(path, .22), z0, .62, (.8455, 1.0), CARVED, .95)
    for x in np.linspace(-w/2, w/2, 5)[1:-1]: craft.member(s.m, (x, -d/2-.05, high-.13), (x, d/2+.05, high-.13), .30, .36, WOOD, 'beam0', col=.58, seed=int(x*9)+20, arris=.018); s.m.solid((x, 0, high-.13), (.30, d, .36))
    for y in np.linspace(-d/2, d/2, 9)[1:-1]:
        for a, b in zip(np.linspace(-w/2, w/2, 5), np.linspace(-w/2, w/2, 5)[1:]): craft.member(s.m, (a+.13, y, high-.12), (b-.13, y, high-.12), .15, .22, WOOD, 'beam1', col=.66, seed=int(a*7+y*5)+50, arris=.012)
    for a, b in zip(np.linspace(-w/2, w/2, 5), np.linspace(-w/2, w/2, 5)[1:]):          # and the small pieces between, that close each square
        for y0, y1 in zip(np.linspace(-d/2, d/2, 9), np.linspace(-d/2, d/2, 9)[1:]): craft.member(s.m, ((a+b)/2, y0+.07, high-.11), ((a+b)/2, y1-.07, high-.11), .12, .18, WOOD, 'beam1', col=.6, seed=int(a*5+y0*9)+90, arris=.010)
    for i in range(24): q = -d/2+d*(i+.5)/24; craft.member(s.m, (-w/2-.05, q, high-.035), (w/2+.05, q, high-.035), d/24-.004, .05, WOOD, f'board{i % 4}', col=.34+.06*(i % 3), seed=i, arris=0.)
    return s


def pier(s, c, z, high, r=.34):
    """A round pier of drums on a square foot, its head stepped out to carry a beam."""
    s.b.put(clay.drum(c, r, z-.1, z+high+.2, 1/60, .0, uneven=0., soft=.02), k=0.); s.b.put(clay.block((*c, z+.14), (2.5*r, 2.5*r, .34), 0, .03), clay.drum(c, r*1.18, z+.2, z+.46, 0, 0, uneven=0., soft=.05), k=0.)
    for i, q in enumerate((1.12, 1.30, 1.50)): s.b.put(clay.drum(c, r*q, z+high-.86+.17*i, z+high-.70+.17*i+(.4 if i == 2 else 0), 0, 0, uneven=0., soft=.03), k=0.)
    s.b.band(clay.Round(c, r, z+high-1.36, z+high-.94, .12), z+high-1.33, .34, (.8455, 1.0), CARVED, 1.05); [s.m.lathe(DUNMER, (*c, z+h), [(r*.96, 0), (r*1.10, .015), (r*1.15, .05), (r*1.10, .085), (r*.96, .10)], 16, .92) for h in (high-1.42, high-.98, .50)]          # a carved ring between two rolls
    s.b.chart(clay.Round(c, r, z+.3, z+high, .22)); s.m.solid((*c, z+high/2), (1.9*r, 1.9*r, high), 0)


def hood_hearth(s, at, high, w=2.5, deep=.95):
    """A broad hearth in a carved surround against the wall at the top of the room (it looks down -y): two short piers, a carved lintel, a hood that sweeps in to the ceiling."""
    x, y = at; b = s.b; b.put(clay.block((x, y-deep/2+.05, .62), (w, deep, 1.44), 0, .03), clay.block((x, y-deep/2-.05, 1.40), (w+.30, deep+.20, .22), 0, .03), clay.block((x, y-deep/2-.18, .07), (w+.2, deep+.56, .18), 0, .03), k=0.)
    for sg in (-1, 1): b.put(clay.drum((x+sg*(w/2-.10), y-deep+.02), .17, .1, 1.32, 0, 0, uneven=0., soft=.03), k=0.)
    def f(P): h = np.clip((P[:, 2]-1.5)/(high-1.5), 0, 1); k = (1-h)**2.2; return np.maximum(np.maximum(np.abs(P[:, 0]-x)-(.46+(w/2-.42)*k), np.abs(P[:, 1]-y)-(.36+(deep-.36)*k)), np.maximum(1.45-P[:, 2], P[:, 2]-high-.1))*.8
    b.put(clay.Shape(f, (x-w/2, y-deep, 1.45), (x+w/2, y+.4, high+.1)), k=.03); b.rule(lambda C, n: (np.abs(C[:, 0]-x) < w/2) & (C[:, 1] > y-deep-.02) & (C[:, 1] < y+.1) & (C[:, 2] > 1.52) & (f(C) < .03), SLIP, (.20, .26, .41)); b.band(clay.Along([(x-w/2-.15, y-deep), (x+w/2+.15, y-deep)], .30), 1.02, .27, (.862, .986), CARVED, 1.)
    b.dig(clay.door((x, y-deep/2+.1, .16), 0, 1.42, .98, deep+.5), k=0.); b.rule(lambda C, n: (np.abs(C[:, 0]-x) < .715) & (C[:, 1] > y-deep+.02) & (C[:, 1] < y+.6) & (C[:, 2] < 1.16), 'RcBrick', (.40, .34, .31)); s.fire('hearth', (x, y-deep/2+.05, .20), .9, id='hearth', light_at=[x, y-deep-.45, .9]); s.hold('hearth', 'hearth', (x, y-deep/2), math.pi, (w+.3, deep+.35, 1.7)); s.m.solid((x, y-deep/2+.05, high/2), (w-.3, deep-.2, high)); s.soot.append((x, y-deep, 1.2, .5))
    import houses
    houses.rim(s.framed((0, -1, 0)), (x, y-deep-.03, .17), -math.pi/2, 1.50, 1.03, .062, DUNMER, .95, True, 3); houses.rim(s.framed((0, -1, 0)), (x, y-deep-.03, .17), -math.pi/2, 1.76, 1.17, .040, DUNMER, .80, True, 5)          # two rolls round the arch
    K = [(1-h_)**2.2 for h_ in np.linspace(.01, .97, 12)]; stone_ = craft.Stock(DUNMER, {'beam0': (0., .32), 'end': (.4, .5)}, 4., 'stone')
    for sg in (-1, 1):
        L = [np.array([x+sg*(.46+(w/2-.42)*q-.03), y-(.36+(deep-.36)*q)-.02, 1.5+(high-1.5)*h_]) for q, h_ in zip(K, np.linspace(.01, .97, 12))]; [craft.member(s.m, p0, p1, .10, .09, stone_, 'beam0', col=.8, seed=i_, arris=.02) for i_, (p0, p1) in enumerate(zip(L, L[1:]))]; b.put(clay.block((x+sg*(w/2-.02), y-deep-.10, 1.20), (.26, .26, .26), 0, .03), clay.block((x+sg*(w/2-.02), y-deep-.14, 1.32), (.34, .36, .12), 0, .03), k=0.)
    s.m.lathe(DUNMER, (x, y-.80, 2.02), [(.001, .0)], 3, 1.) if False else None; b.band(clay.Along([(x-w/2-.2, y-deep+.1), (x+w/2+.2, y-deep+.1)], .50), 1.62, .30, (.8455, 1.0), CARVED, 1.1); b.band(clay.Along([(x-w/2, y-deep*.62), (x+w/2, y-deep*.62)], .50), 2.42, .30, (.8455, 1.0), CARVED, .9, where=lambda C, n: np.abs(C[:, 0]-x) < .47)
    import living; s.fit.add(living.embers(.44, 11, 40), (x, y-deep/2+.02, .17)); [craft.rope(s.fit, [(x+sg*.46, y-deep/2-.16, .17), (x+sg*.46, y-deep/2-.16, .42), (x+sg*.46, y-deep/2-.13, .27), (x+sg*.46, y-deep/2+.26, .27)], .018, METAL, 'bar', sides=7, col=.6, tail=False) for sg in (-1, 1)]; [works.pole(s.fit, (x-.50+.04*i, y-deep/2+dy, z_), (x+.46-.05*i, y-deep/2+dy+.03, z_+.02), r_, CHAR, sides=9, seed=i+40, col=.7+.3*(i % 2)) for i, (dy, z_, r_) in enumerate(((-.10, .33, .062), (.06, .33, .055), (.17, .32, .05), (-.02, .43, .052)))]


def shrine(s, at, a, z=.98, w=.86, h=1.15):
    """The household's dead: a deep round-headed niche in the plaster with a shelf, a red cloth over its edge, an urn and two candles."""
    from stock import DYES
    import yard
    o = rooms._out(a); v = rooms._out(a+math.pi/2); p = np.r_[np.asarray(at, float), z]; yaw = a-math.pi/2; s.b.put(clay.door(p-o*.02-[0, 0, .10], yaw, w+.40, h+.34, .26, low=.0), clay.block(p-o*.12-[0, 0, .12], (w+.62, .46, .16), yaw, .03), k=0.); s.b.dig(clay.door(p+o*.2, yaw, w, h, .8), k=0.); s.b.flat(clay.block(p+o*.2-[0, 0, .05], (w+.1, .75, .1), yaw, .0), cut=True, k=0.); s.levels |= {z}
    yard.hang(s.m, p-o*.32-v*(w/2+.12)-[0, 0, .05], p-o*.32+v*(w/2+.12)-[0, 0, .05], .52, 'red', 5, .03, .06); s.hold('shrine', 'top', p+o*.14, a+math.pi/2, (w-.1, .42, .02), z)
    for sg in (-1, 1): s.fire('candle', p-o*.12+v*sg*.33+[0, 0, .0], id=f'shrine-{sg+1}')
    A, R = np.linspace(-.12, math.pi+.12, 55), np.linspace(.05, 1., 6); q0 = p+o*.36+[0, 0, .16]; G = np.array([[q0+v*(w*.47*r_*math.cos(t))+[0, 0, (h-.20)*r_*max(math.sin(t), -.1)]-o*(.02+.075*r_*abs(math.sin(4.5*t))+.05*r_**2) for t in A] for r_ in R]); f_ = np.cross(G[2, 21]-G[2, 20], G[3, 20]-G[2, 20]) @ -o < 0; s.m.grid(DUNMER, G, np.stack((G @ v/4, G[..., 2]/4), -1), np.linspace(.45, .95, 6)[:, None, None]*np.ones((6, 55, 3)), True, flip=f_)          # the back is a shell


def silk_lantern(s, at, top, colour='amber', seed=0, r=.17):
    """A Dunmer lantern of oiled silk on hoops, hung by a cord from a beam. Tried: the paper lantern, held: it comes in one colour. colour: amber, red or blue."""
    c = dict(amber=(1., .66, .30), red=(1., .22, .14), blue=(.40, .56, 1.))[colour]; at = np.asarray(at, float); h = r*(2.3 if seed % 2 else 1.5); prof = [(r*.42, 0), (r*.86, h*.16), (r, h*.42), (r*.97, h*.62), (r*.72, h*.88), (r*.40, h)]; t = Mesh(); t.lathe('RcSilk', at, prof, 12, 1.); [s.m._put('RcSilk', P, np.stack(((dict(amber=0, red=1, blue=2)[colour]+.06+.88*np.abs((U[..., 0]*1.0) % 2-1))/3, np.clip((P[..., 2]-at[2])/h, .02, .98)), -1), C, N) for P, U, C, N in t.parts['RcSilk']]
    for q, z in ((.44, 0), (.42, h)): s.m.lathe(WOOD.mat, at+[0, 0, z-.012], [(r*q*.3, 0), (r*(q+.06), 0), (r*(q+.06), .025), (r*q*.3, .025)], 10, .5)
    [s.m.lathe(WOOD.mat, at+[0, 0, h*t-.004], [(r*k*.98, 0), (r*k*1.035, .004), (r*k*.98, .008)], 12, .4) for t, k in ((.16, .86), (.34, .97), (.52, .99), (.70, .92))]; craft.rope(s.m, [at+[0, 0, h], (*at[:2], top)], .009, FIBRE, sides=5, tail=False); s.fires.append(dict(kind='lantern', at=[round(float(q), 3) for q in at+[0, 0, h*.5]], light=seed == 0 or colour == 'blue', fixture='built in', id=f'silk-{seed}', colour=[round(v, 2) for v in c], shadow=seed == 0, **({'strength': .28 if colour == 'red' else .5} if colour != 'amber' else {})))
