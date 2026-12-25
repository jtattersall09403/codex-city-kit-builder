"""Highwater's materials. Metres everywhere.

Sheets of its own: HigLeaf and HigLeafB (the leaf from above, eight panes that differ), HigRim (its edge turned up, three rows), HigSkirt (that edge from outside, red to green), HigUnder (the leaf from below, with a low red glow: the sun through it), HigHorn (stalk, ribs,
lips: rows), HigPetal (the dried flower), HigMoss (cut out), HigRock (bedded limestone with the rings of the old level), HigFlow (stone laid down by drops), HigShingle (a lake's floor). Shared with Ysan and Tsonac: YsaFibre, TsoIn_timber.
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

LEAF, LEAF2, RIMS, UNDER, HORN, PETAL, PETAL2, MOSS, ROCK, FLOW, BEACH, SKIRT, TIMBER, FIBRE = ("HigLeaf", "HigLeafB", "HigRim", "HigUnder", "HigHorn", "HigPetal", "HigPetalB", "HigMoss", "HigRock", "HigFlow", "HigShingle", "HigSkirt", "TsoIn_timber", "YsaFibre")
OWN = (LEAF, LEAF2, RIMS, UNDER, HORN, PETAL, PETAL2, MOSS, ROCK, FLOW, BEACH, SKIRT)
mesh.TILE.update({LEAF: 4., LEAF2: 4., RIMS: 4., SKIRT: 4., UNDER: 4., HORN: 3., PETAL: 1., PETAL2: 1., MOSS: 1., ROCK: 4., FLOW: 2.5, BEACH: 3., TIMBER: 2., FIBRE: 2.})
_h = "Highwater\\"
LOOKS = {**{k: dict(sheet=_h+k, gloss=28, spec=.25, solid="wood") for k in (LEAF, LEAF2, RIMS, SKIRT)}, UNDER: dict(sheet=_h+UNDER, gloss=35, spec=.35, glow=1.3, solid="wood"),
         HORN: dict(sheet=_h+HORN, gloss=60, spec=.6, solid="wood"), **{k: dict(sheet=_h+k, gloss=14, spec=.15, glow=.8, solid="cloth") for k in (PETAL, PETAL2)},
         MOSS: dict(sheet=_h+MOSS, gloss=10, spec=.1, cutout=True, two=True, solid="cloth"), ROCK: dict(sheet=_h+ROCK, gloss=50, spec=.55), FLOW: dict(sheet=_h+FLOW, gloss=90, spec=.7), BEACH: dict(sheet=_h+BEACH, gloss=45, spec=.45),
         TIMBER: dict(sheet="Tsonac\\"+TIMBER, gloss=30, spec=.3, solid="wood"), FIBRE: dict(sheet="Tsonac\\"+FIBRE, gloss=16, spec=.2, solid="wood")}
DARK = {**LOOKS, UNDER: {**LOOKS[UNDER], "glow": .10}}          # the same leaves in the dark of the cavern: at the day's strength their under sides would shine like lava. below.py draws with it, build.py writes it
WOOD = craft.Stock(TIMBER, {**{f"b{i}": (i/8+.004, (i+1)/8-.004) for i in range(7)}, "end": (.879, .996)}, 2.)
ROPE = craft.Stock(FIBRE, fibre.rows(), 2.)
# the horn sheet's rows, from its top: the stalk's skin (its two edges meet), a rib's side, the lip of a rim, a pale vein
ROWS = dict(skin=(0., .5), rib=(.505, .695), lip=(.705, .845), vein=(.855, .995))
HORNS = craft.Stock(HORN, ROWS, 3.)


def beam(M, a, b, w, h, R, col=None, arris=None, **k):
    craft.member(M, a, b, w, h, WOOD, f"b{R.randrange(7)}", arris=arris, col=R.uniform(.7, .95) if col is None else col, seed=R.randrange(999), **k)


def pole(M, a, b, r, R, sides=6, col=None, taper=.85, caps=True):
    """A round pole, its bark off: the grain along it, never quite straight, thicker where a branch was."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    f, x, y = craft.frame(a, b)
    v0 = R.randrange(7)/8+.006
    A = np.linspace(0, math.tau, sides+1)
    k = 2 if L < .7 else 3 if L < 2.2 else 5
    S = np.r_[0, np.sort([(i+R.uniform(-.25, .25))/k for i in range(1, k)]), 1]
    q = r*(1-(1-taper)*S)*np.r_[1, [R.uniform(.93, 1.10) for _ in range(k-1)], 1]
    P = np.array([[a+(b-a)*s+(x*R0+y*R1)*r+(x*math.cos(t)+y*math.sin(t))*w for t in A] for s, w, R0, R1 in zip(S, q, [0, *[R.uniform(-.32, .32) for _ in range(k-1)], 0], [0, *[R.uniform(-.2, .2) for _ in range(k-1)], 0])])
    u = R.random()
    UV = np.array([[(u+L*s/2., 1-(v0+.113*abs(((j/sides*2) % 2)-1))) for j in range(sides+1)] for s in S])
    c = R.uniform(.7, .95) if col is None else col
    M.grid(TIMBER, P, UV, c, True, flip=True)
    if caps:
        for k, n in ((0, -f), (-1, f)):
            ring = P[k, :-1] if k else P[k, :-1][::-1]
            uv = [(.0625+.055*math.cos(t), 1-(.9375+.055*math.sin(t))) for t in A[:-1]]
            if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n < 0:
                ring = ring[::-1]
            M.poly(TIMBER, ring, uv, .85*c)


