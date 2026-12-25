"""Raise Tsonac from ts_plan: one merged mesh a building, a street piece or a landmark, in metres.

`city(lod)` returns a City: meshes by name, doors, windows, lamps, reserves. Every building is finished on all
four sides. Heights of streets, retaining walls and parapets come from the plan's height map.
"""
import os
import sys
from math import pi, hypot, cos, sin, ceil, atan2, exp
from random import Random
from pathlib import Path
import numpy as np
from shapely import box, Polygon, Point, LineString, constrained_delaunay_triangles, unary_union
from shapely.ops import linemerge
from shapely.geometry.polygon import orient
HERE = Path(__file__).resolve().parent
for p in ('kits/core', 'kits/arnesian'):
    sys.path.insert(0, str(HERE.parents[2] / p))
from lean import Mesh, axes, Z
import sleeper_kit as K
from lite import craft, hoist
from lite.mesh import Mesh as Lite
from sleeper_kit import Edge, STONE1, STONE2, CAP
from sleeper_maps import TRIM, CARVE
import ts_plan as T
from ts_plan import U, S, RISE, Raster
R_ = T.RASTER
from scipy.ndimage import distance_transform_edt as edt_     # noqa: E402
GRIME = edt_((R_.kind == R_.STREET) | (R_.kind == R_.STAIR)) * T.STEP * T.U


def under_():
    return K.CORNICE + K.FRIEZE + K.FILLET


_t = np.load(HERE.parent / 'terrain/terrain.npz')
from scipy.interpolate import RegularGridInterpolator
_y, _z = _t['north_m'], _t['z_m']
if _y[0] > _y[-1]:
    _y, _z = _y[::-1], _z[::-1]
_nat = RegularGridInterpolator((_y, _t['east_m']), _z, bounds_error=False, fill_value=None)


def natural(x, y):
    return _nat(np.stack(np.broadcast_arrays(y, x), -1))


# -- land ----------------------------------------------------------------------------------------------------------
_o = T.OUTLINE if T.OUTLINE.geom_type == 'Polygon' else max(T.OUTLINE.geoms, key=lambda g: g.area)
ROADS = [LineString([(-12.75 * U, 25 * U, T.C), (-12.75 * U, 27 * U, T.C), (-29, 55, 13.2), (-39, 56, 11.4), (-50, 50, 9.6), (-59, 38, 8.4), (-66, 24, 7.6)]),
         LineString([(13.75 * U, -23 * U, T.M), (13.75 * U, -26 * U, T.M), (27, -56, 5.1), (34, -64, 4.6), (48, -70, 3.8)])]


def _rim():
    """What the ground should meet along the city's edge, sampled every metre."""
    pts, hs = [], []
    e = _o.exterior
    for s in np.arange(0, e.length, 1.):
        p, q = np.array(e.interpolate(s).coords[0]), np.array(e.interpolate(s + .1).coords[0])
        d = (q - p) / .1
        inn = p + np.array((-d[1], d[0])) * .3 * (1 if e.is_ccw else -1)
        k, z, who = R_.at(*inn)
        if not k:
            continue
        n = natural(*p).item()
        top = T.BUILD[who]['floor'] if who in T.BUILD else S if who == 'Xanmeer' else z
        if p[0] > 26 * U and p[1] < 8 * U or n < .4 and p[1] < 8 * U:
            h = min(n, .2)
        else:
            h = min(max(n, top - 3.2), top + (.9 if k == R_.HOUSE else -.25))
        pts.append(p); hs.append(h)
    return np.array(pts), np.array(hs)


_rp, _rh = _rim()


def _under():
    g = R_.z.copy()
    for k, v in T.BUILD.items():
        g[(R_.who == k)] = v['floor'] - .2
    g[R_.who == 'Xanmeer'] = S - .2
    from scipy.ndimage import minimum_filter
    return minimum_filter(np.where(np.isnan(g), 99, g), size=11)


_low = _under()


FILL = ((49.8, 36.9, 6.9), (46.7, -36.9, 5.1), (27.3, 33.1, 9.65))      # slivers between paving and bank that a foot could drop into: x, y, height


def land(x, y):
    z = land_(x, y); k, top, _ = R_.at(x, y)
    for a, b, h in FILL:
        d = hypot(x - a, y - b)
        if d < 3.2:
            z = max(z, min(h - .7 * max(0, d - 1.9), top - .15 if k else 99))
    return z


def land_(x, y):
    k, z, who = R_.at(x, y)
    if k:
        z = float(_low[int((y / U - T.Y0) / T.STEP), int((x / U - T.X0) / T.STEP)])
        z -= .5 if _o.exterior.distance(Point(x, y)) > 2.6 else .15        # at the city's edge the ground comes up to the paving, or a trench runs beside it
        if x > 25.5 * U and y < 11 * U and k != R_.HOUSE or (x > 23 * U and y < -9 * U and z < 3):
            z = min(z, natural(x, y).item())
        return z
    n = natural(x, y).item()
    d2 = ((_rp - (x, y)) ** 2).sum(1)
    d = np.sqrt(d2.min())
    w = 1 / (d2 + .6) ** 2
    e = float((w * _rh).sum() / w.sum())
    reach = 4 + 1.15 * abs(n - e)
    t = min(1, d / reach); t = t * t * (3 - 2 * t)
    out = e * (1 - t) + n * t
    for r in ROADS:
        q = Point(x, y); dd = r.distance(q)
        if dd < 9:
            h = r.interpolate(r.project(q)).z
            t = min(1, max(0, (dd - 2.4) / 6.)); t = t * t * (3 - 2 * t)
            out = h * (1 - t) + out * t
    return out


class City:
    def __init__(self, lod=0):
        self.lod, self.mesh = lod, {}
        self.doors, self.windows, self.lamps, self.reserve = [], [], [], []

    def new(self, name):
        self.mesh[name] = Mesh(name, self.lod)
        self.mesh[name].thrift = 0 if name in T.BUILD else .03 if name == 'Xanmeer' else .036          # a house is inside its limit as it is; streets, docks and the pyramid pay by the metre
        return self.mesh[name]


# -- walls with any shape of hole ----------------------------------------------------------------------------------
def arch_shape(x, z, w, h):
    """Upright sides and a round head, as (x, z) points."""
    r = w / 2
    n = 12
    return [(x - r, z), (x + r, z)] + [(x + r * cos(t), z + h - r + r * sin(t)) for t in np.linspace(0, pi, n + 1)]


def face(m, E, shape, y=0., foot=0., mat='wall', back=False, tone=1., grid=2.4):
    """Triangulate a wall outline given in (along, up)."""
    parts = [g for g in getattr(shape, 'geoms', [shape]) if g.geom_type == 'Polygon' and g.area > 1e-3]
    u0 = (E.a @ E.d) / 4
    for g in parts:
        cells = [g]
        if not m.lod:
            x0, z0, x1, z1 = g.bounds
            cuts = sorted({z0, z1} | {foot + d for d in (.8, 1.8) if z0 < foot + d < z1 - .2})
            n = max(1, round((x1 - x0) / grid))
            cells = []
            for i in range(n):
                for a, b in zip(cuts, cuts[1:]):
                    q = g.intersection(box(x0 + (x1 - x0) * i / n, a, x0 + (x1 - x0) * (i + 1) / n, b))
                    cells += [c for c in getattr(q, 'geoms', [q]) if c.geom_type == 'Polygon' and c.area > 1e-4]
        for c in cells:
            for t in constrained_delaunay_triangles(c).geoms:
                q = np.array(orient(t).exterior.coords)[:3]
                q = q[::-1] if back else q
                m.poly(mat, [E.at(x, y, z) for x, z in q], [(u0 + x / 4, -z / 4) for x, z in q], E.A @ (0, 1 if back else -1, 0), np.array([K.damp(z, foot) * tone for _, z in q]))


