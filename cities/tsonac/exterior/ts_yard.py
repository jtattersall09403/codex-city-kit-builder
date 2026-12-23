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
from lean import Mesh

I = np.eye(3)
DYE = dict(sky=(.36, .72, .92), ochre=(1.0, .72, .30), madder=(.86, .30, .20), leaf=(.42, .60, .34), plain=(.95, .92, .84), dusk=(.38, .36, .52))
V = lambda *p: np.array(p, float)


# ---- shared parts

def stone(m, p, s, uv=STONE1, A=I, c=.03, j=.012, hide='d', taper=0., rgb=None):
    m.block('trim', np.asarray(p, float), A, s, uv, c, j, hide, taper, rgb)


def foot(m, x, y, h, w=.34, d=.46):
    """A trestle's stone foot: a low plinth, then a shaft that draws in as it rises."""
    stone(m, (x, y, 0), (w + .10, d + .10, .11), STONE2, c=.02, j=.006)
    stone(m, (x, y, .11), (w, d, h - .11), STONE1, c=.028, j=.008, hide='du', taper=.035)


def wood(m, a, b, w, d=None, c=.016, tone=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    z = b - a; L = np.linalg.norm(z); z /= L
    x = np.cross((0, 0, 1) if abs(z[2]) < .95 else (0, 1, 0), z); x /= np.linalg.norm(x)
    t = np.array((1.0, .95, .86)) * (tone or m.r.uniform(.72, 1.0))
    m.block('wood', a, np.stack((x, np.cross(z, x), z), 1), (w, d or w, L), K.timber_uv, c, .004, '', rgb=t)


def planks(m, x0, x1, y0, y1, z, t, n, along='x', gap=.012, tone=None):
    """A top of n heavy boards, their ends not quite even."""
    s = (y1 - y0 if along == 'x' else x1 - x0) / n
    for i in range(n):
        e0, e1 = m.r.uniform(-.015, .015), m.r.uniform(-.015, .015)
        q = (y0 if along == 'x' else x0) + s * (i + .5)
        a, b = (V(x0 + e0, q, z), V(x1 + e1, q, z)) if along == 'x' else (V(q, y0 + e0, z), V(q, y1 + e1, z))
        wood(m, a + Z * t / 2, b + Z * t / 2, s - gap if along == 'x' else s - gap, t, .012, tone)


def rope(m, c, A, w, d, n=3, sides=0):
    K.wrap(m, np.asarray(c, float), A, w, d, n, .05, .018, sides)


ALONG_X = np.stack((V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)), 1)      # a frame whose third column runs along x
ALONG_Y = np.stack((V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)), 1)


def fret(m, x0, x1, y, z, h=.10):
    K.band(m, Edge((x0, y), (x1, y)), 0, x1 - x0, z, h, 'fret', .012, ends=True, bottom=False, u0=0.)


def cloth(m, P, dye='plain', stripe=None, under=.62):
    """A sheet of cloth from a grid of points (rows from head to hem), lit smooth and seen from both sides. stripe: 0 red, 1 green."""
    G = np.asarray(P, float)
    N = np.cross(np.gradient(G, axis=1), -np.gradient(G, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True)
    nv, nu = G.shape[0] - 1, G.shape[1] - 1
    L = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1).sum(); W = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0).sum()
    v0, u0 = (.672 if stripe is None else stripe / 3 + .004), m.r.random()
    t = np.array(DYE[dye] if stripe is None else (1, 1, 1.)) * m.r.uniform(.9, 1.05)
    for j in range(nv):
        for i in range(nu):
            I4 = ((j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i))
            p = np.array([G[a] for a in I4]); n = np.array([N[a] for a in I4])
            f = np.cross(p[1] - p[0], p[2] - p[0])
            n = n if (n @ f).sum() > 0 else -n
            uv = [(u0 + b / nu * W / 1.5, v0 + min(.32, L / 1.5) * a / nv) for a, b in I4]
            m.poly('cloth', p, uv, n, np.array([t] * 4)); m.poly('cloth', p[::-1], uv[::-1], -n[::-1], np.array([t * under] * 4))


