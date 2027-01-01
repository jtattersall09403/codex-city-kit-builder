"""What grows in the hall of a giant fungus, near enough to touch.

    leaf(M, top, along, l, w, seed)        one gill: a hanging leaf of flesh, folded down its middle, its hem rounded to a point
    rank(M, line, roof, l, w, ...)         many of them side by side, each lapping the next as cards do in a hand
    funnel(M, at, angle, wide, deep)       a bracket: a fluted half funnel that tapers to nothing at the bark, its rim thin and waved
    cap(M, at, r, h) ; drift(M, spots)     a round cap on its stem; a crowd of them, shoulder to shoulder, of every age
    bush(M, at, l)                         white threads that stood up from the floor, forked as coral is
"""
import math

import numpy as np

import rootkit as rk
from rootkit import CAP, FLESH, GLOW, VEIN, sheet, spline, tube, unit


def leaf(M, top, along, l, w, seed=1, lean=0., tone=(1.25, 1.34, 1.30), n=13, m=9):
    """top: the middle of its root; along: the way its root runs, level; lean: how far its hem swings out to one side."""
    g = rk.rng(seed)
    top, a = np.asarray(top, float), unit(np.asarray(along, float)*(1, 1, 0))
    o = np.array([-a[1], a[0], 0])
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    skew = g.uniform(-.25, .25)
    hem = 1-.50*np.abs(u-skew)**1.7+.025*np.sin(u*23+seed)*np.abs(u)          # longest a little off its middle
    wide = w/2*(1-.10*v)*(1+.05*np.sin(v*5+g.uniform(0, 6)))
    fold = g.uniform(.10, .22)*w*(np.abs(u)-.5)*(.35+.9*v)+.03*w*np.sin(u*6+v*4+g.uniform(0, 6))*v
    swing = lean*l*v**1.6+.05*l*np.sin(v*4+g.uniform(0, 6))*v
    z = -l*v*hem
    X = top+a*(u*wide)[..., None]+o*(fold+swing)[..., None]+np.array([0, 0, 1.])*(z+.06*(1-v))[..., None]
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+1e-9)
    c = (np.interp(v, [0, .25, .8, 1.], [.46, .74, 1., 1.12])*g.uniform(.78, 1.08))[..., None]*np.array(tone)
    U = np.stack([u*.34*min(1.4, w)+g.random(), v*.97+.01], -1)
    t = np.interp(v, [0, 1], [.020, .004])[..., None]
    for k in (1, -1):
        sheet(M, VEIN, X+N*k*t, U, unit(N*k+np.array([0, 0, -.75])), np.clip(c, 0, 1.5))


def rank(M, line, roof, l=(.7, 1.2), w=.62, gap=.17, turn=.9, seed=1, under=2.35, tone=(1.25, 1.34, 1.30), z=0.):
    """line: points the rank runs along; roof(x, y): how high the vault is there; turn: how far each leaf's root is turned from the line, in radians: small, and they lap closely."""
    g = rk.rng(seed)
    P = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i, q in enumerate(np.arange(gap*.5, s[-1], gap)):
        p = np.array([np.interp(q, s, P[:, k]) for k in range(2)])
        e = np.array([np.interp(min(q+.05, s[-1]), s, P[:, k])-np.interp(max(q-.05, 0), s, P[:, k]) for k in range(2)])
        b = math.atan2(e[1], e[0])+turn+g.normal(0, .03)
        h = float(roof(*p))
        L = min(g.uniform(*l)*(1+.25*math.sin(q*1.7+seed)), h-under)
        if L < .18:
            continue
        leaf(M, (p[0], p[1], z+h), (math.cos(b), math.sin(b), 0), L, w*g.uniform(.85, 1.15), seed*1000+i, g.uniform(.02, .12), tone)


