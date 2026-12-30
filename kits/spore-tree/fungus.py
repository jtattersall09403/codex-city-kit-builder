"""A fungus as tall as a watch-tower, and what grows on it.

    t = stem(r, h, seed)             a Trunk of pale flesh: door, window, gap, build as in trunk.py
    cap(M, c, R, h)                  the cap on it, dark above, hung with gills
    shelf(M, at, angle, wide, deep)  a bracket: a step, a ledge, a lamp when lit=True
    gills(M, ring, long)             gills hanging inside a hall;  shut(w, h, open)  a doorway grown over, whole or sawn
    bed(M, pts)                      a bed of glowing caps;  toad(M, at, r, h)  one small cap
"""
import math

import numpy as np

import rootkit as rk
from rootkit import CAP, FLESH, GLOW, mesh, sheet, spline, tube, unit
from trunk import Trunk

PALE, DIM = np.array([1., .97, .90]), np.array([.72, .66, .58])


def stem(r=2.8, h=14., seed=1, **k):
    q = dict(flare=.75, foot=1.7, lobes=6, taper=.30, flute=.07, ridge=.55, top="flat", mat=FLESH, inner=FLESH, tint=PALE, curve=.8)
    q.update(k)
    return Trunk(r, h, seed, **q)


def cap(M, c, R=8., h=2.6, seed=1, n=48, stem_r=2., sag=.9, folds=48):
    g = rk.rng(seed)
    c = np.asarray(c, float)
    a = np.linspace(0, 2*math.pi, n+1)
    ph = g.uniform(0, 6.28, 5)
    lip = 1+.07*np.sin(3*a+ph[0])+.05*np.sin(5*a+ph[1])+.03*np.sin(9*a+ph[2])
    drop = .35*np.sin(2*a+ph[3])+.18*np.sin(5*a+ph[4])
    q = np.array([0, .14, .30, .48, .66, .82, .93, .985, 1., .985])
    z = np.array([1., .985, .93, .80, .60, .34, .09, -.10, -.20, -.27])*h
    X = np.stack([c[0]+q[:, None]*lip*R*np.cos(a), c[1]+q[:, None]*lip*R*np.sin(a), c[2]+z[:, None]+drop[None]*q[:, None]**3-sag*q[:, None]**4+.10*h*np.sin(4*a+ph[1])[None]*q[:, None]*(1-q[:, None])*2], -1)
    X[:, -1] = X[:, 0]
    N = np.zeros_like(X)
    du = np.gradient(X, axis=0)
    dv = np.roll(X[:, :-1], -1, 1)-np.roll(X[:, :-1], 1, 1)
    N[:, :-1] = unit(np.cross(du[:, :-1], dv))
    N[0] = (0, 0, 1)
    N[:, -1] = N[:, 0]
    N = np.where((N*(X-(c-(0, 0, h*3)))).sum(-1, keepdims=True) < 0, -N, N)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(q)*R, np.diff(z)))]
    rep = max(2, round(2*math.pi*R*.62/3.))
    U = np.stack([np.broadcast_to(a[None]/(2*math.pi)*rep, X.shape[:2]), np.broadcast_to(s[:, None]/3., X.shape[:2])], -1)
    tone = np.array([1.15, 1.1, 1.0, .95, .95, 1., 1.1, 1.25, 1.35, 1.2])
    sheet(M, CAP, X, U, N, np.repeat(np.broadcast_to(tone[:, None], X.shape[:2])[..., None], 3, -1)*np.array([1, .95, .9]))
    # gills: a skin folded from the lip in to the stem
    m = folds*2
    b = np.linspace(0, 2*math.pi, m+1)
    w = np.interp(b, a, lip)
    d = np.interp(b, a, drop)
    p = np.r_[.985, np.linspace(.93, max(.10, stem_r*.55/R), 5)]
    deep = np.array([.0, .28, .42, .42, .36, .20])*h*.42
    zz = np.interp(p, [.12, .5, .8, .93, .985], [.42, .30, .10, -.10, -.27])*h
    Y = np.stack([c[0]+p[:, None]*w*R*np.cos(b), c[1]+p[:, None]*w*R*np.sin(b), c[2]+zz[:, None]+d*p[:, None]**3-sag*p[:, None]**4-deep[:, None]*(np.arange(m+1) % 2)], -1)
    col = np.where((np.arange(m+1) % 2)[None, :, None] > 0, 1.05, .40)*PALE*np.interp(p, [.1, .96], [.72, 1.])[:, None, None]
    sheet(M, FLESH, Y, np.stack([np.broadcast_to((1-p)[:, None]*R/2, Y.shape[:2]), np.broadcast_to(np.arange(m+1)[None]*.21, Y.shape[:2])], -1), np.broadcast_to((0, 0, -1.), Y.shape), col)
    k = np.linspace(0, 2*math.pi, 9)[:-1]
    M.hull(np.array([[c[0]+R*.93*math.cos(t), c[1]+R*.93*math.sin(t), c[2]+v] for t in k for v in (-.4*h, .0)]+[[c[0]+R*.5*math.cos(t), c[1]+R*.5*math.sin(t), c[2]+.75*h] for t in k]))


