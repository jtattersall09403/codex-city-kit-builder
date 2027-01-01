"""What grows on timber and stone between high and low water, painted to be cut out: a damp film, moss in short hanging blades, shells crusted in clusters, weed, and what floats against the foot.

    colour, height, shine, metres, alpha = tide.tide()                 # at 2048; LOOKS: cutout=True, two=True, gloss=45, spec=.35
    T = tide.stock('CbTide')                                           # for tideline.pile(m, at, r, .45, crust=T, leaf=FIBRE)

2 m round, four strips of half a metre: `band0` to `band2` stand with their foot at the water and go to nothing at their top, grain by grain, so that no edge is ever seen on the wood; `float` lies on the
water, its first edge against the pile. Moss drawn as a green relief with an outline reads as a sleeve pulled over the post, however good its middle is."""
import math

import numpy as np

from .field import blur, develop, ease, mix, noise
from .masonry import lin as _lin

lin = lambda *c: _lin(np.array(c, float))
METRES = 2.
ROWS = dict(band0=(.752, .998), band1=(.502, .748), band2=(.252, .498), float=(.002, .248))          # v upward: each band's low edge is the water, the float's high edge is the wood


def stock(mat):
    from lite import craft
    return craft.Stock(mat, ROWS, METRES, 'soil')


def _put(Z, C, K, S, x, y, half, high, paint):
    """One thing into the heap: what stands higher hides what is under it. high(u, v): its height and where it is; paint(u, v, h): its colour. Wraps along x."""
    H, W = Z.shape
    a, b = half
    ys = np.arange(max(0, int(y-b)), min(H, int(y+b)+2))
    xs = np.arange(int(x-a), int(x+a)+2)
    if not len(ys):
        return
    U, V = np.meshgrid(xs-x, ys-y)
    h, on = high(U, V)
    w = np.ix_(ys, xs % W)
    on &= h > Z[w]
    if on.any():
        q, c, k, s = Z[w], C[w], K[w], S[w]
        q[on], c[on], k[on], s[on] = h[on], paint(U, V, h)[on], 1, s[on]*0
        Z[w], C[w], K[w], S[w] = q, c, k, s


def _blade(g, l, w, lean, tone, tip, z):
    """A blade of moss or weed that hangs: round across, pale at its end."""
    def high(U, V):
        t = V/l
        d = (U-lean*l*t**2)/np.maximum(w*(1-.75*t), .5)
        return z+.9*np.sqrt(np.clip(1-d**2, 0, 1))+.5*t, (np.abs(d) < 1) & (t >= 0) & (t <= 1)

    def paint(U, V, h):
        t = np.clip(V/l, 0, 1)[..., None]
        return (tone*(1-t)+tip*t)*(.50+.55*np.clip(h-z, 0, 1))[..., None]
    return high, paint


def _shell(g, r, tone, z):
    """A barnacle: a ribbed cone, its mouth dark, no two of one outline."""
    p, n, k, ex = g.uniform(0, 6.3, 3), g.integers(5, 9), g.uniform(.9, 1.5), g.uniform(.34, .52)
    ox, oy = g.normal(0, .12, 2)

    def high(U, V):
        a, d = np.arctan2(V*k, U), np.hypot(U, V*k)/r
        d = d*(1+.10*np.sin(2*a+p[0])+.07*np.sin(3*a+p[1]))
        m = np.hypot(U/r-ox, V*k/r-oy)/ex
        up = np.clip((1-d)/(1-ex), 0, 1)**.7*(1+.10*np.sin(n*a+p[2]))
        return z+r*.62*np.where(m < 1, up-.75*(1-m**2), up), d < 1

    def paint(U, V, h):
        a, d = np.arctan2(V*k, U), np.hypot(U, V*k)/r
        m = np.hypot(U/r-ox, V*k/r-oy)/ex
        rib = .80+.20*np.sin(n*a+p[2])
        c = tone*(rib*(.50+.62*ease(1-d, 0, .6)))[..., None]
        return np.where((m < .82)[..., None], lin(28, 25, 20), c)
    return high, paint


