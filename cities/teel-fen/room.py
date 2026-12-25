"""The room of hands: a low winding chamber of root, 28 metres from the way in to the wall at its end. The growers learned to pare hands here.

Metres from the foot of the way in, which looks along +y. One surface, asked by its length s and the angle f over the floor (0 on the right hand,
pi on the left), carries everything.
The wall is one mass of roots as thick as arms, made flat (s, metres round, metres into the room) and then bent into the chamber; some of them turn
out of it and swell into the hands. Nine kinds of hand.
"""
import functools
import json
import math

import numpy as np

from stock import AMBER, HERE, MUD, SKIN, STRAND, Body, V, close, mesh, tube, unit
from chamber import Chamber  # noqa: I001
from grown import sheet
from grown import spline  # noqa: E402
from flesh import curls
from hands import hand
from palm import palm

LINE = [(0, 0), (.1, 3.2), (1.9, 7.2), (1.3, 11.6), (-1.7, 15.2), (-2.5, 19.4), (-.4, 23.2), (2.9, 25.6)]
SHAFT = 14.6                 # where the light comes in from above


def wide(s):
    return (1.78+.30*np.sin(s*.62+.5)+.16*np.sin(s*1.37)+.42*np.clip((s-20)/5, 0, 1))*(.84+.16*np.clip(s/1.6, 0, 1)), 2.66+.12*np.sin(s*.9+1)+.10*np.sin(s*.41)


C = Chamber(LINE, wide, 17, short=.7)
C.shade = lambda s: .43+.15*np.exp(-((np.asarray(s, float)-SHAFT)/4.0)**2)+.22*np.exp(-(np.asarray(s, float)/4.5)**2)
END, LEN = C.end, C.len
CUTS = C.cuts = [0., 7.4, 14.0, 20.6, END]
mid, along, half, skin, inward, shade = C.mid, C.along, C.half, C.skin, C.inward, C.shade


GIRTH = 2.15                 # metres of wall to one radian
SHELF = (17.3, .27)          # where the growers' shelf stands


def bent(Q):
    """From the flat wall (s, round, in) to the chamber."""
    s, f = np.clip(Q[:, 0], 0, END), np.clip(Q[:, 1]/GIRTH+math.pi/2, -.06, math.pi+.06)
    return skin(s, f)+inward(np.clip(s, .05, END-.06), np.clip(f, .02, math.pi-.02))*Q[:, 2:]


@functools.lru_cache(None)
def braid():
    """The wall, flat: roots that lean both ways, cross and part, thick over thin, and those that turn out into the hands."""
    g, B = np.random.default_rng(80), Body(80)
    B.fine = 1.2
    flat = lambda s, f, d: np.stack(np.broadcast_arrays(s, (np.asarray(f)-math.pi/2)*GIRTH, d), -1)
    B.add(lambda Q: Q[:, 2]+.075, 0)          # the wood behind lies deep, in the dark
    edge = math.pi/2*GIRTH+.12
    hole = V(SHAFT, 0)
    free = [(q[1], (q[2]-math.pi/2)*GIRTH) for q in placed()]
    for i in range(560):
        big = i % 3 == 0
        r = g.uniform(.072, .115) if big else g.uniform(.036, .062)
        L, a = g.uniform(1.8, 4.6), g.choice([-1, 1])*(g.uniform(.15, .75) if g.random() < .7 else g.uniform(.9, 1.5))
        c, t = V(g.uniform(0, END), g.uniform(-edge, edge)), np.linspace(-L/2, L/2, round(L/.22))
        P = c+V(math.cos(a), math.sin(a))*t[:, None]+V(-math.sin(a), math.cos(a))*(.16*np.sin(t*g.uniform(1.2, 2.6)+i))[:, None]
        o = P-hole          # they part round the hole that the light comes through
        k = np.linalg.norm(o, axis=1)
        if k.min() < .30:
            continue
        P = hole+o*(np.maximum(k, .56+.4*r)/k)[:, None]
        ok = (P[:, 0] > -.05) & (P[:, 0] < END+.05) & (abs(P[:, 1]) < edge)
        if ok.sum() < 6:
            continue
        P = P[ok]
        z = r*(.30 if big else .05)+.045*np.sin(np.arange(len(P))*.9+i)*(1 if big else .4)
        B.sinew(np.column_stack([P, z]), r*np.interp(np.linspace(0, 1, len(P)), [0, .15, .7, 1], [.55, 1, .9, .4]), .022)
    for i in range(720):          # and behind them the small ones that fill the gaps
        r, L, a = g.uniform(.030, .050), g.uniform(1.2, 2.8), g.uniform(-1.4, 1.4)
        t = np.linspace(-L/2, L/2, round(L/.24))
        P = V(g.uniform(0, END), g.uniform(-edge, edge))+V(math.cos(a), math.sin(a))*t[:, None]+V(-math.sin(a), math.cos(a))*(.12*np.sin(t*2.2+i))[:, None]
        if np.linalg.norm(P-hole, axis=1).min() < .70 or not ((P[:, 0] > -.05) & (P[:, 0] < END+.05) & (abs(P[:, 1]) < edge)).all():
            continue
        B.sinew(np.column_stack([P, -.022+.016*np.sin(np.arange(len(P))*.8+i)]), r*np.interp(np.linspace(0, 1, len(P)), [0, .2, .8, 1], [.4, 1, .9, .4]), .015)
    for k, (s, y) in enumerate(free):          # three or four roots run together from different sides and rise into each wrist
        a0 = g.uniform(0, 6.28)
        n = 3
        for j in range(n):
            a = a0+2*math.pi*(j+g.uniform(-.2, .2))/n
            L, e = g.uniform(.40, .75), V(math.cos(a), math.sin(a))
            t = np.linspace(1, .02, 9)
            P = V(s, y)+e*(L*t)[:, None]+V(-e[1], e[0])*(.10*np.sin(t*3+j)*t)[:, None]
            r = g.uniform(.034, .050)
            B.sinew(np.column_stack([P, .035+.075*(1-t)**2.2]), np.interp(t, [0, .3, 1], [1.1, 1.15, .5])[:, ]*r, .025)
    B.cut(lambda Q: np.linalg.norm(Q[:, :2]-hole, axis=1)-.43, .05)
    return B


