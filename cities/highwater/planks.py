"""Split planks and a hand rope from leaf to leaf, all in the place's metres."""
import math

import numpy as np

import leaves
from stock import ROPE, WOOD, beam, mesh, pole, rand, unit
from lite import craft

PAIRS = (("12", 1.25, 2), ("23", 1.25, 2), ("45", 1.15, 2), ("56", 1.15, 2), ("67", 1.2, 2), ("78", 1.15, 2), ("89", 1.3, 2))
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


def above(n, P):
    """How far a point stands over leaf n's skin."""
    L = leaves.make(n)
    q = leaves.lean(n).T @ (np.asarray(P)-np.array([*leaves.AT[n], leaves.MID.get(n, leaves.DECK)]))
    return float(q[2]-L.deck(q[:2]))


def crossing(k, wide, ropes):
    k0 = k
    M, R = mesh.Mesh(), rand("highwater planks "+k)
    p, q = ends(k)
    d = q-p
    n = 5
    f = unit(d)
    s = unit(np.cross(f, Z))
    up = np.cross(s, f)
    w = wide/n
    cut = np.array([R.uniform(.7, 1.3) for _ in range(n)])       # split boards, no two of one width
    cut = np.r_[0, np.cumsum(cut)]/cut.sum()*wide-wide/2
    for i in range(n):
        o = s*(cut[i]+cut[i+1])/2
        a, b = p+o-f*R.uniform(.34, .52), q+o+f*R.uniform(.34, .52)          # every board past the log that carries it
        beam(M, a+up*(.055+R.uniform(-.008, .008)), b+up*(.055+R.uniform(-.01, .01)), cut[i+1]-cut[i]-.022, .07, R, arris=.012, up=tuple(up), taper=R.uniform(.90, 1.02), col=R.uniform(.62, .98))
    long = np.linalg.norm(d)
    for t in np.linspace(.14, .86, max(2, round(long/1.1))):       # cleats across the top: a foothold when it is wet, tied down at both ends
        c = p+d*t+up*(.055+.035+.018)
        x = R.uniform(-.03, .03)
        pole(M, c-s*(wide/2+.05)+f*x, c+s*(wide/2+.05)-f*x, .030, R, 5)
        for k in (-1, 1):
            craft.turns(M, c+s*(cut[1 if k < 0 else n-1])-up*.030, s, .080, .125, 2, .012, ROPE, up=tuple(up))       # down through the gap between two boards, round both, and up again
    for t in (.10, .90) if np.linalg.norm(d) < 4.5 else (.07, .5, .93):       # a pole under them, tied to each
        c = p+d*t-up*.035
        pole(M, c-s*(wide/2+.16), c+s*(wide/2+.14), .055, R)
        for i in (0, n-1):
            o = c+s*(cut[i]+cut[i+1])/2
            craft.turns(M, o+up*.017, f, cut[i+1]-cut[i]+.004, .215, 2, .013, ROPE, up=tuple(up))
    for e, v, n_ in ((p, -f, int(k0[0])), (q, f, int(k0[1]))):       # a log on the leaf carries the boards' ends: they are tied down to it, and pegs through the leaf hold it
        top = e+v*.22+up*(.055-.036)
        ends_ = [top+s*x for x in (-(wide/2+.12), wide/2+.10)]
        gap = np.mean([above(n_, x) for x in ends_])
        r_ = float(np.clip(gap/2, .045, .085))
        rows = max(1, math.ceil((gap-2*r_)/(2*r_)-.25)+1)            # where the leaf falls away, logs on logs
        for i in range(rows):
            h = up*(r_+(i*2*r_ if rows > 1 else 0))
            pole(M, ends_[0]-h+v*.012*i, ends_[1]-h-v*.02*i, r_*1.02, R, 7)
        for i in (0, 2, 4):
            o = top+s*(cut[i]+cut[i+1])/2-up*r_
            craft.turns(M, o+up*.038, f, cut[i+1]-cut[i]+.004, .082+2*r_, 2, .013, ROPE, up=tuple(up))
        for x in ends_:
            c = x+v*(r_+.045)+(top-x)*.12
            pole(M, c-up*(gap+.30), c+up*.10, .030, R, 6)
            craft.lashing(M, c-up*.02, up, .062, .062, 2, .014, ROPE, sides=8)
    M.hull([x+s*y*wide/2+up*z for x in (p-f*.1, q+f*.1) for y in (-1, 1) for z in (-.12, .09)])
    # the hand rope, from a knot on one rim to a knot on the next
    for e in ((1,) if ropes == 1 else (1, -1)):
        a, b = p-f*.35+s*e*(wide/2+.42), q+f*.35+s*e*(wide/2+.42)
        for x in (a, b):
            pole(M, x-Z*.25, x+Z*1.02, .05, R, 6)
            craft.lashing(M, x+Z*.93, Z, .080, .080, 3, .019, ROPE, sides=8)
        L = craft.sag(a+Z*.93, b+Z*.93, .115*np.linalg.norm(b-a)/2*R.uniform(.8, 1.2), 10)
        craft.rope(M, L, .024, ROPE, sides=5)
    return M


def pieces():
    return {f"Planks{k}": crossing(k, w, r) for k, w, r in PAIRS}