def arch_trim(m, E, x, z, w, h, depth=.5, y=0., ring=True, inside='dark'):
    """The soffit and jambs of an arch, its voussoirs, and what shows through it."""
    P = arch_shape(x, z, w, h)[1:] + [arch_shape(x, z, w, h)[0]]
    a, b = TRIM.rows['stone']
    s = 0
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        L = hypot(x1 - x0, z1 - z0)
        n = E.A @ np.array((-(z1 - z0), 0, x1 - x0)) / L
        m.poly('trim', [E.at(x0, y, z0), E.at(x1, y, z1), E.at(x1, y + depth, z1), E.at(x0, y + depth, z0)], [(s / 4, a), ((s + L) / 4, a), ((s + L) / 4, b), (s / 4, b)], n, .85)
        s += L
    if ring and not m.lod:
        r, n, deep, out = w / 2, 9, .30, .13                     # wedge-cut stones that meet: nine, worn at their arrises
        cx, cz = x, z + h - r
        q = lambda t, R, y_: E.at(cx + R * cos(t), y + y_, cz + R * sin(t))
        for i in range(n):
            t0, t1 = pi * i / n + .008, pi * (i + 1) / n - .008
            o_, c_ = out + (.05 if i == n // 2 else m.r.uniform(-.015, .015)), .022
            R1, k = r + deep + m.r.uniform(-.015, .015), m.r.random()
            tone, d_ = np.full(3, m.r.uniform(.84, 1.12)), c_ / r
            face_ = [q(t0 + d_, r + c_, -o_), q(t0 + d_, R1 - c_, -o_), q(t1 - d_, R1 - c_, -o_), q(t1 - d_, r + c_, -o_)]
            rim = [q(t0, r - .015, -o_ + c_), q(t0, R1, -o_ + c_), q(t1, R1, -o_ + c_), q(t1, r - .015, -o_ + c_)]
            root = [q(t0, r - .015, .02), q(t0, R1, .02), q(t1, R1, .02), q(t1, r - .015, .02)]
            W_ = pi * r / n
            tx = [(k, a), (k + deep / 4, a), (k + deep / 4, a + W_ / 4 * 1.3), (k, a + W_ / 4)]
            front, mid = E.A @ (0., -1., 0.), (t0 + t1) / 2
            m.poly('trim', face_, tx, front, tone)
            side = [E.A @ (sin(t0), 0., -cos(t0)), E.A @ (cos(mid), 0., sin(mid)), E.A @ (-sin(t1), 0., cos(t1)), E.A @ (-cos(mid), 0., -sin(mid))]
            for e in range(4):
                g_ = (e + 1) % 4
                for lo_, hi_, n0, n1, dv in ((rim, face_, side[e], front, .008), (root, rim, side[e], side[e], .035)):
                    P_ = np.array([lo_[e], lo_[g_], hi_[g_], hi_[e]]); N_ = np.array([n0, n0, n1, n1]); T_ = np.array([(k, b - .001), (k + .07, b - .001), (k + .07, b - .001 - dv), (k, b - .001 - dv)])
                    if N_.sum(0) @ np.cross(P_[1] - P_[0], P_[2] - P_[0]) < 0:
                        P_, N_, T_ = P_[::-1], N_[::-1], T_[::-1]
                    m.poly('trim', P_, T_, N_, tone * (1.08 if lo_ is rim else .82))
        K.band(m, E, x - r - .42, x - r, z + h - r - .16, .16, 'red', .07, y=y)
        K.band(m, E, x + r, x + r + .42, z + h - r - .16, .16, 'red', .07, y=y)


def lit(m, E, x, z, w, h, y=.45, rgb=None):
    """Warm carved screen set deep in an arch or a window."""
    for a, b in ((-w / 2, w / 2),):
        p = [E.at(x + a, y, z), E.at(x + b, y, z), E.at(x + b, y, z + h), E.at(x + a, y, z + h)]
        m.poly('glow', p, [(0, h), (b - a, h), (b - a, 0), (0, 0)], E.A @ (0, -1, 0), rgb)


# -- a side of a building ------------------------------------------------------------------------------------------
def feet(E, F):
    """Ground beside an edge: [(x0, x1, kind, height, name)], quarter unit by quarter unit, joined."""
    out = []
    n = max(1, round(E.len / (U * T.STEP)))
    for i in range(n):
        q = E.at(E.len * (i + .5) / n, -.2)
        k, z, who = R_.at(*q[:2])
        if not k:
            z = land(*q[:2])
        if out and out[-1][2] == k and out[-1][4] == who and (k == 0 or abs(out[-1][3] - z) < .02):
            out[-1][1] = E.len * (i + 1) / n
            out[-1][3] = min(out[-1][3], z)
        else:
            out.append([E.len * i / n, E.len * (i + 1) / n, k, z, who])
    return out


def side_ops(sp, L, F, top, door_z, r):
    """Openings of a plain wall: (kind, x, z, w, h)."""
    ops = [('door', d * U, door_z(d * U), *K.DOOR) for d in sp.get('door', ())]
    busy = [(o[1] - 1.15, o[1] + 1.15) for o in ops]
    n = sp.get('arch', 0)
    if n:
        w = min(1.7, L / n - 1.)
        free = [L * (i + .5) / n for i in range(n)]
        if ops:
            lo, hi = (busy[-1][1], L) if L - busy[-1][1] > busy[0][0] else (0, busy[0][0])
            free = [lo + (hi - lo) * (i + .5) / n for i in range(n)]
        for x in free:
            ops.append(('arch', x, F + .9, w, 1.95)); busy.append((x - w / 2 - .4, x + w / 2 + .4))
    k = sp.get('win')
    if k is None:
        k = 0 if n else round(L / 3.0)
    for i in range(k):
        x = L * (i + .5) / k
        if x > .8 and x < L - .8 and all(x + .8 < a or x - .8 > b for a, b in busy):
            ops.append(('loggia', x, F + .95, min(2.4, L / k - 1.), 1.45) if sp.get('loggia') else ('window', x, F + 1.3, .8, 1.1))
    return ops


def plain(city, m, name, E, F, R, sp, ends=(1, 1), foot=None, y=0., crown=True, frieze='frieze', hits=True, inner=False):
    """A finished wall: courses down to whatever it stands on, openings, painted band, coping."""
    fs = feet(E, F) if foot is None else [[0, E.len, 1, foot, '']]
    fs = [f for f in fs if f[3] < R - .3]
    if not fs:
        return
    L = E.len
    at = lambda x: next((f for f in fs if f[0] <= x <= f[1]), fs[0])
    door_z = lambda x: max(at(x)[3], F if at(x)[3] < F - .3 else at(x)[3]) + .02
    ops = side_ops(sp, L, F, R - under_(), door_z, m.r)
    ops = [o for o in ops if o[0] == 'door' or (at(o[1])[3] < o[2] - .5)]
    low = R - K.CORNICE if crown else R
    base = lambda f: f[3] - (.5 if f[2] else 3.)
    shape = Polygon([(fs[0][0], base(fs[0]))] + [p for f in fs for p in ((f[0], base(f)), (f[1], base(f)))][1:] + [(fs[-1][1], low), (fs[0][0], low)]).buffer(0)
    for o in ops:
        k, x, z, w, h = o
        shape = shape.difference(Polygon(arch_shape(x, z, w, h)) if k == 'arch' else box(x - w / 2, z, x + w / 2, z + h))
    face(m, E, shape, y, foot=min(f[3] for f in fs))
    for k, x, z, w, h in ops:
        if k == 'door':
            K.reveal(m, E, x - w / 2, x + w / 2, z, z + h, y=y)
            Ey = Edge(E.at(0, y)[:2], E.at(L, y)[:2])
            K.door(m, Ey, x, z, city.doors, name)
            city.doors[-1].update(side=name, building=name)
            city.lamps.append(dict(building=name, pos=Ey.at(x + 1.05, -.35, z + 2.0).round(3).tolist(), kind='lantern', yaw=Ey.yaw, wall=.35))
        elif k == 'arch':
            arch_trim(m, E, x, z, w, h, .5, y)
            lit(m, E, x, z, w, h, y + .46)
            K.course(m, E, x - w / 2 - .2, x + w / 2 + .2, z - .2, .2, .12, .4, CAP, (1.2, 2.5), 'b', y=y)
            city.windows.append(dict(building=name, pos=E.at(x, y, z).round(3).tolist(), size=[round(w, 2), h], yaw=E.yaw, arched=True))
        elif k == 'loggia':
            K.loggia(m, Edge(E.at(0, y)[:2], E.at(L, y)[:2]), x, z, w, h, R - K.CORNICE - (.36 if frieze == 'fret' else K.FRIEZE) - z if crown else None)
            city.windows.append(dict(building=name, pos=E.at(x, y, z).round(3).tolist(), size=[round(w, 2), h], yaw=E.yaw))
        else:
            K.reveal(m, E, x - w / 2, x + w / 2, z, z + h, y=y)
            K.window(m, Edge(E.at(0, y)[:2], E.at(L, y)[:2]), x, z, w, h)
            city.windows.append(dict(building=name, pos=E.at(x, y, z).round(3).tolist(), size=[w, h], yaw=E.yaw))
    if crown:
        K.crown(m, E, R, frieze=frieze, ext0=ends[0], ext1=ends[1], y=y)
    for f in fs:        # plinth stones, broken at doors
        if f[2] in (1, 3) and R - f[3] > 2 and not inner:
            xs = [f[0]] + [v for o in sorted(ops, key=lambda o: o[1]) if o[0] == 'door' and f[0] < o[1] < f[1] for v in (o[1] - 1.02, o[1] + 1.02)] + [f[1]]
            for a, b in zip(xs[::2], xs[1::2]):
                K.course(m, E, a, b, f[3] - .1, K.PLINTH + .1, .10, .3, STONE2, (.8, 1.5), 'bd', y=y)
    for a, b, *_ in sp.get('awn', ()):
        g = sp['awn'][0][2]
        z = F + 2.95
        K.awning(m, Edge(E.at(0, y)[:2], E.at(L, y)[:2]), a * U, b * U, z, 1.7, .5, bool(g))
    if sp.get('panel'):
        w = 2.6
        x = L - w / 2 - .5
        x0, y0, x1, y1 = [v / 8 for v in CARVE['fretpanel']]
        for i in range(2):
            K.carve_quad(m, 'fretpanel' if i else 'medal', E.at(x, 0, F + .55 + i * 1.12), E.A, 1.1, 1.1, y=-.05)
    if hits:
        lo = min([base(f) for f in fs] + [F - .1])          # solid down to its own floor, where the street behind it lies higher
        m.hit(E.at(L / 2, y + .25, (lo + R) / 2), (L, .5, R - lo), axes=E.A)


SIDES = dict(S=(0, 0, 1, 0), E=(1, 0, 1, 1), N=(1, 1, 0, 1), W=(0, 1, 0, 0))


def edge(r, side):
    x0, y0, x1, y1 = r
    a, b, c, d = SIDES[side]
    X, Y = (x0, x1), (y0, y1)
    return Edge((X[a], Y[b]), (X[c], Y[d]))


OPEN = ('porch', 'arcade', 'open')
NEXT = dict(S='E', E='N', N='W', W='S')
PREV = {v: k for k, v in NEXT.items()}


def roof(m, r, R, inner=True, posts=True):
    """Slab, coping with corner posts, and a second raised course set in from the edge."""
    a, b = m.r.uniform(0, 6), m.r.uniform(.86, 1.08)

    def tone(x, y, z):          # rain lies in the middle, moss creeps in from the rim: painted on, so no two roofs match
        rim = min(x - r[0], r[2] - x, y - r[1], r[3] - y)
        v = b * (1 + .16 * sin(x * .55 + a) * sin(y * .47 + a * 2) + .08 * sin(x * 1.3 - y * .9 + a))
        g = max(0, 1 - rim / 2.2) * (.5 + .5 * sin(x * .8 + y * .6 + a))
        return (v * (1 - .30 * g), v * (1 - .08 * g), v * (.98 - .42 * g))
    m.floor('roof', box(*r), R, 4., grid=0 if m.lod else 2., rgb=tone)
    # no two rooflines alike: a low kerb, a high wall, or a low one with stepped stones standing on it
    kind = int(a * 10) % 3 if posts else 0; high = (.36, .60, .30)[kind]
    for s in 'SENW':
        E = edge(r, s)
        K.parapet(m, E, R, 0, E.len, h=high, posts=False)
        if posts:
            K.post(m, E.at(.42, .42, R - .02), E.A, .74 if m.r.random() < .7 else 1.15, .84)
            n = round(E.len / 6.5)
            for i in range(1, n):
                if kind == 2 and not m.lod:         # the pyramid's own outline, small
                    c = E.at(E.len * i / n, .35, R + high - .04)
                    for w, h0, hh in ((1.7, 0, .24), (1.05, .24, .22), (.5, .46, .20)):
                        m.block('trim', c + Z * h0, E.A, (w, .50 - h0 * .12, hh), STONE2, .03, .014, 'd')
                else:
                    K.post(m, E.at(E.len * i / n + m.r.uniform(-.5, .5), .35, R - .02), E.A, high + .26, .66)
    x0, y0, x1, y1 = r
    if inner and min(x1 - x0, y1 - y0) > 4.4:
        d = 1.25
        q = (x0 + d, y0 + d, x1 - d, y1 - d)
        for s in 'SENW':
            E = edge(q, s)
            K.course(m, E, 0, E.len, R - .03, .44, 0, .72, CAP, (1.0, 2.1), 'bd', jit=.03, chamfer=.05)
            if a > 2.4:         # three roofs in five wear a painted line
                K.band(m, E, .1, E.len - .1, R + .10, .22, 'red' if a > 4.6 else 'teal', .03, ends=False, bottom=False)
        m.floor('roof', box(q[0] + .5, q[1] + .5, q[2] - .5, q[3] - .5), R + .32, 4., grid=0 if m.lod else 2., rgb=tone)
    m.slabs.append(np.array([[(x0, y0, R), (x1, y0, R), (x1, y1, R)], [(x0, y0, R), (x1, y1, R), (x0, y1, R)]]))


def house(city, name):
    v = T.BUILD[name]
    m = city.new(name)
    r = T.m2(v['rect'])
    F, R = v['floor'], v['roof']
    K.FRIEZE = v.get('frieze') or .80
    K.PAINT['frieze'] = v['paint']
    m.tint = np.ones(3) * m.r.uniform(.95, 1.06) * np.array((1 + m.r.uniform(-.02, .03), 1, 1 - m.r.uniform(-.01, .04)))
    sp = v['sides']
    d = {s: sp[s]['d'] * U if sp[s]['k'] in OPEN else 0. for s in 'SENW'}
    inn = (r[0] + d['W'], r[1] + d['S'], r[2] - d['E'], r[3] - d['N'])
    under = R - under_()
    for s in 'SENW':
        E = edge(r, s)
        q = sp[s]
        if q['k'] not in OPEN:
            plain(city, m, name, E, F, R, q)
            continue
        fs = feet(E, F)
        zf = min([f[3] for f in fs if f[2] in (1, 2, 3)] or [F - 1])
        zf = min(zf, F)
        arched = q['k'] == 'arcade'
        n = max(1, round(E.len / (2 * U)))
        th = .74
        if arched:      # a pierced wall
            K.crown(m, E, R, ext0=1, ext1=1)
            w = E.len / n - .95
            shape = box(0, F - .02, E.len, R - K.CORNICE)
            for i in range(n):
                x = E.len * (i + .5) / n
                h = min(under - F - .12, 2.75)
                shape = shape.difference(Polygon(arch_shape(x, F, w, h)))
                arch_trim(m, E, x, F, w, h, th)
            face(m, E, shape, 0, foot=zf)
            face(m, E, shape.intersection(box(0, F, E.len, under + .1)), th, foot=F, back=True, tone=.8)
            for i in range(n + 1):
                x = min(E.len - .3, max(.3, E.len * i / n))
                m.hit(E.at(x, th / 2, (zf + under) / 2), (.95 if 0 < i < n else .6, th, under - zf), axes=E.A)
                if 0 < i < n:
                    K.carve_quad(m, 'pierA' if i % 2 else 'pierB', E.at(x, 0, F + .5), E.A, .62, 1.4, y=-.03)
        else:
            K.beam(m, E, R, 0, E.len, th, 1, 1)
            for i in range(n + 1):
                if i == n and sp[NEXT[s]]['k'] in ('porch', 'open'):
                    continue            # that side sets the shared corner pier
                x = .46 + (E.len - .92) * i / n
                K.pier(m, E.at(x, .46, F - .02), E.A, under - F + .02, .92 if q['k'] == 'open' else .84, carved=('pierA' if i % 2 else 'pierB'))
        if F - zf > .1 or True:
            for f in fs:
                if f[3] < F + .05 and f[2] != 4 :
                    face(m, E, box(f[0], f[3] - (.5 if f[2] else 3), f[1], F - .02), 0, foot=f[3])
        for i in range(n):
            if i % 2 == (0 if n > 2 else i % 2):
                city.lamps.append(dict(building=name, pos=E.at(E.len * (i + .5) / n, 1.25, under - .55).round(3).tolist(), kind='lantern', yaw=E.yaw, hang=.55))
        if name == 'LowerMarket':
            for i in range(n):
                if (i + 'SEN'.find(s)) % 2 == 0:
                    x = .46 + (E.len - .92) * (i + .5) / n
                    counter(m, E, x, F, (E.len - .92) / n - 1.25, front=.18, shelves=False)
                    city.reserve.append(dict(kind='market stall', building=name, pos=E.at(x, .5, F + 1.).round(3).tolist(), size=[2.2, .6]))
                K.pole(m, E.at(.9 + (E.len - .92) * i / n, .5, under - .5), E.at(.02 + (E.len - .92) * (i + 1) / n, .5, under - .5), .035, 5)
        for a, b, g in q.get('awn', ()):
            K.awning(m, E, a * U, b * U, under + .12, 1.9, .5, bool(g))
        # wall behind, looking the same way
        Ei = edge(inn, s)
        back = dict(k='wall', loggia=True, door=[x - (d[PREV[s]] / U) for x in q.get('door', ())], win=q.get('win'), awn=())
        if q['k'] == 'open' or q.get('shop'):
            back['win'] = 0
        if Ei.len > 2:
            plain(city, m, name, Ei, F, R - .9, back, foot=F, crown=False, inner=True)
            if q.get('shop'):
                k = max(1, round(Ei.len / 3.4))
                for i in range(k):
                    x = Ei.len * (i + .5) / k
                    counter(m, Ei, x, F, min(2.6, Ei.len / k - .5))
                    if not any(abs(x - q * U) < 1.9 for q in back['door']):
                        K.lattice(m, Ei, x, F + 2.02, min(2.2, Ei.len / k - .9), min(.72, under - F - 2.3))      # light over the shelves
                    city.reserve.append(dict(kind='shop shelf', building=name, pos=Ei.at(x, -.1, F + 1.).round(3).tolist(), size=[2.2, .5]))
            elif q['k'] == 'open':
                k = max(1, round(Ei.len / 3.6))
                for i in range(k):
                    x = Ei.len * (i + .5) / k
                    p = Ei.at(x, -.5)
                    if not any(abs(x - o * U) < 2.1 for o in back['door']) and not any(hypot(p[0] - h[0] * U, p[1] - h[1] * U) < 2.6 for h in v.get('hearth', ())):
                        K.lattice(m, Ei, x, F + 1.75, min(2.2, Ei.len / k - .9), .95)
        # end walls of the porch look inward
        for e, nb in ((0, PREV[s]), (1, NEXT[s])):
            if sp[nb]['k'] in OPEN:
                continue
            p, q2 = (E.at(0, 0)[:2], E.at(0, d[s])[:2]) if e == 0 else (E.at(E.len, d[s])[:2], E.at(E.len, 0)[:2])
            e2 = Edge(p, q2)
            face(m, e2, box(0, F - .1, e2.len, R - .9), -.45, foot=F, tone=.92)      # half a metre inside the outer skin
    # porch floors and ceilings
    ring = box(*r).difference(box(*inn)) if any(d.values()) else None
    if ring is not None and not ring.is_empty:
        m.floor('flags', ring, F, 4., grid=2.4)
        m.floor('wood', ring, R - 1.02, 2., rgb=.6, down=True)
        for t in constrained_delaunay_triangles(ring).geoms:
            m.slabs.append(np.column_stack((np.array(orient(t).exterior.coords)[:3, :2], np.full(3, F)))[None])
        if not city.lod:
            for s in 'SENW':
                if not d[s]:
                    continue
                E = edge(r, s)
                n = max(2, round(E.len / 1.4))
                for i in range(1, n):
                    K.timber(m, E.at(E.len * i / n, .7, R - 1.14), E.at(E.len * i / n, d[s] - .02, R - 1.14), .18, .22)
    roof(m, r, R)
    for x0, y0, x1, y1, h in v['up']:
        u = T.m2((x0, y0, x1, y1))
        for i, s in enumerate('SENW'):
            E = edge(u, s)
            clear = all(R_.at(*E.at(E.len * t, -.9)[:2])[2] == name for t in (.2, .5, .8))
            plain(city, m, name, E, R + .2, R + h, dict(k='wall', win=1 if E.len < 6 else 2, loggia=E.len > 2.6), foot=R - .05 if clear else None, frieze='fret' if h < 4 else 'frieze', inner=True, hits=False)
        roof(m, u, R + h, inner=False)
        m.hit(((u[0] + u[2]) / 2, (u[1] + u[3]) / 2, R + h / 2), (u[2] - u[0], u[3] - u[1], h))
    if v['flue']:
        x, y = v['flue'][0] * U, v['flue'][1] * U
        for i in range(4):
            m.block('trim', np.array((x, y, R - .1 + i * .7)), axes(0), (1.25 - .07 * i, 1.25 - .07 * i, .7), STONE2, .035, .02, 'd')
        m.block('trim', np.array((x, y, R + 2.7)), axes(0), (1.35, 1.35, .24), CAP, .04, .015, '')
        m.hit((x, y, R + 1.3), (1.2, 1.2, 2.8))
        city.reserve.append(dict(kind='smoke', building=name, pos=[x, y, R + 3.]))
    for hx, hy, side in v.get('hearth', ()):
        E = Edge((hx * U - 2, hy * U), (hx * U + 2, hy * U))
        hearth(city, m, name, E, 2., F)
    if name == 'Forge':         # the smith sells over a counter in the bay nearest the quay stair
        E = edge(r, 'S')
        counter(m, E, .46 + (E.len - .92) * 3.5 / 4, F, (E.len - .92) / 4 - 1.25, front=.18, shelves=False)
    on_roof(city, m, name, r, R, v)
    greenery(city, m, name, r, R, v)
    K.FRIEZE, K.PAINT['frieze'] = .80, 'frieze'
    return m


def counter(m, E, x, F, w, front=-1.15, shelves=True):
    """A stone shop counter with painted face and two shelves behind it, part of the building."""
    a = Edge(E.at(x - w / 2, front)[:2], E.at(x + w / 2, front)[:2])
    yc = front + .30
    m.block('trim', E.at(x, yc, F), E.A, (w, .56, .86), STONE1, .025, .01, 'd')
    K.band(m, a, .06, w - .06, F + .3, .34, 'fret', .012, ends=False, bottom=False)
    m.block('trim', E.at(x, yc, F + .86), E.A, (w + .14, .72, .12), CAP, .03, .01, '')
    m.hit(E.at(x, yc, F + .49), (w, .6, .98), axes=E.A)
    for z in (1.25, 1.85) if shelves else ():
        m.block('wood', E.at(x, -.17, F + z), E.A, (w, .34, .06), K.beam_uv, 0, 0, 'b')


def hearth(city, m, name, E, x, F, w=2.5, d=1.45):
    """A stone fire: bench-high bed, arched hood of real voussoirs, a lit throat."""
    m.block('trim', E.at(x, -d / 2, F), E.A, (w, d, .72), STONE2, .04, .015, 'bd')
    m.block('trim', E.at(x, -d / 2 - .04, F + .72), E.A, (w + .14, d + .1, .14), CAP, .04, .012, 'b')
    z, r = F + .86, w / 2 - .42
    shape = box(x - w / 2 + .06, z, x + w / 2 - .06, z + r + .75).difference(Polygon(arch_shape(x, z, 2 * r, r + .25)))
    yf = -d + .22
    face(m, E, shape, yf, foot=F - 1)
    arch_trim(m, E, x, z, 2 * r, r + .25, .8, yf)
    for s, xx in ((-1, x - w / 2 + .06), (1, x + w / 2 - .06)):
        e = Edge(E.at(xx, 0)[:2], E.at(xx, yf)[:2]) if s < 0 else Edge(E.at(xx, yf)[:2], E.at(xx, 0)[:2])
        face(m, e, box(0, z, e.len, z + r + .75), 0, foot=F - 1)
    m.block('trim', E.at(x, (yf - .06) / 2, z + r + .72), E.A, (w + .06, -yf + .14, .2), CAP, .04, .012, 'b')
    h = r + .25
    p = [E.at(x - r, yf + 1.1, z), E.at(x + r, yf + 1.1, z), E.at(x + r, yf + 1.1, z + h), E.at(x - r, yf + 1.1, z + h)]
    m.poly('trim', p, [(0, .5), (.4, .5), (.4, .4), (0, .4)], E.A @ (0, -1, 0), (.30, .16, .09))
    m.poly('soil', [E.at(x - r, yf, z + .04), E.at(x + r, yf, z + .04), E.at(x + r, yf + 1.1, z + .04), E.at(x - r, yf + 1.1, z + .04)], [(0, 0), (.5, 0), (.5, .4), (0, .4)], (0, 0, 1), (.5, .3, .2))
    m.hit(E.at(x, -d / 2, F + 1.1), (w, d, 2.2), axes=E.A)
    city.lamps.append(dict(building=name, pos=E.at(x, yf - .1, z + .45).round(3).tolist(), kind='forge' if name == 'Forge' else 'hearth', at=E.at(x, yf + .56, z + .04).round(3).tolist(), width=1., mouth=True))
    city.reserve.append(dict(kind='fire', building=name, pos=E.at(x, yf + .56, z + .05).round(3).tolist()))


def board_roof(m, f, L, W, zs, rows=1):
    """Adzed boards laid down a slope, in courses that lap like tiles, no two of a length: the owner wants no thatch in Tsonac. f places a point, zs gives the slope's height at y."""
    v0, v1 = [q / 2 for q in K.WOOD['beam']]
    n = 1 if m.lod else max(4, round(L / .46))
    rows = 1 if m.lod else rows
    dn = 1 if zs(1.) < zs(-1.) else -1          # which way the slope falls
    foot, run = W / 2 + .28, W + .5
    def lay(p, uv, c, up):
        p, uv, c = np.array(p), np.array(uv), np.array(c)
        if (np.cross(p[1] - p[0], p[2] - p[0]) @ up) < 0:
            p, uv, c = p[::-1], uv[::-1], c[::-1]
        m.poly('wood', p, uv, None, c)
    for r in range(rows):       # from the eave up, each course over the one below
        for i in range(n):
            a, b = -L / 2 - .22 + (L + .44) * i / n, -L / 2 - .22 + (L + .44) * (i + 1) / n - (.012 if i < n - 1 else 0)
            lo, hi = foot - run * r / rows + m.r.uniform(.0, .07), foot - run * (r + 1) / rows - (m.r.uniform(0, .10) if r == rows - 1 else .14)
            lift = .075 + .008 * (i % 2)
            thick = .05 if r else 0
            low = [f(x, dn * lo, zs(dn * lo) + lift + thick) for x in (a, b)]
            high = [f(x, dn * hi, zs(dn * hi) + lift) for x in (b, a)]
            u, t = m.r.random(), (lo - hi) / 2
            c = np.full(3, m.r.uniform(.72, 1.))
            top = c if r == rows - 1 else c * .55         # shaded where the next course lies over it
            uv = [(u, v0), (u, v1), (u + t, v1), (u + t, v0)]
            lay(low + high, uv, [c, c, top, top], np.array((0, 0, 1.)))
            lay([q - Z * .045 for q in low + high], uv, [c * .62] * 4, np.array((0, 0, -1.)))
            if not m.lod:               # the sawn ends of the boards
                e = m.r.uniform(.040, .050)
                under = [q - Z * e for q in low]
                lay([under[0], under[1], low[1], low[0]], [(u + .06, v0), (u + .06, v1), (u, v1), (u, v0)], [c * .45, c * .45, c, c], f(0, dn, 0) - f(0, 0, 0))
                for k, side in ((0, -1), (n - 1, 1)):       # and the thickness of the roof at its two ends
                    if i == k:
                        g, h_ = (low[0], high[1]) if side < 0 else (low[1], high[0])
                        lay([g - Z * .045, h_ - Z * .045, h_, g], [(u, v0 + .02), (u + t, v0 + .02), (u + t, v0), (u, v0)], [c * .5, c * .5, c, c], f(side, 0, 0) - f(0, 0, 0))


def board_shade(m, o, A, L, W, h=2.2):
    """Four posts, two rails and a sloping roof of lapped boards, their ends uneven."""
    f = lambda x, y, z: o + A @ (x, y, z)
    zs = lambda y: h + .20 - .42 * (y / W + .5)
    if not m.lod:
        for y in (-W / 2 + .12, W / 2 - .12):
            for x in (-L / 2 + .12, L / 2 - .12):
                K.timber(m, f(x, y, 0), f(x, y, zs(y)), .10, chamfer=0)
                tie(m, f(x, y, zs(y) - .10), .13, .13, A, 3, .014)
            K.timber(m, f(-L / 2 - .15, y, zs(y) + .01), f(L / 2 + .15, y, zs(y) + .01), .08, chamfer=0)
    board_roof(m, f, L, W, zs)


def roof_tank(city, m, o, A, L, W):
    """A rain cistern let into the roof: a stone rim with a painted band, and still water a hand below it."""
    for q, s in (((0, -W / 2 + .15), (L, .30)), ((0, W / 2 - .15), (L, .30)), ((-L / 2 + .15, 0), (.30, W - .6)), ((L / 2 - .15, 0), (.30, W - .6))):
        m.block('trim', o + A @ (*q, 0), A, (*s, .60), STONE1, .03, .012, 'd')
        m.block('trim', o + A @ (*q, .60), A, (s[0] + .06, s[1] + .06, .12), CAP, .03, .012, 'd')
    for s in range(4):
        B, l, w = A @ axes(s * pi / 2), (L if s % 2 == 0 else W), (W if s % 2 == 0 else L)
        K.band(m, Edge((o + B @ (-l / 2, -w / 2, 0))[:2], (o + B @ (l / 2, -w / 2, 0))[:2]), .05, l - .05, o[2] + .24, .26, 'fret', .012, ends=False, bottom=False)
    p = np.array([o + A @ (x * (L / 2 - .28), y * (W / 2 - .28), .30) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.poly('flags', p, p[:, :2] / 4, (0, 0, 1), (.16, .24, .22))
    m.hit(o + Z * .36, (L, W, .72), axes=A)
    size = np.abs(A[:2, :2]) @ (L - .56, W - .56)
    city.reserve.append(dict(kind='water', pos=(o + Z * .50).round(3).tolist(), size=size.round(2).tolist(), note='a rain cistern on a roof'))


def drying_line(m, o, A, L, skins):
    """Two poles and a rope of skins or cloth drying."""
    if m.lod:
        return
    a, b = o + A @ (-L / 2, 0, 0), o + A @ (L / 2, 0, 0)
    for p in (a, b):
        K.timber(m, p, p + Z * 2.05, .10, chamfer=0)
        tie(m, p + Z * 1.93, .13, .13, A, 3, .014)
    P = [a + (b - a) * i / 4 + Z * (1.93 - .16 * 4 * (i / 4) * (1 - i / 4)) for i in range(5)]
    for p, q in zip(P, P[1:]):
        K.pole(m, p, q, .015, 3, 'rope', rgb=(1, 1, 1))
        if m.r.random() < .85:
            hide(m, (p + q) / 2 + Z * .02, (q - p) / np.linalg.norm(q - p), A[:, 1], min(.8, L / 4), m.r.uniform(1.0, 1.4), skins)


def on_roof(city, m, name, r, R, v):
    """What people built up there: a stairhead, a shade frame, a garden bed. No two neighbours carry the same set."""
    busy = [T.m2(u) for u in v['up']] + ([(v['flue'][0] * U - .8, v['flue'][1] * U - .8, v['flue'][0] * U + .8, v['flue'][1] * U + .8)] if v['flue'] else [])
    i = sorted(T.BUILD).index(name)
    kinds = (['reed', 'bed', 'line', 'hatch'], ['tank', 'shade', 'bed', 'bed'], ['line', 'reed', 'tank', 'bed'], ['hatch', 'bed', 'reed', 'line'], ['shade', 'tank', 'bed', 'line'])[i % 5]
    for j, u in enumerate(v['up']):         # the upper roofs are used too, wherever there is room to stand
        u = T.m2(u[:4])
        w, d = u[2] - u[0] - 1.6, u[3] - u[1] - 1.6
        A, L, W = (axes(0), w, d) if w >= d else (axes(pi / 2), d, w)
        o = np.array(((u[0] + u[2]) / 2, (u[1] + u[3]) / 2, R + v['up'][j][4]))
        if W > 1.6 and L > 2.6 and (i + j) % 3 != 2:
            board_shade(m, o + A @ (L / 2 - 1.25, 0, 0), A, 2.5, min(W, 2.2), 2.0)
            if L > 5:
                planter(city, m, o + A @ (-L / 2 + .8, 0, 0), A, 1.5, min(W, 1.2), .5)
        elif W > 1.2 and L > 2.4:
            planter(city, m, o, A, min(L, 3.2), min(W, 1.5), .5)
    # the raised middle of the roof, on a half-metre lattice
    x0, y0, x1, y1 = r[0] + 2.1, r[1] + 2.1, r[2] - 2.1, r[3] - 2.1
    for kind in kinds:
        w, d = dict(shade=(3.0, 2.3), hatch=(1.7, 1.5), bed=(2.6, 1.3), reed=(3.0, 2.3), tank=(2.6, 1.8), line=(3.4, .8))[kind]
        turn = m.r.random() < .5
        if turn:
            w, d = d, w
        spots = [(x, y) for x in np.arange(x0 + w / 2, x1 - w / 2 + .01, .5) for y in np.arange(y0 + d / 2, y1 - d / 2 + .01, .5)
                 if not any(b[0] - .7 < x + w / 2 and b[2] + .7 > x - w / 2 and b[1] - .7 < y + d / 2 and b[3] + .7 > y - d / 2 for b in busy)]
        if not spots:
            continue
        x, y = m.r.choice(spots)
        busy.append((x - w / 2, y - d / 2, x + w / 2, y + d / 2))
        o = np.array((x, y, R + .28))
        A = axes(pi / 2 if turn else 0.)
        L, W = (d, w) if turn else (w, d)
        if kind == 'bed':
            planter(city, m, o, A, L, W, .55)
        elif kind == 'reed':
            board_shade(m, o, A, L, W)
        elif kind == 'tank':
            roof_tank(city, m, o, A, L, W)
        elif kind == 'line':
            drying_line(m, o, A, L, name in ('SmokeHouse', 'QuayHouse', 'FruitReturn'))     # homes dry their cloth
        elif kind == 'hatch':
            for j, h in enumerate((.55, .55)):
                m.block('trim', o + Z * j * .55, A, (L - .08 * j, W - .08 * j, h), STONE2 if j else STONE1, .04, .015, 'd')
            m.block('trim', o + Z * 1.1, A, (L + .16, W + .16, .22), CAP, .045, .015, 'b')
            m.hit(o + Z * .66, (L, W, 1.32), axes=A)
        elif 'cloth' in m.tri or len(m.tri) < 8:
            if city.lod:
                continue
            for a in (-1, 1):
                for b in (-1, 1):
                    p, h = o + A @ (a * (L / 2 - .1), b * (W / 2 - .1), 0), 2.15 + .12 * b
                    K.pole(m, p, p + Z * h, .06, 6)
                    with K.aside(m, p):
                        m.block('trim', p, A, (.30, .30, .17), STONE2, .04, .014, 'd', taper=.03); K.wrap(m, p + Z * (h - .12), np.eye(3), .062, .062, 3, sides=6)
                    K.braces(m, p + Z * (h - .03), A, (-a,), .10, .36)
            E = Edge((o + A @ (-L / 2, W / 2 - .1, 0))[:2], (o + A @ (L / 2, W / 2 - .1, 0))[:2])
            K.awning(m, E, 0, E.len, R + 2.55, W - .1, .24, bool(i % 2), posts=False, back=True)


def greenery(city, m, name, r, R, v):
    """Growth spilling from the roof edge, and stone planters on the roof whose plants the place supplies."""
    k = 0
    for s in 'SENW':
        E = edge(r, s)
        n = max(1, round(E.len / 2.9))
        for i in range(n):
            if m.r.random() < (.8 if v['sides'][s]['k'] == 'wall' else .7):
                x = E.len * (i + m.r.choice((.08, .92, .5) if v['sides'][s]['k'] == 'wall' else (.04, .96))) / n
                x = min(E.len - .7, max(.7, x))
                if any(abs(x - q * U) < 1.6 for q in v['sides'][s].get('door', ())) and v['sides'][s]['k'] == 'wall':
                    continue
                K.vines(m, E, x, R + .40, m.r.uniform(1.5, 2.9), m.r.choice((1.4, 2.0, 2.7, 3.5)), k)
                k += 1
    ups = [T.m2(u) for u in v['up']]
    for i in range(6):
        s = 'SENW'[i % 4]
        E = edge(r, s)
        p = E.at(m.r.choice((1.5, E.len - 1.5, m.r.uniform(1.5, E.len - 1.5))), 1.0, R)
        if any(u[0] - 1.2 < p[0] < u[2] + 1.2 and u[1] - 1.2 < p[1] < u[3] + 1.2 for u in ups):
            continue
        if v['flue'] and hypot(p[0] - v['flue'][0] * U, p[1] - v['flue'][1] * U) < 1.8:
            continue
        planter(city, m, p, E.A, m.r.uniform(1.5, 2.8))


def planter(city, m, o, A, w=1.6, d=.9, h=.5):
    for q, s in (((0, -d / 2 + .08, 0), (w, .16, h)), ((0, d / 2 - .08, 0), (w, .16, h)), ((-w / 2 + .08, 0, 0), (.16, d - .32, h)), ((w / 2 - .08, 0, 0), (.16, d - .32, h))):
        m.block('trim', o + A @ np.array(q), A, s, STONE1, .02, .008, 'd')
    p = np.array(((-w / 2 + .1, -d / 2 + .1, h - .1), (w / 2 - .1, -d / 2 + .1, h - .1), (w / 2 - .1, d / 2 - .1, h - .1), (-w / 2 + .1, d / 2 - .1, h - .1)))
    m.poly('soil', p @ A.T + o, p[:, :2] / 2, (0, 0, 1))
    m.hit(o + Z * h / 2, (w, d, h), axes=A)
    city.reserve.append(dict(kind='planter', pos=(o + Z * (h - .1)).round(3).tolist(), size=[round(w - .3, 2), round(d - .3, 2)], along=[float(v) for v in A[:2, 0]]))


# -- streets -------------------------------------------------------------------------------------------------------
def drop_wall(m, E, x0, x1, low, top, water=False, coping=True):
    face(m, E, box(x0, low - (3.2 if water else .5), x1, top - .24), foot=max(low, 0), mat='wallwet' if low < 1.2 else 'wall')
    if coping and top - low > 2.3 and x1 - x0 > 2:
        if not water:
            K.band(m, E, x0, x1, top - .26 - .55, .55, 'panels', .05)
        for i in range(round((x1 - x0) / 4)):
            if m.r.random() < .75:
                vx = x0 + 1.2 + (x1 - x0 - 2.4) * m.r.random()
                if water and any(abs(E.at(vx)[1] - yc) < 3.4 for yc in LANDINGS):
                    continue
                K.vines(m, E, vx, top + .1, m.r.uniform(1.4, 2.4), min(top - low, m.r.uniform(1.4, 3.2)), i, y=-.10)
        # engaged piers break a long wall, each under its own capstone
        n = round((x1 - x0) / 4.2)
        for i in range(n if x1 - x0 > 5 else 0):
            x = x0 + (x1 - x0) * (i + .5) / n
            if water and any(abs(E.at(x)[1] - yc) < 3.1 for yc in LANDINGS):
                continue            # never in the mouth of a water stair
            H = top - low
            z = low - 1.9
            H += 1.6
            k = max(2, round(H / .75))
            for j in range(k):
                m.block('trim', E.at(x, .02, z + (H + .02) * j / k), E.A, (.98 - .02 * j, .62 - .02 * j, (H + .02) / k), STONE1 if j % 2 else STONE2, .035, .016, 'bdu', rgb=np.full(3, m.r.uniform(.88, 1.06)))
            if H > 4.4 and not water:
                K.carve_quad(m, 'pierA' if i % 2 else 'pierB', E.at(x, 0, low + .75), E.A, .60, 1.36, y=-.305)
            m.block('trim', E.at(x, .06, top - .28), E.A, (1.18, .92, .34), CAP, .045, .015, 'b')
    if coping:
        K.course(m, E, x0, x1, top - .26, .27, .10, .62, CAP, (1.1, 2.1), 'bd', jit=.014)
    m.hit(E.at((x0 + x1) / 2, .3, (top + low - .5) / 2), (x1 - x0, .6, top - low + .5), axes=E.A)


def borders(city, m, r, z, bed=False):
    """Finish the edges of a flat: retaining wall and guard above a drop, a kerb beside planting."""
    for s in 'SENW':
        E = edge(r, s)
        for x0, x1, k, h, who in feet(E, z):
            if x1 - x0 < .1 or (k == R_.HOUSE and (h > z - .2)):
                v = T.BUILD.get(who)
                if v and x1 - x0 > .1 and z - v['floor'] > .3 and v['sides'][dict(S='N', N='S', E='W', W='E')[s]]['k'] in OPEN and not bed:
                    with K.aside(m, E.at(x0)):          # an open gallery stands lower: the flat it looks at is held up by a wall, not by nothing
                        drop_wall(m, E, x0, x1, v['floor'], z)
                if x1 - x0 > 1.9 and not bed:
                    K.litter(m, E, x0, x1, z)
                continue
            if k == 0 and any(hypot(*(E.at((x0 + x1) / 2)[:2] - np.array(g['at']) * U)) < 5.5 for g in T.GATES.values()) and abs(E.d[0]) > .9:
                continue
            drop = z - h
            quay = E.a[0] > T.QUAY_EDGE - .1 and E.b[0] > T.QUAY_EDGE - .1
            if drop > .14:
                drop_wall(m, E, x0, x1, h, z, water=h < .8, coping=not bed)
                if bed:
                    K.course(m, E, x0, x1, z - .3, .5, .06, .4, STONE2, (1.0, 2.0), 'bd', jit=.02)
                elif drop > .8 and not quay and not (k == R_.STAIR and drop < .4):
                    K.parapet(m, E, z, x0, x1, h=.66)
            elif not bed and k == R_.BED and abs(drop) < .3:
                K.course(m, E, x0, x1, z - .05, .27, -.02, .34, STONE2, (.9, 1.8), 'd', jit=.015, y=-.36)


def streets(city):
    # the flights first: a stair's own posts come before those of a guard that meets it
    for i, (name, x0, y0, x1, y1, up, a, b) in enumerate(T.STAIRS):
        m = city.mesh.get('Street_' + name) or city.new('Street_' + name)
        r = T.m2((x0, y0, x1, y1))
        n = round((b - a) / RISE)
        d = dict(N=(0, 1), S=(0, -1), E=(1, 0), W=(-1, 0))[up]
        o = dict(N=(r[0], r[1]), S=(r[0], r[3]), E=(r[0], r[1]), W=(r[2], r[1]))[up]
        run = (r[3] - r[1]) if up in 'NS' else (r[2] - r[0])
        K.stair(m, box(*r), o, d, a, b, n, run / n)
        if not city.lod:                # long dressed stones at the head, so the paving ends at a mason's edge
            D, X_ = np.array((*d, 0.)), np.array((-d[1], d[0], 0.)); W = r[2] - r[0] if up in 'NS' else r[3] - r[1]
            c = np.array(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, b - .06)) + D * (run / 2 + .20); k = max(1, round(W / 1.2))
            for j in range(k):
                m.block('trim', c + X_ * W * ((j + .5) / k - .5), np.stack((X_, -D if np.cross(X_, -D)[2] > 0 else D, Z), 1), (W / k - .02, .40, .06 + m.r.uniform(.012, .020) / 3), STONE2, .012, .002, 'dlrfb', rgb=np.full(3, m.r.uniform(.84, 1.02)))
        for s in 'SENW':
            E = edge(r, s)
            if abs(E.d @ np.array(d)) < .5:
                continue
            fs = feet(E, a)
            solid = [f for f in fs if f[2] == R_.HOUSE or f[3] > b - .2]
            if len(solid) == len(fs):
                v = T.BUILD.get(fs[0][4]) if fs else None
                if v and v['sides'][dict(S='N', N='S', E='W', W='E')[s]]['k'] in OPEN and v['floor'] < b - .3:       # seen from inside an open gallery: the flight has a side after all
                    lo, u = v['floor'] - .4, E.d @ np.array(d) > 0; za, zb = (a, b) if u else (b, a)
                    zz = [(0, lo), (E.len, lo), (E.len, max(zb, lo)), (0, max(za, lo))]
                    with K.aside(m, E.at(0)):
                        face(m, E, Polygon(zz).buffer(0), -.004, foot=v['floor'])
                    for i in range(4):          # solid as far up as the steps behind it
                        top = za + (zb - za) * (i + (0 if u else 1)) / 4
                        if top > lo + .1:
                            m.hit(E.at(E.len * (i + .5) / 4, .1, (lo + top) / 2), (E.len / 4, .2, top - lo), axes=E.A)
                continue
            up_ = E.d @ np.array(d) > 0
            p, q = (E.a, E.b) if up_ else (E.b, E.a)
            w = np.array((E.d[1], -E.d[0]))
            low = min(f[3] for f in fs)
            K.cheek(m, p - w * .24, q - w * .24, a, b, .48, .40, down=.7)
            zz = [(0, low - .4), (E.len, low - .4), (E.len, b if up_ else a), (0, a if up_ else b)]
            face(m, E, Polygon(zz).buffer(0), -.004, foot=low)
    way = None
    for name in T.FLATS:
        m = city.mesh.get('Street_' + name) or city.new('Street_' + name)
        own = sum(ord(c) * (i + 1) for i, c in enumerate(name))
        for q in T.FLATS[name]:
            r = T.m2(q)

            def tone(x, y, z, a=own % 7):
                v = 1. + .15 * sin(x * .37 + a) * sin(y * .29 + a * 2) + .09 * sin(x * .83 + y * .61 + a)
                i, j = (y / U - T.Y0) / T.STEP - .5, (x / U - T.X0) / T.STEP - .5
                far = GRIME[min(max(round(i), 0), GRIME.shape[0] - 1), min(max(round(j), 0), GRIME.shape[1] - 1)]      # metres from the nearest wall or bed
                d, w = min(1., far / 1.3), min(1., max(0., (far - 1.2) / 1.8))
                v *= (.66 + .34 * d) * (1 + .10 * w)                      # soil and moss gather where nobody treads; the middle is walked pale
                return (v * (.97 + .05 * d), v, v * (.86 + .13 * d))
            g = box(*r)
            if name == 'Quay':
                g = g.difference(Point(*T.RING[:2]).buffer(T.RING[2] - .3, quad_segs=6))
            if name == 'HistSquare' and not city.lod:
                way = way if q is not T.FLATS[name][0] else procession(m, q[4], tone); g = g.difference(way)
            m.floor('flags', g, q[4], 4., grid=0 if city.lod else .8 * U, rgb=tone, rot=(own % 12) * pi / 6 + .2)      # each street is laid its own way
            for t in constrained_delaunay_triangles(box(*r) if name == 'HistSquare' else g).geoms:
                m.slabs.append(np.column_stack((np.array(orient(t).exterior.coords)[:3, :2], np.full(3, q[4])))[None])
            borders(city, m, r, q[4])
    m = city.new('Beds')
    done = np.zeros_like(R_.kind, bool)
    for q in T.BEDS:
        s = R_.box(q[:4])
        own = (R_.kind[s] == R_.BED) & ~done[s]
        if not own.any():
            continue
        # the part of the bed that is still bed
        gs = [box(*T.m2((R_.cx[s[1]][j] - .125, R_.cy[s[0]][i] - .125, R_.cx[s[1]][j] + .125, R_.cy[s[0]][i] + .125))) for i, j in zip(*np.nonzero(own))]
        g = unary_union(gs)
        done[s] |= own
        m.floor('soil', g.simplify(.002), q[4] - .02, 3., grid=0)
        bed_stones(m, g, q[4])
        for t in constrained_delaunay_triangles(g).geoms:
            m.slabs.append(np.column_stack((np.array(orient(t).exterior.coords)[:3, :2], np.full(3, q[4])))[None])
        for p in getattr(g, 'geoms', [g]):
            borders(city, m, p.bounds, q[4], bed=True)
            city.reserve.append(dict(kind='planting', pos=[*p.centroid.coords[0], q[4]], bounds=[round(v, 2) for v in p.bounds], area=round(p.area, 1), poly=p))
    seams(city)


def seams(city):
    """Where one paving meets another a row of long dressed stones lies between, as a mason would finish it."""
    if city.lod:
        return
    flat = [(n, box(*T.m2(q)), q[4]) for n in T.FLATS for q in T.FLATS[n]]
    pairs = [(a, p, z, q) for i, (a, p, z) in enumerate(flat) for b, q, y in flat[i + 1:] if a != b and abs(z - y) < .02]
    for k, v in T.BUILD.items():
        for s in 'SENW':
            if v['sides'][s]['k'] in OPEN:
                E = edge(T.m2(v['rect']), s); side = LineString([E.at(.5)[:2], E.at(E.len - .5)[:2]]).buffer(.02, cap_style='flat')
                pairs += [(a, p, z, side) for a, p, z in flat if abs(z - v['floor']) < .02]
    for a, p, z, q in pairs:
        l = p.boundary.intersection(q if q.area < 1 else q.boundary)
        if l.geom_type != 'LineString':
            l = linemerge(l) if l.geom_type == 'MultiLineString' else l
            l = max((g for g in getattr(l, 'geoms', [l]) if g.geom_type == 'LineString'), key=lambda g: g.length, default=None)
        if l is None or l.length < .9:
            continue
        m = city.mesh['Street_' + a]; u, w = np.array(l.coords[0]), np.array(l.coords[-1]); d = (w - u) / l.length; n = max(1, round(l.length / 1.25))
        for i in range(n):
            c = u + d * l.length * (i + .5) / n
            m.block('trim', np.array((*c, z - .06)), np.array(((d[0], -d[1], 0), (d[1], d[0], 0), (0, 0, 1.))), (l.length / n - .02, m.r.uniform(.36, .42), .06 + m.r.uniform(.012, .022) / 3), STONE2, .012, .002, 'dlrfb', rgb=np.full(3, m.r.uniform(.82, 1.02)))


# -- the pyramid ---------------------------------------------------------------------------------------------------
SUMMIT = S + 48 * RISE


def xanmeer(city):
    """Three great tiers, two flights that splay like open arms either side of a painted portal, an open temple."""
    m = city.new('Xanmeer')
    yc, x0 = T.PYR['y'], T.PYR['x0']
    tiers = [((x0, yc - 9 * U, -11.2 * U, yc + 9 * U), S, S + 16 * RISE), ((x0 + 1.1 * U, yc - 7.7 * U, -13.75 * U, yc + 7.7 * U), S + 16 * RISE, S + 32 * RISE),
             ((x0 + 2.2 * U, yc - 6.4 * U, -29.4, yc + 6.4 * U), S + 32 * RISE, SUMMIT)]
    n, go, w = 48, .29, 2.5 * U
    run = n * go
    th = np.radians(17)
    head_x = -29.25
    arms = unary_union([LineString([(head_x - .2, yc + s * 4.5 * U), (head_x + run * cos(th), yc + s * (4.5 * U + run * sin(th)))]).buffer(w / 2 + 1.1, cap_style='flat') for s in (-1, 1)])
    for i, (r, a, b) in enumerate(tiers):
        for s in 'SENW':
            E = edge(r, s)
            sp = dict(k='wall', win=0)
            if s in 'WNS' and i < 2:
                sp = dict(k='wall', win=0 if i == 0 else round(E.len / (3 * U)))
            if s == 'E' and i == 0:
                sp = dict(k='wall', win=0)
            plain(city, m, 'Xanmeer', E, a, b, sp, foot=a, hits=False, crown=False)
            line = LineString([E.at(0, -.1)[:2], E.at(E.len, -.1)[:2]])
            cut = line.difference(arms) if s == 'E' else line       # nothing crosses the great flights
            for q in getattr(cut, 'geoms', [cut]):
                u0, u1 = sorted(((np.array(q.coords[j]) - E.a[:2]) @ E.d[:2]) for j in (0, -1))
                if u1 - u0 > .3:
                    K.crown(m, E, b, u0, u1, ext0=float(u0 < .01), ext1=float(u1 > E.len - .01))
                    K.parapet(m, E, b, u0, u1, h=.42, posts=False)
            if s != 'E':          # battered fins carry each tier
                fins = round(E.len / (3 * U))
                for j in range(fins + 1):
                    fin(m, E, min(E.len - .6, max(.6, E.len * j / fins)), a, b - .30, 1.15, 1.5 if i else 1.1)
        nxt = tiers[i + 1][0] if i < 2 else None
        top = box(*r) if nxt is None else box(*r).difference(box(*nxt))
        m.floor('roof' if nxt else 'flags', top, b, 4., grid=4.)
        m.hit(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (a + b) / 2), (r[2] - r[0], r[3] - r[1], b - a))
    # flights
    for s in (-1, 1):
        up = np.array((-cos(th), -s * sin(th)))
        t = np.array((-up[1], up[0]))
        head = np.array((head_x, yc + s * 4.5 * U))
        foot = head - up * run
        far = head + up * 2.2
        area = Polygon([foot - t * w / 2, foot + t * w / 2, far + t * w / 2, far - t * w / 2])
        area = orient(area.difference(box(*tiers[2][0])))
        K.stair(m, area, foot, up, S, SUMMIT, n, go)
        land_ = orient(Polygon([head - t * w / 2, head + t * w / 2, far + t * w / 2, far - t * w / 2]).difference(box(*tiers[2][0])))
        if land_.area > .01:
            m.floor('flags', land_, SUMMIT, 4.)
        for g in (-1, 1):
            p, q = foot + t * g * (w / 2 + .55) - up * .3, head + t * g * (w / 2 + .55)
            E = Edge(p, q)
            for sg in (-1, 1):
                ee = Edge(p, q) if sg < 0 else Edge(q, p)
                z = [(0, S - .3), (E.len, S - .3), (E.len, SUMMIT), (0, S)] if sg < 0 else [(0, S - .3), (E.len, S - .3), (E.len, S), (0, SUMMIT)]
                face(m, ee, Polygon(z).buffer(0), -.55, foot=S)
            K.cheek(m, p, q, S, SUMMIT, w=1.1, rise=.55, down=.45, posts=(False, False), fret=(-1, 1), tones=(.78, 1.1))
            m.block('trim', np.array((*p, S)), E.A, (1.5, 1.5, 1.35), STONE2, .05, .02, 'd')
            m.block('trim', np.array((*p, S + 1.35)), E.A, (1.66, 1.66, .26), CAP, .05, .02, '')
            m.block('trim', np.array((*q, SUMMIT - .2)), E.A, (1.3, 1.3, 1.5), STONE2, .05, .02, 'd')
            m.hit((*p, S + .8), (1.5, 1.5, 1.6), axes=E.A); m.hit((*q, SUMMIT + .55), (1.3, 1.3, 1.5), axes=E.A)
            for f in range(4) if not city.lod else ():
                if f != 1:                      # the sides that meet no stair
                    K.carve_quad(m, 'fretpanel', np.array((*p, S + .20)), E.A @ axes(f * pi / 2), .98, .98, y=-.765)
                K.carve_quad(m, 'fretpanel', np.array((*q, SUMMIT + .30)), E.A @ axes(f * pi / 2), .80, .80, y=-.665)
    portal(city, m, yc)
    # temple
    x1 = -29.1 - 1.5 * U
    r = (x1 - 6.6 * U, yc - 4.7 * U, x1, yc + 4.7 * U)
    H = 5.4
    Rt = SUMMIT + H
    for s in 'SENW':
        E = edge(r, s)
        K.beam(m, E, Rt, 0, E.len, 1., 1, 1)
        k = 4 if s in 'EW' else 3
        for j in range(k):
            K.pier(m, E.at(.62 + (E.len - 1.24) * j / k, .62, SUMMIT - .02), E.A, H - under_() + .02, 1.24)
            if not city.lod:            # heron and fern look in on the calendar
                o, L = E.at(.62 + (E.len - 1.24) * j / k, .62, SUMMIT + 1.0), E.A @ np.diag((-1., -1., 1.))
                m.block('trim', o + L @ (0, -.60, 0), L, (.80, .16, 1.62), CAP, .025, .01, 'b')
                K.sign_quad(m, (12, 8, 10, 9, 13, 11)[('SENW'.index(s) * 2 + j) % 6], o + Z * .07, L, .68, 1.47, y=-.688)
        K.vines(m, E, 1.2, Rt + .4, 2.4, 3.6, 1) if s in 'EN' else None
    roof(m, r, Rt)
    m.floor('wood', box(*r).buffer(-.9, join_style='mitre'), Rt - 1., 2., rgb=.62, down=True)
    if not city.lod:            # great beams from pier to pier, joists between, and a painted sun over the calendar
        cx, cy, w, h = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, r[2] - r[0] - 1.8, r[3] - r[1] - 1.8
        for t in (-1, 1):
            K.timber(m, (cx + t * 2.15, cy - h / 2, Rt - 1.22), (cx + t * 2.15, cy + h / 2, Rt - 1.22), .40, .44, chamfer=.03)
            K.timber(m, (cx - w / 2, cy + t * 2.15, Rt - 1.18), (cx + w / 2, cy + t * 2.15, Rt - 1.18), .36, .36, chamfer=.03)
        for i in range(8):
            y = cy - h / 2 + h * (i + .5) / 8
            for a, b in ((cx - w / 2, cx - 2.15), (cx - 2.15, cx + 2.15), (cx + 2.15, cx + w / 2)):
                if abs(y - cy) > 2.4 or abs((a + b) / 2 - cx) > 1:
                    K.timber(m, (a, y, Rt - 1.10), (b, y, Rt - 1.10), .20, .20, chamfer=.015)
        K.carve_quad(m, 'medal', np.array((cx, cy + 1.94, Rt - 1.06)), np.array(((1., 0, 0), (0, 0, -1.), (0, 1., 0))), 3.9, 3.9)
    m.hit(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, Rt - .5), (r[2] - r[0], r[3] - r[1], 1.))
    c = np.array(((r[0] + r[2]) / 2, yc, SUMMIT))
    ts_street.calendar(city, m, c, SUMMIT)
    # the oath stone: a stepped foot, a waist carved with the watching eye, a broad lip worn down where hands are laid
    m.block('trim', c, axes(0), (1.84, 1.84, .16), CAP, .04, .02, 'd')
    m.block('trim', c + Z * .16, axes(0), (1.56, 1.56, .15), STONE2, .04, .02, 'd')
    m.block('trim', c + Z * .31, axes(0), (1.26, 1.26, .47), STONE1, .03, .01, 'du', taper=.03)
    m.block('trim', c + Z * .77, axes(0), (1.52, 1.52, .19), CAP, .05, .02, 'u' if not city.lod else '')
    for f in range(4) if not city.lod else ():
        K.carve_quad(m, 'lintel', c + Z * .40, axes(f * pi / 2), 1.16, .30, y=-.632)
        q = axes(f * pi / 2); a, b = .71, .44                          # the lip slopes to a shallow bowl
        P = [c + q @ v for v in ((-a, -a, .96), (a, -a, .96), (b, -b, .955), (-b, -b, .955))]
        v0, v1 = TRIM.rows['cap']
        m.poly('trim', P, [(0, v0), (.355, v0), (.29, v0 + .07), (.065, v0 + .07)], (0, 0, 1))
        P = [c + q @ v for v in ((-b, -b, .955), (b, -b, .955), (.30, -.30, .895), (-.30, -.30, .895))]
        m.poly('trim', P, [(0, v0), (.22, v0), (.185, v0 + .04), (.035, v0 + .04)], q @ np.array((0, .45, .9)), .62)
    if not city.lod:
        v0, v1 = TRIM.rows['stone']
        m.poly('trim', [c + (x, y, .895) for x, y in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))], [(0, v1), (.15, v1), (.15, v1 - .15), (0, v1 - .15)], (0, 0, 1), .5)
    m.hit(c + Z * .48, (1.6, 1.6, .96))
    for x, y in ((-3.6, -5.6), (3.6, 5.6), (3.6, -5.6), (-3.6, 5.6)):
        ts_street.brazier(city, m, c + (x, y, 0), 'Xanmeer')
    for i, (r, a, b) in enumerate(tiers[:2]):       # planted terraces
        for s in 'SNW':
            E = edge(r, s)
            for j in range(round(E.len / 6)):
                o = E.at(3 + j * 6., .95, b)
                planter(city, m, o, E.A, 2.4, .8)
                if m.r.random() < .8:
                    K.vines(m, E, 3 + j * 6. + m.r.uniform(-1.5, 1.5), b + .42, 2.2, m.r.uniform(1.6, 3.2), j)


