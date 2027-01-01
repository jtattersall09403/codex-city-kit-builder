"""Furniture that was led or left as the tree was cut: it is part of the wall and cannot be moved, so it is built with the room.

Tried first among the held pieces: saxhleel shelves, benches and beds. Their backs are flat boards on legs, and against a wall cut from living wood
they read as brought in. They stand beside these for all that is loose.

    shelf(M, c, n, w, z, deep)      a ledge led out of the wall at c (on the wall's face), looking along n;  gives its reserve
    bench(M, ...)  bunk(M, ...)  stump(M, ...)  eggs(M, ...)
A reserve is what room.json and furnish.json name the piece by.
"""
import math

import numpy as np

import rootkit as rk
from lite import strand
from rootkit import FIBRE, HEART, LIVE, STRAND, WOOD, sheet, spline, tube, unit


def slab(M, c, n, w, deep, z, thick=.07, seed=1, mat=HEART):
    """A pared top with a living edge, its back on the wall."""
    g = rk.rng(seed)
    n = np.append(np.asarray(n, float)[:2], 0)
    t = np.array([-n[1], n[0], 0])
    u = np.linspace(-1, 1, 11)
    front = deep*(1-.16*abs(u)**3+.05*np.sin(u*5+seed)+.03*np.sin(u*11+seed*2))
    B = np.asarray(c, float)*(1, 1, 0)+t*(u*w/2)[:, None]+(0, 0, z)-n*.06
    F = B+n*(front+.06)[:, None]
    X = np.stack([B, F])
    sheet(M, mat, X, np.stack([np.stack([u*0, u*0+deep]), np.stack([u*w/2]*2)], -1)/2.4+g.random(2), np.broadcast_to((0, 0, 1.), X.shape), .95)
    E = np.stack([F, F+n*.02-(0, 0, thick*.5), F-n*.03-(0, 0, thick), B-(0, 0, thick)])
    sheet(M, STRAND, E, np.stack([np.broadcast_to(u*w/2/2.4, (4, 11)), np.broadcast_to(np.array([0, .05, .1, .3])[:, None], (4, 11))], -1), np.stack([np.broadcast_to(unit(n+(0, 0, .5)), F.shape), np.broadcast_to(n, F.shape), np.broadcast_to(unit(n-(0, 0, 1.)), F.shape), np.broadcast_to((0, 0, -1.), F.shape)]), LIVE*.8)
    M.solid((*(np.asarray(c)[:2]+n[:2]*deep/2), z-thick/2), (w, deep, thick), math.atan2(n[1], n[0])+math.pi/2)
    return t


def reserve(i, role, c, n, w, deep, z, high, turn=None):
    """Its back on the wall, its front along n. A turned thing looks along its own +y."""
    n = np.asarray(n, float)[:2]
    p = np.asarray(c, float)[:2]+n*deep/2
    return dict(id=i, role=role, position=[round(float(p[0]), 3), round(float(p[1]), 3), round(float(z), 3), round(math.atan2(n[1], n[0])-math.pi/2 if turn is None else turn, 4)], extent=[round(w, 3), round(deep, 3), round(high, 3)], built=True)


def shelf(M, i, c, n, w=1.3, z=1.25, deep=.34, seed=1, floor=0.):
    t = slab(M, c, n, w, deep, z, .06, seed)
    n3 = np.append(np.asarray(n, float)[:2], 0)
    for k in (-1, 1):
        p = np.asarray(c, float)*(1, 1, 0)+t*k*w*.36
        tube(M, spline([p+(0, 0, z-.55)-n3*.05, p+n3*.10+(0, 0, z-.34), p+n3*(deep*.72)+(0, 0, z-.05)], 6), [.07, .05, .04], 5, STRAND, LIVE*.8, tip=False)
        tube(M, [p-n3*.95+(0, 0, z-.05), p-n3*.2+(0, 0, z-.055), p+n3*deep*.9+(0, 0, z-.06)], [.034, .036, .030], 5, STRAND, LIVE*.72, tip=True, round_=.3)          # the peg it lies on, driven through the wall behind it: a woven wall bends away from a straight shelf
    return reserve(i, "top", c, n, w, deep, floor, z-floor)


