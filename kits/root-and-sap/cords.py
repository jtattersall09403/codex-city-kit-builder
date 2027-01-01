"""Roots one stands beside, as solids: every furrow, ridge, check and fork is in the shape, and the sheet only carries the skin.

    cord(M, line, r, seed, out)        one root: five or six ridges that wander along it, part and close, the furrows between them as deep as a third of it, checks across
                                       the ridges, knots. line: points; r: radius along it; out: the side that is seen, so that the far half costs half as much
    braid(M, line, r, turns, n)        two or three of them wound tight, each running on over the floor by itself

Smoothing a pipe and painting grain on it does not do for what stands within a yard of an eye: the study's squares showed furrows a hand deep, lit on one side.
About 35 triangles a centimetre of length for a root 0.5 m through; near=False halves it.
"""
import math

import numpy as np

import rootkit as rk
from rootkit import spline, tube, unit

WET = "RooWet"          # old root with water standing in its clefts
DARK, BODY, RUB, MOSSY, RUST = (np.array(c) for c in ((.11, .09, .07), (.66, .60, .50), (1.22, 1.08, .86), (.50, .66, .22), (.62, .42, .28)))


def _wave(g, n=3, lo=.5, hi=2.5):
    """A smooth wander along a length: a few sines of no common measure."""
    k, p, a = g.uniform(lo, hi, n), g.uniform(0, 6.28, n), g.uniform(.5, 1., n)/n
    return lambda s: sum(a_*np.sin(k_*s+p_) for a_, k_, p_ in zip(a, k, p))


def relief(s, a, r, seed, ridges=5, calm=0.):
    """(how far each point stands off the round, in parts of r; how deep it lies, 0 in a furrow to 1 on a ridge; where moss would root, 0 to 1)."""
    g = rk.rng(seed)
    w1, w2, w3, w4, w5, tw = _wave(g), _wave(g), _wave(g, 3, 2., 6.), _wave(g, 3, 1., 4.), _wave(g, 3, .8, 2.), g.uniform(-.5, .5)*(1-.85*calm)
    b = a+tw*s+.55*(1-.7*calm)*w1(s)+.18*np.sin(2*a+2.3*s+w2(s)*3)
    edges = np.cumsum(g.uniform(.6, 1.5, ridges)); edges = edges/edges[-1]*2*math.pi
    edges = np.r_[0, edges]
    q = b % (2*math.pi)
    i = np.clip(np.searchsorted(edges, q, "right")-1, 0, ridges-1)
    x = (q-edges[i])/(edges[i+1]-edges[i])
    big = np.clip(4*x*(1-x), 0, 1)**.50          # broad ridges with a sharp cleft between
    high = (g.uniform(.72, 1.12, ridges)[i]+.20*np.sin(s*g.uniform(1.2, 3.2, ridges)[i]+g.uniform(0, 6, ridges)[i]))
    y = x*g.uniform(2.2, 3.6, ridges)[i]+.35*np.sin(s*3.1+i*2.)+.5*w3(s)
    small = np.abs(np.sin(y*math.pi))**.6
    t = s*g.uniform(4., 7., ridges)[i]+1.3*np.sin(x*4+i)+g.uniform(0, 9, ridges)[i]
    check = np.exp(-((t % 2.7-1.35)/.26)**2)*(big > .55)*(np.sin(t*.37+i) > -.1)          # cracks across a ridge, where the root bent
    knot = 0.
    for _ in range(max(1, int((s.max()-s.min())/1.1))):
        s0, a0, k_ = g.uniform(s.min(), s.max()), g.uniform(0, 6.28), g.uniform(.5, 1.)
        d = np.hypot((s-s0)/(r*k_*1.1+.02), ((a-a0+math.pi) % (2*math.pi)-math.pi)/(.55*k_))
        knot = knot+.24*k_*(np.exp(-d*d)-.75*np.exp(-(d*2.6)**2))
    knot = knot*(1-.75*calm)
    H = .40*(big*high-.62)+.13*(small-.6)*(.4+.6*big)-.10*check+knot+.05*np.sin(s*9+3*a)
    deep = np.clip(big*high*.80+.24*(small-.5)-.35*check+.6*knot+.10, 0, 1.15)
    wet = np.clip(.5+.9*np.sin(s*1.3+2*a+w4(s)*4)*np.sin(a*1.7-s*.8+w5(s)*3), 0, 1)
    return H, deep, wet


