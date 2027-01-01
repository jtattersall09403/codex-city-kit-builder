"""Mud brought in on feet: one trodden patch that thins to crumbs and smears, so that the floor shows through it long before it ends.

    colour, height, shine, metres, alpha = mire.mire()                 # LOOKS: cutout=True, gloss=60, spec=.45
    M = mire.stock('CbMire')                                           # for cover.mire(m, at, w, d, M, yaw, seed)

One patch to a sheet, 2 m across, and never tiled: turned and mirrored it does for a room. Mud drawn as a sheet with an outline reads as a hide laid on the boards, however well its middle is made."""
import numpy as np

from .field import develop, ease, mix, noise
from .masonry import lin

METRES = 2.


def stock(mat):
    from lite import craft
    return craft.Stock(mat, dict(all=(0., 1.)), METRES, 'soil')


def mire(n=1024, seed=3, wet=(34, 25, 18), damp=(54, 40, 28), dry=(84, 66, 48), smear=.5, gloss=1., ragged=0.):
    """gloss: 1 wet, .4 trodden half dry. ragged: 1 for a rim with no outline: over a wide band the mud thins to grit and to smears along the boards, grain by grain, as it would fade if a sheet could; paint it at 2048. smear: how far it is drawn out along u, the way people walk."""
    s = (n, n); y, x = (np.mgrid[0:n, 0:n].astype('f4')+.5)/n*2-1; wide, mid, clod, grit = noise(seed, 1, 5, 1.2, shape=s), noise(seed+1, 4, 24, 1.1, stretch=1+smear, shape=s), noise(seed+2, 9, 70, 1.5, stretch=1+.6*smear, shape=s), noise(seed+3, 90, 480, .5, shape=s); drag = noise(seed+4, 5, 150, 1., stretch=7., shape=s)
    far = np.sqrt((x/.96)**2+(y/.94)**2); body = 1.05-1.25*far**1.5+.22*wide+.17*mid; thick = np.clip(body, 0, 1.2); lump = np.clip(.5+.34*clod+.16*mid, 0, 1)**1.3; h = thick*(.62+.38*lump)+.05*grit*thick
    edge = body*1.5+.20*clod+.20*drag+.08*grit;  keep = (edge > .16) & (far < .97); keep |= (clod > 1.55) & (body > -.22) & (far < .97)          # what has come off in crumbs
    if ragged: q = .55*grit+.75*drag+.35*clod; q = np.argsort(np.argsort(q.ravel())).reshape(s)/q.size; keep = np.clip((.80-far+.16*wide+.13*mid)/(.42*ragged), 0, 1) > q*.96+.02
    for i in range(7):          # heels and soles, pressed in and smoothed
        g = np.random.default_rng(seed*10+i); a, r, t = g.uniform(0, 6.3), g.uniform(.05, .55), g.normal(0, .5); px, py = r*np.cos(a), r*np.sin(a); c, q = np.cos(t), np.sin(t); u, v = (x-px)*c+(y-py)*q, -(x-px)*q+(y-py)*c
        for o, l, w in ((0, .060, .038), (.13, .085, .050)): d = np.exp(-(((u-o)/l)**2+(v/w)**2)**2); h = h*(1-.72*d)+.10*d
    k = np.clip(.55*ease(lump-.9*thick+.12*grit, -.5, .9)+.30*(1-ease(body, .05, .75)), 0, 1); C = mix(np.broadcast_to(lin(np.array(wet)), (n, n, 3)), lin(np.array(damp)), ease(h+.15*mid, .1, .8)); C = mix(C, lin(np.array(dry)), k*.42)*(1+.07*grit)[..., None]
    shine = np.clip(gloss*.52*ease(thick-.6*k+.2*wide, .25, .95), .05, .6).astype('f4'); c, hh, sh = develop(C.clip(0, 1).astype('f4'), (h*.016).astype('f4'), shine, METRES, 'stone', .55); return c, hh, sh, METRES, keep.astype('f4')
