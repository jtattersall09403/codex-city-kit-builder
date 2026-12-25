"""The house: an egg of living root, reared as the figures were. And the slump, the way down between two roots.

The egg's doorway looks along -y. Its floor is trodden mud at 0.
"""
import math

import numpy as np

from stock import MOSS, MUD, SKIN, STRAND, Body, V, mesh, tube, unit
from grown import sheet, spline  # noqa: E402,I001

RX, TOP, MID, LOW = 2.75, 4.95, 1.85, 2.45       # half its width, its height, where it is widest, and how round it is below that
WALL = .18
BLUNT = 4.2          # the egg stands on its blunt end, so that three beds go round its floor
DOOR = (1.36, 2.36)
HOLE = .36
HEARTH = (-3.55, -1.35)          # the cook's fire, under the lip


def egg(Q, off=0.):
    z = Q[:, 2]-MID
    r = np.hypot(Q[:, 0], Q[:, 1])
    h = np.where(z > 0, TOP-MID, LOW)-off
    a = RX-off
    # blunter below than above
    p = np.where(z > 0, 1.92, BLUNT)
    k = ((r/a)**p+(abs(z)/h)**p)**(1/p)
    g = np.hypot(r/a**2, z/h**2)/np.maximum(k, 1e-6)
    return (k-1)/np.maximum(g, .2)


def husk(Q):
    """The outside of the egg: grown in folds that wrap round it on a slant, each lapping over the next, so that a seam runs up between them."""
    a = np.arctan2(Q[:, 1], Q[:, 0])
    z = Q[:, 2]
    k = (a+math.pi/2+.55)/(2*math.pi)*FOLDS-.62*(z-MID)-.10*np.sin(z*2.1+a*2)
    f = k-np.floor(k)
    lap = np.clip(f/.13, 0, 1)*(1-f)**.8          # up at once at a seam, then slowly down to the next
    fade = np.clip((TOP-.25-z)/.7, 0, 1)
    return egg(Q)-.21*lap*fade+.04


def edge(t):
    """The rim of the torn fold, for angles t from its middle."""
    a = t-2.72
    w = np.clip(1-(t/.72)**2, 0, 1)
    r = RX-.10+1.62*w**.6
    o = np.clip((r-RX)/1.6, -.3, 1)
    z = 3.22-1.6*(.22*o+.26*o*o)-1.15*np.clip(t/.72, -1, 1)**2-.05*np.cos(t*9)
    return np.stack([r*np.cos(a), r*np.sin(a), z+.05*np.sin(t*17)], -1)


FOLDS = 5
PROPS = [([(-2.24, -3.02, -.35), (-2.26, -2.98, .05), (-2.40, -2.86, .9), (-2.46, -2.62, 1.75), (-2.42, -2.36, 2.55)], [.20, .17, .105, .10, .16]),          # two roots have grown up under the fold and hold it
         ([(-3.95, .66, -.35), (-3.90, .62, .05), (-3.66, .46, .95), (-3.50, .40, 1.7), (-3.20, .36, 2.5)], [.19, .16, .10, .09, .15])]


def doorway(Q):
    w, h = DOOR
    x, z = abs(Q[:, 0]), Q[:, 2]
    k = np.hypot(x/(w/2), np.maximum(z-(h-w*.75), 0)/(w*.75))-1
    return np.maximum(k*w/2, Q[:, 1]+.6)


def lip(Q, short=0., drop=0.):
    """A fold of the shell that has slid down and stands out over the cook's place, to the west of the doorway."""
    a = np.arctan2(Q[:, 1], Q[:, 0])
    t = (a+2.72+math.pi) % (2*math.pi)-math.pi          # its middle looks west and a little south
    w = np.clip(1-(t/.72)**2, 0, 1)
    r = np.hypot(Q[:, 0], Q[:, 1])
    out = RX-.05+(1.62-short)*w**.6+.05*np.sin(t*23)+.04*np.sin(t*41+1)
    o = np.clip((r-RX)/1.6, -.3, 1)
    z = 3.22-1.6*(.22*o+.26*o*o)-1.15*np.clip(t/.72, -1, 1)**2-.05*np.cos(t*9)-drop*w          # it droops at its edge and runs down into the wall at both ends
    d = np.stack([r-out, abs(Q[:, 2]-z)-(.17-.06*np.clip(o, 0, 1))*(1 if not drop else .62), 2.2-r], 1)
    return np.where(w > 0, d.max(1), .5+abs(t)*.3)


