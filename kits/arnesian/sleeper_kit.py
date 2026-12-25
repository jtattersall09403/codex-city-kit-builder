"""The Stone-Sleepers' modular kit: walls, openings, piers, beams, cornices, stairs, gates, copings.

Every part is laid along an edge: `Edge` gives a frame whose X runs along the wall (left to right seen from outside),
whose -Y looks out and whose Z is up. A house is any polygon; each of its edges takes a front. The parts keep to one
set of heights so any two meet:

    roof line R        coping and posts stand on it
    R - .36 .. R       cornice, oversails .24
    R - .98 .. R - .36 painted frieze, proud .07 (over an open front it is the beam, .74 deep)
    R - 1.11           red fillet
    foot + .46         plinth, proud .09
"""
from contextlib import nullcontext
from math import atan2, hypot, pi, sin, cos, ceil
from contextlib import contextmanager
import random
import numpy as np
from shapely import Polygon, LineString, Point
from lean import Mesh, axes, Z
from sleeper_maps import TRIM, CARVE, WOOD, VINE

CORNICE, FRIEZE, FILLET, PLINTH = .34, .78, .14, .46
WALL_T = .5
DOOR = (1.24, 2.36)          # clear opening
LEAF = (1.20, 2.32, .09)
PAINT = dict(frieze='frieze')   # which of the two friezes the building now under way wears


def stone_uv(row='stone', span=4.):
    a, b = TRIM.rows[row]

    def uv(f, x, y, w, h, k):
        # the long way of the stone follows U; the short way stays inside its row
        k7 = (k * 7.13) % 1
        if f in 'lr':
            k += .37
        if h > (b - a) * 4 and w <= h:
            x, y, w, h = y, x, h, w
        t = max(.5, min(1., (b - a) * 4 / max(h, .01)))       # a face wider than its row is drawn larger both ways, never pulled one way
        return (k + x * t / span, a + (b - a) * min(1, max(0, (y / max(h, 1e-6)) * min(1, h / ((b - a) * 4)) + (k7 * (1 - min(1, h / ((b - a) * 4)))))))
    return uv


STONE1, STONE2, CAP = stone_uv('stone'), stone_uv('stone2'), stone_uv('cap')


def row_uv(row, u0=0.):
    a, b = TRIM.rows[row]

    def uv(f, x, y, w, h, k):
        return (u0 + x / 4, b + (a - b) * min(1, max(0, y / h)))
    return uv


def carve_quad(m, name, o, A, w, h, y=0., rgb=None, flip=False):
    """A carved panel w x h standing on o in frame A, facing -Y at depth y."""
    x0, y0, x1, y1 = [v / 8 for v in CARVE[name]]
    if flip:
        x0, x1 = x1, x0
    p = np.array(((-w / 2, y, 0), (w / 2, y, 0), (w / 2, y, h), (-w / 2, y, h)))
    m.poly('carve', p @ A.T + o, ((x0, y1), (x1, y1), (x1, y0), (x0, y0)), A @ (0, -1, 0), rgb)


