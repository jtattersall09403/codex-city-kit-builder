"""Sap of the Hist: pools that are a liquid and never a coloured plane, runnels, drips, walls glazed with it, taps and their cups.

    pool(M, outline, z)              a lip of set sap, a skin that swells to it, islands of root in it
    drips(M, pts)   run(M, line)     what falls and what flows;   glaze(M, skin, ...)   set sap over a wall
    taps(M, face, n)                 bone taps driven into wood, a cup under some of them
"""
import math

import numpy as np

import rootkit as rk
from rootkit import AMBER, STRAND, mesh, sheet, spline, tube, unit

BONE = np.array([1.5, 1.42, 1.20])


def blob(x, y, r, seed=1, long=1., turn=0.):
    """The outline of a pool: round, drawn out `long` times along `turn`, with bays in it."""
    p = rk.rng(seed).uniform(0, 6.28, 3)
    a = np.linspace(0, 2*math.pi, 33)[:-1]
    k = r*(1+.16*np.sin(2*a+p[0])+.10*np.sin(3*a+p[1])+.06*np.sin(5*a+p[2]))
    X, Y = k*np.cos(a)*long, k*np.sin(a)
    return np.column_stack([x+X*math.cos(turn)-Y*math.sin(turn), y+X*math.sin(turn)+Y*math.cos(turn)])


def pool(M, ring, z=0., seed=1):
    """ring: its outline, counter-clockwise (x, y), from `blob` or any closed line."""
    P = np.asarray(ring, float)
    c = P.mean(0)
    P = np.vstack([P, P[:1]])
    q = np.array([1.10, 1.04, .985, .93, .60, .30, .0])
    h = np.array([-.05, .018, .022, .012, .020, .028, .030])
    X = np.stack([np.concatenate([c+(P-c)*k, np.full((len(P), 1), z+v)], 1) for k, v in zip(q, h)])
    X[3:, :, 2] += .010*np.sin(X[3:, :, 0]*4+seed)*np.sin(X[3:, :, 1]*3.1)
    N = np.broadcast_to((0, 0, 1.), X.shape).copy()
    N[:3, :, :2] = np.array([.9, .1, -.7])[:, None, None]*unit(P-c)
    N = unit(N)
    r = np.linalg.norm(P-c, axis=1).mean()
    c_ = np.repeat(np.repeat(np.array([.22, .34, .5, .8, .95, 1., 1.])[:, None], len(P), 1)[..., None], 3, -1)
    sheet(M, AMBER, X, X[..., :2]/1.2, N, c_)


def drips(M, pts, seed=1, long=.8, r=.05):
    """Sap that hangs from each point and has set, with a bead at its end."""
    g = rk.rng(seed)
    for p in pts:
        p = np.asarray(p, float)
        for i in range(int(g.integers(1, 4))):
            o = p+(g.uniform(-.14, .14), g.uniform(-.14, .14), .05)
            l, k = long*g.uniform(.3, 1.), r*g.uniform(.6, 1.3)
            tube(M, [o, o-(0, 0, l*.35), o-(0, 0, l*.8), o-(0, 0, l)], [k*1.6, k*.7, k*.45, k*.85], 6, AMBER, 1.1)


def run(M, line, r=.10, seed=1):
    """A runnel down a wall or over a floor: flat, thick at its end."""
    P = spline(line, 10)
    tube(M, P, [r*.5, r*.8, r, r*1.4], 6, AMBER, 1., flat=.45, up=(0, 0, 1.) if abs(P[-1][2]-P[0][2]) < .5*np.linalg.norm(P[-1]-P[0]) else None)


def glaze(M, skin, s0, s1, f0, f1, inward, thick=.16, seed=1, n=(12, 10)):
    """Set sap over the wall skin(s, f): thickest in the middle, its edge sinking into the wood. Returns place(u, v, deep) for what is stuck in it."""
    g = rk.rng(seed)
    ph = g.uniform(0, 6.28, 4)
    u, v = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1]), indexing="ij")
    s, f = s0+(s1-s0)*u, f0+(f1-f0)*v
    k = np.clip(np.sin(u*math.pi), 0, 1)**.5*np.clip(np.sin(v*math.pi), 0, 1)**.5
    k = k*(1+.35*np.sin(u*7+ph[0])*np.sin(v*6+ph[1]))-.28-.12*np.sin(u*13+v*9+ph[2])
    P, D = skin(s, f), inward(s, f)
    X = P+D*(k*thick)[..., None]
    N = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)))
    N = np.where((N*D).sum(-1, keepdims=True) < 0, -N, N)
    sheet(M, AMBER, X, np.stack([s*.8, f*1.6], -1), N, np.repeat(np.clip(.55+1.1*k, .3, 1.25)[..., None], 3, -1))
    return lambda a, b, d=.0: (skin(s0+(s1-s0)*a, f0+(f1-f0)*b)+inward(s0+(s1-s0)*a, f0+(f1-f0)*b)*(thick*.55+d))


def tap(M, p, out, r=.022, long=.22, cup=False, clay=None, seed=0):
    """A bone tap at p, sloping down as it leaves the wood; a clay cup hangs under it on a cord."""
    p, o = np.asarray(p, float), unit(np.asarray(out, float))
    e = p+o*long-(0, 0, long*.28)
    tube(M, [p-o*.06, (p+e)/2, e], [r*1.5, r*1.1, r], 5, rk.HIDE if False else STRAND, BONE)
    if cup:
        c = e-(0, 0, .30)
        rk.wand(M, [e+(0, 0, .02), c+(0, 0, .16)+o*.07], .006, row="rope", sides=3)
        rk.wand(M, [e+(0, 0, .02), c+(0, 0, .16)-o*.07], .006, row="rope", sides=3)
        v0, v1 = rk.GOODS.rows["ware0"]
        a = np.linspace(0, 2*math.pi, 10)
        q, z = np.array([.045, .085, .105, .100, .090, .06, 0]), np.array([0, .03, .10, .16, .155, .11, .10])
        X = np.stack([c[0]+q[:, None]*np.cos(a), c[1]+q[:, None]*np.sin(a), np.broadcast_to(c[2]+z[:, None], (7, 10))], -1)
        N = unit(np.stack([np.array([1, 1, 1, 0, -1, -1, 0])[:, None]*np.cos(a), np.array([1, 1, 1, 0, -1, -1, 0])[:, None]*np.sin(a), np.broadcast_to(np.array([-.5, -.2, 0, 1, .3, .6, 1])[:, None], (7, 10))], -1))
        sheet(M, rk.GOODS.mat, X[:5], np.stack([np.broadcast_to(a/6.28*.6, (5, 10)), np.broadcast_to(np.interp(z[:5], [0, .16], [v0+.01, v1-.01])[:, None], (5, 10))], -1), N[:5], 1.)
        sheet(M, AMBER, X[4:], X[4:, :, :2]*2, N[4:], 1.1)


def taps(M, face, n=24, seed=1, cups=.35, keep=None):
    """face(u, v) -> (point, the way it looks), u and v from 0 to 1. Old taps stand far apart, the newest so close that they touch."""
    g = rk.rng(seed)
    for i in range(n):
        if i % 3:
            u, v = np.clip(np.array([.62, .5])+g.normal(0, .10, 2), .02, .98)
        else:
            u, v = g.random(2)
        p, o = face(float(u), float(v))
        if keep and not keep(p):
            continue
        tap(M, p, o, g.uniform(.028, .048), g.uniform(.26, .52), g.random() < cups and o[2] < .5, seed=i)
