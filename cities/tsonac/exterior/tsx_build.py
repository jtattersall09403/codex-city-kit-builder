"""Raise Tsonac: every plot, the ground, the pyramid, the Hist ring, the quay and the gates, as placed meshes.

`city(lod)` returns {name: Mesh} in local metres plus a record of doors, windows, lamps and reserves.
"""
import sys
from math import pi, hypot, atan2, cos, sin, ceil, floor as ifloor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
for p in ('kits/core', 'kits/arnesian'):
    sys.path.insert(0, str(HERE.parents[2] / p))
from shapely import Polygon, Point, LineString, box, unary_union, STRtree
from shapely.geometry.polygon import orient
from lean import Mesh, axes, Z
import sleeper_kit as K
from sleeper_kit import Edge, STONE1, STONE2, CAP
from sleeper_maps import TRIM, CARVE
import tsx_levels as L
import tsx_program as prog

P = prog.P
PORCH = ('porch', 'shop', 'open')
G = L.Ground()
QUAY_EDGE = 50.


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def parts(g):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .02]


# -- the land around the city -------------------------------------------------------------------------------------
CITY = G.city
GATES = {'WestWay': ((-30, 48), L.GATE), 'ThornCauseway': ((12, -44), L.MARKET)}
# roads leave the gates over ground of our own shaping: points and heights
ROADS = [LineString([(-30, 47, L.GATE), (-30, 51.5, L.GATE), (-34, 57, 11.6), (-43, 57, 10.2), (-53, 48, 9.2), (-60, 34, 8.4), (-66, 24, 7.6)]),
         LineString([(12, -43, L.MARKET), (12, -48, L.MARKET), (14, -56, 5.2), (22, -64, 5.0), (40, -68, 3.6)])]


def edge_height(x, y):
    """What the ground outside should meet at the nearest city wall."""
    if y < -32 and x < 12:
        return 7.2
    if y > 40 or x < -45:
        return 7.4 if y > 10 else 5.2
    return 6.4


def land(x, y):
    """Height of the finished ground outside the walls, and hidden under the city."""
    q = Point(x, y)
    nat = G.natural(x, y).item()
    if CITY.contains(q):
        p = G.piece(x, y)
        if p:
            if p.space == 'BankApron':
                return min(nat, .3)
            return min(p.slope(x, y), p.height(x, y)) - .45
        for k, g in G.plots.items():
            if g.covers(q):
                return P[k]['floor'] - .6
        near = min(G.pieces, key=lambda p: p.area.distance(q))
        return near.slope(x, y) - 1.2 if L.RING[2] < hypot(x - L.RING[0], y) else L.LOW - .35
    d = CITY.exterior.distance(q)
    east = x > 45 or (y < -12 and x > 21)
    if east and nat < 3:
        out = nat
    else:
        e = edge_height(x, y)
        out = max(nat, e - .85 * d) if not (x > 21 and y < 32) else nat
        out = min(out, e + max(0, d - 1.0) * .55) if out > e else out
    for r in ROADS:
        s = r.project(q)
        dd = r.distance(q)
        if dd < 9:
            h = r.interpolate(s).z
            t = min(1, max(0, (dd - 2.6) / 6.0))
            t = t * t * (3 - 2 * t)
            out = h * (1 - t) + out * t
    return out


# -- adjacency ----------------------------------------------------------------------------------------------------
_names = [('plot', k, g) for k, g in G.plots.items()] + [('ground', i, p.area) for i, p in enumerate(G.pieces)]
_tree = STRtree([n[2] for n in _names])
_verts = np.array([c[:2] for n in _names for c in n[2].exterior.coords])


def neighbour(x, y, skip=None):
    q = Point(x, y)
    for i in _tree.query(q, predicate='intersects'):
        if _names[i][:2] != skip:
            return _names[i][:2]
    return None


class Run:
    """A straight stretch of a boundary facing one neighbour."""

    def __init__(self, a, b, kind, who, zs):
        self.e, self.kind, self.who, self.zs = Edge(a, b), kind, who, zs


def runs(poly, skip):
    """Split a boundary where its neighbour changes, then join stretches that face the same public space."""
    c = np.array(orient(poly).exterior.coords)[:-1, :2]
    out = []
    n = len(c)
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]
        d = b - a
        ln = hypot(*d)
        if ln < .02:
            continue
        d /= ln
        w = np.array((d[1], -d[0]))
        rel = _verts - a
        t = rel @ d
        on = t[(np.abs(rel @ w) < .03) & (t > .05) & (t < ln - .05)]
        cuts = [0, *sorted(set(np.round(on, 3))), ln]
        segs = []
        for s, e in zip(cuts, cuts[1:]):
            if e - s < .04:
                continue
            m = a + d * (s + e) / 2 + w * .12
            nb = neighbour(*m, skip)
            if nb is None:
                key, zs = ('out', None), [land(*(a + d * v + w * 1.2)) for v in np.linspace(s, e, 5)]
            elif nb[0] == 'plot':
                key, zs = ('plot', nb[1]), []
            else:
                p = G.pieces[nb[1]]
                key, zs = ('space', p.space), [p.height(*(a + d * v + w * .12)) for v in np.linspace(s + .02, e - .02, max(3, int((e - s) / .4)))]
            if segs and segs[-1][2] == key:
                segs[-1] = (segs[-1][0], e, key, segs[-1][3] + zs, segs[-1][4] + [(s, e, min(zs) if zs else 0, max(zs) if zs else 0)])
            else:
                segs.append((s, e, key, zs, [(s, e, min(zs) if zs else 0, max(zs) if zs else 0)]))
        for s, e, key, zs, sub in segs:
            r = Run(a + d * s, a + d * e, *key, zs)
            r.sub = [(x0 - s, x1 - s, lo, hi) for x0, x1, lo, hi in sub]
            r.first, r.last = s < .01, e > ln - .01
            # convexity at both ends of the whole edge
            pa, nb = c[i - 1], c[(i + 2) % n]
            r.convex0 = r.first and cross2(a - pa, d) > .05 * hypot(*(a - pa))
            r.convex1 = r.last and cross2(d, nb - b) > .05 * hypot(*(nb - b))
            out.append(r)
    return out


def local(r, x):
    """Lowest and highest street height over a small width of a run."""
    lo = [s for s in r.sub if s[0] - .3 <= x <= s[1] + .3]
    return (min(s[2] for s in lo), max(s[3] for s in lo)) if lo else (min(r.zs), max(r.zs))


