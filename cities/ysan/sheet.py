"""Ysan's own stone: pale limestone fresh from the saw and the point, before any weather has got to it. A mean of about
(176, 167, 146), a third brighter than Tsonac's dressed slab, which stands old and stained; vertex colour tints it down.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"kits"/"core"))
from sheets.field import N, ease, grain, mix, noise  # noqa: E402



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
        h -= .0021*cut
        c *= (1-.20*cut+.05*(1-cut)*ease(w, -.2, .5))[..., None]
    shell = ease(-noise(seed+30, 90, 420, .6), 1.7, 2.5)       # the little holes shells leave
    h -= .0024*shell
    c *= (1-.40*shell)[..., None]
    run = ease(noise(seed+40, 3, 60, 1.1, stretch=.16), 1.0, 2.6)       # rain
    c *= (1-.20*run)[..., None]
    return c, h.astype("f4"), np.full((N, N), .10, "f4"), 4.