def cord(M, line, r, seed=1, out=None, bold=1., sides=26, step=.06, mat=WET, tint=(1., 1., 1.), moss=.8, low=None, near=True, ridges=None, tip=True, forks=0, floor=None, calm=0.):
    """calm: 1 for one of a bundle, whose ridges run straight along it and have few knots. low: the floor's height, moss is thick near it. forks: how many of its own roots it gives off in its last third. floor(x, y): what they run over."""
    g = rk.rng(seed*7+1)
    line = np.asarray(line, float)
    L = np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
    n = max(8, round(L/(step if near else step*1.7)))
    P = spline(line, n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    T = unit(np.gradient(P, axis=0))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    O = np.broadcast_to((0., 0., 1.), P.shape) if out is None else np.broadcast_to(np.asarray(out, float), P.shape)
    Y = unit(O-T*(O*T).sum(1, keepdims=True)+1e-6)
    X_ = np.cross(Y, T)
    if out is None:
        A = np.linspace(0, 2*math.pi, sides+1)
    else:          # close together where it is seen, far apart behind
        f = round(sides*.74)
        A = np.r_[np.linspace(-1.9, 1.9, f+1), np.linspace(1.9, 2*math.pi-1.9, sides-f+1)[1:]]+math.pi/2
    a, S = np.meshgrid(A, s)
    H, deep, wet = relief(S, a, float(r.mean()), seed, ridges or max(4, min(7, round(4+float(r.mean())*8))), calm)
    H = H*bold
    H[:, -1], deep[:, -1], wet[:, -1] = H[:, 0], deep[:, 0], wet[:, 0]
    R = r[:, None]*(1+H)
    Q = P[:, None]+(X_[:, None]*np.cos(A)[None, :, None]+Y[:, None]*np.sin(A)[None, :, None])*R[..., None]
    N = unit(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))+1e-12)
    D = Q-P[:, None]
    N = np.where((N*D).sum(-1, keepdims=True) < 0, -N, N)
    N[:, 0] = N[:, -1] = unit(N[:, 0]+N[:, -1])
    k = deep[..., None]
    C = DARK*(1-np.clip(k*1.45, 0, 1)**1.3)+BODY*np.clip(k*1.45, 0, 1)**1.3
    C = C+(RUB-C)*np.clip((k-.62)*1.9, 0, 1)
    C = C+(RUST*k-C)*np.clip((1-wet[..., None])*1.5-.9, 0, .7)          # where it is raw and red
    m = np.clip(wet*2.0-.72, 0, 1)*np.clip(1.35-deep, .35, 1)+.75*np.clip(N[..., 2], 0, 1)*wet
    if low is not None:
        m = m+.9*np.exp(-np.clip(Q[..., 2]-low, 0, None)/.38)*np.clip(1.3-deep*.5, 0, 1)
    m = np.clip(m*moss, 0, .88)[..., None]
    C = C*(1-m)+MOSSY*(.45+.75*np.clip(k, 0, 1))*m
    t_ = 1.6/float(np.clip(.11/max(float(r.max()), 1e-4), 1., 4.))
    rk.sheet(M, mat, Q, np.stack([(S+g.uniform(0, 5))/t_, (a*float(r.mean())*1.15+g.uniform(0, 5))/t_], -1), N, np.clip(C*np.asarray(tint), 0, 1.3))
    if tip and r[-1] > .012:
        M.poly(mat, Q[-1, :-1] if np.cross(Q[-1, 1]-Q[-1, 0], Q[-1, 2]-Q[-1, 1]) @ T[-1] > 0 else Q[-1, :-1][::-1], None, .2)
    for i in range(forks):
        j = int(n*g.uniform(.52, .88))
        e = unit(T[j]*(1, 1, .3)+np.cross(T[j], (0, 0, 1.))*g.choice([-1, 1])*g.uniform(.5, 1.1))
        w, l = r[j]*g.uniform(.28, .46), g.uniform(.5, 1.2)
        q = [P[j], P[j]+e*l*.3, P[j]+e*l*.65+g.normal(0, .05, 3), P[j]+e*l+g.normal(0, .07, 3)]
        if floor is not None:
            q = [q[0]]+[np.array([v[0], v[1], max(floor(v[0], v[1])+w*h, min(v[2], q[0][2]))]) for v, h in zip(q[1:], (.7, .45, -.6))]
            q[1][2], q[2][2], q[3][2] = (q[0][2]+2*(floor(*q[1][:2])+w*.6))/3, floor(*q[2][:2])+w*.45, floor(*q[3][:2])-w*.6
        cord(M, q, [w*1.25, w, w*.7, w*.25], seed*31+i, None, 1., 12, .075, mat, tint, moss, low, True, 4, True)
    return Q, P, r