def sign_uv(i, a, b):
    """Where (a across, b down, both 0 to 1) of carved sign i lies on the months sheet."""
    e = .012
    return ((i % 4 + e + a * (1 - 2 * e)) / 4, (i // 4 + e + b * (1 - 2 * e)) / 4)


def sign_quad(m, i, o, A, w, h, y=0., rgb=None):
    p = np.array(((-w / 2, y, 0), (w / 2, y, 0), (w / 2, y, h), (-w / 2, y, h)))
    m.poly('months', p @ A.T + o, [sign_uv(i, *q) for q in ((0, 1), (1, 1), (1, 0), (0, 0))], A @ (0, -1, 0), rgb)


class Edge:
    def __init__(self, a, b, z=0.):
        self.a, self.b = np.asarray(a, float), np.asarray(b, float)
        d = self.b - self.a
        self.len = hypot(*d)
        self.d = d / self.len
        self.yaw = atan2(d[1], d[0])
        self.A = axes(self.yaw)
        self.z = z

    def at(self, x, y=0., z=0.):
        """x along, y inwards, z absolute."""
        return np.array((*(self.a + self.d * x + np.array((-self.d[1], self.d[0])) * y), z))


def quad(m, mat, E, x0, x1, z0, z1, y=0., rgb=None, span=4., cols=None):
    """Wall face with world-metre UVs, so courses run through every joint."""
    if x1 - x0 < 1e-3 or z1 - z0 < 1e-3:
        return
    u0 = (E.a @ E.d) / span
    p = [E.at(x0, y, z0), E.at(x1, y, z0), E.at(x1, y, z1), E.at(x0, y, z1)]
    m.poly(mat, p, [(u0 + x / span, -z / span) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], E.A @ (0, -1, 0), cols if cols is not None else rgb)


def damp(z, foot):
    """Base courses are darker and greener than the wall above."""
    t = min(1, max(0, (z - foot) / 1.5))
    return np.array((.70, .72, .60)) * (1 - t) + np.array((1., 1., 1.)) * t


def wall(m, E, z0, z1, openings=(), foot=None, mat='wall', y=0., wet=None):
    """A wall face from z0 to z1 with rectangular openings (x0, x1, z0, z1). Damp climbs from foot."""
    foot = z0 if foot is None else foot
    xs = sorted({0., E.len, *[v for o in openings for v in o[:2]]})
    zs = {z0, z1, *[v for o in openings for v in o[2:4]]}
    if not m.lod:
        for d in (.7, 1.6):
            if z0 < foot + d < z1 - .3:
                zs.add(foot + d)
        n = ceil(E.len / 3.4)
        xs = sorted(set(xs) | {E.len * i / n for i in range(1, n)})
    zs = sorted(zs)
    for a, b in zip(zs, zs[1:]):
        run = None
        for i, j in zip(xs, xs[1:]):
            c = ((i + j) / 2, (a + b) / 2)
            if any(o[0] < c[0] < o[1] and o[2] < c[1] < o[3] for o in openings) or j - i < 1e-4:
                continue
            k = [damp(a, foot), damp(a, foot), damp(b, foot), damp(b, foot)]
            quad(m, 'wallwet' if (wet is not None and b <= wet + .01) else mat, E, i, j, a, b, y, cols=np.array(k))
    for o in openings:
        reveal(m, E, *o[:4], y=y)


def reveal(m, E, x0, x1, z0, z1, depth=.42, y=0., sill=True):
    A = E.A
    a, b = TRIM.rows['stone']
    for x, s in ((x0, 1), (x1, -1)):
        p = [E.at(x, y, z0), E.at(x, y + depth, z0), E.at(x, y + depth, z1), E.at(x, y, z1)]
        uv = [(z0 / 4, a), (z0 / 4, b), (z1 / 4, b), (z1 / 4, a)]
        if s < 0:
            p, uv = p[::-1], uv[::-1]
        m.poly('trim', p, uv, A @ (s, 0, 0), .8)
    p = [E.at(x0, y, z1), E.at(x0, y + depth, z1), E.at(x1, y + depth, z1), E.at(x1, y, z1)]
    m.poly('trim', p, [(x0 / 4, a), (x0 / 4, b), (x1 / 4, b), (x1 / 4, a)], (0, 0, -1), .7)
    if sill:
        p = [E.at(x0, y, z0), E.at(x1, y, z0), E.at(x1, y + depth, z0), E.at(x0, y + depth, z0)]
        m.poly('trim', p, [(x0 / 4, a), (x1 / 4, a), (x1 / 4, b), (x0 / 4, b)], (0, 0, 1))


def course(m, E, x0, x1, z, h, proud, depth, uv=CAP, lens=(.75, 1.35), hide='bd', jit=.012, chamfer=.035, y=0., rgb=None, ends=True):
    """A run of real stones along an edge. Their joints and heights differ, so the line is never ruled."""
    L = x1 - x0
    if L < .05:
        return
    if m.lod:
        n = 1
    else:
        n = max(1, round(L / (sum(lens) / 2)))
    cut = [x0 + L * i / n for i in range(n + 1)]
    for i in range(1, n):
        cut[i] += m.r.uniform(-.14, .14) * L / n
    for i, (a, b) in enumerate(zip(cut, cut[1:])):
        dz = 0 if m.lod else m.r.uniform(-1, 1) * jit
        dy = 0 if m.lod else m.r.uniform(-1, 1) * jit
        seen = jit > .02 and not m.lod and not m.thrift          # stones this loose show their ends in the joint
        hd = hide + ('' if seen or (i == 0 and ends) else 'l') + ('' if seen or (i == n - 1 and ends) else 'r')
        t = 1. if m.lod else m.r.uniform(.78, 1.10)
        m.block('trim', E.at((a + b) / 2, y + depth / 2 - proud + dy, z), E.A, (b - a - (0 if m.lod else .008), depth, h + dz), uv, chamfer, jit * .8, hd,
                rgb=np.full(3, t) if rgb is None else np.asarray(rgb) * t)
    if n > 1 and not m.lod and not jit > .02:       # a dark bed behind the joints, so no notch between two stones looks into the hollow wall
        q, f, back = chamfer + .012, y - proud, y - proud + depth - (0 if 'b' in hide else chamfer + .012)
        v0, v1 = TRIM.rows['stone']
        N = ceil(L / 4)             # in short lengths, so a long terrace can still be cut into pieces
        for i in range(N):
            a, b = (x0 + q + (L - 2 * q) * j / N for j in (i, i + 1))
            uv = [(a / 4, v1), (b / 4, v1), (b / 4, v0), (a / 4, v0)]
            if 'f' not in hide:
                m.poly('trim', [E.at(a, f + q, z), E.at(b, f + q, z), E.at(b, f + q, z + h - q), E.at(a, f + q, z + h - q)], uv, E.A @ (0, -1, 0), .34)
            if 'u' not in hide:
                m.poly('trim', [E.at(a, f + q, z + h - q), E.at(b, f + q, z + h - q), E.at(b, back, z + h - q), E.at(a, back, z + h - q)], uv, (0, 0, 1), .34)
            with m.aside():             # its underside and back, for where the course stands proud of the wall or free of it
                m.poly('trim', [E.at(a, back, z + q), E.at(b, back, z + q), E.at(b, f + q, z + q), E.at(a, f + q, z + q)], uv, (0, 0, -1), .34)
                m.poly('trim', [E.at(b, back, z + q), E.at(a, back, z + q), E.at(a, back, z + h - q), E.at(b, back, z + h - q)], uv, E.A @ (0, 1, 0), .34)


def fitted(row, x0, x1, h):
    """(u0, metres a sheet) so a painted band starts and stops between figures: the serpent on the stone block that parts it, the key on its gap."""
    a, b = TRIM.rows[row]
    g = 4 * h / ((b - a) * 4)
    if row not in ('frieze', 'fret'):
        return None
    lead, step = (.215, 1.) if row == 'frieze' else (0., .125)
    n = max(1, round(((x1 - x0) / g - lead) / step)) * step + lead
    f = (x1 - x0) / (n * g)
    if not .72 < f < 1.38:                          # too short for a whole serpent: begin on the block and stop where the wall does
        f = 1.
    return 1 - lead - x0 / (g * f), g * f


def band(m, E, x0, x1, z, h, row, proud, y=0., u0=None, bottom=True, ends=True, rgb=None, g=None, top=False):
    """A flat painted strip standing proud of the wall."""
    a, b = TRIM.rows[row]
    u0 = (E.a @ E.d) / 4 if u0 is None else u0
    f = y - proud
    if x1 - x0 > 9:         # a long strip in lengths, so a merged street or pyramid can be cut into pieces
        n = ceil((x1 - x0) / 6)
        for i in range(n):
            band(m, E, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, z, h, row, proud, y, u0, bottom, False, rgb, g, top)
        if ends:
            for x, e in ((x0, 0), (x1, 1)):
                band(m, E, x - .001 * e, x + .001 * (1 - e), z, h, row, proud, y, u0, bottom, True, rgb, g, top)
        return
    p = [E.at(x0, f, z), E.at(x1, f, z), E.at(x1, f, z + h), E.at(x0, f, z + h)]
    g = g or 4 * h / ((b - a) * 4) if row in ('panels', 'fret', 'frieze') else 4        # figures keep their shape whatever height a band is drawn at
    m.poly('trim', p, [(u0 + x0 / g, b), (u0 + x1 / g, b), (u0 + x1 / g, a), (u0 + x0 / g, a)], E.A @ (0, -1, 0), rgb)
    with nullcontext() if bottom and proud > .03 else m.aside():
        s, t = TRIM.rows['stone']
        p = [E.at(x0, y, z), E.at(x1, y, z), E.at(x1, f, z), E.at(x0, f, z)]
        m.poly('trim', p, [(x0 / 4, s), (x1 / 4, s), (x1 / 4, s + proud / 4), (x0 / 4, s + proud / 4)], (0, 0, -1), .75)
    if top:             # one that ends below the eye
        s, t = TRIM.rows['stone']
        p = [E.at(x0, f, z + h), E.at(x1, f, z + h), E.at(x1, y, z + h), E.at(x0, y, z + h)]
        m.poly('trim', p, [(x0 / 4, s), (x1 / 4, s), (x1 / 4, s + proud / 4), (x0 / 4, s + proud / 4)], (0, 0, 1), rgb)
    if ends:
        for x, sg in ((x0, -1), (x1, 1)):
            p = [E.at(x, y, z), E.at(x, f, z), E.at(x, f, z + h), E.at(x, y, z + h)]
            uv = [(u0, b), (u0 + proud / 4, b), (u0 + proud / 4, a), (u0, a)]
            if sg > 0:
                p, uv = p[::-1], uv[::-1]
            m.poly('trim', p, uv, E.A @ (sg, 0, 0), rgb)


def crown(m, E, R, x0=0., x1=None, frieze='frieze', y=0., ext0=0., ext1=0.):
    """Cornice, frieze and fillet at the head of a wall. ext carries the band round a convex corner, where the next side meets it."""
    x1 = E.len if x1 is None else x1
    h = FRIEZE if frieze == 'frieze' else .36
    p = .07
    low = R - CORNICE
    frieze_ = PAINT['frieze'] if frieze == 'frieze' else frieze
    u0, g = fitted(frieze_, x0 - ext0 * p, x1 + ext1 * p, h) or (None, None)
    band(m, E, x0 - ext0 * p, x1 + ext1 * p, low - h, h, frieze_, p, y, u0, ends=False, bottom=False, g=g)
    if not (ext0 and ext1):
        for x, e in ((x0, ext0), (x1, ext1)):
            if not e:
                band(m, E, x - (.001 if x else 0), x + (0 if x else .001), low - h, h, frieze_, p, y, bottom=False)
    if frieze == 'frieze':
        band(m, E, x0 - ext0 * .11, x1 + ext1 * .11, low - h - FILLET, FILLET, 'red', .11, y, ends=False, top=True)
    # butt joint: this side runs past the first corner and stops against the next side at the second
    course(m, E, x0 - ext0 * .34, x1 - ext1 * .38, low, CORNICE, .34, .72, CAP, y=y, lens=(1.0, 2.0), hide=('b' if m.lod else 'bd') + ('r' if ext1 else ''))
    if x1 - ext1 * .38 - x0 + ext0 * .34 > .1:
        m.hit(E.at((x0 - ext0 * .34 + x1 - ext1 * .38) / 2, y + .02, low + CORNICE / 2), (x1 - ext1 * .38 - x0 + ext0 * .34, .72, CORNICE), axes=E.A)          # a ledge a foot can stand on carries it


def parapet(m, E, z, x0=0., x1=None, h=.42, posts=True, t=.46, y=.02, hit=True):
    x1 = E.len if x1 is None else x1
    if x1 - x0 < .3:
        return
    course(m, E, x0, x1, z - .02, h, 0, t, STONE2, (.9, 1.9), 'd', y=y + .10, jit=.035, chamfer=.05)
    if posts:
        n = max(1, round((x1 - x0) / 4.6))
        for i in range(n + 1):
            x = x0 + .22 + (x1 - x0 - .44) * i / n
            post(m, E.at(x, y + .10 + t / 2, z - .02), E.A, h + .30)
    if hit:
        m.hit(E.at((x0 + x1) / 2, y + .10 + t / 2, z + h / 2), (x1 - x0, t, h), axes=E.A)


POSTS = []          # where a guard post stands in the city being built; emptied by the builder before each one


def post(m, o, A, h=.8, w=.42):
    if any(hypot(o[0] - q[0], o[1] - q[1]) < .95 and abs(o[2] - q[2]) < .75 for q in POSTS):
        return                          # two guards that meet share one post
    POSTS.append(np.array(o))
    m.block('trim', o, A, (w, w, h - .16), STONE1, .03, .012, 'du', taper=.012)
    m.block('trim', o + Z * (h - .17), A, (w + .09, w + .09, .17), CAP, .035, .012, 'd')


def pier(m, o, A, h, w=.84, carved=None, hit=True):
    """A battered pier of single stones: foot, shaft, painted necking, broad capital."""
    r = m.r
    if m.lod:
        m.block('trim', o, A, (w, w, h), STONE1, hide='du')
        return
    m.block('trim', o, A, (w + .24, w + .24, .26), STONE2, .035, .015, 'd')
    m.block('trim', o + Z * .26, A, (w + .10, w + .10, .20), CAP, .03, .012, 'd')
    body = h - .46 - .20 - .34
    n = max(3, round(body / .52))
    z = .46
    for i in range(n):
        hh = body / n
        t = 1 - .13 * (i + .5) / n
        s = r.uniform(-.012, .012)
        m.block('trim', o + A @ (s, r.uniform(-.012, .012), z), A, (w * t + r.uniform(-.015, .015), w * t + r.uniform(-.015, .015), hh), STONE1, .024, .010, 'du', taper=.006,
                rgb=np.full(3, r.uniform(.78, 1.10)))
        z += hh
    pick = random.Random(int(abs(o[0]) * 97 + abs(o[1]) * 131))        # no two piers in a row carry the same signs
    for f in range(4):
        B = A @ axes(f * pi / 2)
        E = Edge((o + B @ (-w * .47, -w * .47, 0))[:2], (o + B @ (w * .47, -w * .47, 0))[:2])
        band(m, E, 0, E.len, o[2] + z, .20, 'fret', .0, ends=False, bottom=False)
        sign = pick.choice((carved, carved, 'pierA', 'pierB', 'slabA', 'slabB', 'disc', None, None, None)) if carved else None
        if sign:
            tall = w * .62 if sign == 'disc' else min(1.5, body * .72) * pick.uniform(.86, 1.)
            up, k = .16 + (body * .5 if sign == 'disc' else pick.uniform(0, .12)), .065 * w / body         # it leans back with the shaft
            L, d = B @ np.array(((1, 0, 0), (0, 1, k), (0, 0, 1.))), -w * .5 - .034 + k * up
            carve_quad(m, sign, o + Z * (.46 + up), L, w * .62, tall, y=d)
            s0, s1 = TRIM.rows['stone']; q = lambda x, y, zz: o + Z * (.46 + up) + L @ np.array((x, y, zz)); a = w * .31
            for P, nn in (((q(-a, d + .05, 0), q(-a, d, 0), q(-a, d, tall), q(-a, d + .05, tall)), (-1, 0, 0)), ((q(a, d, 0), q(a, d + .05, 0), q(a, d + .05, tall), q(a, d, tall)), (1, 0, 0)),
                          ((q(-a, d, tall), q(a, d, tall), q(a, d + .05, tall), q(-a, d + .05, tall)), (0, 0, 1))):
                m.poly('trim', P, [(0, s0), (.0125, s0), (.0125, s0 + tall / 4 * .3), (0, s0 + tall / 4 * .3)] if nn[2] == 0 else [(0, s0), (a / 2, s0), (a / 2, s0 + .0125), (0, s0 + .0125)], B @ nn, .9)
    m.block('trim', o + Z * (z + .20), A, (w + .16, w + .16, .34), CAP, .045, .015, '')
    if hit:
        m.hit(o + Z * h / 2, (w + .06, w + .06, h), axes=A)


def lantern(m, p, A=np.eye(3), wall=None, hang=.32):
    """Tsonac's lantern: a reed cage that widens upward under a stepped lid, like the Xanmeer turned over. p is its middle.
    wall: how far behind it the wall stands, for one on a bracket; else it hangs from above on a rope. About 90 triangles."""
    if m.lod:
        return
    p, dark = np.asarray(p, float), (.62, .56, .50)
    a, b, z0, z1 = .080, .125, -.17, .15
    for i in range(4):
        B = A @ axes(i * pi / 2)
        q = [p + B @ v for v in ((-a, -a, z0), (a, -a, z0), (b, -b, z1), (-b, -b, z1))]
        m.poly('lantern', q, [(.18, .98), (.82, .98), (.98, .02), (.02, .02)], B @ (0, -1, 0))
        u, v = p + B @ (-a - .008, -a - .008, z0), p + B @ (-b - .008, -b - .008, z1)
        d = (v - u) / np.linalg.norm(v - u)
        x = np.cross(B @ (0, 1, 0), d); x /= np.linalg.norm(x)
        m.block('wood', u, np.stack((x, np.cross(d, x), d), 1), (.030, .030, np.linalg.norm(v - u)), timber_uv, 0, 0, 'du', rgb=np.array(dark))
    m.block('wood', p + Z * (z0 - .035), A, (.22, .22, .035), timber_uv, 0, 0, '', rgb=np.array(dark))
    m.block('wood', p + Z * z1, A, (.36, .36, .04), timber_uv, 0, 0, '', rgb=np.array(dark) * 1.1)
    m.block('wood', p + Z * (z1 + .04), A, (.22, .22, .05), timber_uv, 0, 0, 'd', rgb=np.array(dark) * 1.1)
    top = p + Z * (z1 + hang)
    pole(m, p + Z * (z1 + .08), top, .013, 3, 'rope', rgb=(1, .95, .85))
    if wall:
        q = lambda y, z: p + A @ (0, y, z1 + hang + z)
        m.block('wood', q(wall, .03), A @ np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0.))), (.075, .085, wall + .10), timber_uv, .01, 0, 'd', rgb=np.array(dark))
        timber(m, q(wall, -.30), q(.08, .0), .05, chamfer=0)


