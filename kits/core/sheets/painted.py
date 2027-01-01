"""What a people paints by hand: long friezes for a wall and carved faces for a wall or a dancer, on one sheet of 2048, 3 m wide.

    colour, height, shine, metres, alpha = painted.painted(painted.Painted())      # LOOKS: cutout=True, gloss=18, spec=.14
    painted.border(m, 'MyPaint', surface, out, t0, t1, which=0)                      # right round any wall: 2 triangles a step
    u0, v0, u1, v1 = painted.face(k)                                                 # the cell of face k, 0 to 9, for a mask's own mesh

Two friezes, each three metres long before it comes round again. The paint has flaked, and where it has gone the wall itself shows through. A frieze cut out of the wall's
own mesh in small shapes costs thousands of triangles and still looks like scraps of paper from across a room; here every figure has its limbs, its scales and its brush marks.
"""
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw

from .field import ease, mix, noise
from .masonry import lin

METRES, BAND, FACE_H = 3., .62, .875          # metres: the sheet, one frieze's height, a face's cell
FACES = 5


@dataclass(frozen=True)
class Painted:
    red: tuple = (168, 58, 38)
    ochre: tuple = (206, 154, 68)
    white: tuple = (204, 184, 140)
    blue: tuple = (48, 74, 112)
    green: tuple = (52, 110, 82)
    dark: tuple = (44, 32, 30)
    flaked: float = .22
    wall: tuple = ()                    # the wall's own colour: what has flaked is then painted so, and the frieze has no holes in it. () cuts them out
    seed: int = 1


def face(k):
    c, r = k % FACES, k//FACES % 2
    y = 2*BAND+r*FACE_H
    return (c+.03)/FACES, 1-(y+.02)/METRES, (c+.97)/FACES, 1-(y+FACE_H-.02)/METRES          # v runs up, the picture down


def border(m, mat, surface, out, t0, t1, which=0, col=1., off=.014, step=.4, rows=2, shift=0.):
    """surface(u, t), out(u, t) as in lite/cover.py. The frieze keeps its own shape: it comes round as often as its length on the wall asks, a whole number of times where the wall closes."""
    P = np.array([surface(u, (t0+t1)/2) for u in np.linspace(0, 1, 49)], float)
    L, H = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), np.linalg.norm(np.asarray(surface(0, t1), float)-surface(0, t0))
    n, turns = max(4, round(L/step)), max(1, round(L/(METRES*H/BAND)))
    U, T = np.linspace(0, 1, n+1), np.linspace(0, 1, rows+1)
    way = np.array([[out(u, t0+(t1-t0)*t) for u in U] for t in T], float)
    X = np.array([[surface(u, t0+(t1-t0)*t) for u in U] for t in T], float)+way/np.linalg.norm(way, axis=-1, keepdims=True)*off
    right = np.cross((0, 0, 1.), way[0, 0]) @ (X[0, 1]-X[0, 0]) > 0
    e = .004
    UV = np.array([[(shift+(u if right else -u)*turns, 1-(which*BAND+e+(BAND-2*e)*(1-t))/METRES) for u in U] for t in T])
    c = np.array([[np.asarray(col(u, t) if callable(col) else col, float)*np.ones(3) for u in U] for t in T])
    m.grid(mat, X, UV, c, True, flip=bool(np.cross(X[0, 1]-X[0, 0], X[1, 0]-X[0, 0]) @ way[0, 0] < 0))
    return m


class _Pen:
    """Brushed shapes in metres on a strip that comes round: colour, and how thick the paint is."""
    def __init__(s, w, h, k, g):
        s.k, s.w, s.g = k, w, g
        s.C, s.A = Image.new("RGB", (round(w*k), round(h*k)), (0, 0, 0)), Image.new("L", (round(w*k), round(h*k)), 0)
        s.c, s.a = ImageDraw.Draw(s.C), ImageDraw.Draw(s.A)

    def poly(s, P, c, a=255):
        P = [(x+s.g.normal(0, .0012), y+s.g.normal(0, .0012)) for x, y in P]
        j = s.g.uniform(.90, 1.06)
        c = tuple(int(min(255, q*j)) for q in c)
        for d in (-s.w, 0, s.w):
            if d and not (min(p[0] for p in P)+d < s.w and max(p[0] for p in P)+d > 0):
                continue
            q = [((x+d)*s.k, y*s.k) for x, y in P]
            s.c.polygon(q, fill=c), s.a.polygon(q, fill=a)

    def line(s, P, r, c):
        P, r = np.asarray(P, float), np.broadcast_to(np.asarray(r, float), len(P))
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9
        q = np.stack([-d[:, 1], d[:, 0]], 1)*r[:, None]
        s.poly([*(P+q), *(P-q)[::-1]], c)

    def dot(s, x, y, r, c, ry=None): s.poly([(x+r*math.cos(a), y+(ry or r)*math.sin(a)) for a in np.linspace(0, math.tau, 15)[:-1]], c)