def fin(m, E, x, z0, z1, w, out):
    """A battered buttress."""
    f0, f1 = -out, -.18
    a, b = x - w / 2, x + w / 2
    n = 1 if m.lod else 2
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        za, zb, ya, yb = z0 + (z1 - z0) * t0 - (.3 if i == 0 else 0), z0 + (z1 - z0) * t1, f0 + (f1 - f0) * t0, f0 + (f1 - f0) * t1
        u = (E.a @ E.d) / 4
        c = np.array([K.damp(za, z0)] * 2 + [K.damp(zb, z0)] * 2)
        m.poly('wall', [E.at(a, ya, za), E.at(b, ya, za), E.at(b, yb, zb), E.at(a, yb, zb)], [(u + a / 4, -za / 4), (u + b / 4, -za / 4), (u + b / 4, -zb / 4), (u + a / 4, -zb / 4)], rgb=c)
        for xx, s in ((a, -1), (b, 1)):
            q, uv = [E.at(xx, 0, za), E.at(xx, ya, za), E.at(xx, yb, zb), E.at(xx, 0, zb)], [(0, -za / 4), (-ya / 4, -za / 4), (-yb / 4, -zb / 4), (0, -zb / 4)]
            m.poly('wall', q if s < 0 else q[::-1], uv if s < 0 else uv[::-1], E.A @ (s, 0, 0), rgb=c if s < 0 else c[::-1])
    K.course(m, E, a - .1, b + .1, z1 - .02, .24, .44, .6, CAP, (1.2, 2), 'bd')
    for i in range(3):              # it leans back, so it is solid in three steps
        d = -(f0 + (f1 - f0) * (i + .35) / 3); h = (z1 + .2 - z0) / 3
        m.hit(E.at(x, -d / 2, z0 + h * (i + .5)), (w, d, h), axes=E.A)


