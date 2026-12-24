"""The materials of Coldbrine Mine and Marshgate Watch. Metres everywhere.

Coldbrine's sheets: CbWall (old fieldstone), CbCrust (salt crust), CbFloor (a pan's silt, nearly white: the tint is the model's own colour), CbSalt (rock salt), CbRock
(the hill's stone), CbTar (tarred timber), CbOld (timber bleached by salt), CbIron, CbFibre (reed, mat and rope), CbPane (the hut's window).
Marshgate's: MgBark, MgLeaf (cut out), MgMass (the crown behind the leaves). It shares CbOld, CbIron and CbFibre.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"kits"/"core"))
from lite import craft, mesh  # noqa: E402
from sheets import fibre, metal, wood  # noqa: E402

WALL, CRUST, FLOOR, SALT, ROCK, TAR, OLD, IRON, FIBRE, PANE = ("CbWall", "CbCrust", "CbFloor", "CbSalt", "CbRock", "CbTar", "CbOld", "CbIron", "CbFibre", "CbPane")
PANS = "CbPans"                                             # all seven floors from above, for their far models alone: a far model has no colour of its own
BARK, LEAF, MASS = "MgBark", "MgLeaf", "MgMass"
OWN = dict(coldbrine=(WALL, CRUST, FLOOR, SALT, ROCK, TAR, OLD, IRON, FIBRE, PANE, PANS), marshgate=(BARK, LEAF, MASS))
mesh.TILE.update({WALL: 4., CRUST: 3., FLOOR: 4., SALT: 4., ROCK: 3.2, TAR: 2., OLD: 2., IRON: 1., FIBRE: 2., PANE: 1., PANS: 96., BARK: 2., MASS: 3., LEAF: 1.})
_c, _m = "Coldbrine\\", "Marshgate\\"
LOOKS = {WALL: dict(sheet=_c+WALL, gloss=40, spec=.4), CRUST: dict(sheet=_c+CRUST, gloss=60, spec=.5), FLOOR: dict(sheet=_c+FLOOR, gloss=60, spec=.4), SALT: dict(sheet=_c+SALT, gloss=120, spec=.9),
         ROCK: dict(sheet=_c+ROCK, gloss=40, spec=.35), TAR: dict(sheet=_c+TAR, gloss=45, spec=.45, solid="wood"), OLD: dict(sheet=_c+OLD, gloss=25, spec=.25, solid="wood"),
         IRON: dict(sheet=_c+IRON, gloss=60, spec=.7, solid="metal"), FIBRE: dict(sheet=_c+FIBRE, gloss=16, spec=.2, solid="wood"), PANE: dict(sheet=_c+PANE, gloss=150, spec=.9, glow=1., solid="wood"),
         PANS: dict(sheet=_c+PANS, gloss=60, spec=.4),
         BARK: dict(sheet=_m+BARK, gloss=80, spec=.7, solid="wood"), MASS: dict(sheet=_m+MASS, gloss=25, spec=.3, solid="wood"), LEAF: dict(sheet=_m+LEAF, gloss=25, spec=.3, cutout=True, two=True, solid="cloth")}

T, O = craft.Stock(TAR, wood.rows(), 2.), craft.Stock(OLD, wood.rows(), 2.)
ROPE = craft.Stock(FIBRE, fibre.rows(), 2.)
FE = craft.Stock(IRON, metal.rows(0), 1., "iron", metal.EDGED)            # sound iron, used
RUST = craft.Stock(IRON, metal.rows(1), 1., "iron", metal.EDGED)         # iron the salt has eaten
CELLS = ("mat", "mat2", "trails", "bush", "broad", "ivy", "curtain", "beard")


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rand(name):
    return random.Random(name)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def beam(M, a, b, w, h, R, S=O, row=None, col=None, **k):
    craft.member(M, a, b, w, h, S, row or f"beam{R.randrange(2)}", col=R.uniform(.72, 1.) if col is None else col, seed=R.randrange(999), **k)


def board(M, a, b, w, t, R, S=O, col=None, **k):
    """A plank from a to b: w across, t thick (along up)."""
    craft.member(M, a, b, w, t, S, f"board{R.randrange(4)}", col=R.uniform(.68, 1.) if col is None else col, seed=R.randrange(999), **k)


def tube(M, mat, path, r, sides=7, col=1., around=None, metres=None, flat=None, u=0., cap=False, lumps=0., R=None):
    """A grown round thing along a path: r one number or one a point. The picture's upright runs along it. flat: (axis, share) squashes it."""
    P = np.asarray(path, float)
    r = np.broadcast_to(np.asarray(r, float), len(P))
    k = metres or mesh.TILE[mat]
    d = np.diff(P, axis=0)
    L = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
    T_ = unit(np.r_[d[:1], unit(d[:-1])+unit(d[1:]), d[-1:]] if len(P) > 2 else np.r_[d, d])
    up = np.array([1., 0, 0]) if abs(T_[0][2]) > .8 else np.array([0, 0, 1.])
    A = np.linspace(0, math.tau, sides+1)
    around = around or max(1, round(math.tau*r.max()/k*2))/2
    X = []
    for i, (p, t) in enumerate(zip(P, T_)):
        up = unit(up-t*(up@t))
        x = np.cross(t, up)
        q = np.full(sides, r[i])
        if lumps:
            q = q*np.array([1+lumps*math.sin(2*a+i*.9+u*7)+lumps*.7*math.sin(3*a-i*1.3+u*3) for a in A[:-1]])
        q = np.r_[q, q[:1]]
        O_ = up[None]*np.cos(A)[:, None]+x[None]*np.sin(A)[:, None]
        if flat:
            ax = unit(flat[0])
            O_ = O_-ax[None]*(O_@ax)[:, None]*(1-flat[1])
        X.append(p+O_*q[:, None])
    X = np.array(X)
    UV = np.stack(np.broadcast_arrays(u+np.linspace(0, around, sides+1)[None], (L/k)[:, None]+u*.7), -1)
    if mat in (OLD, TAR):                                   # timber's grain runs along the sheet: along the pole, and round it within one row
        a, b = T.rows["beam0" if len(P) % 2 else "beam1"]
        h = np.abs(np.linspace(-1, 1, sides+1))
        UV = np.stack(np.broadcast_arrays((L/k)[:, None]+u*.7+float(P[0] @ (.37, .53, .11)) % 1, 1-(a+.004+(b-a-.008)*h)[None]), -1)
    C = np.asarray(col, float)
    if C.ndim == 1 and len(C) == len(P):
        C = np.repeat(C[:, None], sides+1, 1)
    elif C.ndim == 2:
        C = np.repeat(C[:, None], sides+1, 1)
    elif C.ndim == 1:
        C = np.broadcast_to(C, X.shape)
    M.grid(mat, X, UV, C, True)
    if cap:
        for i, s in ((0, -1), (-1, 1)):
            ring = X[i, :-1][::s]
            M.poly(mat, ring, None, np.asarray(col if np.ndim(col) < 2 and np.size(col) in (1, 3) else .8)*.8)
    return X


def curve(points, n=8):
    """A smooth line through points."""
    P = np.asarray(points, float)
    Q = np.r_[2*P[:1]-P[1:2], P, 2*P[-1:]-P[-2:-1]]
    out = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array([*out, P[-1]])


def noise1(x, seed):
    """Slow wander along a line, about -1 to 1."""
    x = np.asarray(x, float)
    g = np.random.default_rng(seed).uniform(0, 6.28, 5)
    return (np.sin(x*.55+g[0])+.7*np.sin(x*1.23+g[1])+.5*np.sin(x*2.6+g[2])+.35*np.sin(x*5.1+g[3]))/2.


def noise2(x, y, seed):
    x, y = np.asarray(x, float), np.asarray(y, float)
    g = np.random.default_rng(seed)
    out = 0.
    for i, f in enumerate((.35, .8, 1.7, 3.6)):
        for _ in range(3):
            a, p = g.uniform(0, 6.28, 2)
            out = out+.6**i*np.sin(f*(x*math.cos(a)+y*math.sin(a))*1.6+p)
    return out/3.4