def hung(m, x0, x1, y, z, drop, dye='plain', stripe=None, folds=2, back=.35, r=.05):
    """A length thrown over a rail: the front fall, the turn over the rail and a shorter fall behind."""
    nu = 3 * folds
    ph = m.r.uniform(0, 6)
    prof = [(-r - .02, -drop), (-r - .03, -drop * .62), (-r - .01, -drop * .25), (-r, 0), (0, r), (r, 0), (r + .02, -drop * back)]
    G = [[V(x0 + (x1 - x0) * i / nu * (1 - .05 * max(0, -b) / drop) + .025 * (x1 - x0) * max(0, -b) / drop, y + a + (.035 * sin(ph + i * 2.1) * max(0, -b) / drop), z + b) for i in range(nu + 1)] for a, b in prof]
    cloth(m, G, dye, stripe)


def out_(m, p, uv, n, rgb):
    """A face turned to look the way its normals do."""
    p, n = np.asarray(p, float), np.asarray(n, float)
    if np.cross(p[1] - p[0], p[2] - p[0]) @ (n if n.ndim == 1 else n.sum(0)) < 0:
        p, uv, n = p[::-1], uv[::-1], n if n.ndim == 1 else n[::-1]
    m.poly('wood', p, uv, n, rgb)


def rough(m, p, s, yaw=0., uv=STONE2, rgb=None):
    """A lump as it split: no two faces square."""
    A = axes(yaw) @ np.array(((1, 0, 0), (0, cos(t := m.r.uniform(-.12, .12)), -sin(t)), (0, sin(t), cos(t))))
    stone(m, p, s, uv, A, .035, .05, 'd', m.r.uniform(.02, .07), rgb)


CHALK = np.array((1.12, 1.08, .98))          # stone fresh off the chisel


# ---- the pieces

def banker(m, k=0):
    """A mason's bench with the work on it, half cut."""
    for x in (-.52, .52):
        foot(m, x, 0, .56, .36, .62)
    planks(m, -.86, .86, -.42, .42, .56, .13, 3)
    m.hit((0, 0, .35), (1.72, .84, .69))
    if k == 0:                                  # a block with its sign roughed out, still a stump at the back
        o = V(.18, .06, .69); A = axes(-.09)
        stone(m, o, (.74, .46, .52), STONE2, A, .03, .02, 'd', rgb=CHALK)
        K.sign_quad(m, 9, o + Z * .05, A, .44, .44, -.236, (1.1, 1.05, .95))
        rough(m, o + A @ V(.02, .05, .50), (.62, .34, .13), -.05, rgb=CHALK * .95)
        m.hit(o + Z * .28, (.74, .46, .58), axes=A)
    elif k == 1:                                # a length of cap being run along a line
        o = V(-.04, .08, .69); A = axes(.05)
        stone(m, o, (1.32, .42, .20), CAP, A, .03, .008, 'd', rgb=CHALK)
        stone(m, o + A @ V(.33, 0, .20), (.66, .36, .16), CAP, A, .03, .008, 'd', rgb=CHALK)
        rough(m, o + A @ V(-.34, .02, .19), (.60, .34, .13), .05, rgb=CHALK * .92)
        m.hit(o + Z * .18, (1.32, .42, .36), axes=A)
    for i in range(6):                          # chips where they fell
        a = m.r.uniform(-1, 1)
        w = m.r.uniform(.05, .13)
        stone(m, (a * .95, -.52 - m.r.random() * .22, -.01), (w, w * .8, w * .5), STONE2, axes(m.r.uniform(0, 3)), .01, .01, 'd', .01, CHALK)


def blocks(m, k=0):
    """Squared blocks set down off the ground on two bearers."""
    for x in (-.45, .45):
        wood(m, (x, -.55, .06), (x, .55, .06), .13, .12)
    r = m.r
    lay = [[(-.41, .72), (.38, .80)], [(-.08, .92)]] if k == 0 else [[(-.02, 1.28)]]
    z = .12
    for i, row in enumerate(lay):
        for x, w in row:
            A = axes(r.uniform(-.05, .05)); d, h = r.uniform(.72, .86), (.50, .44)[i]
            stone(m, (x, r.uniform(-.04, .04), z), (w, d, h), (STONE1, STONE2)[r.random() < .5], A, .045, .03, '' if i == 0 else 'd', rgb=np.array((1.04, 1., .93)) * r.uniform(.85, 1.05))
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
        stone(m, o, (w, .11, h), STONE1, L, .02, .006, 'd', rgb=CHALK * .95)
        K.carve_quad(m, n, o + L @ V(0, 0, .04), L, w - .07, h - .08, -.058, (1.05, 1.02, .95))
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
    rope(m, (.55, 0, .16 + .22), ALONG_X, 1.02, .47, 2)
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
        stone(m, (0, .18, .29), (.86, 1.02, .62), STONE1, A, .05, .03, 'd', rgb=CHALK * .92)
        rope(m, (0, .42, .60), ALONG_Y, .66, .90, 2); rope(m, (0, -.10, .60), ALONG_Y, .66, .90, 2)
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


