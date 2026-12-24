"""The first thing the tree ever made: a horse, as somebody who had never seen one was told about it.

It lies on its right side, 22 metres from rump to neck along y, its back to the east (+x), its belly open to the west (-x). Five legs, no two
alike. No head: a round hole at its north end. It is a shell with the marsh for its floor, and it stands on ground made level at 0.
"""
import math

import numpy as np
from scipy.spatial import ConvexHull  # noqa: F401

from stock import STRAND, Body, V, mesh, tube, unit
from grown import spline  # noqa: E402,I001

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
    B.rim = B.limb(rim(), .13+.035*np.sin(np.arange(12)*2.3), .10, n=44)          # the edge has healed over, as thick as a thigh
    B.tail = B.limb([(.30, -9.9, 1.45), (.34, -10.9, 1.42), (.15, -12.0, 1.0), (-.35, -13.2, .42), (-1.2, -14.2, .14), (-2.1, -14.7, .02)], [.62, .44, .34, .27, .20, .12], .35, n=12)
    B.cut(lambda Q: np.maximum(np.hypot(Q[:, 0]-CX[-1], Q[:, 2]-NECK[1])-NECK[2], 8.8-Q[:, 1]), .15)
    return B, legs


def rim():
    """The torn edge of the belly, as a line half way through the shell, from the mud at the south end over the top to the mud at the north."""
    from skimage.measure import find_contours
    y, t = np.linspace(-8.6, 7.8, 165), np.linspace(1.2, 4.3, 160)
    Y, T = np.meshgrid(y, t, indexing="ij")
    C = max(find_contours(belly(ring(None, Y.ravel(), T.ravel(), -WALL/2)).reshape(Y.shape), 0.), key=len)
    P = ring(None, np.interp(C[:, 0], np.arange(165), y), np.interp(C[:, 1], np.arange(160), t), -WALL/2)
    P = P[P[:, 2] > -.35]
    k = np.flatnonzero(np.linalg.norm(np.diff(P, axis=0), axis=1) > 1.)          # the line may begin anywhere: join it at the mud
    if len(k):
        P = np.concatenate([P[k[0]+1:], P[:k[0]+1]])
    return spline(P if P[0, 1] < P[-1, 1] else P[::-1], 44)


def ring(B, y, th, off):
    cx, cz, a, b = section(y)
    return np.stack([cx+(a+off)*np.cos(th), np.broadcast_to(y, np.shape(th)), cz+(b+off)*np.sin(th)], -1)