def _person(p, x, y, h, c, L, kind=0, d=1):
    """Feet at y, h tall, walking towards d."""
    q = lambda a, b: (x+d*a*h, y-b*h)
    skin = L.dark
    p.line([q(-.12, .0), q(-.07, .22), q(-.01, .44)], [.022*h, .030*h, .045*h], skin), p.line([q(.15, .0), q(.10, .22), q(.02, .44)], [.022*h, .030*h, .045*h], skin)
    p.line([q(-.12, .008), q(-.05, .008)], .014*h, skin), p.line([q(.15, .008), q(.23, .008)], .014*h, skin)
    p.poly([q(-.13, .22), q(.12, .22), q(.09, .74), q(-.08, .74)], c)
    for k in (.27, .33):
        p.line([q(-.12, k), q(.12, k)], .010*h, L.white)
    p.line([q(-.10, .52), q(.10, .52)], .016*h, L.dark)
    p.dot(*q(.01, .86), .070*h, skin, .078*h), p.poly([q(.05, .90), q(.17, .845), q(.16, .82), q(.05, .81)], skin)          # a snout
    for k in range(4):                                        # quills
        p.line([q(-.02-.02*k, .93-.03*k), q(-.10-.02*k, 1.02-.05*k)], [.010*h, .003*h], c)
    p.dot(*q(.045, .875), .011*h, L.white)
    if kind == 0:                                             # with a spear
        p.line([q(.04, .66), q(.16, .58), q(.24, .64)], .020*h, skin), p.line([q(.24, .10), q(.24, 1.10)], .008*h, L.dark), p.poly([q(.20, 1.08), q(.28, 1.08), q(.24, 1.22)], L.white)
    elif kind == 1:                                           # with a basket on the head
        p.line([q(.05, .68), q(.15, .80), q(.09, .98)], .019*h, skin), p.poly([q(-.11, .96), q(.13, .96), q(.17, 1.12), q(-.15, 1.12)], L.ochre), p.line([q(-.13, 1.04), q(.15, 1.04)], .008*h, L.dark)
    elif kind == 2:                                           # arms up
        for e in (-1, 1):
            p.line([q(.05*e, .68), q(.18*e, .76), q(.21*e, .98)], .019*h, skin)
    else:                                                     # with a drum
        p.line([q(.05, .66), q(.17, .56)], .019*h, skin), p.poly([q(.15, .40), q(.33, .40), q(.36, .60), q(.12, .60)], L.red), p.line([q(.12, .60), q(.36, .60)], .012*h, L.white)


def _fish(p, x, y, s, c, L, d=1):
    q = lambda a, b: (x+d*a*s, y+b*s)
    t = np.linspace(0, 1, 16)
    top = [q(-.42+.84*k, -.17*math.sin(math.pi*k)**.8) for k in t]
    p.poly([*top, *[q(-.42+.84*k, .15*math.sin(math.pi*k)**.8) for k in t[::-1]]], c)
    p.poly([q(-.36, 0), q(-.60, -.17), (q(-.52, 0)), q(-.60, .17)], c), p.poly([q(-.10, -.15), q(.05, -.27), q(.14, -.13)], c), p.poly([q(-.02, .14), q(.03, .22), q(.12, .11)], c)
    for k in (-.22, -.12, -.02, .08):
        p.line([q(k, -.11), q(k+.04, 0), q(k, .11)], .010*s, L.white)
    p.line([q(.20, -.11), q(.17, 0), q(.20, .10)], .010*s, L.dark), p.dot(*q(.30, -.03), .022*s, L.white), p.dot(*q(.30, -.03), .010*s, L.dark)