def house():
    M, B = mesh.Mesh(), Body(41)
    B.fine = 1.3
    g = np.random.default_rng(8)
    def on(a, z, off=.02):
        k = (z-MID)/((TOP-MID) if z > MID else LOW)
        p = 1.92 if z > MID else BLUNT
        r = (RX+off)*max(0, 1-abs(k)**p)**(1/p)
        return V(r*math.cos(a), r*math.sin(a), z)
    # strands that wrap it: some climb to the left and some to the right, and they cross
    mid = lambda a: (a+2.72+math.pi) % (2*math.pi)-math.pi          # how far from the middle of the torn fold
    def past(a, z):
        """A strand's angles a at the heights z, taken round the doorway and the torn fold: on the side where it first comes near, all the way past."""
        a, side = np.array(a), [0, 0]
        for k in range(len(a)):
            for i, (c, w) in enumerate(((-math.pi/2, .47*np.clip((3.05-z[k])/.75, 0, 1)), (-2.72, .84*max(0, 1-abs((z[k]-3.25)/.95)**3)))):
                d = (a[k]-c+math.pi) % (2*math.pi)-math.pi
                if abs(d) < w+.12 and not side[i]:
                    side[i] = math.copysign(1, d)
                if side[i] and d*side[i] < w and abs(d) < 1.4:
                    a[k:] += side[i]*w-d
        return a
    B.add(lambda Q: egg(Q)+.05, 0)
    for n, r0, r1, lean in ((26, .055, .10, .30), (17, .11, .175, .52)):          # roots thick and thin that climb it to the left and to the right, cross, and split
        for i in range(n):
            a0, way = (i+g.uniform(-.3, .3))*2*math.pi/n, 1 if i % 2 else -1
            z = np.linspace(-.30, g.uniform(4.3, 4.92) if i % 4 else g.uniform(2.6, 3.8), 17)
            A = past(a0+way*lean*g.uniform(.6, 1.3)*np.maximum(z, 0)+g.uniform(.05, .12)*np.sin(z*g.uniform(1.4, 2.6)+i), z)
            r, o = g.uniform(r0, r1), .03 if r1 < .11 else .07
            B.sinew(np.array([on(a, q, o) for a, q in zip(A, z)]), np.array((1.35, 1.1, .95, .85, .55))*r, .045)
            if r1 > .11 and i % 3:
                k = int(g.integers(5, 10))
                b = past(A[k:]-way*np.linspace(0, g.uniform(.35, .8), 17-k), z[k:])
                B.sinew(np.array([on(a, q, .05) for a, q in zip(b, z[k:])]), np.array((.9, .8, .4))*r, .035)
    for h, q, r in ((4.90, .50, .085), (5.02, .45, .075), (5.13, .47, .065)):          # they close in a collar round the smoke hole
        t = np.linspace(0, 2*math.pi, 17)
        B.sinew(np.stack([q*np.cos(t), q*np.sin(t), h+.04*np.sin(t*2+h*9)], -1), [r, r*1.2, r], .04)
    for i in range(17):          # and past the collar their ends stand up torn, long and short, round the hole
        t, l = 2*math.pi*(i+g.uniform(-.35, .35))/17, g.uniform(.12, .62)
        c, s_, o = math.cos(t), math.sin(t), g.uniform(.02, .34)
        B.sinew([(.80*c, .80*s_, 4.66), (.57*c, .57*s_, 5.0), (.55*c-.05*s_, .55*s_+.05*c, 5.12+l*.4), ((.56+o)*c-.12*s_, (.56+o)*s_+.12*c, 5.10+l)], np.array([.10, .085, .07, .028])*g.uniform(.75, 1.2), .03)
    B.cut(lambda Q: egg(Q, WALL), .03)
    B.add(lip, .42)
    B.add(lambda Q: lip(Q, .55, .24), .10)          # the folds under it have slid less far, so its edge is three deep
    B.add(lambda Q: lip(Q, .98, .46), .10)
    for i in range(8):          # roots come down from the crown and run out over the fold to its torn edge
        t = -.52+1.04*(i+g.uniform(-.25, .25))/7
        e, c = edge(np.array([t]))[0]+(0, 0, .12), on(t*1.5-2.72+g.uniform(-.3, .3), 4.55)
        P = B.seat(spline([c, c*.45+e*.55+(0, 0, .25)+V(math.sin(i*2), math.cos(i*2), 0)*.16, e], 13), .03, most=.5)
        B.sinew(P, np.array((.6, 1., 1., .8, .55))*g.uniform(.07, .13), .04)
    B.cut(doorway, .10)
    q = np.linspace(-.68, .68, 13)
    roll = B.limb(edge(q), .085+.05*np.abs(np.sin(q*7+.4)), .05, n=26)          # the torn edge has healed into a roll
    a = np.linspace(-.42, math.pi+.42, 15)
    jamb = B.limb(np.stack([(DOOR[0]/2+.09)*np.where(abs(np.cos(a)) > .92, np.sign(np.cos(a))*.96, np.cos(a)), -2.52-.12*np.sin(np.clip(a, 0, math.pi)), np.where((a < 0) | (a > math.pi), -.2, 1.55+.86*np.sin(a))], -1),
                  .15+.035*np.sin(a*5), .07, n=30)          # and the doorway has a lip as thick as a leg
    props = [B.limb(P, R, .12, n=9) for P, R in PROPS]
    B.cut(lambda Q: np.maximum(np.hypot(Q[:, 0], Q[:, 1])-HOLE, 3.5-Q[:, 2]), .08)
    B.cut(lambda Q: egg(Q, WALL), .03)          # neither lip comes through to the inside
    up = [Body(1).limb([(0, 0, -.6), (0, 0, 5.4)], [2.5, 2.5], n=2)]
    T, N = B.solid(.042, 14600, lo=(-4.6, -3.4, -.35), hi=(3.3, 3.3, 5.95), agg=4, keep=lambda c: c[:, 2] > -.28)
    inner = egg(T.mean(1), WALL) < .10
    c = T.mean(1)
    near = np.stack([q.near(c)[0] for q in B.roots])
    bare = inner | ((near.min(0) > .03) & (lip(c) > .12))          # on the torn fold the bark goes with the roots that run out over it
    for k, L in ((bare, up), (~bare, B.roots)):
        t, n = T[k], N[k]
        a = B.hollow(t.reshape(-1, 3), n.reshape(-1, 3), reach=(.05, .12, .28), low=.14).reshape(-1, 3)
        m = B.hollow(t.mean(1), unit(n.mean(1)), reach=(.05, .12, .28), low=.14)[:, None]
        tint = (.78+.42*np.array([q.u0/3 for q in L])[near[:, k].argmin(0)])[:, None] if L is B.roots else .72
        M.tris(STRAND, t, B.bark(t, STRAND, L), np.repeat((np.minimum(a, .4*a+.6*m)*tint).reshape(-1, 1), 3, 1), n)

    # the doorway is bound round with it, and so are the torn edge and what holds it up
    B.weave(M, [[jamb]], gap=.085, r=.030, twist=1.6, over=.45, stray=0., seed=3, sides=5, step=.14)
    B.weave(M, [[roll]], gap=.080, r=.026, twist=2.2, over=.5, stray=1.2, seed=5, sides=5, step=.13)
    B.weave(M, [[q] for q in props], gap=.075, r=.024, twist=2., over=.45, stray=.12, seed=7, sides=5, step=.14)
    for i in range(46):          # where the fold tore, its strands stand out broken
        t = -.60+1.20*(i+g.uniform(-.4, .4))/45
        p = edge(np.array([t]))[0]
        d = unit(V(p[0], p[1], 0))
        l, w = g.uniform(.12, .46)*(1-.5*abs(t)), g.uniform(-.10, .10)
        e = V(-d[1], d[0], 0)*w
        o = g.uniform(-.09, .07)
        tube(M, [p-d*.22+(0, 0, o+.05), p+d*.03+(0, 0, o), p+d*(.05+l*.55)+e*.5+(0, 0, o-.05*l), p+d*(.05+l)+e+(0, 0, o-.42*l)], [.036, .034, .026, g.uniform(.006, .016)], 5, STRAND, g.uniform(.65, 1.12))
    for i in range(38):          # under it the strands run back into the wall, side by side
        t = -.55+1.10*i/37+g.uniform(-.012, .012)
        a = t-2.72
        w = max(0, 1-(t/.72)**2)
        R = np.linspace(RX+1.45*w**.6, RX-.06, 9)
        o = np.clip((R-RX)/1.6, -.3, 1)
        z = 3.22-1.6*(.22*o+.26*o*o)-1.15*(t/.72)**2-.05*math.cos(t*9)-.75
        B.wrap(M, np.stack([R*np.cos(a+.03*np.sin(R*4+i)), R*np.sin(a+.03*np.sin(R*4+i)), z], -1), g.uniform(.028, .055), .6, STRAND, g.uniform(.55, .85), ease=1)
    # its own roots run out over the mud
    for i in range(26):
        a = -math.pi/2+.44+(i+g.uniform(-.25, .25))*(2*math.pi-.88)/25
        d, p = V(math.cos(a), math.sin(a), 0), on(a, .12)
        if abs(mid(a)) < .78:          # the cook works there
            continue
        L = g.uniform(.5, 1.5)
        q = V(-d[1], d[0], 0)
        w, r, c = g.uniform(-.4, .4), g.uniform(.055, .125), g.uniform(.8, 1.05)
        F = lambda t: p+d*(.10+L*t)+q*(w*t*t*L+.07*math.sin(t*6+i)*L)
        h = g.uniform(.35, .95)
        tube(M, spline([on(a-w*.12, h, -.13), on(a, h*.45, .06), F(0)+(0, 0, .02), F(.35)-(0, 0, .02), F(.7)-(0, 0, .05), F(1.)-(0, 0, .22)], 10), [r*.45, r*.9, r*1.1, r*.8, r*.5], 6, STRAND, c, tip=False)
        for t, u in ((.30, 1), (.5, -1)):
            if L < .7:
                continue
            e, l, f = d*math.cos(.65*u)+q*math.sin(.65*u), L*g.uniform(.25, .5), F(t)
            tube(M, [f-(0, 0, .02), f+e*l*.5-(0, 0, .03), f+e*l-(0, 0, .14)], [r*.6, r*.45, r*.28], 5, STRAND, c*.95, tip=False)
    # what one sees through the doorway: roots that cross on the wall behind
    for i in range(44):          # within, the same weave seen from behind, and thicker roots between the beds that run up to the smoke hole
        a0 = i*2*math.pi/44+g.uniform(-.05, .05)
        way, big = 1 if i % 3 else -1, i % 4 == 0
        z = np.linspace(-.05 if big else g.uniform(-.05, 1.2), g.uniform(3.0, 4.3), 12)
        a = a0+way*g.uniform(.05, .24)*z+.06*np.sin(z*3+i)
        if np.any((abs((a+math.pi/2+math.pi) % (2*math.pi)-math.pi) < .42) & (z < 2.75)):
            continue
        B.wrap(M, np.array([on(q, h, -WALL-.03) for q, h in zip(a, z)]), g.uniform(.065, .085) if big else g.uniform(.030, .055), .35, STRAND, g.uniform(.95, 1.2) if big else g.uniform(.65, .95), ease=1, out=.5)
    tube(M, [(-2.0, .5, 3.72), (-.7, .10, 3.95), (.6, -.05, 3.93), (2.0, -.4, 3.70)], [.07, .055, .052, .065], 5, STRAND, .75, tip=False)       # the lamp hangs from this
    # the floor
    n = 14
    A = np.linspace(0, 2*math.pi, n+1)
    r = np.array([0., 1.3, 2.38])
    X = np.stack([r[:, None]*np.cos(A), r[:, None]*np.sin(A), np.broadcast_to(np.array([.03, .025, .02])[:, None], (3, n+1))], -1)
    M.grid(MUD, X, X[..., :2]/2.4, .85)
    for i in range(16):       # solids: staves of the shell in three heights, with the doorway left out
        a0, a1 = 2*math.pi*i/16, 2*math.pi*(i+1)/16
        m = (a0+a1)/2
        gap = abs((m+math.pi/2+math.pi) % (2*math.pi)-math.pi) < .30
        for z0, z1 in ((-.2, 1.2), (1.2, 2.4), (2.4, 3.7), (3.7, 4.8)):
            if gap and z0 < 2.3:
                continue
            M.hull(np.array([on(a, z, o)*(1, 1, 1) for a in (a0, a1) for z in (z0, z1) for o in (0, -WALL)]))
    for s in (-1, 1):
        M.solid((s*.92, -2.45, 1.1), (.40, .34, 2.6))
    M.solid((0, 0, -.18), (4.6, 4.6, .4))
    return M