def bend(T, N):
    """Corners and normals of faces from the flat wall to the chamber."""
    e, q, m = 1e-3, T.reshape(-1, 3), N.reshape(-1, 3)
    X = bent(q).reshape(T.shape)
    J = np.stack([(bent(q+e*d)-bent(q-e*d))/(2*e) for d in np.eye(3)], -1)
    W = np.cross(J[..., 1], J[..., 2])*m[:, :1]+np.cross(J[..., 2], J[..., 0])*m[:, 1:2]+np.cross(J[..., 0], J[..., 1])*m[:, 2:]
    if np.median(np.linalg.det(J)) < 0:          # the bend turns the wall inside out
        X, W, T, N = X[:, ::-1], -W.reshape(N.shape)[:, ::-1], T[:, ::-1], N[:, ::-1]
    W = unit(W.reshape(N.shape))
    n = unit(np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]))
    return X, np.where((W*n[:, None]).sum(-1, keepdims=True) < 0, n[:, None], W), T, N


def sap(M):
    """Sap has filled the splits of the roots at the far end: thin veins of it that lie on the roots and run down with them."""
    B, D, g = braid(), mesh.Mesh(), np.random.default_rng(6)
    for r in [q for q in B.roots if q.P[:, 0].min() > END-5.2 and q.P[:, 0].max() < END-.5 and q.R.max() > .05][:26]:
        k = np.linspace(.08, .92, 16)*r.s[-1]
        P = r.point(k, np.full(16, 0.))*0+np.stack([np.interp(k, r.s, r.P[:, c]) for c in range(3)], -1)
        P[:, 1] += .012*np.sin(k*9)
        P[:, 2] = [height(B, q[:2]) for q in P]
        if abs(np.diff(P[:, 2])).max() > .09:
            continue
        P[:, 2] += .004
        P[[0, -1], 2] -= .10          # both ends run down into the wood
        tube(D, P, g.uniform(.028, .042)*np.interp(np.linspace(0, 1, 16), [0, .15, .8, 1], [.6, 1, .9, .5]), 7, AMBER, np.array([1., .66, .26]), tip=False)
    for mat, rows in D.parts.items():
        for t, uv, c, n in rows:
            X, W, _, _ = bend(np.asarray(t), np.asarray(n))
            flipped = not np.allclose(X[0, 0], bent(np.asarray(t)[0, :1])[0])
            M.parts.setdefault(mat, []).append((X, np.asarray(uv)[:, ::-1] if flipped else uv, np.asarray(c)[:, ::-1] if flipped else c, W))


def height(B, p):
    """How far the wall's face stands into the room at the flat point p."""
    z = np.linspace(.34, 0, 35)
    d = B(np.column_stack([np.broadcast_to(p, (35, 2)), z]))
    return float(z[np.argmax(d < 0)]) if (d < 0).any() else 0.


