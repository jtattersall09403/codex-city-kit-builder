"""A skin with its hair on, over anything: a bed, a floor, a bench, a frame, a wall. Tufts lie over one another like shingles, from the sheet of sheets/fur.py.

    S = fur.stock('CbFur')
    pelt.pelt(m, lambda x, y: (x, y, .02), S, (1.5, 1.1), col=(.62, .42, .28), pale=(.95, .85, .70))          # x runs along its back, from its tail (-) to its neck (+)

The hair lies from the neck to the tail and down both flanks, darker along the back. Hair drawn blade by blade cost 26,000 triangles for a skin and read as felt: this is 3,000 to 5,000."""
import math

import numpy as np

TAU = 2*math.pi
unit = lambda v: np.asarray(v, float)/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def outline(A, seed=0, legs=.34):
    """How far the edge of a skin is from its middle at each angle, in parts of its size: a neck, four legs, a tail, and the nicks of the knife."""
    g = np.random.default_rng([abs(int(seed)), 83]); A = np.asarray(A, float); b = lambda c, w, h, p=2: h*np.exp(-np.abs(np.angle(np.exp(1j*(A-c)))/w)**p)
    R = .5+sum(b(c+g.normal(0, .06), .19, legs*.5*g.uniform(.8, 1.2), 3) for c in (.72, -.72, 2.42, -2.42))+b(0, .26, .13, 4)+b(math.pi, .09, .16)-b(1.57, .5, .04)-b(-1.57, .5, .04)
    return R*(1+.03*np.sin(9*A+seed)+.02*np.sin(17*A+2*seed))


def pelt(m, face, S, size=(1.5, 1.1), col=(.62, .42, .28), pale=(.95, .85, .70), seed=0, out=(0, 0, 1), long=.085, gap=.040, lift=.011, legs=.34, drape=True):
    """face(x, y): a point for each place on the skin, in metres from its middle. size: along its back, across it. col: its back; pale: its flanks. long: a tuft's length; gap: from one row to the next."""
    from .strand import rise
    g = np.random.default_rng([abs(int(seed)), 87]); col, pale, out = (np.asarray(q, float) for q in (col, pale, out)); n = 64
    A = np.linspace(0, TAU, n+1); R = outline(A, seed, legs); R[-1] = R[0]; T = np.array([.0, .22, .44, .64, .82, 1.]); f = lambda x, y: np.asarray(face(float(x), float(y)), float)
    W = np.stack([R[None]*T[:, None]*np.cos(A)*size[0], R[None]*T[:, None]*np.sin(A)*size[1]], -1); P = np.array([[f(*q) for q in r] for r in W])
    def normal(x, y, e=.02): q = np.cross(f(x+e, y)-f(x-e, y), f(x, y+e)-f(x, y-e)); q = unit(q+1e-12); return q if q @ out > -1e-6 else -q
    N = np.array([[normal(*q) for q in r] for r in W]); P = P+N*.006; v0, v1 = rise(S, 'pile'); tri = lambda t: np.abs((t % 2)-1); UV = np.stack([W[..., 1]/S.metres, v0+(v1-v0)*tri(W[..., 0]/.25+.3)], -1)
    def tone(x, y):          # dark down the back, paler to the flanks and the legs, in patches
        k = np.exp(-(np.abs(y)/(.20*size[1]))**2); q = .5+.5*math.sin(x*7+seed)*math.sin(y*9+2*seed); d = np.clip(.75*k+.45*(1-min(1, 1.7*abs(y)/size[1]))+.45*(q-.5), 0, 1); return col*d+pale*(1-d)
    C = np.array([[tone(*q) for q in r] for r in W])*np.array([.9, .9, .88, .82, .7, .5])[:, None, None]
    fl = bool(np.cross(P[2, 1]-P[2, 0], P[3, 0]-P[2, 0]) @ N[2, 0] < 0); m.grid(S.mat, P, UV, C, True, back=fl); m.grid(S.mat, P-N*.010, UV, C*.5, True, back=not fl)
    a, b = rise(S, 'tuft'); L, H = size[0]*.5*(1+legs+.35), size[1]*.5*(1+legs); K = []
    for x in np.arange(-L, L, gap):
        for y in np.arange(-H, H, gap*1.25): K.append((x+g.uniform(-.5, .5)*gap, y+g.uniform(-.6, .6)*gap))
    for x, y in sorted(K):          # the tail's first: each row nearer the neck lies over the one behind it
        t = math.atan2(y/size[1], x/size[0]); r = math.hypot(x/size[0], y/size[1])/float(outline(t, seed, legs))
        if r > 1.: continue
        w = np.array([-1.+.5*max(0, x/size[0]), 1.9*y/size[1]])+g.normal(0, .30, 2); w = unit(w+(.9*max(0, r-.72)/.28)*np.array([math.cos(t), math.sin(t)])); l = long*g.uniform(.8, 1.25)*(1-.25*(r > .85)); o = normal(x, y); p = f(x, y); q1, q2 = f(x+w[0]*l*.55, y+w[1]*l*.55), f(x+w[0]*l, y+w[1]*l)
        if not drape or r > .9: d = unit(f(x+w[0]*.03, y+w[1]*.03)-p); q1, q2 = p+d*l*.55, p+d*l-np.array([0, 0, .10 if drape else .0])*l
        s = unit(np.cross(o, q2-p))*l*g.uniform(.46, .66); k = int(g.integers(5)); u0, u1 = (k+.06)/5, (k+.94)/5; c = tone(x, y)*g.uniform(.74, 1.18)*(1+g.normal(0, .02, 3)); X = np.array([[p-s*.85+o*.002, p+s*.85+o*.002], [q1-s+o*lift*1.1, q1+s+o*lift*1.1], [q2-s*.92+o*lift*.55, q2+s*.92+o*lift*.55]])
        U = np.array([[(u, a+(b-a)*v) for u in (u0, u1)] for v in (.05, .52, .97)]); Cc = np.broadcast_to(c, (3, 2, 3))*np.array([.90, 1., 1.03])[:, None, None]
        i = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4]]); Y, V, Q = X.reshape(-1, 3), U.reshape(-1, 2), Cc.reshape(-1, 3)
        if np.cross(Y[1]-Y[0], Y[3]-Y[0]) @ o < 0: i = i[:, ::-1]
        nn = unit(o+.30*(q2-p)/l+g.normal(0, .18, 3)); m.tris(S.mat, Y[i], V[i], Q[i].clip(0, 1.2), np.broadcast_to(nn, (4, 3, 3)))
    return m