def _boat(p, x, y, s, c, L):
    q = lambda a, b: (x+a*s, y-b*s)
    t = np.linspace(0, 1, 15)
    p.poly([*[q(-.5+k, .10+.30*abs(2*k-1)**2.6) for k in t], *[q(-.44+.88*k, -.02+.36*abs(2*k-1)**3) for k in t[::-1]]], c)
    p.line([q(-.36+.72*k, .07+.14*abs(2*k-1)**2.6) for k in t], .008*s, L.white)
    p.line([q(0, .08), q(.02, .74)], .012*s, L.dark), p.poly([q(.04, .70), q(.34, .20), q(.05, .16)], L.white), p.poly([q(-.02, .62), q(-.22, .22), q(-.01, .18)], L.red)
    for k in (.34, .48):
        p.line([q(.05, k), q(.05+.56*(.72-k)*.9, k-.05)], .006*s, L.red)
    for j in range(3):
        p.line([q(-.55+1.1*k, -.07-.05*j+.014*math.sin(k*34+j*2)) for k in np.linspace(0, 1, 40)], .007*s, L.blue)


def _bird(p, x, y, h, c, L, d=1):
    q = lambda a, b: (x+d*a*h, y-b*h)
    for a in (-.03, .05):
        p.line([q(a, .0), q(a+.01, .20), q(a-.02, .42)], .009*h, L.dark), p.line([q(a-.05, .0), q(a+.07, .0)], .007*h, L.dark)
    p.poly([q(-.30, .36), q(-.12, .40), q(.10, .44), q(.14, .56), q(.02, .64), q(-.14, .56)], c)
    p.line([q(.08, .54), q(.16, .68), q(.06, .82), q(.12, .94)], [.040*h, .026*h, .020*h, .024*h], c), p.poly([q(.10, .97), q(.34, .90), q(.12, .91)], L.dark), p.line([q(.11, .96), q(-.04, 1.0)], .008*h, L.dark)
    for k in range(3):
        p.line([q(-.24+.05*k, .40+.05*k), q(.0+.03*k, .47+.04*k)], .008*h, L.white)


def _frieze(L, which, k, g):
    p, w, h = _Pen(METRES, BAND, k, g), METRES, BAND
    rect = lambda y0, y1, c: p.poly([(-.01, y0), (w+.01, y0), (w+.01, y1), (-.01, y1)], c)
    if which == 0:                                            # two files of walkers and fish between red hills
        rect(.0, h, L.ochre), rect(.0, .055, L.red), rect(.060, .074, L.white), rect(h-.085, h, L.blue), rect(h-.102, h-.090, L.white)
        for i in range(30):
            x = (i+.5)*w/30
            p.dot(x, .029, .012, L.white), p.dot(x, h-.042, .017, L.white), p.dot(x, h-.042, .009, L.red)
        for i in range(12):                                   # teeth that hang from the top line
            x = i*w/12
            p.poly([(x+.02, .078), (x+w/12-.02, .078), (x+w/24, .078+.085)], (L.blue, L.red, L.green)[i % 3]), p.poly([(x+.065, .078), (x+w/12-.065, .078), (x+w/24, .078+.045)], L.white)
        rect(.330, .342, L.dark), rect(.346, .352, L.white)
        for i in range(6):
            x, d = (i+.5)*w/6, 1 if i % 2 else -1
            p.poly([(x-.11, h-.104), (x+.11, h-.104), (x, .37)], L.red), p.poly([(x-.065, h-.104), (x+.065, h-.104), (x, .435)], L.dark), p.poly([(x-.030, h-.104), (x+.030, h-.104), (x, .475)], L.white)
            a = x+w/12
            (_fish(p, a, .435, .23, (L.blue, L.green, L.dark)[i % 3], L, d) if i % 3 != 1 else _boat(p, a, .475, .22, L.dark, L))
            for j, b in enumerate((x-.115, x+.015, x+.145)):
                _person(p, b, .326, .135, (L.red, L.blue, L.white, L.green)[(i+j) % 4], L, (i+2*j) % 4, d)
    else:                                                     # birds and boats on white, a step pattern over and under
        rect(.0, h, L.white), rect(.0, .07, L.green), rect(h-.09, h, L.red), rect(.074, .088, L.dark), rect(h-.107, h-.094, L.dark)
        for i in range(24):
            x, s = i*w/24, w/24
            p.poly([(x, .062), (x, .036), (x+s*.33, .036), (x+s*.33, .012), (x+s*.66, .012), (x+s*.66, .062)], L.ochre)
            p.poly([(x+s*.1, h-.012), (x+s*.5, h-.078), (x+s*.9, h-.012)], L.ochre), p.poly([(x+s*.32, h-.012), (x+s*.5, h-.045), (x+s*.68, h-.012)], L.dark)
        for i in range(5):
            x, d = (i+.5)*w/5, 1 if i % 2 else -1
            _bird(p, x-.20, h-.115, .36, (L.dark, L.blue, L.red)[i % 3], L, d), _boat(p, x+.06, h-.22, .30, (L.dark, L.red)[i % 2], L), _person(p, x+.245, h-.115, .27, (L.green, L.red, L.blue)[i % 3], L, i % 4, -d)
            _fish(p, x+.05, .155, .22, (L.green, L.red, L.blue)[i % 3], L, d)
    return p