def walls():
    """The whole wall as one skin, bent into the chamber: {material: rows}."""
    B, M = braid(), mesh.Mesh()
    edge = math.pi/2*GIRTH+.10
    T, N = B.solid(.042, 97000, lo=(0, -edge, -.14), hi=(END, edge, .36), agg=4, keep=lambda c: c[:, 2] > -.13)
    T[..., 0] = np.clip(T[..., 0], 0, END)
    X, W, T, N = bend(T, N)
    hands = np.array([(q[1], (q[2]-math.pi/2)*GIRTH) for q in placed()])
    wet = np.array([.72, .56, .40])          # old wet wood
    for a in np.arange(0, END, 1.):          # a metre at a time, so that each face asks only the roots near it
        k = (T.mean(1)[:, 0] >= a) & (T.mean(1)[:, 0] < a+1)
        if not k.any():
            continue
        L = [r for r in B.roots if r.P[:, 0].max() > a-.2 and r.P[:, 0].min() < a+1.2]
        t, h = T[k], N[k]
        c = t.mean(1)
        near = np.stack([r.near(c)[0] for r in L])
        who, bare = near.argmin(0), near.min(0) > .035
        o = B.hollow(t.reshape(-1, 3), h.reshape(-1, 3), reach=(.04, .09, .20), low=.10).reshape(-1, 3)
        f = B.hollow(c, unit(h.mean(1)), reach=(.04, .09, .20), low=.10)[:, None]
        o = np.minimum(o, .4*o+.6*f)*shade(t[..., 0])*1.35
        far = np.linalg.norm(c[:, None, :2]-hands[None], axis=2).min(1)
        o = o*np.interp(far, [.12, .30, .62], [.50, .55, 1.])[:, None]          # it lies in shadow behind a hand
        tint = (.80+.40*np.array([r.u0/3 for r in L]))[who][:, None]
        for on, mat in ((~bare, STRAND), (bare, MUD)):          # between the roots one sees the earth that they grow in
            if on.any():
                M.tris(mat, X[k][on], B.bark(t[on], STRAND, L) if mat == STRAND else t[on][..., :2]/1.6, (o*np.where(bare, .85, 1)[:, None]*np.where(bare[:, None], 1., tint)).reshape(-1, 3)[on].reshape(-1, 1)*(wet if mat == STRAND else np.array([.80, .70, .60])), W[k][on])
    sap(M)
    return M


def length(i):
    """One of the four lengths of the chamber: floor, and what lies on wall and floor. The wall itself is one piece: `walls`."""
    M = mesh.Mesh()
    s0, s1 = CUTS[i], CUTS[i+1]
    if i == 2:
        shaft(M, C.wall(mesh.Mesh(), s0, s1, hole=(SHAFT, math.pi/2)))
        shelf(M)
    C.floor(M, s0, s1)
    g = np.random.default_rng(20+i)
    for k in range(round((s1-s0)*2.2)):          # roots that leave the foot of the wall and creep out over the mud
        s, q = g.uniform(s0+.2, min(s1, END-1.8)-.2), g.choice([-1, 1])
        t = along(s)
        o, e = V(-q*t[1], q*t[0], 0), V(t[0], t[1], 0)*g.choice([-1, 1])
        a = V(*skin(s, .04 if q > 0 else math.pi-.04)[:2], 0)-o*0
        l, r, w = g.uniform(.5, 1.1), g.uniform(.030, .062), g.uniform(-.10, .10)
        tube(M, spline([a-o*.26-e*.25+(0, 0, .10), a+(0, 0, .05), a+o*l*.28+e*l*.35+(0, 0, .015), a+o*(l*.42+w)+e*l*.8+(0, 0, .004), a+o*l*.5+e*l*1.25-(0, 0, .07)], 10), [r*.9, r*1.2, r, r*.75, r*.4], 6, STRAND, float(shade(s))*g.uniform(.8, 1.15)*np.array([.85, .68, .50]), tip=False)
    C.solids(M, s0, min(s1, END-.3))
    if i == 0:
        C.opening(M)
    return M


def shelf(M):
    """Where the growers worked: a flat root that stands out of the wall at the height of a hand, and what the knife took off lies on it and under it."""
    s, f = SHELF
    p, t = skin(s, f), np.append(along(s), 0)
    n = inward(s, f)*(1, 1, 0)
    n = unit(n)
    B = Body(9)
    B.fine = 1.3
    z = .90
    at = lambda a, o, h: V(*(p*(1, 1, 0)))+t*a+n*o+(0, 0, h)
    for j, (o, r) in enumerate(((.04, .055), (.13, .05), (.22, .052), (.31, .045))):          # four roots grown together side by side, and pared level
        B.limb([at(-.95, o-.30, z-.10), at(-.6, o, z-.035), at(-.2, o+.01, z-.03), at(.2, o-.01, z-.035), at(.6, o, z-.03), at(.98, o-.32, z-.14)], [r*.8, r, r*1.05, r, r, r*.8], .02, n=14)
    for a in (-.42, .40):
        B.limb([at(a, .22, z-.05), at(a*1.05, .12, z-.32), at(a*1.1, -.12, z-.62)], [.05, .045, .05], .03, n=7)
    B.cut(lambda Q: z-Q[:, 2], .008)
    T, N = B.solid(.022, 1700, agg=4)
    o = B.hollow(T.reshape(-1, 3), N.reshape(-1, 3)).reshape(-1, 3, 1)
    M.tris(STRAND, T, B.bark(T, STRAND), o*np.where(N[..., 2:] > .9, 1.25, .8)*np.ones(3), N)
    g = np.random.default_rng(3)
    for a in (-.38, -.12, .16, .40):          # in small heaps, none of them past its edge
        curls(M, g, 4, at(a, .16, z), .09)
    curls(M, g, 26, at(0, .45, .01), .75, 1.15)


