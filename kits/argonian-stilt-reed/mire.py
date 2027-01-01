"""Ground that people and beasts have trodden to mud: footprints with their rims, ruts, puddles that lie level and shine, stones sunk in it, roots that cross it. Sheet SrMire: rows mud and wet.

    tile(height, x0, y0, x1, y1, trails, seed, whole)          # a piece of it in place: several with the same `whole` and seed meet without a seam
    litter(height, spots, seed)                                 # what lies in it: stones, sticks, roots, leaves"""
import math

import numpy as np

import stock
import weave
from stock import DARK, REED, V, WOOD, Mesh, Z, chance, craft, works
from sheets import field, soil
from sheets.field import ease, mix

METRES = 4.
ROWS = dict(mud=(.002, .748), wet=(.752, .998))


def paint(n=2048):
    c, h, s, m, _ = soil.trodden(base=(74, 60, 46), dark=(40, 32, 25), pale=(96, 80, 60), seed=53)
    c, h, s = np.array(c), np.array(h), np.array(s)
    k = c.shape[0]
    i = int(.75*k)
    f = lambda q, *a, **o: field.noise(5300+q, *a, shape=(k, k), **o)
    if c.dtype == np.uint8:          # developed already: wet it as it stands
        wet = ease(f(1, 2, 12, 1.2), -.4, 1.1)[..., None]
        c = (c*(1-.42*wet*np.array([.9, 1., 1.05]))).clip(0, 255).astype(np.uint8)
    film = f(2, 2, 40, 1.3)
    z = np.zeros((k, k), 'f4')+.0006*f(3, 4, 60, 1.)
    w = np.broadcast_to(np.array([.016, .0155, .013], 'f4'), (k, k, 3))*(1+.35*film)[..., None]
    w = mix(w, np.array([.060, .052, .036], 'f4'), .7*ease(f(4, 30, 260, .8)+.6*film, 1.1, 2.2))          # scum and chaff on it
    c2, h2, s2, *_ = field.develop(w.clip(0, 1).astype('f4'), z.astype('f4'), np.full((k, k), .85, 'f4'), METRES, 'plaster', .3)
    c[i:], h[i:], s[i:] = c2[i:], h2[i:], s2[i:]
    return c, h, s, METRES, None


stock.PAINT["SrMire"] = (paint, METRES)
stock.SIZE["SrMire"] = 2048
stock.LOOKS["SrMire"] = dict(gloss=70, spec=.55, solid="dirt")
stock.mesh.TILE["SrMire"] = METRES
MUD = craft.Stock("SrMire", ROWS, METRES, "dirt")
FIELD = craft.Stock("SrWhite", dict(all=(.008, .118)), 4., "stone")


def silt(n=2048):
    """What a river leaves and feet close: fine, nearly even, a stone here and there, hair roots. It has no pattern to repeat; its tone is the plain ground's own, and the mesh darkens it where it is wet."""
    c, h, s, m, _ = soil.dug((116, 98, 75), (96, 79, 59), (126, 108, 84), seed=61, stones=420, threads=150, cracks=.25, packed=.9)
    c, h, s = np.array(c), np.array(h), np.array(s)
    k = h.shape[0]
    f = lambda q, *a, **o: field.noise(6100+q, *a, shape=(k, k), **o)
    tone = (1+.05*f(1, 2, 12, 1.2)+.04*f(2, 40, 400, .8))[..., None]
    c = (c*tone).clip(0, 255 if c.dtype == np.uint8 else 1).astype(c.dtype)
    return c, h*.6, s*.6, METRES, None


stock.PAINT["SrSilt"] = (silt, METRES)
stock.SIZE["SrSilt"] = 2048
stock.LOOKS["SrSilt"] = dict(gloss=30, spec=.16, solid="dirt")
stock.mesh.TILE["SrSilt"] = METRES