# -- houses --------------------------------------------------------------------------------------------------------
class City:
    def __init__(self, lod=0):
        self.lod = lod
        self.mesh = {}
        self.doors, self.windows, self.lamps, self.reserve = [], [], [], []
        self.plans = {}

    def new(self, name):
        self.mesh[name] = Mesh(name, self.lod)
        return self.mesh[name]


def find_front(name, space):
    return P[name]['fronts'].get(space, dict(kind='wall'))


def quoins(m, E, x, z0, z1, side):
    """Alternating corner stones, a finger proud of both faces."""
    if m.lod or z1 - z0 < 1.2:
        return
    n = max(2, round((z1 - z0) / .44))
    for i in range(n):
        w = .62 if i % 2 else .40
        h = (z1 - z0) / n
        m.block('trim', E.at(x + side * (w / 2 - .035) * -1, .40 / 2 - .035, z0 + h * i), E.A, (w, .40, h - .006), STONE1, .022, .012, 'bdu' + ('r' if side < 0 else 'l'),
                rgb=np.full(3, m.r.uniform(.88, 1.08)))


def openings(m, city, name, E, zfoot, zceil, floor, door=None, windows=True, shop=False, avoid=(), leafs=None, y=0., top=None, dwell=True):
    """Lay out one wall: its door where the plan wants it, windows or counters in what is left."""
    out = []
    if door is not None:
        d = float((np.array(door[0]) - E.a) @ E.d)
        d = min(E.len - 1.05, max(1.05, d))
        out.append((d - K.DOOR[0] / 2, d + K.DOOR[0] / 2, door[1], door[1] + K.DOOR[1], 'door', door[2]))
    if shop:
        n = max(1, int(E.len / 3.3))
        for i in range(n):
            x = E.len * (i + .5) / n
            w = min(2.3, E.len / n - .8)
            if w > 1 and all(x + w / 2 + .5 < o[0] or x - w / 2 - .5 > o[1] for o in out):
                out.append((x - w / 2, x + w / 2, zfoot + .98, min(zfoot + 2.45, zceil - .25), 'shop'))
    elif windows and E.len > 1.9:
        n = max(1, round(E.len / 3.3))
        levels = []
        for f in ([floor] if zfoot > floor - 2.7 else [zfoot, floor]):
            s = max(f, zfoot) + 1.32
            if s + 1.25 < zceil:
                levels.append(s)
        if zceil - levels[-1] > 4.3 if levels else False:
            levels.append(levels[-1] + 2.9)
        for s in levels:
            for i in range(n):
                x = E.len * (i + .5) / n
                w, h = .72, .92
                if x - w / 2 < .5 or x + w / 2 > E.len - .5:
                    continue
                if all(x + w / 2 + .42 < o[0] or x - w / 2 - .42 > o[1] or s > o[3] + .5 for o in out) and all(abs(x - a) > .9 for a in avoid):
                    out.append((x - w / 2, x + w / 2, s, s + h, 'window'))
    return out


def fill(m, city, name, E, out):
    for o in out:
        x, w = (o[0] + o[1]) / 2, o[1] - o[0]
        if o[4] == 'door':
            K.door(m, E, x, o[2], city.doors, o[5])
        elif o[4] == 'window':
            K.window(m, E, x, o[2], w, o[3] - o[2])
            city.windows.append(dict(building=name, pos=E.at(x, 0, o[2]).round(3).tolist(), size=[round(w, 2), round(o[3] - o[2], 2)], yaw=E.yaw))
        elif o[4] == 'shop':
            K.course(m, E, o[0] - .22, o[1] + .22, o[2] - .16, .16, .34, .8, CAP, (1.2, 2.6), '', jit=.006)
            K.frame(m, E, x, o[2] + .02, w, o[3] - o[2], 'window')
            # shelves of the shop glimpsed behind the counter, warm and dim
            q = [E.at(o[0], .42, o[2]), E.at(o[1], .42, o[2]), E.at(o[1], .42, o[3]), E.at(o[0], .42, o[3])]
            a, b = K.WOOD['weave']
            m.poly('wood', q, [(0, b / 2), (w / 2, b / 2), (w / 2, a / 2), (0, a / 2)], E.A @ (0, -1, 0), .55)
            city.windows.append(dict(building=name, pos=E.at(x, 0, o[2]).round(3).tolist(), size=[round(w, 2), round(o[3] - o[2], 2)], yaw=E.yaw, counter=True))