def funnel(M, at, angle, wide=.5, deep=.42, seed=1, tone=(1.2, 1.8, 1.8), top=(.50, .62, .62), lit=False, solid=True, fine=True):
    """at: the middle of its rim at the bark; it stands `wide` out and hangs `deep` down to its foot, which is in the bark."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    f, s_ = np.array([math.cos(angle), math.sin(angle), 0]), np.array([-math.sin(angle), math.cos(angle), 0])
    n = 106 if fine else 61
    a = np.linspace(-1.95, 1.95, n)
    t = np.array([0, .10, .26, .46, .68, .87, .96, 1., 1.03, .99])          # the last two turn its rim over: a lip as thick as a thumb
    p1, p2 = g.uniform(0, 6, 2)
    rim = 1+.07*np.sin(3*a+p1)+.035*np.sin(7*a+p2)
    rib = (.060 if fine else .075)*np.cos(np.linspace(0, 1, n)*math.pi*2*(21 if fine else 10))          # fluted from foot to rim
    R = (.05+.95*t[:, None]**1.55)*rim[None]*(1+rib[None]*np.clip(np.sin(t*math.pi), 0, 1)[:, None]**.5)*wide
    z = -deep*np.clip(1-t[:, None], 0, None)**.85+np.array([0]*7+[.012, .034, .042])[:, None]*(wide/.5)+.05*wide*np.sin(5*a+p2)[None]*np.clip(t, 0, 1)[:, None]**4
    X = at-f*.06+f*(R*np.cos(a))[..., None]+s_*(R*np.sin(a)*1.12)[..., None]+np.array([0, 0, 1.])*(z*np.ones_like(R))[..., None]
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+1e-9)
    d = X-(at+(0, 0, .2*deep))
    N = np.where((N*d).sum(-1, keepdims=True) < 0, -N, N)
    c = (np.array([.34, .44, .6, .74, .88, 1.05, 1.25, 1.5, 1.5, 1.2])[:, None]*(1+4.5*rib[None]))[..., None]*np.array(tone)
    sheet(M, VEIN, X, np.stack([np.broadcast_to(np.linspace(0, 1.6, n)[None], R.shape), np.broadcast_to(t[:, None]*.9, R.shape)], -1), N, np.clip(c, 0, 1.6))
    q = np.array([1., .93, .70, .40, 0.])          # its top: a shallow dish that darkens towards the bark
    Y = np.stack([at-f*.06+(X[-1]-(at-f*.06))*k*(1, 1, 1)+np.array([0, 0, h*wide]) for k, h in zip(q, (.0, -.02, -.05, -.07, -.07))])
    M_ = unit(np.cross(np.gradient(Y, axis=1), np.gradient(Y, axis=0))+np.array([0, 0, 1e-6]))
    M_ = np.where(M_[..., 2:] < 0, -M_, M_)
    M_[-1] = (0, 0, 1)
    sheet(M, GLOW if lit else FLESH, Y, Y[..., :2]/1.4+at[2], M_, np.array([1.2, .95, .72, .55, .4])[:, None, None]*np.array(top)*np.ones((1, n, 1)))
    if solid and wide > .35:
        M.hull(np.concatenate([X[-1, ::8], X[3, ::8]]))


def cap(M, at, r=.10, h=.2, lean=(0, 0), seed=0, lit=True, fine=True):
    """Domed when it is young, flatter as it ages, its rim turned under, darker and freckled at its crown."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    top = at+(lean[0], lean[1], h)
    n = 14 if fine else 9
    tube(M, spline([at-(0, 0, .04), at+(lean[0]*.15, lean[1]*.15, h*.45), top-(0, 0, r*.1)], 5 if fine else 3), [r*.24, r*.17, r*.20], 7 if fine else 5, FLESH, (.92, .94, .88), tip=False)
    a = np.linspace(0, 2*math.pi, n+1)
    dome = g.uniform(.55, .95)
    b = np.array([0, .30, .60, .88, 1.12, 1.36]) if fine else np.array([0, .5, .95, 1.3])
    q, z = np.sin(b), np.cos(b)*dome
    e = 1+.05*np.sin(2*a+seed)+.04*np.sin(5*a+seed*2)
    e[-1] = e[0]
    q, z = np.r_[q, .90, .25], np.r_[z, z[-1]-.10, z[-1]+.06]
    X = np.stack([top[0]+r*q[:, None]*e*np.cos(a), top[1]+r*q[:, None]*e*np.sin(a), np.broadcast_to(top[2]+r*z[:, None], (len(q), n+1))], -1)
    N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))
    k = len(b)
    O = X-(top+(0, 0, r*.1))
    N = np.where((N*O).sum(-1, keepdims=True) < 0, -N, N)
    N[0], N[k:] = (0, 0, 1), (0, 0, -1)
    N = unit(N+1e-9)
    c = np.interp(np.linspace(0, 1, k), [0, .35, .8, 1.], [.50, .66, .92, 1.2])*g.uniform(.72, 1.05)
    U = np.stack([X[..., 0]*1.6+X[..., 2]*.7+g.random(), X[..., 1]*1.6+g.random()], -1)
    sheet(M, GLOW if lit else CAP, X[:k], U[:k], N[:k], c[:, None, None]*np.array([.80, 1., .98])*(1+.14*np.sin(3*a+seed))[None, :, None])
    sheet(M, VEIN, X[k-1:], np.stack([np.broadcast_to(a/6.28, (3, n+1)), np.broadcast_to(np.array([1., .9, .2])[:, None], (3, n+1))], -1), np.broadcast_to((0, 0, -1.), (3, n+1, 3)), np.array([.9, .6, .3])[:, None, None]*np.ones((1, n+1, 3)))