def shaft(M, R):
    """The way the light comes: a crooked pipe between roots, up to where it is lost to sight."""
    c, m = R.mean(0), len(R)
    R = np.vstack([R, R[:1]])
    w = lambda k: 1+.10*np.sin(np.arange(m+1)*2*math.pi/m*3+k)[:, None]
    P = np.array([R, (R-c)*.90*w(1)+c+(.04, .02, .30), (R-c)*.78*w(2)+c+(.12, .06, .75), (R-c)*.72*w(3)+c+(.25, .12, 1.3), (R-c)*.66*w(4)+c+(.45, .18, 1.9), (R-c)*.6+c+(.62, .2, 2.8)])
    axis = P[:, :m].mean(1)[:, None]
    UV = np.stack([np.broadcast_to(np.arange(6)[:, None]*.55, (6, m+1)), np.broadcast_to(np.arange(m+1)[None]*.33, (6, m+1))], -1)/2.4
    sheet(M, STRAND, P, UV, unit(axis-P), np.array([.62, .75, 1.05, 1.5, 2.1, 2.8])[:, None]*np.ones((1, 3)))
    g = np.random.default_rng(12)
    for i in range(7):          # roots that run round the edge of it and off over the ceiling
        k = np.linspace(0, m*g.uniform(.5, 1.05), 16)+g.uniform(0, m)
        q = np.stack([np.interp(k % m, np.arange(m+1), R[:, j]) for j in range(3)], -1)
        o = unit((q-c)*(1, 1, 0))
        tube(M, spline(q+o*g.uniform(-.02, .10)+(0, 0, g.uniform(-.07, .02))+.03*np.sin(k*2+i)[:, None]*o, 20), [.02, .055, .065, .05, .012], 6, STRAND, g.uniform(.6, .95))
    for i in range(15):          # roots that hang into the light, bent and forked, thick where they leave the wood
        k = g.integers(m)
        p = R[k]*.72+R[k+1]*.10+c*.18+(0, 0, .22)
        d, r, u = g.uniform(.30, .95), g.uniform(.013, .034), g.uniform(-.20, .20, 2)
        tube(M, spline([p, p+(u[0]*.3, u[1]*.3, -d*.4), p+(u[0], u[1]*.6, -d*.75), p+(u[0]*.5, u[1]*1.4, -d)], 9), [r*1.5, r, r*.8, r*.55, r*.12], 6, STRAND, g.uniform(.6, 1.))
        q = p+(u[0]*.7, u[1]*.4, -d*.5)
        tube(M, spline([q, q+(-u[0]*.5, u[1]*.4, -d*.14), q+(-u[0]*.8, u[1]*.2, -d*.34)], 6), [r*.7, r*.45, r*.08], 5, STRAND, g.uniform(.6, 1.))


# --- the wall at the end
def corner():
    """Where the wall with the two sockets stands: a point on the floor in the middle between them, and the way it looks (an angle)."""
    t = along(END-2.4)
    a = math.atan2(-t[1], -t[0])+.42          # it looks back into the room, a little to one side
    m = mid(END-1.15)
    d = V(math.cos(a), math.sin(a))
    s = V(-d[1], d[0])
    return m-s*.10, a


