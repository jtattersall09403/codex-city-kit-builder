"""What every part of Velothi stone is made of, and the few shapes that all of them share. Metres.

    egg       the one opening of this people: narrow at the foot, widest above the hip, round at the head. Doors, windows, niches, halls and domes are all cut to it
    ragged    a broken top line in whole blocks
    faced     a wall face with holes in it, cut level where the damp ends
    sweep     a stone rib carried along a line: claws, hoops, brackets
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.geometry import LineString, Polygon, box

HERE = Path(__file__).resolve().parent
if str(HERE.parent/"core") not in sys.path:
    sys.path.insert(0, str(HERE.parent/"core"))
from lite import craft, mesh, parts, wares  # noqa: E402
from lite.mesh import Face, Mesh, inset  # noqa: E402
from sheets import cloth, fibre, metal, wood  # noqa: E402
import vs_sheets  # noqa: E402

WALL, FLOOR, TRIM, METAL, PLANK, PANEL, CLOTH, FIBRE, ASH, SILK, SHELL, HIDE, LAMP = ("VsWall", "VsFloor", "VsTrim", "VsMetal", "VsPlank", "VsPanel", "VsCloth", "VsFibre", "VsAsh", "VsSilk", "VsShell", "VsHide", "VsLamp")
OWN = (WALL, FLOOR, TRIM, METAL, PLANK, PANEL, CLOTH, FIBRE, ASH, SILK, SHELL, HIDE, LAMP)
mesh.TILE.update({WALL: 4., FLOOR: 4., TRIM: 2., METAL: .5, PLANK: 2., PANEL: 2., CLOTH: 4., FIBRE: 2., ASH: 2.5, SILK: 3., SHELL: 2., HIDE: 3., LAMP: 1.})
_v = ""
LOOKS = {WALL: dict(sheet=_v+WALL, gloss=45, spec=.45), FLOOR: dict(sheet=_v+FLOOR, gloss=60, spec=.5), TRIM: dict(sheet=_v+TRIM, gloss=55, spec=.5), METAL: dict(sheet=_v+METAL, **metal.LOOK, solid="metal"),
         PLANK: dict(sheet=_v+PLANK, gloss=25, spec=.25, solid="wood"), PANEL: dict(sheet=_v+PANEL, gloss=50, spec=.4, solid="wood"), CLOTH: dict(sheet=_v+CLOTH, gloss=14, spec=.12, cutout=True, two=True, solid="wood"),
         FIBRE: dict(sheet=_v+FIBRE, gloss=16, spec=.2, cutout=True, solid="wood"), ASH: dict(sheet=_v+ASH, gloss=12, spec=.08), SILK: dict(sheet=_v+SILK, gloss=30, spec=.3, cutout=True, two=True, solid="wood"),
         SHELL: dict(sheet=_v+SHELL, gloss=60, spec=.5, two=True, solid="wood"), HIDE: dict(sheet=_v+HIDE, gloss=30, spec=.3, glow=.9, solid="wood"), LAMP: dict(sheet=_v+LAMP, gloss=120, spec=.8, glow=1.4)}
LEAF, BRINE, IVY = "VsLeaf", "VsBrine", "VsIvy"
LITTORAL = "VsLittoral"
TRACK = "VsTrack"
OWN += (LEAF, BRINE, IVY, LITTORAL, TRACK)
mesh.TILE[TRACK] = 4.
LOOKS[TRACK] = dict(sheet=TRACK, gloss=35, spec=.39)
mesh.TILE[LITTORAL] = 3.
LOOKS[LITTORAL] = dict(sheet=LITTORAL, gloss=44, spec=.42)
mesh.TILE.update({LEAF: 1.8, BRINE: 2., IVY: 2.})
LOOKS[LEAF] = dict(sheet=LEAF, gloss=36, spec=.31, two=True, solid="wood")
LOOKS[BRINE] = dict(sheet=BRINE, gloss=52, spec=.47)
LOOKS[IVY] = dict(sheet=IVY, gloss=20, spec=.17, two=True, cutout=True, solid="wood")
CUTOUT = (CLOTH, FIBRE, SILK, IVY)
GLOW = {LAMP: 2.6, HIDE: .9}

BRZ = craft.Stock(METAL, metal.rows(0), metal.METRES, "iron", whole=metal.EDGED)
FE = craft.Stock(METAL, metal.rows(1), metal.METRES, "iron", whole=metal.EDGED)
WOOD = craft.Stock(PLANK, wood.rows(), wood.METRES, hewn=1.)
DARK = craft.Stock(PANEL, wood.rows(), wood.METRES, hewn=.6)
ROPE = fibre.stock(FIBRE, coat=False)  # Cordage and foliage, no thatched roofs.
DYES = wares.dyes(vs_sheets.CLOTHS, CLOTH)
CUT = vs_sheets.trim_rows()                                 # {band: (v0, v1)} from the sheet's top
TALL = vs_sheets.TRIM
Z = np.array([0, 0, 1.])


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rand(name):
    return random.Random(str(name))


def row(k, t=0.):
    """v of the carved sheet, t from a band's top (0) to its foot (1), for a mesh whose v runs up."""
    a, b = CUT[k]
    return 1-(a+(b-a)*t)