def house_far():
    M, B = mesh.Mesh(), Body(41)
    B.add(husk, 0)
    B.add(lip, .42)
    T, N = B.solid(.18, 480, lo=(-4.6, -3.4, -.35), hi=(3.1, 3.1, 5.2))
    M.tris(SKIN, T, B.bark(T, SKIN, [Body(1).limb([(0, 0, -.6), (0, 0, 5.4)], [2.5, 2.5], n=2)]), 1., N)
    a = [(-.62, -2.70, 0), (.62, -2.70, 0), (.62, -2.76, 1.6), (0, -2.74, 2.2), (-.62, -2.76, 1.6)]
    M.poly(SKIN, a, col=.08)
    return M


def hearth():
    """The cook's fire bed: a pad of baked clay with a low rim. The pot, its stand and the fire are the game's."""
    M = mesh.Mesh()
    n = 11
    A = np.linspace(0, 2*math.pi, n+1)
    w = 1+.10*np.sin(A*3+1)+.05*np.sin(A*5)
    r, z = np.array([.72, .60, .50, .44, 0]), np.array([-.10, .09, .13, .05, .035])
    P = np.stack([r[:, None]*w*np.cos(A), r[:, None]*w*np.sin(A), np.broadcast_to(z[:, None], (5, n+1))], -1)
    C = np.repeat(np.array([.8, .75, .55, .28, .2])[:, None], n+1, 1)
    M.grid(MUD, P, P[..., :2]/2.4+np.stack([0*P[..., 2], P[..., 2]], -1), C)
    g = np.random.default_rng(4)
    for i in range(13):          # clods set round it, baked by the fire, and three burnt ends of root in the ash
        a, r = 2*math.pi*(i+g.uniform(-.25, .25))/13, g.uniform(.075, .125)
        c = V(.62*math.cos(a), .62*math.sin(a), .04)
        e = V(-math.sin(a), math.cos(a), 0)*r*1.1
        tube(M, [c-e*1.2, c-e*.8, c+(0, 0, r*.25), c+e*.8, c+e*1.2], [r*.35, r*.85, r, r*.8, r*.3], 6, MUD, g.uniform(.55, .95), turn=i, tip=False)
    for a in (.4, 2.3, 4.6):
        d = V(math.cos(a), math.sin(a), 0)
        tube(M, [d*.52+(0, 0, .17), d*.30+(0, 0, .11), d*.03+(0, 0, .06)], [.045, .050, .030], 6, STRAND, .22)
    M.solid((0, 0, 0), (1.1, 1.1, .2))
    return M