def steps(m, k=0):
    """Three stepped shelves for a stall's goods, a runner of dyed cloth down the middle: the Xanmeer in little."""
    h = .27
    for i in range(3):
        y0 = -.42 + .28 * i
        wood(m, (-.64 + .05 * i, y0 + .14, h * (i + 1) - .025), (.64 - .05 * i, y0 + .14, h * (i + 1) - .025), .30, .05, .012)
        x = .60 - .05 * i
        m.block('wood', V(0, y0 + .03, 0), I, (2 * x, .04, h * (i + 1) - .05), K.beam_uv, .006, .002, 'du', rgb=(.8, .74, .66))
        fret(m, -x + .02, x - .02, y0 + .008, h * (i + 1) - .155, .09)
    for s in (-1, 1):
        for i in range(3):
            m.block('wood', V(s * (.58 - .05 * i), -.14 + .14 * i, h * i), I, (.05, .84 - .28 * i - .02, h - .05), K.beam_uv, .006, .002, 'du', rgb=(.72, .67, .60))
    w = .20
    P = []
    for i in range(3):
        P += [(-.425 + .28 * i, h * (i + 1) - .20 if i == 0 else h * i + .006), (-.427 + .28 * i, h * (i + 1) + .003)]
    P.append((.425, h * 3 + .004)); P.append((.435, h * 3 - .14))
    cloth(m, [[V(x, y, z) for x in (-w, w)] for y, z in P[::-1]], ('sky', 'ochre')[k])
    m.hit((0, .0, .14), (1.28, .86, .27)); m.hit((0, .14, .40), (1.2, .56, .27)); m.hit((0, .28, .67), (1.1, .28, .27))


def table(m, k=0):
    """A trestle: hardwood boards on two stone feet, fretted along the edge the buyer sees."""
    for x in (-.58, .58):
        foot(m, x, 0, .66, .30, .50)
    wood(m, (-.78, 0, .70), (.78, 0, .70), .16, .08)
    planks(m, -.88, .88, -.36, .36, .74, .07, 3)
    m.hit((0, 0, .40), (1.76, .72, .81))


def lowtable(m, k=0):
    """A low square table of stone to sit round, four of the year's signs let into its top."""
    stone(m, (0, 0, 0), (.62, .62, .12), STONE2, c=.025)
    stone(m, (0, 0, .12), (.46, .46, .26), STONE1, hide='du', taper=.04)
    stone(m, (0, 0, .38), (.92, .92, .12), CAP, c=.03, j=.008, hide='')
    for i, (x, y) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        q = (4, 8, 12, 7)[i]
        a, b, s = x * .19, y * .19, .175
        m.poly('months', [V(a - s, b - s, .503), V(a + s, b - s, .503), V(a + s, b + s, .503), V(a - s, b + s, .503)], [K.sign_uv(q, *u) for u in ((0, 1), (1, 1), (1, 0), (0, 0))], (0, 0, 1))
    m.hit((0, 0, .25), (.92, .92, .5))


def seat(m, k=0):
    """A stepped stone seat with a folded mat on it."""
    stone(m, (0, 0, 0), (.56, .50, .15), STONE2, c=.025)
    stone(m, (0, 0, .15), (.44, .38, .20), STONE1, hide='du', taper=-.02)
    stone(m, (0, 0, .35), (.54, .48, .09), CAP, c=.022, j=.006, hide='')
    fret(m, -.19, .19, -.195, .19, .11)
    P = [[V(x, y, z) for x in (-.235, 0, .235)] for y, z in ((.27, .33), (.262, .448), (0, .458), (-.262, .448), (-.275, .30))]
    cloth(m, P, ('sky', 'madder', 'ochre')[k])
    m.hit((0, 0, .22), (.54, .48, .44))


