"""The nine leaves of Highwater: where each stands, how it is torn, what holds it up. Metres from the place's anchor, x east, y north, z over the water."""
import json
import math

import numpy as np

import leaf
import moss
from lite import collide
from stock import HERE, mesh, rand, unit

DECK = 6.4
# name: middle, radius, notch (degrees against the clock from east), and what leaf.Leaf takes
LAND = 78.                       # where on leaf 4 the bank is stepped onto
AT = {1: (-46.6, -17.2), 2: (-33., -8.), 3: (-19.4, -16.7), 4: (10., 19.), 5: (21.5, 3.), 6: (38.2, -7.5), 7: (56., -15.), 8: (74.3, -9.5), 9: (88.2, -.8)}
RAD = {1: 8.9, 2: 8.4, 3: 8.7, 4: 8.8, 5: 8.3, 6: 8.1, 7: 8.6, 8: 8.0, 9: 7.9}
LEAN = {2: (90., 20.2), 9: (32., 16.6)}         # the leaned ones: which side is low, by how many degrees
MID = {2: 4.02, 9: 3.97}                        # and the height of their middle


def toward(a, b):
    p, q = AT[a], AT[b]
    return math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))


def bank(x, y):
    """Leaf 4's north side has been trodden down onto the grass: 0.75 m lower at its lip."""
    a = np.degrees(np.arctan2(y, x))
    k = np.clip(1-np.abs((a-LAND+180) % 360-180)/30, 0, 1)
    k = k*k*(3-2*k)
    return -.84*k*np.clip((np.hypot(x, y)-5.6)/5., 0, 1.1)


SHAPE = {
    1: dict(notch=-98, open=[(22, 1.7)], low=[(-78, 1.9, .42)], tint=(1., 1., .96), keep=[(-3.6, -.6, 5.2)]),
    2: dict(notch=205, open=[(90, 3.6), (-48, 2.3), (-132, 2.3)], low=[(-90, 7.4, .10), (-22, 3., .62), (20, 2.6, .5), (160, 2., .35)], tint=(.96, .92, .72), keep=[(0, 0, 3.2), (0, 6, 3.2), (0, -6, 3.2)]),
    3: dict(notch=-64, open=[(160, 1.7)], low=[(20, 1.6, .55)], tint=(.94, 1., .92), keep=[(0, 0, 4.6)]),
    4: dict(notch=150, open=[(LAND, 4.4), (toward(4, 5), 1.8)], low=[(LAND+22, 2.4, .5), (LAND-24, 2., .35), (-120, 1.4, .6)], droop=bank, swell=lambda d: 1.5*leaf.bell(d, LAND, 26)**.7, tint=(1., .98, .86), pond=(-3.6, -2.6, 2.1), keep=[(2, 4, 3)]),
    5: dict(notch=215, open=[(toward(5, 4), 1.8), (toward(5, 6), 1.8)], low=[(-110, 2.2, .3)], pond=(1.2, 3.2, 2.5), tint=(.90, 1., .88)),
    6: dict(notch=100, open=[(toward(6, 5), 1.8), (toward(6, 7), 1.8)], low=[(48, 1.6, .5)], pond=(-.5, -4.3, 2.0), tint=(1., .96, .80)),
    7: dict(notch=118, open=[(toward(7, 6), 1.8), (toward(7, 8), 1.8)], low=[(-70, 3., .2)], pond=(3.6, -3.4, 2.7), tint=(.92, .98, .94), egg=.055),
    8: dict(notch=-135, open=[(toward(8, 7), 1.8), (toward(8, 9)-2, 2.0)], low=[(-14, 2.2, .55)], pond=(-1.6, 3.9, 2.1), tint=(1., 1., .90)),
    9: dict(notch=118, open=[(LEAN[9][0]+180, 2.1), (LEAN[9][0]-4, 6.4)], low=[(-112, 4.6, .10), (-22, 2.4, .5), (80, 2.2, .4), (150, 1.6, .5)], tint=(.90, .90, .70), gap=9., keep=[(5, 3, 3.2), (-5, -3, 3)]),
}


def make(n):
    L = leaf.Leaf(f"{n}", RAD[n], **SHAPE[n])
    return L


def lean(n):
    return leaf.tilt(*LEAN[n]) if n in LEAN else np.eye(3)


def on(n, x, y, z=0.):
    """A point of leaf n's own frame in the place's metres."""
    c = np.array([*AT[n], MID.get(n, DECK)])
    return c+lean(n) @ np.array([x, y, z], float)


def rim(n, deg, f=1., z=0.):
    """A point at an angle of leaf n, f of the way to its rim, in the place's metres, on its deck."""
    L = make(n)
    a = math.radians(deg)
    q = float(L.radius(a))*f
    p = np.array([q*math.cos(a), q*math.sin(a)])
    return on(n, *p, float(L.deck(p))+z)


