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
    q = dict(flare=.75, foot=1.7, lobes=9, taper=.30, flute=.19, ridge=1.25, top="flat", mat=FLESH, inner=FLESH, tint=PALE, curve=.8)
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
    tone = np.array([.95, .90, .82, .76, .74, .78, .88, 1.05, 1.2, 1.05])
    sheet(M, CAP, X, U, N, np.repeat(np.broadcast_to(tone[:, None], X.shape[:2])[..., None], 3, -1)*np.array([1, .95, .9]))
    # gills: a skin folded from the lip in to the stem
    m = folds*3 if folds*3 % 2 == 0 else folds*3+1
    b = np.linspace(0, 2*math.pi, m+1)
    w = np.interp(b, a, lip)
    d = np.interp(b, a, drop)
    p = np.r_[.985, np.linspace(.93, max(.10, stem_r*.55/R), 5)]
    deep = np.array([.0, .42, .62, .66, .58, .34])*h*.46
    zz = np.interp(p, [.12, .5, .8, .93, .985], [.42, .30, .10, -.10, -.27])*h
    Y = np.stack([c[0]+p[:, None]*w*R*np.cos(b), c[1]+p[:, None]*w*R*np.sin(b), c[2]+zz[:, None]+d*p[:, None]**3-sag*p[:, None]**4-deep[:, None]*(np.arange(m+1) % 2)], -1)
    col = np.where((np.arange(m+1) % 2)[None, :, None] > 0, 1.05, .22)*PALE*np.interp(p, [.1, .96], [.72, 1.])[:, None, None]
    UV_ = np.stack([np.broadcast_to((1-p)[:, None]*R/2, Y.shape[:2]), np.broadcast_to(np.arange(m+1)[None]*.21, Y.shape[:2])], -1)
    for i in range(m):          # each side of a fold is lit by the way it faces: lit alike from below, the folds are a flat painted fan
        e_ = np.gradient(Y[:, i], axis=0)
        n_ = unit(np.cross(e_, Y[:, i+1]-Y[:, i]))
        n_ = np.where(n_[:, 2:] > 0, -n_, n_)
        sheet(M, FLESH, Y[:, i:i+2], UV_[:, i:i+2], np.broadcast_to(n_[:, None], (len(p), 2, 3)), col[:, i:i+2])
    tc = np.linspace(0, 2*math.pi, n*5+1)          # what is left of the veil: a torn hem of flesh round the rim
    wl, wd = np.interp(tc, a, lip), np.interp(tc, a, drop)
    l = R*.040*(.25+.5*np.abs(np.sin(tc*5+ph[0]))**2+1.5*np.clip(np.sin(tc*13+ph[1])*np.sin(tc*7+ph[2]), 0, 1)+.55*np.abs(np.sin(tc*29))*np.abs(np.sin(tc*17+1)))
    l[-1] = l[0]
    H = np.stack([np.stack([c[0]+k_*wl*R*np.cos(tc), c[1]+k_*wl*R*np.sin(tc), c[2]-.24*h+wd-sag-v_*l], -1) for k_, v_ in ((.992, -.4), (.985, .35), (.965, 1.))])
    rr = np.stack([np.cos(tc), np.sin(tc), 0*tc], -1)
    for w_ in (1, -1):
        sheet(M, FLESH, H-rr*w_*-.012, np.stack([np.stack([0*l, l*.6, l])/2, np.broadcast_to(tc*R/2, (3, len(tc)))], -1), np.broadcast_to(rr*w_, H.shape), np.array([.7, .95, 1.15])[:, None, None]*np.ones((1, len(tc), 1))*PALE)
    for i in range(n*3):          # and rags of it that never fell
        j = int(g.integers(0, n*5))
        f_, l_ = np.array([math.cos(tc[j]), math.sin(tc[j]), 0]), R*g.uniform(.03, .13)
        s_, w_ = np.array([-f_[1], f_[0], 0]), R*g.uniform(.008, .022)
        p_ = H[1, j]
        q_ = np.linspace(0, 1, 5)
        C_ = p_-np.array([0, 0, 1.])*(q_*l_)[:, None]+f_*(.10*l_*np.sin(q_*4+i))[:, None]
        for v_ in (1, -1):
            sheet(M, FLESH, np.stack([C_-s_*(w_*(1-q_*.85))[:, None], C_+s_*(w_*(1-q_*.85))[:, None]]), np.stack([np.stack([q_*l_/2]*2), np.stack([0*q_+i*.1, 0*q_+i*.1+.03])], -1), np.broadcast_to(f_*v_, (2, 5, 3)), PALE*g.uniform(.6, 1.05))
    k = np.linspace(0, 2*math.pi, 9)[:-1]
    M.hull(np.array([[c[0]+R*.93*math.cos(t), c[1]+R*.93*math.sin(t), c[2]+v] for t in k for v in (-.4*h, .0)]+[[c[0]+R*.5*math.cos(t), c[1]+R*.5*math.sin(t), c[2]+.75*h] for t in k]))