def _leaf(g, l, w, yaw, tone, z):
    c, s = math.cos(yaw), math.sin(yaw)
    bend = g.uniform(-.25, .25)

    def high(U, V):
        x, y = (U*c+V*s)/l, (-U*s+V*c)/w
        y = y-bend*(1-x**2)*l/w*.5
        e = np.clip(1-x**2, 0, 1)**.85
        return z+.6*(1-np.abs(y))+.3, (np.abs(x) < 1) & (np.abs(y) < e)

    def paint(U, V, h):
        x, y = (U*c+V*s)/l, (-U*s+V*c)/w
        y = y-bend*(1-x**2)*l/w*.5
        return tone*(np.where(np.abs(y) < .10, 1.35, .82+.22*(y > 0))*(.85+.2*np.sin(x*9+y*5)))[..., None]
    return high, paint


def tide(N=2048, seed=61, moss=((44, 50, 20), (78, 84, 30), (118, 120, 50)), old=(104, 92, 44), film=(50, 47, 33), shell=(188, 182, 162), weed=(46, 50, 22), high=(.62, .50, .74), shells=(1., .55, 1.4)):
    """moss: dark, middle and young. high: how far up each band the growth comes, a share of it. shells: how crusted each is."""
    q = N//4
    s = (q, N)
    px = N/2048.
    col, hh, al, sh = [], [], [], []
    for b in range(3):
        g = np.random.default_rng([seed, b])
        t = 1-(np.arange(q)+.5)[:, None]/q          # 0 at the water
        f = lambda i, lo, hi, be=1.2, st=1.: noise(seed*7+b*11+i, lo, hi, be, stretch=st, shape=s)
        wide, mid, run, grit = f(0, 2, 7), f(1, 6, 40), f(2, 20, 300, .9, 6.), f(3, 120, 700, .4)
        D = 1.15-1.15*t/high[b]+.20*wide+.12*mid+.10*run          # how thick it grows
        Z, K, S = np.full(s, -1., 'f4'), np.zeros(s, 'f4'), np.ones(s, 'f4')
        C = np.zeros((*s, 3), 'f4')
        on = D+.30*run+.16*grit > .22          # the film: a stain drawn down the grain, that breaks up into specks
        Z[on] = (.35*np.clip(D, 0, 1)+.10*run+.06*grit)[on]
        C[on] = (mix(np.broadcast_to(lin(*film), (*s, 3)), lin(*moss[0]), ease(D+.2*mid, .1, .7))*(1+.16*run+.10*grit)[..., None])[on]
        K[on] = 1
        M = [np.array(lin(*c)) for c in moss]
        thick = blur(np.clip(D, 0, 1).astype('f4'), 3*px)
        clump = np.clip(.5+.45*mid+.25*f(5, 18, 90), 0, 1)
        n = 15000
        X, Y = g.random(n)*N, q*(1-g.random(n)**1.25*min(1, high[b]*1.35))
        order = np.argsort(-Y+g.normal(0, 30*px, n))          # those above hang over those below
        for i in order[::-1]:
            x, y = X[i], min(Y[i], q-1)
            d, c = thick[int(y), int(x) % N], clump[int(y), int(x) % N]
            if g.random() > d*1.5*(.25+c):
                continue
            k = np.clip(.30+.55*c+g.normal(0, .22), 0, 1)
            tone = M[0]+(M[1]-M[0])*k/.6 if k < .6 else M[1]+(M[2]-M[1])*(k-.6)/.4
            if g.random() < .07:
                tone = lin(*old)
            high_, paint = _blade(g, g.uniform(9, 26)*px, g.uniform(1.2, 2.6)*px, g.normal(0, .35), tone*.62, tone*1.25, .4+1.6*c*d+g.uniform(0, .5))
            _put(Z, C, K, S, x, y, (14*px, 30*px), high_, paint)
        for i in range(26):          # weed: long limp straps
            x, y = g.random()*N, q*(1-g.uniform(.10, .46)*high[b]/.6)
            for j in range(g.integers(3, 8)):
                tone = np.array(lin(*weed))*g.uniform(.7, 1.7)
                l = g.uniform(40, 130)*px
                high_, paint = _blade(g, l, g.uniform(2.2, 4.5)*px, g.normal(0, .16), tone, tone*1.5, 2.0+g.uniform(0, .6))
                _put(Z, C, K, S, x+g.normal(0, 7*px), y+g.uniform(-8, 8)*px, (30*px, l+2), high_, paint)
        beds = [(g.random()*N, q*(1-high[b]*g.uniform(.02, .78)), g.uniform(14, 46)*px) for _ in range(round(26*shells[b]))]
        for i in range(round(1500*shells[b])):
            if g.random() < .88:
                bx, by, w = beds[g.integers(len(beds))]
                x, y = bx+g.normal(0, w*1.3), by+g.normal(0, w*.9)
                near = math.exp(-((x-bx)**2+(y-by)**2)/(2*w*w))
            else:
                x, y, near = g.random()*N, q*(1-g.random()*high[b]), .1
            if not 0 <= y < q-2*px or D[int(y), int(x) % N] < .05:
                continue
            r = (g.uniform(2.4, 5.)+g.random()**2*9*near)*px
            tone = np.array(lin(*shell))*g.uniform(.45, 1.10)*np.array([1., g.uniform(.94, 1.), g.uniform(.82, .98)])
            if g.random() < .30:
                tone = tone+(M[1]-tone)*g.uniform(.25, .6)          # grown over
            high_, paint = _shell(g, r, tone, 1.3+near*1.2)
            _put(Z, C, K, S, x, y, (r*1.3, r*1.3), high_, paint)
        wet = 1-.48*ease(.30-t, 0, .26)          # the last hand above the water never dries
        deep = blur(Z*K, 9*px)
        ao = np.clip(.80+.30*(Z-deep), .34, 1.25)
        col.append(C*(wet*ao)[..., None]*(1+.10*mid)[..., None])
        hh.append(np.where(K > 0, Z, 0)*.0022)
        sh.append(.20+.42*ease(.34-t, 0, .3))
        al.append(K)
    g = np.random.default_rng([seed, 9])          # what floats: thick against the wood (the strip's first edge), in rafts and threads, then single leaves
    t = (np.arange(q)+.5)[:, None]/q
    f = lambda i, lo, hi, be=1.2, st=1.: noise(seed*7+91+i, lo, hi, be, stretch=st, shape=s)
    wide, mid, grit = f(0, 5, 20, 1.2, 4.), f(1, 16, 90, 1.2, 4.), f(2, 120, 700, .5, 4.)          # as broad as long, or it lies in rings about the pile
    D = .95-3.9*t+.50*wide*(1-t)+.26*mid*(1-t)          # gone before the strip ends
    Z, K, S, C = np.full(s, -1., 'f4'), np.zeros(s, 'f4'), np.ones(s, 'f4'), np.zeros((*s, 3), 'f4')
    on = D+.55*grit > .45
    Z[on], K[on] = (.1*grit)[on], 1
    C[on] = (mix(np.broadcast_to(lin(52, 54, 28), (*s, 3)), lin(112, 108, 72), ease(.4*mid+.5*grit, .1, 1.1))*.9)[on]          # scum: specks that hold together where they are many
    for i in range(5200):
        x, y = g.random()*N, q*g.random()**1.7
        d = D[min(int(y), q-1), int(x) % N]
        if y > q-14*px or g.random() > np.clip(.10+.9*d, .03*(1-t[min(int(y), q-1), 0])**2, 1):
            continue
        if g.random() < .84:          # duckweed
            r = g.uniform(1.8, 4.2)*px
            tone = np.array(lin(*[(92, 122, 34), (126, 142, 48), (70, 96, 30), (150, 138, 60)][g.integers(4)]))*g.uniform(.7, 1.1)
            high_, paint = _leaf(g, r*1.2, r, g.uniform(0, 6.3), tone, .8+g.random()*.3)
        else:
            l = (6+15*g.random()**2)*px
            tone = np.array(lin(*[(112, 84, 42), (76, 52, 30), (136, 116, 54), (84, 92, 38), (54, 40, 26)][g.integers(5)]))*g.uniform(.7, 1.15)
            high_, paint = _leaf(g, l, l*g.uniform(.18, .42), g.uniform(0, 6.3), tone, 1.1+g.random()*.6)
            r = l
        _put(Z, C, K, S, x, y, (r*1.3+1, r*1.3+1), high_, paint)
    col.append(C*(.85+.25*np.clip(Z-blur(Z*K, 6*px), -1, 1))[..., None])
    hh.append(np.where(K > 0, Z, 0)*.0016)
    sh.append(np.full(s, .34))
    al.append(K)
    c, h, k = np.concatenate(col), np.concatenate(hh), np.concatenate([np.broadcast_to(a, s) for a in sh])
    c, h, k = develop(np.clip(c, 0, 1).astype('f4'), h.astype('f4'), np.clip(k, .05, .7).astype('f4'), METRES, 'wood', .6)
    return c, h, k, METRES, np.concatenate(al).astype('f4')
