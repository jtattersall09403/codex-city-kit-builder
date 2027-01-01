"""What the five scenes share: the kit, the green round them and a few hands to put things down."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]/"kits"/"argonian-stilt-reed"
sys.path[:0] = [p for p in (str(HERE), str(KIT)) if p not in sys.path]
import bone, burnt, frame, gear, house, old, riverside, ship, water  # noqa: E401,E402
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


def jungle(s, ground, keep, seed, mid=(0, 0), r=64, trees=95, low=150, wade=-.95, near=16., clear=(), tall=(13, 22)):
    """The marsh forest close behind a scene: great trees (some with their feet in the water), palms, and an understorey of broad leaves, thickest nearest the scene.
    keep: boxes it stays out of. clear: wedges (x0, y0, x1, y1) that a view looks down, where only low things grow. wade: how deep a tree may stand."""
    R = chance(("jungle", s.name, seed))
    off = lambda x, y: min(math.hypot(max(a-x, 0, x-c), max(b-y, 0, y-d)) for a, b, c, d in keep)
    stood = []
    import scenes          # nothing tall stands in a view's way
    o = scenes.AT[s.name]
    looks = [((v["eye"][0]-o[0], v["eye"][1]-o[1]), (v["look"][0]-o[0], v["look"][1]-o[1])) for q in scenes.S if q["centre"] == [*o] for v in q["views"] if "room" not in v]

    def blocks(x, y, apart):
        for e, l in looks:
            L = max(math.dist(e, l), 1e-6)
            u = ((l[0]-e[0])/L, (l[1]-e[1])/L)
            t = (x-e[0])*u[0]+(y-e[1])*u[1]
            c = abs((x-e[0])*u[1]-(y-e[1])*u[0])
            if apart > 2 and math.dist((x, y), e) < 9:
                return True
            if -4 < t < L and c < (5. if apart > 2 else 1.6)+.42*max(t, 0)*(apart > 2):
                return True
        return False

    def spot(lo, hi, apart, pull):
        for _ in range(400):
            a, q = R.uniform(0, 6.283), r*math.sqrt(R.random())
            x, y = mid[0]+q*math.cos(a), mid[1]+q*math.sin(a)
            z, d = float(ground(np.clip(x, -46, 46), np.clip(y, -46, 46))), off(x, y)
            if d < apart*.45 or not lo < z < hi or R.random() > math.exp(-d/pull)+.10 or (apart > 2 and any(a_ < x < c and b < y < d_ for a_, b, c, d_ in clear)) or any(math.dist((x, y), q_) < apart for q_ in stood) or blocks(x, y, apart):
                continue
            return x, y, z, d
    for k in range(trees):
        t = spot(wade, 9, 3.4, near)
        if t is None:
            break
        x, y, z, d = t
        stood.append((x, y))
        kind = R.choice(["mangrove tree", "tree", "tree", "tree"]) if z < .3 else R.choice(["tree", "tree", "tree", "slim", "tallpalm"])
        s.plant(kind, (x, y, z-.15), round(R.uniform(*tall)*(.62 if kind == "tallpalm" else .8 if kind == "slim" else 1.)*(.75 if d < 5 else 1.), 2), "the swamp forest", R.uniform(0, 6.28))
    stood.clear()
    for k in range(low):
        t = spot(-.35, 9, .8, near*.6)
        if t is None:
            break
        x, y, z, d = t
        stood.append((x, y))
        kind = "reed" if z < .15 else R.choice(["leafy", "fern", "fern", "banana", "palm", "shrub", "leafy"])
        s.plant(kind, (x, y, z-.04), round(R.uniform(*dict(reed=(1.5, 2.6), leafy=(.9, 1.9), fern=(.7, 1.4), banana=(2.4, 4.2), palm=(1.6, 2.8), shrub=(1.2, 2.4))[kind]), 2), "where nobody treads", R.uniform(0, 6.28))


def stockof(h):
    """A people whose hide is this house's own."""
    from dataclasses import replace
    return replace(h.who, wall=h.wall or h.who.wall)


def COPPER_():
    from stock import COPPER
    return COPPER