def shelf(M, at, angle, wide=1.2, deep=.8, seed=1, lit=False, thick=.16, col=1., back=None, top_=CAP, plain=False):
    """A bracket whose flat top is at `at`, growing the way `angle` looks: `wide` out from the bark, `deep` along it, as a step is walked. plain: no gills under it, a stout step of flesh. Its foot is as
    broad as itself, runs back into the bark by `back` at its two ends (where a round stem falls away) and swells down the stem under it."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    f, s = np.array([math.cos(angle), math.sin(angle), 0]), np.array([-math.sin(angle), math.cos(angle), 0])
    back = back if back is not None else .10+deep*deep/10
    n = 19
    a = np.linspace(-math.pi/2, math.pi/2, n-2)
    ph = g.uniform(0, 6, 4)
    e = 1+.05*np.sin(4*a+ph[0])+.035*np.sin(9*a+ph[1])
    u = np.r_[-back/wide, np.clip(np.cos(a), 0, 1)**.72*e, -back/wide]          # out, in parts of `wide`
    v = np.r_[-1, np.sign(np.sin(a))*np.abs(np.sin(a))**.72*e, 1]          # along, in parts of half `deep`
    ring = lambda k, z, w=1.: at+f*(np.where(u > 0, u*k, u)*wide)[:, None]+s*(v*w*deep/2)[:, None]+(0, 0, 1.)*np.asarray(z)
    wave = .035*min(1., wide)*np.sin(5*a+ph[2])
    wave = np.r_[0, wave, 0][:, None]
    lip = max(.05, thick*.34)
    top = np.stack([ring(.0, 0), ring(.34, .004), ring(.62, -.002), ring(.84, .006+wave*.3), ring(.95, .0+wave*.7), ring(1., -lip*.45+wave)])
    bot = np.stack([ring(1., -lip*.45+wave), ring(.985, -lip+wave), ring(.86, -lip*1.25+wave*.6), ring(.60, -lip-thick*.55, .97), ring(.32, -lip-thick*1.35, .90), ring(.12, -lip-thick*2.6, .74), ring(.02, -lip-thick*4.2, .46)])
    s1 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring(1., 0), axis=0), axis=1))]
    o = g.random(2)
    out = lambda X: np.linalg.norm((X-at)*(1, 1, 0), axis=-1)
    tone = np.array([.62, .80, .66, 1.06, .84, 1.5])[:, None]*(1+.10*np.sin(v*7+ph[3]))[None]          # it grew in bands, a dark and a pale one each wet season
    sheet(M, top_, top, np.stack([np.broadcast_to(s1[None]/3., top.shape[:2])+o[0], out(top)/3.+o[1]], -1), unit(np.stack([np.broadcast_to((0, 0, 1.), top[0].shape)]*4+[np.broadcast_to(f*.15+(0, 0, 1.), top[0].shape), unit(ring(1., 0)-at+f*.01)+(0, 0, .7)])), tone[..., None]*np.array([1.05, .96, .84])*col)
    d = unit(ring(1., 0)-at+f*.01)
    N = unit(np.stack([d+(0, 0, .1), d-(0, 0, .6), d*.4-(0, 0, 1.), d*.4-(0, 0, 1.), d*.7-(0, 0, .8), d-(0, 0, .5), d-(0, 0, .3)]))
    c = np.array([1.15, 1.05, .92, .80, .66, .60, .62])[:, None, None]*np.ones((1, n, 3))
    rows = np.r_[0, np.cumsum(np.linalg.norm(np.diff(bot[:, n//2], axis=0), axis=1))]
    for i, j, mat in ([(0, 7, FLESH)] if plain else ((0, 2, GLOW), (1, 7, rk.GILL)) if lit else ((0, 2, FLESH), (1, 7, rk.GILL))):
        t = 1. if mat == GLOW else 2.
        if mat == rk.GILL:          # leaves of flesh from its foot to its rim, a real one every hand's breadth
            sheet(M, mat, bot[i:j], np.stack([np.broadcast_to(s1[None]/1., bot[i:j].shape[:2]), np.broadcast_to(rows[i:j, None]/1., bot[i:j].shape[:2])], -1), N[i:j], np.clip(c[i:j]*(np.array([1.0, 1.20, 1.22]) if lit else np.array([1.12, 1.06, .96])), 0, 1))
            m_ = int(np.clip(round(s1[-1]/.045), 12, 34)) if wide > .35 else 0
            for h_ in np.linspace(.06, .94, m_):
                L_ = np.stack([[np.interp(h_*s1[-1], s1, bot[q, :, w]) for w in range(3)] for q in range(1, 6)])
                e_ = unit(np.gradient(L_, axis=0))
                o_ = unit(np.cross(e_, (0, 0, 1.))+1e-6)
                b_ = L_-(0, 0, 1.)*np.array([.0, .007, .012, .010, .002])[:, None]*min(1.4, .5+wide)
                X_ = np.stack([L_+(0, 0, .01), b_])
                U_ = np.stack([np.stack([0*rows[1:6]+h_*7, 0*rows[1:6]+h_*7+.012]), np.stack([rows[1:6]/1.]*2)], -1)
                for k_ in (1, -1):
                    sheet(M, mat, X_, U_, np.broadcast_to(o_*k_, X_.shape), np.array([.55, 1.])[:, None, None]*np.ones((1, 5, 3)))
            continue
        sheet(M, mat, bot[i:j], np.stack([np.broadcast_to(rows[i:j, None]/t, bot[i:j].shape[:2])+o[1], np.broadcast_to(s1[None]/t, bot[i:j].shape[:2])+o[0]], -1), N[i:j], c[i:j]*(PALE if mat == FLESH else .42))
    M.hull(np.concatenate([ring(.95, -.005), ring(.85, -.16), [at-f*.2, at-f*.2-(0, 0, .3)]]))


def ceiling(M, r, high, n=30, long=1.1, seed=1, c=(0, 0), r0=.7, under=2.3, sweep=.5, vault=.5, z=0., r1=.965):
    """The gills of a hall's roof as they are from below: thin curtains that run out from the middle to the wall in one slow curve, side by side, a shorter one
    between each two; each hangs in soft folds, paler and more lit towards its hem. r, high, vault, z: the hall's own, as `road.chamber` was given them.
    under: no hem comes lower than this over the floor."""
    g = rk.rng(seed)
    p = np.linspace(0, math.pi/2, 60)
    roof = lambda q: np.interp(q, (np.cos(p)**vault)[::-1], (np.sin(p)**.92*high)[::-1])
    for i in range(n*2):
        short = i % 2
        a0 = i*math.pi/n+g.uniform(-.015, .015)
        far = np.linspace(.2, r1, 80)
        r1_ = float(far[roof(far) > under+.35].max(initial=.3))          # past there the roof is too low for a gill: what was left of it hung in the air as a plank
        q = np.linspace((.50 if short else r0/r)+g.uniform(-.03, .03), r1_, 27 if short else 45)          # enough of them to carry its folds: with half as many the hem is a row of torn points
        a = a0+sweep*(q-.5)+.025*np.sin(q*9+i)
        zt = roof(q)-.02
        t = np.linspace(0, 1, len(q))
        l = (.60 if short else 1.)*long*g.uniform(.86, 1.10)*(.25+.75*np.sin(np.clip(t*.90+.07, 0, 1)*math.pi)**.7)*(1+.07*np.sin(t*15+i)+.025*np.sin(t*24+i*2))
        l = l*(1-.16*np.clip(np.sin(t*21+i*2.3), 0, 1)**4-.010*g.random(len(q)))          # torn along its hem
        l = np.minimum(l, np.maximum(zt-under, .10))
        T = np.stack([c[0]+q*r*np.cos(a), c[1]+q*r*np.sin(a), z+zt+.12], -1)
        e = unit(np.gradient(T, axis=0)*(1, 1, 0))
        o = np.stack([-e[:, 1], e[:, 0], 0*q], -1)
        w = (.055*np.sin(t*(11 if short else 17)+i*1.3))[:, None]          # the folds, wider the lower they are
        X = np.stack([T-(0, 0, 1.)*(l*k)[:, None]+o*w*f for k, f in ((0, 0), (.45, .5), (.82, 1.2), (1., 1.8))])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]
        U = np.stack([np.stack([0*l, l*.45, l*.82, l])/2+i*.13, np.broadcast_to(d[None]/2., X.shape[:2])+i*.29], -1)
        k = np.array([[.10, .11, .105], [.24, .27, .26], [.42, .49, .47], [.60, .74, .70]])[:, None]*np.ones((1, len(q), 1))*g.uniform(.86, 1.06)
        for u in (1, -1):
            sheet(M, rk.GILL, X+o*u*np.array([.045, .022, .010, .004])[:, None, None], np.stack([U[..., 1]*1.1, U[..., 0]*1.1], -1), np.broadcast_to(o*u*.8-np.array([0, 0, .6]), X.shape), k)


def ruff(M, x, y, top, r=.36, tiers=6, each=5, long=.75, drop=.34, seed=1, lit=.0, tone=(.74, .86, .84)):
    """Gills that closed round a pillar where it met the roof: cupped leaves of flesh in tiers, one over another as on an old oyster shell, veined from root to hem, the hem thin, waved and torn.
    top: the height of the highest tier; each: leaves in a tier. About 180 triangles a leaf."""
    g = rk.rng(seed)
    u, v = np.meshgrid(np.linspace(-1, 1, 12), np.array([0, .22, .52, .84, 1.]), indexing="ij")
    for t in range(tiers):
        R = r*(1+.10*(tiers-t))
        for k in range(each):
            a = (k+.5*(t % 2)+g.uniform(-.12, .12))*2*math.pi/each
            L, D = long*(1-.09*t)*g.uniform(.75, 1.12), g.uniform(.45, .9)*long
            w = math.pi/each*g.uniform(1.05, 1.45)
            hem = 1+.07*np.sin(u*9+t+k)+.05*np.sin(u*19+k*2)-.07*np.clip(np.sin(u*6+k*3), 0, 1)**4-.22*np.abs(u)**4
            q = v*hem
            b = a+u*w*(1-.25*v**2)
            rad = R+L*np.sin(q*1.35)/np.sin(1.35)*(1-.28*u*u)
            z = top-t*drop-D*(1-np.cos(q*1.35))/(1-math.cos(1.35))*.75+.05*np.sin(u*8+k)*v**2+.10*u*u*v
            X = np.stack([x+rad*np.cos(b), y+rad*np.sin(b), z], -1)
            N = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))+1e-9)
            N = np.where(N[..., 2:] < 0, -N, N)
            c = np.interp(v, [0, .3, .8, 1.], [.30, .70, 1.05, 1.2])[..., None]*np.array(tone)*g.uniform(.78, 1.05)
            U = np.stack([u*w*(R+L*.5)*1.0+t*.21, q*L*.9+k*.37], -1)          # veined from root to hem
            for e in (1, -1):
                sheet(M, rk.GILL, X+N*e*np.interp(v, [0, 1], [.018, .004])[..., None], U, N*e, np.clip(c*(1. if e < 0 else .62), 0, 1))


def threads(M, spots, seed=1, n=7, long=1.2):
    """White threads of the fungus that spread over a floor from each spot (x, y, z), forking as they go."""
    g = rk.rng(seed)
    for x, y, z in spots:
        for i in range(n):
            a = i*2*math.pi/n+g.uniform(-.3, .3)
            l, w = long*g.uniform(.5, 1.2), g.uniform(-.7, .7)
            q = np.linspace(0, 1, 11)
            b = a+w*q+.12*np.sin(q*7+i)
            P = np.stack([x+q*l*np.cos(b), y+q*l*np.sin(b), z+.004+.010*(1-q)], 1)
            t = g.uniform(.006, .013)
            tube(M, P, [t*2.1, t*1.5, t*.5], 3, FLESH, 1.25, flat=.6, up=(0, 0, 1.))
            for k in (4, 7):
                h = b[k]+g.choice([-1, 1])*g.uniform(.5, .9)
                m = l*g.uniform(.2, .45)
                tube(M, [P[k], P[k]+np.array([math.cos(h), math.sin(h), 0])*m*.35, P[k]+np.array([math.cos(h+.15), math.sin(h+.15), 0])*m*.7, P[k]+np.array([math.cos(h+.35), math.sin(h+.35), 0])*m-(0, 0, .004)], [t*.8, t*.55, t*.2], 3, FLESH, 1., flat=.6, up=(0, 0, 1.))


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


def toad(M, at, r=.12, h=.22, lit=True, lean=(0, 0), n=8, seed=0, small=False):
    """One small cap on its stalk."""
    at = np.asarray(at, float)
    top = at+(lean[0], lean[1], h)
    tube(M, [at-(0, 0, .04), (at+top)/2+(lean[0]*.2, 0, 0), top], [r*.30, r*.22, r*.20], 3 if small else 5, FLESH, PALE*.9, tip=False)
    a = np.linspace(0, 2*math.pi, n+1)
    q, z = np.array([0, .42, .76, 1., .60, .15]), np.array([.62, .54, .32, -.02, .10, .06])*r*1.5
    X = np.stack([top[0]+q[:, None]*r*np.cos(a), top[1]+q[:, None]*r*np.sin(a), np.broadcast_to(top[2]+z[:, None], (6, n+1))], -1)
    N = unit(np.stack([q[:, None]*np.cos(a), q[:, None]*np.sin(a), np.broadcast_to(np.array([1, .9, .3, -.3, -1, -1])[:, None], (6, n+1))], -1))
    U = np.stack([np.broadcast_to(a/6.28*.05+seed*.13, (6, n+1)), np.broadcast_to(q[:, None]*.025+seed*.17, (6, n+1))], -1)
    sheet(M, GLOW if lit else CAP, X[:4], U[:4], N[:4], np.array([.34, .36, .46, .95])[:, None, None]*np.array([.74, 1., 1.04])*np.ones((1, n+1, 1))*(.84+.05*(seed*7 % 5)))
    if not small:
        sheet(M, GLOW if lit else FLESH, X[3:], U[3:], N[3:], .8)


def bed(M, spots, seed=1, size=1., every=9):
    """Caps of all sizes at `spots`: (x, y, z, how wide the drift is). They stand as they grow, in tufts: two or three broad ones, and small ones crowded shoulder to
    shoulder under their rims and out to the tuft's edge."""
    g = rk.rng(seed)
    for x, y, z, w in spots:
        for j in range(max(1, round(every/4))):
            a, q = g.uniform(0, 6.28), w*math.sqrt(g.random())*.8
            cx, cy = x+q*math.cos(a), y+q*math.sin(a)
            R = size*g.uniform(.085, .15)
            for i in range(int(g.integers(16, 25))):
                b, d = i*2.4+g.uniform(-.3, .3), R*.74*math.sqrt(i)
                r = R*(1. if i == 0 else g.uniform(.50, .80) if i < 4 else g.uniform(.26, .52))
                h = r*g.uniform(1.3, 2.3)*(1.35 if i == 0 else 1.)
                toad(M, (cx+d*math.cos(b), cy+d*math.sin(b), z), r, h, i % 3 != 1, (.22*d*math.cos(b), .22*d*math.sin(b)), 14 if i == 0 else 11 if i < 5 else 7, i+j*7, small=i >= 5)


