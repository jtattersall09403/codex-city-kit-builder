"""What fire, smoke and weather leave of a surface: timber the fire has been at, the last rags of paint on a plank, cane stitched into a blind and smoked brown.

    c, h, s, metres = weathered.burned()            # on the rows of wood.timber: craft.Stock(name, wood.rows(), wood.METRES)
    c, h, s, metres = weathered.blind()             # a metre of cane, lying along u, its twine up v
    c, h, s, metres, alpha = weathered.flaked()     # a cutout, four strips of it a strake wide
Colours are linear, heights in metres, as every painter's here."""
import math

import numpy as np
from scipy import ndimage as ndi

from sheets import field, masonry, wood


def flaked(n=1024, seed=9, rim=.62):
    """Two metres of ship's paint, mostly gone: ragged rags of it along the grain in four strips, each a strake wide, the wood bare between."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    S = (n, n)
    big = field.noise(seed, 1, 6, 1.1, 2.6, shape=S)
    torn = field.noise(seed+1, 4, 46, 1.15, .22, shape=S)          # a hand long, a finger high
    grain = field.noise(seed+2, 6, 240, .9, .05, shape=S)          # the grain it parted along
    fine = field.noise(seed+4, 20, 200, .9, .30, shape=S)
    strip = 1-np.abs((y*4) % 1*2-1)          # thin at a plank's edges, where it is rubbed
    d = .80*big+.62*torn+.26*grain+.07*fine+1.7*np.clip(strip, 0, .5)-1.02
    a = field.ease(d, -.05, .09)
    thick = field.ease(d, .0, .75)          # it thins towards its edge, and the wood shows through it
    c = np.array(masonry.lin((70, 96, 94)), "f4")*(1+.12*big+.12*torn+.10*grain)[..., None]
    c = field.mix(c, np.broadcast_to(np.array(masonry.lin((92, 76, 60)), "f4"), c.shape), rim*(1-thick)**(1/(1+2*(rim-.62))))
    c = field.mix(c, np.broadcast_to(np.array(masonry.lin((96, 116, 108)), "f4"), c.shape), .40*thick*field.ease(torn, .5, 1.8))
    return c.clip(0, 1).astype("f4"), (a*.0008*(.4+.6*thick)+.0002*grain).astype("f4"), np.full(S, .10, "f4"), 2., a.astype("f4")


def burned(n=2048, seed=61, burnt=.5, deep=.5, ash=.12):
    """Timber the fire has been at, in its three states on one sheet: wood smoked brown, wood seared dark with its grain standing, and coal. It splits along the grain first, long and tapering to nothing
    at both ends; only inside the deepest burnt patches is the coal cracked across, short, between one split and the next. A row's edges stay brown, as an arris that was rubbed. burnt: how much of it is
    seared, deep: how much of that is coal. On the rows of wood.timber: craft.Stock(name, wood.rows(), wood.METRES)."""
    c, h, s, m = wood.timber(wood.Wood(base=(80, 59, 45), grey=.12, wear=.4, checks=.8, tool="adze", joints=False), n)
    g = np.random.default_rng(seed)
    ppm = n/m
    f = lambda k, lo, hi, beta=1.2, **q: field.noise(seed*1000+k, lo, hi, beta, shape=(n, n), **q)
    big, mid, fine, grain = f(1, 2, 9, 1.3, stretch=.30), f(2, 6, 40, 1.2, stretch=.30), f(3, 60, 700, .6), f(4, 4, 420, .75, stretch=.035)
    for name, (v0, v1) in wood.rows(m).items():
        a, b = round(v0*n), round(v1*n)
        t = b-a
        if name.startswith("end"):
            c[a:b] *= np.array((.50, .45, .42))
            continue
        yy = np.arange(t)[:, None]
        rim = np.minimum(yy, t-1-yy)/ppm          # metres from the row's edge
        heat = .62*big[a:b]+.30*mid[a:b]+.10*grain[a:b]+(burnt-.5)*3.2-.55*np.exp(-rim/.022)
        sear = field.ease(heat, -.45, .35)
        coal = field.ease(heat-(.5-deep)*2.4+.22*grain[a:b], .30, 1.25)
        split, half = np.zeros((t, n), "f4"), np.full((t, n), 1., "f4")
        for _ in range(round(t/ppm*m*72)):
            L = int(g.choice([.12, .25, .5, 1.0], p=(.35, .33, .22, .10))*g.uniform(.7, 1.3)*ppm)
            w = g.uniform(.0007, .0028)*ppm*(1.5 if L > .4*ppm else 1.)
            k = np.arange(L)
            way = g.uniform(0, t)+np.cumsum(ndi.gaussian_filter1d(g.normal(0, 1, L), 22*n/2048))*.10
            x = (k+g.integers(n)) % n
            full = np.sin(np.pi*(k+.5)/L)**.6*(1+.35*ndi.gaussian_filter1d(g.normal(0, 1, L), 9)*5)
            q = (.30+.70*sear[np.clip(way.astype(int), 0, t-1), x])*np.clip(full, .05, 2)*w          # it opens where the fire was
            d = np.abs(yy-way[None])
            split[:, x] = np.maximum(split[:, x], 1-field.ease(d, .45*q, 1.25*q+.7))
            half[:, x] = np.minimum(half[:, x], np.clip(d/(.011*ppm), 0, 1))
        over = np.zeros((t, n), "f4")
        P = np.argwhere(coal[::6, ::6] > .75)*6
        for y0, x0 in P[g.permutation(len(P))[:round(len(P)*.022)]] if len(P) else ():          # the short cracks across
            r = int(g.uniform(.006, .017)*ppm)
            k = np.arange(-r, r)
            y = y0+k
            on = (y >= 0) & (y < t)
            way = x0+k*g.normal(0, .16)+g.normal(0, .08)*k*k/max(r, 1)
            w = g.uniform(.0008, .0024)*ppm*np.sqrt(np.clip(1-(k/r)**2, 0, 1))
            for dx in range(-4, 5):
                e = np.round(way).astype(int)+dx
                v = 1-field.ease(np.abs(e-way), .5*w, w+.8)
                over[y[on], e[on] % n] = np.maximum(over[y[on], e[on] % n], v[on])
        over *= coal
        stand = np.clip(1+.34*grain[a:b], .35, 1.8)          # the hard grain stands, the soft has gone
        seared = np.array(masonry.lin((54, 39, 30)), "f4")*(stand*(1+.10*fine[a:b]))[..., None]
        black = np.array(masonry.lin((31, 27, 25)), "f4")*((.50+.60*half**.6)*(1+.12*fine[a:b])*(.35+.65*stand))[..., None]
        q = field.mix(field.mix(c[a:b], seared, .90*sear), black, .95*coal)
        q = field.mix(q, np.broadcast_to(np.array(masonry.lin((118, 112, 106)), "f4"), q.shape), ash*coal*field.ease(stand+.15*fine[a:b]+.3*mid[a:b], 1.2, 1.9))
        crack = np.maximum(split*(.55+.40*sear), .85*over)
        c[a:b] = q*(1-crack)[..., None]
        h[a:b] = h[a:b]*(1-.45*coal)+(.0011*(stand-1)*sear+.0020*half*coal+.0014*(stand-1)*coal-.0055*crack).astype("f4")
        s[a:b] = (s[a:b]*(1-sear)+sear*.10+coal*.14*half)*(1-crack)
    return c.clip(0, 1).astype("f4"), h.astype("f4"), s.clip(0, 1).astype("f4"), m


def blind(n=2048, seed=71, cane=.0068, tie=.060, deep=1.):
    """A metre of smoked cane laid side by side and stitched with twine, as a wall is lined: each cane its own colour and bow with its knots and splits, a pair of twists over it at every stitch."""
    g = np.random.default_rng(seed)
    f = lambda k, lo, hi, beta=1.2, **q: field.noise(seed*1000+k, lo, hi, beta, shape=(n, n), **q)
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    bow, fine, big = f(1, 2, 14, 1.3, stretch=.2), f(2, 40, 700, .7, stretch=.06), f(3, 1, 8, 1.3)
    k, q = round(1/cane), round(1/tie)
    v = y*k+.20*bow
    j = np.floor(v).astype(int) % k
    t = np.abs(v % 1*2-1)          # the middle of a cane is 0, its edge 1
    thick = g.uniform(.80, .98, k)[j]
    round_ = np.sqrt(np.clip(1-(t/thick)**2, 0, 1))
    hue = np.array([masonry.lin(a) for a in ((166, 138, 100), (146, 116, 80), (120, 92, 64), (184, 158, 118), (98, 76, 54))], "f4")[g.choice(5, k, p=(.36, .28, .14, .14, .08))]*g.uniform(.8, 1.15, (k, 1))
    c = hue[j]*(1+.20*fine+.12*big)[..., None]
    knot = np.full((n, n), 9., "f4")
    at = g.uniform(0, 1, (k, 4))
    for a in range(4):
        e = np.abs((x-at[j, a]+.5) % 1-.5)
        knot = np.minimum(knot, e*1000)          # millimetres from a joint of the cane
    c = c*(1-.42*np.exp(-(knot/1.3)**2)+.12*np.exp(-((knot-3)/1.5)**2))[..., None]
    h = .0026*deep*round_+.0006*np.exp(-(knot/2)**2)+.0002*fine
    c = c*(.16+.84*round_**.7)[..., None]
    tw = np.zeros((n, n), "f4")
    for a in range(q):          # the twine: two strands that cross between one cane and the next
        for w in (0, .5):
            e = (x-(a+.5+.05*np.sin(a*5.))/q+.0008*bow+.0011*np.sin(2*math.pi*(v/2+w))+.5) % 1-.5
            o = np.sqrt(np.clip(1-(e/.00125)**2, 0, 1))*(.65+.35*np.cos(2*math.pi*(v/2+w)))
            tw = np.maximum(tw, o)
    on = field.ease(tw, .12, .4)
    c = field.mix(c*(1-.45*np.exp(-((((x*q) % 1-.5)/q)/.004)**2))[..., None], np.array(masonry.lin((112, 88, 58)), "f4")*(.35+.8*tw)[..., None], on)
    return c.clip(0, 1).astype("f4"), np.maximum(h, .0030*deep*tw+.0006*(tw > 0)).astype("f4"), (.10+.12*round_).astype("f4"), 1.
