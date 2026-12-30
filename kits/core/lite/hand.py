"""What grows, what is tied and what is raised by hand: roots that hang out of a bank or a roof, a tree used as it grew, rope lashed round it, a ring of cut
stones, a beast's backbone overhead, a river canoe. From the Lilmothiit den lane (December 2026).

    from lite import hand
    hand.root_mass(m, p, out, W, 'beam0', 1.)                 a knot of roots breaking out at p, forked, with hair: 2,200 triangles at the full, 900 with many=2
    hand.log(m, points, radii, W, 'beam0')                    a trunk that swells and pinches, with the stubs of its branches: 2 x sides a step
    hand.lashing(m, at, axis, r, S, cross=way)                rope as thick as a finger round one pole or two: 320
    hand.arch_ring(m, line, out, 'Stone', wide=.42, deep=.3)  wedge stones along any line that stands, foot to foot: 18 a stone
    hand.vertebra(m, c, along, across, B)                     one joint of a great spine seen from under; gives the two cups its ribs turn in: 700
    hand.canoe(m, at, yaw, 4.4, G)                            five lapped strakes a side, high stems, ribs and thwarts, both faces: 2,900
    hand.limb(m, points, radii, W, 'beam0')                   what they are all made of: a round thing along a path, its grain along it

W, G are timber, S fibre, B bone (craft.Stock). Metres. Tried first: `cover.bundle` and `strand.wand`, which keep one thickness and no fork; `craft.turns` alone,
which reads as a band; `hull.planking`, whose frames stand too far apart for a boat a man can lift."""
import math

import numpy as np

from . import beasts, cover, craft
from .hollow import noise

TAU = math.tau
UP = np.array([0, 0, 1.])
ROOT = np.array([.62, .52, .41])                            # a root's colour over dark timber


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smooth(P, k=2):
    """A line of points with k-1 more between each pair, on the curve through them."""
    P = np.asarray(P, float)
    n, out = len(P), []
    for i in range(n-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(n-1, i+2)]
        for t in np.arange(k)/k:
            out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array([*out, P[-1]])


def limb(m, path, r, stock, row, sides=6, col=1., tip=True, up=None):
    """A grown round thing along a path, its grain along it: a root, a carved tail, a bundle of reed. r: a number or one a point. craft.turned is for what is straight."""
    X = np.asarray(path, float)
    r = np.broadcast_to(np.asarray(r, float), len(X))
    T = unit(np.gradient(X, axis=0))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    A = np.linspace(0, TAU, sides+1)
    x = np.cross(T[0], [0, 0, 1.] if abs(T[0][2]) < .85 else [1., 0, 0]) if up is None else np.cross(T[0], up)
    G = []
    for p, t, q in zip(X, T, r):
        x = unit(x-t*(x @ t))
        y = np.cross(t, x)
        G.append(p+q*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y))
    G = np.array(G)
    half = sides//2
    h = np.r_[np.linspace(0, 1, half+1), np.linspace(1, 0, sides-half+1)[1:]]
    wide = min(.96, math.pi*max(r.max(), .01)/stock.tall(row))
    o = float(np.random.default_rng([int(abs(v)*97) % 65521 for v in X[0]]).random())
    UV = np.stack(np.broadcast_arrays((o+s/stock.metres)[:, None], stock.v(row, .02+(o*7 % 1)*(.96-wide)+wide*h)[None]), -1)
    c = np.asarray(col, float)
    c = c[:, None]*np.ones(3) if c.ndim == 1 and len(c) == len(X) != 3 else c      # one shade a point, or one colour a point
    C = np.broadcast_to(c[:, None] if c.ndim == 2 else c, G.shape)
    k = np.cross(G[1, 1]-G[1, 0], G[2 if len(G) > 2 else 0, 0]-G[1, 0])*(1 if len(G) > 2 else -1) @ (G[1, 0]-X[1])
    m.grid(stock.mat, G, UV, C, True, back=k < 0)
    if tip:
        for i, d in ((0, -1), (-1, 1)):
            if r[i] > .012:
                q = G[i, :-1]
                m.poly(stock.mat, q if np.cross(q[1]-q[0], q[2]-q[0]) @ T[i]*d > 0 else q[::-1], [(float(UV[i, 0, 0])+.02*math.cos(a), float(stock.v(row, .5+.2*math.sin(a)))) for a in A[:-1]], np.clip(np.asarray(C[i, 0])*.7, 0, 1))
    return G


