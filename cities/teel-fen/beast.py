"""The first thing the tree ever made: a horse, as somebody who had never seen one was told about it.

It lies on its right side, 22 metres from rump to neck along y, its back to the east (+x), its belly open to the west (-x). Five legs, no two
alike. No head: a round hole at its north end. It is a shell with the marsh for its floor, and it stands on ground made level at 0.
"""
import math

import numpy as np
from scipy.spatial import ConvexHull  # noqa: F401

from stock import STRAND, Body, V, mesh, tube, unit

HALF = 10.6
WALL = .34
NECK = (10.15, 1.18, 1.30)            # where the hole is along y, the height of its middle, its radius
FLOOR = 0.
S0 = np.array([-10.6, -9.6, -7.6, -4.5, -1., 2.5, 5.5, 8., 9.6, 10.6])
WX = np.array([.6, 1.65, 2.35, 2.45, 2.20, 2.25, 2.55, 2.45, 1.95, 1.62])       # half its depth, east to west
WZ = np.array([.7, 1.85, 2.70, 2.82, 2.50, 2.45, 2.85, 2.60, 1.95, 1.62])       # half its height
CZ = np.array([1.1, 1.55, 2.00, 2.12, 1.95, 1.90, 2.15, 1.95, 1.45, 1.20])
CX = np.array([.5, .30, .10, 0, .15, .15, 0, .05, .10, .10])

LEGS = [        # from the body out to the end, and how thick; the end's kind
    ([(-.6, -8.3, 1.2), (-2.3, -8.5, 1.05), (-4.1, -8.9, .62), (-5.6, -8.5, .55), (-6.6, -8.7, .42)], (1.0, .62, .50, .46, .55), "hoof"),
    ([(-.5, -6.4, 3.9), (-2.4, -6.7, 4.0), (-4.1, -6.1, 4.25), (-5.3, -6.6, 4.55), (-6.4, -6.3, 4.15)], (1.0, .60, .52, .42, .40), "fingers"),
    ([(-.6, -.6, 3.75), (-2.3, -.5, 3.35), (-3.5, -.2, 2.3), (-3.9, -.5, 1.0), (-3.9, -.5, -.1)], (.95, .56, .55, .50, .62), "post"),
    ([(-.6, 5.1, 3.9), (-2.4, 5.2, 4.1), (-4.4, 4.5, 4.2), (-5.4, 5.3, 3.8), (-6.8, 5.2, 4.5)], (1.0, .60, .46, .50, .42), "stump"),
    ([(-.6, 7.4, 1.3), (-2.4, 7.5, 1.2), (-4.0, 7.9, .85), (-4.9, 7.0, .60), (-6.0, 7.4, .40)], (1.0, .62, .55, .46, .46), "hoof")]


def section(y):
    f = lambda A: np.interp(y, S0, A)
    return f(CX), f(CZ), f(WX), f(WZ)


def barrel(Q, off=0.):
    """Metres from the body's outer face, `off` inside it."""
    def g(Q):
        y = Q[:, 1]
        cx, cz, a, b = section(y)
        if off <= 0:          # its ribs press out through the back, and the skin has sunk between them
            t = np.arctan2(Q[:, 2]-cz, Q[:, 0]-cx)
            w = np.clip(np.cos((t-.35)/1.45*math.pi/2), 0, 1)*(abs(t-.35) < 1.45)*np.clip((9.2-abs(y))/1.2, 0, 1)
            rib = .5+.5*np.cos((y+.30*np.sin(t*2.2)+.12*np.sin(y*1.7))*2*math.pi/1.62)
            out = w*(.36*rib**1.6-.05)
            a, b = a+out, b+out
        a, b = np.maximum(a-off, .05), np.maximum(b-off, .05)
        side = (np.sqrt(((Q[:, 0]-cx)/a)**2+((Q[:, 2]-cz)/b)**2)-1)*np.minimum(a, b)
        return side
    d = g(Q)
    ends = np.maximum(-HALF+off-Q[:, 1], Q[:, 1]-(HALF+.0))
    k = .5
    h = np.maximum(k-abs(d-ends), 0)/k
    return np.maximum(d, ends)+h*h*k/4


def belly(Q):
    """What is open to the west, between the legs: from a step over the mud to well over a head."""
    y, z = Q[:, 1], Q[:, 2]
    top = 2.75+.25*np.sin(y*.55+.6)
    d = np.stack([abs(y+.4)-6.9, z-top, Q[:, 0]+np.where(z < 1.6, .45, 1.0)], 1)+.7
    return np.linalg.norm(np.maximum(d, 0), axis=1)+np.minimum(d.max(1), 0)-.7