def shelf(M, at, angle, wide=1.2, deep=.8, seed=1, lit=False, thick=.16, col=1.):
    """A bracket whose flat top is at `at`, growing the way `angle` looks: `wide` across the bark is `deep` here, as a step is walked."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    f, s = np.array([math.cos(angle), math.sin(angle), 0]), np.array([-math.sin(angle), math.cos(angle), 0])
    a = np.linspace(-math.pi/2, math.pi/2, 15)
    e = 1+.05*np.sin(4*a+g.uniform(0, 6))+.04*np.sin(7*a+g.uniform(0, 6))
    rim = f*(np.clip(np.cos(a), 0, 1)**.72*wide*e)[:, None]+s*(np.sign(np.sin(a))*np.abs(np.sin(a))**.72*deep/2*e)[:, None]
    ring = lambda q, z: at+rim*q+(0, 0, z)
    top = np.stack([ring(.0, 0)-f*.1, ring(.55, 0), ring(.88, -.004), ring(1., -.045)])
    bot = np.stack([ring(1., -.045), ring(.97, -.10), ring(.72, -.10-thick*.55), ring(.30, -.10-thick*1.3), ring(.06, -.12-thick*2.1)-f*.05])
    band = np.array([.72, .88, 1.05, 1.35])
    c0 = np.repeat(np.repeat(band[:, None], 15, 1)[..., None], 3, -1)*np.array([1.02, .95, .86])*col*g.uniform(.9, 1.08)
    sheet(M, CAP if not lit else GLOW, top, np.stack([(top-at) @ s, (top-at) @ f], -1)/(3. if not lit else 1.)+g.random(2), np.broadcast_to((0, 0, 1.), top.shape), c0)
    N = unit(np.stack([rim*1., rim*1.-(0, 0, .1), rim*.6-(0, 0, .7), rim*.4-(0, 0, 1.), rim*.6-(0, 0, .8)]))
    sheet(M, GLOW if lit else FLESH, bot, np.stack([(bot-at) @ s, (bot-at) @ f], -1)/(2. if not lit else 1.)+g.random(2), N, np.repeat(np.repeat(np.array([1.1, 1., .85, .66, .5])[:, None], 15, 1)[..., None], 3, -1)*(PALE if not lit else 1.))
    M.hull(np.concatenate([ring(.95, -.005), ring(.85, -.16), [at-f*.2, at-f*.2-(0, 0, .3)]]))


def gills(M, line, long=1.4, gap=.34, seed=1, wide=.9, lit=.0):
    """Gills hanging in rows across a line (the ridge of a roof): thin leaves of flesh, each two-sided and wavy."""
    g = rk.rng(seed)
    P = spline(line, 100)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for q in np.arange(gap/2, s[-1], gap):
        p = np.array([np.interp(q, s, P[:, i]) for i in range(3)])
        i = min(98, int(np.searchsorted(s, q)))
        f = unit((P[i+1]-P[max(0, i-1)])*(1, 1, 0))
        e = np.array([-f[1], f[0], 0])
        w, l = wide*g.uniform(.75, 1.15), long*g.uniform(.6, 1.1)
        u = np.linspace(-1, 1, 6)
        hang = l*(1-.55*abs(u)**1.7)+.06*np.sin(u*9+q)
        X = np.stack([p+e*(u*w)[:, None]+(0, 0, .25), p+e*(u*w*.96)[:, None]-(0, 0, 1.)*(hang*.55)[:, None]+f*(.05*np.sin(u*5+q))[:, None], p+e*(u*w*.90)[:, None]-(0, 0, 1.)*hang[:, None]+f*(.10*np.sin(u*6+q))[:, None]])
        U = np.stack([np.broadcast_to(np.array([0, .3, .6])[:, None]*l, (3, 6)), np.broadcast_to(u*w*.4+q, (3, 6))], -1)
        c = np.repeat(np.repeat(np.array([.48, .82, 1.1])[:, None], 6, 1)[..., None], 3, -1)*PALE
        for k in (1, -1):
            sheet(M, FLESH, X+f*k*.012, U, np.broadcast_to(f*k, X.shape), c)
        if lit and g.random() < lit:
            tube(M, X[2]-(0, 0, .02), [.03, .035, .03], 5, GLOW, 1.)


def shut(w=1.4, h=2.3, open=False, seed=3):
    """A doorway the flesh has closed: a bulge with a crack down it. open: sawn through, its two lips standing back. It fills an opening in the plane y = 0, seen from -y."""
    M, g = mesh.Mesh(), rk.rng(seed)
    q = rk.arch(w+.24, h+.12, 19)
    u, z = np.linspace(-1, 1, 15), np.linspace(0, 1, 11)
    U, Z = np.meshgrid(u, z)
    half = np.interp(Z*(h+.12), q[9::-1, 1][np.argsort(q[9::-1, 1])], -q[9::-1, 0][np.argsort(q[9::-1, 1])]) if False else (w/2+.12)*np.clip(1-Z**5, .05, 1)**.6
    crack = .05*np.sin(Z*9)+.03*np.sin(Z*23)
    x = U*half
    out = .42*np.clip(1-U**2, 0, 1)**.7*(np.sin(np.clip(Z*1.02, 0, 1)*math.pi)**.6)+.03*np.sin(U*7+Z*9)
    slit = np.exp(-((U-crack)/.05)**2)
    out = out-.30*slit
    if open:
        side = np.where(np.arange(15)[None] < 8, -1, 1)*np.ones_like(U)
        x = side*half*(.62+.42*abs(U))
        out = .50*np.sin(np.clip(abs(U)*1.1, 0, 1)*math.pi)**.6+.12+.05*np.sin(Z*17)*(1-abs(U))
    X = np.stack([x, -out, Z*(h+.10)], -1)
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)))
    N = np.where(N[..., 1:2] > 0, -N, N)
    c = np.repeat((1.05-.75*slit-.10*(Z < .1))[..., None], 3, -1)*PALE
    for a, b in ((0, 8), (8 if open else 7, 15)):
        sheet(M, FLESH, X[:, a:b], np.stack([Z*h/2, U*w/4], -1)[:, a:b], N[:, a:b], c[:, a:b])
    if not open:
        M.hull(np.array([[i*w/2, j, k] for i in (-1, 1) for j in (-.3, .1) for k in (0, h)]))
    return M


def toad(M, at, r=.12, h=.22, lit=True, lean=(0, 0), n=8, seed=0):
    """One small cap on its stalk."""
    at = np.asarray(at, float)
    top = at+(lean[0], lean[1], h)
    tube(M, [at-(0, 0, .04), (at+top)/2+(lean[0]*.2, 0, 0), top], [r*.30, r*.22, r*.20], 5, FLESH, PALE*.9, tip=False)
    a = np.linspace(0, 2*math.pi, n+1)
    q, z = np.array([0, .55, .92, 1., .60, .15]), np.array([.55, .46, .16, 0., .10, .06])*r*1.5
    X = np.stack([top[0]+q[:, None]*r*np.cos(a), top[1]+q[:, None]*r*np.sin(a), np.broadcast_to(top[2]+z[:, None], (6, n+1))], -1)
    N = unit(np.stack([q[:, None]*np.cos(a), q[:, None]*np.sin(a), np.broadcast_to(np.array([1, .9, .3, -.3, -1, -1])[:, None], (6, n+1))], -1))
    U = np.stack([np.broadcast_to(a/6.28, (6, n+1)), np.broadcast_to(q[:, None]*.3+seed*.17, (6, n+1))], -1)
    sheet(M, GLOW if lit else CAP, X[:4], U[:4], N[:4], 1.)
    sheet(M, GLOW if lit else FLESH, X[3:], U[3:], N[3:], .8)


def bed(M, spots, seed=1, size=1., every=9):
    """Caps of all sizes in drifts at `spots`: (x, y, z, how wide the drift is)."""
    g = rk.rng(seed)
    for x, y, z, w in spots:
        for i in range(every):
            a, q = g.uniform(0, 6.28), w*math.sqrt(g.random())
            r = size*g.uniform(.05, .17)*(1.15-q/w*.6)
            toad(M, (x+q*math.cos(a), y+q*math.sin(a), z), r, r*g.uniform(1.4, 2.8), True, (g.uniform(-.04, .04), g.uniform(-.04, .04)), 7, i)