def sockets(M):
    """The wall of the furthest corner. Two holes 0.45 over the floor and 0.4 apart, 0.16 wide and 0.35 deep, with root closed round each."""
    p, a = corner()
    B = Body(77)
    face = lambda Q: -.02-.05*np.sin(Q[:, 0]*3.1+.6)*np.clip(Q[:, 2]-.8, 0, 1)-.04*np.sin(Q[:, 0]*6+Q[:, 2]*2)*np.clip(abs(Q[:, 0])-.35, 0, 1)+.16*np.clip(abs(Q[:, 0])-.75, 0, 2)**1.3+.13*np.clip(Q[:, 2]-1.25, 0, 2)**1.5
    B.add(lambda Q: np.maximum(np.maximum(Q[:, 1]-face(Q), -.62-Q[:, 1]), abs(Q[:, 0])-2.7), 0)
    ways = []
    for q in (-1, 1):
        R = [(q*.20+.112*math.cos(t), .012, .45+.112*math.sin(t)) for t in np.linspace(0, 2*math.pi, 9)]
        B.limb(R, [.036]*9, .03)
        for way, r in (([(.27, .0, .52), (.52, .02, .80), (.60, .02, 1.35), (.34, .04, 2.0), (.22, .30, 2.8)], [.05, .065, .06, .055, .05]), ([(.31, .0, .47), (.72, .0, .62), (1.15, .06, 1.15), (1.75, .28, 1.75), (2.4, .7, 2.2)], [.045, .06, .06, .065, .06]),
                       ([(.24, .0, .34), (.34, .03, .14), (.62, .04, -.15)], [.045, .06, .07]), ([(.31, 0, .40), (.80, .02, .30), (1.35, .12, .22), (2.3, .5, .35)], [.035, .05, .06, .06])):
            B.limb([(q*x*(1+.10*q*i/4), y, z*(1+.05*q*(i > 1))) for i, (x, y, z) in enumerate(way)], r, .05, n=9)
    g = np.random.default_rng(31)
    for i in range(46):          # roots come down over it and part round the two holes, and thick ones lie over thin ones
        x0, big = g.uniform(-2.3, 2.3), i % 3 == 0
        z = np.linspace(g.uniform(2.0, 3.05), g.uniform(-.2, .1) if g.random() < .8 else g.uniform(.4, .9), 14)
        x = x0*(1+.10*(z-1))+.09*np.sin(z*g.uniform(2, 4)+i)+g.uniform(-.40, .40)*(z-1.5)
        for q in (-1, 1):
            u = x-q*.20
            x = np.where(abs(z-.45) < .55, q*.20+np.where(u > 0, 1, -1)*np.maximum(abs(u), .20*np.sqrt(np.clip(1-((z-.45)/.55)**2, 0, 1))), x)
        W = np.stack([x, 0*x, z], -1)
        W[:, 1] = face(W)+(.05 if big else .015)
        B.sinew(W, (g.uniform(.065, .10) if big else g.uniform(.035, .055))*np.interp(np.linspace(0, 1, 14), [0, .7, 1], [.9, 1, .5]), .02)
    for q in (-1, 1):
        B.cut(lambda Q, q=q: np.maximum(np.hypot(Q[:, 0]-q*.20, Q[:, 2]-.45)-.08, -.35-Q[:, 1]), .012)
    up = Body(1).limb([(0, -.4, -.3), (0, -.4, 3.2)], [.5, .5], n=2)
    T, N = B.solid(.036, 7000, lo=(-2.6, -.6, -.12), hi=(2.6, .9, 3.2), agg=4, keep=lambda c: (c[:, 1] > -.5) & (c[:, 2] > -.08) & (abs(c[:, 0]) < 2.5) & (c[:, 2] < 3.1))
    k = np.stack([r.near(T.mean(1))[0] for r in B.limbs]).min(0) > .03
    UV = np.where(k[:, None, None], B.bark(T, STRAND, [up]), B.bark(T, STRAND, B.limbs))
    o = B.hollow(T.reshape(-1, 3), N.reshape(-1, 3), reach=(.04, .09, .20), low=.14).reshape(-1, 3, 1)
    dark = np.clip(1+(T[..., 1:2]+.10).clip(-1, 0)*3.4, .12, 1)*np.array([.85, .85, .85])
    c, s = math.cos(a-math.pi/2), math.sin(a-math.pi/2)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    M.tris(STRAND, T @ R.T+(*p, 0), UV, dark*o*.9*np.array([.80, .64, .47]), N @ R.T)
    g, D = np.random.default_rng(31), mesh.Mesh()
    for q in (-1, 1):          # the rim of each hole: rings of root, one over the other
        for k in range(6):
            t = np.linspace(g.uniform(0, 6), 6.6+g.uniform(0, 6), 18)
            h = .094+.019*k
            tube(D, np.stack([q*.20+h*np.cos(t)*(1+.05*np.sin(t*2+k)), .026+.014*np.sin(t*2+k)-.008*k+.012*(k == 1), .45+h*np.sin(t)*(1+.05*np.cos(t*3+k))], -1)[:15], [.004, .018, .024-.002*k, .020, .004], 5, STRAND, g.uniform(.7, 1.1))
    for mat, rows in D.parts.items():
        M.parts.setdefault(mat, []).extend([(np.asarray(a_) @ R.T+(*p, 0), b_, c_, np.asarray(n_) @ R.T) for a_, b_, c_, n_ in rows])
    for k in range(4):          # the wall of the chamber closes on it with a few turns of root
        S = END-1.25+.16*k+.10*np.sin(np.arange(5)*1.7+k)
        C.vein(M, S, np.linspace(-.02, 3.16, 5) if k % 2 else np.linspace(3.16, -.02, 5), .07+.02*(k % 3), tip=.7, n=22, col=float(shade(END))*(.9+.12*k))
    X = np.array([(q*2.4, -.46, z) for z in (-.1, 3.0) for q in (1, -1)]) @ R.T+(*p, 0)          # behind it, so that no light comes through a split
    M.grid(STRAND, X.reshape(2, 2, 3), np.array([[(0, 0), (3, 0)], [(0, 2), (3, 2)]], float), .16)
    M.hull(np.array([(x, y, z) for x in (-2.0, 2.0) for y in (-.45, 0) for z in (0, 2.2)]) @ R.T+(*p, 0))


# --- the hands. size, what it costs, how it is made; worst first
KINDS = [dict(n=2, thumbs=1, size=.29, sides=3, segs=2, fan=.30, wide=1.05, fat=.125, uneven=.08, lengths=(1.05, .90), point=True), dict(n=0, thumbs=1, fused=.42, size=.31, sides=3, segs=1, wide=1.3, point=True), dict(n=0, thumbs=0, fused=.95, size=.29, sides=3, segs=2, wide=.85),
         dict(n=3, thumbs=0, size=.30, sides=3, segs=2, fan=.52, uneven=.15, point=True, lengths=(1.2, 1.4, 1.15), fat=.080), dict(n=3, thumbs=1, size=.33, sides=3, segs=2, fan=.62, uneven=.1, point=True, lengths=(1.25, 1.45, 1.2), fat=.080, wide=1.1),
         dict(n=9, thumbs=0, size=.29, sides=3, segs=2, fan=1.0, uneven=.12, point=True), dict(n=6, thumbs=1, size=.25, sides=3, segs=2, fan=.5, uneven=.18, point=True),
         dict(n=4, thumbs=1, size=.235, sides=3, segs=2, fan=.40, uneven=.05, point=True), dict(n=4, thumbs=1, size=.172, sides=4, segs=3, fan=.30, point=True)]