def portal(city, m, yc):
    """The council's door: a painted block two storeys high between the flights."""
    W, H = 5.1 * U, 8.2
    xf = -10.1 * U
    back = -29.1
    r = (back, yc - W / 2, xf, yc + W / 2)
    dz = S + 4 * RISE + .02
    dw, dh = 2.2, 3.6
    ow, oh = dw + 1.8, dh + .9
    top = S + H
    for s in 'SEN':
        E = edge(r, s)
        shape = box(0, S - .3, E.len, top - K.CORNICE)
        if s == 'E':
            shape = shape.difference(box(E.len / 2 - ow / 2, dz, E.len / 2 + ow / 2, dz + oh))
        face(m, E, shape, foot=S)
        K.crown(m, E, top, ext0=1 if s != 'S' else 0, ext1=1 if s != 'N' else 0)
        K.parapet(m, E, top, h=.5, posts=False)
        K.post(m, E.at(E.len - .4, .4, top - .02), E.A, 1.1, .62)
    E = edge(r, 'E')
    X0, Y0, X1, Y1 = [v / 8 for v in CARVE['portal']]
    fw, fh = W - .5, top - under_() - dz - .1
    c0 = E.len / 2
    fx = lambda x: X0 + (X1 - X0) * (x / fw + .5)
    fz = lambda z: Y1 + (Y0 - Y1) * (z / fh)
    for a, b, c, d in ((-fw / 2, -ow / 2, 0, fh), (ow / 2, fw / 2, 0, fh), (-ow / 2, ow / 2, oh, fh)):
        m.poly('carve', [E.at(c0 + a, -.08, dz + c), E.at(c0 + b, -.08, dz + c), E.at(c0 + b, -.08, dz + d), E.at(c0 + a, -.08, dz + d)], [(fx(a), fz(c)), (fx(b), fz(c)), (fx(b), fz(d)), (fx(a), fz(d))], (1, 0, 0))
    for i, (o, y, t) in enumerate(((.9, -.20, .48), (.44, .05, .44), (.0, .30, .34))):
        for s in (-1, 1):
            m.block('trim', E.at(c0 + s * (dw / 2 + o - t / 2), y + .2, dz), E.A, (t, .5, dh + o), STONE1, .035, .012, 'bd')
        m.block('trim', E.at(c0, y + .2, dz + dh + o - t + .02), E.A, (dw + 2 * o + .14, .54, t), CAP, .04, .012, 'b')
    m.poly('trim', [E.at(c0 - dw / 2 - .7, .64, dz), E.at(c0 + dw / 2 + .7, .64, dz), E.at(c0 + dw / 2 + .7, .64, dz + dh + .5), E.at(c0 - dw / 2 - .7, .64, dz + dh + .5)], [(0, .5), (1.2, .5), (1.2, .35), (0, .35)], (1, 0, 0), .18)
    city.doors.append(dict(name='Xanmeer', building='Xanmeer', side='E', pos=E.at(c0 - dw / 2 + .32, .42, dz), yaw=E.yaw, wall=(E.a.tolist(), E.b.tolist()), x=c0, sill=dz, size=[dw - .64, dh - .36], double=True))
    m.floor('roof', box(*r), top, 4., grid=4.)
    m.hit(((r[0] + r[2]) / 2, yc, S + H / 2), (r[2] - r[0], W, H))
    # broad steps and landing
    w = W + 1.6
    g = .36
    p = (xf, yc - w / 2, xf + 2.2, yc + w / 2)
    m.floor('flags', box(*p), dz - .02, 4., grid=2.4)
    m.hit(((p[0] + p[2]) / 2, yc, S + .45), (2.2, w, .9))
    K.stair(m, box(p[2], p[1], p[2] + 4 * g, p[3]), (p[2] + 4 * g, yc), (-1, 0), S, dz - .02, 4, g)
    for s in 'SN':
        e = edge((p[0], p[1], p[2] + 4 * g, p[3]), s)
        K.course(m, e, 0, e.len, S - .05, 4 * RISE + .32, .3, .6, STONE2, (1., 1.6), 'd')
    for s in (-1, 1):       # sleeping serpents either side
        o = np.array((p[2] - .75, yc + s * (dw / 2 + 2.6), dz - .02))
        serpent(m, o, pi / 2)
        ts_street.brazier(city, m, np.array((p[2] - .5, yc + s * (w / 2 - .5), dz - .02)), 'Xanmeer')


