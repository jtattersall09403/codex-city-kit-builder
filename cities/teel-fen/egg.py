"""The house: an egg of grown root, because the tree has never seen a house, but it knows eggs. And the slump, the way down between two roots.

The egg's doorway looks along -y. Its floor is trodden mud at 0.
"""
import math

import numpy as np

from stock import MOSS, MUD, SKIN, STRAND, Body, V, mesh, tube, unit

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


def doorway(Q):
    w, h = DOOR
    x, z = abs(Q[:, 0]), Q[:, 2]
    k = np.hypot(x/(w/2), np.maximum(z-(h-w*.75), 0)/(w*.75))-1
    return np.maximum(k*w/2, Q[:, 1]+.6)


def lip(Q):
    """A fold of the shell that has slid down and stands out over the cook's place, to the west of the doorway."""
    a = np.arctan2(Q[:, 1], Q[:, 0])
    t = (a+2.72+math.pi) % (2*math.pi)-math.pi          # its middle looks west and a little south
    w = np.clip(1-(t/.72)**2, 0, 1)
    r = np.hypot(Q[:, 0], Q[:, 1])
    out = RX-.05+1.62*w**.6
    o = np.clip((r-RX)/1.6, -.3, 1)
    z = 3.22-1.6*(.22*o+.26*o*o)-1.15*np.clip(t/.72, -1, 1)**2-.05*np.cos(t*9)          # it droops at its edge and runs down into the wall at both ends
    d = np.stack([r-out, abs(Q[:, 2]-z)-(.15-.09*np.clip(o, 0, 1)), 2.2-r], 1)
    return np.where(w > 0, d.max(1), .5+abs(t)*.3)


