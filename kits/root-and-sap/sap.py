"""Sap of the Hist: pools that are a liquid and never a coloured plane, runnels, drips, walls glazed with it, taps and their cups.

    pool(M, outline, z)              a lip of set sap, a skin that swells to it, islands of root in it
    drips(M, pts)   run(M, line)     what falls and what flows;   glaze(M, skin, ...)   set sap over a wall
    taps(M, face, n)                 bone taps driven into wood, a cup under some of them
"""
import math

import numpy as np

import rootkit as rk
from lite import strand
from rootkit import AMBER, STRAND, mesh, sheet, spline, tube, unit

BONE = np.array([1.5, 1.42, 1.20])


def blob(x, y, r, seed=1, long=1., turn=0.):
    """The outline of a pool: round, drawn out `long` times along `turn`, with bays in it."""
    p = rk.rng(seed).uniform(0, 6.28, 3)
    a = np.linspace(0, 2*math.pi, 33)[:-1]
    k = r*(1+.16*np.sin(2*a+p[0])+.10*np.sin(3*a+p[1])+.06*np.sin(5*a+p[2]))
    X, Y = k*np.cos(a)*long, k*np.sin(a)
    return np.column_stack([x+X*math.cos(turn)-Y*math.sin(turn), y+X*math.sin(turn)+Y*math.cos(turn)])


def pool(M, ring, z=0., seed=1, lip=True):
    """ring: its outline, counter-clockwise (x, y), from `blob` or any closed line. The ground is worn into a rim round it, and the sap stands in the hollow, below that rim."""
    P = np.asarray(ring, float)
    c = P.mean(0)
    P = np.vstack([P, P[:1]])
    g = rk.rng(seed)
    n, r = len(P), np.linalg.norm(P-c, axis=1).mean()
    a = np.linspace(0, 2*math.pi, n)
    ph = g.uniform(0, 6.28, 3)
    if lip:          # the rim: earth and rootlets, stained by what has run over it
        w = min(.34, .16+.10*r)*(1+.35*np.sin(3*a+ph[0])+.25*np.sin(7*a+ph[1]))
        d = unit(P-c)
        o = np.array([1.5, .95, .45, .10, -.12])
        h = np.array([-.03, .028, .050, .034, -.02])
        X = np.stack([np.concatenate([P+d*(w*k)[:, None], (z+v+.012*np.sin(9*a+ph[2])*(v > 0))[:, None]], 1) for k, v in zip(o, h)])
        N = unit(np.stack([np.concatenate([d*k, np.full((n, 1), 1.)], 1) for k in (.2, .4, .0, -.7, -.9)]))
        sheet(M, rk.MUD, X, X[..., :2]/2.4, N, np.array([.85, .80, .72, .50, .34])[:, None, None]*np.array([1., .86, .66])*np.ones((1, n, 1)))
    q = np.array([1.02, .93, .60, .30, .0])
    X = np.stack([np.concatenate([c+(P-c)*k, np.full((n, 1), z+v)], 1) for k, v in zip(q, (.016, .010, .012, .014, .014))])
    X[1:, :, 2] += .006*np.sin(X[1:, :, 0]*4+seed)*np.sin(X[1:, :, 1]*3.1)
    N = np.broadcast_to((0, 0, 1.), X.shape).copy()
    N[0, :, :2] = -.6*unit(P-c)
    c_ = np.repeat(np.repeat(np.array([.24, .46, .70, .78, .80])[:, None], n, 1)[..., None], 3, -1)
    sheet(M, AMBER, X, X[..., :2]/1.2, unit(N), c_)
    for i in range(max(2, round(r*2.5))):          # a root or two that lies across its edge
        b = g.uniform(0, 6.28)
        e, s = np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0])
        k = float(np.interp(b, a, np.linalg.norm(P-c, axis=1)))
        m, l, t = np.array([*c, z]), g.uniform(.3, .8), g.uniform(.018, .045)
        tube(M, spline([m+e*(k+.25)+s*l-(0, 0, .03), m+e*(k+.06)+s*l*.5+(0, 0, .05), m+e*(k*.92)+(0, 0, .035), m+e*(k*.8)-s*l*.4-(0, 0, .03)], 8), [t, t*1.1, t*.5], 5, STRAND, rk.LIVE*g.uniform(.6, .9), tip=False)


def above(M, p, most=6.):
    """The nearest surface of the model straight over a point, or None: where something hangs from."""
    best = None
    for k, rows in M.parts.items():
        if k in (AMBER, rk.LEAF, rk.MOSS):
            continue
        for T in rows:
            T = np.asarray(T[0])
            a, b, c = T[:, 0], T[:, 1], T[:, 2]
            d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1])
            with np.errstate(all="ignore"):
                u = ((p[0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(p[1]-a[:, 1]))/d
                v = ((b[:, 0]-a[:, 0])*(p[1]-a[:, 1])-(p[0]-a[:, 0])*(b[:, 1]-a[:, 1]))/d
            z = a[:, 2]+u*(b[:, 2]-a[:, 2])+v*(c[:, 2]-a[:, 2])
            on = (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (z > p[2]+.02) & (z < p[2]+most)
            if on.any():
                best = min(best or 1e9, float(z[on].min()))
    return best


def drips(M, pts, seed=1, long=.8, r=.05, find=True):
    """Sap that wells out of the wood over each point, runs down in strings and has set, a bead at the end of each. Every string starts in the surface that is
    really over it (`above`), so none hangs from nothing; a point with no wood over it gets none."""
    g = rk.rng(seed)
    for p in pts:
        p = np.asarray(p, float)
        first = None
        for i in range(int(g.integers(3, 6))):
            o = p+(g.normal(0, .11), g.normal(0, .11), 0)
            if find:
                z = above(M, o-(0, 0, .5))
                if z is None:
                    continue
                o[2] = z
            first = o if first is None else first
            l, k = long*g.uniform(.25, 1.)**1.3, r*g.uniform(.45, .85)
            t = np.array([-.06, .02, .10, .22, .50, .80, .93, 1.0, 1.06])
            q = np.array([3.4, 2.7, 1.5, .85, .45, .34, .62, .95, .25])
            z = -t*l
            z[:3] = (.07, -.02, -min(.10, l*.2))
            tube(M, np.stack([o[0]+.012*np.sin(t*5+i), o[1]+.012*np.cos(t*4+i), o[2]+z], 1), k*q, 7, AMBER, 1., tip=True)
        if first is not None:          # the wound it comes from: a swelling of old sap on the wood, darker, spread along it
            a = np.linspace(0, 2*math.pi, 13)
            w = r*g.uniform(3.6, 5.)
            X = np.stack([np.stack([first[0]+k*w*(1+.25*np.sin(3*a+seed))*np.cos(a)*1.5, first[1]+k*w*(1+.25*np.sin(3*a+seed))*np.sin(a), first[2]+v+0*a], -1) for k, v in ((1., .05), (.75, -.015), (.35, -.045), (0, -.05))])
            N = unit(np.stack([np.stack([k*np.cos(a), k*np.sin(a), -1+0*a], -1) for k in (1.6, .8, .3, 0)]))
            sheet(M, AMBER, X, X[..., :2]/1.2, N, np.array([.45, .7, .95, 1.])[:, None, None]*np.ones((1, 13, 3)))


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
        strand.cup(M, c, rk.GOODS, "ware0", fill=AMBER)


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
