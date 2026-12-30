"""Knotted fishing net, cut out between its twine. From the wreck-timber kit.

    colour, height, shine, metres, alpha = net.net(512)          # LOOKS: cutout=True, two=True, gloss=12, spec=.12

One sheet is a metre with eleven meshes across. Lay it two to three metres wide, or a net far off turns to haze.
"""
import numpy as np
from . import field
from .masonry import lin


def net(n=512, seed=3, twine=(116, 98, 70)):
    """Knotted fishing net, a metre of it: tarred twine in lozenges of 6 cm, cut out between. The library's mats and canes have no open mesh."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n; w = field.noise(seed, 2, 6, 1.4, shape=(n, n))*.05; p, q = (x+y)*11+w, (x-y)*11-w; a, b = np.abs((p+.5) % 1-.5), np.abs((q+.5) % 1-.5); line = np.minimum(a, b); knot = np.hypot(a, b); t = .075
    cut = np.clip((t-line)/.02+.5, 0, 1); cut = np.maximum(cut, np.clip((.17-knot)/.03+.5, 0, 1)); h = .003*np.sqrt(np.clip(1-(np.minimum(line, knot*.45)/t)**2, 0, 1)); fine = field.noise(seed+1, 60, 250, .4, shape=(n, n)); c = np.array(lin(twine), 'f4')*(1+.22*fine+.18*field.noise(seed+2, 2, 9, 1.2, shape=(n, n)))[..., None]*(.6+.4*h/.003)[..., None]
    return c.clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .12, 'f4'), 1., cut.astype('f4')