def strip(k):
    """A band of the carved sheet for parts.ringstrip and parts.band: foot first."""
    return row(k, 1.), row(k, 0.)


def egg(s, h, w, t, foot=.78, n=4):
    """The opening: (along, up) counter-clockwise from its lower left corner. w its widest, t its height."""
    k = np.linspace(0, 1, n+1)[1:-1]
    low = [(w/2*(foot+(1-foot)*math.sin(q*math.pi/2)), .52*t*q) for q in k]
    A = np.linspace(0, math.pi/2, n+2)
    up = [(w/2*math.cos(a), .52*t+.48*t*math.sin(a)) for a in A]
    side = [(w/2*foot, 0.), *low, *up]
    return np.array([(s-w/2*foot, h), *[(s+x, h+y) for x, y in side], *[(s-x, h+y) for x, y in side[-2:0:-1]]])


def ragged(L, high, low, seed, block=(.35, .9), rise=.31, whole=0.):
    """The top line of a broken wall, in whole blocks: [(s, h)] from 0 to L. whole: the share at its left end that still stands to its full height."""
    g = np.random.default_rng(seed)
    p, q = g.uniform(0, 6.28, 2)
    s, out = 0., []
    while s < L-1e-6:
        e = min(L, s+g.uniform(*block))
        e = L if L-e < .25 else e
        t = (s+e)/2/L
        f = 1. if t < whole else np.clip(.5+.42*math.sin(t*5.1+p)+.25*math.sin(t*11+q)+g.normal(0, .13), 0, 1)
        h = high if f > .97 else low+(high-low)*f
        h = min(high, round(h/rise)*rise) if h < high else high
        h = max(h, .15)
        out += [(s, h), (e, h)]
        s = e
    return out


def faced(m, f, mat, g=None, holes=(), cuts=(), d=0., tint=None, flip=False, turn=0.):
    """A wall face over the outline g (shapely, face metres; none: all of it) less its holes, cut level at `cuts` so that damp has an edge to end at. d: how far out. tint(P) -> colour. flip: seen from within."""
    g = box(0, 0, f.L, f.H) if g is None else g
    for h in holes:
        g = g.difference(Polygon(h))
    lo, hi = g.bounds[1], g.bounds[3]
    E = [lo, *[c for c in sorted(cuts) if lo+.05 < c < hi-.05], hi]
    for a, b in zip(E, E[1:]):
        for q in sh.get_parts(sh.intersection(g, box(-50, a, 50, b)) if len(E) > 2 else g):
            if q.geom_type != "Polygon" or q.area < 1e-4:
                continue
            q = sh.geometry.polygon.orient(sh.segmentize(q, 2.6))
            R = [np.array(r.coords)[:-1] for r in (q.exterior, *q.interiors)]
            A = np.concatenate(R)
            P = f.at(A[:, 0], A[:, 1], d)
            uv = f.uv(A[:, 0], A[:, 1], mat)
            if turn:
                uv = np.stack([uv[:, 0]+turn, uv[:, 1]+turn*.6], 1)
            col = 1. if tint is None else tint(P)
            S = np.cumsum([len(r) for r in R])[:-1]
            rings = np.split(P, S)
            if flip:
                T = Mesh()
                T.poly(mat, rings[0], uv, col, rings[1:])
                for X, U, C, N in [T.merged()[mat]]:
                    pass
                X, U, C, N = T.merged()[mat]
                m.tris(mat, X[:, ::-1].reshape(-1, 3), U[:, ::-1].reshape(-1, 2), C[:, ::-1].reshape(-1, 3), -N[:, ::-1].reshape(-1, 3))
            else:
                m.poly(mat, rings[0], uv, col, rings[1:])