def bust(m, o, A, size=1.12):
    """A crested Saxhleel head and shoulders carved in the round, worn smooth: neck, jaws a little apart, lidded eyes, a fan of swept spines. It looks along -A's second column."""
    v0, v1 = K.TRIM.rows['stone']; ns = 8 if m.lod else 14
    P_ = lambda x, y, z: o + A @ (np.array((x, y, z)) * size)

    def loft(rings, tone=1., cap=True, sq=.85):
        """Rings of (y, z, half width, half depth, lean): the lean turns a ring from lying flat to facing the snout."""
        R = []
        for y, z, w, d, a in rings:
            t = np.linspace(0, 2 * pi, ns + 1)
            c, e = np.sign(np.cos(t)) * abs(np.cos(t)) ** sq, np.sign(np.sin(t)) * abs(np.sin(t)) ** sq
            R.append([P_(w * x, y + d * f * cos(a), z + d * f * sin(a)) for x, f in zip(c, e)])
        R = np.array(R); mid = R[:, :-1].mean(1)
        N = np.cross(np.gradient(R, axis=1), np.gradient(R, axis=0)); N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        if (N[1:-1] * (R - mid[:, None])[1:-1]).sum() < 0:
            N = -N
        L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))))
        V_ = lambda i: v0 + (v1 - v0) * (.12 + .76 * abs((2 * i / ns) % 2 - 1))
        for q in range(len(R) - 1):
            for i in range(ns):
                k_ = [(q, i), (q, i + 1), (q + 1, i + 1), (q + 1, i)]; f = np.array([R[c] for c in k_]); g = np.array([N[c] for c in k_]); t_ = [(L[c[0]] / 4, V_(c[1])) for c in k_]
                if np.cross(f[2] - f[0], f[3] - f[1]) @ g.sum(0) < 0:
                    f, g, t_ = f[::-1], g[::-1], t_[::-1]
                shade_ = np.array([np.full(3, tone * (.86 + .22 * max(0, n_[2]) - .26 * max(0, -n_[2]))) for n_ in g])
                for c in ([0, 1, 2], [0, 2, 3]):
                    if np.linalg.norm(np.cross(f[c[1]] - f[c[0]], f[c[2]] - f[c[0]])) > 1e-6:
                        m.poly('trim', f[c], [t_[x] for x in c], g[c], shade_[c])
        if cap:
            for q, inner in ((-1, -2), (0, 1)):
                f = R[q][:-1]; n_ = mid[q] - mid[inner]; n_ /= np.linalg.norm(n_)
                for i in range(1, ns - 1):
                    c = f[[0, i, i + 1]]
                    if np.cross(c[1] - c[0], c[2] - c[0]) @ n_ < 0:
                        c = c[::-1]
                    m.poly('trim', c, [((x - f[0]) @ A[:, 0] / 4, v0 + .05 + abs((x - f[0]) @ Z) / 4) for x in c], n_, tone * .8)
    body = [(.10, 0, .56, .45, 0), (.10, .12, .56, .46, 0), (.11, .32, .50, .42, .05), (.13, .50, .40, .36, .10), (.16, .68, .32, .32, .15), (.15, .84, .285, .30, .35), (.09, .98, .27, .27, .7)]
    loft(body, .92, cap=False, sq=.62)                                       # shoulders and neck
    loft([(.30, .93, .15, .15, 1.0), (.18, 1.04, .25, .22, 1.2), (.02, 1.10, .28, .22, 1.4), (-.13, 1.105, .27, .195, 1.5), (-.24, 1.065, .215, .15, 1.6), (-.40, 1.02, .175, .118, 1.66), (-.60, .975, .14, .088, 1.70), (-.78, .94, .105, .060, 1.74), (-.86, .925, .075, .036, 1.74)], sq=.6)      # skull and upper jaw, a wedge
    loft([(.06, .90, .235, .10, 1.5), (-.12, .855, .215, .075, 1.55), (-.36, .845, .15, .050, 1.57), (-.60, .845, .115, .036, 1.57), (-.77, .845, .080, .024, 1.57)], tone=.86, sq=.6)       # lower jaw
    loft([(-.02, .925, .20, .05, 1.57), (-.40, .895, .135, .030, 1.57), (-.72, .875, .085, .016, 1.57)], tone=.26, cap=False)      # the dark between them
    B = lambda x, y, z, w, d, h, turn, tone: m.block('trim', P_(x, y, z), A @ axes(turn), (w * size, d * size, h * size), STONE1, min(.02, .2 * w, .2 * h) * size, 0, 'd', taper=min(.022, .28 * min(w, d)) * size, rgb=(tone,) * 3)
    for s in (-1, 1):
        B(s * .195, -.12, 1.205, .13, .36, .11, s * .22, 1.08)                    # brow ridge over
        B(s * .245, -.17, 1.09, .06, .17, .115, s * .22, .30)                     # a deep-set eye, lidded
        B(s * .268, -.175, 1.115, .045, .10, .055, s * .22, 1.2)
        B(s * .055, -.77, .99, .05, .09, .035, 0, .9)                            # nostrils
        for n_ in range(4):                                                      # teeth of the upper jaw over the lower
            B(s * (.150 - .012 * n_), -.36 - .10 * n_, .845, .03, .035, .075, s * .1, 1.12)
    # the crest: broad spines in a fan, longest on the crown, swept up and back
    row = [(0, -.05, 1.27, .42, 1.12), (0, .06, 1.27, .62, .92), (0, .17, 1.22, .74, .70), (0, .26, 1.13, .74, .47), (0, .32, 1.01, .66, .24), (0, .37, .88, .54, .02), (0, .41, .74, .42, -.18), (0, .44, .60, .30, -.34)]
    side = [(.13, .03, 1.24, .46, .84), (.19, .13, 1.16, .54, .56), (.22, .20, 1.03, .52, .30), (.23, .25, .89, .42, .06), (.24, .10, .93, .24, .0)]
    for x, y, z, l, a in row + [(s * q[0], *q[1:]) for q in side for s in (-1, 1)]:
        d = np.array((x * 1.5, cos(a), sin(a) + .05)); d /= np.linalg.norm(d)
        u = np.array((1., 0, 0)); u -= d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u)
        b = np.array((x, y, z)) - d * .12; g = .085 if abs(x) < .01 else .07
        r0 = [b + u * g * .45, b + w * g * 1.05, b - u * g * .45, b - w * g * 1.05]; mid = b + d * l * .55 + Z * .02; r1 = [mid + (v - b) * .92 for v in r0]; tip = b + d * (l + .10) + Z * .06
        for i in range(4):
            j = (i + 1) % 4
            for f in ((r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i]), (r1[i], r1[j], tip)):
                f = np.array(f); n_ = np.cross(f[1] - f[0], f[2] - f[0]); n_ /= np.linalg.norm(n_)
                if n_ @ (f.mean(0) - (b + d * ((f.mean(0) - b) @ d))) < 0:
                    f, n_ = f[::-1], -n_
                nn = A @ n_
                m.poly('trim', [P_(*v) for v in f], [((v @ d) / 4, v0 + .03 + abs(v @ w - b @ w) / 4 + .02) for v in f], nn, [np.full(3, .72 + .36 * min(1, max(0, (v - b) @ d / l))) for v in f])
    if not m.lod:                                            # scales down the throat and breast, each row lapped by the one above
        Y_, Z_, W_, D_ = np.array([b[:4] for b in body]).T
        for n_, z in enumerate((.17, .29, .41, .53, .65, .77, .88)):
            for q in range(-4, 5):
                t = -pi / 2 + (q + .5 * (n_ % 2)) * .34
                def at(t, z, out):
                    y, w, d = np.interp(z, Z_, Y_), np.interp(z, Z_, W_), np.interp(z, Z_, D_)
                    c, e = np.sign(cos(t)) * abs(cos(t)) ** .62, np.sign(sin(t)) * abs(sin(t)) ** .62
                    return P_((w + out) * c, y + (d + out) * e, z)
                a, b, c, tip = at(t - .165, z, .006), at(t + .165, z, .006), at(t, z + .02, .02), at(t, z - .13, .042)
                l, r = at(t - .15, z - .07, .034), at(t + .15, z - .07, .034)
                tone = m.r.uniform(.86, 1.10)
                for f, g in (((a, l, c), 1.05), ((c, l, tip), 1.1), ((c, tip, r), 1.1), ((c, r, b), 1.05)):
                    f = np.array(f); nn = np.cross(f[1] - f[0], f[2] - f[0]); nn /= np.linalg.norm(nn)
                    out_ = f.mean(0) - P_(0, .12, z)
                    if nn @ out_ < 0:
                        f, nn = f[::-1], -nn
                    m.poly('trim', f, [((v - o) @ A[:, 0] / 4 + n_ * .1, v0 + .04 + abs((v - o) @ Z) % .5 / 4) for v in f], nn, tone * g * (.9 + .15 * max(0, nn[2])))
                for f in ((l, tip), (tip, r)):               # the lip under each scale, in its own shade
                    f = np.array((f[0], f[1], (f[0] + f[1]) / 2 - (f[0] + f[1] - 2 * P_(0, .12, z)) / 2 * .12)); nn = np.cross(f[1] - f[0], f[2] - f[0]); nn /= np.linalg.norm(nn)
                    if nn[2] > 0:
                        f, nn = f[::-1], -nn
                    m.poly('trim', f, [(0, v0 + .05), (.02, v0 + .05), (.01, v0 + .06)], nn, .3)


def serpent(m, o, yaw):
    """A crested watcher of the council on its plinth."""
    A = axes(yaw)
    m.block('trim', o, A, (1.35, 1.35, .3), CAP, .04, .015, 'd')
    m.block('trim', o + Z * .3, A, (1.1, 1.1, .95), STONE2, .04, .015, 'du')
    for f in range(4):
        B = A @ axes(f * pi / 2)
        K.carve_quad(m, 'medal', o + Z * .36, B, .82, .82, y=-.565)
    m.block('trim', o + Z * 1.25, A, (1.3, 1.3, .2), CAP, .04, .015, '')
    bust(m, o + Z * 1.44, A)
    m.hit(o + Z * 1.2, (1.35, 1.5, 2.4), axes=A)