def beam(m, E, R, x0, x1, deep=.74, ext0=0., ext1=0.):
    """The painted beam over an open front, with its soffit."""
    crown(m, E, R, x0, x1, ext0=ext0, ext1=ext1)
    z = R - CORNICE - FRIEZE - FILLET
    a, b = TRIM.rows['stone2']
    p = [E.at(x0, 0, z), E.at(x0, deep, z), E.at(x1, deep, z), E.at(x1, 0, z)]
    m.poly('trim', p, [(x0 / 4, a), (x0 / 4, b), (x1 / 4, b), (x1 / 4, a)], (0, 0, -1), .7)
    p = [E.at(x1, deep, z), E.at(x0, deep, z), E.at(x0, deep, R - .3), E.at(x1, deep, R - .3)]
    m.poly('trim', p, [(x1 / 4, b), (x0 / 4, b), (x0 / 4, a), (x1 / 4, a)], E.A @ (0, 1, 0), .8)
    m.hit(E.at((x0 + x1) / 2, deep / 2, (z + R) / 2), (x1 - x0, deep, R - z), axes=E.A)


def frame(m, E, x, z, w, h, style='door'):
    """Stone surround of an opening centred at x: jamb stones and a long lintel."""
    j = .30 if style == 'door' else .20
    pr = .10 if style == 'door' else .07
    if m.lod:
        return
    for s in (-1, 1):
        n = 3 if style == 'door' else 2
        for i in range(n):
            ww = j + (.10 if i % 2 == 0 and style == 'door' else 0)
            m.block('trim', E.at(x + s * (w / 2 + ww / 2), .06 - pr / 2, z + h * i / n), E.A, (ww, pr + .12, h / n), STONE1, .02, .008, 'bdu', rgb=np.full(3, m.r.uniform(.94, 1.1)))
    L = w + 2 * j + .34
    m.block('trim', E.at(x, .06 - pr / 2 - .02, z + h), E.A, (L, pr + .17, .34 if style == 'door' else .24), CAP, .03, .01, 'b')
    if style == 'door':
        band(m, E, x - L / 2 + .06, x + L / 2 - .06, z + h + .345, .20, 'fret', .06)
    else:
        m.block('trim', E.at(x, .02 - pr / 2, z - .12), E.A, (w + .34, pr + .16, .13), CAP, .025, .008, 'b')