def house(city, name):
    p = P[name]
    poly = orient(G.plots[name])
    m = city.new(name)
    F, R = p['floor'], p['roof']
    m.tint = np.array((1, 1, 1.)) * m.r.uniform(.93, 1.05) * np.array((1 + m.r.uniform(-.02, .03), 1, 1 - m.r.uniform(-.01, .04)))
    rs = runs(poly, ('plot', name))
    # porches are cut out of the solid
    zones, fronts = [], []
    for r in rs:
        f = find_front(name, r.who) if r.kind == 'space' else dict(kind='wall')
        r.f = f
        flat = r.kind == 'space' and max(r.zs) - min(r.zs) < .4
        r.porch = f['kind'] in PORCH and r.e.len > 2.3 and flat
        if r.porch:
            fl = min(r.zs) if f.get('low') else F
            e = r.e
            q = Polygon([e.at(-.02, -.02)[:2], e.at(e.len + .02, -.02)[:2], e.at(e.len + .02, f['depth'])[:2], e.at(-.02, f['depth'])[:2]])
            zones.append((q.intersection(poly), r, fl))
            fronts.append(r)
    zone = unary_union([z[0] for z in zones]) if zones else Polygon()
    body = poly.difference(zone.buffer(.001))
    body = [orient(g) for g in parts(body) if g.area > 5]
    zone = poly.difference(unary_union(body)) if body else poly
    zone = zone.buffer(-.01).buffer(.01)
    city.plans[name] = dict(body=body, zones=zones, runs=rs, poly=poly)
    under = R - K.CORNICE - K.FRIEZE - K.FILLET
    door_done = False

    def leaf(r_or_e, front):
        d = front.get('door')
        return d
    # outside faces
    for i, r in enumerate(rs):
        E = r.e
        if r.kind == 'plot':
            other = P[r.who]
            low = other['roof']
            if low < R - .25:
                h = R - low
                if h > 1.4:
                    K.wall(m, E, low - .2, R - (K.CORNICE if h > 1.4 else 0), foot=low)
                    K.crown(m, E, R, frieze='fret' if h < 3 else 'frieze', ext0=r.convex0, ext1=r.convex1)
                else:
                    K.wall(m, E, low - .2, R, foot=low)
                K.parapet(m, E, R)
            elif low < R + .25 and name < r.who:
                K.parapet(m, E, R, h=.30, posts=False)
            continue
        zlo = min(r.zs)
        ext = (r.convex0, r.convex1)
        if r.porch:
            fl = min(r.zs) if r.f.get('low') else F
            K.beam(m, E, R if not r.f.get('low') or R - fl < 6.2 else fl + 4.2, 0, E.len, ext0=ext[0], ext1=ext[1])
            r.beam = R if not r.f.get('low') or R - fl < 6.2 else fl + 4.2
            n = max(1, round(E.len / 3.7))
            w = .84 if E.len / n > 2.6 else .7
            for j in range(n + 1):
                x = .42 + (E.len - .84) * j / n
                K.pier(m, E.at(x, .42, zlo - .05), E.A, r.beam - K.CORNICE - K.FRIEZE - K.FILLET - zlo + .05, w, carved=('pierA' if (j + i) % 2 else 'pierB') if E.len > 7 else None)
            if fl - zlo > .05:
                K.course(m, E, 0, E.len, zlo - .1, fl - zlo + .1, .12, .8, CAP, (1.0, 1.9), 'bd')
            if r.beam < R - 1:      # upper wall set over a low porch
                K.wall(m, E, r.beam, R - K.CORNICE, openings(m, city, name, E, r.beam, R - 1.2, r.beam - .2), foot=r.beam)
                ups = openings(m, city, name, E, r.beam, R - 1.2, r.beam - .2)
                fill(m, city, name, E, ups)
                K.crown(m, E, R, ext0=ext[0], ext1=ext[1], frieze='fret')
            for j in range(n):
                if j % 2 == 0 or n < 3:
                    x = .42 + (E.len - .84) * (j + .5) / n
                    city.lamps.append(dict(building=name, pos=E.at(x, 1.1, r.beam - 1.55).round(3).tolist(), kind='lantern'))
        else:
            z0 = zlo - (1.5 if r.kind == 'out' else .35)
            foot = zlo
            sp = r.f
            blank = sp['kind'] == 'blank' or r.kind == 'out'
            d = None
            if sp.get('door'):
                q = np.array(sp['door'])
                t = (q - E.a) @ E.d
                if abs((q - E.a) @ np.array((E.d[1], -E.d[0]))) < .7 and .6 < t < E.len - .6:
                    zz = local(r, t)[1]
                    d = (q, sp.get('sill', zz) + .02, name)
            top = R - K.CORNICE
            hi = max(r.zs) if r.kind == 'space' else F
            ops = [] if blank and d is None else openings(m, city, name, E, hi if r.kind == 'space' else F, under - .1, F, d, windows=not blank)
            if sp.get('door2'):
                q = np.array(sp['door2']); t = float((q - E.a) @ E.d)
                if .8 < t < E.len - .8 and abs((q - E.a) @ np.array((E.d[1], -E.d[0]))) < .7:
                    z = local(r, t)[1] + .02
                    ops = [o for o in ops if o[1] < t - 1.1 or o[0] > t + 1.1] + [(t - .62, t + .62, z, z + 2.36, 'door', name)]
            if r.kind == 'out' and E.len > 5:
                ops = openings(m, city, name, E, max(F, land(*E.at(E.len / 2, -1.5)[:2]) + .8), under - .1, F, None)
            # only a wall tall enough takes the painted band
            tall = R - max(r.zs) > 2.0
            K.wall(m, E, z0, top if tall else R, ops, foot=foot, mat='wall', wet=zlo + .1 if zlo < 2.5 else None)
            fill(m, city, name, E, ops)
            if tall:
                K.crown(m, E, R, ext0=ext[0], ext1=ext[1])
            # plinth stones, broken at doors and following the street
            for x0, x1, lo, hh in r.sub if r.kind == 'space' else [(0, E.len, zlo, zlo)]:
                if hh - lo > .4 or r.kind == 'out':
                    continue
                xs = [x0]
                for o in sorted(ops):
                    if o[4] == 'door' and x0 < o[0] < x1:
                        xs += [o[0] - .42, o[1] + .42]
                xs.append(x1)
                for a, b in zip(xs[::2], xs[1::2]):
                    K.course(m, E, a, b, lo - .06, K.PLINTH + .06, .09, .3, STONE2, (.6, 1.2), 'bd')
            for flag, x, s in ((ext[0], 0, -1), (ext[1], E.len, 1)):
                if flag:
                    quoins(m, E, x, zlo + .3, R - 1.15, s)
            if r.kind == 'out' and F - zlo > 1.5 and E.len > 4 and not city.lod == 2:
                buttresses(m, E, zlo, F + .6)
            m.hit(E.at(E.len / 2, .25, (z0 + R) / 2), (E.len, .5, R - z0), axes=E.A)
        K.parapet(m, E, R)
    # inside a porch: back walls, returns, floor, ceiling
    for g in body:
        c = np.array(g.exterior.coords)
        for a, b in zip(c, c[1:]):
            if hypot(*(b - a)) < .05:
                continue
            mid = (a + b) / 2
            E = Edge(a, b)
            if poly.exterior.distance(Point(mid)) < .03:
                continue
            near = min(zones, key=lambda z: z[0].distance(Point(*(E.at(E.len / 2, -.1)[:2]))))
            r, fl = near[1], near[2]
            f = r.f
            d = None
            if f.get('door'):
                q = np.array(f['door'])
                off = abs((q - E.a) @ np.array((E.d[1], -E.d[0])))
                t = float((q - E.a) @ E.d)
                if 0 < t < E.len and off < f['depth'] + 1 and abs(E.d @ r.e.d) > .8:
                    d = (q, fl + .02, name)
            if p.get('door_at'):
                q = np.array(p['door_at']); t = float((q - E.a) @ E.d)
                if .8 < t < E.len - .8 and not any(o['name'] == name for o in city.doors):
                    d = (q, fl + .02, name)
            R2 = getattr(r, 'beam', R)
            ops = openings(m, city, name, E, fl, R2 - 1.05, fl, d, shop=f['kind'] == 'shop', windows=True)
            K.wall(m, E, fl - .1, R2 - .3, ops, foot=fl)
            fill(m, city, name, E, ops)
            m.hit(E.at(E.len / 2, .25, (fl + R2) / 2), (E.len, .5, R2 - fl), axes=E.A)
    for q, r, fl in zones:
        c = np.array(orient(q).exterior.coords)
        R2 = getattr(r, 'beam', R)
        for a, b in zip(c, c[1:]):
            if hypot(*(b - a)) < .3:
                continue
            mid = (a + b) / 2
            if poly.exterior.distance(Point(mid)) > .05:
                continue
            if any(LineString([z.e.a, z.e.b]).distance(Point(mid)) < .06 for z in fronts):
                continue
            E = Edge(b, a)          # looks inward
            K.wall(m, E, fl - .1, R2 - .3, foot=fl, y=-.46)
        m.floor('flags', q, fl, 4., rot=r.e.yaw, grid=3.)
        m.floor('wood', q, R2 - 1.0, 2., rgb=.55, down=True, rot=r.e.yaw)
        if not city.lod:
            n = max(2, round(r.e.len / 1.25))
            for i in range(1, n):
                x = r.e.len * i / n
                a, b = r.e.at(x, .7, R2 - 1.09), r.e.at(x, r.f['depth'] - .02, R2 - 1.09)
                if q.buffer(.05).contains(Point(b[:2])) and q.buffer(.05).contains(Point(a[:2])):
                    K.timber(m, a, b, .17, .2)
        slab_hit(m, q, fl)
    # roof and set-back storeys
    top = poly
    for (x0, y0, x1, y1), h in p['upper']:
        u = box(x0, y0, x1, y1).intersection(poly.buffer(-.35))
        for g in parts(u):
            g = orient(g)
            top = top.difference(g)
            c = np.array(g.exterior.coords)
            for j, (a, b) in enumerate(zip(c, c[1:])):
                E = Edge(a, b)
                if E.len < .3:
                    continue
                ops = openings(m, city, name, E, R, R + h - .85, R)
                K.wall(m, E, R - .05, R + h - K.CORNICE, ops, foot=R)
                fill(m, city, name, E, ops)
                K.crown(m, E, R + h, frieze='fret', ext0=1, ext1=1)
                K.parapet(m, E, R + h, h=.30)
                quoins(m, E, 0, R + .02, R + h - .72, -1)
                quoins(m, E, E.len, R + .02, R + h - .72, 1)
            m.floor('roof', g, R + h + .0, 4., grid=4.)
            bx = g.bounds
            m.hit(((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, R + h / 2), (bx[2] - bx[0], bx[3] - bx[1], h))
    for g in parts(top):
        m.floor('roof', g, R, 4., grid=4.)
    slab_hit(m, poly, R)
    if p.get('flue'):
        flue(m, (*p['flue'], R))
    return m


def slab_hit(m, poly, z):
    """Floors and roofs collide as a few boxes that together cover the outline."""
    from shapely import constrained_delaunay_triangles
    m.slabs.append(np.concatenate([np.column_stack((np.array(orient(t).exterior.coords)[:3], np.full(3, z)))[None] for g in parts(poly) for t in constrained_delaunay_triangles(g).geoms]))


def buttresses(m, E, z0, z1):
    n = max(1, round(E.len / 6.5))
    for i in range(n):
        x = E.len * (i + .5) / n
        w, d = 1.1, .30 * (z1 - z0) * .5 + .5
        a, b = TRIM.rows['stone2']
        u = (E.a @ E.d + x) / 4
        lo, hi = z0 - 1.2, z1
        f0, f1 = -d, -.22
        L_, R_ = x - w / 2, x + w / 2
        for (za, ya), (zb, yb) in zip([(lo + (hi - lo) * t, f0 + (f1 - f0) * t) for t in (0, .5)], [(lo + (hi - lo) * t, f0 + (f1 - f0) * t) for t in (.5, 1)]):
            m.poly('wallwet', [E.at(L_, ya, za), E.at(R_, ya, za), E.at(R_, yb, zb), E.at(L_, yb, zb)], [(u, -za / 4), (u + w / 4, -za / 4), (u + w / 4, -zb / 4), (u, -zb / 4)])
            for xx, s in ((L_, -1), (R_, 1)):
                q = [E.at(xx, 0, za), E.at(xx, ya, za), E.at(xx, yb, zb), E.at(xx, 0, zb)]
                uv = [(0, -za / 4), (-ya / 4, -za / 4), (-yb / 4, -zb / 4), (0, -zb / 4)]
                if s > 0:
                    q, uv = q[::-1], uv[::-1]
                m.poly('wallwet', q, uv, E.A @ (s, 0, 0))
        K.course(m, E, L_ - .08, R_ + .08, z1 - .02, .22, .34, .5, CAP, (1.2, 2), 'bd')


def flue(m, o, h=2.0):
    A = axes(0)
    o = np.array(o, float)
    for i in range(4):
        m.block('trim', o + Z * i * h / 4, A, (.95 - .05 * i, .95 - .05 * i, h / 4), STONE2, .03, .015, 'd' if i else 'd')
    m.block('trim', o + Z * h, A, (1.02, 1.02, .2), CAP, .03, .01, '')


# -- the pyramid --------------------------------------------------------------------------------------------------
def xanmeer(city):
    """Four battered tiers, two great flights either side of the portal, an open temple on top."""
    m = city.new('Xanmeer')
    S = L.SQUARE
    x0, y0, x1, y1 = -49., -29., -17., 3.
    cy = -13.
    top = S + 11.4
    tiers = [(0, 3.2), (3.2, 6.1), (6.1, 8.8), (8.8, 11.4)]
    inset = [0, 2.5, 5.0, 7.5]
    bat = .5
    door_y = -10.
    # east face keeps a podium for the portal between the flights
    for (a, b), d in zip(tiers, inset):
        X0, Y0, X1, Y1 = x0 + d, y0 + d, x1 - d, y1 - d
        c = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
        for i in range(4):
            p, q = np.array(c[i], float), np.array(c[(i + 1) % 4], float)
            dirn = (q - p) / hypot(*(q - p))
            w = np.array((dirn[1], -dirn[0]))
            pi_, qi = p - w * bat + dirn * bat, q - w * bat - dirn * bat
            za, zb = S + a, S + b
            foot = za - (.5 if a == 0 else .05) - (2.5 if a == 0 and i == 3 else 0)
            E = Edge(p, q)
            n = ceil(E.len / 4)
            for j in range(n):
                s, t = j / n, (j + 1) / n
                P0, P1, Q1, Q0 = p + (q - p) * s, p + (q - p) * t, pi_ + (qi - pi_) * t, pi_ + (qi - pi_) * s
                zc = zb - K.CORNICE - .62
                k = (zc - za) / (zb - za)
                R1, R0 = P1 + (Q1 - P1) * k, P0 + (Q0 - P0) * k
                u = lambda v: float(v @ dirn) / 4
                cols = np.array([K.damp(foot, S - .2 if a == 0 else za)] * 2 + [K.damp(zc, za)] * 2)
                m.poly('wall', [(*P0, foot), (*P1, foot), (*R1, zc), (*R0, zc)], [(u(P0), -foot / 4), (u(P1), -foot / 4), (u(R1), -zc / 4), (u(R0), -zc / 4)], rgb=cols)
            Er = Edge(p + (pi_ - p) * k, q + (qi - q) * k)
            K.band(m, Er, -.05, Er.len + .05, zc, .62, 'frieze', .05)
            K.course(m, Er, -.2, Er.len + .2, zb - K.CORNICE, K.CORNICE, .22, .8, CAP, (1.0, 2.0), 'bd', jit=.02)
        # terrace
        ring = box(X0 + bat, Y0 + bat, X1 - bat, Y1 - bat)
        e = 2.5 if d < 7 else 0
        ring = ring.difference(box(X0 + e + .4, Y0 + e + .4, X1 - e - .4, Y1 - e - .4)) if e else ring
        m.floor('roof' if e else 'flags', ring, S + b, 4., grid=4.)
        m.hit(((X0 + X1) / 2, (Y0 + Y1) / 2, S + (a + b) / 2), (X1 - X0 - bat, Y1 - Y0 - bat, b - a))
    # flights: from the square to the summit, one each side of the portal
    going, rise = .30, .19
    n = round(11.4 / rise)
    run = n * going
    xf = x1 + 4.0                     # the foot stands on the square
    xh = xf - run
    w = 4.6
    for yc in (-3.0, -20.6):
        area = box(xh, yc - w / 2, xf, yc + w / 2)
        K.stair(m, area, (xf, yc), (-1, 0), S, S + 11.4, n, going)
        for s in (-1, 1):
            y = yc + s * (w / 2 + .5)
            # the side of the flight down to the tier below, then its broad cheek
            pts = [(xf, S - .3), (xf, S), (xh, top), (xh, S - .3)]
            for sg in (-1, 1):
                yy = y + sg * .5
                q = [np.array((X, yy, ZZ)) for X, ZZ in pts]
                uv = [(X / 4, -ZZ / 4) for X, ZZ in pts]
                m.poly('wall', q if sg < 0 else q[::-1], uv if sg < 0 else uv[::-1], (0, sg, 0), .92)
            # counterclockwise seen from the south for sg < 0
            K.cheek(m, (xf + .1, y), (xh - .3, y), S, top, w=1.0, rise=.46, down=.5)
    # portal block between them, on its own steps
    px, pw, ph = x1 + .9, 7.2, 5.6
    E = Edge((px, door_y - pw / 2), (px, door_y + pw / 2))
    dz = S + .02 + .51
    dw, dh = 2.0, 3.3
    K.wall(m, E, S - .3, S + ph - K.CORNICE, [(pw / 2 - dw / 2 - .75, pw / 2 + dw / 2 + .75, dz, dz + dh + .75)], foot=S)
    # carved field either side and over the door
    X0, Y0, X1, Y1 = [v / 8 for v in CARVE['portal']]
    fw, fh = 6.4, 4.5
    zt = S + .52 + fh
    ow, oh = dw + 1.5, dh + .75
    U = lambda x: X0 + (X1 - X0) * (x / fw + .5)
    V = lambda z: Y1 + (Y0 - Y1) * (z / fh)
    for a, b, c, d in ((-fw / 2, -ow / 2, 0, fh), (ow / 2, fw / 2, 0, fh), (-ow / 2, ow / 2, oh, fh)):
        q = [E.at(pw / 2 + a, -.10, dz + c), E.at(pw / 2 + b, -.10, dz + c), E.at(pw / 2 + b, -.10, dz + d), E.at(pw / 2 + a, -.10, dz + d)]
        m.poly('carve', q, [(U(a), V(c)), (U(b), V(c)), (U(b), V(d)), (U(a), V(d))], (1, 0, 0))
    K.crown(m, E, S + ph, ext0=1, ext1=1)
    # three nested stone frames
    for i, (o, y, t) in enumerate(((.75, -.16, .40), (.36, .06, .38), (.0, .30, .30))):
        for s in (-1, 1):
            m.block('trim', E.at(pw / 2 + s * (dw / 2 + o - t / 2 + .0), y + .2, dz), E.A, (t, .5, dh + o - .0), STONE1, .03, .01, 'bd')
        m.block('trim', E.at(pw / 2, y + .2, dz + dh + o - t + .02), E.A, (dw + 2 * o + .12, .52, t), CAP, .035, .01, 'b')
    q = [E.at(pw / 2 - dw / 2 - .6, .62, dz), E.at(pw / 2 + dw / 2 + .6, .62, dz), E.at(pw / 2 + dw / 2 + .6, .62, dz + dh + .4), E.at(pw / 2 - dw / 2 - .6, .62, dz + dh + .4)]
    m.poly('trim', q, [(0, .5), (.5, .5), (.5, .4), (0, .4)], (1, 0, 0), .18)
    city.doors.append(dict(name='Xanmeer', pos=E.at(pw / 2 - dw / 2 + .3, .42, dz), yaw=E.yaw, wall=(E.a.tolist(), E.b.tolist()), x=pw / 2, sill=dz, size=[dw - .6, dh - .3], double=True))
    for e, s in ((Edge((x1 - 5, door_y - pw / 2), (px, door_y - pw / 2)), 0), (Edge((px, door_y + pw / 2), (x1 - 5, door_y + pw / 2)), 1)):
        K.wall(m, e, S - .3, S + ph - K.CORNICE, foot=S)
        K.crown(m, e, S + ph, ext0=s, ext1=1 - s)
        K.parapet(m, e, S + ph)
    K.parapet(m, E, S + ph)
    m.floor('roof', box(x1 - 5, door_y - pw / 2, px, door_y + pw / 2), S + ph, 4., grid=4.)
    m.hit(((x1 - 5 + px) / 2, door_y, S + ph / 2), (px - x1 + 5, pw, ph))
    st = box(px, door_y - pw / 2 + .3, px + .87, door_y + pw / 2 - .3)
    K.stair(m, st, (px + .87, door_y), (-1, 0), S, S + .51, 3)
    # temple on the summit
    cx, cyy = (x0 + x1) / 2 - 1.0, cy
    tw, td, th = 14.0, 12.4, 5.3
    c = [(cx - tw / 2, cyy - td / 2), (cx + tw / 2, cyy - td / 2), (cx + tw / 2, cyy + td / 2), (cx - tw / 2, cyy + td / 2)]
    for i in range(4):
        E = Edge(c[i], c[(i + 1) % 4])
        R = top + th
        K.beam(m, E, R, 0, E.len, .9, 1, 1)
        K.parapet(m, E, R, h=.34)
        n = 3
        for j in range(n + (0 if i % 2 else 1)):
            if i % 2 and j == 0:
                continue
            x = .6 + (E.len - 1.2) * j / n
            K.pier(m, E.at(x, .6, top - .02), E.A, th - 1.09, 1.15, 'pierA' if j % 2 else 'pierB')
        if not i % 2 is None and not city.lod:
            pass
    m.floor('roof', Polygon(c), top + th, 4., grid=4.)
    m.floor('wood', Polygon(c).buffer(-.8, join_style='mitre'), top + th - 1.0, 2., rgb=.5, down=True)
    m.hit((cx, cyy, top + th - .5), (tw, td, 1.))
    # the oath stone
    for i, (s, h) in enumerate(((2.6, .22), (1.5, .75))):
        m.block('trim', np.array((cx, cyy, top + (.22 if i else 0))), axes(.2 * i), (s, s, h), CAP if not i else STONE2, .06, .03, 'd')
    m.hit((cx, cyy, top + .5), (1.5, 1.5, 1.))
    for x, y in ((-4, -3.4), (4, 3.4), (4, -3.4), (-4, 3.4)):
        city.lamps.append(dict(building='Xanmeer', pos=[cx + x, cyy + y, top + 2.6], kind='brazier'))
    # plinth to the north
    m2 = city.new('PyramidSkirt')
    T = S + 1.25
    N = box(-49.5, 3., -17., 6.)
    E = Edge((-17, 6), (-49.5, 6))
    K.wall(m2, E, S - .4, T - .2, foot=S)
    K.course(m2, E, 0, E.len, T - .22, .26, .12, .6, CAP, (1, 2), 'bd')
    m2.floor('roof', N, T, 4., grid=4.)
    m2.hit((-33.2, 4.5, S + .6), (32.5, 3, 1.25))
    E = Edge((-17, 3), (-17, 6))
    K.wall(m2, E, S - .4, T, foot=S)
    E = Edge((-49.5, 6), (-49.5, -29))
    K.wall(m2, E, S - .4, T, foot=S)
    m2.floor('roof', box(-49.5, -29, -49, 3), T, 4.)
    for i in range(5):
        city.reserve.append(dict(kind='planting', space='PyramidSkirt', pos=[-45 + i * 6.2, 4.6, T], size=[4.5, 1.6]))


# -- open ground -------------------------------------------------------------------------------------------------
def ground(city):
    for i, p in enumerate(G.pieces):
        if p.space in ('BankApron', 'RainGarden'):
            continue
        key = 'Ground_' + p.space
        m = city.mesh.get(key) or city.new(key)
        area = p.area
        if p.top is None:
            c = area.centroid
            line = L.STREETS.get(p.space)
            rot = 0.
            if line:
                ln = LineString(line[0])
                s = ln.project(c)
                a, b = ln.interpolate(max(0, s - .5)), ln.interpolate(min(ln.length, s + .5))
                rot = atan2(b.y - a.y, b.x - a.x)

            def tone(x, y, z, seed=len(p.space)):
                v = .97 + .07 * sin(x * .9 + seed) * sin(y * .7 + seed * 2)
                near = min((G.plots[k].exterior.distance(Point(x, y)) for k in G.plots), default=9)
                g = max(0, 1 - near / .8) * .22
                return (v * (1 - g), v * (1 - g * .8), v * (1 - g * 1.2))
            m.floor('flags', area, p.z, 4., grid=0 if city.lod else 2.4, rgb=tone, rot=rot, wave=0 if city.lod else .012)
            slab_hit(m, area, p.z)
        else:
            K.stair(m, area, p.origin, p.up, p.z, p.top, p.steps)
        # where a floor ends above something lower
        for r in runs(area, ('ground', i)):
            E = r.e
            if r.kind == 'plot' or E.len < .15:
                continue
            if p.top is not None:
                side = abs(E.d @ np.array(p.up)) > .9 and E.len > .8
                if side and (r.kind == 'out' or min(r.zs) < p.top - .4) and (min(r.zs) < p.z - .5 or r.kind != 'plot'):
                    a, b = (E.a, E.b) if E.d @ np.array(p.up) > 0 else (E.b, E.a)
                    w = np.array((E.d[1], -E.d[0]))
                    za, zb = p.slope(*a), p.slope(*b)
                    low = min(r.zs)
                    K.cheek(m, a - w * .22, b - w * .22, za, zb, .44, .38, down=max(.6, za - low + .3) if za - low < 4 else 1)
                    if zb - low > .5:
                        q = [(*(a + w * .004), low - .3), (*(b + w * .004), low - .3), (*(b + w * .004), zb), (*(a + w * .004), za)]
                        q = q if E.d @ np.array(p.up) > 0 else q[::-1]
                        u = [(float(np.array(v[:2]) @ E.d) / 4, -v[2] / 4) for v in q]
                        m.poly('wall', q, u, (*w, 0), .9)
                continue
            low = min(r.zs)
            if p.z - low < .3:
                continue
            quayside = r.kind == 'out' and E.a[0] > 49.5 and E.b[0] > 49.5
            gateway = r.kind == 'out' and p.space in GATES and Point(GATES[p.space][0]).distance(LineString([E.a, E.b])) < 1
            if gateway:
                K.wall(m, E, p.z - 1.0, p.z, foot=p.z - 1)
                continue
            depth = 3.2 if quayside or low < 0 else .5
            if r.kind == 'space' and p.space in ('RootLanding',) and False:
                continue
            K.wall(m, E, low - depth, p.z - .24, foot=max(low, 0), mat='wallwet' if low < 1 else 'wall')
            K.course(m, E, 0, E.len, p.z - .26, .27, .10, .62, CAP, (.9, 1.7), 'bd', jit=.014)
            m.hit(E.at(E.len / 2, .3, (p.z + low - depth) / 2), (E.len, .6, p.z - low + depth), axes=E.A)
            # a drop needs a guard, unless a stair lands here
            if not quayside and p.z - low > .9:
                xs = np.arange(.2, E.len, .4)
                w = np.array((E.d[1], -E.d[0]))
                openx = []
                for x in xs:
                    q = E.at(x, -.15)
                    g = G.piece(*q[:2])
                    openx.append(g is not None and p.z - g.slope(*q[:2]) < .3)
                start = None
                for x, o in list(zip(xs, openx)) + [(E.len, True)]:
                    if not o and start is None:
                        start = max(0, x - .2)
                    if o and start is not None:
                        K.parapet(m, E, p.z, start, min(E.len, x), h=.62)
                        start = None


def hist_ring(city):
    """Three carved rings of steps round an open root bed. The tree is the game's own."""
    m = city.new('HistRing')
    S = L.SQUARE
    n = 14 if city.lod else 30
    radii = [(6.0, 0), (5.15, .42), (4.3, .84)]
    a, b = TRIM.rows['frieze']
    c0, c1 = TRIM.rows['cap']
    for (r, z), nxt in zip(radii, [5.15, 4.3, 3.5]):
        for i in range(n):
            t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
            p, q = np.array((cos(t0), sin(t0))), np.array((cos(t1), sin(t1)))
            u = r * 2 * pi / n / 4
            col = np.full(3, m.r.uniform(.86, 1.08))
            zt = S + z + .42 + m.r.uniform(-.012, .012)
            lip = r + .05
            m.poly('trim', [(*(p * r), S + z), (*(q * r), S + z), (*(q * r), zt - .13), (*(p * r), zt - .13)], [(i * u, b), ((i + 1) * u, b), ((i + 1) * u, a), (i * u, a)], [(*p, 0), (*q, 0), (*q, 0), (*p, 0)], col)
            m.poly('trim', [(*(p * lip), zt - .13), (*(q * lip), zt - .13), (*(q * lip), zt - .02), (*(p * lip), zt - .02)], [(i * u, c1), ((i + 1) * u, c1), ((i + 1) * u, c1 - .03), (i * u, c1 - .03)], [(*p, 0), (*q, 0), (*q, 0), (*p, 0)], col)
            m.poly('trim', [(*(p * lip), zt - .02), (*(q * lip), zt - .02), (*(q * nxt), zt), (*(p * nxt), zt)], [(i * u, c1), ((i + 1) * u, c1), ((i + 1) * u, c0), (i * u, c0)], (0, 0, 1), col)
        k = 8
        for i in range(k):
            t = 2 * pi * (i + .5) / k
            rr = (r + nxt) / 2
            m.hit((rr * cos(t), rr * sin(t), S + z + .21), (r - nxt + .15, 2 * r * sin(pi / k), .42), yaw=t)
    for i in range(n):
        t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
        p, q = np.array((cos(t0), sin(t0))) * 3.5, np.array((cos(t1), sin(t1))) * 3.5
        m.poly('trim', [(*q, S + .9), (*p, S + .9), (*p, S + 1.26), (*q, S + 1.26)], [(0, c1), (.2, c1), (.2, c0), (0, c0)])
    city.reserve.append(dict(kind='hist', space='HistSquare', pos=[0, 0, S + .95], radius=3.45, note='open root bed for the sleeping Hist; soil supplied by the land or a dirt static'))
    city.reserve.append(dict(kind='shrine', space='HistSquare', pos=[5.2, -2.2, S + .42], note='blessing activator on the ring'))


def mud_ring(city):
    m = city.new('MudRing')
    x, y, r = L.RING
    n = 12 if city.lod else 22
    A = 2 * pi / n
    for i in range(n):
        t = A * (i + .5)
        # a gap to the east where the worm is boarded
        if abs(((t + pi) % (2 * pi)) - pi) < .32:
            continue
        w = 2 * r * sin(A / 2)
        B = axes(t + pi / 2)
        o = np.array((x + (r - .28) * cos(t), y + (r - .28) * sin(t), L.LOW - .6))
        m.block('trim', o, B, (w - .015, .56, 1.0 + m.r.uniform(-.02, .02)), STONE2, .03, .012, 'd')
        m.block('trim', o + Z * 1.0, B, (w + .02, .66, .17), CAP, .035, .014, 'd')
    for i in range(10):
        t = 2 * pi * (i + .5) / 10
        if abs(((t + pi) % (2 * pi)) - pi) < .4:
            continue
        m.hit((x + (r - .28) * cos(t), y + (r - .28) * sin(t), L.LOW + .1), (.56, 2 * r * sin(pi / 10), 1.1), yaw=t)
    disc = Point(x, y).buffer(r - .3, quad_segs=5)
    m.floor('flags', disc, L.LOW - .22, 3., rgb=(.42, .34, .27), grid=1.6, wave=.06)
    slab_hit(m, disc, L.LOW - .25)
    city.reserve.append(dict(kind='rootworm', space='RootLanding', pos=[x, y, L.LOW - .2], radius=3.8, note='mud, bubbles and the worm'))


def quay(city):
    """Water stairs, mooring posts with rope, rub timbers; the crane on the cargo apron."""
    m = city.new('QuayWorks')
    # water stairs project from the quay face
    n = 12
    area = box(50, -8, 50 + n * .29, -4)
    K.stair(m, area, (50 + n * .29, -6), (-1, 0), L.QUAY - n * .17, L.QUAY, n)
    for y in (-8.25, -3.75):
        K.cheek(m, (50 + n * .29, y), (50.0, y), L.QUAY - n * .17, L.QUAY, .5, .2, posts=(False, False), down=2.2)
    A = axes(0)
    for y in [-13.2, -8.9, -3.1, 1.6, 5.6, 9.8, 14.0, 18.6]:
        r = .19 + m.r.uniform(-.02, .02)
        a = np.array((50.28, y, -2.2))
        b = np.array((50.28 + m.r.uniform(-.05, .05), y + m.r.uniform(-.05, .05), L.QUAY + 1.15 + m.r.uniform(-.15, .15)))
        K.pole(m, a, b, r, 8, cap=True)
        for z in (.52, .60, .68):
            K.pole(m, (50.28, y, L.QUAY + z), (50.28, y, L.QUAY + z + .075), r + .04, 8, 'rope', rgb=(1, 1, 1))
        m.hit((50.28, y, L.QUAY), (.4, .4, 2.6))
    # crane
    c = city.new('Crane')
    o = np.array((45.6, 15.5, L.QUAY))
    for sx in (-1, 1):
        K.timber(c, o + (sx * 1.0, -1.5, 0), o + (sx * .22, .1, 4.5), .26)
        K.timber(c, o + (sx * 1.0, 1.7, 0), o + (sx * .22, .1, 4.4), .24)
        K.timber(c, o + (sx * 1.0, -2.0, .06), o + (sx * 1.0, 2.2, .06), .28)
    for y, z in ((-1.1, 1.1), (1.25, 1.1)):
        K.timber(c, o + (-1.1, y, z), o + (1.1, y, z), .18)
    head = o + (0, .1, 4.5)
    tip = o + (4.9, -2.6, 6.3)
    tail = head - (tip - head) * .38
    K.timber(c, tail, tip, .28)
    K.timber(c, tail - (0, .45, .35), tail + (0, .45, -.35) + (0, 0, .35), .5)
    K.timber(c, o + (0, -.6, 1.2), o + (.7, -.3, 4.7), .16)
    # tread wheel
    w = o + (0, .1, 1.25)
    k = 10
    for i in range(k):
        t0, t1 = 2 * pi * i / k, 2 * pi * (i + 1) / k
        for x in (1.22, 1.42):
            K.timber(c, w + (x, cos(t0) * .95, sin(t0) * .95), w + (x, cos(t1) * .95, sin(t1) * .95), .12, .08)
        if i % 2 == 0:
            K.timber(c, w + (1.32, 0, 0), w + (1.32, cos(t0) * .93, sin(t0) * .93), .09)
    K.pole(c, w + (-1.1, 0, 0), w + (1.6, 0, 0), .11, 8, cap=True)
    hook = tip + (-.15, .08, -3.6)
    K.pole(c, tip + (-.15, .08, 0), hook, .03, 5, 'rope', rgb=(1, 1, 1))
    K.pole(c, w + (0, 0, .1), head, .03, 5, 'rope', rgb=(1, 1, 1))
    K.pole(c, head, tip + (-.15, .08, .1), .03, 5, 'rope', rgb=(1, 1, 1))
    c.block('trim', hook - Z * .75, axes(.4), (1.0, .7, .6), STONE1, .04, .03)
    c.hit(o + (0, .2, 1.4), (2.6, 4.0, 2.8))
    # dressed blocks waiting for Thorn stand on timbers; their spots are kept clear for loads
    for i, (x, y) in enumerate(((42.2, 17.6), (43.3, 12.0), (47.7, 11.0))):
        city.reserve.append(dict(kind='stone stack', space='Cargo', pos=[x, y, L.QUAY], size=[2.4, 1.8]))


def gates(city):
    m = city.new('GateWestWay')
    K.gate(m, np.array((-30., 46.2, L.GATE)), 0., clear=2.9, h=5.0, w=1.3)
    m = city.new('GateThorn')
    K.gate(m, np.array((12., -42.6, L.MARKET)), 0., clear=4.0, h=4.9, w=1.35)
    for y, x, z in ((45.0, -28.2, L.GATE), (-41.4, 14.0, L.MARKET)):
        city.reserve.append(dict(kind='brazier', space='gate', pos=[x, y, z]))
        city.lamps.append(dict(building='gate', pos=[x, y, z + 1.3], kind='brazier'))


def links(city):
    """The eight occupied crossings: a room on two walls over the lane."""
    import json
    from shapely.geometry import shape
    for name, v in L.district()['links'].items():
        a, b = v['hosts']
        g = shape(v['footprint'])
        lane = [p for p in G.pieces if p.area.intersects(g)]
        street = max(p.top or p.z for p in lane if p.area.intersection(g).area > .3)
        x0, y0, x1, y1 = g.bounds
        z0 = street + 3.0
        z1 = z0 + 3.1
        m = city.new('Link_' + name)
        m.tint = np.ones(3) * .97
        gap = unary_union([p.area for p in lane]).intersection(g)
        zlow = min(P[a]['roof'], P[b]['roof'])
        c = np.array(orient(g).exterior.coords)
        for p, q in zip(c, c[1:]):
            E = Edge(p, q)
            mid = E.at(E.len / 2, -.2)[:2]
            base = z0
            ops = openings(m, city, 'Link_' + name, E, z0, z1 - .9, z0 - .35)
            K.wall(m, E, z0, z1 - K.CORNICE, ops, foot=z0 - 1.4)
            fill(m, city, 'Link_' + name, E, ops)
            K.crown(m, E, z1, frieze='fret', ext0=1, ext1=1)
            K.parapet(m, E, z1, h=.3)
            K.course(m, E, 0, E.len, z0 - .30, .32, .12, .5, CAP, (1.2, 2.2), 'b')
            m.hit(E.at(E.len / 2, .25, (z0 + z1) / 2), (E.len, .5, z1 - z0), axes=E.A)
        m.floor('roof', g, z1, 4.)
        m.floor('wood', g, z0 - .28, 2., rgb=.6, down=True)
        if (x1 - x0) > (y1 - y0):
            n = max(2, round((x1 - x0) / .9)); lines = [((x0 + (x1 - x0) * i / n, y0 + .1), (x0 + (x1 - x0) * i / n, y1 - .1)) for i in range(1, n)]
        else:
            n = max(2, round((y1 - y0) / .9)); lines = [((x0 + .1, y0 + (y1 - y0) * i / n), (x1 - .1, y0 + (y1 - y0) * i / n)) for i in range(1, n)]
        if not city.lod:
            for p, q in lines:
                K.timber(m, (*p, z0 - .38), (*q, z0 - .38), .2, .22)
        slab_hit(m, g, z1)


def city(lod=0):
    c = City(lod)
    for k in P:
        if k not in ('Xanmeer', 'PyramidSkirt'):
            house(c, k)
    xanmeer(c)
    ground(c)
    hist_ring(c)
    mud_ring(c)
    quay(c)
    gates(c)
    links(c)
    leaf = c.new('Leaf')
    K.door_leaf(leaf)
    return c


if __name__ == '__main__':
    import time
    t = time.time()
    c = city()
    print(round(time.time() - t, 1), 's', sum(m.count() for m in c.mesh.values()), 'triangles')
    for k, m in c.mesh.items():
        print(f'{k:18} {m.count():7} tris {len(m.arrays()):2} mats {len(m.boxes):3} boxes')
    print(len(c.doors), 'doors', sorted(set(P) - {d['name'] for d in c.doors}))
