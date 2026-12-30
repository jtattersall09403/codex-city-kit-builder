"""What the five scenes share: the kit, the green round them and a few hands to put things down."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]/"kits"/"argonian-stilt-reed"
sys.path[:0] = [p for p in (str(HERE), str(KIT)) if p not in sys.path]
import bone, burnt, frame, gear, house, old, ship, water  # noqa: E401,E402
from assemble import Site, grid  # noqa: E402
from house import Door, House, Win, back, inside, leaf, outside, round_, smokecap, square  # noqa: E402
from stock import *  # noqa: F403,E402
from stock import (ARCHON, BEAST, BURNER, COAST, DARK, DYES, GOODS, IRON, NAGA, OUTLAW, REED, RIVER, SOUL, SPIKE, WOOD, Z, V, Mesh, beasts, chance, cover, craft, mesh, parts, unit, wares, works)  # noqa: E402

HERE = Path(__file__).resolve().parent          # the kit's own HERE came in with its names
many = lambda fs: (lambda m: ([f(m) for f in fs], m)[1])(mesh.Mesh())


def green(s, ground, box, n, seed, keep=(), tall=((8, 13), (.5, 1.5)), trees=.18, reach=None, kinds=("tree", "leafy", "leafy", "fern")):
    """Trees, broad leaves, ferns and reeds on the real ground: the game's own plants, said as rows. keep: boxes they stay out of."""
    R = chance(("green", s.name, seed))
    x0, y0, x1, y1 = box
    k = 0
    for _ in range(n*30):
        if k >= n:
            break
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        z = float(ground(x, y))
        if any(a < x < c and b < y < d for a, b, c, d in keep) or z < -.55:
            continue
        wet = z < .35
        kind = kinds[2] if wet else kinds[0] if R.random() < trees else R.choice(kinds[1:2]+kinds[3:4])
        h = R.uniform(1.4, 2.3) if wet else min(13., R.uniform(*tall[0])) if kind == "tree" else R.uniform(*tall[1])
        h = max(h, dict(fern=.5, leafy=.7).get(kind, h)) if kind != "fern" else min(max(h, .5), 1.3)
        s.plant(kind, (x, y, z-.03), round(h, 2), "swamp trees and wet ground round the place" if kind == "tree" else "where nobody treads", R.uniform(0, 6.28))
        k += 1


def stockof(h):
    """A people whose hide is this house's own."""
    from dataclasses import replace
    return replace(h.who, wall=h.wall or h.who.wall)


def COPPER_():
    from stock import COPPER
    return COPPER