def strand(m, p, d, long, r, g, stock, row, wall=None, sag=.5, sides=4, col=1., n=6):
    """One root from p on the way d: it wanders, sinks with its own weight and thins to a hair. wall: the way out of the wall, which it never goes back into."""
    P, d, q = [np.asarray(p, float)], unit(np.asarray(d, float)), np.asarray(p, float)
    for i in range(n):
        d = unit(d+g.normal(0, .30, 3)-UP*sag*.55)
        if wall is not None and d @ wall < -.05:
            d = unit(d-wall*(d @ wall)*1.3)
        q = q+d*long/n
        P.append(q)
    Q = smooth(P, 2) if r > .008 else np.array(P)
    limb(m, Q, r*np.linspace(1, .10, len(Q))**.8*(1+.12*np.sin(np.arange(len(Q))*1.9+r*900)), stock, row, sides, ROOT*col, tip=False)
    return np.array(P)


def root_mass(m, p, o, stock, row="beam0", size=1., seed=0, many=5, hair=14):
    """A knot of roots breaking out of earth or plaster at p, looking out by o: a few as thick as a wrist, forks off them, and hair that hangs from the forks."""
    g = np.random.default_rng(seed)
    p, o = np.asarray(p, float), unit(np.asarray(o, float))
    s = unit(np.cross(UP, o)) if abs(o[2]) < .95 else np.array([1., 0, 0])
    tips = []
    for i in range(many):
        x = (i-(many-1)/2)/max(1, many-1)
        q = p+s*x*.34*size-o*.10+UP*g.normal(0, .06)*size
        d = o*.55+s*x*1.4-UP*g.uniform(.1, .8)
        P = strand(m, q, d, g.uniform(.55, 1.25)*size, g.uniform(.028, .055)*size, g, stock, row, o, .5, 6, g.uniform(.75, 1.05), 7)
        for j in (2, 3, 4, 5):
            if g.random() < .75:
                Q = strand(m, P[j], (P[j+1]-P[j])*2+s*g.normal(0, .25)+o*.05, g.uniform(.3, .75)*size, .017*size*g.uniform(.6, 1.1), g, stock, row, o, .8, 4, g.uniform(.7, 1.05), 5)
                tips += [Q[2], Q[3], Q[4]]
    for i in range(min(hair, len(tips)*2)):
        q = tips[int(g.integers(len(tips)))]
        l = g.uniform(.14, .55)*size
        limb(m, [q, q-UP*l*.5+s*g.normal(0, .03), q-UP*l+s*g.normal(0, .05)+o*g.normal(0, .02)], [.0050*size, .0035*size, .0015], stock, row, 3, ROOT*g.uniform(.8, 1.2), tip=False)