def spike(M, a, b, r, uv, col):
    """One loose reed: three sides to a point."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = craft.frame(a, b)
    p = [a+(x*math.cos(t)+y*math.sin(t))*r for t in (0, math.tau/3, 2*math.tau/3)]
    for i in range(3):
        q = [p[i], p[(i+1) % 3], b]
        if np.cross(q[1]-q[0], q[2]-q[0]) @ (q[0]+q[1]-2*a) < 0:
            q = [q[1], q[0], q[2]]
        M.tris(FIBRE, q, uv, col)


def mat(M, P, out, R, thick=.034, col=.9, fringe=.14, hem=True, along=None, sides=4):
    """A woven mat over a grid of points (rows down it, columns across): two skins, a rolled hem of twisted reed round it, and along its last row the loose reed
    ends that nobody trimmed. out: which way its outer face looks, a vector or a point's direction for each point."""
    P = np.asarray(P, float)
    v0, v1 = fibre.rows()["mat"]
    wide = (v1-v0)*2.
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]
    folds = [k*wide for k in range(1, int(d[-1]/wide)+1) if d[-1]-k*wide > .02]         # where the picture turns back there is a row of points, or it smears
    at = np.array(sorted([*[q for q in d if all(abs(q-f) > .03 for f in folds) or q in (0, d[-1])], *folds]))
    P = np.stack([np.stack([np.interp(at, d, P[:, j, k]) for k in range(3)], -1) for j in range(P.shape[1])], 1)
    n, m = P.shape[0]-1, P.shape[1]-1
    N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
    if (N*np.asarray(out, float)).sum(-1).mean() < 0:
        N = -N
    d = np.broadcast_to(at[:, None], P.shape[:2])
    w = np.concatenate([np.zeros((n+1, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    UV = np.stack([w/2+R.random(), 1-(v0+(v1-v0)*(.02+.96*np.abs((d/wide+1) % 2-1)))], -1)
    cloud = np.array([[1+.10*math.sin(i*1.7+j*2.3+w[0, -1]*9)+.06*math.sin(j*4.1-i) for j in range(m+1)] for i in range(n+1)])[..., None]
    c = np.asarray(col)*cloud*np.ones(3)
    for s, k in ((1, 1.), (-1, .70)):
        Q = P+N*(s*thick/2)
        flip = np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ (N[0, 0]*s) < 0
        M.grid(FIBRE, Q, UV, c*k, True, flip=flip)
    edge = [*[P[i, 0] for i in range(n+1)], *[P[n, j] for j in range(1, m+1)], *[P[i, m] for i in range(n-1, -1, -1)], *[P[0, j] for j in range(m-1, -1, -1)]]
    if hem:
        craft.rope(M, edge, thick*.80, ROPE, sides=sides, col=.80)
    if fringe:
        down = P[n]-P[n-1]
        L = np.linalg.norm(np.diff(P[n], axis=0), axis=1).sum()
        r0, r1 = fibre.rows()["reed"]
        for _ in range(int(L/.085)):
            t = R.uniform(0, m-.001)
            j = int(t)
            a = P[n, j]+(P[n, j+1]-P[n, j])*(t-j)
            q = unit(down[j])+np.array([R.uniform(-.3, .3), R.uniform(-.3, .3), -.35])
            g, h = R.uniform(r0+.01, r1-.03), R.random()
            spike(M, a-unit(down[j])*.03, a+unit(q)*fringe*R.uniform(.35, 1.3), .008, [(h, 1-g), (h, 1-g-.012), (h+.12, 1-g)], R.uniform(.6, 1.))


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def rand(name):
    return random.Random(name)


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
