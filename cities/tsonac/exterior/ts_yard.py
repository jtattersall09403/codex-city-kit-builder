"""The furniture of Tsonac's yards, stalls and quays: what the city's own masons and joiners make for themselves.

Each piece is a small model of its own, built from the city's sheets, that stands many times. Its foot is at 0 and whoever
uses it stands on its -y side. `PIECES` gives each one's maker, how it is used and which held pieces it stands in for:
docs/skyrim-asset-methods.md asks for that line. `table()` measures them the way kits/core/furnish/table.json does, so the same
`put` words and the same check place them.

One family: squat tapered feet of cut stone, heavy adzed hardwood pegged and roped, a red fret where a hand rests. Nothing here
is on thin legs, and nothing is carved with a beast's head.
"""
from math import cos, pi, sin
import numpy as np
from shapely import MultiPoint, Polygon, box, unary_union
import ts_street
from ts_build import K, Edge, axes, Z, STONE1, STONE2, CAP, tie
import lean
from lean import Mesh
from worn import dressed, sheet, tube

I = np.eye(3)
DYE = dict(sky=(.17, .45, .64), ochre=(.80, .47, .13), madder=(.60, .14, .09), leaf=(.24, .38, .18), plain=(.82, .77, .66), dusk=(.20, .19, .36))
V = lambda *p: np.array(p, float)


# ---- shared parts

def stone(m, p, s, uv=STONE1, A=I, c=.03, j=.012, hide='d', taper=0., rgb=None):
    m.block('trim', np.asarray(p, float), A, s, uv, c, j, hide, taper, rgb)


def cut(m, p, s, uv=STONE1, A=I, **k):
    """A stone somebody stands beside: edges rolled and knocked, faces waved by the chisel."""
    dressed(m, 'trim', p, s, uv, A, **k)


def foot(m, x, y, h, w=.34, d=.46):
    """A trestle's stone foot: a splayed base, a waist, and a head that spreads again under the boards."""
    cut(m, (x, y, 0), (w + .12, d + .14, .15), STONE2, r=.035, seg=.24, chips=3, chip=.06, taper=.02, top=False)
    cut(m, (x, y, .13), (w, d, h - .24), STONE1, r=.02, seg=.24, chips=0, taper=.03, belly=-.025, top=False, damp=False)
    cut(m, (x, y, h - .13), (w + .06, d + .08, .13), CAP, r=.03, seg=.24, chips=3, chip=.05, damp=False)


def pegs(m, at, r=.017):
    """Heads of the hardwood pins that hold a joint."""
    for q in at:
        K.pole(m, np.asarray(q, float) - Z * .01, np.asarray(q, float) + Z * .012, r, 5, 'beam', True, (.52, .44, .36))


def wood(m, a, b, w, d=None, c=.016, tone=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    z = b - a; L = np.linalg.norm(z); z /= L
    x = np.cross((0, 0, 1) if abs(z[2]) < .95 else (0, 1, 0), z); x /= np.linalg.norm(x)
    t = np.array((1.0, .95, .86)) * (tone or m.r.uniform(.72, 1.0))
    m.block('wood', a, np.stack((x, np.cross(z, x), z), 1), (w, d or w, L), K.timber_uv, c, .004, '', rgb=t)


def planks(m, x0, x1, y0, y1, z, t, n, along='x', gap=.010, tone=None, pins=()):
    """A top of n heavy boards of uneven width, their ends not quite level, a little bowed, pinned where they cross what bears them."""
    lo, hi = (y0, y1) if along == 'x' else (x0, x1)
    w = np.array([m.r.uniform(.8, 1.2) for _ in range(n)]); e = lo + np.concatenate(([0], np.cumsum(w / w.sum()))) * (hi - lo)
    for a_, b_ in zip(e, e[1:]):
        q, b = (a_ + b_) / 2, b_ - a_ - gap
        e0, e1, up = m.r.uniform(-.035, .02), m.r.uniform(-.02, .035), m.r.uniform(-.004, .006)
        P = [V(x0 + e0, q, z), V(x1 + e1, q, z)] if along == 'x' else [V(q, y0 + e0, z), V(q, y1 + e1, z)]
        wood(m, P[0] + Z * (t / 2 + up), P[1] + Z * (t / 2 + up), b, t, min(.022, t * .3), tone)
        for x in pins:
            for s in (-.28, .28):
                pegs(m, [V(x, q + b * s, z + t + up) if along == 'x' else V(q + b * s, x, z + t + up)])


def rope(m, c, A, w, d, n=3, sides=0, r=.017):
    """Rope turned n times round a member at c, each turn standing round: A's third column runs along the member; sides > 0 for a round one of radius w."""
    A, c = np.asarray(A, float), np.asarray(c, float)
    if sides:
        P = [(w * cos(a), w * sin(a), cos(a), sin(a)) for a in np.linspace(0, 2 * pi, (6 if m.thrift else max(8, sides)) + 1)]
    else:
        x, y, k, q = w / 2, d / 2, .012, .38
        P = [(-x + k, -y, -q, -.92), (x - k, -y, q, -.92), (x, -y + k, .92, -q), (x, y - k, .92, q), (x - k, y, q, .92), (-x + k, y, -q, .92), (-x, y - k, -.92, q), (-x, -y + k, -.92, -q)]
        P = [(sx * x, sy * y, sx * .7, sy * .7) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] if m.thrift else P
        P.append(P[0])
    v0, v1 = [q / 2 for q in K.WOOD['rope']]
    L = np.concatenate(([0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])]))) / 2
    rows = []
    for i in range(2 * n + 1):                          # two lines a turn, groove and crest: the strands are the sheet's
        top = i % 2
        h, z, t = (r * (.25 if top == 0 else 1.75), (i / 2 - n / 2) * 2 * r, 0.)
        slip = m.r.uniform(-.15, .15) * r if top else 0
        rows.append(([c + A @ V(x + a * h, y + b * h, z + slip) for x, y, a, b in P], [A @ (V(a, b, t) / np.linalg.norm((a, b, t))) for _, _, a, b in P], (.5, 1.06)[top], (v0 + .08 * (v1 - v0), v0 + .55 * (v1 - v0))[top], (i // 2) * .19))
    for (a, na, ca, va, ua), (b, nb, cb, vb, ub) in zip(rows, rows[1:]):
        vb = vb if vb > va else v0 + .95 * (v1 - v0)     # down the far side of the round the strand runs on, never back
        for q in range(len(P) - 1):
            p_, n_ = np.array([a[q], a[q + 1], b[q + 1], b[q]]), np.array([na[q], na[q + 1], nb[q + 1], nb[q]])
            t_, c_ = np.array([(ua + L[q], va), (ua + L[q + 1], va), (ua + L[q + 1], vb), (ua + L[q], vb)]), np.array([[ca] * 3, [ca] * 3, [cb] * 3, [cb] * 3])
            if np.cross(p_[1] - p_[0], p_[2] - p_[0]) @ n_.sum(0) < 0:
                p_, n_, t_, c_ = p_[::-1], n_[::-1], t_[::-1], c_[::-1]
            m.poly('wood', p_, t_, n_, c_)


ALONG_X = np.stack((V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)), 1)      # a frame whose third column runs along x
ALONG_Y = np.stack((V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)), 1)


def fret(m, x0, x1, y, z, h=.10):
    K.band(m, Edge((x0, y), (x1, y)), 0, x1 - x0, z, h, 'fret', .012, ends=True, bottom=False, u0=0.)


PLAIN, BORDER = .25, (.9315, .9965)          # the cloth sheet: how much of it is plain linen from .672 down, and where its woven border lies


def tex(dye='plain', stripe=None, r=0.):
    """(places on the cloth sheet for metres along and down, colour): plain linen under a dye, or one of the two stripes."""
    v0 = .672 if stripe is None else stripe / 3 + .004
    return (lambda a, b: (r + a / 1.5, v0 + (PLAIN - abs(max(0., b) / 1.5 % (2 * PLAIN) - PLAIN) if stripe is None else min(.32, max(0., b) / 1.5 % .64 if b / 1.5 <= .32 else .32 - abs((b / 1.5) % .64 - .32))))), np.array(DYE[dye] if stripe is None else (1, 1, 1.))


def cloth(m, P, dye='plain', stripe=None, under=.62):
    """A sheet of cloth from a grid of points (rows from head to hem), lit smooth and seen from both sides. stripe: 0 red, 1 green."""
    G = np.asarray(P, float)
    f, t = tex(dye, stripe, m.r.random())
    U = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0)))); D = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))))
    sheet(m, 'cloth', G, lambda i, j: f(U[i], D[j]), t * m.r.uniform(.92, 1.05), under)


