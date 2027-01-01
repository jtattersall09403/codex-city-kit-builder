"""Knotted fishing net, cut out between its twine. 

    colour, height, shine, metres, alpha = net.net(512)          # LOOKS: cutout=True, two=True, gloss=12, spec=.12

One sheet is a metre with eleven meshes across. Lay it two to three metres wide, or a net far off turns to haze.
"""
import math

import numpy as np
from . import field
from .masonry import lin


def net(n=512, seed=3, twine=(116, 98, 70)):
    """Knotted fishing net, a metre of it: tarred twine in lozenges of 6 cm, cut out between."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n; w = field.noise(seed, 2, 6, 1.4, shape=(n, n))*.05; p, q = (x+y)*11+w, (x-y)*11-w; a, b = np.abs((p+.5) % 1-.5), np.abs((q+.5) % 1-.5); line = np.minimum(a, b); knot = np.hypot(a, b); t = .075
    cut = np.clip((t-line)/.02+.5, 0, 1); cut = np.maximum(cut, np.clip((.17-knot)/.03+.5, 0, 1)); h = .003*np.sqrt(np.clip(1-(np.minimum(line, knot*.45)/t)**2, 0, 1)); fine = field.noise(seed+1, 60, 250, .4, shape=(n, n)); c = np.array(lin(twine), 'f4')*(1+.22*fine+.18*field.noise(seed+2, 2, 9, 1.2, shape=(n, n)))[..., None]*(.6+.4*h/.003)[..., None]
    return c.clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .12, 'f4'), 1., cut.astype('f4')


def fine(n=1024, seed=5, twine=(150, 128, 92), thick=.0042, mesh=.06, worn=.06):
    """Knotted net to be seen close, a metre of it, for lite/netting.py: laid twine that thins between its knots and hangs a little slack from one to the next, knots with two strands over each other,
    a mesh torn here and there. whole repeats both ways."""
    k = 2*round(1/mesh/2); y, x = (np.mgrid[0:n, 0:n]+.5)/n; w1, w2 = (field.noise(seed+i, 2, 9, 1.2, shape=(n, n))*.085 for i in (0, 1)); p, q = (x+y)*k+w1, (x-y)*k-w2; fp, fq = (p+.5) % 1-.5, (q+.5) % 1-.5; slack = .020; a, b = np.abs(fp-slack*np.sin(np.pi*2*q)), np.abs(fq-slack*np.sin(np.pi*2*p))
    px = k*math.sqrt(2); own = np.random.default_rng(seed).random((2, k, k)); ip, iq = np.floor(p+.5).astype(int) % k, np.floor(q+.5).astype(int) % k; jp, jq = np.floor(p).astype(int) % k, np.floor(q).astype(int) % k; gone = worn*.12; A = own[0][ip, jq] > gone; B = own[1][iq, jp] > gone
    t = thick/2*px; ta, tb = t*(.80+.45*own[0][ip, jq]), t*(.80+.45*own[1][iq, jp]); soft = .9*px/n; ca, cb = np.clip((ta-a)/soft+.5, 0, 1)*A, np.clip((tb-b)/soft+.5, 0, 1)*B; r = np.hypot(fp, fq); K = t*2.1; ck = np.clip((K-r)/soft+.5, 0, 1); cut = np.maximum(np.maximum(ca, cb), ck)
    ha, hb = np.sqrt(np.clip(1-(a/np.maximum(ta, 1e-6))**2, 0, 1))*ca, np.sqrt(np.clip(1-(b/np.maximum(tb, 1e-6))**2, 0, 1))*cb; hk = np.sqrt(np.clip(1-(r/K)**2, 0, 1))*1.5*(1+.25*np.sin(np.arctan2(fp, fq)*2+4*r/K)); h = np.maximum(np.maximum(ha, hb), hk*ck)*thick*.5; ply = .5+.5*np.sin(np.where(ha > hb, q, p)*55+np.where(ha > hb, a, b)*40)
    tone = (.52+.34*ply)*(1+.16*field.noise(seed+4, 2, 12, 1.2, shape=(n, n)))*(.72+.40*np.clip(h/thick*2, 0, 1)); near = lin(twine); c = near*np.clip(tone, .1, 1.4)[..., None]*np.where(own[0][ip, jq][..., None] > .82, [.72, .80, .72], 1.)
    return np.clip(c, 0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .12, 'f4'), 1., cut.astype('f4')