def hair(M, p, l, seed=1, out=None, r=.012, tint=(.60, .48, .34), depth=3):
    """A hanging root no thicker than a finger, which wanders, kinks and forks again and again into thread: what hangs from every arch of a wet road."""
    g = rk.rng(seed)
    def one(p, d, l, r, left):
        n = max(5, round(l/.07))
        t = np.linspace(0, 1, n)
        w = np.cumsum(g.normal(0, .020, (n, 3)), 0)*(1, 1, .4)
        d = np.asarray(d, float)
        P = p+d*l*t[:, None]+np.array([0, 0, -1.])*(.30*l*t*t)[:, None]+w*min(1.5, l*2)
        P[0] = p
        tube(M, P, [r, r*.8, r*.55, r*.18], 5 if r > .006 else 3, rk.STRAND, np.array(tint)*g.uniform(.7, 1.2), tip=True)
        if left:
            for j in range(int(g.integers(2, 5))):
                i = int(n*g.uniform(.2, .85))
                e = unit(d+np.r_[g.normal(0, .75, 2), g.normal(-.1, .25)])
                one(P[i], e, l*g.uniform(.3, .62), max(.0018, r*g.uniform(.4, .65)), left-1)
    d = np.array([g.normal(0, .2), g.normal(0, .2), -1.]) if out is None else unit(np.asarray(out)*.45+(g.normal(0, .25), g.normal(0, .25), -1.))
    one(np.asarray(p, float), unit(d), l, r, depth)


def braid(M, foot, head, r=.30, turns=1.1, n=2, seed=1, run=(1.1, 2.0), floor=None, tint=(1., 1., 1.), low=0., moss=1., wide=None, over=None):
    """n strands wound tight on each other from the vault at `head` to the floor at `foot`: each opens from the twist, runs out over the floor as a root of its own, forks and goes under.
    wide: how far the strands stand from the middle (r*.80 holds two of them pressed together)."""
    g = rk.rng(seed*19+5)
    foot, head = np.asarray(foot, float), np.asarray(head, float)
    fl = floor or (lambda x, y: foot[2])
    w = wide or r*(.80 if n == 2 else 1.02)
    way = g.choice([-1, 1])
    a0 = g.uniform(0, 6.28)
    for i in range(n):
        a = a0+2*math.pi*i/n
        u = np.linspace(0, 1, 19)
        th = a+way*turns*2*math.pi*u
        R = w*(1+1.3*np.exp(-u/.13)+1.3*np.exp(-(1-u)/.14))
        C = foot+(head-foot)*u[:, None]
        P = C+np.stack([R*np.cos(th), R*np.sin(th), 0*u], 1)
        P[:, 2] = foot[2]+(head[2]-foot[2])*(.07+.90*u)
        b = a-way*.45
        q = np.array([.14, .34, .60, .84, 1.])
        l = g.uniform(*run)
        bb = b-way*(.25*q+g.uniform(-.1, .45)*q*q)
        F = np.stack([foot[0]+(R[0]+l*q)*np.cos(bb), foot[1]+(R[0]+l*q)*np.sin(bb), 0*q], 1)
        F[:, 2] = [fl(x, y)+r*h for (x, y), h in zip(F[:, :2], (1.05, .55, .26, .06, -.7))]
        H = P[-1]+np.array([[math.cos(th[-1]), math.sin(th[-1]), 0]])*np.array([[.5], [1.1]])*1.+np.array([[0, 0, .10], [0, 0, .30]])
        L = np.vstack([F[::-1], P, H])
        k = np.linalg.norm(np.diff(L, axis=0), axis=1)
        s = np.r_[0, np.cumsum(k)]
        W = np.interp(s, [0, s[2], s[4], s[6], s[12], s[-3], s[-1]], [r*.28, r*.72, r*1.05, r*1.22, r*1.0, r*1.1, r*.7])
        t = np.linspace(0, 1, 60)
        m = max(8, round(s[-1]/.07))
        Y = spline(L, m)
        ax = foot+(head-foot)*np.clip((Y[:, 2:]-foot[2])/(head[2]-foot[2]), 0, 1)
        o = Y-ax
        o = np.where((Y[:, 2:] < foot[2]+r*1.6), np.array([0, 0, 1.])*1.2+o*.25, o)
        q_, *_ = cord(M, L, W, seed*41+i, unit(o+1e-6), 1.1, 26, .07, tint=tint, low=low, moss=moss)
        if over is not None:          # the model that takes its moss
            coat(over, q_, seed*43+i, -.22, .035, low=low, foot=.45)
        for j in range(5):          # its foot divides
            p = spline(F[::-1], 30)[int(g.integers(9, 27))]
            e = unit(np.array([math.cos(bb[2]+g.uniform(-1.1, 1.1)), math.sin(bb[2]+g.uniform(-1.1, 1.1)), 0]))
            w_, l_ = r*g.uniform(.26, .42), g.uniform(.5, 1.2)
            Q = [p, p+e*l_*.3, p+e*l_*.65, p+e*l_]
            Q = [Q[0]]+[np.array([v[0], v[1], fl(v[0], v[1])+w_*h]) for v, h in zip(Q[1:], (.9, .4, -.7))]
            cord(M, Q, [w_*1.2, w_, w_*.7, w_*.3], seed*97+i*7+j, None, 1., 11, .08, tint=tint, low=low, moss=moss)
    for i in range(3):          # thin ones that have wound on over both
        u = np.linspace(g.uniform(0, .2), g.uniform(.6, .95), 20)
        th = g.uniform(0, 6.28)+way*(turns+g.uniform(-.5, .1))*2*math.pi*u
        R = w+r*(.95+.1*np.sin(u*21+i))
        P = foot+(head-foot)*u[:, None]+np.stack([R*np.cos(th), R*np.sin(th), 0*u], 1)
        cord(M, P, [.02, .05, .06, .045, .018], seed*13+i, None, 1., 9, .08, tint=tint, moss=moss)


