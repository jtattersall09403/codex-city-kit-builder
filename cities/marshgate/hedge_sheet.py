"""Marshgate's own three sheets: the hedge's bark, its cut-out leaves, and the mass of leaves behind them. What it shares with the mine is painted in cities/coldbrine/sheet.py."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"kits"/"core"))
from sheets import cliff, leaf  # noqa: E402
from sheets.field import N, develop, ease, mix, noise  # noqa: E402


A = lambda *c: np.array(c, "f4")


def out(C, h, s, metres, kind, depth=1., a=None, g=None):
    s = np.broadcast_to(np.asarray(s, "f4"), (N, N)).copy()
    return (*develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), s, metres, kind, depth), metres, a, g)


def bark(seed=81):
    """2 m each way, the grain along v."""
    warp = noise(seed, 2, 14, 1.4, 2.5)
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    X = x+.022*warp
    h = np.zeros((N, N), "f4")
    g = np.random.default_rng(seed)
    for f, amp in ((7, 1.), (15, .62), (33, .34)):                                       # ridges that part and meet: a comb whose phase wanders along the grain
        ph = .55*noise(seed+f, 1, 9, 1.2, 3.)+.14*noise(seed+f+1, 6, 60, 1.1, 3.)
        h += amp*(1-np.abs(np.sin(math.pi*(f*X+ph))))**1.4*(.6+.4*ease(noise(seed+f+2, 2, 16, 1.2), -1, 1))
    rings = noise(seed+60, 20, 220, .7, .3)                                           # the cross cracks that every old root has
    crack = ease(rings+.4*noise(seed+61, 8, 60), 1.4, 2.3)
    fine = noise(seed+3, 60, 900, .5, 4.)
    L, H = cliff.scan('bark_willow', 200)
    h = h+.22*np.clip(H, -2.5, 2.5)
    ridge = ease(h, .25, 1.5)
    pore = ease(noise(seed+5, 60, 220, .2), 2.6, 3.0)
    H = .030*h-.008*crack+.0009*fine+.0025*pore
    C = mix(A(.012, .009, .008), A(.150, .112, .084), ridge**1.5)
    C = C*np.clip(L, .3, 2.2)[..., None]**.7
    C = C*(1+.18*fine+.22*noise(seed+8, 2, 12, 1.4))[..., None]
    C = mix(C, A(.21, .165, .125), .18*ease(h, 1.2, 2.2))
    green = ease(noise(seed+9, 3, 50, 1.2)+.5*ridge, 1.1, 2.3)
    C = mix(C, A(.060, .078, .028), .35*green)
    C = mix(C, A(.20, .20, .165), .5*ease(noise(seed+11, 8, 130, .9)+.3*ridge, 2.1, 2.7))
    C = mix(C, A(.012, .010, .008), .7*crack)
    return out(C, H, np.clip(.35+.35*(1-ridge)+.1*fine-.2*green, .05, 1), 2., "wood", .5)


def cut():
    from stock import CELLS
    c, h, s, m, a = leaf.leaf(leaf.Leaf(low=(26, 42, 22), high=(96, 118, 56), stem=(52, 40, 30), tip=(132, 120, 58), broad=1.25, full=1.25, dry=.10, flowers=0., plants=CELLS, size=1.55, form="lance", seed=12), n=1024)
    return c, h, s, m, a, None


def mass(seed=61, k=2048, metres=3.):
    """Leaf on leaf, sixteen thousand of them, from the dark in to the light out; no seam."""
    g = np.random.default_rng(seed)
    I, D = Image.new("RGB", (k, k), (8, 11, 7)), Image.new("L", (k, k), 0)
    di, dd = ImageDraw.Draw(I), ImageDraw.Draw(D)
    lo, hi = np.array((16, 26, 15.)), np.array((90, 110, 54.))
    n = 11000
    clump = noise(seed, 3, 26, 1.1)
    t = np.array((0, .15, .4, .7, 1.))
    w = np.array((.1, .75, 1., .62, 0))
    for q in range(n):
        z = q/n
        x, y = g.random(2)*k
        z = np.clip(z+.16*clump[int(y*N/k) % N, int(x*N/k) % N], 0, 1)
        L = g.uniform(.09, .15)/metres*k
        W = L*g.uniform(.17, .24)
        a = g.normal(math.pi/2, .95)
        bend = g.uniform(-.5, .5)
        an = a+bend*t
        cx, cy = np.cumsum(np.r_[0, np.diff(t)*np.cos(an[1:])])*L, np.cumsum(np.r_[0, np.diff(t)*np.sin(an[1:])])*L
        nx, ny = -np.sin(an)*w*W, np.cos(an)*w*W
        c = (lo+(hi-lo)*z**1.7)*g.uniform(.82, 1.15)
        if g.random() < .05:
            c = np.array((118, 104, 44))*(.35+.6*z)
        for ox in ((0, k, -k) if x < L or x > k-L else (0,)):
            for oy in ((0, k, -k) if y < L or y > k-L else (0,)):
                for sgn, f in ((1, 1.13), (-1, .86)):                                    # a lit half and a dark one
                    P = [*zip(x+ox+cx, y+oy+cy), *zip((x+ox+cx+sgn*nx)[::-1], (y+oy+cy+sgn*ny)[::-1])]
                    di.polygon(P, fill=tuple(int(v) for v in np.clip(c*f, 0, 255)))
                    dd.polygon(P, fill=int(30+215*z+sgn*7))
                di.line([*zip(x+ox+cx, y+oy+cy)], fill=tuple(int(v) for v in np.clip(c*1.4, 0, 255)), width=1)
    c = (np.asarray(I, "f4")/255)**2.2
    z = np.asarray(D, "f4")/255
    return out(c, .035*z, .12+.25*z, metres, "wood", .5)


OWN = dict(MgBark=bark, MgLeaf=cut, MgMass=mass)