def near(step=.105, faces=6800, dress=True):
    M = mesh.Mesh()
    B, legs = body()
    axis = Body(2).limb([(0, -11, 2), (0, 11, 2)], [2.4, 2.4], n=2)
    axis.k = 0
    lo, hi = (-7.6, -15.2, -.5), (3.2, 11.4, 6.9)
    T, N = B.solid(step, faces, lo=lo, hi=hi, agg=5, keep=lambda c: c[:, 2] > -.42)
    c = T.mean(1)
    edge, shell = B.rim.near(c)[0] < .05, barrel(c) < .06          # the shell's grain runs its whole length, whichever leg is near
    for on, L in ((edge, [B.rim]), (~edge & shell, [axis]), (~edge & ~shell, legs+[B.tail])):
        M.tris(STRAND, T[on], B.bark(T[on], STRAND, L), 1., N[on])
    if not dress:
        return M, B
    g = np.random.default_rng(3)
    # its back: long roots close together, dark and thin below, and thick ones that cross them, split and end
    back = lambda i, y, a, r, c, up=.04, **k: B.wrap(M, np.array([ring(B, q, t, up) for q, t in zip(y, a)]), r, k.pop("tip", .35), STRAND, c, **k)
    for i in range(46):
        a0, L = -1.0+3.3*(i+g.uniform(-.4, .4))/45, g.uniform(4.5, 10)
        m = g.uniform(-10.2+L/2, 10.2-L/2)
        y = np.linspace(m-L/2, m+L/2, round(L/.75))
        a = a0+g.uniform(.05, .16)*np.sin(y*g.uniform(.5, .9)+i)
        keep = np.array([belly(ring(B, q, np.array([t]), 0))[0] > .35 for q, t in zip(y, a)])
        if keep.sum() < 5 or not keep.all():
            continue
        back(i, y, a, g.uniform(.055, .10), g.uniform(.58, .82), ease=2)
    for i in range(15):
        a0, L = -.75+2.6*(i+g.uniform(-.3, .3))/14, g.uniform(8, 15)
        m = g.uniform(-9.8+L/2, 10.3-L/2)
        y = np.linspace(m-L/2, m+L/2, 17)
        a = a0+.22*np.sin(y*.42+i*1.7)+.02*(y-m)*(1 if i % 2 else -1)
        if not all(belly(ring(B, q, np.array([t]), 0))[0] > .4 for q, t in zip(y, a)):
            continue
        r = g.uniform(.11, .19)
        back(i, y, a, r, g.uniform(.86, 1.08), .06, ease=3)
        k = int(g.integers(6, 11))
        back(i, y[k:], a[k:]+np.linspace(0, g.uniform(-.5, .5), 17-k), r*.7, g.uniform(.8, 1.05), .06, ease=2, foot=.9)
    for i in range(11):          # its ribs, seen from outside: roots over the crest of each, two or three together, that part and end by themselves
        y = (i-5)*1.62+.22*math.sin(i*2.7)
        for k in range(2+i % 2):
            t = np.linspace(-.95+.35*g.random(), 1.35+.55*g.random(), 12)
            back(i, y-.30*np.sin(t*2.2)+(k-.5)*.17*np.cos(t*2.6+i+k*2), t, g.uniform(.10, .19), g.uniform(.86, 1.14), .06, ease=1, foot=.4, tip=.25)
    for i in range(30):          # from the hole at the other end they run back over the shoulders
        t = 2*math.pi*(i+g.uniform(-.3, .3))/30
        c, d = V(CX[-1], 10.62, NECK[1]), V(math.cos(t), 0, math.sin(t))
        y = np.linspace(10.3, g.uniform(6.4, 8.8), 7)
        P = np.concatenate([[c+d*1.40, c+d*1.52], np.array([ring(B, q, t+.10*math.sin(q*1.7+i), .03) for q in y])])
        if P[:, 2].min() < -.1 or belly(P).min() < .4:
            continue
        B.wrap(M, P, g.uniform(.06, .13), .2, STRAND, g.uniform(.66, 1.08), ease=1, foot=1.)
    for i in range(24):          # and over its rump they run out from the tail
        t, y = 2*math.pi*(i+g.uniform(-.3, .3))/24, np.linspace(-10.5, g.uniform(-8.2, -5.6), 9)
        P = np.array([ring(B, q, t+.10*math.sin(q*1.7+i), .03) for q in y])
        if P[:, 2].min() < -.1 or belly(P).min() < .4:
            continue
        B.wrap(M, P, g.uniform(.07, .15), .3, STRAND, g.uniform(.68, 1.08), ease=2, foot=1.)
    # roots that have let go of it and hang
    for i in range(26):
        y, t = g.uniform(-9, 9), g.uniform(-.35, 1.9)
        p = ring(B, y, np.array([t]), .05)[0]
        if belly(p[None])[0] < .5:
            continue
        o = V(math.cos(t), 0, math.sin(t))
        dn = V(math.sin(t), g.uniform(-.25, .25), -math.cos(t))*(1 if t < 1.35 else -1)          # down the side it is on
        l = g.uniform(.6, 1.5)
        out_ = g.uniform(.10, .30)
        tube(M, spline([p-dn*.18-o*.16, p+dn*l*.25+o*.05, p+dn*l*.65+o*out_, p+dn*l+o*(out_+.24)-(0, 0, .12)], 6), [.05, .055, .04, .012], 5, STRAND, g.uniform(.62, .98))
    # the edge of the opening is bound round; above it the shell's own strands hang broken
    B.weave(M, [[B.rim]], gap=.15, r=.05, twist=1.5, over=.45, stray=.25, seed=4, sides=4, step=.4)
    E = B.rim.P
    for i in range(70):
        j = int(np.clip((i+g.uniform(-.4, .4))/70*43, 0, 43))
        p = E[j]
        if p[2] < 1.2:
            continue
        w, l = V(g.uniform(-.25, .05), g.uniform(-.5, .5), -1), g.uniform(.12, .55)*min(1, max(.25, (p[2]-2.1)/.6))
        a = p+V(g.uniform(-.14, .10), g.uniform(-.16, .16), .05)
        r = g.uniform(.018, .05)
        tube(M, spline([a, a+w*l*.5+(-.04, 0, 0), a+w*l+V(g.uniform(-.1, .1), g.uniform(-.1, .1), 0)], 5), [r, r*.8, r*.25], 5, STRAND, g.uniform(.6, 1.05))
    spine(M, B)
    # within: the skin's roots run lengthwise, and ribs as thick as an arm cross them down to the mud on both sides
    for i in range(32):
        a0, L = -1.15+4.3*(i+g.uniform(-.4, .4))/31, g.uniform(3.5, 8)
        m = g.uniform(-9.8+L/2, 9.8-L/2)
        y = np.linspace(m-L/2, m+L/2, round(L/.8))
        P = np.array([ring(B, q, a0+.07*math.sin(q*.9+i), -WALL-.02) for q in y])
        if P[:, 2].min() < -.1 or belly(P).min() < .3:
            continue
        B.wrap(M, P, g.uniform(.045, .085), .2, STRAND, g.uniform(.55, .85), ease=2, out=.4, foot=.3)
    for i, y in enumerate(np.linspace(-9.0, 9.0, 13)):
        t = np.linspace(-1.35, 4.5, 30)
        P = np.array([ring(B, y+.22*math.sin(q*2+i)+.05*math.sin(q*5), q, -WALL-.02) for q in t])
        on = (belly(P) > .22) & (P[:, 2] > -.25)
        k = int(np.argmin(on[4:]))+4 if not on[4:].all() else len(on)          # up from the mud on its back's side, and over as far as the opening
        a = int(np.argmax(on))
        if k-a > 4:
            B.wrap(M, P[a:k], g.uniform(.10, .165), .55, STRAND, g.uniform(.8, 1.05), ease=1, foot=1., out=.55)
            if i % 2:
                B.wrap(M, P[a:k-3]+(0, .17, 0), g.uniform(.05, .08), .4, STRAND, g.uniform(.65, .9), ease=1, foot=1., out=.5)
    B.weave(M, [[L] for L in legs]+[[B.tail]], gap=.31, r=.078, twist=.9, over=.40, stray=.10, seed=9, sides=4, step=.5)
    ends(M, legs)
    # the lip of the neck, and what it has for a tail
    for i in range(44):
        t, k = 2*math.pi*i/44+g.uniform(-.06, .06), i % 3 == 0
        c, d = V(CX[-1], 10.45, NECK[1]), V(math.cos(t), 0, math.sin(t))
        if c[2]+d[2]*1.5 < .1:
            continue
        L, e, r = g.uniform(.12, .75 if k else .4), V(-d[2], 0, d[0])*g.uniform(-.12, .12), g.uniform(.10, .15) if k else g.uniform(.045, .085)
        tube(M, spline([c+d*1.44-(0, .45, 0), c+d*1.50+(0, .10, 0), c+d*(1.60+.25*L)+(0, L*.6, 0)+e*.5, c+d*(1.56+.65*L)+(0, L, 0)+e], 7), [r, r, r*.75, r*.5, r*(.45 if i % 5 == 0 else .15)], 6, STRAND, g.uniform(.7, 1.1))
    for r0, off, c in ((.10, .10, .95), (.07, -.02, .75), (.085, .22, 1.05)):          # roots that run round the hole itself
        t = np.linspace(-.55, math.pi+.55, 26)
        q = NECK[2]+.13+off*.5
        tube(M, np.stack([CX[-1]+(q+.03*np.sin(t*5+off*30))*np.cos(t), 10.50+off*.7+.05*np.sin(t*4+off*20), NECK[1]+(q+.03*np.sin(t*5+off*30))*np.sin(t)], -1), [r0, r0*1.2, r0*.9, r0*1.1, r0], 6, STRAND, c)
    p, d = B.tail.P[-1], unit(B.tail.P[-1]-B.tail.P[-3])
    for i in range(15):          # its tail ends as a root does
        e = V(g.normal(), g.normal(), g.normal()*.35)*.24
        l = g.uniform(.5, 1.3)
        r = g.uniform(.03, .06)
        tube(M, spline([p-d*.4+e*.15, p+d*.05+e*.35, p+d*l*.5+e*.8+(0, 0, .06), p+d*l+e*1.5-(0, 0, .12)], 7), [r, r, r*.7, r*.2], 5, STRAND, g.uniform(.75, 1.05))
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
        tube(M, spline([p, p+o*.34, c, e], 4 if sides < 5 else 8), [.36, .22, .16, (.05, .11, .08)[i % 3]], sides, STRAND, .95, round_=(1.2, .2, .5)[i % 3])
        if sides < 5:
            continue
        g = np.random.default_rng(i)
        x, w = unit(np.cross(o, V(.3, 1, .1))), V(0, 1, 0)
        for k in range(4):          # it is a bundle, and it broke one strand at a time
            a = 2*math.pi*(k+g.uniform(-.2, .2))/4
            q = x*math.cos(a)+w*math.sin(a)
            u, r = g.uniform(.45, 1.12), g.uniform(.06, .10)
            f = lambda t: (p+o*.34)*(1-t)**2+c*2*t*(1-t)+e*t*t
            tube(M, spline([p+q*.55-o*.02, p+q*.36+o*.22, f(.35*u)+q*.17, f(.7*u)+q*.13, f(u)+q*g.uniform(.10, .28)], 8), [r*.8, r*1.2, r, r*.8, r*(.15 if k % 2 else .6)], 5, STRAND, g.uniform(.72, 1.1))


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