def rest():
    """Two forked roots set in the mud and a third laid across them, for spears to lean on. Tried first: the held weapon racks, which are sawn boards with iron."""
    M = mesh.Mesh()
    for q in (-1, 1):
        x = q*.62
        tube(M, [(x, 0, -.3), (x+.02*q, .02, .5), (x-.02*q, 0, 1.02)], [.050, .042, .040], 5, STRAND, .85, tip=False)
        for s in (-1, 1):
            tube(M, [(x-.02*q, 0, .96), (x-.02*q, s*.09, 1.10), (x-.01*q, s*.12, 1.27)], [.034, .028, .016], 4, STRAND, .9)
    for q in (-1, 1):          # out from the middle both ways, so that both its ends are whole
        tube(M, [(-.12*q, 0, 1.08), (.4*q, .01, 1.08), (.96*q, .005*q, 1.105)], [.026, .034, .024], 6, STRAND, 1.)
    M.solid((0, 0, .55), (1.3, .12, 1.1))
    return M


# --- the slump
SLUMP = dict(deep=2.05, long=7.2, wide=1.5)       # how far down it goes, how long the slope is, half its width at the foot
GATE = (1.42, 2.34)


def mouth():
    """The foot of the slump: two great roots that lean together, the dark between them, and the torn bank behind. The way in looks along -y."""
    M, B = mesh.Mesh(), Body(61)
    a = B.limb([(-1.75, -1.5, -.5), (-1.35, -.45, .25), (-1.08, .0, 1.2), (-.72, .10, 2.25), (.15, .15, 2.95), (1.4, .35, 3.0), (2.8, .5, 2.45), (4.1, .3, 1.75)], [.30, .36, .34, .33, .36, .34, .27, .15], .12, n=15)
    b = B.limb([(1.95, -1.1, -.5), (1.42, -.25, .3), (1.12, .05, 1.3), (.86, .22, 2.2), (.10, .45, 2.75), (-1.1, .8, 2.75), (-2.6, .8, 2.35), (-3.6, .4, 1.8)], [.26, .34, .32, .30, .32, .30, .24, .13], .12, n=15)
    c = c_ = B.limb([(.9, .60, 2.62), (1.7, .72, 2.56), (2.6, .80, 2.28), (3.4, .72, 1.88), (4.2, .5, 1.35)], [.22, .27, .27, .23, .12], .10, n=10)          # a third lies under the first, on the torn edge of the bank
    g = np.random.default_rng(5)
    B.fine = 1.2
    for L in (a, b, c):          # each is a bundle of roots that turn about one another
        for i in range(8):
            t, r = 2*math.pi*(i+g.uniform(-.2, .2))/8, g.uniform(.07, .13)
            u = np.linspace(.0, g.uniform(.8, 1.), 16)
            q = L.point(u*L.s[-1], t+g.uniform(.6, 1.5)*u*L.s[-1]*.35, -r*.25)
            B.sinew(q, r*np.interp(u, [0, .15, .7, 1], [1.15, 1, .85, .45]), .03)
    for L, ks in ((a, (2, 8, 9, 11, 12)), (b, (2, 8, 10, 11, 12))):          # they fork, and the small ones go into the bank
        for k in ks:
            p, t = L.P[k], L.T[k]
            e = unit(V(t[0]*.6, .9, -.35 if k > 3 else .1))
            l, r = g.uniform(.9, 1.6), L.R[k]*.42
            B.sinew(spline([p, p+e*l*.35+t*.12, p+e*l*.7+(0, 0, -.12), p+e*l+(0, .1, -.4)], 8), [r*1.3, r, r*.75, r*.4], .04)
    for i, (x, l) in enumerate(((-2.2, 1.), (-1.9, 1.5), (-1.5, 1.1), (2.3, 1.2), (1.9, 1.5), (1.65, .9))):          # and at the foot they spread over the mud
        s_ = np.sign(x)
        B.sinew(spline([(s_*1.35, -.35, .55), (x*.95, -.95, .10), (x+s_*l*.4, -1.3-.25*l, .03), (x+s_*l*.8+.1*math.sin(i), -1.5-.2*l, -.16)], 11), [.15, .13, .10, .05], .05)
    T, N = B.solid(.05, 7600, lo=(-4.4, -2.4, -.5), hi=(4.7, 2.3, 3.7), agg=4, keep=lambda c: c[:, 2] > -.4)
    o = B.hollow(T.reshape(-1, 3), N.reshape(-1, 3), reach=(.04, .10, .22), low=.14).reshape(-1, 3)
    c = T.mean(1)
    near = np.stack([q.near(c)[0] for q in B.roots])
    o = o*(.8+.4*np.array([q.u0/3 for q in B.roots])[near.argmin(0)])[:, None]
    M.tris(STRAND, T, B.bark(T, STRAND, B.roots), np.repeat(o.reshape(-1, 1), 3, 1), N)
    for i in range(27):       # small roots that hang over the opening, none below a head
        x = -.66+i*.0508
        z = 2.62+.18*math.cos(x*2)
        L, y = g.uniform(.10, .36), g.uniform(.0, .22)
        r = g.uniform(.008, .026)
        tube(M, spline([(x, y+.05, z+.12), (x+.04*math.sin(i), y-.05, z-L*.5), (x+.07*math.sin(i*2), y-.04, z-L)], 6), [r, r*.8, r*.25], 5, STRAND, g.uniform(.6, 1.05))
    # the bank it broke out of: torn mud from the foot of the slope up to the marsh, and the crust that is left over the way in
    n = 39
    x = np.linspace(-1, 1, n)
    x = np.sign(x)*(.30*abs(x)+.70*abs(x)**1.5)*4.0
    x[np.argmin(abs(x+.86))], x[np.argmin(abs(x-.86))] = -.86, .86
    up = np.exp(-(x/1.9)**2)*1.5          # the crust goes right up under the two roots
    rows = []
    for k, (z, y, h) in enumerate(((-.45, .02, 0), (.75, .16, 0), (1.45, .30, .15), (2.02, .62, .55), (2.30, 1.30, .50), (2.30, 2.6, .32), (1.80, 4.7, .0))):
        w = np.sin(x*2.3+k*1.9)*.10+np.sin(x*5.1+k*2.7)*.06
        rows.append(np.stack([x*(1+.04*k), y+(w if 0 < k < 6 else 0)+.05*abs(x), z+h*up+(.7*w if k > 1 else 0)-(.10+.42*(k > 2))*np.clip(abs(x)-2.5, 0, 9)], -1))
    P = np.array(rows)
    P = np.stack([np.stack([np.interp(np.linspace(0, 6, 25), np.arange(7), P[:, c, k]) for k in range(3)], -1) for c in range(n)], 1)          # clods and hollows, with a broken lip where the crust ends
    tt = np.linspace(0, 6, 25)[:, None]
    lump = lambda f, q: np.sin(P[..., 0]*f+q)*np.sin(P[..., 2]*f*1.3+P[..., 1]*f+q*2)
    d = .10*lump(2.6, .4)+.065*lump(5.8, 1.9)+.04*lump(11., 3.1)
    side, top = np.clip(1-abs(tt-1.6)/1.7, 0, 1), np.clip((tt-3.2)/.8, 0, 1)*np.clip((6-tt)/.8, 0, 1)
    keep = np.clip((abs(P[..., 0])-.95)/.4, 0, 1)
    P[..., 1] -= d*1.5*side*keep-.16*np.exp(-((tt-2.6)/.35)**2)*keep
    P[..., 2] += d*.9*top
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, n//2], axis=0), axis=1))]
    UV = np.stack([P[..., 0], np.broadcast_to(s[:, None], (25, n))], -1)/2.4
    C = np.interp(np.linspace(0, 6, 25), np.arange(7), [.45, .62, .62, .34, .42, .9, 1.])[:, None]*(1+2.2*np.clip(d, -.12, .12))
    lo, hi = np.argmin(abs(x+.86)), np.argmin(abs(x-.86))
    for q in (slice(0, lo+1), slice(hi, n)):
        M.grid(MUD, P[:13, q], UV[:13, q], C[:13, q])
    M.grid(MUD, P[12:], UV[12:], C[12:])
    for i in range(64):          # torn root ends all over the broken face, thick and thin
        c, k = int(g.integers(0, n)), int(g.integers(2, 12))
        p = P[k, c]
        if abs(p[0]) < 1.15:
            continue
        l, r = g.uniform(.10, .38), g.uniform(.014, .042)
        e = unit(V(g.uniform(-.5, .5), -1, g.uniform(-.5, .25)))
        tube(M, spline([p-e*.30, p+e*l*.45, p+e*l*.8+(g.uniform(-.08, .08), 0, -.10*l), p+e*l+(g.uniform(-.12, .12), 0, -.28*l)], 7), [r, r*.9, r*.65, r*(.2 if i % 3 else .6)], 5, STRAND, g.uniform(.6, 1.08))
    banks(M, np.random.default_rng(29))
    # solid where it is drawn, and nowhere else: the crust and the torn face in small slabs of their own points, and the great roots ring by ring.
    # The banks of the way in are the ground's, which is solid itself
    slab = lambda a, b, c, e, back: M.hull(np.concatenate([P[a:b, c:e].reshape(-1, 3), P[a:b, c:e].reshape(-1, 3)+back]))
    for c in range(0, n-1, 3):
        for k in range(12, 24, 3):
            slab(k, k+4, c, c+4, (0, 0, -.12))
    for q0, q1 in ((0, lo), (hi, n-1)):
        cuts = np.unique(np.linspace(q0, q1, 4).round().astype(int))
        for c, e in zip(cuts, cuts[1:]):
            for k in range(0, 12, 4):
                slab(k, k+5, c, e+1, (0, .25, 0))
    turn = np.arange(8)*math.pi/4
    for L in (a, b, c_):
        at = np.unique(np.linspace(0, len(L.P)-1, 8 if L is not c_ else 5).round().astype(int))
        rings = [L.point(np.full(8, L.s[k]), turn, .03) for k in at]
        for p, q in zip(rings, rings[1:]):
            M.hull(np.concatenate([p, q]))
    return M