WHERE = [(0, 9.5), (0, 12), (7, 14.5), (1, 18), (1, 20), (10.5, 21), (13, 24), (16.5, END-1.6), (21.8, END-1.6)]
FINDS = [("a", 3.4, 1), ("b", 6.6, 2.55), ("c", 9.6, .62), ("d", 12.4, 2.6), ("e", 16.4, .60), ("f", 18.7, 2.62), ("g", 21.6, .55), ("h", 23.6, 2.55)]          # id, where along, where round


def one(M, k, s, f, curl, seed, roll, lean, reach=None, grown=False, scar=False, **over):
    """A hand of kind k out of the wall at (s, f)."""
    g = np.random.default_rng(seed)
    p, n = bent(np.array([[s, (f-math.pi/2)*GIRTH, .055]]))[0], inward(s, f)
    t = np.append(along(s), 0)
    up = unit(np.cross(n, t))
    up = up if up[2] > 0 or abs(up[2]) < .1 else -up
    d = unit(n+lean[0]*t+lean[1]*up)
    q = {**KINDS[k], **over}
    size = q.pop("size")*(1 if k == 8 else g.uniform(.86, 1.18))
    hold = unit(np.cos(roll)*up+np.sin(roll)*t)
    w = reach if reach is not None else g.uniform(.13, .24)
    if 1.0 < f < math.pi-1.0:            # overhead it stays short, out of the way of a person's head
        w = .11
    r = .150*size if k == 8 else .125*size
    side = 1 if g.random() < .5 else -1
    c = g.uniform(.92, 1.)
    root = dict(at=p, n=n, knee=p+unit(n+.6*d)*min(.10, w*.75), wall=lambda D: C.beside(s, f, D), shade=float(shade(s)))
    if grown:
        q = {a: b for a, b in q.items() if a not in ("sides", "segs", "point")}
        if scar:          # a whole forearm comes up out of the wall below it
            p, base = p-d*0, bent(np.array([[s-.05, (f-.16-math.pi/2)*GIRTH, .03]]))[0]
        else:
            base = p
        m = palm(base, n, p+d*w, d, hold, q.pop("side", side), size, r, curl, count=q.pop("n"), seed=seed, tone=c*1.45, shade=float(shade(s)), scar=scar, **q)
        return m
    a, b = hand(M, p+d*w, d, hold, q.pop("side", side), size=size, curl=curl, wrist=r, seed=seed, col=c, back=root, **q)
    return a, b, d, size


@functools.lru_cache(None)
def placed():
    """Every hand: (kind, s, f, curl, seed, roll, lean, id). The finds and the last pair first, then the walls are filled, thick in some places and bare in others."""
    g = np.random.default_rng(23)
    out, P = [], []
    kind = lambda s: next(k for k in (8, 7, 6, 5, 4, 3, 1) if WHERE[k][0] <= s < WHERE[k][1] and k != 8) if s > 6 else 1
    for i, s, f in FINDS:
        k = 1 if s < 5 else 4 if s < 11 else 6 if s < 17.5 else 7
        out.append((k, s, f, .80, 900+ord(i), math.pi*.5 if False else .25, (0., .10), "hand."+i))
        P.append((*skin(s, f, .15), .34))
    p, a = corner()
    # the scarred one, open, at the height of a person's own hands, beside the wall at the end
    out.append((8, END-3.1, .56, .10, 7, math.pi, (.25, 1.5), "scar.hand"))
    P.append((*skin(END-3.1, .56, .12), .34))
    want = [12, 7, 4, 17, 26, 5, 12, 18, 11]
    wall = np.array([*p, .7])
    way = mid(np.linspace(.8, END-2, 90))
    x, y = SHELF
    P += [(*skin(x+q, y, .15), .55) for q in (-.55, 0, .55)]
    for k in range(9):          # each stands by itself, so that it is seen to be a hand; the worst nearest the way in
        lo, hi = WHERE[k]
        n = tries = 0
        while n < want[k] and tries < 5000:
            tries += 1
            s, f = g.uniform(max(lo-.6, .8), min(hi+.6, END-1.7)), g.uniform(.12, .66) if tries % 9 else g.uniform(.8, 1.5)
            f = f if g.random() < .5 else math.pi-f
            if abs(s-SHAFT) < 1. and abs(f-math.pi/2) < .6 or g.random() < .5+.5*math.sin(s*1.7+(2 if f > 1.5 else 0)):          # thick in some places, thin in others
                continue
            q = skin(s, f, .14)
            r = KINDS[k]["size"]
            if any((q[0]-a_)**2+(q[1]-b_)**2+(q[2]-c_)**2 < (.12+(r+r_)*.62)**2 for a_, b_, c_, r_ in P) or q[2] < .32:
                continue
            if np.linalg.norm((q-wall)[:2]) < 1.05 and q[2] < 1.7:          # nothing crowds the wall at the end
                continue
            curl = g.uniform(.9, 1.) if g.random() < .14 else g.uniform(.04, .26)
            # palm up and a little towards whoever comes in; from over a person's eyes they reach down, and one sees into them all the same
            row = (k, s, f, curl, int(g.integers(1e6)), -g.uniform(.45, 1.05), (g.uniform(-.35, .20), g.uniform(-.25, .25) if q[2] < 1.25 else g.uniform(-1.1, -.6)))
            M = mesh.Mesh()
            one(M, *row)
            t = np.concatenate([v[0].reshape(-1, 3) for v in M.parts[SKIN]])
            t = t[t[:, 2] < 2.12]
            if len(t) and np.linalg.norm(t[:, None, :2]-way[None], axis=2).min() < .62:          # room to walk between them, and under them
                continue
            P.append((*q, r))
            out.append((*row, None))
            n += 1
    return tuple(out)


