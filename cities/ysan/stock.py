"""Ysan's materials and its one block: a squared stone fresh from the quarry, drawn only where somebody can see it.

Sheets: Tsonac's own dressed slab, rubble, paving, timber and carving (the stone comes from Tsonac), and two sheets
of Ysan's: YsaStone, its pale limestone (sheet.py), and YsaFibre, reed thatch, matting and rope (kits/core/sheets/fibre.py).
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"kits"/"core"))
from lite import craft, mesh  # noqa: E402
from sheets import fibre  # noqa: E402

STONE, SLAB, RUBBLE, PAVE, TIMBER, CARVE, TRIM, FIBRE = ("YsaStone", "TsoIn_slab", "TsoIn_rubble", "TsoIn_paving", "TsoIn_timber", "carve", "trim", "YsaFibre")
CLOTH = "YsaCloth"                             # the stone-seller's awning: four old cloths, one to a row, thin enough for the light
SEA, SCALE, BAND = "YsaSea", "YsaScale", "YsaBand"       # the same stone back from the sea, the giant's hide cut in it, and its carved bands (bands.py)
mesh.TILE.update({STONE: 4., SEA: 4., SCALE: 4., BAND: 4., SLAB: 4., RUBBLE: 4., PAVE: 4., TIMBER: 2., CARVE: 1., TRIM: 1., FIBRE: 2., CLOTH: 4.})
LOOKS = {STONE: dict(gloss=24, spec=.22), SEA: dict(gloss=34, spec=.35), SCALE: dict(gloss=30, spec=.3), BAND: dict(gloss=34, spec=.35), SLAB: dict(gloss=34, spec=.35), RUBBLE: dict(gloss=30, spec=.3), PAVE: dict(gloss=45, spec=.5),
         TIMBER: dict(gloss=30, spec=.3, solid="wood"), CARVE: dict(gloss=38, spec=.4), TRIM: dict(gloss=38, spec=.5), FIBRE: dict(gloss=16, spec=.2, solid="wood"),
         CLOTH: dict(gloss=14, spec=.1, solid="cloth", cutout=True, two=True)}
WOOD = craft.Stock(TIMBER, {**{f"b{i}": (i/8+.004, (i+1)/8-.004) for i in range(7)}, "end": (.879, .996)}, 2.)
_f = fibre.rows()
ROPE = craft.Stock(FIBRE, _f, 2.)
PALE = np.array([1., .985, .95])
WET = np.array([.50, .52, .42])


def strap(M, at, w, h, n, r, worn=.07, col=1.):
    """n turns of rope drawn tight round a squared stone, along x: the rope lies on each face and bends over the worn arris. at: the middle of the stone where
    the rope goes, w and h: the stone's own width (y) and height (z). `craft.turns` is a stiff square sleeve: round a stone it stands off the arrises."""
    a, b, k = w/2+r*.7, h/2+r*.7, worn
    C = [(-a+k, b), (a-k, b), (a, b-k), (a, -b+k), (a-k, -b), (-a+k, -b), (-a, -b+k), (-a, b-k)]
    for i in range(n):
        x = (i-(n-1)/2)*r*2.05
        ring = [np.asarray(at, float)+(x, y, z) for y, z in (*C, C[0])]
        craft.rope(M, ring, r, ROPE, sides=5, col=col, tail=False)


