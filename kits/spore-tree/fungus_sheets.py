"""The sheets of the spore tree: its white flesh (stem, gills, sawn walls), the skin of its cap, and the caps that give light."""
import math

import numpy as np

from sheets import field
from sheets.field import ease, mix, noise

lin = lambda *c: ((np.array(c, "f4")/255+.055)/1.055)**2.4


def flesh(N=1024, metres=2., seed=101):
    """Pale fungus flesh: long threads up the stem (along u), torn in places into hanging flakes, bruised brown where it was touched."""
    s = (N, N)
    thread = noise(seed, 4, 300, .9, stretch=.07, shape=s)
    long = noise(seed+1, 2, 40, 1.2, stretch=.12, shape=s)
    flake = noise(seed+2, 3, 30, 1.3, stretch=.5, shape=s)
    edge = np.exp(-((flake-.55)/.10)**2)
    bruise = ease(noise(seed+3, 1, 12, 1.4, shape=s), .5, 1.9)
    pore = np.clip(noise(seed+4, 60, 420, .4, shape=s)-1.5, 0, 1)
    h = .0042*long+.0009*thread+.0060*ease(flake, .5, .62)-.002*pore
    C = mix(lin(196, 184, 156), lin(150, 134, 104), ease(-long, -.4, 1.6)*.7)*(1+.10*thread)[..., None]
    C = mix(C, lin(214, 204, 178), ease(flake, .55, .8)*.5)
    C = mix(C, lin(112, 86, 58), np.clip(edge*.55+bruise*.5+pore*.5, 0, .85))
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.full(s, .20, "f4"), metres, "plaster", .9)
    return C, h, shine, metres


def cap(N=1024, metres=3., seed=111):
    """The cap's skin, dark and wet, cracked into plates with the pale flesh under them."""
    s = (N, N)
    g = np.random.default_rng(seed)
    n = 90
    X, Y = g.random(n)*N, g.random(n)*N
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")
    xx, yy = xx+22*noise(seed+1, 2, 24, 1.2, shape=s), yy+22*noise(seed+2, 2, 24, 1.2, shape=s)
    a, b = np.full(s, 1e9, "f4"), np.full(s, 1e9, "f4")
    who = np.zeros(s, "i4")
    for i in range(n):
        d = np.hypot((xx-X[i]+N/2) % N-N/2, (yy-Y[i]+N/2) % N-N/2)
        on = d < a
        b = np.where(on, a, np.minimum(b, d))
        who = np.where(on, i, who)
        a = np.minimum(a, d)
    gap = 1-ease(b-a, 3, 15)
    fine, mid = noise(seed+3, 30, 400, .7, shape=s), noise(seed+4, 4, 40, 1.2, shape=s)
    C = mix(lin(74, 48, 40), lin(46, 34, 34), ease(mid, -1, 1.2))
    C = mix(C, lin(116, 70, 48), g.random(n)[who]*.55)*(1+.09*fine)[..., None]
    C = mix(C, lin(170, 146, 110), gap*.75)
    h = -.0075*gap+.0022*mid+.0004*fine
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.42-.3*gap+.08*mid, 0, 1).astype("f4"), metres, "stone", .7)
    return C, h, shine, metres


def glow(N=512, seed=121):
    """Flesh with its own light, blue-green at its heart: caps in beds, the fringe of a gill, a lit shelf."""
    s = (N, N)
    ray = noise(seed, 5, 160, .9, stretch=.10, shape=s)
    spot, soft = np.clip(noise(seed+1, 10, 90, 1., shape=s)-1.1, 0, 1), noise(seed+2, 1, 8, 1.5, shape=s)
    k = np.clip(.60+.18*soft+.16*ray, .05, 1)
    C = mix(lin(86, 116, 104), lin(176, 208, 176), k)
    G = mix(lin(10, 66, 60), lin(120, 226, 178), k**1.5)*(.35+.65*k+.6*spot)[..., None]
    return np.clip(C, 0, 1).astype("f4"), (.0012*ray+.002*spot).astype("f4"), np.full(s, .35, "f4"), 1., None, np.clip(G, 0, 1).astype("f4")


MADE = dict(SpoFlesh=flesh, SpoCap=cap, SpoGlow=glow)