def sweep(m, mat, path, wide, deep, out, col=1., band="rib", chamfer=.28, cap=True, fracture=0.):
    """A stone rib along a line. out[i]: the way its face looks at each point; wide across, deep from its back to its face. The carved hollows run along its face, plain stone down its sides."""
    P, O = np.asarray(path, float), unit(np.broadcast_to(np.asarray(out, float), np.shape(path)))
    n = len(P)
    W, D = np.broadcast_to(np.asarray(wide, float), n), np.broadcast_to(np.asarray(deep, float), n)
    d = np.diff(P, axis=0)
    T = unit(np.r_[d[:1], unit(d[:-1])+unit(d[1:]), d[-1:]] if n > 2 else np.r_[d, d])
    O = unit(O-T*np.sum(O*T, 1)[:, None])
    X = np.cross(T, O)
    L = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]/mesh.TILE[mat]
    c = chamfer
    sec = [(-.5, 0.), (-.5, 1-c), (-.5+c*.6, 1.), (.5-c*.6, 1.), (.5, 1-c), (.5, 0.)]
    G = np.array([[p+x*(a*w)+o*(b*q) for a, b in sec] for p, x, o, w, q in zip(P, X, O, W, D)])
    if fracture:
        # Split across the grain of the moulding. The six ends shear by
        # different amounts, then converge on a chipped stone core.
        G[-1] += T[-1]*np.array([.25,-.32,.18,.37,-.48,-.1])[:,None]*fracture
    C = np.asarray(col, float)
    C = np.broadcast_to(C[:, None], (n, 6)) if C.ndim == 1 and len(C) == n else np.broadcast_to(C, (n, 6)) if C.ndim == 0 else C
    k = [row(band, .02), row(band, .98)]
    pl = [row("plain", .05), row("plain", .95)]
    for a, b, (v0, v1), t in ((0, 1, pl, .82), (1, 2, pl, 1.08), (2, 3, k, 1.), (3, 4, pl[::-1], 1.08), (4, 5, pl[::-1], .82)):
        uv = np.stack(np.broadcast_arrays(L[:, None], np.array([v0, v1])[None]), -1)
        m.grid(mat, G[:, [a, b]], uv, (C[:, [a, b]]*t)[..., None]*np.ones(3), False)
    if cap:
        for i, s in ((0, 1), (-1, -1)):
            if i == -1 and fracture:
                centre=G[-1].mean(0)+T[-1]*fracture*.31
                for j in range(6):
                    m.poly(mat,[G[-1,j],G[-1,(j+1)%6],centre],None,.61+.09*(j%4))
            else:
                m.poly(mat, G[i][::-s], None, C[i][::-s]*.9)
    return G


