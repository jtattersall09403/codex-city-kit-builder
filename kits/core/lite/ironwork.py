"""Smith's work laid on other work: straps with their rivets, strap hinges, rings. For lamps and grilles see tools/ironwork_proof.py.

    I = craft.Stock('metal', metal.rows(0), metal.METRES, 'iron', whole=metal.EDGED)
    ironwork.hinge(m, a, b, (0, -1, 0), .07, .04, I, TIP, rivets=(I, 'worn', .008, .16))

What makes it read as metal and not as paint: it has a thickness that shows (5 to 8 mm on a door, 12 to 18 on a crane); its
edges are the brightest thing on it, from the sheet's own `strap` row; every rivet stands on it and is polished; and it ends in
a shape its smith chose. That last one is the city's own, so `tip` is an argument and there is no default.
"""
import math
import numpy as np
from . import craft, hoist
from .craft import unit


def strap(m, a, b, normal, w0, w1, stock, tip=None, thick=.006, row='strap', rivets=None, sides=8, col=1.):
    """A flat bar from a to b lying on a face, w0 wide at a and w1 at b. a and b are on the face itself.

    tip: outline (along the strap, across) of its far end, convex, in metres. rivets: (stock, row, radius, spacing)."""
    a, b, n = np.asarray(a, float), np.asarray(b, float), unit(normal)
    f = unit(b - a)
    y = np.cross(n, f)
    L, k = np.linalg.norm(b - a), stock.metres
    u0 = craft._chance(1, a).random()
    e = min(.35 * thick, .003)
    top = lambda t, s, i=0.: a + f * L * t + y * s * ((w0 + (w1 - w0) * t) / 2 - i) + n * thick
    u = lambda t: u0 + L * t / k
    v = lambda t: float(stock.v(row, t))
    craft._quad(m, stock.mat, [top(0, -1, e), top(1, -1, e), top(1, 1, e), top(0, 1, e)], [(u(0), v(.97)), (u(1), v(.97)), (u(1), v(.03)), (u(0), v(.03))], col, [n] * 4)
    for s in (-1, 1):                                       # the edge, rounded by its normals and seated in the work
        A, B = top(0, s, e), top(1, s, e)
        d = y * s * e - n * (thick + .002)
        t0, t1 = (.97, 1.) if s < 0 else (.03, 0.)
        craft._quad(m, stock.mat, [A, B, B + d, A + d], [(u(0), v(t0)), (u(1), v(t0)), (u(1), v(t1)), (u(0), v(t1))], col, [n, n, unit(y * s + n * .3), unit(y * s + n * .3)])
    if tip is not None:
        O = [(p, q) for p, q in tip]
        hoist.plate(m, b + n * thick * .5, n, [(q, p) for p, q in O], thick, stock, 'plate', up=f, col=col)
    if rivets:
        s2, r2, r, gap = rivets
        c = max(2, round(L / gap) + 1)
        for i in range(c):
            t = (.5 + i) / c
            p = a + f * L * t + n * thick
            craft.pin(m, p - n * .01, p, r, s2, r2, sides, (False, True), 1.5, col)


def hinge(m, a, b, normal, w0, w1, stock, tip, knuckle=.016, thick=.006, rivets=None, col=1.):
    """A strap hinge: the strap on the leaf, its rolled eye and the pin it turns on at a."""
    a, b, n = np.asarray(a, float), np.asarray(b, float), unit(normal)
    f = unit(b - a)
    y = np.cross(n, f)
    strap(m, a, b, n, w0, w1, stock, tip, thick, rivets=rivets, col=col)
    c = a - f * knuckle * .6 + n * (thick * .5)
    for lo, hi, r in ((-.5, -.18, 1.), (-.16, .16, 1.06), (.18, .5, 1.)):               # three leaves on one pin
        craft.turned(m, c + y * w0 * lo, y, [(0, knuckle * .82), (.002, knuckle * r), (w0 * (hi - lo) - .002, knuckle * r), (w0 * (hi - lo), knuckle * .82)], stock, 'bar', 10, col)
    craft.turned(m, c - y * (w0 * .5 + .010), y, [(0, .003), (.004, knuckle * .7), (.010, knuckle * .75)], stock, 'worn', 8, col, cap=False)
    craft.turned(m, c + y * w0 * .5, y, [(0, knuckle * .75), (.006, knuckle * .7), (.012, .003)], stock, 'worn', 8, col, cap=False)


def ring(m, at, normal, R, bar, stock, row='bar', down=(0, 0, -1), sides=16, col=1.):
    """A drop ring lying against a face, hung at `at`. Its own thickness casts its shadow."""
    at, n = np.asarray(at, float), unit(normal)
    d = unit(np.asarray(down, float) - n * (n @ np.asarray(down, float)))
    x = np.cross(d, n)
    c = at + d * R + n * bar * 1.1
    P, U = [], []
    A = np.linspace(0, math.tau, sides + 1)
    for z in range(6):
        t = z * math.tau / 5
        P.append([c + (d * math.cos(q) + x * math.sin(q)) * (R + bar * math.cos(t)) + n * bar * math.sin(t) for q in A])
        U.append([(q * R / stock.metres, float(stock.v(row, z / 5))) for q in A])
    m.grid(stock.mat, P, U, col, True, flip=True)
