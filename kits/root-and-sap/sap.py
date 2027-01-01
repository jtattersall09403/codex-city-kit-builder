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
    a = np.linspace(0, 2*math.pi, 73)[:-1]
    k = r*(1+.16*np.sin(2*a+p[0])+.10*np.sin(3*a+p[1])+.06*np.sin(5*a+p[2])+.030*np.sin(8*a+p[0]*2))
    X, Y = k*np.cos(a)*long, k*np.sin(a)
    return np.column_stack([x+X*math.cos(turn)-Y*math.sin(turn), y+X*math.sin(turn)+Y*math.cos(turn)])


def pool(M, ring, z=0., seed=1, lip=True, earth=None):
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
        h = np.array([-.012, .022, .036, .024, -.02])
        X = np.stack([np.concatenate([P+d*(w*k)[:, None], (z+v+.012*np.sin(9*a+ph[2])*(v > 0))[:, None]], 1) for k, v in zip(o, h)])
        N = unit(np.stack([np.concatenate([d*k, np.full((n, 1), 1.)], 1) for k in (.2, .4, .0, -.7, -.9)]))
        sheet(M, earth or rk.MUD, X, X[..., :2]/rk.mesh.TILE[earth or rk.MUD], N, np.array([.95, .78, .55, .30, .16])[:, None, None]*np.array([1., .86, .66])*np.ones((1, n, 1)))
    q = np.array([1.05, 1.03, .96, .86, .55, .25, .0])          # thick sap swells over its own edge, lobe by lobe
    lob = 1+.022*np.sin(9*a+ph[1])
    X = np.stack([np.concatenate([c+(P-c)*(k*lob if k > .8 else np.full(n, k))[:, None], np.full((n, 1), z+v)], 1) for k, v in zip(q, (.0, .014, .026, .028, .024, .022, .022))])
    X[4:, :, 2] += .006*np.sin(X[4:, :, 0]*4+seed)*np.sin(X[4:, :, 1]*3.1)
    N = np.broadcast_to((0, 0, 1.), X.shape).copy()
    N[0, :, :2] = 1.6*unit(P-c)
    N[1, :, :2] = .9*unit(P-c)
    N[2, :, :2] = .35*unit(P-c)
    N[3:, :, 0] = .16*np.sin(X[3:, :, 0]*7+X[3:, :, 1]*3+seed)+.08*np.sin(X[3:, :, 1]*17+seed)          # it is never quite flat, so the light breaks on it
    N[3:, :, 1] = .16*np.sin(X[3:, :, 1]*8-X[3:, :, 0]*4+seed*2)+.08*np.sin(X[3:, :, 0]*15)
    c_ = np.repeat(np.repeat(np.array([.30, .55, 1.0, 1.25, .95, .62, .5])[:, None], n, 1)[..., None], 3, -1)*(1+.3*np.sin(X[..., :1]*5+X[..., 1:2]*3+seed)*np.sin(X[..., 1:2]*6))
    sheet(M, AMBER, X, X[..., :2]/1.2, unit(N), c_)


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


def drips(M, pts, seed=1, long=.8, r=.05, find=True, skin=None):
    """Sap that wells out of the wood over each point, runs down in strings and has set, a bead at the end of each. Every string starts in the surface that is
    really over it (`above`), so none hangs from nothing; a point with no wood over it gets none. The wound it comes from lies on that same surface, lobe by lobe."""
    g = rk.rng(seed)
    for p in pts:
        p = np.asarray(p, float)
        near = []          # the faces about it, taken once: every string and the wound's own edge ask what is over them
        for rows in M.parts.values() if find else ():
            for P_, *_ in rows:
                P_ = np.asarray(P_, float).reshape(-1, 3, 3)
                lo, hi = P_.min(1), P_.max(1)
                near.append(P_[(lo[:, 0] < p[0]+12*r) & (hi[:, 0] > p[0]-12*r) & (lo[:, 1] < p[1]+12*r) & (hi[:, 1] > p[1]-12*r)])
        near = np.concatenate(near) if near else np.zeros((0, 3, 3))

        def over(q):
            if not find:
                return q[2]
            a, e1, e2, d = near[:, 0], near[:, 1]-near[:, 0], near[:, 2]-near[:, 0], q-near[:, 0]
            det = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]
            k = np.where(abs(det) > 1e-9, det, 1)
            u, v = (d[:, 0]*e2[:, 1]-d[:, 1]*e2[:, 0])/k, (e1[:, 0]*d[:, 1]-e1[:, 1]*d[:, 0])/k
            z = a[:, 2]+u*e1[:, 2]+v*e2[:, 2]
            ok = (abs(det) > 1e-9) & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (z > q[2]-.48) & (z < q[2]+5.5)
            return float(z[ok].min()) if ok.any() else None
        first, n = None, int(g.integers(3, 6))
        tops = []
        for i in range(n):
            o = p+(0, 0, 0) if i == 0 else p+(g.normal(0, 1.6*r), g.normal(0, 1.6*r), 0)
            z = over(o)
            if z is None or first is not None and abs(z-first[2]) > .35:
                continue
            o = np.array([o[0], o[1], z])
            first = o if first is None else first
            tops.append(o)
            l, k = long*(g.uniform(.75, 1.) if i == 0 else g.uniform(.15, .8)), r*(1. if i == 0 else g.uniform(.35, .8))
            t = np.array([-.06, .00, .03, .07, .13, .22, .36, .54, .72, .84, .91, .96, .99])
            q = np.array([3.0, 2.5, 1.9, 1.35, .95, .68, .50, .40, .38, .50, .66, .62, .36])
            z = -t*l
            z[0] = .07
            e = .02*min(1, l)
            c = np.interp(t, [0, .15, .7, 1.], [.34, .55, .85, 1.3])[:, None]*np.array([1.15, 1., .8])
            tube(M, np.stack([o[0]+e*np.sin(t*4+i)*t, o[1]+e*np.cos(t*3+i)*t, o[2]+z], 1), k*q, 11, AMBER, c, tip=True)
        if first is None:
            continue
        a = np.linspace(0, 2*math.pi, 33)
        w = r*g.uniform(3.0, 4.)
        ph = g.uniform(0, 6.28, 3)
        lobes = 1+.28*np.sin(3*a+ph[0])+.20*np.sin(5*a+ph[1])+.12*np.sin(9*a+ph[2])
        X = np.zeros((6, 33, 3))
        for i, (k, v) in enumerate(((1., -.03), (.94, .012), (.78, .028), (.50, .036), (.22, .050), (0, .055))):
            for m in range(33):
                u = first+k*w*lobes[m]*np.array([math.cos(a[m])*1.3, math.sin(a[m]), 0])
                z = over(u) if find and m < 32 else X[i, 0, 2]+v if find else first[2]
                z = first[2] if z is None else min(max(z, first[2]-.16*k*w-.01), first[2]+.16*k*w+.01)
                X[i, m] = u[0], u[1], z-v
            X[i, -1] = X[i, 0]
        N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+np.array([0, 0, -1e-7]))
        N = np.where(N[..., 2:] > 0, -N, N)
        sheet(M, AMBER, X, X[..., :2]/1.2, N, (np.array([.34, .5, .7, .75, .75, .75])[:, None, None]*np.array([1., .90, .78]))*np.ones((1, 33, 1)))