def body():
    B = Body(11)
    B.add(barrel, 0)
    B.cut(lambda Q: barrel(Q, WALL), .10)
    B.cut(belly, .22)
    legs = []
    for P, R, _ in LEGS:       # joined to the shell from outside: nothing of a leg shows within
        L = Body(1).limb(P, R, 0, n=10)
        B.add(lambda Q, L=L: np.maximum(L.near(Q)[0], -barrel(Q, WALL-.02)), .55)
        B.limbs.append(L)
        legs.append(L)
    B.cut(lambda Q: np.maximum(np.hypot(Q[:, 0]-CX[-1], Q[:, 2]-NECK[1])-NECK[2], 8.8-Q[:, 1]), .15)
    return B, legs


def ring(B, y, th, off):
    cx, cz, a, b = section(y)
    return np.stack([cx+(a+off)*np.cos(th), np.broadcast_to(y, np.shape(th)), cz+(b+off)*np.sin(th)], -1)


def near(step=.105, faces=5180, dress=True):
    M = mesh.Mesh()
    B, legs = body()
    axis = Body(2).limb([(0, -11, 2), (0, 11, 2)], [2.4, 2.4], n=2)
    axis.k = 0
    lo, hi = (-7.6, -11.2, -.5), (3.2, 11.4, 6.9)
    B.skin(M, step, faces, STRAND, 1., limbs=legs+[axis], lo=lo, hi=hi, agg=5, keep=lambda c: c[:, 2] > -.42)
    if not dress:
        return M, B
    g = np.random.default_rng(3)
    # the long roots of its back
    for i in range(5):
        a = -.5+i*.62+g.uniform(-.08, .08)
        y = np.linspace(-10.2+g.uniform(0, 2.4), 10.-g.uniform(0, 2.6), 15)
        B.wrap(M, np.array([ring(B, q, t, .03) for q, t in zip(y, a+.24*np.sin(y*.42+i*1.7))]), g.uniform(.12, .19), .4, STRAND, g.uniform(.82, 1.05), ease=3)
    for i in range(11):          # its ribs, seen from outside: a root over the crest of each
        y = (i-5)*1.62
        t = np.linspace(-.72+.2*math.sin(i*1.9), 1.62+.18*math.sin(i*2.7), 9)
        B.wrap(M, np.array([ring(B, y-.30*math.sin(q*2.2), q, .05) for q in t]), g.uniform(.15, .23), .3, STRAND, g.uniform(.9, 1.12), ease=1, foot=.4)
    spine(M, B)
    # ribs, inside
    for i, y in enumerate(np.linspace(-8.2, 8.2, 11)):
        t = np.linspace(-1.08, (2.25 if abs(y+.4) > 7.4 else 1.62)+.12*math.sin(i*2.1), 9)
        P = np.array([ring(B, y+.25*math.sin(q*2+i), q, -WALL-.02) for q in t])
        B.lay(M, P, g.uniform(.09, .15), .6, STRAND, g.uniform(.75, .95), 4, .35)
    for L in legs:
        for k in range(2):
            B.strand(M, L, turn=g.uniform(0, 6.3), twist=g.uniform(-.5, .5), r=g.uniform(.09, .13), n=9, tip=.6, wander=.3, span=(.34, 1))
    ends(M, legs)
    # the lip of the neck, and what it has for a tail
    for i in range(12):
        t = 2*math.pi*i/12+g.uniform(-.12, .12)
        c = V(CX[-1], 10.45, NECK[1])
        d = V(math.cos(t), 0, math.sin(t))
        if c[2]+d[2]*1.5 < .1:
            continue
        L = g.uniform(.25, .62)
        tube(M, [c+d*1.42-(0, .35, 0), c+d*1.52+(0, .10, 0), c+d*(1.66+.2*L)+(0, L*.6, 0), c+d*(1.62+.55*L)+(0, L, 0)], [.17, .15, .11, .06], 5, STRAND, .95)
    for i in range(6):
        x = .3+(i-2.5)*.22
        P = [(x*.6, -10.1, 1.5), (x, -10.75, 1.45), (x*1.6, -11.6, 1.05+.1*(i % 3)), (x*2.1, -12.5, .35), (x*2.4+.2*(i % 2), -13.2, -.25)]
        tube(M, P, [.20, .17, .13, .09, .05], 5, STRAND, g.uniform(.82, 1.))
    collide(M, legs)
    return M, B


