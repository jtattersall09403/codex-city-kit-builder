"""The ground the five scenes stand on, one height for each spot, in metres; the sea is at 0. Scenes lie 260 m apart."""
import numpy as np

SCENES = ("street", "sea", "ash", "farm", "silk")
CENTRE = dict(street=(0., 0.), sea=(260., 0.), ash=(0., 260.), farm=(260., 260.), silk=(520., 130.))


def noise(x, y, seed, size=1.):
    g = np.random.default_rng(seed)
    out = 0.
    for i, f in enumerate((.10, .27, .7, 1.6)):
        for _ in range(3):
            a, p = g.uniform(0, 6.28, 2)
            out = out+.55**i*np.sin(f/size*(x*np.cos(a)+y*np.sin(a))*1.6+p)
    return out/3.


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def street(x, y):
    """A silted street: level between the rows, a little higher at the walls' feet, rough beyond."""
    r = np.hypot(x, y)
    return 1.4+.22*noise(x, y, 1)*ease((r-6)/20)+.9*ease((np.abs(x)-15)/12)+.10*noise(x, y, 2, .5)


def sea(x, y):
    """Beach to the south, a rock, then deep water with the towers' feet in it."""
    shore = 2.2*ease((-34-y)/16)-3.6*ease((y+40)/14)
    base = shore+.35*noise(x, y, 3)
    k = np.hypot((x)/1.25, y+15)                            # the rock with the footings of a house
    rock = 1.6-6.*ease((k-8.5)/5.)+.10*noise(x, y, 4, .5)
    return np.maximum(base, rock)


def ash(x, y):
    """A green mound."""
    r = np.hypot(x*1.0, y)
    m = 5.2*(1-ease((r-7.)/15.))
    cut = 1-ease((np.abs(y+.32)-4.71)/1.75)                    # the way in to the low door, on the east
    m = np.where(x > 5.9, m*(1-cut)+cut*np.minimum(m, .15), m)
    return 1.1+m+.25*noise(x, y, 5)*ease((r-9)/10)


def farm(x, y):
    """Flooded fields in level terraces, a causeway through them, a dry bank at the back."""
    bank = 1.5*ease((x+y*.2-24)/8)+.68*ease((-y-24)/8)
    t = np.where(y > 12, .10, np.where(y > -2, -.12, -.30))
    return np.maximum(t+.05*noise(x, y, 6), bank-.2)+.0


def silk(x, y):
    r = np.hypot(x, y)
    bank = 1.3+.12*noise(x, y, 7)+1.2*ease((r-26)/14)*(.5+.5*noise(x, y, 8))
    # The old cut follows both kerbs to the last flag before the sand.
    cut = (1-ease((np.abs(x)-2.15)/2))*ease((-y-25)/3)*(1-ease((-y-35.5)/3))
    return bank*(1-cut)+1.33*cut


def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = np.full(np.broadcast(x, y).shape, 1.2)+.5*noise(x, y, 9)
    for n, (a, b) in CENTRE.items():
        r = np.hypot(x-a, y-b)
        w = 1-ease((r-62)/26)
        out = out*(1-w)+w*globals()[n](x-a, y-b)
    return out