def _lump(P, seed, k=1.):
    """Even lumps over space, about -1 to 1: where moss has taken, and its cushions when k is great."""
    p = rk.rng(seed).uniform(0, 6.28, 12)
    x, y, z = P[..., 0]*k, P[..., 1]*k, P[..., 2]*k
    return (np.sin(2.1*x+1.3*y+p[0])*np.sin(1.7*z-1.1*y+p[1])+.7*np.sin(3.7*y+2.9*z+p[2])*np.sin(4.1*x-1.9*z+p[3])+.5*np.sin(7.3*z+5.1*x+p[4])*np.sin(6.7*y-3.1*x+p[5]))/1.5


def coat(M, Q, seed=1, cover=.0, high=.05, low=None, foot=.5, N=None, tint=(1., 1., 1.), mat="RooCushion", fringe=.5):
    """Moss that has grown over a skin, in its own shape: a second skin that rises out of the clefts where moss has taken and goes back under the bark where it has not, so its edge is the
    edge of the furrows and never an outline. Q (rows, across, 3): what `cord` gives back, or a floor. cover: -1 little, 0 half of what looks up, 1 nearly all; low: thicker near that height."""
    g = rk.rng(seed*3+1)
    Q = np.asarray(Q, float)
    if N is None:
        N = unit(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))+1e-12)
        D = Q-Q[:, :-1].mean(1, keepdims=True)
        N = np.where((N*D).sum(-1, keepdims=True) < 0, -N, N)
    N = np.broadcast_to(N, Q.shape)
    k = _lump(Q, seed)*.9+_lump(Q, seed+1, 3.1)*.45+.75*np.clip(N[..., 2], -.6, 1)-.55+cover
    if low is not None:
        k = k+1.0*np.exp(-np.clip(Q[..., 2]-low, 0, None)/foot)
    t = np.clip(k*1.5, -1, 1)
    h = high*np.where(t > 0, np.clip(t, 0, 1)**.55, t*1.2)*(1+.35*_lump(Q, seed+2, 9.)+.2*_lump(Q, seed+3, 19.))
    X = Q+N*h[..., None]
    n = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))+1e-12)
    n = unit(np.where((n*N).sum(-1, keepdims=True) < 0, -n, n)+N*.35)
    q = np.clip(t*1.1, 0, 1)**.7
    C = (.34+.66*q)[..., None]*np.asarray(tint)*(1+.22*_lump(Q, seed+5, 5.))[..., None]
    a = np.abs(N).reshape(-1, 3).mean(0).argmax()          # laid flat from the side it is mostly seen from
    U = np.cumsum(np.r_[np.zeros((1, Q.shape[1])), np.linalg.norm(np.diff(Q, axis=0), axis=2)], 0), np.cumsum(np.c_[np.zeros(Q.shape[0]), np.linalg.norm(np.diff(Q, axis=1), axis=2)], 1)
    U = np.stack([np.broadcast_to(U[0].mean(1, keepdims=True), Q.shape[:2]), U[1]], -1)/.7+g.random(2)
    up = (t[:-1, :-1] > 0) | (t[1:, :-1] > 0) | (t[:-1, 1:] > 0) | (t[1:, 1:] > 0)
    I, J = np.nonzero(up)
    A, B, D_, E = (I, J), (I+1, J), (I+1, J+1), (I, J+1)
    flip = np.einsum("ij,ij->i", np.cross(X[B]-X[A], X[D_]-X[A]), N[A]) < 0
    for T in ((A, B, D_), (A, D_, E)):
        o = [np.stack([V[T[0]], V[T[1]], V[T[2]]], 1) for V in (X, U, np.clip(C, 0, 1.2), n)]
        o = [np.where(flip[:, None, None], v[:, ::-1], v) for v in o]
        keep = np.linalg.norm(np.cross(o[0][:, 1]-o[0][:, 0], o[0][:, 2]-o[0][:, 0]), axis=1) > 1e-7
        if keep.any():
            M.parts.setdefault(mat, []).append(tuple(v[keep] for v in o))
    if fringe:          # the shoots that stand out past its edge
        e = np.argwhere((t > .05) & (t < .45))
        for i, j in e[g.permutation(len(e))[:int(len(e)*fringe*.25)]]:
            d = unit(N[i, j]+g.normal(0, .5, 3)-np.array([0, 0, .5]))
            tube(M, [X[i, j]-N[i, j]*.01, X[i, j]+d*g.uniform(.025, .06)], [.006, .001], 3, mat, np.array(tint)*g.uniform(.8, 1.2), tip=True)
    return X