def door_leaf(m):
    """The city's own leaf: five upright boards under two carved stone-headed straps. Origin at the hinge foot, opening along +X."""
    w, h, t = LEAF
    a, b = [v / 2 for v in WOOD['board0']]
    n = 5
    for i in range(n):
        x0 = w * i / n
        y0, y1 = [v / 2 for v in WOOD['board%d' % (i % 4)]]
        for y, s in ((-t / 2, -1), (t / 2, 1)):
            p = [(x0, y, 0), (x0 + w / n, y, 0), (x0 + w / n, y, h), (x0, y, h)]
            uv = [(i * .3, y0), (i * .3, y1), (i * .3 + h / 2, y1), (i * .3 + h / 2, y0)]
            if s > 0:
                p, uv = p[::-1], uv[::-1]
            m.poly('wood', p, uv, (0, s, 0), .72)
    for x, s in ((0, -1), (w, 1)):
        p = [(x, -t / 2 * s, 0), (x, t / 2 * s, 0), (x, t / 2 * s, h), (x, -t / 2 * s, h)]
        m.poly('wood', p, [(0, a), (0, a + .04), (h / 2, a + .04), (h / 2, a)], (s, 0, 0), .6)
    for z in (.34, 1.16, 1.95):
        for s in (-1, 1):
            A = axes(0 if s < 0 else pi)
            m.block('wood', np.array((w / 2, s * (t / 2 + .012), z)), A, (w - .06, .03, .15), lambda f, x, y, ww, hh, k: (x / 2 + k, (WOOD['beam'][0] + .04 + y) / 2), .008, 0, 'b', rgb=(.6, .55, .5))
    m.hit((w / 2, 0, h / 2), (w, t, h))
    return m


def door(m, E, x, z, leafs, name, w=None, h=None):
    """An opening made for its leaf. Records the leaf's placement."""
    w, h = w or DOOR[0], h or DOOR[1]
    frame(m, E, x, z, w, h)
    p = E.at(x - LEAF[0] / 2, .30, z + .02)
    leafs.append(dict(name=name, pos=p, yaw=E.yaw, wall=(E.a.tolist(), E.b.tolist()), x=x, sill=z))
    # the reveal ends on dark stone behind the leaf
    p = [E.at(x - w / 2, .42, z), E.at(x + w / 2, .42, z), E.at(x + w / 2, .42, z + h), E.at(x - w / 2, .42, z + h)]
    a, b = TRIM.rows['stone2']
    m.poly('trim', p, [(0, b), (w / 4, b), (w / 4, a), (0, a)], E.A @ (0, -1, 0), .16)


def window(m, E, x, z, w, h, lit=True):
    frame(m, E, x, z, w, h, 'window')
    p = [E.at(x - w / 2, .26, z), E.at(x + w / 2, .26, z), E.at(x + w / 2, .26, z + h), E.at(x - w / 2, .26, z + h)]
    u = m.r.random()
    m.poly('glow', p, [(u, h / 1), (u + w / 1, h / 1), (u + w / 1, 0), (u, 0)], E.A @ (0, -1, 0))


def lattice(m, E, x, z, w, h):
    """A lit reed screen set flat on a wall in a stone surround, where there is no room for a window."""
    p = [E.at(x - w / 2, -.03, z), E.at(x + w / 2, -.03, z), E.at(x + w / 2, -.03, z + h), E.at(x - w / 2, -.03, z + h)]
    m.poly('glow', p, [(0, h), (w, h), (w, 0), (0, 0)], E.A @ (0, -1, 0))
    if m.lod:
        return
    for zz in (z - .12, z + h):
        m.block('trim', E.at(x, -.01, zz), E.A, (w + .3, .2, .12), CAP, .02, .008, 'b')
    for s in (-1, 1):
        m.block('trim', E.at(x + s * (w / 2 + .07), -.01, z), E.A, (.14, .16, h), STONE1, .02, .008, 'bdu')


