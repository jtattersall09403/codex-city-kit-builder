"""Split planks and a hand rope from leaf to leaf, all in the place's metres."""
import math

import numpy as np

import leaves
from stock import ROPE, WOOD, beam, mesh, pole, rand, unit
from lite import craft

PAIRS = (("12", 1.25, 1), ("23", 1.25, 1), ("45", 1.15, 1), ("56", 1.15, 2), ("67", 1.2, 1), ("78", 1.15, 2), ("89", 1.3, 1))
Z = np.array([0, 0, 1.])


def ends(k):
    """Where a crossing begins and ends: a point on each deck, half a metre in from the edge."""
    a, b = int(k[0]), int(k[1])
    if 2 in (a, b):       # the ramp's two shoulders, across the rims it leans on
        o = a if b == 2 else b
        s = -1 if o == 1 else 1
        p = leaves.on(2, s*4.35, -5.75)
        c = np.array(leaves.AT[o])
        v = unit(p[:2]-c)
        edge = float(leaves.make(o).radius(np.array(math.atan2(v[1], v[0]))))
        q = np.array([*(c+v*(edge-.14)), leaves.DECK+.05])       # it lies on the upper leaf's lip, not in the middle of its deck: a board that slopes from further in goes through the lip
        p = leaves.on(2, s*3.75, -5.05, .10)
        return (q, p) if a == o else (p, q)
    deg = leaves.toward(a, b)
    p = leaves.rim(a, deg, .985 if b == 9 else .93, .05 if b == 9 else 0.)
    if b == 9:
        q = leaves.rim(9, leaves.LEAN[9][0]+180, .90, .10)
    else:
        q = leaves.rim(b, deg+180, .93)
    return p, q


def crossing(k, wide, ropes):
    M, R = mesh.Mesh(), rand("highwater planks "+k)
    p, q = ends(k)
    d = q-p
    n = 3
    f = unit(d)
    s = unit(np.cross(f, Z))
    up = np.cross(s, f)
    w = wide/n
    for i in range(n):
        o = s*((i-(n-1)/2)*w+R.uniform(-.015, .015))
        a, b = p+o-f*R.uniform(.05, .45), q+o+f*R.uniform(.05, .45)
        beam(M, a+up*.055, b+up*(.055+R.uniform(-.01, .01)), w-.03, .075, R, arris=.012, up=tuple(up), taper=R.uniform(.88, 1.05))
    for t in (.10, .90) if np.linalg.norm(d) < 4.5 else (.07, .5, .93):       # a pole under them, tied to each
        c = p+d*t-up*.035
        pole(M, c-s*(wide/2+.16), c+s*(wide/2+.14), .055, R)
        for i in (0, n-1):
            o = c+s*((i-(n-1)/2)*w)
            craft.turns(M, o+up*.055, f, w+.02, .23, 3, .014, ROPE, up=tuple(up))
    M.hull([x+s*y*wide/2+up*z for x in (p-f*.1, q+f*.1) for y in (-1, 1) for z in (-.12, .09)])
    # the hand rope, from a knot on one rim to a knot on the next
    for e in ((1,) if ropes == 1 else (1, -1)):
        a, b = p-f*.35+s*e*(wide/2+.42), q+f*.35+s*e*(wide/2+.42)
        for x in (a, b):
            pole(M, x-Z*.25, x+Z*1.02, .05, R, 6)
            craft.lashing(M, x+Z*.93, Z, .080, .080, 4, .017, ROPE)
        L = craft.sag(a+Z*.93, b+Z*.93, .06*np.linalg.norm(b-a)/2, 10)
        craft.rope(M, L, .020, ROPE, sides=5)
    return M


def pieces():
    return {f"Planks{k}": crossing(k, w, r) for k, w, r in PAIRS}