def shut(P):
    """Whatever shows its back to a person in the room gets a second face there."""
    line = np.concatenate([np.stack([*(mid(s)+x*half(s)[0][:, None]*np.stack([along(s)[:, 1], -along(s)[:, 0]], -1)).T, np.full(len(s), z)], -1) for s in [np.linspace(.6, END-1.5, 24)] for x in (-.5, 0, .5) for z in (1.35, 1.7)])
    print(close(P, line), "thin faces are closed from behind")


def grow(row):
    k, s, f, curl, seed, roll, lean, name = row
    more = dict(faces=3400, scar=True, lengths=(1.0, 1.16, 1.08, .88)) if name == "scar.hand" else dict(faces=(620, 480, 420, 620, 620, 1150, 900, 820, 980)[k])
    return one(None, k, s, f, curl, seed, roll, lean, .15 if name == "scar.hand" else .12 if name else None, grown=True, **more)


def pieces():
    from concurrent.futures import ProcessPoolExecutor
    spots = []
    placed()
    with ProcessPoolExecutor(4) as E:
        skin_ = E.submit(walls)
        out = {f"Hands{i+1}": m for i, m in enumerate(E.map(length, range(4)))}
        made = list(E.map(grow, placed(), chunksize=4))
        skin_ = skin_.result()
    for (k, s, f, curl, seed, roll, lean, name), h in zip(placed(), made):
        M = out[f"Hands{min(3, int(np.searchsorted(CUTS[1:], s)))+1}"]
        for mat, rows in h.parts.items():
            M.parts.setdefault(mat, []).extend(rows)
        if name:
            a, b, d, size = one(mesh.Mesh(), k, s, f, curl, seed, roll, lean, .12)
            spots.append((name, a, d, b, size))
    sockets(out["Hands4"])
    shut(out)
    out = halves(out, skin_)
    out["Hands8"].spots = spots
    return out


def halves(P, wall):
    """Each length in two, by where along the room a face lies, so that no model is over 40,000 triangles and the game leaves out what is far off."""
    line = mid(np.linspace(0, END, 400))
    far = lambda X: np.linalg.norm(X[:, None, :2]-line[None], axis=2).argmin(1)/399*END
    out = {}
    of = [(mat, q, np.searchsorted(CUTS[1:4], far(np.asarray(q[0]).mean(1)))) for mat, rows in wall.parts.items() for q in rows]
    for i, m in enumerate(P.values()):
        for mat, q, w in of:
            if (w == i).any():
                m.parts.setdefault(mat, []).append(tuple(np.asarray(v)[w == i] for v in q))
        cut = (CUTS[i]+CUTS[i+1])/2
        a, b = mesh.Mesh(), mesh.Mesh()
        for mat, rows in m.parts.items():
            for q in rows:
                k = far(np.asarray(q[0]).mean(1)) < cut
                for h, on in ((a, k), (b, ~k)):
                    if on.any():
                        h.parts.setdefault(mat, []).append(tuple(np.asarray(v)[on] for v in q))
        for h in m.hulls:
            (a if far(np.asarray(h).mean(0)[None])[0] < cut else b).hulls.append(h)
        (a if CUTS[i] == 0 else b).boxes.extend(m.boxes)
        out[f"Hands{2*i+1}"], out[f"Hands{2*i+2}"] = a, b
    return out