def clothrack(m, k=0):
    """Lengths of dyed cloth over two rails, for sale or to dry."""
    for x in (-.98, .98):
        foot(m, x, 0, .30, .26, .40)
        wood(m, (x, 0, .28), (x, 0, 1.96), .11)
        wood(m, (x, -.30, 1.42), (x, .06, 1.42), .08)
    for y, z in ((0, 1.90), (-.27, 1.47)):
        K.pole(m, (-1.16, y, z), (1.16, y, z), .035, 6, 'beam', True)
    for x in (-.98, .98):
        rope(m, (x, 0, 1.88), I, .11, .11, 4)
    a, b = ((('sky', None), ('plain', None), ('ochre', None)), (('madder', None), ('dusk', None))) if k == 0 else (((None, 1), ('plain', None), ('sky', None)), (('plain', None), (None, 0)))
    x = -.86
    for (d, s), w, dr in zip(a, (.52, .50, .58), (1.35, 1.18, 1.42)):
        hung(m, x, x + w, 0, 1.90, dr, d or 'plain', s); x += w + .05
    x = -.74
    for (d, s), w, dr in zip(b, (.62, .56), (1.0, .88)):
        hung(m, x, x + w, -.27, 1.47, dr, d or 'plain', s, back=.5); x += w + .22
    for x in (-.98, .98):
        m.hit((x, 0, 1.), (.3, .4, 2.))
    m.hit((0, -.1, 1.2), (1.9, .34, 1.5))


def cookstone(m, k=0):
    """A cook's hearth for a stall: a stone bench open at the front, its bed for a low fire, two pot holes in the slab over it."""
    stone(m, (0, 0, 0), (1.62, .86, .14), STONE2, c=.03)
    for x in (-.62, .62):
        stone(m, (x, 0, .14), (.30, .78, .52), STONE1, hide='du', c=.03)
    stone(m, (0, .30, .14), (.94, .18, .52), STONE1, hide='dulr', c=.02, rgb=(.42, .36, .32))
    m.poly('soil', [V(-.47, -.38, .145), V(.47, -.38, .145), V(.47, .21, .145), V(-.47, .21, .145)], [(0, 0), (.3, 0), (.3, .2), (0, .2)], (0, 0, 1), (.42, .28, .20))
    top = .66                                   # the slab in pieces about two open holes
    for x0, x1, y0, y1 in ((-.84, .84, .22, .45), (-.84, .84, -.45, -.24), (-.84, -.43, -.24, .22), (-.07, .07, -.24, .22), (.43, .84, -.24, .22)):
        stone(m, ((x0 + x1) / 2, (y0 + y1) / 2, top), (x1 - x0, y1 - y0, .13), CAP, c=.014, j=.0, hide='', rgb=(.86, .80, .74))
    fret(m, -.76, -.48, -.392, .30, .15); fret(m, .48, .76, -.392, .30, .15)
    m.hit((0, 0, .07), (1.62, .86, .14)); m.hit((0, 0, .72), (1.68, .90, .13)); m.hit((0, .25, .4), (1.54, .3, .52))
    for x in (-.62, .62):
        m.hit((x, 0, .4), (.3, .78, .52))


def washstone(m, k=0):
    """A ribbed slab to beat and scrub cloth on, a wet length left over it."""
    stone(m, (0, .10, 0), (.86, .56, .34), STONE2)
    a = .34
    A = np.array(((1, 0, 0), (0, cos(a), -sin(a)), (0, sin(a), cos(a))))
    o = V(0, -.02, .26)
    stone(m, o, (.94, .86, .11), STONE1, A, .025, .008, '')
    for i in range(7):
        stone(m, o + A @ V(0, -.33 + .11 * i, .105), (.80, .045, .022), CAP, A, .010, 0, 'd')
    P = [[o + A @ V(x + .02 * sin(j * 2 + x * 7), y, .155 + z) for x in (.06, .22, .38)] for j, (y, z) in enumerate(((.46, -.12), (.44, .0), (.15, .0), (-.18, .0), (-.44, -.0), (-.48, -.20)))]
    cloth(m, P, 'sky')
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
        rings = [(0, .15), (.38, .10), (.45, .105), (1., .17)]
        c = np.array((1.0, .97, .84)) * m.r.uniform(.75, 1.05)
        U0 = m.r.random()
        for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
            for q in range(6):
                b0, b1 = 2 * pi * q / 6, 2 * pi * (q + 1) / 6
                e = [s * cos(b) + u * sin(b) for b in (b0, b1)]
                out_(m, [p + d * L * h0 + e[0] * r0, p + d * L * h0 + e[1] * r0, p + d * L * h1 + e[1] * r1, p + d * L * h1 + e[0] * r1],
                       [(U0 + h0 * L / 2, v0 + (v1 - v0) * q / 6), (U0 + h0 * L / 2, v0 + (v1 - v0) * (q + 1) / 6), (U0 + h1 * L / 2, v0 + (v1 - v0) * (q + 1) / 6), (U0 + h1 * L / 2, v0 + (v1 - v0) * q / 6)], [e[0], e[1], e[1], e[0]], c * (.7 + .3 * h1))
        rag = [p + d * (L * (1 + m.r.uniform(-.03, .06))) + (s * cos(2 * pi * q / 6) + u * sin(2 * pi * q / 6)) * .17 for q in range(6)]
        out_(m, rag, [(.1 * q, v0 + (v1 - v0) * (q % 2)) for q in range(6)], d, c * .8)
        rope(m, p + d * L * .415, np.stack((s, -u, d), 1), .105, 0, 3, 7)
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
            out_(m, Q, uv, (s, 0, 0), c * .55)
        for x in (-.32, .32):
            rope(m, (x + e, y, z), ALONG_X, r - .004, 0, 2, 9)
    m.hit((0, 0, .22), (1.15, .82, .44))