def hung(m, x0, x1, y, z, drop, dye='plain', stripe=None, folds=3, back=.35, r=.05, fringe=True):
    """A length thrown over a rail: gathered into folds that deepen as they fall, its foot uneven, its last threads loose."""
    nu, nv = (3 * folds, 2) if m.thrift else (3 * folds + 1, 4)
    r_, w = m.r, x1 - x0
    ph, lean_, slope = r_.uniform(0, 6), r_.uniform(-.03, .03), r_.uniform(-.05, .05)
    deep = [r_.uniform(.6, 1.25) for _ in range(nu + 1)]
    lines = [(-r - .004, -drop * (1 - i / nv) ** 1.15) for i in range(nv)] + ([(-r, .0), (0., r * 1.05), (r, 0.)] if m.thrift else [(-r, .0), (-r * .5, r * .86), (r * .5, r * .86), (r, 0.)]) + [(r + .004, -drop * back)]
    G = []
    for a, b in lines:
        t = max(0., -b) / drop
        row = []
        for i in range(nu + 1):
            u = i / nu
            fold = -(1 + sin(2 * pi * folds * u + ph)) * deep[i] * (.006 + .085 * t ** .6) * (1 if a < 0 else -1) * (abs(a) >= r)
            x = x0 + w * (.5 + (u - .5) * (1 - .16 * t)) + lean_ * t + .012 * cos(2 * pi * folds * u + ph) * t
            row.append(V(x, y + a - .03 * t * (1 if a < 0 else -1) + fold, z + b + (slope * (u - .5) + .012 * sin(9 * u + ph)) * t))
        G.append(row)
    cloth(m, G[::-1], dye, stripe)
    if fringe:
        f, t = tex(dye, stripe, .3); foot_ = np.array(G[0]); t = t * .9
        for i in range(nu):
            for q in (.25, .75):
                a = foot_[i] + (foot_[i + 1] - foot_[i]) * q; e = (foot_[i + 1] - foot_[i]) * .22
                tip = a - Z * r_.uniform(.05, .085) + V(r_.uniform(-.012, .012), r_.uniform(-.01, .01), 0)
                P, T = np.array([a - e, tip, a + e]), [f(0, 0), f(.01, .06), f(.02, 0)]
                n = V(0, -1, 0); m.poly('cloth', P, T, n, t); m.poly('cloth', P[::-1], T[::-1], -n, t * .6)


def out_(m, p, uv, n, rgb, mat='wood'):
    """A face turned to look the way its normals do."""
    p, n = np.asarray(p, float), np.asarray(n, float)
    if np.cross(p[1] - p[0], p[2] - p[0]) @ (n if n.ndim == 1 else n.sum(0)) < 0:
        p, uv, n = p[::-1], uv[::-1], n if n.ndim == 1 else n[::-1]
    m.poly(mat, p, uv, n, rgb)


def rough(m, p, s, yaw=0., uv=STONE2, rgb=None):
    """A lump as it split: no two faces square."""
    A = axes(yaw) @ np.array(((1, 0, 0), (0, cos(t := m.r.uniform(-.12, .12)), -sin(t)), (0, sin(t), cos(t))))
    dressed(m, 'trim', p, s, uv, A, r=.03, seg=.17, rough=.035, chips=4, chip=.10, taper=m.r.uniform(.02, .06), rgb=rgb, damp=False, soft=.15)


CHALK = np.array((1.12, 1.08, .98))          # stone fresh off the chisel


# ---- the pieces

def banker(m, k=0):
    """A mason's bench with the work on it, half cut."""
    for x in (-.52, .52):
        foot(m, x, 0, .56, .36, .62)
    wood(m, (-.42, 0, .24), (.42, 0, .24), .13, .12)
    planks(m, -.86, .86, -.42, .42, .56, .13, 3, pins=(-.52, .52))
    m.hit((0, 0, .35), (1.72, .84, .69))
    if k == 0:                                  # a block with its sign roughed out, still a stump at the back
        o = V(.18, .06, .69); A = axes(-.09)
        cut(m, o, (.74, .46, .50), STONE2, A, r=.022, rough=.007, chips=4, chip=.07, rgb=CHALK, damp=False)
        K.sign_quad(m, 9, o + Z * .05, A, .42, .42, -.242, (1.1, 1.05, .95))
        rough(m, o + A @ V(.04, .07, .47), (.58, .30, .15), -.05, rgb=CHALK * .95)
        m.hit(o + Z * .28, (.74, .46, .58), axes=A)
    elif k == 1:                                # a length of cap being run along a line
        o = V(-.04, .08, .69); A = axes(.05)
        cut(m, o, (1.32, .42, .20), CAP, A, r=.02, chips=4, rgb=CHALK, damp=False)
        cut(m, o + A @ V(.33, 0, .19), (.66, .36, .16), CAP, A, r=.02, chips=3, rgb=CHALK, damp=False)
        rough(m, o + A @ V(-.34, .02, .18), (.60, .34, .13), .05, rgb=CHALK * .92)
        m.hit(o + Z * .18, (1.32, .42, .36), axes=A)
    for i in range(9):                          # chips where they fell
        a, w = m.r.uniform(-1, 1), m.r.uniform(.04, .13)
        m.block('trim', (a * .95, -.50 - m.r.random() * .26, -.01), axes(m.r.uniform(0, 3)), (w, w * .8, w * .45), STONE2, .012, .012, 'd', .012, CHALK)


def blocks(m, k=0):
    """Squared blocks set down off the ground on two bearers."""
    for x in (-.45, .45):
        wood(m, (x, -.55, .06), (x, .55, .06), .13, .12)
    r = m.r
    lay = [[(-.41, .72), (.38, .80)], [(-.08, .92)]] if k == 0 else [[(-.02, 1.28)]]
    z = .12
    for i, row in enumerate(lay):
        for x, w in row:
            A = axes(r.uniform(-.05, .05)); d, h = r.uniform(.72, .84), (.50, .44)[i]
            cut(m, (x, r.uniform(-.04, .04), z), (w, d, h), (STONE1, STONE2)[r.random() < .5], A, r=.035, seg=.15, rough=.012, chips=7, chip=.10, rgb=np.array((1.04, 1., .93)) * r.uniform(.85, 1.05), damp=i == 0, soft=.4)
            m.hit((x, 0, z + h / 2), (w, d, h), axes=A)
        z += .50


def offcuts(m, k=0):
    """Waste stone thrown in a heap against something, biggest underneath, falling away to the front."""
    r = m.r
    for i, (x, y, z, w) in enumerate(((-.5, .16, 0, .5), (.1, .2, 0, .56), (.62, .12, 0, .42), (-.2, -.22, 0, .40), (.36, -.24, 0, .36), (-.72, -.18, 0, .28), (-.16, .16, .30, .40), (.34, .18, .32, .34), (.06, -.44, 0, .22), (.78, -.22, 0, .22), (-.46, -.46, 0, .18))):
        rough(m, (x, y, z - .03), (w, w * r.uniform(.7, .95), w * r.uniform(.6, .8)), r.uniform(0, 3), rgb=CHALK * r.uniform(.72, 1.))
    m.hit((.03, .10, .22), (1.5, .66, .46))


