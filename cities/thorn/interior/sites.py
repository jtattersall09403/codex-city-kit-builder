"""Where a building of Thorn is not simply storeys of rooms: tall halls, galleries over a hall, domed shrines
on piers, and the inner walls that cut a large storey into rooms people would live in.

FORM is by lot. ROOMS gives the largest floor a storey may keep before it is divided, (ground, upper), by building.
"""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, LineString, Point, box
from lite.rooms import Room, Hole, ring_of, biggest

FORM = {'SaintRoris.0': 'dome', 'ConclaveOne.0': 'dome', 'StoneMarket.0': 'tall', 'Nine.0': 'tall', 'Ulvarys.0': 'gallery', 'MerchantHall.0': 'gallery', 'ThornPalace.0': 'gallery'}
SPLIT = {'Votives.0'}          # lots whose outline has a waist too thin to walk through: the room is the part with the door
SHUT = {'Canal06.0.2'}          # storeys kept shut: the room below is too small for a stair up, a stair down and a way between them
ROOMS = {None: (72, 46), 'StoneMarket': (999, 999), 'Nine': (999, 60), 'ThornPalace': (330, 130), 'Ulvarys': (200, 90), 'MerchantHall': (200, 90), 'Votives': (999, 999), 'SaintRoris': (999, 999), 'ConclaveOne': (999, 999), 'WestForge': (90, 50), 'DockTavern': (90, 34), 'TwoLanterns': (72, 40), 'OldKeep': (100, 60), 'SaintRorisReturn1': (80, 55), 'TearFactors': (60, 30)}


def dome(r):
    """Dome on a ring of piers in the widest part of the room; the corners stay low, as side bays."""
    c = sh.maximum_inscribed_circle(r.poly); R = min(c.length-.12, 2.9); o = np.array(c.coords[0]); door = next((r.spot(i, h.s) for i in range(r.n) for h in r.holes[i] if h.kind == 'door'), o+[1, 0]); v = door-o; a0 = math.atan2(v[1], v[0])+math.pi/8
    r.info['dome'] = dict(at=o, R=R, spring=3.35, cap=2.05, top=r.h-.2, turn=a0)
    r.info['piers'] = [o+R*np.array([math.cos(a0+k*math.pi/4), math.sin(a0+k*math.pi/4)]) for k in range(8)]