def bench(M, i, c, n, w=1.6, z=.44, deep=.46, seed=1):
    t = slab(M, c, n, w, deep, z, .09, seed)
    n3 = np.append(np.asarray(n, float)[:2], 0)
    for k in (-.38, .38):
        p = np.asarray(c, float)*(1, 1, 0)+t*k*w
        tube(M, spline([p+n3*(deep+.10)-(0, 0, .1), p+n3*deep*.8+(0, 0, z*.5), p+n3*deep*.55+(0, 0, z-.04)], 6), [.11, .075, .08], 6, STRAND, LIVE*.8, tip=False)
    return reserve(i, "seat", c, n, w, deep, 0., .9)


def stump(M, i, at, r=.62, z=.80, seed=1, role="top"):
    """A table that is the stump of a root that came up through the floor."""
    g = rk.rng(seed)
    a = np.linspace(0, 2*math.pi, 25)
    ph = g.uniform(0, 6, 3)
    k = 1+.05*np.sin(3*a+ph[0])+.04*np.sin(7*a+ph[1])
    q = np.array([1.0, .84, .70, .68, .86, 1.0, 1.0])
    h = np.array([-.02, .10, .30, .52, .70, .93, 1.0])*z
    at = np.asarray(at, float)
    X = np.stack([at[0]+q[:, None]*k*r*np.cos(a), at[1]+q[:, None]*k*r*np.sin(a), np.broadcast_to(at[2]+h[:, None], (7, 25))], -1)
    X[:3] += np.stack([.03*np.cos(a)*np.sin(4*a+ph[2]), .03*np.sin(a)*np.sin(4*a+ph[2]), 0*a], -1)[None]*np.array([1, .6, .2])[:, None, None]
    X[:, -1] = X[:, 0]
    N = unit(np.stack([np.broadcast_to(np.cos(a), (7, 25)), np.broadcast_to(np.sin(a), (7, 25)), np.broadcast_to(np.array([.6, .5, .1, -.2, -.4, 0, .5])[:, None], (7, 25))], -1))
    sheet(M, STRAND, X, np.stack([np.broadcast_to(h[:, None]/2.4, (7, 25)), np.broadcast_to(a/6.283*2, (7, 25))], -1), N, LIVE*.85)
    T = X[-1]
    v0, v1 = strand.rise(WOOD, "end")
    M.poly(HEART, T[:-1], T[:-1, :2]/2.4, .95)
    n = 10
    M.hull(np.array([(at[0]+r*.95*math.cos(t), at[1]+r*.95*math.sin(t), at[2]+v) for t in np.arange(n)*2*math.pi/n for v in (0, z)]))
    s = r*1.9
    return dict(id=i, role=role, position=[round(float(at[0]), 3), round(float(at[1]), 3), round(float(at[2]), 3), 0.], extent=[s*.74, s*.74, z], built=True)


def bunk(M, i, c, n, l=2.12, deep=.98, z=.42, seed=1, floor=0.):
    """A bed shelf on roots, its woven lattice strung between them; a pallet goes on it."""
    n3 = np.append(np.asarray(n, float)[:2], 0)
    t = np.array([-n3[1], n3[0], 0])
    c = np.asarray(c, float)*(1, 1, 0)+(0, 0, floor)
    for q0, q1 in ((0, .5), (.5, 1)):
        a, b = c+n3*(deep*q0)-t*l/2+(0, 0, z), c+n3*(deep*q1)+t*l/2+(0, 0, z)
        X = np.array([[a, a+t*l], [b-t*l, b]])
        strand.weave(M, X, np.broadcast_to((0, 0, 1.), X.shape), FIBRE, np.array([[0, l]]), .8)
    for q, r in ((.0, .05), (1.03, .070)):
        P = c+n3*(deep*q)+(0, 0, z-.045)
        tube(M, spline([P-t*(l/2+.12)-(0, 0, .05), P-t*l*.2+(0, 0, .01), P+t*l*.2-(0, 0, .005), P+t*(l/2+.12)-(0, 0, .05)], 9), [r, r*.9, r], 6, STRAND, LIVE*.95, tip=True)
    for k in (-1, 1):
        P = c+t*k*l/2
        tube(M, [P-n3*.08+(0, 0, z-.05), P+n3*(deep+.03)+(0, 0, z-.05)], [.05, .05], 6, STRAND, LIVE*.85, tip=True)
        tube(M, spline([P+n3*(deep+.12)-(0, 0, .15), P+n3*(deep-.02)+(0, 0, z*.55), P+n3*(deep+.05)+t*k*.06+(0, 0, z+.02), P+n3*(deep+.02)+t*k*.12+(0, 0, z+.34)], 8), [.10, .065, .06, .035], 6, STRAND, LIVE*.8, tip=True)
    M.solid((*(c+n3*deep/2)[:2], c[2]+z/2), (l, deep, z), math.atan2(n3[1], n3[0])+math.pi/2)
    return dict(reserve(i, "berth", c, n3, l, deep, floor+z+.03, 1.0), extent=[round(l, 3), round(deep, 3), 1.0])