def banks(M, g):
    """Bare roots that the slip has laid open run down both banks of the way in, and out over its floor."""
    import plan
    x0, y0 = plan.GATE[:2]
    z0 = float(plan.ground(x0, y0-.6))
    h = lambda x, y: float(plan.ground(x0+x, y0+y))-z0
    for i in range(18):
        s, y = (-1, 1)[i % 2], -.9-5.0*(i//2)/9+g.uniform(-.3, .3)
        far, r = g.uniform(2.7, 4.3), g.uniform(.030, .075)
        near, way = g.uniform(1.3, 2.1), g.uniform(-1.6, 1.6)
        u = np.linspace(0, 1, 15)
        x = s*(far+(near-far)*u)+.16*np.sin(u*g.uniform(5, 9)+i)
        Y = np.minimum(y+way*u+.20*np.sin(u*g.uniform(4, 8)+i*2), -.7)
        P = np.array([(a, b, h(a, b)-r*.15) for a, b in zip(x, Y)])          # it lies half in the earth, and dips under here and there
        P[:, 2] -= .07*np.maximum(0, np.sin(u*11+i*1.7))
        P[[0, -1], 2] -= .30
        tube(M, P, [r*.8, r*1.1, r, r*.8, r*.4], 6, STRAND, g.uniform(.55, .85), tip=False)
        if i % 2 == 0:          # some fork on the way down
            q = 1 if i % 4 else -1
            Q = np.array([(P[5][0]-s*.9*v, min(P[5][1]+q*1.1*v, -.7), 0) for v in np.linspace(0, 1, 8)])
            Q[:, 2] = [h(a, b)-r*.1 for a, b, _ in Q]
            Q[-1, 2] -= .30
            Q[0] = P[5]          # out of the middle of the first
            tube(M, Q, [r*.8, r*.6, r*.5, r*.25], 5, STRAND, g.uniform(.5, .8), tip=False)


def mouth_far():
    """The two roots alone, thick and plain."""
    M = mesh.Mesh()
    for P, R in (([(-1.5, -.8, -.4), (-1.08, .0, 1.2), (-.4, .12, 2.6), (1.4, .35, 3.0), (4.1, .3, 1.75)], [.34, .34, .34, .34, .15]), ([(1.6, -.6, -.4), (1.12, .05, 1.3), (.5, .3, 2.5), (-1.1, .8, 2.75), (-3.6, .4, 1.8)], [.33, .32, .30, .30, .13])):
        tube(M, P, R, 5, STRAND, .9)
    return M


def gap():
    """The dark between the two roots: what the player acts on. No leaf."""
    M = mesh.Mesh()
    w, h = GATE
    a = np.linspace(0, math.pi, 9)
    a = np.concatenate([[-.55], a, [math.pi+.55]])
    ring = lambda k, y: np.array([((w/2+k)*np.clip(math.cos(q)*(1 if 0 <= q <= math.pi else 1.17), -1, 1), y+.05*math.sin(q*7+y*9), h-w/2+(w/2+k)*math.sin(q) if 0 <= q <= math.pi else -.12) for q in a])
    P = np.array([ring(.36, 0), ring(.24, .22), ring(.10, .55), ring(.0, .95)])          # a throat of mud that goes back into the dark
    N = unit(np.stack([-P[..., 0], 0*P[..., 0], h-w/2-P[..., 2]], -1))
    sheet(M, MUD, P, np.stack([np.broadcast_to(np.arange(4)[:, None]*.13, P.shape[:2]), np.broadcast_to(np.arange(len(a))[None]*.17, P.shape[:2])], -1), N, np.array([.50, .22, .05, 0.])[:, None]*np.ones((1, 3)))
    M.poly(MUD, [*P[3]], col=0.)
    M.solid((0, .05, h/2), (w, .06, h))
    return M


if __name__ == "__main__":
    for f in (house, house_far, hearth, mouth, gap):
        m = f()
        print(f.__name__, m.count, {k: sum(len(r[0]) for r in v) for k, v in m.parts.items()}, [v.round(2).tolist() for v in m.bounds()], len(m.hulls))