def herbs(m, k=0):
    """A long stone trough of growing pot herbs."""
    stone(m, (0, 0, 0), (1.44, .40, .12), STONE2, c=.02)
    stone(m, (0, 0, .12), (1.60, .52, .34), STONE1, hide='u', taper=-.02)
    fret(m, -.72, .72, -.268, .24, .13)
    m.poly('soil', [V(-.76, -.22, .455), V(.76, -.22, .455), V(.76, .22, .455), V(-.76, .22, .455)], [(0, 0), (.4, 0), (.4, .1), (0, .1)], (0, 0, 1), (.7, .6, .5))
    for i in range(11):
        c = V(-.66 + .132 * i, m.r.uniform(-.10, .10), .43)
        t, h, b = m.r.uniform(-1.2, 1.2), m.r.uniform(.24, .46), m.r.uniform(.34, .52)
        d = V(cos(t), sin(t), 0) * b / 2
        up = Z * h + V(m.r.uniform(-.1, .1), m.r.uniform(-.14, .06), 0)
        lo, hi = np.array((.7, .7, .62)), np.array((1.2, 1.2, .95)) * m.r.uniform(.85, 1.1)
        m.poly('vine', [c - d, c + d, c + d * 1.2 + up, c - d * 1.2 + up], [(.254, .998), (.496, .998), (.496, .832), (.254, .832)], V(0, -.7, .7), np.array([lo, lo, hi, hi]))
    m.hit((0, 0, .23), (1.6, .52, .46))


def offering(m, k=0):
    """A three-stepped stone where thanks are left, its face carved with the sleeping disc."""
    for i, (w, h) in enumerate(((1.02, .20), (.78, .24), (.58, .22))):
        stone(m, (0, 0, (0, .20, .44)[i]), (w, w, h), (STONE2, STONE1, CAP)[i], c=.03, hide='d')
    for q in range(4):
        A = axes(q * pi / 2)
        a, b = A @ V(-.35, -.39, 0), A @ V(.35, -.39, 0)
        K.band(m, Edge(a[:2], b[:2]), 0, .70, .255, .13, 'fret', .010, ends=False, bottom=False, u0=0.)
    s = .20
    m.poly('carve', [V(-s, -s, .663), V(s, -s, .663), V(s, s, .663), V(-s, s, .663)], [((4.2 + 1.5 * u) / 8, (7.85 - 1.5 * v) / 8) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, 0, 1))
    m.hit((0, 0, .10), (1.02, 1.02, .2)); m.hit((0, 0, .43), (.76, .76, .46))


def ledge(m, k=0):
    """A long low ledge of stone to stand jars and baskets on, out of the wet."""
    for x in (-.62, .62):
        stone(m, (x, 0, 0), (.26, .36, .20), STONE2, hide='du', c=.02)
    stone(m, (0, 0, .20), (1.74, .48, .11), CAP, c=.025, j=.010, hide='')
    m.hit((0, 0, .155), (1.74, .48, .31))