def block(m, c, size, R, mat=TRIM, yaw=0., col=None, tilt=0., top=.94, solid=True):
    """One dressed block, its edges knocked: 20 triangles. Standing on c."""
    w, d, h = size
    q = Mesh()
    e = min(.05, w*.12, d*.12, h*.2)
    x, y = w/2, d/2
    lo = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)]
    mid = [(-x, -y, h-e), (x, -y, h-e), (x, y, h-e), (-x, y, h-e)]
    hi = [((-x+e), (-y+e), h), ((x-e), (-y+e), h), ((x-e), (y-e), h), ((-x+e), (y-e), h)]
    j = lambda P: [np.array(p)*(1, 1, 1)+np.array([R.uniform(-.02, .02) for _ in range(3)])*min(1., h) for p in P]
    lo, mid, hi = j(lo), j(mid), j(hi)
    t = R.uniform(.72, 1.05) if col is None else col
    off = R.uniform(0, .7)
    for A, B, k in ((lo, mid, .86), (mid, hi, 1.12)):
        for i in range(4):
            i2 = (i+1) % 4
            P = [A[i], A[i2], B[i2], B[i]]
            u = np.array([0, np.linalg.norm(A[i2]-A[i])])/2+off
            v0, v1 = row("plain", .95), row("plain", .95-min(.9, h/.36*.9))
            q.quad(mat, *P, [(u[0], v0), (u[1], v0), (u[1], v1), (u[0], v1)] if mat == TRIM else None, t*k)
    uv = [(off+p[0]/2, row("plain", .5)+p[1]/2*.28) for p in hi] if mat == TRIM else None
    q.poly(mat, hi, uv, t*1.05)
    if solid:
        q.solid((0, 0, h/2), (w, d, h))
    if tilt:
        c_, s_ = math.cos(tilt), math.sin(tilt)
        r = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
        for rows in q.parts.values():
            for k_, (P, U, C, N) in enumerate(rows):
                rows[k_] = (P@r.T, U, C, N@r.T)
        q.boxes = []
        if solid:
            q.hull([r@np.array([a, b, z]) for a in (-x, x) for b in (-y, y) for z in (0, h)])
    m.add(q, c, yaw)


def tube(m, mat, path, r, sides=8, col=1., cap=False, squash=1.):
    """A round thing along a path, the sheet running along it. r: one number or one a point."""
    P = np.asarray(path, float)
    r = np.broadcast_to(np.asarray(r, float), len(P))
    d = np.diff(P, axis=0)
    T = unit(np.r_[d[:1], unit(d[:-1])+unit(d[1:]), d[-1:]] if len(P) > 2 else np.r_[d, d])
    L = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]/mesh.TILE[mat]
    up = np.array([1., 0, 0]) if abs(T[0][2]) > .8 else np.array([0, 0, 1.])
    A = np.linspace(0, math.tau, sides+1)
    G = []
    for p, t, q in zip(P, T, r):
        up = unit(up-t*(up@t))
        x = np.cross(t, up)
        G.append([p+(up*math.cos(a)*squash+x*math.sin(a))*q for a in A])
    around = max(.25, round(math.tau*r.max()/mesh.TILE[mat]*4)/4)
    G = np.array(G)
    C = np.asarray(col, float)
    C = np.repeat(C[:, None], sides+1, 1) if C.ndim == 1 and len(C) == len(P) else C
    m.grid(mat, G, np.stack(np.broadcast_arrays(np.linspace(0, around, sides+1)[None], L[:, None]), -1), C, True)
    if cap:
        for i, s in ((0, -1), (-1, 1)):
            m.poly(mat, G[i, :-1][::s], None, .8*float(np.mean(C)))


def curve(points, n=6):
    P = np.asarray(points, float)
    Q = np.r_[2*P[:1]-P[1:2], P, 2*P[-1:]-P[-2:-1]]
    out = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array([*out, P[-1]])


def noise2(x, y, seed):
    x, y = np.asarray(x, float), np.asarray(y, float)
    g = np.random.default_rng(seed)
    out = 0.
    for i, f in enumerate((.35, .8, 1.7, 3.6)):
        for _ in range(3):
            a, p = g.uniform(0, 6.28, 2)
            out = out+.6**i*np.sin(f*(x*math.cos(a)+y*math.sin(a))*1.6+p)
    return out/3.4


def damp(foot=0., high=1.6, dark=.62, green=(.86, .90, .74)):
    """Vertex colour for a wall that stands in the wet: dark and a little green at the foot, clean above."""
    def f(P):
        t = np.clip((P[:, 2]-foot)/high, 0, 1)**.7
        return (dark+(1-dark)*t)[:, None]*(np.array(green)*(1-t[:, None])+t[:, None])
    return f