# -- rings, quay, gates, links --------------------------------------------------------------------------------------
def procession(m, z, tone):
    """The way everybody walks to the temple: up the street's steps, round the Hist and to the painted door, in squared slabs between two bands of worn fret that stand a thumb's height proud. The flagstones are cut out for it. Returns what they leave free."""
    n = 40; W, F, H = 1.62, .34, .035; f0, f1 = TRIM.rows['fret']; r0, r1 = 8.6, 10.2; at = lambda t: np.array((cos(t), sin(t)))
    disc = lambda r: Polygon([r * at(2 * pi * i / n) for i in range(n)])
    worn = lambda x, y, z_: tuple(k_ * v for k_, v in zip((.62, .80, .74), tone(x, y, z_))); pale = lambda x, y, z_: tuple(1.06 * v for v in tone(x, y, z_))
    v0, v1 = TRIM.rows['cap']

    def side(a, b, out):                    # the edge of a raised band, from the flagstones up
        L = np.linalg.norm(b - a) / 4; m.poly('trim', [(*a, z - .01), (*b, z - .01), (*b, z + H), (*a, z + H)], [(0, v0 + .012), (L, v0 + .012), (L, v0), (0, v0)], (*(out / np.linalg.norm(out)), 0.), .55)
    k = round(2 * pi * r1 / 4)                                          # the fret and the courses close after a whole number of repeats
    for i in range(n):
        a, b = at(2 * pi * i / n), at(2 * pi * (i + 1) / n)
        for lo, hi, mat, v in (*((u, w, 'wall', ((r1 - F - u) / 4, (r1 - F - w) / 4)) for u, w in ((r0, r0 + .30), (r0 + .30, r1 - F - .22), (r1 - F - .22, r1 - F))), (r1 - F, r1, 'trim', (f1, f0))):
            h = z + H * (mat == 'trim'); p = [(*(a * lo), h), (*(a * hi), h), (*(b * hi), h), (*(b * lo), h)]; t = worn if mat == 'trim' else pale
            m.poly(mat, p, [(k * i / n, v[0]), (k * i / n, v[1]), (k * (i + 1) / n, v[1]), (k * (i + 1) / n, v[0])], (0, 0, 1), np.array([t(*q) for q in p]))
            if mat == 'trim':
                for c, e, o, rr in ((a, b, 1, r1), (b, a, -1, lo)): side(c * rr, e * rr, o * (a + b) / 2)
    way = [disc(r1)]
    # from the temple's steps, and from the head of the market's stair
    for x0, x1, y in ((-10.1 * U + 2.2 + 4 * .36, 0., T.PYR['y']), (0., 14.63, -8.25)):
        lanes = [(x0, x1, y - W + p, y - W + q, m_) for p, q, m_ in ((0, F, 'trim'), (F, F + .22, 'wall'), (F + .22, 2 * W - F - .22, 'wall'), (2 * W - F - .22, 2 * W - F, 'wall'), (2 * W - F, 2 * W, 'trim'))]
        for i, (a0, a1, lo, hi, mat) in enumerate(lanes):
            h = z + H * (mat == 'trim')
            for g in [q for j in range(8) for q in [box(a0 + (a1 - a0) * j / 8, lo, a0 + (a1 - a0) * (j + 1) / 8, hi).difference(way[0])] if q.area > 1e-4]:
                if mat == 'trim':
                    c = np.array(orient(g).exterior.coords)[:, :2]
                    for a, b in zip(c, c[1:]):
                        if abs(a[1] - b[1]) < 1e-6 or a[0] == b[0] in (x0, x1): side(a, b, np.array((b[1] - a[1], a[0] - b[0])))
                for t in constrained_delaunay_triangles(g).geoms:
                    p = np.array(orient(t).exterior.coords)[:3, :2]; v = (p[:, 1] - lo) / F if mat == 'trim' else (p[:, 1] - y + W - F) / 4
                    m.poly(mat, [(*q, h) for q in p], np.column_stack((p[:, 0] / 4, v if mat == 'wall' else f0 + (f1 - f0) * (1 - v if i == 4 else v))), (0, 0, 1), np.array([(worn if mat == 'trim' else pale)(*q, z) for q in p]))
        way.append(box(x0, y - W, x1, y + W))
    from shapely.ops import unary_union
    return unary_union(way)