def canopy(m, k=0):
    """Shade for people who wait: a dyed sheet drawn over four posts, laced at each and sagging between."""
    X, Y = 1.70, 1.45
    for sx in (-1, 1):
        for sy in (-1, 1):
            stone(m, (sx * X, sy * Y, 0), (.36, .36, .24), STONE2, c=.03, taper=.03)
            wood(m, (sx * X, sy * Y, .2), (sx * X, sy * Y, 2.62 + .16 * (sy > 0)), .11)
            tie(m, V(sx * X, sy * Y, 2.46 + .16 * (sy > 0)), .14, .14, I, 4, .013)
            m.hit((sx * X, sy * Y, 1.3), (.2, .2, 2.6))
    for sy in (-1, 1):
        K.pole(m, (-X - .14, sy * Y, 2.55 + .08 + .08 * sy), (X + .14, sy * Y, 2.55 + .08 + .08 * sy), .035, 6)
    G = []
    for j in range(7):
        t = j / 6
        y, z = Y + .12 - (2 * Y + .24) * t, 2.755 - .16 * t
        G.append([V(-X - .02 + (2 * X + .04) * i / 6, y, z - (.24 * (4 * t * (1 - t)) * (.35 + .65 * 4 * (i / 6) * (1 - i / 6)) )) for i in range(7)])
    G.append([p + V(0, -.03, -.24 - .03 * (i % 2)) for i, p in enumerate(G[-1])])
    cloth(m, G, ('sky', 'ochre', 'madder')[k], under=.8)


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
        P((x, -Y - .62, 0), (x, -Y - .02, 2.55), .035)
    for i in range(7):
        t = (i + .8) / 8.2
        P((.38, -Y - .62 + .6 * t, 2.55 * t), (.84, -Y - .62 + .6 * t, 2.55 * t), .022)
    m.hit((.61, -Y - .35, .9), (.5, .5, 1.8))
    stone(m, (-.62, .06, D + .08), (.52, .40, .34), STONE1, axes(.2), .035, .02, 'd', rgb=CHALK)


def toolbox(m, k=0):
    """A mason's open tray: mallets of bone-pale wood, wedges and a coil, carried by its bar."""
    m.block('wood', V(0, 0, 0), I, (.84, .40, .05), K.beam_uv, .008, .002, 'd', rgb=(.8, .74, .66))
    for s in (-1, 1):
        m.block('wood', V(0, s * .185, .05), I, (.84, .035, .19), K.beam_uv, .008, .002, 'd', rgb=(.82, .76, .68))
        m.block('wood', V(s * .40, 0, .05), I, (.04, .34, .40), K.beam_uv, .008, .002, 'd', taper=.04, rgb=(.78, .72, .64))
    K.pole(m, (-.44, 0, .40), (.44, 0, .40), .024, 6, 'beam', True)
    for x, y, z, yaw in ((-.15, -.05, .16, .25), (.18, .06, .17, -.4)):       # mallets: a drum of hardwood on a handle
        A = axes(yaw); o = V(x, y, z)
        K.pole(m, o - A @ V(.09, 0, 0), o + A @ V(.09, 0, 0), .065, 8, 'end', True, (1.15, 1.05, .9))
        K.pole(m, o, o + A @ V(0, .0, 0) + A @ V(.02, -.30, .10), .016, 5, cap=True)
    for i in range(5):
        x = -.30 + .13 * i
        m.block('metal', V(x, .11 - .05 * (i % 2), .06), axes(.3 * i), (.045, .05, .15), K.beam_uv, .006, 0, 'd', taper=.016)
    m.hit((0, 0, .13), (.84, .40, .26))


S = 'Saxhleel stoneworkers of Tsonac'
#   name: (make, k, kind, extras, held pieces it stands in for)
PIECES = {
    'banker': (banker, 0, 'station', {}, 'no held piece is a mason\'s bench; the held work table has thin legs and would not bear a block'),
    'banker, cap': (banker, 1, 'station', {}, 'as the banker'),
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
    'tool tray': (toolbox, 0, 'small', {}, 'the held toolbox is Dwarven or Nordic'),
}
REST = ('low stone table', 'offering stone', 'jar ledge')          # things lie on these; nobody works at them
key = lambda name: 'ARGTsoYard' + ''.join(w.capitalize() for w in name.replace(',', '').split())


def build(name):
    make, k, *_ = PIECES[name]
    m = Mesh(key(name))
    make(m, k)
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
        out[n] = r
    return out


if __name__ == '__main__':
    for n in PIECES:
        m = build(n)
        print(f'{n:20s}', {k: len(v) for k, v in m.arrays().items()}, sum(len(v) for v in m.arrays().values()), len(m.boxes))