def twigs(M, spots, seed=1, n=9, long=.7, col=(1.0, .98, .92)):
    """Dead twigs and rootlets the threads have eaten white, tangled where they fell: (x, y, z)."""
    g = rk.rng(seed)
    for x, y, z in spots:
        for i in range(n):
            a, l = g.uniform(0, 6.28), long*g.uniform(.5, 1.2)
            d = np.array([math.cos(a), math.sin(a), 0])
            e = np.array([-d[1], d[0], 0])
            p = np.array([x, y, z])+d*g.uniform(0, .3)+e*g.uniform(-.2, .2)
            t = g.uniform(.006, .013)
            P = np.stack([p, p+d*l*.35+e*.05*l+(0, 0, .10*l), p+d*l*.7-e*.04*l+(0, 0, .16*l*g.random()), p+d*l+(0, 0, .02)])
            tube(M, P, [t, t*.9, t*.6, t*.25], 3, FLESH, np.array(col)*1.3*g.uniform(.7, 1.), tip=True)
            for k in (1, 2):
                for v in (-1, 1):
                    h = unit(d+e*v*g.uniform(.6, 1.3)+(0, 0, g.uniform(-.1, .5)))
                    tube(M, [P[k], P[k]+h*l*.32-(0, 0, .015)], [t*.6, t*.15], 3, rk.GILL, np.array(col)*g.uniform(.6, 1.), tip=True)