def slabs(m, k=0):
    """Finished slabs stood on edge in a hardwood rack, waiting for their wall."""
    for x in (-.78, .78):
        wood(m, (x, -.48, .07), (x, .48, .07), .14)
        wood(m, (x, -.03, .10), (x, .13, 1.52), .12)
        wood(m, (x, .42, .12), (x, .10, 1.05), .09)
        tie(m, V(x, .10, 1.02), .16, .14, I, 4, .012)
    wood(m, (-.90, .11, 1.38), (.90, .11, 1.38), .11)
    wood(m, (-.90, -.40, .16), (.90, -.40, .16), .10, .06)
    a = -.17
    L = np.array(((1, 0, 0), (0, cos(a), -sin(a)), (0, sin(a), cos(a))))
    x = -.60
    for i, (n, w, h, y) in enumerate((('slabB', .62, 1.16, -.16), ('pierA', .46, 1.30, -.13), ('disc', .68, .78, -.20))):
        o = V(x + w / 2 - .06, y, .14)
        cut(m, o, (w, .13, h), STONE1, L, r=.026, seg=.10, rough=.004, chips=8, chip=.055, rgb=CHALK * .95, damp=False)
        K.carve_quad(m, n, o + L @ V(0, 0, .055), L, w - .11, h - .12, -.0735, (1.05, 1.02, .95))
        x += w + .02
    m.hit((0, .0, .7), (1.7, .42, 1.4))


def timbers(m, k=0):
    """Squared hardwood stacked to dry, stickered so the air goes through."""
    L = 2.7
    for x in (-.85, .85):
        stone(m, (x, 0, 0), (.30, 1.02, .16), STONE2, c=.025, j=.01)
    z = .16
    for i, n in enumerate((4, 4, 2)):
        for j in range(n):
            y = -.36 + .24 * j if n == 4 else -.12 + .25 * j
            e = m.r.uniform(-.16, .16)
            wood(m, (-L / 2 + e, y, z + .105), (L / 2 + e + m.r.uniform(-.1, .1), y, z + .105), .215, .205, .014)
        z += .21
        if i < 2:
            for x in (-.8, .8):
                wood(m, (x, -.5, z + .02), (x, .5, z + .02), .06, .04, .006)
            z += .04
    rope(m, (.55, 0, .16 + .22), ALONG_X, 1.02, .47, 3)
    m.hit((0, 0, .32), (L, .98, .5)); m.hit((0, 0, .68), (L, .5, .22))


def sledge(m, k=0):
    """What stone is moved on: two runners with upturned noses, dragged by rope over wet reed. k 1: loaded."""
    for x in (-.40, .40):
        wood(m, (x, -.62, .09), (x, .95, .09), .15, .18, .02)
        wood(m, (x, -.56, .08), (x, -.98, .34), .145, .16, .02)
    wood(m, (-.56, -.86, .32), (.56, -.86, .32), .11)
    for y in (-.42, .22, .80):
        wood(m, (-.52, y, .235), (.52, y, .235), .15, .11)
    for x in (-.40, .40):
        rope(m, (x, .22, .17), ALONG_Y, .24, .16, 3)
        rope(m, (x, -.86, .30), ALONG_X, .16, .16, 3)
    if k:
        A = axes(.05)
        cut(m, (0, .18, .29), (.86, 1.02, .60), STONE1, A, r=.04, seg=.15, rough=.012, chips=7, chip=.10, rgb=CHALK * .92, damp=False, soft=.4)
        rope(m, (0, .42, .59), ALONG_Y, .61, .87, 2, r=.02); rope(m, (0, -.10, .59), ALONG_Y, .61, .87, 2, r=.02)
        m.hit((0, .18, .6), (.86, 1.02, .62))
    m.hit((0, .02, .15), (.95, 1.9, .29))


def cart(m, k=0):
    """A two-wheeled hand cart, drawn from its -y end and propped level on a leg."""
    z = .60
    planks(m, -.44, .44, -.62, .78, z, .05, 4, 'y')
    for x in (-.47, .47):
        wood(m, (x, -1.42, z + .01), (x, .84, z + .01), .085, .10)
        wood(m, (x, -.60, z + .33), (x, .80, z + .33), .06, .08)
        for y in (-.56, .10, .76):
            wood(m, (x, y, z + .03), (x, y, z + .38), .06)
        rope(m, (x, -1.30, z + .01), ALONG_Y, .11, .10, 4)
    for q in (.17, .29):
        wood(m, (-.45, .80, z + q), (.45, .80, z + q), .10, .03, .006)
    wood(m, (-.42, -1.02, z), (.42, -1.02, z), .06)
    wood(m, (0, -1.00, z), (0, -.90, 0), .07)
    wood(m, (-.62, .14, .50), (.62, .14, .50), .11)
    for s in (-1, 1):
        K.wheel(m, V(s * .63, .14, .50), (1, 0, 0), .43, .075, 6, .11, segs=12)
    m.hit((0, .08, .75), (1.0, 1.46, .5)); m.hit((0, .14, .4), (1.36, .9, .8)); m.hit((0, -1.0, .6), (.95, .75, .12))


def runner(m, h, dye):
    """A length of hand-loomed cloth laid up three steps: it rolls over each edge, hangs slack off it and never quite reaches the corner, with a woven border down both sides and its last threads loose at the front."""
    r, w = m.r, .205; ph, skew = r.uniform(0, 6), r.uniform(-.012, .012)
    P = [(-.452, h - .235, 1.), (-.462, h - .15, .8), (-.452, h - .055, .5)]                                   # (y, z, how loose it is there), front hem first
    for i in range(3):
        y, z = -.43 + .28 * i, h * (i + 1)
        P += [(y - .008, z - .010, .15), (y + .016, z + .007, .05), (y + .13, z + .005, .12)]
        if i < 2:
            P += [(y + .215, z + .012, .5), (y + .252, z + .055, .75), (y + .256, z + .15, .7), (y + .262, z + .225, .4)]
    P += [(.405, h * 3 + .006, .05), (.436, h * 3 - .012, .2), (.446, h * 3 - .13, .8)]
    u = np.array((-1, -.76, -.5, -.25, 0, .25, .5, .76, 1.)); Y = np.array(P); T_ = np.gradient(Y[:, :2], axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; out = np.column_stack((-T_[:, 1], T_[:, 0]))
    G, C = [], []; d = np.array(DYE[dye]); d = d * .74 + np.array((.80, .74, .60)) * .26                        # an old dye, washed pale
    for j, (y, z, slack) in enumerate(P):
        f = np.array([.5 + .5 * sin(5.2 * a + ph + .22 * j) for a in u]) ** 1.5 * .050 * slack + .003 * np.sin(9 * u + j) * (slack > .1)
        ends = .010 * sin(1.7 * j + ph) if slack > .3 else .004 * sin(1.7 * j)
        droop = np.where(j == 0, .016 * np.sin(3.1 * u + ph) - .010 * np.abs(u), 0)
        G.append([V(a * w * (1 - .05 * slack) + ends + skew * j / 6, y + o[0] * q, z + o[1] * q + e) for a, q, e, o in zip(u, f, droop, [out[j]] * 9)])
        fade = 1 + .10 * sin(.9 * j + 2 * ph) + (.13 if slack < .1 else 0); C.append([d * fade * (1 + .09 * sin(3 * a + .7 * j + ph)) * (.66 + .34 * min(1, q / .024 + (slack < .3))) for a, q in zip(u, f)])
    G, C = np.array(G)[::-1], np.array(C)[::-1]; L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(G[:, 4], axis=0), axis=1)))); q0 = r.random(); s_ = 1.
    main = lambda i, j: (q0 + L[j] / s_, .674 + (u[i + 1] + .76) * w / s_ * .78)
    pale = np.array((.93, .86, .74)); n = len(G)
    for a, b, rows, under in ((0, n, None, 0), (n - 5, n, None, 1)):
        g, c = G[a:b], C[a:b]; edge = c / d * pale
        for part, col, t in ((slice(1, 8), c, lambda i, j: main(i, j + a)), (slice(0, 2), edge, lambda i, j: (q0 + L[j + a] / s_, BORDER[i])), (slice(7, 9), edge, lambda i, j: (q0 + L[j + a] / s_, BORDER[1 - i]))):
            lay(m, g[:, part], t, col[:, part], bool(under))
    hem = G[-1]                                         # the warp ends, left loose
    for i in range(8):
        for t in (.25, .75):
            p = hem[i] * (1 - t) + hem[i + 1] * t; a = r.uniform(-.008, .008); l = r.uniform(.035, .055)
            q = np.array([p + V(-.011, 0, .004), p + V(.011, 0, .004), p + V(a + .003, -.004, -l), p + V(a - .003, -.004, -l)])[[3, 2, 1, 0]]; x = [(q0 + v[0], .70 + v[2] - p[2] + .06) for v in q]
            m.poly('cloth', q, x, V(0, -1, 0), pale * .95); m.poly('cloth', q[::-1], x[::-1], V(0, 1, 0), pale * .6)