def loggia(m, E, x, z, w, h, seen=None):
    """A wide shaded opening with a stone mullion: how an upper room looks out over the roofs."""
    reveal(m, E, x - w / 2, x + w / 2, z, z + h)
    g = min(h, seen or h)           # the lit screen stops where the painted band hides the opening
    p = [E.at(x - w / 2, .42, z), E.at(x + w / 2, .42, z), E.at(x + w / 2, .42, z + g), E.at(x - w / 2, .42, z + g)]
    m.poly('glow', p, [(0, g), (w, g), (w, 0), (0, 0)], E.A @ (0, -1, 0), .8)
    if not m.lod:           # a lid on the recess: no light comes up through the joints of the coping
        m.poly('trim', [E.at(x - w / 2, -.02, z + g), E.at(x + w / 2, -.02, z + g), E.at(x + w / 2, .45, z + g), E.at(x - w / 2, .45, z + g)], [(0, TRIM.rows['stone'][0]), (w / 4, TRIM.rows['stone'][0]), (w / 4, TRIM.rows['stone'][1]), (0, TRIM.rows['stone'][1])], (0, 0, 1), .3)
    if m.lod:
        return
    n = max(1, round(w / 1.0) - 1)
    for i in range(1, n + 1):
        m.block('trim', E.at(x - w / 2 + w * i / (n + 1), .20, z), E.A, (.30, .34, h), STONE1, .03, .01, 'du')
    for s in (-1, 1):
        m.block('trim', E.at(x + s * (w / 2 + .14), .05, z - .02), E.A, (.30, .30, h + .02), STONE1, .025, .01, 'bdu')
    m.block('trim', E.at(x, .02, z + h), E.A, (w + .9, .34, .30), CAP, .035, .012, 'b')
    m.block('trim', E.at(x, .02, z - .2), E.A, (w + .8, .44, .2), CAP, .035, .012, 'b')


def cheek(m, a, b, za, zb, w=.44, rise=.34, posts=(True, True), hit=True, down=.9, fret=None, tones=(.9, 1.08)):
    """A sloped stair cheek from a (foot) to b (head), ending on square posts."""
    E = Edge(a, b)
    s0, s1 = TRIM.rows['cap']
    r0, r1 = TRIM.rows['stone2']
    n = 1 if m.lod else max(1, round(E.len / 1.5))
    for i in range(n):
        x0, x1 = E.len * i / n, E.len * (i + 1) / n
        z0, z1 = za + (zb - za) * i / n + rise, za + (zb - za) * (i + 1) / n + rise
        if not m.lod:
            z0 += m.r.uniform(-.012, .012); z1 += m.r.uniform(-.012, .012)
        t = np.full(3, 1. if m.lod else m.r.uniform(*tones))
        g = .006 if not m.lod else 0
        up = np.array((-(z1 - z0) / (x1 - x0), 0, 1)); up /= np.linalg.norm(up)
        for y, s in ((-w / 2, -1), (w / 2, 1)):
            tall = rise + down - .04; k = 1 if m.lod else max(1, round(tall / ((r1 - r0) * 4 * 1.25))); big = max(1., tall / k / ((r1 - r0) * 4))
            for j in range(k):
                l0, l1 = tall * (1 - j / k), tall * (1 - (j + 1) / k); o_ = j * .37
                p = [E.at(x0 + g, y, z0 - .04 - l0), E.at(x1 - g, y, z1 - .04 - l0), E.at(x1 - g, y, z1 - .04 - l1), E.at(x0 + g, y, z0 - .04 - l1)]
                uv = [(o_ + x0 / 4 / big, r1), (o_ + x1 / 4 / big, r1), (o_ + x1 / 4 / big, r0), (o_ + x0 / 4 / big, r0)]
                if s > 0:
                    p, uv = p[::-1], uv[::-1]
                m.poly('trim', p, uv, E.A @ (0, s, 0), t * (.92 if j % 2 == 0 else .86))
            if fret and s in fret:                          # the key runs up the outer face, framed by the stone above and below
                f0, f1 = TRIM.rows['fret']; h_ = .34; sp = h_ / (f1 - f0); X0, X1 = E.len * i / n, E.len * (i + 1) / n
                p = [E.at(X0, y + s * .035, z0 - .26 - h_), E.at(X1, y + s * .035, z1 - .26 - h_), E.at(X1, y + s * .035, z1 - .26), E.at(X0, y + s * .035, z0 - .26)]
                uv = [(X0 / sp, f1), (X1 / sp, f1), (X1 / sp, f0), (X0 / sp, f0)]
                m.poly('trim', p if s < 0 else p[::-1], uv if s < 0 else uv[::-1], E.A @ (0, s, 0), t)
                for z_, sg in ((0, 1), (-h_, -1)):          # its thin edges
                    e = [E.at(X0, y + s * .035, z0 - .26 + z_), E.at(X1, y + s * .035, z1 - .26 + z_), E.at(X1, y, z1 - .26 + z_), E.at(X0, y, z0 - .26 + z_)]
                    m.poly('trim', e if -s * sg > 0 else e[::-1], [(X0 / 4, s1), (X1 / 4, s1), (X1 / 4, s1 - .01), (X0 / 4, s1 - .01)], up * sg, t * (.95 if sg > 0 else .6))
            q = [E.at(x0 + g, y, z0 - .04), E.at(x1 - g, y, z1 - .04), E.at(x1 - g, y - s * .04, z1), E.at(x0 + g, y - s * .04, z0)]
            uv = [(x0 / 4, s1), (x1 / 4, s1), (x1 / 4, s1 - .02), (x0 / 4, s1 - .02)]
            ns = np.array([(0, s, 0), (0, s, 0), up, up], float) @ E.A.T
            if s > 0:
                q, uv, ns = q[::-1], uv[::-1], ns[::-1]
            m.poly('trim', q, uv, ns, t)
        p = [E.at(x0 + g, -w / 2 + .04, z0), E.at(x1 - g, -w / 2 + .04, z1), E.at(x1 - g, w / 2 - .04, z1), E.at(x0 + g, w / 2 - .04, z0)]
        m.poly('trim', p, [(x0 / 4, s1), (x1 / 4, s1), (x1 / 4, s0), (x0 / 4, s0)], E.A @ up, t)
    if posts[0]:
        post(m, E.at(.05, 0, za - .1), E.A, rise + .55, w + .12)
    if posts[1]:
        post(m, E.at(E.len - .05, 0, zb - .1), E.A, rise + .55, w + .12)
    if hit:
        c = (E.at(0, 0, za) + E.at(E.len, 0, zb)) / 2 + Z * (rise / 2 - .2)
        L = hypot(E.len, zb - za)
        X = np.array((*(E.d * E.len / L), (zb - za) / L))
        Y = np.array((-E.d[1], E.d[0], 0))
        m.hit(c, (L, w, rise + .4), axes=np.stack((X, Y, np.cross(X, Y)), 1))