def gallery(lo, up, least=2.0):
    """An opening in the upper floor over the hall, as large a rectangle as leaves a walk all round."""
    P = up.poly; ax = _long(P); w = np.array([-ax[1], ax[0]]); bad = sh.union_all([s.well.buffer(1.25) for s in up.info.get('below', [])]+[s.area.buffer(1.0) for s in lo.stairs]+[s.area.buffer(1.2) for s in up.stairs]) if lo.stairs else Polygon(); g = P.buffer(-least)-bad; best = (0, None); x0, y0, x1, y1 = g.bounds
    for x in np.linspace(x0, x1, 15):
        for y in np.linspace(y0, y1, 15):
            for a in np.arange(1.5, 7.1, .5):
                for b in np.arange(1.2, 3.1, .3):
                    if a*b*4 <= best[0]: continue
                    q = Polygon([np.array([x, y])+ax*i*a+w*j*b for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    if g.contains(q): best = (a*b*4, q)
    if best[1] is None: return
    v = best[1]; up.info['void'] = [v]; up.wells.append(v); k = lo.info.get('well'); lo.info['well'] = v if k is None else k | v; lo.info['open'] = v
    c = ring_of(v); n = []
    for a, b in zip(c, np.roll(c, -1, 0)):
        L = math.dist(a, b); k = max(1, round(L/4.2)); o = (b-a)/L; o = np.array([o[1], -o[0]])*.24; n += [a+(b-a)*t/k+o for t in range(k)]
    lo.info['piers'] = n


def _long(P): q = ring_of(P.minimum_rotated_rectangle); d = [q[1]-q[0], q[2]-q[1]]; d = max(d, key=lambda v: np.hypot(*v)); return d/np.hypot(*d)


def divide(r, most, t=.22):
    """Cut a room in two with an inner wall and an opening in it, until no part is larger than most."""
    if r.poly.area <= most or r.info.get('dome') or r.info.get('open') is not None or r.info.get('void'): return [r]
    P = r.poly; ax = _long(P); keep = sh.union_all([q.buffer(.1) for q in r.solid]+[s.area.buffer(1.0) for s in r.stairs]+[s.well.buffer(1.0) for s in r.info.get('below', [])]+[Point(s.foot).buffer(.7) for s in r.stairs]+[Point(r.spot(i, h.s)).buffer(h.w/2+.3) for i in range(r.n) for h in r.holes[i]]); best = None; dirs = [np.array([-ax[1], ax[0]]), ax]+[r.inward(i) for i in range(r.n) if r.length(i) > 3]
    for d in dirs:
        e = np.array([d[1], -d[0]]); s = r.ring @ e
        for x in np.linspace(s.min()+1.5, s.max()-1.5, 21):
            if x < s.min()+1.5: continue
            o = e*x; line = LineString([o-d*900, o+d*900]); c = line & P
            if c.geom_type != 'LineString' or c.length < 1.8 or c.intersects(keep): continue
            far = lambda sg: Polygon([o-d*900+e*sg*t/2, o+d*900+e*sg*t/2, o+d*900+e*sg*900, o-d*900+e*sg*900]); A, B = P & far(1), P & far(-1)
            if A.geom_type != 'Polygon' or B.geom_type != 'Polygon': continue
            k = min(A.area, B.area)/P.area
            if k < .27 or min(A.area, B.area) < 11: continue
            q = np.array(c.coords); u = (q[1]-q[0])/np.hypot(*(q[1]-q[0])); sq = max(abs(u @ ((b-a)/np.hypot(*(b-a)))) for a, b in (r.ends(i) for i in range(r.n)) if min(LineString([a, b]).distance(Point(q[0])), LineString([a, b]).distance(Point(q[1]))) < .02)
            cost = c.length*.35-3*k+2.5*sq
            if best is None or cost < best[0]: best = (cost, A, B, q, e)
    if best is None: return [r]
    _, A, B, q, e = best; out = []
    main = A if any(A.contains(Point(p).buffer(.01)) or A.distance(Point(p)) < .05 for p in _anchor(r)) else B; other = B if main is A else A
    for k, g in enumerate((main, other)):
        ring = ring_of(sh.remove_repeated_points(g, .03)); src = []; n = Room(r.id if k == 0 else _next(r.id), ring, [-1]*len(ring), r.z, r.h, r.lot, r.level); n.kind = []; old = []
        for i in range(n.n):
            a, b = n.ends(i); m = (a+b)/2; j = min(range(r.n), key=lambda j: LineString(r.ends(j)).distance(Point(m))); inner = LineString(r.ends(j)).distance(Point(m)) > .03; old.append(None if inner else j); n.src[i] = -1 if inner else r.src[j]; n.kind.append('inner' if inner else r.kind[j])
        for x in ('style', 'top', 'roof', 'wall', 'lotdata', 'building'): setattr(n, x, getattr(r, x))
        for i, j in enumerate(old):
            if j is None: continue
            for h in r.holes[j]:
                p = r.spot(j, h.s); s = n.s_of(i, p)
                if -.01 < s < n.length(i)+.01: n.holes[i].append(Hole(h.kind, s, h.w, h.h0, h.t, h.depth, h.ref, dict(h.data)))
            for a, b, what in r.claims[j]:
                x = sorted((n.s_of(i, r.spot(j, a)), n.s_of(i, r.spot(j, b))))
                if x[1] > 0 and x[0] < n.length(i): n.claim(i, *x, what)
        n.solid = [x for x in r.solid if g.buffer(.02).intersects(x)]; n.stairs = [s for s in r.stairs if g.buffer(.05).contains(s.area.representative_point())]; n.wells = [w for w in r.wells if g.buffer(.05).contains(w.representative_point())]
        lo = [s for s in r.info.get('below', []) if g.buffer(.05).contains(s.well.representative_point())]
        if lo: n.info['below'] = lo
        if r.info.get('well') is not None and g.buffer(.05).contains(r.info['well'].representative_point()): n.info['well'] = r.info['well']
        for T, i, s, w, up_, c in r.info.get('steps', []):
            p = r.spot(i, s)
            for x, j in enumerate(old):
                if j == i and 0 < n.s_of(x, p) < n.length(x): n.info.setdefault('steps', []).append((T, x, n.s_of(x, p), w, up_, c))
        if r.info.get('fault'): n.info['fault'] = r.info['fault']; r.info['fault'] = []
        out.append(n)
    a, b = out; L = np.hypot(*(q[1]-q[0])); w = 1.5 if L > 5 else 1.25 if L > 3 else 1.05; ok = None                # the opening, clear of whatever stands by the wall
    busy = sh.union_all([x for n in out for x in [*n.solid, *[s.area for s in n.stairs], *n.wells]]) if any(n.solid or n.stairs or n.wells for n in out) else Polygon()
    for f in (.5, .4, .6, .3, .7, .22, .78):
        p = q[0]+(q[1]-q[0])*f
        if not w/2+.2 < L*f < L-w/2-.2: continue
        if ok is None or busy.distance(Point(p)) > ok[0]+.4: ok = (busy.distance(Point(p)), p)
    for x, y in ((a, b), (b, a)):
        i = min((i for i in range(x.n) if x.kind[i] == 'inner' and x.length(i) > w+.1), key=lambda i: sh.LineString(x.ends(i)).distance(sh.Point(ok[1]))); s = x.s_of(i, ok[1]); x.holes[i].append(Hole('link', s, w, 0., min(2.3, x.h-.35), t/2, y.id, dict(rise=0.))); x.claim(i, s-w/2-.15, s+w/2+.15, 'link'); x.solid.append(Polygon([x.spot(i, s-w/2), x.spot(i, s+w/2), x.spot(i, s+w/2, .8), x.spot(i, s-w/2, .8)]))
    return divide(a, most)+divide(b, most)


_n = {}
def _next(id): base = id.rstrip('bcdefgh'); _n[base] = _n.get(base, 0)+1; return base+'bcdefgh'[_n[base]-1]
def _anchor(r):
    d = [r.spot(i, h.s, .3) for i in range(r.n) for h in r.holes[i] if h.kind == 'door']; return d or [s.head for s in r.info.get('below', [])] or [s.foot for s in r.stairs] or [r.spot(i, h.s, .3) for i in range(r.n) for h in r.holes[i] if h.kind == 'link'][:1] or [r.poly.representative_point().coords[0]]
