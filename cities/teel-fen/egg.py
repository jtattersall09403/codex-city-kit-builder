"""The house: an egg of grown root, because the tree has never seen a house, but it knows eggs. And the slump, the way down between two roots.

The egg's doorway looks along -y. Its floor is trodden mud at 0.
"""
import math

import numpy as np

from stock import MUD, SKIN, STRAND, Body, V, mesh, tube, unit

RX, TOP, MID, LOW = 2.75, 4.95, 1.85, 2.45       # half its width, its height, where it is widest, and how round it is below that
WALL = .24
DOOR = (1.36, 2.36)
HOLE = .36
HEARTH = (-3.55, -1.35)          # the cook's fire, under the lip


def egg(Q, off=0.):
    z = Q[:, 2]-MID
    r = np.hypot(Q[:, 0], Q[:, 1])
    h = np.where(z > 0, TOP-MID, LOW)-off
    a = RX-off
    # blunter below than above
    p = np.where(z > 0, 1.92, 2.2)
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
    z = 2.98-(r-RX)*.20-.10*np.cos(t*4)
    d = np.stack([r-out, abs(Q[:, 2]-z)-.075, 2.2-r], 1)
    return np.where(w > 0, d.max(1), .5+abs(t)*.3)


def house():
    M, B = mesh.Mesh(), Body(41)
    B.add(egg, 0)
    B.cut(lambda Q: egg(Q, WALL), .03)
    B.add(lip, .16)
    B.cut(doorway, .10)
    B.cut(lambda Q: np.maximum(np.hypot(Q[:, 0], Q[:, 1])-HOLE, 3.5-Q[:, 2]), .08)
    up = [Body(1).limb([(0, 0, -.6), (0, 0, 5.4)], [2.5, 2.5], n=2)]
    T, N = B.solid(.075, 2900, lo=(-4.6, -3.4, -.35), hi=(3.1, 3.1, 5.2), keep=lambda c: c[:, 2] > -.28)
    inside = np.linalg.norm(T.mean(1)-(0, 0, MID), axis=1) < 0
    M.tris(SKIN, T, B.bark(T, SKIN, up), np.where(inside[:, None, None], .8, 1.)*np.ones(T.shape), N)
    g = np.random.default_rng(8)

    def on(a, z, off=.02):
        k = (z-MID)/((TOP-MID) if z > MID else LOW)
        p = 1.92 if z > MID else 2.2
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
        a = (.80, 2.34, .10, 3.04, 1.25, 1.90)[i]
        P = np.array([on(a+.12*math.sin(q*2+i), q, -WALL-.03) for q in np.linspace(.0, (4.3, 4.2, 3.2, 3.5, 4.4, 3.8)[i], 8)])
        B.lay(M, P, .075, .35, STRAND, .8, 4, .35)
    # the floor
    n = 14
    A = np.linspace(0, 2*math.pi, n+1)
    r = np.array([0., 1.3, 2.52])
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
    B.add(lip, .16)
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
    # the bank it broke out of: mud, from the roots out and up to the marsh, behind and at both sides
    n = 15
    t = np.linspace(-1, 1, n)
    rows = []
    for k, (o, z, y) in enumerate(((0, -.35, .0), (.22, 1.15, .12), (.55, 2.3, .55), (1.1, 2.28, 1.5))):
        X = np.sign(t)*(abs(t)**.9)*(3.2+o)
        Yv = y+(-3.9*np.clip(abs(t)-.42, 0, 1)**1.15)*(1+.05*k)
        Zv = np.full(n, z)
        if 0 < k < 3:
            Yv = Yv+.10*np.sin(t*9+k*2)
            Zv = Zv+.07*np.sin(t*7+k)
        rows.append(np.stack([X, Yv, Zv], -1))
    P = np.array(rows)
    gate = abs(P[0, :, 0]) < .86
    UV = np.stack([P[..., 0]/2.4, P[..., 2]/2.4+P[..., 1]*.2], -1)
    C = np.array([.55, .75, .95, 1.])[:, None]*np.ones((4, n))
    lo, hi = np.flatnonzero(~gate & (P[0, :, 0] < 0))[-1], np.flatnonzero(~gate & (P[0, :, 0] > 0))[0]
    for q in (slice(0, lo+1), slice(hi, n)):
        M.grid(MUD, P[:, q], UV[:, q], C[:, q])
    M.grid(MUD, P[2:, lo:hi+1], UV[2:, lo:hi+1], C[2:, lo:hi+1])
    for s in (-1, 1):
        M.hull(np.array([(s*x, y, z) for x in (.80, 1.5) for y in (-.5, .7) for z in (-.4, 2.3)]))
        M.hull(np.array([(s*1.45, 0, -.4), (s*1.45, .9, -.4), (s*3.3, -2.2, -.4), (s*3.6, .9, -.4), (s*1.45, 0, 2.1), (s*1.45, .9, 2.1), (s*3.3, -2.2, 2.1), (s*3.6, .9, 2.1)]))
    M.hull(np.array([(x, y, z) for x in (-1.6, 1.6) for y in (0, 1.2) for z in (2.42, 2.95)]))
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