def stair(m, area, origin, up, z0, z1, n, going=.29, mat='trim'):
    """Treads and risers clipped to a polygon, both from one strip of the sheet. Walks on one ramp."""
    from shapely import constrained_delaunay_triangles
    from shapely.geometry.polygon import orient
    u = np.array(up); t = np.array((-u[1], u[0])); o = np.array(origin)
    a, b = TRIM.rows['stair']
    H = _strip = b - a
    rise = (z1 - z0) / n
    nose = a + H * .30 / .47
    q = np.array(area.exterior.coords)[:, :2] - o
    lo, hi = (q @ t).min() - 1, (q @ t).max() + 1
    step = 1 if not m.lod else max(1, n // (4 if m.lod == 1 else 2))
    for i in range(0, n, step):
        k = min(step, n - i)
        g = going * k
        s0 = going * i
        quad_ = Polygon([tuple(o + u * s + t * v) for s, v in ((s0, lo), (s0 + g, lo), (s0 + g, hi), (s0, hi))])
        part = area.intersection(quad_)
        z = z0 + rise * (i + k)
        tone = 1. if m.lod else m.r.uniform(.92, 1.06)
        for c in getattr(part, 'geoms', [part]):
            if c.geom_type != 'Polygon' or c.area < 1e-4:
                continue
            for tri in constrained_delaunay_triangles(c).geoms:
                p = np.array(orient(tri).exterior.coords)[:3, :2]
                uv = [((x - o) @ t / 4 + i * .23, nose + (a - nose) * ((x - o) @ u - s0) / g) for x in p]
                m.poly(mat, np.column_stack((p, np.full(3, z))), uv, (0, 0, 1), tone)
        line = LineString([tuple(o + u * (s0 + .001) + t * v) for v in (lo, hi)]).intersection(area)
        for c in getattr(line, 'geoms', [line]):
            if c.geom_type != 'LineString' or c.length < .02:
                continue
            (x0, y0), (x1, y1) = c.coords[0], c.coords[-1]
            v0, v1 = (np.array((x0, y0)) - o) @ t, (np.array((x1, y1)) - o) @ t
            if v0 < v1:
                v0, v1 = v1, v0
            A_, B_ = o + u * s0 + t * v0, o + u * s0 + t * v1
            # an uneven nosing stands 15 mm proud of the riser
            m.poly(mat, [(*A_, z - rise * k), (*B_, z - rise * k), (*B_, z), (*A_, z)],
                   [(v0 / 4 + i * .23, b), (v1 / 4 + i * .23, b), (v1 / 4 + i * .23, nose), (v0 / 4 + i * .23, nose)], (-u[0], -u[1], 0), tone * .96)
    # collision: one ramp through the nosings
    mid = [v for v in (lo + 1, hi - 1)]
    L = going * n
    A0 = np.stack((np.array((*u * L, z1 - z0)) / hypot(L, z1 - z0), np.array((*t, 0)), np.cross(np.array((*u * L, z1 - z0)) / hypot(L, z1 - z0), (*t, 0))), 1)
    c = np.array((*(o + u * L / 2 + t * (mid[0] + mid[1]) / 2), (z0 + z1) / 2 + rise * .5))
    m.hit(c - A0[:, 2] * .15, (hypot(L, z1 - z0), mid[1] - mid[0], .3), axes=A0)


def gate(m, o, yaw, clear=5.0, h=5.2, w=1.45):
    """A road arch: two battered watch piers with a lamp slot, a painted neck and a bowed lintel carved with the eye."""
    A = axes(yaw)
    for s in (-1, 1):
        c = o + A @ (s * (clear / 2 + w / 2), 0, 0)
        if m.lod:
            m.block('trim', c, A, (w, w * 1.02, h), STONE1, hide='d', taper=.14)
            continue
        m.block('trim', c - Z * 1.7, A, (w + .5, w + .5, 2.12), STONE2, .05, .02, 'd')
        m.block('trim', c + Z * .42, A, (w + .24, w + .24, .3), CAP, .04, .015, 'd')
        z, n = .72, 7
        for i in range(n):
            t = 1 - .24 * i / n
            m.block('trim', c + A @ (0, 0, z), A, (w * t, w * t * 1.05, (h - 1.72) / n), STONE1 if i % 2 else STONE2, .032, .016, 'du', taper=.02, rgb=np.full(3, m.r.uniform(.86, 1.06)))
            z += (h - 1.72) / n
        t = .80
        for f in range(4):
            B = A @ axes(f * pi / 2)
            carve_quad(m, 'fretpanel' if f % 2 else 'medal', c + Z * z, B, w * t, .98, y=-w * t / 2)
            if f in (0, 2):
                carve_quad(m, 'pierA' if s > 0 else 'pierB', c + Z * 1.0, B, .62, 1.5, y=-w * .5)
        m.block('trim', c + Z * (h - .02), A, (w + .12, w + .22, .34), CAP, .05, .015, '')
        m.hit(c + Z * h / 2, (w, w * 1.02, h), axes=A)
    # bowed lintel in seven stones
    L = clear + 2 * w + .5
    n = 1 if m.lod else 9
    x0, y0, x1, y1 = [v / 8 for v in CARVE['lintel']]
    zb = h + .32
    top = lambda x: zb + 1.0 + .42 * cos(min(1, abs(x) / (L / 2)) * pi / 2) ** .8
    d = .62
    xs = np.linspace(-L / 2, L / 2, n + 1)
    a, b = TRIM.rows['cap']
    for p, q in zip(xs, xs[1:]):
        for s in (-1, 1):
            pts = np.array(((p, s * d, zb), (q, s * d, zb), (q, s * d, top(q)), (p, s * d, top(p))))
            uv = [(x0 + (x1 - x0) * (x / L + .5), v) for x, v in ((p, y1), (q, y1), (q, y0), (p, y0))]
            if s > 0:
                pts, uv = pts[::-1], uv[::-1]
            m.poly('carve', pts @ A.T + o, uv, A @ (0, s, 0))
        # coping stones follow the bow
        r = .30
        e = .16
        up = np.array((-(top(q) - top(p)) / (q - p), 0, 1)); up /= np.linalg.norm(up)
        P = np.array(((p, -d - e, top(p)), (q, -d - e, top(q)), (q, d + e, top(q)), (p, d + e, top(p))))
        j = 0 if m.lod else m.r.uniform(-.015, .02)
        m.poly('trim', (P + (0, 0, r + j)) @ A.T + o, [(p / 4, b), (q / 4, b), (q / 4, a), (p / 4, a)], A @ up)
        for s in (-1, 1):
            y = s * (d + e)
            F = np.array(((p, y, top(p)), (q, y, top(q)), (q, y, top(q) + r + j), (p, y, top(p) + r + j)))
            uv = [(p / 4, b), (q / 4, b), (q / 4, a + .04), (p / 4, a + .04)]
            G = np.array(((p, s * d, top(p)), (q, s * d, top(q)), (q, y, top(q)), (p, y, top(p))))
            gv = [(p / 4, b), (q / 4, b), (q / 4, b - .02), (p / 4, b - .02)]
            if s > 0:
                F, uv, G, gv = F[::-1], uv[::-1], G[::-1], gv[::-1]
            m.poly('trim', F @ A.T + o, uv, A @ (0, s, 0))
            m.poly('trim', G @ A.T + o, gv, -(A @ up), .7)
    a, b = TRIM.rows['stone2']
    P = np.array(((-L / 2, -d, zb), (-L / 2, d, zb), (L / 2, d, zb), (L / 2, -d, zb)))
    m.poly('trim', P @ A.T + o, [(0, a), (0, b), (L / 4, b), (L / 4, a)], (0, 0, -1), .7)
    for s in (-1, 1):
        x = s * L / 2
        P = np.array(((x, -d * s, zb), (x, d * s, zb), (x, d * s, top(x) + .3), (x, -d * s, top(x) + .3)))
        P = P if s < 0 else P
        m.poly('trim', P @ A.T + o, [(0, b), (.3, b), (.3, a), (0, a)], A @ (s, 0, 0))
    m.hit(o + Z * (zb + .7), (L, 2 * d, 1.4), axes=A)


GREEN = []           # where growth was asked for, this build: (model, edge, x, z of the coping, breadth, drop)


def vines(m, E, x, z, w, L, k=0, y=-.40):
    """Asks for growth over an edge. sleeper_green.lay chooses among all that ask, once the city stands, and makes those few full."""
    GREEN.append((m, E, x, z, w, L))
    n = max(2, round(w / .75))                      # as many throws of the dice as the old strips took, so nothing after them moves
    for _ in range(2 if m.lod else 4 * n + 1 + 6 * max(3, round(w / .36)) + 4 * (2 * n + 1) + 3 * max(2, round(w / .8))):
        m.r.random()


def litter(m, E, x0, x1, z, y=.12, often=.5):
    """Fallen leaves lying along the foot of a wall."""
    if m.lod:
        return
    from random import Random
    r = Random(int(abs(E.a[0] * 1000 + E.a[1] * 77 + x0 * 13)))          # its own dice, so nothing else moves for a few leaves
    n = int((x1 - x0) / 1.9)
    for i in range(n):
        if r.random() > often:
            continue
        w, d = r.uniform(1.1, 1.8), r.uniform(.45, .75)
        x = min(max(x0 + (x1 - x0) * (i + r.uniform(.3, .7)) / n, x0 + w / 2), x1 - w / 2); r.choice((2, 3))
        (u0, v0, u1, v1), e = VINE['beard'], .004
        a, b = (v0 + e, v1 - e) if r.random() < .5 else (v1 - e, v0 + e)
        m.poly('vine', [E.at(x - w / 2, y, z + .022), E.at(x + w / 2, y, z + .022), E.at(x + w / 2, y + d, z + .012), E.at(x - w / 2, y + d, z + .012)], [(u0 + e, a), (u0 + e, b), (u1 - e, b), (u1 - e, a)], (0, 0, 1.), r.uniform(.75, 1.15))


@contextmanager
def aside(m, o):
    """Dress something with dice of its own, so what is built after it stands where it stood."""
    keep, m.r = m.r, random.Random(round(o[0] * 131 + o[1] * 977 + o[2] * 13))
    yield
    m.r = keep


def swap(m, o, *block, **k):
    """Throws the dice a plain block would have thrown, and builds nothing: a worked stone takes its place."""
    g = Mesh(0); g.r = m.r; g.block('trim', o, *block, **k)


def socket(m, o, A, w=.40, h=.36, post=.13, leg=None):
    """The stone a post stands in: a battered foot, a worn collar, the post wedged tight and lashed over it. leg: the two ends of a post that leans, so that its rope goes round it as it stands."""
    at_, B_ = o + Z * (h + .16), A
    if leg is not None:
        a, b = [np.asarray(q, float) for q in leg]; u = (b - a) / np.linalg.norm(b - a)
        at_, B_ = a + u * ((at_[2] - a[2]) / u[2]), np.stack((A[:, 0], np.cross(u, A[:, 0]), u), 1)
    from worn import dressed
    if m.thrift:
        with aside(m, o):
            m.block('trim', o - Z * .04, A, (w + .06, w + .06, h * .60 + .04), STONE2, .035, .012, 'd', taper=.03)
            m.block('trim', o + Z * h * .56, A, (w - .05, w - .05, h * .44), CAP, .035, .012, 'd', taper=.03)
            wrap(m, at_, B_, post, post, 3)
        return
    with aside(m, o):
        dressed(m, 'trim', o - Z * .04, (w + .06, w + .06, h * .60 + .04), STONE2, A, r=.03, seg=.24, chips=0, taper=.03, top=False)
        dressed(m, 'trim', o + Z * h * .56, (w - .05, w - .05, h * .44), CAP, A, r=.03, seg=.18, chips=2, chip=.045, taper=.03, damp=False)
        for s in (-1, 1):
            c = o + A @ np.array((s * (post / 2 + .012), .01 * s, h - .02))
            m.block('wood', c, A, (.03, .075, .075), beam_uv, .006, .004, 'd', rgb=np.full(3, .9))
        wrap(m, at_, B_, post, post, 3)


def braces(m, top, A, along, post=.13, reach=.42):
    """Two short knees from a post to the rail it carries. top: where the post meets the rail."""
    for s in along:
        with aside(m, top + s):
            timber(m, top + A @ np.array((s * post * .3, 0, -reach)), top + A @ np.array((s * reach, 0, -.02)), post * .55)


def awning(m, E, x0, x1, z, out=1.6, drop=.55, green=False, posts=True, back=False):
    """A striped sheet from a wall to a front rail. It hangs slack between its ties, and its front falls over the rail in worn scallops."""
    from worn import sheet, tube
    L, r = x1 - x0, m.r
    bays = max(1, round(L / 1.25))
    nu, nv = (bays, 2) if m.lod else (bays * 6, 4) if m.thrift else (bays * 7, 6)
    v0 = 1 / 3 if green else 0.
    seams = [r.uniform(.75, 1.2) for _ in range(bays)]
    fall = [r.uniform(-.02, .02) for _ in range(bays * 6 + 1)]; fall += [.6 * v for v in fall[:nu]]
    G, V_ = [], []
    for j in range(nv + 1):
        t = j / nv
        row = []
        for i in range(nu + 1):
            u = i / nu * bays; b = min(int(u), bays - 1); q = u - b
            slack = 0 if m.lod else (.21 * sin(pi * t ** .8) + .04 * t) * seams[b] * sin(pi * q) ** 1.2 + .03 * sin(pi * t) * sin(3 * u + 5 * t) + .022 * abs(sin(pi * q * 3 + 2.5 * t)) * (1 - sin(pi * q)) 
            pull = 0 if m.lod or j < nv else .035 * sin(pi * q)
            row.append(E.at(x0 + L * i / nu, -out * t + pull, z - drop * t - slack - (.05 * sin(pi * t) if not m.lod else 0)))
        G.append(row); V_.append(.44 * t)
    under = .6
    uv = lambda i, j: ((x0 + L * i / nu) / 1.5, v0 + V_[j] * .66 + .003)
    sheet(m, 'cloth', G, uv, 1., under)
    k = 1 if m.lod else 2                                   # the fall over the rail
    F_ = [[p + E.A @ (0, -.03 - .03 * s * (1 + sin(1.9 * i)), 0) - Z * s * (.13 + .13 * (abs(sin(pi * i / nu * bays * 1.5)) ** .6 if not m.lod else .7) + fall[i]) for i, p in enumerate(G[-1])] for s in np.linspace(0, 1, k + 1)]
    sheet(m, 'cloth', F_, lambda i, j: ((x0 + L * i / nu) / 1.5, v0 + (.44 + .05 * j / k) * .66), .96, under)
    if not m.lod:                                           # rolled edges at the wall and down both sides
        for P in ([q[0] for q in G], [q[-1] for q in G]):
            tube(m, 'cloth', P, .016, lambda L_, q: (L_ / 1.5, v0 + .02 + q * .03), 3 if m.thrift else 4, .8)
    if back and not m.lod:                                  # and behind, where it is thrown over the high rail
        sheet(m, 'cloth', [[p + E.A @ (0, .03 + .02 * s, 0) - Z * s * (.17 + .08 * abs(sin(pi * i / nu * bays * 1.5)) ** .7) for i, p in enumerate(G[0])][::-1] for s in (0., .5, 1.)], lambda i, j: ((x0 + L * (nu - i) / nu) / 1.5, v0 + (.02 + .05 * j) * .66), .96, under)
    if not m.lod:                                           # laced to the rail between its scallops, the ends left hanging
        with aside(m, G[-1][0]):
            for b in range(bays + 1):
                p = E.at(min(max(x0 + L * b / bays, x0 + .05), x1 - .05), -out - .035, z - drop + .05)
                for s in (-.02, .025):
                    a, c = m.r.uniform(-.03, .03), m.r.uniform(.20, .36)
                    tube(m, 'wood', [p + E.A @ (s, 0, -.02), p + E.A @ (s * 1.6, -.035, -.10), p + E.A @ (s * 2 + a, -.02, -c)], .009, lambda L_, q_: (L_ / 2, WOOD['rope'][0] / 2 + q_ * (WOOD['rope'][1] - WOOD['rope'][0]) / 2), 3, 1.)
    if posts:
        for x in (x0 + .06, x1 - .06):
            q = E.at(x, -out + .05, z - drop - 2.35)
            timber(m, q, q + Z * 2.40, .13)
            m.hit(q + Z * 1.2, (.16, .16, 2.4), axes=E.A)
            if not m.lod:
                swap(m, q - Z * .3, E.A, (.38, .38, .66), STONE2, .035, .012, 'd'); socket(m, q, E.A)
                braces(m, q + Z * 2.33, E.A, (1,) if x == x0 + .06 else (-1,))
        timber(m, E.at(x0 - .12, -out + .05, z - drop - .02), E.at(x1 + .12, -out + .05, z - drop - .02), .09)


def pole(m, a, b, r, sides=6, row='beam', cap=False, rgb=(.8, .76, .7)):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = b - a
    L = np.linalg.norm(ax)
    ax /= L
    s = np.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s)
    t = np.cross(ax, s)
    v0, v1 = [v / 2 for v in WOOD[row]]
    if m.lod:
        sides = 3
    P = [(cos(i * 2 * pi / sides) * s + sin(i * 2 * pi / sides) * t) for i in range(sides + 1)]
    for i in range(sides):
        p, q = P[i], P[i + 1]
        m.poly('wood', [a + p * r, a + q * r, b + q * r, b + p * r], [(0, v0 + (v1 - v0) * i / sides), (0, v0 + (v1 - v0) * (i + 1) / sides), (L / 2, v0 + (v1 - v0) * (i + 1) / sides), (L / 2, v0 + (v1 - v0) * i / sides)], [p, q, q, p], rgb)
    if cap:
        e0, e1 = [v / 2 for v in WOOD['end']]
        for c, sg in ((b, 1), (a, -1)):
            pts = [c + P[i] * r for i in range(sides)]
            uv = [(.0625 + .0625 * cos(i * 2 * pi / sides), (e0 + e1) / 2 + .06 * sin(i * 2 * pi / sides)) for i in range(sides)]
            if sg < 0:
                pts, uv = pts[::-1], uv[::-1]
            m.poly('wood', pts, uv, ax * sg)