def hist_ring(city):
    """Four carved rings of steps round an open root bed. The tree is the game's own."""
    m = city.new('HistRing')
    n = 14 if city.lod else 40
    rr = [8.7, 7.7, 6.7, 5.7]
    step = 2 * RISE
    a, b = TRIM.rows['frieze']
    c0, c1 = TRIM.rows['cap']
    for j, (r, nxt) in enumerate(zip(rr, rr[1:])):
        z = S + j * step
        for i in range(n):
            t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
            p, q = np.array((cos(t0), sin(t0))), np.array((cos(t1), sin(t1)))
            u = r * 2 * pi / n / 4 * .62 / (step - .13)         # the wave keeps its shape on these low steps
            col = np.full(3, m.r.uniform(.9, 1.1))
            zt = z + step + m.r.uniform(-.012, .012)
            lip = r + .06
            N4 = [(*p, 0), (*q, 0), (*q, 0), (*p, 0)]
            m.poly('trim', [(*(p * r), z), (*(q * r), z), (*(q * r), zt - .13), (*(p * r), zt - .13)], [(i * u, b), ((i + 1) * u, b), ((i + 1) * u, a), (i * u, a)], N4, col)
            m.poly('trim', [(*(p * lip), zt - .13), (*(q * lip), zt - .13), (*(q * lip), zt - .02), (*(p * lip), zt - .02)], [(i * u, c1), ((i + 1) * u, c1), ((i + 1) * u, c1 - .03), (i * u, c1 - .03)], N4, col)
            T4 = np.array([(*(p * lip), zt - .02), (*(q * lip), zt - .02), (*(q * nxt), zt), (*(p * nxt), zt)])
            m.poly('roof', T4, T4[:, :2] / 4 + .37 * j, (0, 0, 1), col)         # rubbed slabs, as on the roofs
        h = pi / 20; o = r * cos(h); w = o - nxt + (.12 if j < 2 else .5)          # a block for every two of the drawn sides, its corners on the drawn edge: eight long ones stood .7 m out over the paving
        for i in range(20):
            t = 2 * h * (i + .5)
            m.hit(((o - w / 2) * cos(t), (o - w / 2) * sin(t), z + step / 2), (w, 2 * r * sin(h), step), yaw=t)
    r = rr[-1]
    top = S + 3 * step
    for i in range(n // 2):
        t = 2 * pi * (i + .5) / (n // 2)
        m.block('trim', np.array(((r - .2) * cos(t), (r - .2) * sin(t), top - .1)), axes(t + pi / 2), (2 * r * sin(pi / (n // 2)) - .03, .42, .46), STONE2, .04, .02, 'd')
        m.hit(((r - .2) * cos(t), (r - .2) * sin(t), top + .13), (.42, 2 * r * sin(pi / (n // 2)), .46), yaw=t)          # the kerb carries a foot too
    d = Point(0, 0).buffer(r - .35, quad_segs=4)
    m.floor('soil', d, top + .1, 3.)
    for g in T.BUILD and constrained_delaunay_triangles(d).geoms:
        m.slabs.append(np.column_stack((np.array(orient(g).exterior.coords)[:3, :2], np.full(3, top + .1)))[None])
    city.reserve.append(dict(kind='hist', pos=[0, 0, round(top + .1, 3)], radius=r - .4, height=10.5, note='the sleeping Hist; keep the crown within 8 m so the portal shows under it'))
    # its younger root-sister in the dream quarter
    k = city.new('SisterRing')
    x, y = -9.8 * U, -18.8 * U
    for i in range(14):
        t = 2 * pi * (i + .5) / 14
        k.block('trim', np.array((x + 2.9 * cos(t), y + 2.9 * sin(t), S - .15)), axes(t + pi / 2), (2 * 2.9 * sin(pi / 14) - .02, .5, .85), STONE2, .04, .02, 'd')
        k.hit((x + 2.9 * cos(t), y + 2.9 * sin(t), S + .3), (1.3, .5, .9), yaw=t + pi / 2)
    d = Point(x, y).buffer(2.7, quad_segs=4)
    k.floor('soil', d, S + .5, 3.)
    city.reserve.append(dict(kind='tree', pos=[x, y, S + .5], radius=2.6, height=14., note='a great root-tree'))


def mud_ring(city):
    m = city.new('MudRing')
    x, y, r = T.RING
    n = 12 if city.lod else 24
    A = 2 * pi / n
    for i in range(n):
        t = A * (i + .5)
        if abs(((t + pi) % (2 * pi)) - pi) < .26:          # the way in: a worn sill, level with the quay
            m.block('trim', (x + (r - .28) * cos(t), y + (r - .28) * sin(t), T.Q - .6), axes(t + pi / 2), (2 * r * sin(A / 2) + .02, .80, .60), CAP, .05, .015, 'd')
            continue
        w = 2 * r * sin(A / 2)
        o = np.array((x + (r - .28) * cos(t), y + (r - .28) * sin(t), T.Q - .6))
        m.block('trim', o, axes(t + pi / 2), (w - .015, .56, 1.0 + m.r.uniform(-.02, .02)), STONE2, .03, .012, 'd')
        m.block('trim', o + Z * 1.0, axes(t + pi / 2), (w + .02, .68, .18), CAP, .035, .014, 'd')
        m.hit(o + Z * .6, (w, .6, 1.2), axes=axes(t + pi / 2))
    disc = Point(x, y).buffer(r - .3, quad_segs=6)
    if city.lod:
        m.floor('soil', disc, T.Q - .22, 3., rgb=(.62, .5, .42), grid=1.6)
    else:                                                    # churned mud: a swell and a sink where the worm comes up, rings run out from it, water lies in the low
        nr, nt = 9, 26
        cx, cy = .55, -.35                                   # it never rises quite in the middle
        ph = [m.r.uniform(0, 6.3) for _ in range(6)]
        def high(a, b):
            q = hypot(a - cx, b - cy); w = atan2(b - cy, a - cx)
            rim = .30 * exp(-((q - 1.25 - .12 * sin(3 * w + ph[0])) / .34) ** 2) * (1 + .3 * sin(5 * w + ph[1]))
            sink = -.26 * exp(-(q / .85) ** 4)
            rings = .055 * sin(q * 5.6 + .5 * sin(2 * w + ph[2])) * exp(-max(0, q - 1.4) / 2.2) * (q > 1.3)
            return rim + sink + rings + .035 * sin(2.7 * a + ph[3]) * sin(3.1 * b + ph[4]) + .012 * sin(9 * a + ph[5]) * sin(8 * b)
        edge = r - .3
        G = np.array([[(edge * (j / nr) * cos(2 * pi * i / nt), edge * (j / nr) * sin(2 * pi * i / nt)) for i in range(nt + 1)] for j in range(nr + 1)])
        H = np.array([[high(*p) for p in row] for row in G]); W_ = T.Q - .215
        P_ = np.dstack((G + (x, y), H + T.Q - .20))
        e = .05
        N_ = np.array([[(-(high(a + e, b) - high(a - e, b)) / (2 * e), -(high(a, b + e) - high(a, b - e)) / (2 * e), 1.) for a, b in row] for row in G]); N_ /= np.linalg.norm(N_, axis=2, keepdims=True)
        tone = np.clip(.62 + 1.7 * H, .30, 1.0)[..., None] * np.array((.74, .60, .47))
        for j in range(nr):
            for i in range(nt):
                I_ = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)] if j else [(0, i), (1, i), (1, i + 1)]
                q = np.array([P_[k] for k in I_])
                m.poly('soil', q, q[:, :2] / 3., np.array([N_[k] for k in I_]), np.array([tone[k] for k in I_]))
        w_ = np.array([(x + edge * .985 * cos(2 * pi * i / 24), y + edge * .985 * sin(2 * pi * i / 24), W_ - .012) for i in range(24)])
        m.poly('soil', w_, w_[:, :2] / 9.5, (0, 0, 1), (.22, .20, .15))
        for _ in range(16):                                  # slow bubbles, standing where the gas comes through
            a, q, b = m.r.uniform(0, 2 * pi), m.r.uniform(0, .95), m.r.uniform(.05, .13)
            o = np.array((x + cx + q * cos(a), y + cy + q * sin(a), W_ - .02))
            U_ = lambda i, h: np.array((cos(i * pi / 3) * cos(h), sin(i * pi / 3) * cos(h), sin(h)))
            for h0, h1 in ((0, .75), (.75, pi / 2)):
                for i in range(6):
                    K_ = [U_(i, h0), U_(i + 1, h0), U_(i + 1, h1), U_(i, h1)] if h1 < 1.5 else [U_(i, h0), U_(i + 1, h0), U_(i, h1)]
                    m.poly('soil', [o + k * b * (1, 1, .75) for k in K_], [(.37 + k[0] * b / 60, .37 + k[1] * b / 60) for k in K_], np.array(K_), (.40, .34, .25))
    for g in constrained_delaunay_triangles(disc).geoms:
        m.slabs.append(np.column_stack((np.array(orient(g).exterior.coords)[:3, :2], np.full(3, T.Q - .22)))[None])
    city.reserve.append(dict(kind='rootworm', pos=[x, y, T.Q - .2], radius=round(r - .6, 2), note='mud, bubbles and the worm'))


def pots(city):
    """Great stone jars and planters at street corners: fixed, and few."""
    m = city.new('Planters')
    for x, y, z in [(-6.4, 5.6, S), (5.8, -9.4, S), (-7.6, -10.4, S), (7.4, 2.8, S), (7.4, -1.4, S), (12.3, -2.6, T.M), (16.4, -7.3, T.M), (17., -2.6, T.M), (13.6, -6.5, T.M), (12.8, -17.4, T.M),
                    (17., -13.4, T.M), (24.6, -8.6, T.Q), (26.9, 11., T.Q), (17.6, 3.0, T.Q), (-11.8, 6.4, S), (-10.6, 12., T.A), (13.4, 12., T.A), (-1.6, 13.4, T.A), (12., 20., T.B), (4.5, 20.1, T.B), (-3.5, 20.1, T.B),
                    (17., 15.5, S), (21., 15.5, S), (27., 15.5, S), (-20., -16., S), (-12.4, -16.1, S), (-6.4, -17.6, S), (2.9, -17.6, S), (-20.4, 11., S), (-23.4, 7.4, S)]:
        k, h, who = R_.at(x * U, y * U)
        if k != R_.STREET:
            continue
        o = np.array((x * U, y * U, h))
        for i, (w, hh, t) in enumerate(((.62, .16, 0), (.80, .42, -.10), (1.0, .34, .10), (.86, .14, 0))):
            m.block('trim', o + Z * [0, .16, .58, .92][i], axes(.0), (w, w, hh), STONE1 if i in (1, 2) else CAP, .05, .01, 'd', taper=t)
        for f in range(4):
            va, vb = TRIM.rows['fret']          # painted on the slope of the stone
            y = lambda z: -.508 + .10 * (z - .58) / .34
            P = np.array([(sx * -y(z), y(z), z) for sx, z in ((-1, .64), (1, .64), (1, .86), (-1, .86))])
            m.poly('trim', P @ axes(f * pi / 2).T + o, [(p[0] / 4 * .34 / .22 + .5, v) for p, v in zip(P, (vb, vb, va, va))], axes(f * pi / 2) @ (0, -1, 0))
        m.poly('soil', np.array(((-.36, -.36, 1.07), (.36, -.36, 1.07), (.36, .36, 1.07), (-.36, .36, 1.07))) + o, [(0, 0), (.3, 0), (.3, .3), (0, .3)], (0, 0, 1))
        m.hit(o + Z * .53, (.95, .95, 1.06))
        city.reserve.append(dict(kind='planter', pos=(o + Z * 1.05).round(3).tolist(), size=[.7, .7]))


WOODS = craft.Stock('wood', {k: (a / 2 + .012, b / 2 - .012) if k == 'beam' else (a / 2, b / 2) for k, (a, b) in K.WOOD.items()})
IRON = (craft.Stock('metal', {'iron': (.008, .492), 'bronze': (.508, .992)}, 1., 'iron'), 'iron')
ROPE = (WOODS, 'rope')


LANDINGS = (-5.8 * U, 1.8 * U)       # water stairs on the raft quay


def bed_stones(m, g, z):
    """Broken stones turned up in a planting bed and thrown to its edges, half sunk. The plants are the game's own and stand between them."""
    if m.lod or g.is_empty:
        return
    r, m.r = m.r, Random(f'ts bed {g.centroid.x:.2f} {g.centroid.y:.2f}')
    for q in getattr(g, 'geoms', [g]):
        inner = q.buffer(-.22)
        if inner.is_empty:
            continue
        ring = max(getattr(inner, 'geoms', [inner]), key=lambda k: k.area).exterior
        for _ in range(min(7, int(q.area * .06)) if q.area > 20 else 0):
            p = ring.interpolate(m.r.random(), normalized=True)
            w = m.r.choice((.16, .22, .30, .38))
            m.block('trim', (p.x + m.r.uniform(-.06, .06), p.y + m.r.uniform(-.06, .06), z - .06), axes(m.r.uniform(0, 3)), (w, w * .75, w * .45 + .06), STONE2, 0, .04, 'd', taper=.05, rgb=np.array((.78, .82, .66)) * m.r.uniform(.7, 1.1))
        if q.area > 45:                     # a garden: whoever tends it steps over the soil on worn slabs, from one long side to the other
            x0, y0, x1, y1 = q.bounds
            a, b = (np.array((x0 + .2, y0 + .30 * (y1 - y0))), np.array((x1 - .2, y0 + .62 * (y1 - y0)))) if x1 - x0 > y1 - y0 else (np.array((x0 + .34 * (x1 - x0), y0 + .2)), np.array((x0 + .66 * (x1 - x0), y1 - .2)))
            n = int(np.linalg.norm(b - a) / .72)
            for i in range(n):
                p = a + (b - a) * (i + .5) / n + m.r.uniform(-.09, .09)
                if q.contains(Point(p).buffer(.32)):
                    m.block('trim', (*p, z - .09), axes(m.r.uniform(-.5, .5)), (m.r.uniform(.52, .68), m.r.uniform(.44, .56), .12), CAP, 0, .02, 'd', taper=.02, rgb=np.array((.92, .94, .84)) * m.r.uniform(.85, 1.05))
    m.r = r


def kerb(m, X, posts):
    """The quay's edge toward the water: a row of long stones a hand high, cut down where a rope or a sledge has run over them, open at each stair and behind each mooring post."""
    r, m.r = m.r, Random('ts kerb')
    gaps = sorted([(yc - w / 2 - .5, yc + w / 2 + .5) for yc, w in zip(LANDINGS, (2.4 * U, 2 * U))] + [(-9.9 - 1.6, -9.9 + 1.6)])
    y, end = -19.6, 11.6
    for a, b in gaps + [(end, end)]:
        a = min(a, end)
        while a - y > .3:
            L = m.r.uniform(1.9, 2.9)
            L = a - y if a - y - L < .8 else L
            if m.r.random() > .07:
                h = m.r.uniform(.13, .19)
                m.block('trim', (X - .27 + m.r.uniform(-.02, .02), y + L / 2, T.Q - .05), axes(pi / 2 + m.r.uniform(-.008, .008)), (L - .03, .46, h + .05), CAP, .05, .02, 'd', taper=.04, rgb=np.array((1, .97, .92)) * m.r.uniform(.82, 1.02))
            y += L
        y = max(y, b)
    m.hit((X - .27, -4., T.Q + .05), (.46, 7.2, .2))
    for y in (-16.9, 9.0):          # a ring stone behind the edge: where a line is made fast that a post will not hold
        m.block('trim', (X - 1.15, y, T.Q - .04), axes(m.r.uniform(-.1, .1)), (.62, .62, .17), STONE1, .06, .02, 'd', taper=.06)
        if not m.lod:
            g = Lite()
            a = np.linspace(0, 2 * pi, 7)
            craft.rope(g, [np.array((X - 1.15 + .17 * cos(t), y + .17 * sin(t), T.Q + .15 + .015 * sin(3 * t))) for t in a], .030, *ROPE, sides=3, tail=False)
            m.take(g)
    m.r = r


def quay(city):
    m = city.new('QuayWorks')
    X = T.QUAY_EDGE
    n = 9
    for yc, w in zip(LANDINGS, (2.4 * U, 2 * U)):
        K.stair(m, box(X, yc - w / 2 - .12, X + n * .3, yc + w / 2 + .12), (X + n * .3, yc), (-1, 0), T.Q - n * RISE, T.Q, n, .3)
        for y in (yc - w / 2 - .25, yc + w / 2 + .25):
            K.cheek(m, (X + n * .3, y), (X, y), T.Q - n * RISE, T.Q, .5, .2, posts=(False, False), down=2.4)
    # mooring posts: three trunks bound as one, rope turned about the head, a log fender along the wall between them
    g = Lite()
    posts = (-17.6, -13.95, -7.3, -3.45, .45, 6.15, 9.8)
    for y in posts:
        H = T.Q + 1.05 + m.r.uniform(-.1, .1)
        for i, (dx, dy, dz, r) in enumerate(((.30, .0, 0, .25), (.62, .20, -.30, .19), (.62, -.20, -.18, .18))[:1 if city.lod else 3]):
            K.pole(m, (X + dx, y + dy, -2.2), (X + dx + m.r.uniform(-.04, .04), y + dy, H + dz), r, 7 if i else 8, cap=True)
        if not city.lod:
            turns(g, np.array((X + .30, y, H - .30)), (0, 0, 1), 0, 0, 3, .042, rounds=[(0, 0, .25)])
            for z in (H - .62, T.Q - .62):
                turns(g, np.array((X + .30, y, z)), (0, 0, 1), 0, 0, 3, .044, rounds=[(0, 0, .25), (.32, .20, .19), (.32, -.20, .18)])
        m.hit((X + .42, y, T.Q - .4), (.72, .62, 3.2))
    for y0, y1 in zip(posts, posts[1:]):
        if any(y0 < yc < y1 for yc in LANDINGS):
            continue
        for z in (T.Q - .34, .42):
            K.pole(m, (X + .30, y0 + .3, z), (X + .30, y1 - .3, z + m.r.uniform(-.04, .04)), .13, 6, cap=True)
        if not city.lod:
            craft.rope(g, craft.sag((X + .36, y0, T.Q + .72), (X + .36, y1, T.Q + .72), .42, 7), .038, *ROPE, sides=4, tail=False)
    m.take(g)
    kerb(m, X, posts)
    raft = city.new('Raft')     # the mooring raft is a fixed landing stage
    d, g = raft.r, Lite()
    n, w = 8, .50
    for i in range(n):
        y = -9.9 + (i - (n - 1) / 2) * w
        a, b_ = X + 2.4 + d.uniform(-.25, .25), X + 12.0 + d.uniform(-.45, .45)
        K.pole(raft, (a, y, .16), (b_, y + d.uniform(-.03, .03), .16), .25 + d.uniform(-.02, .03), 7, cap=True, rgb=np.array((1, .95, .86)) * d.uniform(.60, .86))
        raft.hit(((a + b_) / 2, y, .2), (b_ - a, w, .44))          # no two logs end alike: each carries its own length
    for x in (3.6, 7.2, 10.8):
        c = np.array((X + x, -9.9, .52))
        K.pole(raft, c - (0, n * w / 2 + .15, 0), c + (0, n * w / 2 + .15, 0), .12, 7, cap=True, rgb=(.8, .74, .66))
        if not city.lod:
            for i in range(n):          # each log lashed to the bearer
                turns(g, np.array((X + x, -9.9 + (i - (n - 1) / 2) * w, .51)), (0, 1, 0), .27, .28, 3, .026)
    if not city.lod:                    # a coil of mooring rope and the line ashore
        a = np.arange(0, 6 * pi + .1, pi / 3.5)
        craft.rope(g, np.column_stack((X + 5.4 + .60 * np.cos(a) * (1 - .009 * a), -10.9 + .52 * np.sin(a) * (1 - .009 * a), .47 + .0135 * a)), .044, *ROPE, sides=4)
        craft.rope(g, craft.sag((X + 3.6, -8.0, .62), (X + .55, -7.75, T.Q + .42), .35, 7), .036, *ROPE, sides=5, tail=False)
        turns(g, np.array((X + 3.6, -7.98, .52)), (0, 1, 0), .27, .27, 4, .036)
    raft.take(g)
    crane(city, np.array((25.2 * U, 4.6 * U - .4, T.Q)))


def turns(g, at, axis, w, h, n, r, up=(0, 0, 1), rounds=None):
    """A lashing at a sixth of `craft.lashing`'s cost: one flat strip a turn, the strands in its picture, the first and last turn tucked in. 2 n triangles a side."""
    f, x, y = craft.frame(at, np.asarray(at, float) + np.asarray(axis, float), up)
    W, H = w / 2, h / 2
    ring = np.array([(-W, -H), (W, -H), (W, H), (-W, H), (-W, -H)])
    out = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * .8
    if rounds:              # circles (x, y, radius) in world directions: the rope follows what it binds
        hull = unary_union([Point(a, b).buffer(c * 1.03, quad_segs=2) for a, b, c in rounds]).convex_hull; e = .02
        while len(hull.exterior.coords) > 8:
            hull = hull.simplify(e); e += .01
        hull = orient(hull)
        ring = np.array([[np.array((*q, 0)) @ x, np.array((*q, 0)) @ y] for q in hull.exterior.coords[::-1]])          # the frame is seen from below: turned about, or the rope is inside out
        if np.cross(f, (0, 0, 1)) @ np.ones(3) or f[2] < 0:
            raise ValueError('rounds are for upright posts')
        out = (ring - ring[:-1].mean(0)) / np.linalg.norm(ring - ring[:-1].mean(0), axis=1)[:, None]
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))] / WOODS.metres
    row = lambda i: [at + x * (px + ox * d) + y * (py + oy * d) + f * (2 * i - n) * r for d in [r * (1.1 if 0 < i < n else .1)] for (px, py), (ox, oy) in zip(ring, out)]
    if rounds:              # rope as thick as a wrist: every turn stands out by itself
        k = range(2 * n, -1, -1); D = lambda i: r * (1.3 if i % 2 else .2)
        g.grid('wood', [[at + x * (px + ox * D(i)) + y * (py + oy * D(i)) + f * (i - n) * r for (px, py), (ox, oy) in zip(ring, out)] for i in k], [[(u + .13 * (i // 2), WOODS.v('rope', .5 if i % 2 else .02)) for u in run] for i in k], np.repeat(np.array([1. if i % 2 else .45 for i in k])[:, None], len(ring), 1), True)
        return
    for i in range(n):
        g.grid('wood', [row(i + 1), row(i)], [[(u + .13 * i, WOODS.v('rope', t)) for u in run] for t in (.98, .02)], np.full((2, len(ring)), .82 + .14 * (i % 2)), True)


def tie(m, at, w, h, A=np.eye(3), n=4, r=.014):
    """Turns of rope where a light frame's timbers cross; A's third column is the member they go round."""
    if not m.lod:
        g = Lite()
        turns(g, np.zeros(3), (0, 0, 1), w, h, n, r, up=(0, 1, 0))
        m.take(g, np.asarray(at, float), np.asarray(A, float))


def crane(city, o):
    """The stone crane of the arrival study: two braced A-frames on stone feet, a doubled jib rocking on a pin, and two great
    wheels with long hand spokes. Heavy adzed timber, rope where it gives, black iron where it must not."""
    c = city.new('Crane')
    g = Lite()
    fine = not city.lod
    tip = np.array((7.6, -2.6, 6.5))
    x = np.array((*tip[:2], 0)) / hypot(*tip[:2])          # out along the jib
    A = np.stack((x, (-x[1], x[0], 0), Z), 1)
    V = lambda *p: np.array(p, float)
    tone = lambda: V(1.0, .95, .86) * c.r.uniform(.58, .84)

    def beam(a, b, w, h=None, taper=1., row='beam', arris=0, ends=True):
        craft.member(g, a, b, w, h or w, WOODS, row, arris=arris if fine and ends else 0, taper=taper, col=tone(), ends=(ends and fine,) * 2, seed=c.r.randrange(999))

    def lash(at, along, w, h, n=5, r=.02):
        if fine:
            turns(g, at, along, w + .01, h + .01, n, r)

    def strap(at, along, w, h, tall=.09):
        if fine:
            craft.hoop(g, at, along, w, h, tall, *IRON)

    def bolt(a, b, r=.024):
        if fine:
            craft.pin(g, a, b, r, *IRON, sides=6)
    mix_ = lambda a, b, t: a + (b - a) * t
    W, top, Y = .82, 4.35, V(0, 1, 0)
    head = V(0, 0, top)
    for s in (-1, 1):
        for f in (-1.75, 1.75):                     # feet: a cut block with a worn cap, so no timber stands in the wet
            c.block('trim', o + A @ V(f, s * W, -.02), A, (.86, .70, .34), STONE2, .045, .02, 'd')
            c.block('trim', o + A @ V(f, s * W, .31), A, (.94, .78, .13), CAP, .035, .015, 'b')
        beam(V(-2.3, s * W, .60), V(2.3, s * W, .60), .34, .30)                          # sole
        for d in (-1, 1):
            a, b = V(d * 1.66, s * W, .70), V(-d * .14, s * W * .80, top + .12 - .05 * d)
            a, b = a + V(0, .0, 0), b + V(0, s * .14 * (d > 0), 0)
            beam(a, b, .28, .30, .86)
            strap(mix_(a, b, .035), b - a, .28, .30, .10); bolt(a + V(0, -.2, .10), a + V(0, .2, .10))
            lash(mix_(a, b, .335), b - a, .275, .29, 5)
        beam(V(-1.45, s * (W + .02), 1.95), V(1.45, s * (W + .02), 1.95), .20, .22)       # tie, let into the legs
        for d in (-1, 1):
            strap(V(d * 1.36, s * (W + .02), 1.95), (1, 0, 0), .20, .22, .06)
        lash(V(0, s * W * .84, top - .17), (0, 0, 1), .46, .46, 7, .025)                    # the crutch the pin lies in
    for f in (-1.66, 1.66):                                                              # through beams, wedged outside
        beam(V(f, -W - .46, .88), V(f, W + .46, .88), .22, .24)
        for s in (-1, 1):
            craft.member(g, V(f, s * (W + .27), .62), V(f, s * (W + .27), 1.16), .05, .085, WOODS, 'beam', arris=.006 if fine else 0, taper=.7, col=.95)
    craft.turned(g, head - Y * (W + .34), Y, [(0, .135), (.02, .15), (2 * W + .66, .15), (2 * W + .68, .135)], WOODS, 'beam', 10 if fine else 6)
    for s in (-1, 1):
        if fine:
            craft.turned(g, head + Y * (s * (W + .27) - .03), Y, [(0, .152), (.004, .165), (.056, .165), (.06, .152)], *IRON, 10, cap=False)
    # jib: two poles a hand apart, sheaves between them, on a raking strut each side
    J0, J1 = V(-2.7, 0, 3.86), V(hypot(*tip[:2]), 0, tip[2] + .1)
    f = (J1 - J0) / np.linalg.norm(J1 - J0)
    j = lambda t, b=0., up=0.: mix_(J0, J1, t) + V(0, b, up)
    for b in (-.24, .24):
        beam(j(0, b), j(1.02, b), .21, .36, .66)
        beam(V(1.22, b * 2.5, 2.10), j(.60, b, -.10), .17, .19)
    for t, n in ((.10, 4), (.44, 3), (.60, 4), (.80, 3)):
        k = 1 - .34 * t
        beam(j(t, -.13), j(t, .13), .16, .22, ends=False)
        lash(j(t), f, .69 * (.6 + .4 * k), .36 * k, n, .024)
    for t in (.035, 1.0):
        for b in (-.24, .24):
            strap(j(t, b), f, .21 * (1 - .34 * t), .36 * (1 - .34 * t), .085)
    beam(V(1.16, -W - .30, 2.10), V(1.16, W + .30, 2.10), .22, .22)
    # the weight behind, slung in rope
    q = j(.055)
    c.block('trim', o + A @ (q - V(0, 0, 1.62)), A, (.98, .82, .84), STONE1, .055, .045, '', rgb=(.9, .87, .8))
    # winch: a drum between the frames, a wheel outside each, turned by its long spokes
    w = V(-.62, 0, 1.55)
    for s in (-1, 1):
        beam(V(-.62, s * W, .72), V(-.62, s * W, 1.72), .30, .24)                            # bearing post
        if fine:
            craft.turned(g, w + Y * (s * W - .16), Y, [(0, .10), (.0, .135), (.32, .135), (.32, .10)], *IRON, 9, cap=False)
    craft.turned(g, w - Y * (W + .62), Y, [(0, .085), (2 * W + 1.24, .085)], WOODS, 'beam', 8 if fine else 5)
    if fine:
        last, r = hoist.drum(g, w - Y * .56, w + Y * .56, .20, WOODS, 'beam', ROPE, 5, .036, .33, 10, .45)
        for s in (-1, 1):
            at = w + Y * s * (W + .42)
            hoist.wheel(g, at, Y, .86, WOODS, 'beam', .13, .10, 8, .085, (.15, .34), 16, turn=.12 + .2 * s, col=.80)
            for i in range(8):                      # the hand spokes, worn pale
                a = .12 + .2 * s + i * pi / 4
                d = V(cos(a), 0, sin(a))
                craft.pin(g, at + d * .79, at + d * .79 + Y * s * .052, .016, *IRON, sides=4, heads=(False, True))
                craft.member(g, at + d * .84, at + d * 1.22, .044, .044, WOODS, 'beam', arris=0, taper=.75, col=.98, seed=i)
    else:
        craft.turned(g, w - Y * .56, Y, [(0, .22), (1.12, .22)], WOODS, 'beam', 6)
        for s in (-1, 1):
            hoist.ring(g, w + Y * s * (W + .42), Y, .86, .13, .10, WOODS, 'beam', 8)
            for a in (.2, 1.3):
                d = V(cos(a), 0, sin(a)) * .9
                craft.member(g, w + Y * s * (W + .42) - d, w + Y * s * (W + .42) + d, .1, .1, WOODS, 'beam', arris=0, ends=(False, False))
    # the rope's whole way: drum, king wheel, jib head, block, and made fast
    T0, T1 = V(-.05, 0, top + .50), j(.985, 0, .02)
    low = V(T1[0] + .02, 0, 3.55)
    if fine:
        for s in (-1, 1):
            beam(V(-.05, s * .17, top - .1), V(-.05, s * .17, top + .74), .15, .10)
        for p, R in ((T0, .23), (T1, .24)):
            hoist.sheave(g, p, Y, R, .11, WOODS, 'beam', 9, .8)
        foot = hoist.block(g, low, .19, .10, (WOODS, 'beam'), (WOODS, 'beam'), IRON)
        way = np.array(hoist.reeve([(w, r, 1), (T0, .23 * .86 + .013, 1), (T1, .24 * .86 + .013, 1), (low, .19 * .86 + .013, 1), tuple(j(.93, 0, -.16))], Y, 1.2))
        up = int(np.argmax(way[:, 2] > top + .3))
        way[:up + 1, 1] = np.linspace(last[1], 0, up + 1)
        craft.rope(g, way, .026, *ROPE, sides=4)
        b0 = V(foot[0], 0, foot[2] - 1.12)
        hoist.sling(g, foot, b0, (1.15, .85, .72), .024, *ROPE, yaw=.4)
        hoist.sling(g, q - V(0, 0, .16), q - V(0, 0, 1.20), (.98, .82, .84), .024, *ROPE)
    else:
        b0 = low - V(0, 0, 1.6)
        craft.member(g, T1, b0, .05, .05, WOODS, 'rope', arris=0, ends=(False, False))
    c.block('trim', o + A @ (b0 - V(0, 0, .36)), A @ axes(.4), (1.15, .85, .72), STONE1, .05, .045, '', rgb=(.95, .92, .85))
    c.take(g, o, A)
    c.hit(o + A @ V(0, 0, 1.3), (4.6, 2.5, 2.6), axes=A)
    for x, y in ((22., 5.), (22.4, 3.9), (26.6, 2.6)):
        city.reserve.append(dict(kind='stone stack', pos=[x * U, y * U, T.Q], size=[2.4, 1.8]))


def yard_stone(city):
    """The carvers' stone: squared blocks as the raft leaves them, and three great slabs under the chisel. Too heavy to be goods."""
    m = city.new('CarversStone')
    r = m.r
    Zq = T.Q
    for cx, cy, layers in ((25.4, 2.35, ((4, 3), (3, 2), (2, 1))), (22.3, 4.9, ((3, 2), (2, 1)))):
        z = Zq
        for nx, ny in layers:
            for j in range(ny):
                cut = np.cumsum([0] + [r.choice((.62, .85, 1.0, 1.55)) for _ in range(nx)]) if nx > 1 else np.array((0, 1.))
                cut = cut / cut[-1] * nx * 1.12
                for a0, a1 in zip(cut, cut[1:]):
                    w, d, h = a1 - a0 - r.uniform(.05, .16), r.uniform(.70, 1.0), .68 - (.0 if z < Zq + .1 or nx * ny > 4 else r.uniform(0, .16))
                    o = np.array((cx * U + (a0 + a1) / 2 - nx * .56, cy * U + (j - (ny - 1) / 2) * 1.08 + r.uniform(-.07, .07), z))
                    m.block('trim', o, axes(r.uniform(-.12, .12)), (w, d, h), STONE1 if r.random() < .5 else STONE2, .055, .05, 'd', rgb=np.array((1.0, .97, .90)) * r.uniform(.70, 1.02))
            z += .68
        nx, ny = layers[0]
        m.hit((cx * U, cy * U, Zq + .34), (nx * 1.12, ny * 1.08, .68))
        for i, (nx, ny) in enumerate(layers[1:]):
            m.hit((cx * U, cy * U, Zq + 1.02 + .68 * i), (nx * 1.12, ny * 1.08, .68))
    for x, y, yaw, name in ((22.1, 10.35, 0, 'slabA'), (25.3, 10.45, .12, 'slabB'), (24.2, 8.6, -.7, 'slabA')):
        A = axes(yaw)
        a = -.16
        L = A @ np.array(((1, 0, 0), (0, cos(a), -sin(a)), (0, sin(a), cos(a))))
        o = np.array((x * U, y * U, T.WORK))
        m.block('trim', o + A @ (0, 0, 0), A, (1.5, .9, .22), STONE2, .03, .01, 'd')
        m.block('trim', o + Z * .2, L, (1.24, .34, 1.9), STONE1, .05, .03, 'd', taper=.08)
        K.carve_quad(m, name, o + Z * .26, L, 1.02, 1.7, y=-.175)
        m.hit(o + Z * 1.05, (1.4, .8, 2.1), axes=A)


def hide(m, o, d, n, w, h, skin=True):
    """A scraped skin pegged by its hind legs: one softly hanging sheet, d along its own stretch of the rope so both pegs reach it, the skin's outline in its picture. Lit smooth; the sheet is two-sided. With skin off, a length of washed cloth."""
    r = m.r
    nu, nv = (1, 1) if m.lod else (4, 5)
    w *= 1.12
    k, flip = r.choice((0, .5)), r.random() < .5
    t = np.array((1.30, 1.22, 1.10)) * r.uniform(.86, 1.12)
    side, lean, swing, ph = r.choice((-1, 1)), r.uniform(-.05, .05), r.uniform(-.06, .06), r.uniform(0, 6.28)
    if skin:                                             # fresh, smoked, half cured or dark: no two on a line alike, nor of one size
        q = int(ph * 1e3); t = t * ((.80, .70, .58), (.66, .56, .48), (.74, .62, .46), (.48, .40, .35), (.70, .60, .54))[q % 5]
        w, h = w * (.80, .94, 1.08)[q // 5 % 3], h * (.86, 1., 1.08)[q // 15 % 3]
    def at(u, v):            # u across from -1 to 1, v down from 0 to 1
        hung = 1 - .10 * v * u * u                                   # the flanks draw in below the pegs
        z = .05 - h * v - .07 * (1 - u * u) * (1 - v) ** 2           # the back sags between its two pegs
        out = side * .07 * sin(pi * min(1, v * 1.08)) * (1 - .75 * u * u) + .035 * sin(3.1 * u + ph) * (.3 + v) + lean * v - side * .05 * max(0, v - .6) * u * u * 2
        return o + d * (u * w * .5 * hung + swing * v) + Z * z + n * out
    G = np.array([[at(-1 + 2 * i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)])
    N = np.cross(np.gradient(G, axis=1), -np.gradient(G, axis=0))
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    for j in range(nv):
        for i in range(nu):
            I = ((j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i))
            p = np.array([G[a] for a in I]); q = np.array([N[a] for a in I])
            f = np.cross(p[1] - p[0], p[2] - p[0])
            uv = [(k + .5 * ((1 - b / nu) if flip else b / nu), a / nv) for a, b in I]
            q = q if (q @ f).sum() > 0 else -q
            if skin:
                m.poly('hide', p, uv, q, np.array([t * (1.06 - .20 * abs(2 * b / nu - 1) ** 2 - .10 * (a / nv) ** 2) for a, b in I]))
            else:
                uv = [(b / nu * w / 1.5, k * .667 + .01 + (.31, .31, .24)[int(k)] * a / nv) for a, b in I]
                m.poly('cloth', p, uv, q, np.array([t] * 4))
                m.poly('cloth', p[::-1], uv[::-1], -q[::-1], np.array([t * .86] * 4))


def hide_frame(city, name, a, b, z, seed=0):
    """Two shear-leg stands and a line of hides between them. It stands for good; the hides are part of it."""
    m = city.mesh.get('Frames') or city.new('Frames')
    a, b = np.array((*a, z)), np.array((*b, z))
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0], 0))
    H = 3.0
    for p in (a, b):
        for s in (-1, 1):
            K.timber(m, p + n * s * .85, p - n * s * .10 + Z * (H + .25), .13)
        K.timber(m, p + n * .5 + Z * 1.1, p - n * .5 + Z * 1.1, .09)
        tie(m, p + Z * (H + .02), .30, .17, np.stack((n, -d, Z), 1), 5, .018)
        if not city.lod:
            for s in (-1, 1):               # each leg stands in a worked stone, so it does not walk
                K.socket(m, p + n * s * .81, np.stack((d, n, Z), 1), .34, .20, .13, leg=(p + n * s * .85, p - n * s * .10 + Z * (H + .25)))
        m.hit(p + Z * 1.3, (.3, 1.5, 2.6), axes=np.stack((d, n, Z), 1))
    L = np.linalg.norm(b - a)
    k = max(4, round(L / 1.0))
    sag = lambda t: H - .35 * 4 * t * (1 - t)
    P = [a + d * L * i / k + Z * sag(i / k) for i in range(k + 1)]
    for p, q_ in zip(P, P[1:]):
        K.pole(m, p, q_, .02, 4, 'rope', rgb=(1, 1, 1))
        if m.r.random() < .86:
            hide(m, (p + q_) / 2 + Z * .03, (q_ - p) / np.linalg.norm(q_ - p), n, m.r.uniform(.78, .98), m.r.uniform(1.45, 1.95))
    city.reserve.append(dict(kind='hide frame', building=name, pos=((a + b) / 2).round(3).tolist()))


def frames(city):
    hide_frame(city, 'SmokeHouse', (22. * U, 12.35 * U), (26.4 * U, 12.35 * U), S)
    hide_frame(city, 'HuntersHouse', (12.9 * U, 21.0 * U), (12.9 * U, 23.2 * U), T.B)
    hide_frame(city, 'LowerMarket', (13.5 * U, -14.0 * U), (13.5 * U, -10.4 * U), T.M)
    hide_frame(city, 'QuarryHouse', (-10.4 * U, 12.4 * U), (-6.6 * U, 12.4 * U), T.A)


def gates(city):
    for k, g in T.GATES.items():
        m = city.new('Gate' + k)
        o = np.array((g['at'][0] * U, g['at'][1] * U, g['z']))
        K.gate(m, o, 0., clear=g['clear'], h=g['h'], w=g['w'])
        ts_street.gate_vines(m, o, g)


def links(city):
    for k, v in T.LINKS.items():
        m = city.new('Link_' + k)
        r = T.m2(v['rect'])
        long_x = r[2] - r[0] > 0 and k == 'MasonsLane'
        for s in 'SENW':
            E = edge(r, s)
            across = (s in 'SN') == (k == 'MasonsLane')
            plain(city, m, 'Link_' + k, E, v['z0'] + .1, v['z1'], dict(k='wall', win=1 if across else 0), foot=v['z0'] + .4, frieze='fret', inner=True, hits=False)
            K.course(m, E, 0, E.len, v['z0'] - .1, .34, .14, .5, CAP, (1.2, 2.2), 'b')
        m.floor('wood', box(*r), v['z0'], 2., rgb=.6, down=True)
        m.hit(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (v['z0'] + v['z1']) / 2), (r[2] - r[0], r[3] - r[1], v['z1'] - v['z0']))
        roof(m, r, v['z1'], inner=False, posts=False)
        for h in v['hosts']:            # a window this room is built against is not lit
            t = city.mesh[h].tri
            if 'glow' in t:         # windows only: a lantern's panes are a sheet of their own
                def blind(q):           # wholly behind the room; one that shows past its end stays lit
                    p = q[..., :3].reshape(-1, 3) + q[0, 0, 3:6] * .75
                    return (p[:, 0].min() > r[0] and p[:, 0].max() < r[2] and p[:, 1].min() > r[1] - .1 and p[:, 1].max() < r[3] + .1
                            and v['z0'] - .5 < p[:, 2].mean() < v['z1'] + .8)
                t['glow'] = [q for q in t['glow'] if not blind(np.asarray(q))]


import ts_street     # noqa: E402  it builds with the helpers above
import sleeper_green
import ts_green
import ts_rocks


BARE = ((35.6, -26., 2.6), (40.5, -26.1, 2.6))       # x, y, metres: where a drying rack and a bench stand on the terrace edge, nothing grows


def outside(reach=42., step=2.):
    """Eyes in the fields and on the water round the city, a walker's, a boatman's and a swimmer's, and the land's own triangles, which hide what is behind them."""
    x0, y0, x1, y1 = _o.bounds; xs, ys = np.arange(x0 - reach, x1 + reach, step), np.arange(y0 - reach, y1 + reach, step)
    H = np.array([[land(x, y) for x in xs] for y in ys]); X, Y = np.meshgrid(xs, ys); V = np.stack((X, Y, H), -1); a, b, c_, d = V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]
    E = []
    for x, y, z in V[::2, ::2].reshape(-1, 3):
        if not _o.buffer(.6).contains(Point(x, y)):
            E += [(x, y, max(z, 0) + 1.65)] + ([(x, y, .25)] if z < -1.2 else [])
    return np.array(E), np.concatenate((np.stack((a, b, c_), 2).reshape(-1, 3, 3), np.stack((a, c_, d), 2).reshape(-1, 3, 3)))


def closed(c):
    """Give a face to all that a walker would otherwise see through. What it adds is kept in work/ under the geometry's own hash, so an unchanged city does not work it out twice."""
    import ts_walk, lean, hashlib, pickle
    from lite import faces
    ms = {k: m for k, m in c.mesh.items() if k != 'Leaf'}; out, c.ground = outside(); c.eyes = np.concatenate((ts_walk.eyes(c), out)); T_ = np.concatenate([a[..., :3] for m in ms.values() for a in m.arrays().values()] + [c.ground]); n_ = len(c.eyes); c.eyes = faces.clear(faces._scene(T_), T_, c.eyes); c.buried = n_ - len(c.eyes); h = hashlib.md5(Path(lean.__file__).read_bytes() + c.eyes.tobytes() + c.ground.tobytes())
    for m in ms.values():
        for v in (m.tri, m.spare):
            for q in v:
                h.update(q.encode()); [h.update(a.tobytes()) for a in v[q]]
    keep = HERE.parents[2] / f'work/ts/closed_{h.hexdigest()[:16]}.pkl'
    if keep.exists():
        c.put_back, new = pickle.loads(keep.read_bytes())
        for k, v in new.items():
            for q, a in v.items():
                ms[k].tri[q] += a
            ms[k].spare.clear()
        return
    n = {k: {q: len(v) for q, v in m.tri.items()} for k, m in ms.items()}
    c.put_back = lean.show_seen(list(ms.values()), c.eyes, ground=c.ground), lean.back_up(list(ms.values()), c.eyes, ('vine', 'hide'), ground=c.ground)
    keep.parent.mkdir(parents=True, exist_ok=True); [p.unlink(missing_ok=True) for p in sorted(keep.parent.glob('closed_*.pkl'), key=lambda p: p.stat().st_mtime)[:-3]]
    part = keep.with_suffix(f'.{os.getpid()}'); part.write_bytes(pickle.dumps((c.put_back, {k: {q: v[n[k].get(q, 0):] for q, v in m.tri.items() if len(v) > n[k].get(q, 0)} for k, m in ms.items()}))); part.rename(keep)


def city(lod=0):
    c = City(lod); K.POSTS.clear(); K.GREEN.clear()
    for k in T.BUILD:
        house(c, k)
    xanmeer(c)
    streets(c)
    hist_ring(c)
    mud_ring(c)
    quay(c)
    pots(c)
    yard_stone(c)
    frames(c)
    gates(c)
    ts_street.roads(c)
    ts_street.fixed(c)
    ts_street.signs(c, edge, OPEN)
    ts_green.beds(c)
    links(c)
    for l in c.lamps:
        if l['kind'] == 'lantern':
            K.lantern(c.mesh['Street_Fixed' if l['building'] == 'stall' else l['building']], l['pos'], axes(l['yaw']), l.get('wall'), l.get('hang', .32))
    K.door_leaf(c.new('Leaf'))
    c.rocks = ts_rocks.place(_o, ROADS, land, T.QUAY_EDGE)
    eyes = [(x, y, q[4] + 1.65) for r in T.FLATS.values() for q in r for a in [T.m2(q)] for x in np.arange(a[0] + 1.2, a[2], 3.6) for y in np.arange(a[1] + 1.2, a[3], 3.6)]
    sleeper_green.lay(c, K.GREEN, eyes, BARE)
    ts_green.climb(c)
    ts_street.banners(c, edge)          # last, so that no spot before them changes its id
    if not lod:
        closed(c)
    return c


if __name__ == '__main__':
    import time
    t = time.time()
    c = city()
    print(round(time.time() - t, 1), 's', sum(m.count() for m in c.mesh.values()), 'triangles')
    for k, m in c.mesh.items():
        print(f'{k:22} {m.count():7} tris {len(m.arrays()):2} mats {len(m.boxes):3} boxes')
    have = {d['name'] for d in c.doors}
    print(len(c.doors), 'doors; missing', [k for k, v in T.BUILD.items() if v['enter'] and k not in have])