def log(m, P, r, stock, row="beam0", seed=0, col=.9, sides=9, knots=3):
    """A tree used as it grew: it swells and pinches, the stubs of its branches stand on it, its bark is gone in places."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    n = len(P)
    q = np.asarray(r)*(1+.07*np.sin(np.arange(n)*1.7+seed)+.05*np.sin(np.arange(n)*3.1+seed*2))
    if np.shape(col) == (3,) and n != 3:                    # one colour for the whole of it
        col = np.asarray(col, float)[None]*(1+.04*np.sin(np.arange(n)*2.3+seed))[:, None]
    C = np.broadcast_to(np.asarray(col, float), (n,)) if np.ndim(col) < 2 else np.asarray(col)
    limb(m, P, q, stock, row, sides, C*(1+.04*np.sin(np.arange(n)*2.3+seed)) if np.ndim(col) < 2 else C, tip=False)
    for _ in range(knots):
        i = int(g.integers(1, max(2, n-1)))
        d = g.normal(0, 1, 3)
        f = unit(P[min(i+1, n-1)]-P[i-1])
        d = unit(d-f*(d @ f))
        t = float(np.broadcast_to(q, (n,))[i])
        limb(m, [P[i]+d*t*.6, P[i]+d*t*1.12, P[i]+d*t*g.uniform(1.25, 1.7)+f*.03], [t*.55, t*.36, t*.24], stock, row, 6, float(np.mean(C))*.85)


def _wound(m, at, f, r, n, fibre, rope, sides, col):
    """n turns of one rope, each laid by hand: it slants a little against the last, bites in here and rides up there."""
    g = np.random.default_rng([int(abs(v)*97) % 65521 for v in at])
    _, x, y = craft.frame(at, at+f)
    A = np.linspace(0, TAU, sides+1)
    s, G, C = -n*rope*.93, [], []
    for i in range(2*n+1):
        top = i % 2
        wave = rope*g.uniform(.10, .34)*np.cos(A+g.uniform(0, TAU))+rope*.12*np.cos(3*A+g.uniform(0, TAU))
        rad = r-.004 if i in (0, 2*n) else r+rope*((1.62*g.uniform(.86, 1.12)+.10*np.cos(2*A+i)) if top else .42)
        rad = np.broadcast_to(rad, A.shape).copy()
        rad[-1], wave[-1] = rad[0], wave[0]
        G.append(at+f*(s+wave)[:, None]+rad[:, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y))
        C.append((1. if top else .34)*g.uniform(.86, 1.06))
        s += rope*.93
    G = np.array(G)
    v = np.array([float(fibre.v('rope', .5 if i % 2 else .03)) for i in range(2*n+1)])
    u = (A*r/fibre.metres)[None]+(.13*(np.arange(2*n+1)//2))[:, None]
    m.grid(fibre.mat, G, np.stack(np.broadcast_arrays(u, v[:, None]), -1), np.array(C)[:, None, None]*np.broadcast_to(np.asarray(col, float), 3)*np.ones(G.shape), True, flip=True)


def lashing(m, at, axis, r, fibre, n=8, rope=.020, cross=None, col=(1.0, .76, .50)):
    """Rope as thick as a finger, many times round and pulled across itself. cross: the way a second pole lies here, and the lashing goes round that too."""
    at, f = np.asarray(at, float), unit(np.asarray(axis, float))
    _wound(m, at, f, r*1.01, n, fibre, rope, 12, col)
    if cross is not None:
        q = unit(np.asarray(cross, float))
        for k in (-1, 1):
            _wound(m, at+q*k*r*1.15, q, r*.62, max(3, n//2), fibre, rope*.85, 9, np.array(col)*.92)
    g = np.random.default_rng(int(abs(at @ [13, 7, 3])*100))
    x = unit(np.cross(f, UP+[.1, 0, 0]))
    for k in (-1, 1):
        craft.rope(m, [at+x*r*1.05+f*k*.02, at+x*r*1.25+f*k*.05-UP*.06, at+x*r*1.2+f*k*.06-UP*g.uniform(.12, .22)], rope*.36, fibre, sides=4, tail=False)


def arch_ring(m, line, o, mat, wide=.42, deep=.34, seed=0, col=1.):
    """A ring of voussoirs along a line that stands, foot to foot: line: points of its inner edge; o: the way it looks. Each stone a wedge with its own face."""
    g = np.random.default_rng(seed)
    L, o = np.asarray(line, float), unit(np.asarray(o, float))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    n = max(5, round(s[-1]/.40))
    at = lambda q: np.array([np.interp(q, s, L[:, i]) for i in range(3)])
    mid = L.mean(0)
    for i in range(n):
        a, b = at(s[-1]*(i+.012)/n), at(s[-1]*(i+.988)/n)
        f = unit(b-a)
        u = unit(np.cross(f, o))
        u = u if u @ (mid-a) > 0 else -u                    # into the opening
        d, k = deep*g.uniform(.90, 1.08), wide/2*g.uniform(.95, 1.04)
        E = np.array([[p-o*k-u*.10, p-o*k+u*(d-.035), p-o*(k-.035)+u*d, p+o*(k-.035)+u*d, p+o*k+u*(d-.035), p+o*k-u*.10] for p in (a, b)])
        t = g.uniform(.72, 1.06)*col
        w = np.cross(E[0, 3]-E[0, 2], E[1, 2]-E[0, 2]) @ u < 0
        q = np.array([0, deep, deep+.04, deep+wide, deep+wide+.04, 2*deep+wide])/2.
        m.grid(mat, E, np.stack(np.broadcast_arrays((q+g.random())[None], (np.array([0, s[-1]/n])/2.+g.random())[:, None]), -1), np.array([.62, .95, 1.06, 1.06, .95, .62])[None, :, None]*t*np.ones(E.shape), False, back=bool(w))
        for X, y in ((E[0], -1), (E[1], 1)):
            m.poly(mat, X if np.cross(X[1]-X[0], X[3]-X[0]) @ f*y > 0 else X[::-1], None, t*.42)


def vertebra(m, c, o, s, stock, k=1., step=.8, seed=0, down=(0, 0, -1.), row="all", col=(1.12, 1.06, .94)):
    """One joint of a great spine seen from under: a waisted body, a broad saddle that hangs below it with a keel and two hollows, and on each side a stout horn that ends in the cup a rib turns in. Returns the two cups."""
    g = np.random.default_rng(seed)
    c, o, s, d = (np.asarray(v, float) for v in (c, o, s, down))
    craft.turned(m, c-o*step*.40, o, [(0, .10*k), (.015, .20*k), (.05, .255*k), (.10, .245*k), (.17, .19*k), (step*.45, .155*k), (step*.60, .180*k), (step*.70, .235*k), (step*.77, .255*k), (step*.80, .22*k), (step*.81, .12*k)], stock, row, 12, col)
    U, V = np.linspace(-1, 1, 15), np.linspace(-1, 1, 8)
    half = lambda u: step*(.50-.30*abs(u)**.8+.16*abs(u)**3)*k
    dip = lambda u, v: (.235-.17*abs(u)**1.4+.085*math.exp(-(u/.10)**2)*(1-.5*v*v)-.055*math.exp(-((abs(u)-.40)/.14)**2-(v/.55)**2)+.035*math.exp(-((abs(u)-.86)/.12)**2)-.05*v**4)*k
    G = np.array([[c+s*u*.50*k+o*(v*half(u)+.06*abs(u)*k)+d*dip(u, v) for u in U] for v in V])
    G += noise(G, seed+3, .22, 2)[..., None]*d*.014
    way = np.cross(G[3, 7]-G[3, 6], G[4, 6]-G[3, 6]) @ d
    C = np.array([[.62+.50*min(1, dip(u, v)/.26)-.22*(abs(v) > .9) for u in U] for v in V])[..., None]*np.array(col)
    m.grid(stock.mat, G, np.stack(np.broadcast_arrays(U[None]*.30+.37*seed % 1, V[:, None]*.20+.21*seed % 1), -1), C, True, back=bool(way < 0))
    E = np.array([[p-d*z for p in np.r_[G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]]] for z in (0, .09)])      # its broken rim has a thickness
    out_ = E[0, 3]-c
    w_ = np.cross(E[0, 3]-E[0, 2], E[1, 2]-E[0, 2]) @ (out_-d*(out_ @ d))
    m.grid(stock.mat, E, np.stack(np.broadcast_arrays(np.linspace(0, 1.4, E.shape[1])[None], np.array([0, .05])[:, None]), -1), np.array([.75, .4])[:, None, None]*np.array(col)*np.ones(E.shape), True, back=bool(w_ < 0))
    cups = []
    for q in (-1, 1):
        e = c+s*q*.60*k+d*.055*k
        beasts.bone(m, [c+s*q*.14*k+d*.05, c+s*q*.36*k+d*.02-o*.03, e], np.array([.105, .078, .085])*k, stock, row, 8, .85, (None, 1.55), col, seed*3+q+1)
        cups.append(e)
        for z in (-1, 1):                                   # and two small ones, fore and aft, where the next joint bears
            limb(m, [c+s*q*.17*k+o*z*step*.24+d*.12, c+s*q*.25*k+o*z*step*.40+d*.15, c+s*q*.22*k+o*z*step*.53+d*.12], [.055*k, .056*k, .020*k], stock, row, 6, np.array(col)*.88, tip=False)
    return cups


def canoe(m, at, yaw, L, stock, B=.95, D=.44, seed=0, turn=None, col=.95):
    """A river canoe : five strakes a side, each lapped on the one below, drawn up to a high stem at both ends, a rail, bent ribs and three thwarts inside. turn: a matrix that heels it, for one hung up or drawn ashore."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    c, s_ = math.cos(yaw), math.sin(yaw)
    Rz = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]) @ (np.eye(3) if turn is None else np.asarray(turn, float))
    put = lambda P: at+np.asarray(P, float) @ Rz.T
    T = np.sin(np.linspace(-1, 1, 17)*math.pi/2)
    keel = lambda t: D*(.03+.62*abs(t)**4.5)
    top = lambda t: D*(1+.75*abs(t)**3.2)
    wide = lambda t: max(.012, B/2*(1-abs(t)**2.3)**.72)
    def at_(t, q, k, off=0.):
        a = q*math.pi/2
        y, z = math.sin(a)**.72*wide(t), keel(t)+(top(t)-keel(t))*(1-math.cos(a))**.82
        n = np.array([0, math.sin(a)*.9+.1, -math.cos(a)*.8])
        return np.array([t*L/2*(1+.05*(z/D)*abs(t)**6), k*y, z])+np.array([0, k*n[1], n[2]])*off
    N = 5
    for k in (-1, 1):
        for i in range(N):
            q0, q1 = max(0, i/N-.03), (i+1)/N
            tone = np.array([1., .95, .86])*g.uniform(.68, 1.08)*col
            for inn in (0, 1):                              # each strake its own board, bent to her: seen from both sides
                off = lambda e: (.026-.016*e if not inn else -.004-.002*e)
                f_ = lambda u, e: put(at_(math.sin((2*u-1)*math.pi/2), q0+(q1-q0)*e, k, off(e)))
                w_ = lambda u, e: (put(at_(math.sin((2*u-1)*math.pi/2), (q0+q1)/2, k, .2))-put(at_(math.sin((2*u-1)*math.pi/2), (q0+q1)/2, k)))*(-1 if inn else 1)
                cover.skin(m, f_, stock, f"board{i % 4}", w_, wide=L/14, high=.12, col=tone*(.62 if inn else 1.), along="u", seed=seed+i*3+k)
            e_ = np.array([[put(at_(t, q0, k, d)) for t in T] for d in (.026, .008)])      # the lap's own edge
            w = np.cross(e_[0, 8]-e_[0, 7], e_[1, 7]-e_[0, 7]) @ (put([0, 0, -1.])-put([0, 0, 0]))
            m.grid(stock.mat, e_, np.stack(np.broadcast_arrays((T*L/2/stock.metres)[None], np.asarray(stock.v("beam0", np.array([.1, .2])))[:, None]), -1), .42*np.ones(e_.shape), True, back=bool(w < 0))
        limb(m, put([at_(t, 1., k, .006) for t in T]), .026, stock, "beam1", 6, 1.05*col, tip=False)
    for e in (-1, 1):                                       # stem and stern, that stand over the rail and turn in
        P = [[e*L/2*x, 0, z] for x, z in ((.62, keel(.62)-.01), (.86, keel(.86)), (.97, D*.75), (1.05, D*1.35), (1.075, D*1.85), (1.03, D*2.05))]
        limb(m, put(P), [.030, .034, .036, .034, .030, .018], stock, "beam0", 7, .85*col)
    for t in np.linspace(-.66, .66, 8):
        limb(m, put([at_(t, q, k, -.022) for k, Q in ((-1, (1., .8, .55, .3, .06)), (1, (.06, .3, .55, .8, 1.))) for q in Q]), .017, stock, "beam1", 5, .78*col, tip=False)
    for t in (-.42, .05, .46):
        a, b = put(at_(t, .86, -1, -.01)), put(at_(t, .86, 1, -.01))
        craft.member(m, a, b, .17, .030, stock, f"board{int(abs(t)*9) % 4}", up=Rz @ [0, 0, 1.], col=.95*col, seed=seed+int(t*50) % 90)