def record(spots):
    """rooms/RoomOfHands/room.json, and its spots in the form of spots.json."""
    p, a = corner()
    door = [0., 0., 0.]
    R = lambda *v: [round(float(q), 3) for q in v]
    end = mid(END-3.4)
    m = mid(SHAFT)
    S = [dict(id=n, need="teel-fen", kind="thing", space="RoomOfHands", at=R(*q), turn=round(math.atan2(d[0], d[1]), 4), out=R(*b), size=round(z*.42, 3),
              **{"for": "a scar goes across the palm of this one" if n == "scar.hand" else "the place in a shut hand, left empty: a small thing that sank in the marsh"}, **({} if n == "scar.hand" else dict(ours="held"))) for n, q, d, b, z in spots]
    S.append(dict(id="body.wall", need="teel-fen", kind="body", space="RoomOfHands", at=R(*p, 0), turn=round(math.pi/2-a, 4), bearing=round(math.degrees(math.pi/2-a) % 360, 1), ours="held",
                  sockets=[R(p[0]-q*.20*math.sin(a), p[1]+q*.20*math.cos(a), .45) for q in (-1, 1)], clear=1.6, **{"for": "the point on the floor midway between the two sockets, and the way that somebody sitting there would look"}))
    lights = [dict(id="shaft", kind="daylight", at=R(*(m+along(SHAFT)*0), 2.45), radius=8., colour=[.80, .90, .82], strength=2.6, shadow=True, beam=R(*m, 0.), why="the one light from above: a beam of the game's own stands here"),
              dict(id="gap", kind="glow", at=R(*mid(.75), 1.75), radius=7.5, colour=[.78, .88, .84], strength=3., why="daylight that comes in with you through the gap"),
              dict(id="amber", kind="glow", at=R(*mid(END-2.6), 1.7), radius=4.2, colour=[1., .56, .18], strength=.8, why="the amber in the root at the far end")]
    lo = np.min([skin(s, f) for s in np.linspace(0, END, 60) for f in (0, 1.57, 3.14)], 0)
    hi = np.max([skin(s, f) for s in np.linspace(0, END, 60) for f in (0, 1.57, 3.14)], 0)
    line = [R(*mid(s), 0) for s in np.linspace(1.0, END-3.2, 12)]
    room = dict(shell="RoomOfHands", title="The room of hands", operator="nobody", arrival=[*R(*mid(1.3), 0), 0.],
                doors=[dict(id="teel-fen/hands/gap", slot="RoomOfHands", kind="entry", key="ARGTeelGap", position=door, turn=round(math.pi, 4), arrival=[*R(*mid(1.3), 0), 0.], leaf=False, partner="teel-fen/slump", what="the dark between two roots, from inside")],
                refs=[dict(id=f"teel-fen/hands/{i}", key=f"ARGTeelHands{i}", pos=[0., 0., 0.], turn=0., scale=1) for i in range(1, 9)],
                bounds=dict(lo=R(*lo), hi=R(*hi)), headroom=2.4, zones=[dict(zone="A", lo=R(lo[0], lo[1], 0), hi=R(*hi), floor=round(float(np.trapezoid(2*half(LEN)[0], LEN)), 1), headroom=2.4)],
                checks=dict(half_way=R(*m, 0), end=R(*end, 0), wall=R(*(p+1.1*V(math.cos(a), math.sin(a))), 0)), routes=dict(way=line),
                views=dict(way_in=[R(*mid(1.2), 1.62), R(*mid(7), 1.3), 24], half_way=[R(*mid(10.4), 1.62), R(*mid(16), 1.3), 24], end=[R(*mid(END-6.2), 1.62), R(*mid(END-1.4), .9), 26], back=[R(*mid(END-3), 1.62), R(*mid(END-9), 1.3), 24], mittens=[R(*(mid(3.6)+[.9, 0]), 1.62), R(*skin(5.0, 2.7)), 30], many=[R(*mid(6.2), 1.62), R(*skin(8.9, .55)), 30], good=[R(*(mid(21.6)-[.5, 0]), 1.62), R(*skin(23.0, .45)), 30], scar=[R(*(skin(END-3.1, .56, 1.05)[:2]), 1.62), R(*(skin(END-3.1, .56, .15)+(0, 0, .12))), 40], shut=[R(*skin(16.4, .75, 1.3)[:2], 1.62), R(*skin(16.4, .60, .2)), 38]),
                lights=lights, fires=[], plants=[], uses=[], serves=[], walls=[], people=[],
                reserves=[dict(role="held body", id="body.wall", position=[*R(*p, 0), round(a+math.pi/2, 4)], extent=[.9, .9, 1.1], built=False)],
                built=dict(by="the growers", **{"for": "nobody: it is where the growers learned to pare hands"}))
    return room, S


def write():
    P = pieces()
    room, S = record(P["Hands8"].spots)
    d = HERE/"draft"/"rooms"/"RoomOfHands"
    d.mkdir(parents=True, exist_ok=True)
    (d/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    (d/"spots.json").write_text(json.dumps(S, indent=1)+"\n")
    n = placed()
    # room to walk: how far from the middle of the way the nearest thing is, under 2.1 metres
    q = np.concatenate([r[0].reshape(-1, 3) for m in P.values() for r in m.parts.get(SKIN, [])])
    q = q[(q[:, 2] < 2.1) & (q[:, 2] > .1)]
    free = np.min(np.linalg.norm(q[:, None, :2]-mid(np.linspace(.8, END-2, 300))[None], axis=2))
    assert free > .55, f"a hand is {free:.2f} m from the middle of the way"
    print(f"{2*free:.2f} m clear between the hands,", len(n), "hands,", sum(m.count for m in P.values()), "triangles:", {k: (m.count, len(m.parts)) for k, m in P.items()}, "kinds", [sum(q[0] == k for q in n) for k in range(9)], f"{END:.1f} m long, half widths {half(np.linspace(1, END-2.5, 40))[0].min():.2f} to {half(np.linspace(1, END-2.5, 40))[0].max():.2f}")


if __name__ == "__main__":
    write()