def curtain(M, line, out, long=.8, strings=6, seed=1, thick=.05):
    """Sap that wells out of a long wound and has poured over its lip: one sheet that gathers into strings as it falls, each with its bead, the gaps between them rounded.
    line: the wound, points from end to end; out: the way off the wall it came down."""
    g = rk.rng(seed*11+2)
    n_ = 24*strings+1
    L = spline(np.asarray(line, float), n_)
    o = unit(np.asarray(out, float))
    u = np.linspace(0, 1, n_)
    c = (np.arange(strings)+g.uniform(.2, .8, strings))/strings
    l = long*g.uniform(.35, 1., strings)*np.sin(np.clip(c, .08, .92)*math.pi)**.4
    w = g.uniform(.10, .20, strings)*.36
    near = np.argmin(abs(u[:, None]-c), 1)
    d = (np.stack([l_*(.45*np.exp(-(abs(u-c_)/w_)**1.5)+.55*np.exp(-(abs(u-c_)/(w_*.3))**2)) for c_, l_, w_ in zip(c, l, w*.62)])**3).sum(0)**(1/3)+.07*long*(1+.4*np.sin(u*41+seed)+.3*np.sin(u*23))
    t = np.array([0, .04, .12, .25, .42, .60, .78, .90, .97, 1.])
    X, N, C = [], [], []
    for k_ in t:
        pull = (k_**.7)*np.clip(d/long*1.3, 0, .93)
        uu = u+(c[near]-u)*pull
        p = np.stack([np.interp(uu, u, L[:, i]) for i in range(3)], 1)
        X.append(p+o*(thick*(.5+1.2*math.sin(min(1, k_*3+.15)*math.pi)*.5))-np.array([0, 0, 1.])*(d*k_)[:, None])
    X = np.array(X)
    X[0] -= o*thick
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+o*1e-6)
    N = np.where((N @ o)[..., None] < 0, -N, N)
    k = np.interp(t, [0, .2, .6, 1.], [.30, .55, .85, 1.3])[:, None, None]*np.array([1.15, 1., .8])*np.ones((1, n_, 1))*(.72+.5*np.clip(d/long, 0, 1))[None, :, None]
    for s_ in (1, -1):
        sheet(M, AMBER, X+N*s_*thick*.30*np.interp(t, [0, .5, 1], [1, .6, .1])[:, None, None], X[..., 2:]*np.array([0, .8])+np.stack([u*1.2]*10)[..., None]*np.array([1., 0]), N*s_, np.clip(k, 0, 1.3))
    for c_, l_ in zip(c, l):
        p = np.array([np.interp(c_, u, L[:, i]) for i in range(3)])+o*thick*.6
        z = np.array([.05, .35, .62, .82, .91, .96, 1.0, 1.03])*(l_+.06*long)
        r = thick*g.uniform(.32, .55)
        tube(M, np.stack([p[0]+0*z, p[1]+0*z, p[2]-z], 1), r*np.array([1.9, 1.15, .7, .55, .85, 1.15, 1., .4]), 11, AMBER, np.linspace(.6, 1.3, 8)[:, None]*np.array([1.15, 1., .8]), tip=True)


def run(M, line, r=.10, seed=1):
    """A runnel down a wall or over a floor: flat, thick at its end."""
    P = spline(line, 10)
    tube(M, P, [r*.5, r*.8, r, r*1.4], 6, AMBER, 1., flat=.45, up=(0, 0, 1.) if abs(P[-1][2]-P[0][2]) < .5*np.linalg.norm(P[-1]-P[0]) else None)


def glaze(M, skin, s0, s1, f0, f1, inward, thick=.16, seed=1, n=(30, 24)):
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
    tube(M, [p-o*.24, (p+e)/2, e], [r*1.5, r*1.1, r], 5, rk.HIDE if False else STRAND, BONE)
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
