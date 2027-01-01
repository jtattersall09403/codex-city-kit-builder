"""What fire, smoke and weather leave of a surface: timber burnt till it scaled, the last rags of paint on a plank, cane stitched into a blind and smoked brown.

    c, h, s, metres = weathered.scorched()          # on the rows of wood.timber: craft.Stock(name, wood.rows(), wood.METRES)
    c, h, s, metres = weathered.blind()             # a metre of cane, lying along u, its twine up v
    c, h, s, metres, alpha = weathered.flaked()     # a cutout, four strips of it a strake wide
Colours are linear, heights in metres, as every painter's here."""
import math

import numpy as np

from sheets import field, masonry, wood


def flaked(n=1024, seed=9):
    """Two metres of ship's paint, mostly gone: ragged rags of it along the grain in four strips, each a strake wide, the wood bare between."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    S = (n, n)
    big = field.noise(seed, 1, 7, 1.0, 3.5, shape=S)
    grain = field.noise(seed+1, 5, 170, .8, .06, shape=S)          # long and thin along u
    bits = field.noise(seed+2, 12, 150, .9, .45, shape=S)
    strip = 1-np.abs((y*4) % 1*2-1)          # thin at a plank's edges, where it is rubbed
    a = field.ease(.55*big+.55*grain+.42*bits+2.2*np.clip(strip, 0, .55)-.95, -.07, .07)
    c = np.array(masonry.lin((78, 100, 98)), "f4")*(1+.10*big+.10*field.noise(seed+3, 3, 30, 1.2, shape=S)+.08*bits)[..., None]
    c = field.mix(c, np.broadcast_to(np.array(masonry.lin((116, 126, 114)), "f4"), c.shape), .5*field.ease(grain+.5*bits, .6, 2.))
    return c.clip(0, 1).astype("f4"), (a*.0006+.0002*grain).astype("f4"), np.full(S, .10, "f4"), 2., a.astype("f4")


def scorched(n=2048, seed=61, long=.074, wide=.028, burnt=.70):
    """Timber burnt till it scaled: the coal stands in cushions between deep cracks, long with the grain and short across it, as a lizard's back; brown wood where the scales have dropped, ash on a few
    of their crowns. On the rows of wood.timber, so a craft.Stock over SrChar's rows takes it."""
    from scipy.spatial import cKDTree
    c, h, s, m = wood.timber(wood.Wood(base=(70, 50, 36), grey=.05, wear=.3, checks=1., tool="adze", joints=False), n)
    g = np.random.default_rng(seed)
    f = lambda k, lo, hi, beta=1.2, **q: field.noise(seed*1000+k, lo, hi, beta, shape=(n, n), **q)
    wx, wy, fine, big = f(1, 4, 50), f(2, 4, 50), f(3, 60, 700, .6), f(4, 2, 9, 1.4, stretch=.35)
    size = f(5, 2, 6, 1.5)
    k, r = round(m/long), round(m/wide)
    P = np.stack(np.meshgrid(np.arange(k), np.arange(r)), -1).reshape(-1, 2)+g.uniform(.04, .96, (k*r, 2))
    P[:, 0] += .5*(P[:, 1].astype(int) % 2)
    P = np.concatenate([P+(a*k, b*r) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    P = P[(P > -3).all(1) & (P[:, 0] < k+3) & (P[:, 1] < r+3)]
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    d, i = cKDTree(P).query(np.stack([x*k+.24*wx, y*r+.24*wy], -1).reshape(-1, 2), 2, workers=-1)
    d, i = d.reshape(n, n, 2), i.reshape(n, n, 2)[..., 0]
    gap = d[..., 1]-d[..., 0]          # nothing in a crack, about 1 at a cushion's crown
    tone = g.uniform(.65, 1.45, len(P))[i]
    hot = field.ease(big*.6+fine*.04+.10*wx+(burnt-.5)*2.6, -.5, .35)
    crack = (1-field.ease(gap+.05*fine, .05, .20+.05*size))*hot
    belly = np.clip(gap/.75, 0, 1)**.55
    coal = np.array(masonry.lin((41, 36, 35)), "f4")*(tone*(.50+.75*belly)*(1+.16*fine))[..., None].clip(.2, 2.4)
    c = field.mix(c, coal, .96*hot)
    c = field.mix(c, np.broadcast_to(np.array(masonry.lin((122, 117, 112)), "f4"), c.shape), .30*hot*field.ease(belly+.25*fine+.35*wy+.3*size, 1.15, 1.9))
    c = c*(1-.93*crack)[..., None]
    h = h*(1-.6*hot)+(.0050*belly*hot-.0060*crack).astype("f4")
    s = s*(1-hot)+hot*(.08+.26*belly)*(1-crack)
    return c.clip(0, 1).astype("f4"), h.astype("f4"), s.clip(0, 1).astype("f4"), m


def blind(n=2048, seed=71, cane=.0068, tie=.060):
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
    h = .0026*round_+.0006*np.exp(-(knot/2)**2)+.0002*fine
    c = c*(.16+.84*round_**.7)[..., None]
    tw = np.zeros((n, n), "f4")
    for a in range(q):          # the twine: two strands that cross between one cane and the next
        for w in (0, .5):
            e = (x-(a+.5+.05*np.sin(a*5.))/q+.0008*bow+.0011*np.sin(2*math.pi*(v/2+w))+.5) % 1-.5
            o = np.sqrt(np.clip(1-(e/.00125)**2, 0, 1))*(.65+.35*np.cos(2*math.pi*(v/2+w)))
            tw = np.maximum(tw, o)
    on = field.ease(tw, .12, .4)
    c = field.mix(c*(1-.45*np.exp(-((((x*q) % 1-.5)/q)/.004)**2))[..., None], np.array(masonry.lin((112, 88, 58)), "f4")*(.35+.8*tw)[..., None], on)
    return c.clip(0, 1).astype("f4"), np.maximum(h, .0030*tw+.0006*(tw > 0)).astype("f4"), (.10+.12*round_).astype("f4"), 1.