def lay(m, G, t, C, back=False):
    """One face of a cloth from a grid of points, rows from head to hem, lit smooth. back: the side that lies down."""
    N = np.cross(np.gradient(G, axis=1), -np.gradient(G, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; s = -1 if back else 1
    for j in range(G.shape[0] - 1):
        for i in range(G.shape[1] - 1):
            q = [(j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i)]
            for o in ((0, 1, 2), (0, 2, 3)):
                v = [q[x] for x in (o[::-1] if back else o)]
                m.poly('cloth', np.array([G[a] for a in v]) - (.004 * np.array([N[a] for a in v]) if back else 0), np.array([t(b, a) for a, b in v]), np.array([N[a] for a in v]) * s, np.array([C[a] for a in v]) * (.6 if back else 1))


def steps(m, k=0):
    """Three stepped shelves for a stall's goods, a runner of dyed cloth down the middle: the Xanmeer in little."""
    h = .27
    for i in range(3):
        y0 = -.42 + .28 * i
        wood(m, (-.64 + .02 * i, y0 + .14, h * (i + 1) - .025), (.64 - .02 * i, y0 + .14, h * (i + 1) - .025), .30, .05, .012)
        x = .56
        m.block('wood', V(0, y0 + .03, 0), I, (2 * x, .04, h * (i + 1) - .05), K.beam_uv, .006, .002, 'du', rgb=(.8, .74, .66))
        fret(m, -x + .02, x - .02, y0 + .008, h * (i + 1) - .155, .09)
    for s in (-1, 1):                                   # each side is upright boards, no two of a width or a colour, held by a batten
        w_ = np.array([m.r.uniform(.8, 1.25) for _ in range(6)]); e = -.37 + np.concatenate(([0], np.cumsum(w_ / w_.sum()))) * .78
        for a, b in zip(e, e[1:]):
            top_ = h * (1 + sum((a + b) / 2 > y for y in (-.12, .16))) - .05; t = m.r.uniform(.66, 1.08)
            m.block('wood', V(s * (.535 + m.r.uniform(-.004, .004)), (a + b) / 2, 0), I, (.04, b - a - .006, top_), K.timber_uv, .007, .003, 'dur' if s < 0 else 'dul', rgb=np.array((1., .93, .83)) * t)
        m.block('wood', V(s * .567, .02, .05), I, (.026, .74, .055), K.beam_uv, .006, .002, 'dl' if s > 0 else 'dr', rgb=(.62, .56, .48))
    for i in range(3):                                  # pinned at both ends, and a worn pale line where goods are slid on and off
        y0, x = -.42 + .28 * i, .535
        pegs(m, [V(s_ * x, y0 + t, h * (i + 1) + .001) for s_ in (-1, 1) for t in (.06, .22)], .014)
        for s_ in (-1, 1):
            m.block('wood', V(s_ * (x - .11), y0 + .05, h * (i + 1) - .085), I, (.16, .05, .035), K.beam_uv, .008, .002, 'bu', rgb=(.60, .55, .48))      # a cleat under the tread
    runner(m, h, ('sky', 'ochre')[k])
    m.hit((0, .0, .14), (1.28, .86, .27)); m.hit((0, .14, .40), (1.2, .56, .27)); m.hit((0, .28, .67), (1.1, .28, .27))


def table(m, k=0):
    """A trestle: hardwood legs let into stone shoes, a rail wedged through them, boards pinned across the top."""
    for x in (-.60, .60):
        for y in (-.24, .24):
            cut(m, (x * 1.06, y * 1.12, 0), (.24, .24, .19), STONE2, r=.03, chips=3, chip=.06, taper=.02)
            wood(m, (x * 1.05, y * 1.10, .15), (x * .94, y * .92, .68), .12, .12, .02)
        wood(m, (x * .94, -.35, .69), (x * .94, .35, .69), .13, .10, .02)
        wood(m, (x, -.24, .33), (x, .24, .33), .08, .10, .014)
    wood(m, (-.74, 0, .33), (.74, 0, .33), .09, .11, .016)
    for x in (-.67, .67):                       # the wedge that keeps the rail
        wood(m, (x, 0, .24), (x, 0, .44), .035, .06, .006, .62)
    planks(m, -.88, .88, -.36, .36, .74, .07, 4, pins=(-.56, .56))
    m.hit((0, 0, .40), (1.76, .72, .81))


def lowtable(m, k=0):
    """A low square table of stone to sit round: a worn slab on four stub feet, a painted fret let in round its edge."""
    for x in (-.30, .30):
        for y in (-.30, .30):
            cut(m, (x, y, 0), (.22, .22, .38), STONE2, r=.035, chips=3, chip=.05, taper=.012, belly=.012, top=False)
    cut(m, (0, 0, .36), (.94, .94, .14), CAP, r=.035, seg=.10, chips=9, chip=.055, rough=.0015, damp=False)
    a, b = K.TRIM.rows['fret']
    q, w = .335, .08
    for i in range(4):
        A = axes(i * pi / 2)
        P = [A @ V(*c, .5035) for c in ((-q, -q), (q, -q), (q - w, -q + w), (-q + w, -q + w))]
        m.poly('trim', P, [(0, b), (2 * q / 4, b), ((2 * q - w) / 4, a), (w / 4, a)], (0, 0, 1))
    m.hit((0, 0, .25), (.92, .92, .5))


def seat(m, k=0):
    """A stone seat, its top worn hollow by those who came before, a folded reed-cloth mat tied over it."""
    for x in (-.17, .17):
        cut(m, (x, 0, 0), (.17, .42, .30), STONE1, r=.03, chips=3, chip=.05, taper=-.012, belly=-.018, top=False)
    cut(m, (0, 0, .10), (.24, .16, .12), STONE2, r=.02, chips=0, top=False)
    cut(m, (0, 0, .29), (.58, .50, .12), CAP, r=.035, seg=.09, chips=8, chip=.06, rough=.004, dish=.022, damp=False)
    fret(m, -.19, .19, -.249, .312, .07)
    r = m.r                                     # the mat: three folds, each a little askew
    for i in range(3):
        A, z, w, d = axes(r.uniform(-.06, .06)), .392 + .021 * i, .40 - .008 * i, .33 - .01 * i
        G = [[A @ V(x, y, 0) + Z * (z + h) for x in np.linspace(-w / 2, w / 2, 5)] for y, h in ((d / 2, 0), (d / 2 + .010, .012), (d / 2, .024), (d / 5, .021), (-d / 5, .021), (-d / 2, .024), (-d / 2 - .010, .012), (-d / 2, 0))]
        cloth(m, G, ('sky', 'madder', 'ochre')[k])
        for s in (-1, 1):                       # the open side of the fold
            P = [A @ V(s * w / 2, y, 0) + Z * (z + h) for y, h in ((-d / 2, 0), (d / 2, 0), (d / 2, .024), (-d / 2, .024))]
            out_(m, P, [(.1, .70), (.3, .70), (.3, .712), (.1, .712)], axes(0)[:, 0] * s, np.array(DYE[('sky', 'madder', 'ochre')[k]]) * .72, 'cloth')
    cord = lambda P: tube(m, 'wood', P, .008, lambda L, q: (L / 2, K.WOOD['rope'][0] / 2 + q * (K.WOOD['rope'][1] - K.WOOD['rope'][0]) / 2), 4, 1.)
    cord([V(-.06, -.18, .385), V(-.06, -.172, .46), V(-.06, 0, .463), V(-.06, .172, .46), V(-.06, .18, .385)])
    cord([V(-.215, .02, .385), V(-.205, .02, .46), V(-.06, .02, .467), V(.205, .02, .46), V(.215, .02, .385)])
    m.hit((0, 0, .225), (.56, .48, .45))


def clothrack(m, k=0):
    """Lengths of dyed cloth over two rails, for sale or to dry."""
    for x in (-.98, .98):
        cut(m, (x, 0, 0), (.32, .46, .24), STONE2, r=.035, chips=4, chip=.07, taper=.03)
        wood(m, (x, 0, .20), (x, 0, 2.02), .115, None, .022)
        wood(m, (x, -.33, 1.42), (x, .08, 1.42), .085, None, .016)
        wood(m, (x, -.24, .22), (x, -.03, .72), .08, None, .014)
        rope(m, (x, 0, 1.42), I, .12, .12, 3)
    for y, z in ((0, 1.90), (-.27, 1.47)):
        K.pole(m, (-1.16, y, z), (1.16, y, z), .035, 7, 'beam', True)
    for x in (-.98, .98):
        rope(m, (x, 0, 1.88), I, .12, .12, 3)
        rope(m, (x, -.27, 1.45), ALONG_Y, .09, .09, 2)
    a, b = ((('sky', None), ('plain', None), ('ochre', None)), (('madder', None), ('dusk', None))) if k == 0 else (((None, 1), ('plain', None), ('sky', None)), (('plain', None), (None, 0)))
    x = -.88
    for (d, s), w, dr in zip(a, (.50, .46, .60), (1.35, 1.02, 1.46)):
        hung(m, x, x + w, 0, 1.90, dr, d or 'plain', s, folds=3 if w > .48 else 2); x += w + .08
    x = -.72
    for (d, s), w, dr in zip(b, (.60, .44), (1.06, .74)):
        hung(m, x, x + w, -.27, 1.47, dr, d or 'plain', s, back=.5, folds=3 if w > .5 else 2); x += w + .30
    for x in (-.98, .98):
        m.hit((x, 0, 1.), (.3, .4, 2.))
    m.hit((0, -.1, 1.2), (1.9, .34, 1.5))


def cookstone(m, k=0):
    """A cook's hearth for a stall: a stone bench open at the front, its bed for a low fire, two pot holes in the slab over it."""
    cut(m, (0, 0, 0), (1.66, .90, .15), STONE2, r=.035, seg=.14, chips=8, chip=.08)
    for x in (-.62, .62):
        cut(m, (x, 0, .13), (.30, .78, .54), STONE1, r=.02, seg=.14, chips=0, top=False, damp=False, belly=.008)
    stone(m, (0, .30, .14), (.98, .18, .55), STONE1, hide='dulr', c=.02, rgb=(.42, .36, .32))
    m.poly('soil', [V(-.47, -.38, .166), V(.47, -.38, .166), V(.47, .21, .166), V(-.47, .21, .166)], [(0, 0), (.3, 0), (.3, .2), (0, .2)], (0, 0, 1), (.42, .28, .20))
    top = .66                                   # the slab in pieces about two open holes
    for x0, x1, y0, y1 in ((-.84, .84, .22, .45), (-.84, .84, -.45, -.24), (-.84, -.43, -.24, .22), (-.07, .07, -.24, .22), (.43, .84, -.24, .22)):
        cut(m, ((x0 + x1) / 2, (y0 + y1) / 2, top), (x1 - x0, y1 - y0, .13), CAP, r=.022, seg=.14, chips=3, chip=.045, rough=.002, rgb=(.86, .80, .74), damp=False)
    fret(m, -.735, -.515, -.396, .30, .14); fret(m, .515, .735, -.396, .30, .14)
    m.hit((0, 0, .07), (1.62, .86, .14)); m.hit((0, 0, .72), (1.68, .90, .13)); m.hit((0, .25, .4), (1.54, .3, .52))
    for x in (-.62, .62):
        m.hit((x, 0, .4), (.3, .78, .52))


def washstone(m, k=0):
    """A sloped trough of stone with a ribbed bed to scrub cloth on, a wet length left over its lip."""
    for x in (-.26, .26):
        cut(m, (x, .30, 0), (.24, .26, .42), STONE2, r=.03, chips=2, chip=.05, top=False)
        cut(m, (x, -.30, 0), (.24, .22, .17), STONE2, r=.03, chips=2, chip=.05, top=False)
    a = .30
    A = np.array(((1, 0, 0), (0, cos(a), -sin(a)), (0, sin(a), cos(a))))
    o = V(0, -.02, .24)
    cut(m, o, (.92, .98, .20), STONE1, A, r=.035, chips=9, chip=.07, hollow=(.085, .07), rgb=(1.05, 1.03, .97))
    nx = 4
    for i in range(6):                                  # six round ribs, each a hand's breadth, worn lowest in the middle where the cloth is dragged
        y = -.285 + .098 * i; lo, hi = .118, .158
        prof = [(y - .049, lo), (y - .030, lo + .026), (y - .008, hi), (y + .014, hi - .003), (y + .034, lo + .022), (y + .049, lo)]
        X = np.linspace(-.365, .365, nx + 1); dip = [.012 * cos(x / .365 * pi / 2) for x in X]; wav = [m.r.uniform(-.006, .006) for _ in X]; f0 = m.r.uniform(0, 1.5)
        N_ = [(-.8, .6), (-.6, .8), (-.1, 1.), (.35, .94), (.7, .72), (.8, .6)]
        for a in range(nx):
            for q in range(5):
                (p0, z0), (p1, z1) = prof[q], prof[q + 1]
                at = lambda b, p_, z_: o + A @ V(X[b], p_ + wav[b], z_ - dip[b] * (z_ - lo) / (hi - lo))
                sh = [np.array((1.22, 1.20, 1.10)) * (.52 + .48 * (z_ - lo) / (hi - lo)) for z_ in (z0, z1)]
                m.poly('trim', [at(a, p0, z0), at(a + 1, p0, z0), at(a + 1, p1, z1), at(a, p1, z1)], [STONE2('f', X[b] + f0, p_ + .5, 1.2, .9, 1.2) for b, p_ in ((a, p0), (a + 1, p0), (a + 1, p1), (a, p1))],
                       [A @ V(0, *N_[q])] * 2 + [A @ V(0, *N_[q + 1])] * 2, np.array([sh[0], sh[0], sh[1], sh[1]]))
    rows = ((.56, .02), (.50, .19), (.40, .222), (.25, .17), (.05, .166), (-.12, .168))
    G = [[o + A @ V(-.02 + .30 * u + .02 * sin(j * 2.2 + u * 5), y, z + .010 + .012 * sin(9 * u + j)) for u in np.linspace(0, 1, 7)] for j, (y, z) in enumerate(rows)]
    G.insert(0, [q + V(0, .02, -.20 - .03 * sin(i)) for i, q in enumerate(G[0])])
    cloth(m, G, 'sky')
    m.hit((0, 0, .26), (.94, .84, .5))


def reeds(m, k=0):
    """Cut reed bound in sheaves and stood head to head to dry."""
    v0, v1 = [q / 2 for q in K.WOOD['weave']]
    n = 6
    for i in range(n):
        a = 2 * pi * i / n + .2
        p, t = V(.42 * cos(a), .34 * sin(a), 0), V(.09 * cos(a), .07 * sin(a), 1.62 + m.r.uniform(-.1, .1))
        d = t - p; L = np.linalg.norm(d); d /= L
        s = np.cross(d, Z); s /= np.linalg.norm(s); u = np.cross(s, d)
        rings = [(0, .165), (.14, .115), (.33, .13), (.46, .100), (.60, .128), (.96, .175)]        # drawn in where the two ties are
        N, bow, fat = 7, m.r.uniform(-.05, .05), [m.r.uniform(.88, 1.10) for _ in range(7)]
        at = lambda h, e, q, r: p + d * L * h + s * bow * 4 * h * (1 - h) + e * r * fat[q % 7]
        c = np.array((1.0, .97, .84)) * m.r.uniform(.75, 1.05)
        U0 = m.r.random()
        for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
            for q in range(N):
                b0, b1 = 2 * pi * q / N, 2 * pi * (q + 1) / N
                e = [s * cos(b) + u * sin(b) for b in (b0, b1)]
                out_(m, [at(h0, e[0], q, r0), at(h0, e[1], q + 1, r0), at(h1, e[1], q + 1, r1), at(h1, e[0], q, r1)],
                       [(U0 + h0 * L * .85, v0 + (v1 - v0) * q / N), (U0 + h0 * L * .85, v0 + (v1 - v0) * (q + 1) / N), (U0 + h1 * L * .85, v0 + (v1 - v0) * (q + 1) / N), (U0 + h1 * L * .85, v0 + (v1 - v0) * q / N)], [e[0], e[1], e[1], e[0]], c * (.7 + .3 * h1))
        tip = p + d * L * .985
        for q in range(N):                               # the cut ends: a low, uneven crown, never a lid
            e0, e1 = (s * cos(2 * pi * w / N) + u * sin(2 * pi * w / N) for w in (q, q + 1))
            v = v0 + (v1 - v0) * (.15 + .6 * m.r.random())
            out_(m, [at(.96, e0, q, .175), at(.96, e1, q + 1, .175), tip], [(U0 + .16 * q, v), (U0 + .16 * q, v + .03), (U0 + .16 * q + .13, v + .015)], d, c * m.r.uniform(.42, .62))
        rope(m, p + d * L * .455 + s * bow, np.stack((s, -u, d), 1), .112, 0, 2, 8)
        rope(m, p + d * L * .14 + s * bow * .48, np.stack((s, -u, d), 1), .126, 0, 1, 8)
        for q in range(16):                              # loose heads and feet, no two of a length
            b, top_ = m.r.uniform(0, 2 * pi), q < 13
            e, R_ = s * cos(b) + u * sin(b), .15 if top_ else .14
            o = p + d * L * (.94 if top_ else .10) + e * R_ * m.r.uniform(.25 if q % 2 and top_ else .8, 1.04)
            g = d * (m.r.uniform(.09, .27) if top_ else -m.r.uniform(.08, .12)) + e * m.r.uniform(.01, .07)
            w_ = np.cross(d, e) * m.r.uniform(.018, .032)
            t_ = [(.1 * q, v0 + .01), (.1 * q, v0 + .05), (.1 * q + .12, v0 + .03)]
            out_(m, [o - w_, o + w_, o + g], t_, e, c * 1.05); out_(m, [o + w_ - e * .004, o - w_ - e * .004, o + g - e * .004], t_, -e, c * .6)
    m.hit((0, 0, .8), (.8, .7, 1.6))


def mats(m, k=0):
    """Woven reed mats rolled and stacked three and two, one left loose at the end."""
    v0, v1 = [q / 2 for q in K.WOOD['weave']]
    for i, (y, z, r) in enumerate(((-.27, .13, .13), (0, .125, .125), (.27, .135, .135), (-.135, .36, .125), (.14, .355, .12))):
        L, e = 1.12 + m.r.uniform(-.05, .05), m.r.uniform(-.05, .05)
        c, n, U0 = np.array((1., .95, .80)) * m.r.uniform(.72, 1.0), 9, m.r.random()
        P = [V(0, y + r * cos(2 * pi * q / n), z + r * sin(2 * pi * q / n)) for q in range(n)]
        N = [V(0, cos(2 * pi * q / n), sin(2 * pi * q / n)) for q in range(n)]
        for q in range(n):
            j = (q + 1) % n
            out_(m, [P[q] - V(L / 2 - e, 0, 0), P[q] + V(L / 2 + e, 0, 0), P[j] + V(L / 2 + e, 0, 0), P[j] - V(L / 2 - e, 0, 0)], [(U0, v0 + (v1 - v0) * q / n), (U0 + L / 2, v0 + (v1 - v0) * q / n), (U0 + L / 2, v0 + (v1 - v0) * (q + 1) / n), (U0, v0 + (v1 - v0) * (q + 1) / n)], [N[q], N[q], N[j], N[j]], c)
        for s in (-1, 1):
            Q = [p + V(s * L / 2 + e, 0, 0) for p in P]
            uv = [(.05 + r * cos(2 * pi * q / n) * .4, (v0 + v1) / 2 + r * sin(2 * pi * q / n) * .4) for q in range(n)]
            out_(m, Q, uv, (s, 0, 0), c * .38)
            turns_, k_ = 2.6, 22                        # the roll itself, edge on
            for q in range(k_):
                a0, a1 = [2 * pi * turns_ * h / k_ + i for h in (q, q + 1)]
                r0, r1 = [r * (.14 + .80 * h / k_) for h in (q, q + 1)]
                o, x_ = V(s * (L / 2 + .004) + e, y, z), lambda a, R: V(0, R * cos(a), R * sin(a))
                out_(m, [o + x_(a0, r0), o + x_(a0, r0 + r * .13), o + x_(a1, r1 + r * .13), o + x_(a1, r1)], [(q * .03, v0 + .01), (q * .03, v0 + .035), (q * .03 + .03, v0 + .035), (q * .03 + .03, v0 + .01)], (s, 0, 0), c * m.r.uniform(.9, 1.1))
        for x in (-.32, .32):
            rope(m, (x + e, y, z), ALONG_X, r - .004, 0, 2, 9)
    m.hit((0, 0, .22), (1.15, .82, .44))


def herbs(m, k=0):
    """A long stone trough of growing pot herbs."""
    for x in (-.52, .52):
        cut(m, (x, 0, 0), (.26, .42, .13), STONE2, r=.03, chips=2, chip=.05, top=False)
    cut(m, (0, 0, .11), (1.60, .54, .36), STONE1, r=.04, seg=.13, chips=9, chip=.085, rough=.008, taper=-.02, hollow=(.075, .06), top=False)
    fret(m, -.66, .66, -.289, .22, .12)
    m.poly('soil', [V(-.72, -.20, .425), V(.72, -.20, .425), V(.72, .20, .425), V(-.72, .20, .425)], [(0, 0), (.4, 0), (.4, .1), (0, .1)], (0, 0, 1), (.7, .6, .5))
    tint = ((1.0, 1.15, .72), (.72, .95, .80), (1.25, 1.12, .62), (.80, 1.05, .62), (1.05, .78, .62))
    for i in range(6):                                  # six plants, each its own kind: tall, low, one that spills over the lip
        c = V(-.60 + .24 * i + m.r.uniform(-.03, .03), m.r.uniform(-.06, .06), .415); a0 = m.r.uniform(0, pi)
        h, b, out = ((.32, .40, .05), (.19, .30, .12), (.26, .36, .08), (.22, .32, .14))[(i * 3 + 1) % 4]
        tone = np.array(tint[(i * 2 + 1) % 5])
        for q in range(5):
            a = a0 + q * pi / 2.5 + m.r.uniform(-.25, .25); d = V(-sin(a), cos(a), 0) * b / 2; o_ = V(cos(a), sin(a), 0); k_ = m.r.uniform(.8, 1.15)
            top = c + o_ * out * k_ + Z * h * k_
            u0, du = m.r.choice(((.254, .242), (.496, -.242))); v0_, dv = .52, .475
            m.poly('vine', [c - d * .55, c + d * .55, top + d, top - d], [(u0, v0_ + dv), (u0 + du, v0_ + dv), (u0 + du, v0_), (u0, v0_)], V(o_[0] * .5, o_[1] * .5, .75), np.array([tone * .75] * 2 + [tone * 1.35] * 2))
    m.hit((0, 0, .23), (1.6, .52, .46))


def offering(m, k=0):
    """A three-stepped stone where thanks are left, its steps worn by hands, its head carved with the sleeping disc."""
    for i, (w, h) in enumerate(((1.04, .21), (.80, .25), (.60, .23))):
        cut(m, (0, 0, (0, .20, .44)[i]), (w, w, h), (STONE2, STONE1, CAP)[i], r=.035, seg=.12, chips=(9, 5, 5)[i], chip=(.075, .05, .05)[i], rough=(.006, .004, .0015)[i], damp=i == 0, dish=.0)
    for q in range(4):
        A = axes(q * pi / 2)
        a, b = A @ V(-.28, -.390, 0), A @ V(.28, -.390, 0)
        K.band(m, Edge(a[:2], b[:2]), 0, .56, .265, .115, 'fret', .012, ends=True, bottom=False, u0=0.)
    s = .165
    m.poly('carve', [V(-s, -s, .6735), V(s, -s, .6735), V(s, s, .6735), V(-s, s, .6735)], [((4.2 + 1.5 * u) / 8, (7.85 - 1.5 * v) / 8) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, 0, 1))
    m.hit((0, 0, .10), (1.02, 1.02, .2)); m.hit((0, 0, .43), (.76, .76, .46))


def ledge(m, k=0):
    """A long low ledge of stone to stand jars and baskets on, out of the wet."""
    for x in (-.62, .62):
        cut(m, (x, 0, 0), (.30, .38, .21), STONE2, r=.035, chips=3, chip=.06, taper=.02, top=False)
    cut(m, (0, 0, .20), (1.74, .50, .11), CAP, r=.03, seg=.12, chips=11, chip=.07, rough=.004, dish=.008, damp=False)
    m.hit((0, 0, .155), (1.74, .48, .31))


def canopy(m, k=0):
    """Shade for people who wait: a dyed sheet drawn by its corners to four posts, sagging between them, its edges rolled and mended."""
    X, Y, dye = 1.70, 1.45, ('sky', 'ochre', 'madder')[k]
    top = lambda sy: 2.60 + .20 * (sy > 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cut(m, (sx * X, sy * Y, 0), (.38, .38, .28), STONE2, r=.04, chips=4, chip=.08, taper=.035)
            wood(m, (sx * X, sy * Y, .2), (sx * (X + .03), sy * (Y + .03), top(sy) + .12), .12, None, .026)
            rope(m, (sx * (X + .03), sy * (Y + .03), top(sy) - .04), I, .12, .12, 3 if m.thrift else 4)
            m.hit((sx * X, sy * Y, 1.3), (.2, .2, 2.6))
    nu, nv = (12, 8) if m.thrift else (18, 12)
    G = np.zeros((nv + 1, nu + 1, 3))
    a, b = X - .16, Y - .16
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = 2 * i / nu - 1, 1 - 2 * j / nv
            eu, ev = 1 - u * u, 1 - v * v
            G[j, i] = (u * (a - .20 * ev), v * (b - .20 * eu), 2.60 + .10 * (v + 1) - .04 - .17 * (eu + ev) - .12 * eu * ev + .012 * sin(7 * u + 3 * v) * (eu * ev) ** .5)
    
    cloth(m, G, dye, under=.78)
    n = 22 if m.thrift else 36                                              # the front falls in worn scallops
    hem = [np.array([np.interp(q * nu / n, range(nu + 1), G[nv][:, k]) for k in range(3)]) for q in range(n + 1)]
    fall = [.02 + (.10 + .12 * abs(sin(pi * q / n * 5)) ** .7 + m.r.uniform(-.018, .018)) * min(1, sin(pi * q / n) * 3) for q in range(n + 1)]
    cloth(m, [[q + V(0, -.012 - .04 * t * (1 + .7 * sin(i * .9)), -f_ * t) for i, (q, f_) in enumerate(zip(hem, fall))] for t in ((0, 1) if m.thrift else (0, .5, 1))], dye, under=.78)
    f, t = tex(dye, None, .1)
    for P in (G[0], G[:, 0], G[:, -1], G[nv])[:3 if m.thrift else 4]:
        tube(m, 'cloth', P, .017 if P is not G[nv] else .010, lambda L, q: f(L, .05 + q * .05), 3 if m.thrift else 4, t * .82)
    for (j, i), w, h, d in (((nv // 4, nu // 4), 3, 2, 'plain'), ((nv * 7 // 12, nu * 11 // 18), 2, 2, 'plain'))[2 * bool(m.thrift):]:          # mended places
        Q = np.array([[G[j, i] * (1 - y) * (1 - x) + G[j, i + w] * (1 - y) * x + G[j + h, i] * y * (1 - x) + G[j + h, i + w] * y * x for x in np.linspace(.12, .88, 3)] for y in np.linspace(.12, .88, 3)])
        Q[..., 2] = [[_height(G, *c[:2]) + .012 for c in row] for row in Q]
        g, c = tex(d, None, .4); sheet(m, 'cloth', Q, lambda i_, j_: g(i_ * .2, j_ * .2), t * (1.5, 1.2, 1.1), .6)
    for (j, i), sx, sy in (((0, 0), -1, 1), ((0, nu), 1, 1), ((nv, 0), -1, -1), ((nv, nu), 1, -1)):        # laced to its post, the end left hanging
        e, q = G[j, i], V(sx * (X + .0), sy * (Y + .0), top(sy) - .04)
        lace = lambda L, s: (L / 2, K.WOOD['rope'][0] / 2 + s * (K.WOOD['rope'][1] - K.WOOD['rope'][0]) / 2)
        for o in (-.025, .025):
            tube(m, 'wood', [e + V(-sx * .06, -sy * .06, .02 + o * .4), e + Z * (.012 + o), q + Z * o], .013, lace, 3)
        p = q + V(-sx * .02, -sy * .085, -.05)
        tube(m, 'wood', [p, p + V(.02 * sx, -.012 * sy, -.16), p + V(0, -.004 * sy, -.30 - .05 * m.r.random())], .012, lace, 3)


def _height(G, x, y):
    """How high the sheet G hangs over a spot."""
    d = np.linalg.norm(G[..., :2] - (x, y), axis=2).ravel(); i = d.argsort()[:4]; w = 1 / (d[i] + 1e-4) ** 2
    return float((G[..., 2].ravel()[i] * w).sum() / w.sum())


def scaffold(m, k=0):
    """A bay of mason's scaffold: lashed poles, a deck at chest height for a tall wall, and its ladder."""
    X, Y, D = 1.25, .48, 1.72
    P = lambda a, b, r=.045: K.pole(m, a, b, r, 6, 'beam', True)
    for x in (-X, X):
        P((x, -Y, 0), (x + m.r.uniform(-.03, .03), -Y, 3.0)); P((x, Y, 0), (x, Y, 2.75))
        for z in (D - .08, .55):
            P((x, -Y - .16, z), (x, Y + .14, z), .038)
            for y in (-Y, Y):
                rope(m, (x, y, z), I, .048, 0, 4, 7)
        m.hit((x, 0, 1.3), (.12, 1.06, 2.6))
    for y in (-Y, Y):
        P((-X - .2, y + .06, D - .02), (X + .2, y + .06, D - .02), .04)
    P((-X - .15, -Y - .05, 2.62), (X + .15, -Y - .05, 2.62), .036)
    P((-X, -Y - .06, .3), (X, -Y - .06, 1.6), .036)
    planks(m, -X - .22, X + .22, -Y + .02, Y - .06, D + .03, .05, 4)
    m.hit((0, 0, D + .05), (2 * X + .4, 2 * Y, .08))
    for x in (.42, .80):                       # the ladder
        P((x, -Y - .42, 0), (x, -Y - .02, 2.55), .035)
    for i in range(7):
        t = (i + .8) / 8.2
        P((.38, -Y - .42 + .4 * t, 2.55 * t), (.84, -Y - .42 + .4 * t, 2.55 * t), .022)
    m.hit((.61, -Y - .22, .9), (.5, .4, 1.8))
    cut(m, (-.62, .06, D + .08), (.52, .40, .34), STONE1, axes(.2), r=.03, chips=5, chip=.07, rgb=CHALK, damp=False)


S = 'Saxhleel stoneworkers of Tsonac'
#   name: (make, k, kind, extras, held pieces it stands in for)
PIECES = {
    'banker': (banker, 0, 'station', dict(tops=[(.69, (-.80, -.36, -.26, .36), 0)]), 'no held piece is a mason\'s bench; the held work table has thin legs and would not bear a block'),
    'banker, cap': (banker, 1, 'station', dict(tops=[(.69, (-.80, -.38, .80, -.17), 0)]), 'as the banker'),
    'block pile': (blocks, 0, 'store', {}, 'held cut stone is Nordic or Imperial ruin stone, a different colour from the city\'s'),
    'great block': (blocks, 1, 'store', {}, 'as the block pile'),
    'offcuts': (offcuts, 0, 'store', {}, 'held rubble is ruin rubble, mossed and grey'),
    'slab rack': (slabs, 0, 'store', {}, 'nobody holds finished carving waiting for its wall'),
    'timber stack': (timbers, 0, 'store', {}, 'held lumber piles are Nordic mill planks'),
    'sledge': (sledge, 0, 'store', {}, 'no held sledge carries stone'),
    'loaded sledge': (sledge, 1, 'store', {}, 'as the sledge'),
    'hand cart': (cart, 0, 'store', dict(tops=[(.655, (-.42, -.58, .42, .74), .0)]), 'held hand carts are Nordic farm carts with iron tyres'),
    'goods steps': (steps, 0, 'shelf', dict(tops=[(.27, (-.60, -.40, .60, -.15), .25), (.54, (-.55, -.12, .55, .13), .25), (.81, (-.50, .15, .50, .41), 0)]), 'the held open shelf is a tall bookcase; a stall shows its goods low and stepped'),
    'goods steps, ochre': (steps, 1, 'shelf', dict(tops=[(.27, (-.60, -.40, .60, -.15), .25), (.54, (-.55, -.12, .55, .13), .25), (.81, (-.50, .15, .50, .41), 0)]), 'as the goods steps'),
    'trade table': (table, 0, 'table', dict(tops=[(.81, (-.86, -.34, .86, .34), 0)]), 'the held work table is indoor furniture and stands about the rooms; this one lives in the rain'),
    'low stone table': (lowtable, 0, 'table', dict(tops=[(.505, (-.42, -.42, .42, .42), 0)]), 'the held low table is timber; this one is part of the square'),
    'stone seat': (seat, 0, 'seat', {}, 'the held stool is light and would be carried off'),
    'stone seat, red': (seat, 1, 'seat', {}, 'as the stone seat'),
    'stone seat, ochre': (seat, 2, 'seat', {}, 'as the stone seat'),
    'cloth rack': (clothrack, 0, 'store', {}, 'no held rack shows dyed cloth; the held drying lines are strung between houses'),
    'drying rack': (clothrack, 1, 'store', {}, 'as the cloth rack'),
    'cook stone': (cookstone, 0, 'station', dict(tops=[(.79, (-.80, .23, .80, .43), 0)], fire=dict(at=(0, -.09, .15), width=.60, kind='cook')), 'the held cooking spit is Nordic; the held wood burner is for indoors'),
    'wash stone': (washstone, 0, 'station', {}, 'nobody holds one'),
    'reed sheaves': (reeds, 0, 'store', {}, 'held hay and wheat sheaves are a farm\'s; this is marsh reed for mats and roofs'),
    'rolled mats': (mats, 0, 'store', {}, 'the held rush rug lies flat; nobody holds it rolled for sale'),
    'herb trough': (herbs, 0, 'store', {}, 'held planters are the Solitude flower boxes'),
    'offering stone': (offering, 0, 'table', dict(tops=[(.665, (-.26, -.26, .26, .26), 0), (.44, (-.36, -.36, .36, -.30), .3)]), 'held shrines are of the Divines'),
    'jar ledge': (ledge, 0, 'table', dict(tops=[(.31, (-.85, -.22, .85, .22), 0)]), 'nobody holds one'),
    'canopy': (canopy, 0, 'store', {}, 'held tents and awnings are fur or Imperial canvas'),
    'canopy, ochre': (canopy, 1, 'store', {}, 'as the canopy'),
    'scaffold': (scaffold, 0, 'store', {}, 'held scaffolds are Solitude\'s and the giant\'s camp\'s, squared and nailed'),
}
THRIFT = True
HEAVY = ('banker', 'hand cart', 'cloth rack', 'drying rack', 'cook stone', 'canopy', 'scaffold', 'slab rack')          # over 1,500 triangles unless arrises under 2 cm are left to the normal map
REST = ('low stone table', 'offering stone', 'jar ledge')          # things lie on these; nobody works at them
key = lambda name: 'ARGTsoYard' + ''.join(w.capitalize() for w in name.replace(',', '').split())


def build(name):
    make, k, *_ = PIECES[name]
    m = Mesh(key(name))
    m.thrift = (.02 if name.split(',')[0] in HEAVY and THRIFT else 0)
    make(m, k)
    P = np.concatenate([a[..., :2].reshape(-1, 2) for a in m.arrays().values()]); lo, hi = P.min(0) - .35, P.max(0) + .35
    E = np.array([(cos(a) * d, sin(a) * d, z) for a in np.arange(24) * pi / 12 for d in (.9, 1.5, 2.4, 4.5) for z in (1.1, 1.65)]); E = E[((E[:, :2] < lo) | (E[:, :2] > hi)).any(1)]
    lean.show_seen([m], E, least=.002); lean.back_up([m], E, ('vine', 'hide', 'cloth'))         # whoever walks round it sees no face from behind
    return m


def outline(tri, a, b):
    """What a piece covers between two heights, a centimetre outside it, its hollows filled."""
    out = []
    for t in tri:
        z = t[:, 2]
        if z.max() < a or z.min() > b:
            continue
        p = [q for q in t if a <= q[2] <= b]
        for q, r in zip(t, np.roll(t, -1, 0)):
            for h in (a, b):
                if (q[2] - h) * (r[2] - h) < 0:
                    p.append(q + (r - q) * (h - q[2]) / (r[2] - q[2]))
        if p:
            out.append(MultiPoint(np.array(p)[:, :2]).convex_hull.buffer(.012, quad_segs=1))
    u = unary_union(out)
    parts = [Polygon(g.exterior).simplify(.01) for g in getattr(u, 'geoms', [u]) if not g.is_empty]
    return [np.round(np.array(g.exterior.coords)[:-1], 3).tolist() for g in parts if g.area > 1e-4]


def table_rows(built=None):
    """{name: row} in the form of kits/core/furnish/table.json."""
    out = {}
    for n, (make, k, kind, x, held) in PIECES.items():
        m = (built or {}).get(n) or build(n)
        tri = np.concatenate([a[..., :3] for a in m.arrays().values()])
        v = tri.reshape(-1, 3); lo, hi = v.min(0), v.max(0)
        cuts = [0, .05, .3, .6, .9, 1.3, 1.8, 2.3, 9]
        layers = []
        for a, b in zip(cuts, cuts[1:]):
            if a < hi[2] - .02:
                o = outline(tri, a, min(b, hi[2]))
                if o:
                    layers.append(dict(z=[a, round(float(min(b, hi[2])), 3)], outlines=o))
        r = dict(form='ArgoniaOwn.esp:' + key(n), kind=kind, suits=S, size=np.round(hi - lo, 3).tolist(), middle=[0., 0.], front='-y', layers=layers,
                 tops=sorted([dict(z=z, outline=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], head=h or None) for z, (x0, y0, x1, y1), h in x.get('tops', ())], key=lambda t: t['z']), held=held)
        front = float(-lo[1]) if n not in ('banker', 'banker, cap') else .42
        if kind in ('station', 'table', 'shelf') and n not in REST:
            r['use'] = [dict(side='-y', stand=[0., round(-front - .36, 3)])]
        if kind == 'seat':
            r['enter'] = [dict(side=s, stand=p) for s, p in (('-y', [0., -.45]), ('+x', [.46, 0.]), ('-x', [-.46, 0.]))]
            r['sit'] = dict(z=.46, at=[[0., 0.]], faces='-y')
        out[n] = r
    return out


if __name__ == '__main__':
    for n in PIECES:
        m = build(n)
        print(f'{n:20s}', {k: len(v) for k, v in m.arrays().items()}, sum(len(v) for v in m.arrays().values()), len(m.boxes))