def beam_uv(f, x, y, w, h, k):
    a, b = [v / 2 for v in WOOD['beam']]
    if h > w:
        x, y, w, h = y, x, h, w
    return (k + x / 2, a + (b - a) * (.03 + .94 * min(1, y / max(h, .3))))


def timber_uv(f, x, y, w, h, k):
    """Grain along the member; the cut ends take a picture of their own."""
    if f not in 'ud':
        return beam_uv(f, x, y, w, h, k)
    a, b = [v / 2 for v in WOOD['end']]
    q = max(w, h) * 1.06
    return ((int(k * 8) + .5 + (x - w / 2) / q) / 8, (a + b) / 2 + (y - h / 2) / q * (b - a))


def wrap(m, c, A, w, d, n=3, pitch=.05, out=.020, sides=0):
    """Rope turned n times round a member at c, pulled tight: each turn a crest between two grooves that touch the wood. A's third column runs along the member; sides > 0 for a round one of radius w."""
    if m.lod:
        return
    v0, v1 = [v / 2 for v in WOOD['rope']]
    A = np.asarray(A, float)
    if sides:
        P = [np.array((cos(i * 2 * pi / sides), sin(i * 2 * pi / sides), 0)) * w for i in range(sides)]
    else:
        P = [np.array(q, float) for q in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0))]
    off = [q / np.abs(q).max() for q in P]
    tilt = m.r.uniform(-.08, .08)               # no two lashings lie at the same slant
    for i in range(n):
        z, u = (i - (n - 1) / 2) * pitch, m.r.random()
        rings = [[p + o * e + (0, 0, z + h + p[0] * tilt) for p, o in zip(P, off)] for e, h in ((.002, -pitch / 2), (out, 0.), (.002, pitch / 2))]
        tone = m.r.uniform(.88, 1.1)
        for k in range(len(P)):
            q = (k + 1) % len(P); L = np.linalg.norm(P[q] - P[k]); g = np.array((P[q][1] - P[k][1], P[k][0] - P[q][0], 0)) / L
            for lo, hi, va, vb, dz in ((rings[0], rings[1], v1, (v0 + v1) / 2, -.6), (rings[1], rings[2], (v0 + v1) / 2, v0, .6)):
                m.poly('wood', [c + A @ v for v in (lo[k], lo[q], hi[q], hi[k])], [(u, va), (u + L / 2, va), (u + L / 2, vb), (u, vb)], A @ ((g + (0, 0, dz)) / hypot(1, .6)), tone * (.82 if dz < 0 else 1.))
            u += L / 2