def vines(M, Q, n=5, seed=1, r=(.004, .013), tint=(.80, .78, .60), moss=1., seen=(.12, .66)):
    """Thin roots and mossy creepers that grow over a cord: Q is what `cord` gave. Each keeps to its skin, crosses its ridges aslant and forks. seen: which share round it, from and to."""
    g = rk.rng(seed*23+9)
    m, k = Q.shape[0], Q.shape[1]-1
    ax = Q[:, :-1].mean(1)
    def one(i, j, di, w, left):
        P, dj = [], g.choice([-1, 1])*g.uniform(.05, .35)
        wv, wp = g.uniform(.25, .7, 2), g.uniform(0, 6.28, 2)
        L = int(g.uniform(.12, .34)*m)
        for q in range(L):
            i += di
            dj = dj*.93+g.normal(0, .11)
            j = float(np.clip(j+dj+.55*math.sin(q*wv[0]+wp[0])+.35*math.sin(q*wv[1]*2.3+wp[1]), seen[0]*k, seen[1]*k))
            if not 1 < i < m-2:
                break
            a, b = int(j), j-int(j)
            v = Q[i, a]*(1-b)+Q[i, (a+1) % k]*b
            P.append(v+unit(v-ax[i])*w*.55)
        if len(P) < 5:
            return
        P = np.array(P)
        P[1:-1] = (P[:-2]+P[1:-1]*2+P[2:])/4
        tube(M, P, [w*.5, w, w*.9, w*.7, w*.25], 5 if w > .010 else 3, rk.STRAND, np.array(tint)*g.uniform(.6, 1.1)*(1 if g.random() > .35*moss else np.array([.72, 1.05, .42])), tip=True)
        if left:
            for _ in range(2):
                one(int(np.clip(i-di*g.uniform(.2, .8)*len(P), 2, m-3)), float(np.clip(j+g.normal(0, 1.), 0, k-1)), di, w*.6, left-1)
    for _ in range(n):
        one(int(g.integers(3, m-4)), g.uniform(*seen)*k, int(g.choice([-1, 1])), g.uniform(*r), 1)