def bank(height, x0, y0, x1, y1, trails=(), seed=0, whole=None, cell=.15, water=0.):
    """One piece of a boat landing in the world's own x and y: silt in low swells with the feet that crossed it, dark by the water and in its hollows, pale where it has dried, going over into the plain ground in
    tongues. Its sheet is laid bent and turned, so it does not repeat. Pieces with the same `whole` and seed meet without a seam. Under 6,000 triangles for 5 by 5 m."""
    m = Mesh()
    wx0, wy0, wx1, wy1 = whole or (x0, y0, x1, y1)
    f = _form((wx0-9, wy0-9, wx1+9, wy1+9), trails, seed)
    N = field.noise(4300+seed, 1, 40, 1.25, shape=(256, 256))

    def soft(x, y, k, o=0):
        a, b = (np.asarray(x)*k+o) % 256, (np.asarray(y)*k+2*o) % 256
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        u, v = a-i, b-j
        q = lambda p, r: N[p % 256, r % 256]
        return (q(i, j)*(1-u)+q(i+1, j)*u)*(1-v)+(q(i, j+1)*(1-u)+q(i+1, j+1)*u)*v
    X, Y = (np.linspace(a, b, max(3, round((b-a)/cell))+1) for a, b in ((x0, x1), (y0, y1)))
    G = np.meshgrid(X, Y, indexing="ij")

    def rise(x, y):
        z, deep, press = f(x, y)
        out = np.minimum.reduce([x-wx0, wx1-x, y-wy0, wy1-y])+.75*soft(x, y, 6)+.25*soft(x, y, 19, 7)
        e = np.clip(out/1.5, 0, 1)
        e = e*e*(3-2*e)
        return (z*.55+.030)*e-.075*(1-e), press, e, deep
    z, press, e, deep = rise(*G)
    base = np.array([[height(x, y) for y in Y] for x in X])
    d = .06
    nx, ny = (rise(G[0]+d, G[1])[0]-rise(G[0]-d, G[1])[0])/(2*d), (rise(G[0], G[1]+d)[0]-rise(G[0], G[1]-d)[0])/(2*d)
    bx, by = np.gradient(base, X, Y)
    nrm = np.stack([-nx-bx, -ny-by, np.ones_like(nx)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1)[..., None]
    P = np.stack([G[0], G[1], base+z], -1)
    wet = np.clip(1-(P[..., 2]-water-.02)/(.42+.16*soft(G[0], G[1], 8, 3)), 0, 1)
    damp = np.clip(.50+.55*soft(G[0], G[1], 10, 11)+.25*soft(G[0], G[1], 31, 5)-6*(z-.03), 0, 1)*e
    k = np.clip((1-.62*wet)*(1-.42*damp)*(1-.30*press)*(1+.06*soft(G[0], G[1], 60, 2)), .24, 1.1)
    c = k[..., None]*(1-(1-k[..., None])*np.array([0., .04, .10]))
    bx_, by_ = G[0]+.7*soft(G[0], G[1], 1.3, 21), G[1]+.7*soft(G[0], G[1], 1.3, 33)
    uv = np.stack([bx_*.83-by_*.56, bx_*.56+by_*.83], -1)/METRES
    I, J = (q.ravel() for q in np.meshgrid(np.arange(len(X)-1), np.arange(len(Y)-1), indexing="ij"))
    T = np.concatenate([np.stack([np.stack([I+a, J+b], -1) for a, b in q], 1) for q in (((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1)))])
    a, b = T[..., 0], T[..., 1]
    keep = z[a, b].max(1) > -.03
    a, b = a[keep], b[keep]
    m.tris("SrSilt", P[a, b], uv[a, b], c[a, b], nrm[a, b])
    return m


def _form(whole, trails, seed):
    """(x, y) arrays to (height over the plain ground, how deep under water)."""
    g = np.random.default_rng([41, abs(int(seed))])
    N = field.noise(4100+seed, 2, 50, 1.15, shape=(256, 256))
    M = field.noise(4200+seed, 2, 9, 1.0, shape=(256, 256))
    x0, y0, x1, y1 = whole

    def pick(F, x, y, k):
        a, b = (np.asarray(x)*k) % 256, (np.asarray(y)*k) % 256
        i, j = a.astype(int), b.astype(int)
        u, v = a-i, b-j
        q = lambda p, r: F[p % 256, r % 256]
        return (q(i, j)*(1-u)+q(i+1, j)*u)*(1-v)+(q(i, j+1)*(1-u)+q(i+1, j+1)*u)*v
    feet = []
    for path in trails:          # left and right, a pace of .62 m, slips and doubled steps
        P = np.asarray(path, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        t, side = .2, 1
        while t < d[-1]:
            p = np.array([np.interp(t, d, P[:, k]) for k in (0, 1)])
            q = np.array([np.interp(min(t+.2, d[-1]), d, P[:, k]) for k in (0, 1)])
            w = q-p if np.hypot(*(q-p)) > .01 else np.array([1., 0])
            a = math.atan2(w[1], w[0])+g.normal(0, .18)
            n = np.array([-math.sin(a), math.cos(a)])
            feet.append((*(p+n*side*g.uniform(.09, .17)), a, g.uniform(.95, 1.2)))
            t, side = t+g.uniform(.50, .72), -side

    def at(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = .020*pick(N, x, y, 22)+.045*pick(M, x, y, 9)
        press = np.zeros_like(z)
        rim = np.zeros_like(z)
        for fx, fy, a, k in feet:
            near = (np.abs(x-fx) < .40) & (np.abs(y-fy) < .40)
            if not near.any():
                continue
            u = ((x-fx)*math.cos(a)+(y-fy)*math.sin(a))/k
            v = (-(x-fx)*math.sin(a)+(y-fy)*math.cos(a))/k
            r = np.hypot(u/.165, v/(.062+.022*np.clip(u/.16, -1, 1)))
            press = np.maximum(press, np.where(near, np.exp(-r**4), 0))
            rim = np.maximum(rim, np.where(near, np.exp(-((r-1.35)/.28)**2), 0))
        z = z-.052*press+.016*rim*(1-press)
        level = -.040
        out = np.minimum.reduce([(x-x0), (x1-x), (y-y0), (y1-y)])+.45*pick(M, x+40, y-13, 11)
        edge = np.clip(out/.9, 0, 1)
        edge = edge*edge*(3-2*edge)
        deep = np.where(edge > .7, level-z, -.1)
        z = np.where(deep > 0, level+0*z, z)
        return z*edge+.055*edge-.07*(1-edge), deep, press
    return at


def tile(height, x0, y0, x1, y1, trails=(), seed=0, whole=None, cell=.115):
    """One piece, in the world's own x and y; height(x, y) is the ground it lies on. Under 6,000 triangles for 5 by 4 m."""
    m = Mesh()
    f = _form(whole or (x0, y0, x1, y1), trails, seed)
    X, Y = (np.linspace(a, b, max(3, round((b-a)/cell))+1) for a, b in ((x0, x1), (y0, y1)))
    G = np.meshgrid(X, Y, indexing="ij")
    base = np.array([[height(x, y) for y in Y] for x in X])
    z, deep, press = f(*G)
    e = .05
    nx, ny = (f(G[0]+e, G[1])[0]-f(G[0]-e, G[1])[0])/(2*e), (f(G[0], G[1]+e)[0]-f(G[0], G[1]-e)[0])/(2*e)
    N = np.stack([-nx, -ny, np.ones_like(nx)], -1)
    N /= np.linalg.norm(N, axis=-1)[..., None]
    P = np.stack([G[0], G[1], base+z], -1)
    under = deep > 0
    c = np.clip(.80+5.0*(z-.03)-.45*press, .22, 1.1)*np.where(under, 1., np.clip(1-.55*np.exp(-np.maximum(-deep, 0)/.016), .3, 1))
    c = c[..., None]*np.array([1., .95, .88])
    tall = (ROWS["mud"][1]-ROWS["mud"][0])*METRES
    fold = lambda y: 1-np.abs((y/tall) % 2-1)
    I, J = np.meshgrid(np.arange(len(X)-1), np.arange(len(Y)-1), indexing="ij")
    I, J = I.ravel(), J.ravel()
    T = np.concatenate([np.stack([np.stack([I, J], -1), np.stack([I+1, J], -1), np.stack([I+1, J+1], -1)], 1), np.stack([np.stack([I, J], -1), np.stack([I+1, J+1], -1), np.stack([I, J+1], -1)], 1)])
    low = P[T[..., 0], T[..., 1], 2].max(1) > base[T[..., 0], T[..., 1]].min(1)-.06          # nothing is laid where it is under the ground
    T = T[low]
    wet = under[T[..., 0], T[..., 1]].all(1)
    for on, row in ((~wet, "mud"), (wet, "wet")):
        t = T[on]
        if not len(t):
            continue
        a, b = t[..., 0], t[..., 1]
        q = P[a, b]
        if row == "mud":
            y = q[..., 1]
            k = np.floor(y.mean(1)/tall)[:, None]          # the row turns back on a line of its own, triangle by triangle
            r = y/tall-k
            r = np.where(k % 2 == 1, 1-r, r)
            uv = np.stack([q[..., 0]/METRES, np.asarray(MUD.v("mud", np.clip(.01+.98*r, .002, .998)))], -1)
            m.tris(MUD.mat, q, uv, np.clip(c[a, b], 0, 1), N[a, b])
        else:
            v = np.clip(.5+.45*np.sin(q[..., 1]*.9), .03, .97)
            uv = np.stack([q[..., 0]/METRES, np.asarray(MUD.v("wet", v))], -1)
            m.tris(MUD.mat, q, uv, np.ones(q.shape)*.9, np.broadcast_to(Z, q.shape).copy())
    return m


def litter(height, x0, y0, x1, y1, seed=0, stones=46, sticks=26, roots=3):
    """What lies in it, in the world's own x and y: stones sunk to their shoulders, mossed above; sticks; roots that come up and go down again."""
    m = Mesh()
    R = chance(("litter", seed))
    at = lambda: (lambda x, y: V(x, y, height(x, y)))(R.uniform(x0, x1), R.uniform(y0, y1))
    for i in range(stones):
        p, r = at(), R.choice((.04, .05, .06, .08, .11, .17))*R.uniform(.8, 1.2)
        weave.rock(m, p+Z*r*.25, (r, r*R.uniform(.7, 1.), r*.62), FIELD, "all", np.array(R.choice([(.30, .27, .22), (.22, .22, .15), (.26, .24, .21)]))*R.uniform(.7, 1.2), i+seed*99, cut=2, n=4 if r > .07 else 3)
    for i in range(sticks):
        p, a, L = at()+Z*.05, R.uniform(0, 6.3), R.uniform(.12, .55)
        e = V(math.cos(a), math.sin(a), R.uniform(-.06, .06))*L/2
        works.pole(m, p-e, p+e, R.uniform(.004, .011), DARK if i % 3 else WOOD, sides=5, seed=i, col=R.uniform(.6, 1.), caps=(False, False), taper=.5)
    for i in range(roots):
        p, a = at(), R.uniform(0, 6.3)
        P = []
        for k in range(9):
            P.append(V(p[0], p[1], height(p[0], p[1])+.05*math.sin(k*1.1+i)+.02))
            a += R.uniform(-.5, .5)
            p = p+V(math.cos(a), math.sin(a), 0)*R.uniform(.20, .34)
        P[0][2] -= .12
        P[-1][2] -= .12
        craft.rope(m, P, R.uniform(.022, .038), DARK, "beam0", sides=7, tail=False, col=np.array([1., .95, .80]))
    for i in range(34):          # leaves
        p, a, L = at()+Z*.055, R.uniform(0, 6.3), R.uniform(.03, .075)
        u, w = V(math.cos(a), math.sin(a), R.uniform(-.2, .3))*L, V(-math.sin(a), math.cos(a), R.uniform(-.3, .3))*L*.34
        v = float(REED.v("bark", R.uniform(.2, .8)))
        m.quad(REED.mat, p-u, p-w, p+u, p+w, [(.1, v), (.11, v), (.12, v), (.11, v+.002)], np.array(R.choice([(.55, .36, .18), (.42, .30, .17), (.50, .46, .22)])), [Z]*4)
    return m