def block(M, lo, hi, R, col=1., wear=.022, show="nsewt", turn=None, mat=STONE, chip=0.):
    """A squared stone between two corners, its shown arrises worn off. show: the sides a walker can see (n s e w t b). chip: the chance that a corner is broken off."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    c, h = (lo+hi)/2, (hi-lo)/2
    side = {(0, 1): "e", (0, 0): "w", (1, 1): "n", (1, 0): "s", (2, 1): "t", (2, 0): "b"}
    k = [min(wear*R.uniform(.6, 1.9), .25*min(h)) for _ in range(8)]
    P = {}
    for i in range(8):
        s = np.array([1 if i >> a & 1 else -1 for a in range(3)])
        for a in range(3):
            p = h-k[i]
            p[a] = h[a]
            P[i, a] = c+s*p
    mid = c
    if turn is not None:
        P = {q: turn[0] @ (p-c)+turn[1] for q, p in P.items()}
        mid = turn[1]
    off = np.array([R.random(), R.random()])       # no two stones out of the same bit of the sheet
    cuts, rims = [], []
    if chip and R.random() < chip:       # a corner is gone: a slanting break through every face it touched
        A = turn[0] if turn is not None else np.eye(3)
        for _ in range(R.choice((1, 1, 2))):
            v = np.array([R.choice((-1, 1)), R.choice((-1, 1)), 1 if R.random() < .75 else -1])
            n = v*np.array([R.uniform(.35, 1.), R.uniform(.35, 1.), R.uniform(.35, 1.)])
            n /= np.linalg.norm(n)
            cuts.append((A @ n, float(n @ (v*h))-R.uniform(.05, .17)))
            rims.append([])

    def put(ids, tone):
        Q = np.array([P[x] for x in ids])
        if mesh.normal(Q) @ (Q.mean(0)-mid) < 0:
            Q = Q[::-1]
        for (n, e), rim in zip(cuts, rims):
            t = (Q-mid) @ n-e
            if (t > 0).any():
                K = []
                for i in range(len(Q)):
                    j = (i+1) % len(Q)
                    if t[i] <= 0:
                        K.append(Q[i])
                    if (t[i] > 0) != (t[j] > 0):
                        K.append(Q[i]+(Q[j]-Q[i])*t[i]/(t[i]-t[j]))
                        rim.append(K[-1])
                if len(K) < 3:
                    return
                Q = np.array(K)
        uv = mesh.planar(Q, mat)+off
        f = [(0, i, i+1) for i in range(1, len(Q)-1)]
        T, UV = Q[f], uv[f]
        M.tris(mat, T, UV, np.clip(np.asarray(col)*tone, 0, 1))
    for a in range(3):
        b, d = (a+1) % 3, (a+2) % 3
        for s in (0, 1):
            if side[a, s] in show:
                put([(s << a | u << b | v << d, a) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], 1.)
        for u in (0, 1):
            for v in (0, 1):
                if side[b, u] in show or side[d, v] in show:
                    i, j = u << b | v << d, 1 << a | u << b | v << d
                    put([(i, b), (j, b), (j, d), (i, d)], 1.05)
    for i in range(8):
        if sum(side[a, i >> a & 1] in show for a in range(3)) >= 2:
            put([(i, 0), (i, 1), (i, 2)], 1.05)
    for (n, e), rim in zip(cuts, rims):
        if len(rim) < 6:       # fewer than three faces: the break is on a side nobody sees
            continue
        K = np.array(rim)
        m = K.mean(0)
        u = (K[0]-m)/np.linalg.norm(K[0]-m)
        K = K[np.argsort(np.arctan2((K-m) @ np.cross(n, u), (K-m) @ u))]
        K = K[np.r_[True, np.linalg.norm(np.diff(K, axis=0), axis=1) > .004]]
        m = m-n*R.uniform(.005, .02)       # the break is a little hollow
        for i in range(len(K)):
            T = np.array([m, K[i], K[(i+1) % len(K)]])
            M.tris(mat, T[None], mesh.planar(T, mat, n)+off, np.clip(np.asarray(col)*R.uniform(.80, .98), 0, 1))


def tone(R, lo=.70, hi=.95):
    g = R.uniform(lo, hi)
    return np.clip(PALE*g*np.array([1., R.uniform(.965, 1.), R.uniform(.90, 1.)]), 0, 1)


def beam(M, a, b, w, h, R, col=None, arris=None):
    craft.member(M, a, b, w, h, WOOD, f"b{R.randrange(7)}", arris=arris, col=R.uniform(.75, 1.) if col is None else col, seed=R.randrange(999))


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def rand(name):
    return random.Random(name)
