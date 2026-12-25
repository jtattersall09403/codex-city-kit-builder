"""Ysan's own stone. YsaStone: pale limestone fresh from the saw and the point, brought like every sheet to the contrast of Skyrim's own stone (field.develop). YsaSea: the same
stone after a thousand years under the bight, dark, bored and furred. YsaScale: the giant's hide, rows of broad scales cut in
relief, 4 m to a repeat; pale enough that vertex colour makes it old or new.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"kits"/"core"))
from sheets.field import N, cavity, develop, ease, grain, mix, noise  # noqa: E402


def limestone(seed=16):
    det, hd = grain("rock_05")
    d2, h2 = grain("white_plaster_rough_01")
    k = ease(noise(seed, 2, 9), -.6, .7)
    det, hd = det*(1-k)+d2*k, hd*(1-k)+h2*k
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    c = np.array([.455, .405, .300], "f4")*np.clip(det, .5, 1.45)[..., None]**1.25
    c = mix(c, c*np.array([.80, .66, .46], "f4"), .75*ease(noise(seed+1, 2, 16, 1.3), .2, 2.1))       # iron in the bed
    c = mix(c, c*np.array([.80, .84, .88], "f4"), .8*ease(noise(seed+2, 2, 14, 1.4), .3, 2.0))         # grey beds
    # short strokes of the point, slanting, a hand's breadth long, in patches that turn about
    h = .0020*hd
    for s, (u, v, lo) in enumerate(((66, 38, -.2), (-58, 44, .1))):
        w = np.sin(2*np.pi*(x*u+y*v)+2.4*noise(seed+4+s, 3, 26))
        cut = ease(w, .55, 1.)*ease(noise(seed+8+s, 12, 60, .8), -.2, .9)*ease(noise(seed+12+s, 2, 10), lo, lo+.9)
        h -= .0009*cut
        c *= (1-.09*cut+.05*(1-cut)*ease(w, -.2, .5))[..., None]
    shell = ease(-noise(seed+30, 90, 420, .6), 1.7, 2.5)       # the little holes shells leave
    h -= .0024*shell
    c *= (1-.40*shell)[..., None]
    run = ease(noise(seed+40, 3, 60, 1.1, stretch=.16), 1.0, 2.6)       # rain
    c *= (1-.20*run)[..., None]
    return *develop(c.clip(0, 1).astype("f4"), h.astype("f4"), np.full((N, N), .10, "f4"), 4., "stone", .4), 4.


def sea(seed=61):
    det, hd = grain("rock_08")
    d2, h2 = grain("dark_rock")
    k = ease(noise(seed, 2, 12), -.7, .6)
    det, hd = det*(1-k)+d2*k, hd*(1-k)+h2*k
    broad = noise(seed+1, 2, 14, 1.7)
    bore = ease(-noise(seed+2, 30, 170, .9), 1.35, 2.3)                       # holes of boring shells, thumb wide
    pit = ease(-noise(seed+3, 12, 50, .8), .7, 2.0)                          # and hollows the waves have worn
    h = .0052*hd+.010*broad-.010*bore-.012*pit
    c = np.array([.285, .258, .195], "f4")*np.clip(det, .45, 1.6)[..., None]**1.2
    c = mix(c, np.array([.115, .125, .070], "f4"), .75*ease(noise(seed+5, 3, 30, 1.2), -.1, 1.6))        # weed that has dried to a film
    c = mix(c, np.array([.150, .100, .058], "f4"), .55*ease(noise(seed+6, 2, 18, 1.2), .5, 2.0))         # rust brown
    c *= (1-.40*bore-.22*pit)[..., None]
    crust = ease(noise(seed+8, 70, 260, .4), 1.25, 2.1)*ease(noise(seed+9, 3, 16), .1, 1.2)              # barnacle scars, pale rings
    h += .004*crust
    c = mix(c, np.array([.42, .39, .31], "f4"), .62*crust)
    s = np.clip(.16+.10*ease(noise(seed+11, 3, 22), 0, 1.5), 0, 1).astype("f4")
    c, h, s = develop(c.clip(0, 1).astype("f4"), h.astype("f4"), s, 4., "stone", .7)
    return c, h, s, 4.


def scales(seed=87, rows=8, across=8):
    """Rows lapped downward (towards v = 0), every other one stepped by half a scale; no two worn alike."""
    det, hd = grain("rock_05")
    broad = noise(seed, 2, 12, 1.6)
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    x = x+.0030*noise(seed+1, 3, 24)
    y = y+.0030*noise(seed+2, 3, 24)
    best = np.full((N, N), -1e9, "f4")
    idn = np.zeros((N, N), int)
    edge = np.zeros((N, N), "f4")
    for r in range(-1, rows+2):       # y grows downward on the sheet: a scale hangs from its root at the row's top
        t = y*rows-r                  # 0 at the root, about 1.55 at the tip
        q = x*across+.5*(r % 2)
        c = np.floor(q)
        u = q-c-.5
        round_ = 1.62-.95*(2*abs(u))**2.4       # the tip's outline
        d = round_-t
        on = (t > -.02) & (d > 0)
        lift = .35+.55*np.clip(t/1.55, 0, 1)-.25*(2*u)**2                      # stands out more towards its tip
        rib = .16*np.exp(-(u/.055)**2)*np.clip(1-abs(t-.75)/.9, 0, 1)          # a keel down the middle
        z = lift+rib-.55*np.exp(-np.clip(d, 0, 9)/.07)
        put = on & (best < -r)       # an upper row lies over the one below it
        best[put] = -r
        idn[put] = ((r % rows)*across+(c % across).astype(int))[put]
        edge[put] = d[put]
        if r == -1:
            H = np.zeros((N, N), "f4")
        H[put] = z[put]
    g = np.random.default_rng(seed)
    tone = g.uniform(.82, 1.08, rows*across)[idn]
    wear = ease(broad+g.normal(0, .5, rows*across)[idn], -.2, 1.5)
    H = H*(1-.55*wear)+.25*wear
    h = .040*H+.0030*hd+.004*broad
    c = np.array([.400, .355, .262], "f4")*np.clip(det, .5, 1.5)[..., None]**1.2*tone[..., None]
    c *= (.42+.58*ease(edge, .0, .16))[..., None]
    hollow = cavity(h.astype("f4"), 14)
    c *= (1+.22*hollow)[..., None]
    c = mix(c, c*np.array([.66, .74, .48], "f4"), .8*ease(-hollow, .1, .9)*ease(noise(seed+7, 2, 14), -.5, 1.))       # green in the laps
    s = np.full((N, N), .13, "f4")
    c, h, s = develop(c.clip(0, 1).astype("f4"), h.astype("f4"), s, 4., "stone", .6)
    return c, h, s, 4.
