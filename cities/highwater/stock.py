"""Highwater's materials. Metres everywhere.

Sheets of its own: HigLeaf and HigLeafB (the leaf from above, eight panes that differ), HigRim (its edge turned up, three rows), HigUnder (the leaf from below, with a low red glow: the sun through it), HigHorn (stalk, ribs,
lips: rows), HigPetal (the dried flower), HigMoss (cut out), HigRock (water-worn stone). Shared with Ysan and Tsonac: YsaFibre, TsoIn_timber.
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

LEAF, LEAF2, RIMS, UNDER, HORN, PETAL, MOSS, ROCK, TIMBER, FIBRE = ("HigLeaf", "HigLeafB", "HigRim", "HigUnder", "HigHorn", "HigPetal", "HigMoss", "HigRock", "TsoIn_timber", "YsaFibre")
OWN = (LEAF, LEAF2, RIMS, UNDER, HORN, PETAL, MOSS, ROCK)
mesh.TILE.update({LEAF: 4., LEAF2: 4., RIMS: 4., UNDER: 4., HORN: 3., PETAL: 1., MOSS: 1., ROCK: 4., TIMBER: 2., FIBRE: 2.})
_h = "Highwater\\"
LOOKS = {**{k: dict(sheet=_h+k, gloss=28, spec=.25, solid="wood") for k in (LEAF, LEAF2, RIMS)}, UNDER: dict(sheet=_h+UNDER, gloss=35, spec=.35, glow=.8, solid="wood"),
         HORN: dict(sheet=_h+HORN, gloss=60, spec=.6, solid="wood"), PETAL: dict(sheet=_h+PETAL, gloss=14, spec=.15, glow=.8, solid="cloth"),
         MOSS: dict(sheet=_h+MOSS, gloss=10, spec=.1, cutout=True, two=True, solid="cloth"), ROCK: dict(sheet=_h+ROCK, gloss=50, spec=.55),
         TIMBER: dict(sheet="Tsonac\\"+TIMBER, gloss=30, spec=.3, solid="wood"), FIBRE: dict(sheet="Tsonac\\"+FIBRE, gloss=16, spec=.2, solid="wood")}
WOOD = craft.Stock(TIMBER, {**{f"b{i}": (i/8+.004, (i+1)/8-.004) for i in range(7)}, "end": (.879, .996)}, 2.)
ROPE = craft.Stock(FIBRE, fibre.rows(), 2.)
# the horn sheet's rows, from its top: the stalk's skin (its two edges meet), a rib's side, the lip of a rim, a pale vein
ROWS = dict(skin=(0., .5), rib=(.505, .695), lip=(.705, .845), vein=(.855, .995))
HORNS = craft.Stock(HORN, ROWS, 3.)


def beam(M, a, b, w, h, R, col=None, arris=None, **k):
    craft.member(M, a, b, w, h, WOOD, f"b{R.randrange(7)}", arris=arris, col=R.uniform(.7, .95) if col is None else col, seed=R.randrange(999), **k)


def pole(M, a, b, r, R, sides=6, col=None, taper=.85, caps=True):
    """A round pole, its bark off: the grain along it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    f, x, y = craft.frame(a, b)
    v0 = R.randrange(7)/8+.006
    A = np.linspace(0, math.tau, sides+1)
    P = np.array([[c+(x*math.cos(t)+y*math.sin(t))*q for t in A] for c, q in ((a, r), ((a+b)/2+x*R.uniform(-.3, .3)*r, r*(1+taper)/2), (b, r*taper))])
    u = R.random()
    UV = np.array([[(u+L/2*i/2., 1-(v0+.113*abs(((j/sides*2) % 2)-1))) for j in range(sides+1)] for i in range(3)])
    c = R.uniform(.7, .95) if col is None else col
    M.grid(TIMBER, P, UV, c, True, flip=True)
    if caps:
        for k, n in ((0, -f), (2, f)):
            ring = P[k, :-1] if k else P[k, :-1][::-1]
            uv = [(.0625+.055*math.cos(t), 1-(.9375+.055*math.sin(t))) for t in A[:-1]]
            if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n < 0:
                ring = ring[::-1]
            M.poly(TIMBER, ring, uv, .85*c)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def rand(name):
    return random.Random(name)


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