def nest(M, at, r=.62, seed=1, h=.30):
    """An egg nest: moss and rootlets heaped in a ring. The eggs are the game's own (King of the Murkmire)."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    a = np.linspace(0, 2*math.pi, 21)
    q = np.array([.0, .42, .66, .84, 1.0, 1.16, 1.28])
    z = np.array([.06, .07, .20, h, h*.86, .10, -.05])
    X = np.stack([at[0]+q[:, None]*r*(1+.05*np.sin(5*a+seed))*np.cos(a), at[1]+q[:, None]*r*(1+.05*np.sin(5*a+seed))*np.sin(a), at[2]+z[:, None]+.03*np.sin(a*4+q[:, None]*7)*(q[:, None] > .1)], -1)
    X[:, -1] = X[:, 0]
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+1e-9)
    N = np.where(N[..., 2:] < 0, -N, N)
    sheet(M, rk.MUD, X, X[..., :2]/2.4, N, np.array([.6, .7, .8, 1., .95, .7, .5])[:, None]*np.array([.80, 1.0, .55]))
    for i in range(26):
        b = g.uniform(0, 6.28)
        k = g.uniform(.55, 1.2)
        p = at+(r*k*math.cos(b), r*k*math.sin(b), np.interp(k, q, z)+.02)
        d = np.array([-math.sin(b), math.cos(b), g.uniform(-.15, .2)])*g.uniform(.12, .30)*g.choice([-1, 1])
        tube(M, [p-d, p+(0, 0, .03), p+d], [.012, .016, .006], 3, STRAND, LIVE*g.uniform(.7, 1.1))
    import hang
    for i in range(330):          # moss and sedge pressed down in a ring, each blade bent over the rim
        b, k = g.uniform(0, 6.28), g.uniform(.50, 1.18)
        e = np.array([math.cos(b), math.sin(b), 0])
        s_ = np.array([-e[1], e[0], 0])*g.choice([-1, 1])
        p = at+e*r*k+(0, 0, np.interp(k, q, z)+.012)
        d = unit(s_+e*g.uniform(-.5, .7))*g.uniform(.05, .13)
        hang.straw(M, [p-d-(0, 0, .012), p+(0, 0, g.uniform(.006, .030)), p+d+(0, 0, np.interp(k+float(d @ e)/r, q, z)-np.interp(k, q, z)+.008)], [.008, .013, .003], np.array([(.42, .48, .20), (.62, .58, .28), (.30, .36, .15)][i % 3])*g.uniform(.55, 1.15), up=unit(e*.3+(0, 0, 1.)))
    M.hull(np.array([(at[0]+r*1.05*math.cos(t), at[1]+r*1.05*math.sin(t), at[2]+v) for t in np.arange(8)*rk.EIGHTH for v in (0, .16)]))
    return dict(id=f"nest-{seed}", role="top", position=[round(float(at[0]), 3), round(float(at[1]), 3), round(float(at[2])+.16, 3), 0.], extent=[r*1.2, r*1.2, .6], built=True)