# where a stalk stands in the mud, from its leaf's middle, and the two places it is pushed aside on its way up (share of its height, x, y)
STALK = {1: ((-1.2, 1.4), (.35, -1.5, .3), (.72, .7, -.5), .45), 3: ((1.9, -.8), (.3, 2.6, .5), (.70, -.6, .6), .42), 4: ((.6, -1.1), (.4, .9, -.6), (.75, .1, .2), .43),
         5: ((-2.2, -1.), (.4, -1.5, .6), (.75, .5, .5), .38), 6: ((1.1, 2.1), (.33, 1.9, 1.), (.7, -.7, -.4), .37), 7: ((-2.3, .6), (.38, -2.2, -.9), (.74, .4, -.6), .44), 8: ((1.6, 1.5), (.3, .5, 1.9), (.68, .5, -.7), .39)}


def stalks(ground):
    out = {}
    for n, (foot, a, b, r) in STALK.items():
        c = np.array(AT[n], float)
        z0, z1 = ground(*(c+foot))-.45, DECK-.13
        h = z1-z0
        out[n] = leaf.stalk(str(n), [(*(c+foot), z0), (*(c+a[1:]), z0+h*a[0]), (*(c+b[1:]), z0+h*b[0]), (*c, z1)], r, lid=(0, 0, 1.), ground=z0+.45)
    # the two that gave way: the stalk has folded, and the fold still props the leaf
    for n, foot, side, r in ((2, (-1.6, -3.4), (2.2, -1.9), .43), (9, (-3.2, 1.6), (1.3, 2.5), .41)):
        c = on(n, 0, 0, -.14)
        z0 = ground(c[0]+foot[0], c[1]+foot[1])-.45
        up = lean(n) @ (0, 0, 1.)
        k = np.array([c[0]+side[0], c[1]+side[1], (z0+c[2])/2+.05])
        a = np.array([c[0]+foot[0], c[1]+foot[1], z0])
        out[n] = leaf.stalk(f"{n}", [a, a+(k-a)*(.35, .35, .55)+(0, 0, .25), k+(0, 0, -.18), k+(0, 0, .22), k+(c-k)*(.6, .6, .55), c-up*.35, c], r, 32, kink=k, lid=up, ground=z0+.45)
    return out


def rail(M, L, side, y0, y1):
    """Posts through the leaf on both sides of the ramp, and a rope from each to the next. The leaf's own frame; the way runs along y."""
    from lite import craft
    from stock import ROPE, pole
    R = rand("highwater rail")
    up = L.level
    for s in (-1, 1):
        tops = []
        for y in np.linspace(y0, y1, 5):
            x = s*(side+R.uniform(-.05, .08))
            p = np.array([x, y+R.uniform(-.2, .2), 0.])
            p[2] = float(L.deck(p[:2]))
            lean_ = np.array([R.uniform(-.06, .06), R.uniform(-.06, .06), 0])
            h = R.uniform(.92, 1.06)
            pole(M, p-up*.32, p+up*h+lean_, .052, R, 6)
            tops.append(p+(up*h+lean_)*.90)
            craft.lashing(M, tops[-1], unit(up*h+lean_), .088, .088, 3, .016, ROPE, sides=8)
            M.hull([p+np.array([a, b, 0])+up*c for a in (-.06, .06) for b in (-.06, .06) for c in (0, .9)])
        for a, b in zip(tops, tops[1:]):
            q = craft.sag(a, b, .10, 7)
            craft.rope(M, [w+(a+(b-a)*k-w) @ np.array([0, 0, 1.])*np.array([0, 0, 1.])+(-up)*4*k*(1-k)*R.uniform(.14, .24) for k, w in zip(np.linspace(0, 1, len(q)), q)], .022, ROPE, sides=5)


def pieces(ground):
    import planks
    out = {}
    for n in AT:
        L = make(n)
        L.way = {2: (90, 1.5), 9: (LEAN[9][0], .9)}.get(n)
        M = L.mesh()
        T = mesh.Mesh()       # the treads are a piece of their own: a leaf with them in it is over the game's 6,000 a model
        L.level = lean(n).T @ np.array([0, 0, 1.])
        if n == 2:
            L.steps(T, 90, 1.5, -7.2, 7.9)
            rail(T, L, 1.86, -3.6, 7.3)
        if n == 9:
            L.steps(T, LEAN[9][0], .9, -6.8, 6.6, .95)
        out[f"Leaf{n}"] = leaf.carry(M, lean(n), (*AT[n], MID.get(n, DECK)))
        if T.count:
            collide.underfoot(T, np.concatenate([r[0] for rows in T.parts.values() for r in rows]), below=.3, skin=.09, thick=.12, pitch=.5, least=2.)
            out[f"Treads{n}"] = leaf.carry(T, lean(n), (*AT[n], MID.get(n, DECK)))
    for n, M in stalks(ground).items():
        out[f"Stalk{n}"] = M
    out["Moss9"] = moss.curtain(make(9), lambda p: on(9, *p), lean(9), LEAN[9][0])
    collide.underfoot(out["Moss9"], np.concatenate([q for rows in out["Moss9"].parts.values() for r in rows for q in (r[0], r[0][:, ::-1])]), skin=.15, thick=.1, least=.6)          # the mat over the leaf's edge: a foot stands on it
    for k, M in planks.pieces().items():
        out[k] = M
    import plan
    for k, M in out.items():
        leaf.carry(M, np.eye(3), -np.array(plan.origin(k)))
    return out