def _mask(L, k, w, h, g):
    """A carved face seen from the front, on a cell w by h dots: colour, and height in metres. x runs -1 to 1, y -1 (chin) to 1 (crown), as the mesh has them."""
    W, H = w*2, h*2
    C, D = Image.new("RGB", (W, H), L.dark), Image.new("F", (W, H), 0.)
    c, z = ImageDraw.Draw(C), ImageDraw.Draw(D)
    pal = [(L.red, L.white, L.dark, L.ochre), (L.ochre, L.red, L.white, L.blue), (L.white, L.red, L.blue, L.dark), (L.green, L.white, L.red, L.ochre), (L.blue, L.ochre, L.white, L.red)][(k*2+k//5) % 5]
    P = lambda q: [((x+1)/2*W, (1-y)/2*H) for x, y in q]
    def shape(q, col, up): c.polygon(P(q), fill=tuple(col)), z.polygon(P(q), fill=up)
    def both(q, col, up):
        shape(q, col, up), shape([(-x, y) for x, y in q], col, up)
    def stroke(q, r, col, up):
        for s in (1, -1):
            e = P([(s*x, y) for x, y in q])
            c.line(e, fill=tuple(col), width=round(r*W/2), joint="curve"), z.line(e, fill=up, width=round(r*W/2), joint="curve")
    arc = lambda x, y, rx, ry, a, b, n=18: [(x+rx*math.cos(q), y+ry*math.sin(q)) for q in np.linspace(a, b, n)]
    shape([(-1, -1), (1, -1), (1, 1), (-1, 1)], pal[0], 0.)
    shape([(-1, .52), (1, .52), (1, 1), (-1, 1)], pal[3], .001)                                           # the crown
    for i in range(9):
        x = -1+.25*i
        shape([(x-.10, .52), (x+.10, .52), (x, .80)], pal[1], .002), shape([(x-.045, .52), (x+.045, .52), (x, .66)], L.dark, -.002)
    stroke([(0, .52), (1, .52)], .05, L.dark, -.004)
    shape([(-.24, .50), (.24, .50), (.17, -.42), (-.17, -.42)], pal[1], .003)                             # the ridge of the nose
    for i in range(4 + k % 3):
        y = .40-.13*i
        stroke([(0, y), (.17-.012*i, y-.045)], .030, pal[2] if i % 2 else L.dark, .001)
    for i in range(3):                                                                                       # brows in rows
        stroke(arc(.46, .20+.03*i, .30+.05*i, .20+.055*i, .15, math.pi-.25), .045, (L.dark, pal[1], pal[2])[i], (-.004, .004, .002)[i])
    both(arc(.46, .16, .26, .125, 0, math.tau, 28), pal[2], .004), both(arc(.46, .16, .205, .088, 0, math.tau, 28), L.dark, -.012)
    both(arc(.46, .16, .07, .05, 0, math.tau, 14), pal[3], -.003), both(arc(.46, .16, .028, .036, 0, math.tau, 10), L.dark, -.012)
    for i in range(3 + (k % 2)):                                                                            # cuts and dots in the cheek
        y = -.06-.105*i
        if k % 3 != 1:
            stroke([(.36+.05*i, y), (.93, y+.10)], .042, (pal[2], L.dark)[i % 2], (.002, -.004)[i % 2])
        else:
            for x in np.arange(.38, .94, .13):
                both(arc(x, y+.05*(x-.4), .040, .030, 0, math.tau, 10), pal[2] if i % 2 else pal[1], .003)
    both([(.05, -.34), (.17, -.30), (.15, -.40), (.05, -.42)], L.dark, -.008)
    both([(.0, -.44), (.60, -.45), (.66, -.54), (.58, -.66), (.0, -.70)], pal[1], .004), both([(.0, -.485), (.52, -.49), (.57, -.55), (.50, -.62), (.0, -.655)], L.dark, -.014)
    for i in range(7):                                                                                       # teeth
        x = -.45+.15*i
        shape([(x-.06, -.488), (x+.06, -.488), (x, -.565)], L.white, .0), shape([(x-.005, -.65), (x+.115, -.65), (x+.055, -.585)], L.white, .0)
    for i in range(6):
        x = -.5+.2*i
        shape([(x-.07, -.98), (x+.07, -.98), (x, -.76)], (pal[2], pal[3])[i % 2], .001)
    a = np.asarray(C.resize((w, h), Image.LANCZOS), "f4")
    d = np.asarray(D, "f4").reshape(h, 2, w, 2).mean((1, 3))
    return a, d


def painted(look=Painted(), n=2048):
    g, L = np.random.default_rng(look.seed+5), look
    k = n/METRES
    C, H, A = np.zeros((n, n, 3), "f4"), np.zeros((n, n), "f4"), np.zeros((n, n), "f4")
    N = lambda j, lo, hi, b=1.2, **q: noise(look.seed*100+j, lo, hi, b, shape=(n, n), **q)
    for w in (0, 1):
        p = _frieze(L, w, k*2, g)
        a, b = round(w*BAND*k), round((w+1)*BAND*k)
        C[a:b] = np.asarray(p.C.resize((n, b-a), Image.LANCZOS), "f4")
        A[a:b] = 1
        y = np.arange(b-a)/k
        edge = np.minimum(y, BAND-y)[:, None]
        A[a:b] *= (edge+.010*N(20+w, 6, 90)[a:b] > .008)
    for i in range(2*FACES):
        x0, x1, y0, y1 = round(i % FACES*n/FACES), round((i % FACES+1)*n/FACES), round((2*BAND+i//FACES*FACE_H)*k), round((2*BAND+(i//FACES+1)*FACE_H)*k)
        C[y0:y1, x0:x1], H[y0:y1, x0:x1] = _mask(L, i, x1-x0, y1-y0, g)
        A[y0:y1, x0:x1] = 1
    A[round((2*BAND+2*FACE_H)*k):] = 1
    c = lin(C.clip(0, 255)); c = mix(c, (c @ np.array([.3, .55, .15], "f4"))[..., None]*np.array([1.06, 1., .88], "f4"), np.full((n, n), .22, "f4"))          # years of smoke and hands
    brush, wash, fine = N(1, 30, 500, .5, stretch=5.), N(2, 2, 24, 1.3), N(3, 80, 700, .4)
    walls = np.zeros((n, n), "f4"); walls[:round(2*BAND*k)] = 1.
    flake = ease(N(4, 5, 120, 1.0)+.16*N(5, 40, 400, .6), 1.75-1.4*look.flaked, 1.95-1.4*look.flaked)
    crack = np.exp(-(N(6, 3, 40, 1.3)/.035)**2)*ease(N(7, 1, 9, 1.2), .0, .8)
    soot = ease(N(8, 1, 7, 1.4), .3, 1.8)
    c = c*(1+.09*brush+.13*wash+.05*fine)[..., None]
    wood = lin((118, 88, 58))*(1+.25*N(9, 2, 400, .7, stretch=.06))[..., None]
    c = mix(c, wood, flake*(1-walls)*.9)
    c = mix(c, lin(look.dark)*.6, (.40*soot+.55*crack).clip(0, .8))
    if look.wall:
        soft = ease(N(4, 5, 120, 1.0)+.16*N(5, 40, 400, .6), 1.0-1.4*look.flaked, 1.95-1.4*look.flaked); c = mix(c, lin(look.wall)*(1+.12*wash+.06*fine)[..., None]*.8, walls*(.38*soft+.50*flake)); flake = flake*.5
    else: A = A*np.where(walls > 0, 1-flake, 1)
    slope = lambda a, d: np.clip((a-np.roll(a, d, 0))*150, -.45, .45)
    c = c*(1+slope(H, 3)+.12*(np.roll(flake, 2, 0)-flake))[..., None]*(1-.55*ease(-H, .004, .012))[..., None]
    return c.clip(0, 1).astype("f4"), (H+.0004*brush-.0008*flake-.0010*crack).astype("f4"), np.full((n, n), .16, "f4"), METRES, A.clip(0, 1).astype("f4")