SPINE = [(-9.2, .7, .2), (-8.2, 1.15, -.1), (-7.0, .55, .3), (-6.1, 1.5, .1), (-4.7, .9, -.25), (-3.6, 1.25, .25), (-2.2, .5, 0), (-1.2, 1.45, -.2), (.2, .95, .2),
         (1.5, 1.35, .05), (2.6, .6, -.3), (3.7, 1.55, .2), (5.0, 1.0, -.1), (6.2, 1.2, .3), (7.4, .65, -.2), (8.5, .95, .1)]          # where along, how long, how far to one side


def spine(M, B, sides=5):
    """Broken roots along the ridge of its back, no two alike: some are snapped short, some bend over."""
    for i, (y, L, q) in enumerate(SPINE):
        t = 1.12+q
        p, o = ring(B, y, np.array([t]), -.18)[0], V(math.cos(t), 0, math.sin(t))
        lean = V(-.25*math.sin(i*2.1), .55*math.sin(i*1.3+.5), 0)
        c = p+o*(.24+L*.55)+lean*L*.35
        e = p+o*(.24+L)+lean*L*(1.0+.4*(i % 3))-(0, 0, .25*L*(i % 3 == 1))
        tube(M, [p, p+o*.34, c, e], [.40, .24, .17, (.05, .11, .08)[i % 3]], sides, STRAND, .95, round_=(1.2, .2, .5)[i % 3])


def ends(M, legs):
    """What each leg ends in. It had been told of feet, and had seen hands."""
    for (P, R, kind), L in zip(LEGS, legs):
        e, d = V(*P[-1]), unit(V(*P[-1])-V(*P[-2]))
        u = unit(np.cross(d, V(0, 1, 0)))
        s = np.cross(d, u)
        n = dict(hoof=4, fingers=6, post=5, stump=7)[kind]
        for i in range(n):
            a = 2*math.pi*(i+.3)/n
            q = u*math.cos(a)+s*math.sin(a)
            if kind == "post":
                q = V(math.cos(a), math.sin(a), 0)
                tube(M, [e+q*.35+(0, 0, .55), e+q*.62+(0, 0, .28), e+q*1.05+(0, 0, .10), e+q*1.6-(0, 0, .16)], [.17, .19, .14, .06], 5, STRAND, .9, tip=False)
                continue
            l = dict(hoof=.55, fingers=1.05, stump=.34)[kind]*(1+.25*math.sin(i*2.3))
            f = dict(hoof=.05, fingers=.42, stump=.12)[kind]
            r = R[-1]
            tube(M, [e+q*r*.55-d*.12, e+q*r*(.72+f*.4)+d*l*.4, e+q*r*(.72+f)+d*l], [r*.42, r*.38, r*.24], 5, STRAND, .95, round_=1.)


def collide(M, legs):
    """The shell as staves, a leg as lengths. Open where the belly, the neck and the mud are."""
    T = np.linspace(0, 2*math.pi, 13)
    Yv = [-10.6, -9.4, -7.3, -4.5, -1., 2.5, 6.4, 8.6, 10.4]
    for y0, y1 in zip(Yv, Yv[1:]):
        for t0, t1 in zip(T, T[1:]):
            P = np.array([ring(None, y, t, o) for y in (y0, y1) for t in (t0, t1) for o in (0, -WALL)])
            c = P.mean(0)[None]
            if P[:, 2].max() < .1 or (belly(c)[0] < 0):
                continue
            M.hull(P)
    a = np.array([ring(None, y, t, 0) for y in (-10.6, -10.2) for t in T[:-1]])
    M.hull(a[a[:, 2] > -.6])
    for L in legs:
        for i in range(0, 9, 3):
            p, q = L.P[i], L.P[i+3]
            if belly(((p+q)/2)[None])[0] < -.5 and i == 0:
                continue
            A = np.linspace(0, 2*math.pi, 7)[:-1]
            M.hull(np.concatenate([c+r*.95*(L.A[j]*np.cos(A)[:, None]+L.B[j]*np.sin(A)[:, None]) for c, r, j in ((p, L.R[i], i), (q, L.R[i+3], i+3))]))


def far():
    M, B = near(.22, 1250, False)
    spine(M, B, 3)
    return M