def wheel(m, c, ax, r, t=.10, spokes=8, rim=.12, reach=0., segs=16):
    """A spoked wheel about ax. With `reach` the spokes run on past the rim as handles."""
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax)
    s = np.cross(ax, (0, 0, 1)); s /= np.linalg.norm(s)
    u = np.cross(s, ax)
    at = lambda a, q: c + (s * cos(a) + u * sin(a)) * q
    n = 6 if m.lod else segs
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        e = np.array((at(a, 1.) + at(b, 1.)) / 2 - c)
        e /= np.linalg.norm(e)
        z = at(b, r) - at(a, r); L = np.linalg.norm(z); z /= L
        over = rim * .55 * np.tan(pi / n)            # each felloe runs into the next, so no joint gapes
        L += 2 * over
        m.block('wood', at(a, r) - z * over, np.stack((e, np.cross(z, e), z), 1), (rim, t, L), timber_uv, .012, .003, 'du', rgb=np.full(3, m.r.uniform(.82, 1.06)))
    for i in range(3 if m.lod else spokes):
        a = 2 * pi * (i + .5) / spokes
        pole(m, at(a, .05), at(a, r + (reach or 0)), .035, 5, cap=bool(reach))
    pole(m, c - ax * t * 1.1, c + ax * t * 1.1, .14, 10, cap=True)


def timber(m, a, b, w, d=None, chamfer=.018):
    a, b = np.asarray(a, float), np.asarray(b, float)
    z = b - a
    L = np.linalg.norm(z)
    z /= L
    x = np.cross((0, 0, 1) if abs(z[2]) < .95 else (0, 1, 0), z); x /= np.linalg.norm(x)
    m.block('wood', a, np.stack((x, np.cross(z, x), z), 1), (w, d or w, L), timber_uv, chamfer, .004, '', rgb=np.full(3, m.r.uniform(.8, 1.05)))