def drift(M, spots, seed=1, size=1., keep=None, near=.05):
    """spots: (x, y, z, radius, how many). They stand as close as they can without touching, the great ones towards the middle, the young ones filling in to the edge."""
    g = rk.rng(seed)
    for x, y, z, R, n in spots:
        put = []
        for i in range(n*30):
            if len(put) >= n:
                break
            big = len(put) < max(2, n//9)
            r = size*(g.uniform(.105, .17) if big else g.uniform(.034, .082))
            d, b = R*(.45 if big else 1.)*math.sqrt(g.random()), g.uniform(0, 6.28)
            p = np.array([x+d*math.cos(b), y+d*math.sin(b)])
            h = r*(g.uniform(1.7, 2.6) if big else g.uniform(1.2, 2.2))
            if any(math.hypot(*(p-q)) < (r+s)*.70 and abs(h-t) < (r+s)*.55 for q, s, t in put) or keep is not None and not keep(*p):
                continue
            put.append((p, r, h))
            cap(M, (*p, z), r, h, (.12*h*math.cos(b)*d/R, .12*h*math.sin(b)*d/R), seed*100+i, True, r > near)


def bush(M, at, l=.5, seed=1, out=(0, 0, 1.), r=.007, col=(1., .98, .92), depth=3, stems=5):
    g = rk.rng(seed)
    def one(p, d, l, r, left):
        n = 5
        t = np.linspace(0, 1, n)
        P = p+d*l*t[:, None]+np.cumsum(g.normal(0, .05*l, (n, 3)), 0)
        P[0] = p
        tube(M, P, [r, r*.8, r*.5], 3, "SpoThread", np.array(col)*g.uniform(.72, 1.1), tip=True)
        if left:
            for _ in range(int(g.integers(2, 4))):
                one(P[int(g.integers(1, n-1))], unit(d+g.normal(0, .55, 3)), l*g.uniform(.45, .75), r*.68, left-1)
    for i in range(stems):
        d = unit(np.asarray(out, float)+g.normal(0, .55, 3)*(1, 1, .5))
        one(np.asarray(at, float)+g.normal(0, .05, 3)*(1, 1, 0), d, l*g.uniform(.4, .8), r, depth-1)