def house():
    M, B = mesh.Mesh(), Body(41)
    B.add(egg, 0)
    B.cut(lambda Q: egg(Q, WALL), .03)
    B.add(lip, .42)
    B.cut(doorway, .10)
    B.cut(lambda Q: np.maximum(np.hypot(Q[:, 0], Q[:, 1])-HOLE, 3.5-Q[:, 2]), .08)
    up = [Body(1).limb([(0, 0, -.6), (0, 0, 5.4)], [2.5, 2.5], n=2)]
    T, N = B.solid(.075, 2900, lo=(-4.6, -3.4, -.35), hi=(3.1, 3.1, 5.2), keep=lambda c: c[:, 2] > -.28)
    inside = np.linalg.norm(T.mean(1)-(0, 0, MID), axis=1) < 0
    M.tris(SKIN, T, B.bark(T, SKIN, up), np.where(inside[:, None, None], .8, 1.)*np.ones(T.shape), N)
    g = np.random.default_rng(8)

    def on(a, z, off=.02):
        k = (z-MID)/((TOP-MID) if z > MID else LOW)
        p = 1.92 if z > MID else BLUNT
        r = (RX+off)*max(0, 1-abs(k)**p)**(1/p)
        return V(r*math.cos(a), r*math.sin(a), z)
    # roots that hold it: up from the mud, wide of the doorway
    for i in range(9):
        a = -math.pi/2+.52+i*(2*math.pi-1.04)/8
        z = np.linspace(-.1, g.uniform(1.6, 3.9), 8)
        s = g.uniform(-.35, .35)
        lipped = abs((a+2.72+math.pi) % (2*math.pi)-math.pi) < .8
        z = np.linspace(-.1, 2.3 if lipped else z[-1], 8)
        B.lay(M, np.array([on(a+s*q/3, q) for q in z]), g.uniform(.07, .12), .25, STRAND, g.uniform(.85, 1.), 4, .3)
        d = V(math.cos(a), math.sin(a), 0)
        p = on(a, .12)
        if not lipped:
            tube(M, [p-d*.12+(0, 0, .10), p+d*.12+(0, 0, .03), p+d*.55+(0, 0, -.01), p+d*1.05-(0, 0, .16)], [.10, .11, .08, .05], 4, STRAND, .9, tip=False, turn=math.pi/4)
    # the doorway's two jambs, and the root that goes over it
    for q in (-1, 1):
        P = [(q*(.78+.03*math.sin(z*4)), -2.52-.10*z*(1.85-z)*.4, z) for z in np.linspace(-.1, 2.1, 7)]
        B.lay(M, np.array(P), .10, .7, STRAND, .95, 4, .4)
    a = np.linspace(-.1, math.pi+.1, 9)
    B.lay(M, np.stack([.80*np.cos(a), -2.35+0*a, 1.62+.92*np.sin(a)], -1), .10, .8, STRAND, .95, 4, .4)
    for i in range(6):       # inside: roots between the beds, up to the smoke hole
        a = (.70, 2.44, -.92, 4.06, 1.40, 1.74)[i]
        P = np.array([on(a+.12*math.sin(q*2+i), q, -WALL-.03) for q in np.linspace(.0, (4.3, 4.2, 3.2, 3.5, 4.4, 3.8)[i], 8)])
        B.lay(M, P, .06, .35, STRAND, .8, 4, .1)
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
    B.add(egg, 0)
    B.add(lip, .42)
    T, N = B.solid(.22, 420, lo=(-4.6, -3.4, -.35), hi=(3.1, 3.1, 5.2))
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
    tube(M, [(-.95, .01, 1.09), (-.3, 0, 1.075), (.4, .01, 1.085), (.98, 0, 1.12)], [.030, .034, .032, .020], 5, STRAND, 1.)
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
    B.skin(M, .06, 1150, STRAND, lo=(-4.2, -2.1, -.5), hi=(4.6, 1.5, 3.6), keep=lambda c: c[:, 2] > -.4)
    for L in (a, b):
        for i in range(3):
            B.strand(M, L, turn=2.1*i, twist=.9-.6*i, r=.085, n=11, tip=.4)
    g = np.random.default_rng(5)
    for i in range(9):       # small roots that hang over the opening, none below a head
        x = -.62+i*.155
        z = 2.62+.18*math.cos(x*2)
        L = g.uniform(.12, .32)
        tube(M, [(x, .12, z+.1), (x+.03*math.sin(i), .02, z-L*.5), (x+.06*math.sin(i*2), .03, z-L)], [.028, .020, .008], 3, STRAND, .8)
    # the bank it broke out of: torn mud from the foot of the slope up to the marsh, and the crust that is left over the way in
    n = 21
    x = np.linspace(-1, 1, n)
    x = np.sign(x)*(.30*abs(x)+.70*abs(x)**1.5)*4.0
    x[np.argmin(abs(x+.86))], x[np.argmin(abs(x-.86))] = -.86, .86
    up = np.exp(-(x/1.35)**2)
    rows = []
    for k, (z, y, h) in enumerate(((-.45, .02, 0), (.75, .16, 0), (1.45, .30, .15), (2.02, .62, .55), (2.30, 1.30, .50), (2.30, 2.6, .32), (1.80, 4.7, .0))):
        w = np.sin(x*2.3+k*1.9)*.10+np.sin(x*5.1+k*2.7)*.06
        rows.append(np.stack([x*(1+.04*k), y+(w if 0 < k < 6 else 0)+.05*abs(x), z+h*up+(.7*w if k > 1 else 0)-.10*np.clip(abs(x)-2.6, 0, 9)], -1))
    P = np.array(rows)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, n//2], axis=0), axis=1))]
    UV = np.stack([P[..., 0], np.broadcast_to(s[:, None], (7, n))], -1)/2.4
    C = np.array([.45, .62, .75, .9, 1., 1., 1.])[:, None]*np.ones((7, n))
    lo, hi = np.argmin(abs(x+.86)), np.argmin(abs(x-.86))
    for q in (slice(0, lo+1), slice(hi, n)):
        M.grid(MUD, P[:4, q], UV[:4, q], C[:4, q])
    M.grid(MUD, P[3:], UV[3:], C[3:])
    for i, q in enumerate(np.linspace(-3.0, 3.0, 9)):       # the fringe of fine roots that hangs from the torn edge
        if abs(q) < 1.0:
            continue
        j = np.interp(q, x, np.arange(n))
        e = np.array([np.interp(j, np.arange(n), P[3, :, k]) for k in range(3)])
        w, h = g.uniform(.38, .55), g.uniform(.45, .75)
        d = V(math.cos(.3*math.sin(i*2)), math.sin(.3*math.sin(i*2)), 0)
        M.quad(MOSS, e-d*w-(0, .16, h), e+d*w-(0, .16, h), e+d*w+(0, -.03, .10), e-d*w+(0, -.03, .10), [(.02+.2*(i % 3), .52), (.42+.2*(i % 3), .52), (.42+.2*(i % 3), .98), (.02+.2*(i % 3), .98)], .8)
    for s in (-1, 1):
        M.hull(np.array([(s*x, y, z) for x in (.80, 1.5) for y in (-.5, .7) for z in (-.4, 2.3)]))
        M.hull(np.array([(s*1.45, 0, -.4), (s*1.45, .9, -.4), (s*3.3, -2.2, -.4), (s*3.6, .9, -.4), (s*1.45, 0, 2.1), (s*1.45, .9, 2.1), (s*3.3, -2.2, 2.1), (s*3.6, .9, 2.1)]))
    M.hull(np.array([(x, y, z) for x in (-1.6, 1.6) for y in (0, 1.2) for z in (2.42, 2.95)]))
    M.hull(np.array([(x, y, z) for x in (-3.6, 3.6) for y, z in ((.9, 1.9), (.9, 2.35), (2.6, 2.35), (4.7, 1.75), (4.7, 1.5))]))
    return M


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
    M.poly(STRAND, [(-w/2-.18, 0, -.05), (w/2+.18, 0, -.05), *[((w/2+.18)*math.cos(q), 0, h-w/2+(w/2+.28)*math.sin(q)) for q in a]], col=.02)
    M.solid((0, .05, h/2), (w, .06, h))
    return M


if __name__ == "__main__":
    for f in (house, house_far, hearth, mouth, gap):
        m = f()
        print(f.__name__, m.count, {k: sum(len(r[0]) for r in v) for k, v in m.parts.items()}, [v.round(2).tolist() for v in m.bounds()], len(m.hulls))
