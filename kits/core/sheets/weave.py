"""Cloth by the yard, painted yarn by yarn: sacking, linen, wool and a torn edge, on one sheet that every sack, sheet, blanket, curtain and awning of a people can wear.

    colour, height, shine, metres, alpha = weave.weave(weave.Weave())          # LOOKS: cutout=True, two=True, gloss=10, spec=.06
    S = weave.stock('CbCloth')                                                 # rows sacking, linen, wool, torn: for lite/drape.py

The yarn runs along u and across v, whole repeats along u. It is pale, so that vertex colour dyes it: one sheet gives undyed sacks, a red blanket and a blue curtain.
What makes it read as cloth and not as print: no two yarns are of one thickness or tone, some are slubbed, the weave opens here and there, wool is raised and felted over
its weave, and a torn edge ends in yarns of many lengths. From the owner's word of 1 January 2027 that sacking looked basic."""
from dataclasses import dataclass

import numpy as np

from .field import develop, ease, noise
from .masonry import lin

METRES = 2.
ROWS = dict(sacking=.62, linen=.50, wool=.62, torn=.26)


@dataclass(frozen=True)
class Weave:
    sacking: tuple = (222, 200, 172)
    linen: tuple = (208, 196, 170)
    wool: tuple = (200, 188, 166)
    yarn: tuple = (.0054, .0031, .0068)          # how wide a yarn is: sacking, linen, wool
    worn: float = 0.                             # thin and open places with holes in them, 0 to 1: for a wreck's sails and a beggar's roof, not for a sack
    stain: float = .35
    seed: int = 1


def rows():
    y, out = 0., {}
    for k, h in ROWS.items(): out[k] = ((y+.004)/METRES, (y+h-.004)/METRES); y += h
    return out


def stock(mat):
    from lite import craft
    return craft.Stock(mat, rows(), METRES, 'cloth')


def _plain(n, tall, w, seed, slub, wander):
    """A plain weave, tall metres of it: height 0 to 1, the tone of the yarn on top, how open it is."""
    g = np.random.default_rng(seed); hpx = round(tall/METRES*n); nu, nv = 2*round(METRES/w/2), max(4, round(tall/w)); px = n/METRES
    x, y = (np.arange(n)+.5)/n*nu, (np.arange(hpx)+.5)/hpx*nv; lo = lambda s, shape, **k: noise(s, 1, 14, 1.2, shape=shape, **k)
    a = x[None]+wander*noise(seed+1, 2, 30, 1., shape=(n, n))[:hpx]; b = y[:, None]+wander*noise(seed+2, 2, 30, 1., shape=(n, n))[:hpx]; i, j = np.floor(a).astype(int) % nu, np.clip(np.floor(b).astype(int), 0, nv-1); fa, fb = a % 1, b % 1
    thick = [1+slub*np.clip(noise(seed+3+q, 1, 40, .9, stretch=s, shape=(n, n))[:hpx], -1, 3)+.10*g.standard_normal(c)[k] for q, (c, k, s) in enumerate(((nu, i, 8.), (nv, j, .12)))]; over = (i+j) % 2 == 0
    prof = lambda f, t: np.sqrt(np.clip(1-((f-.5)/(.50*np.clip(t, .5, 1.5)))**2, 0, 1)); wa, we = prof(fa, thick[0]), prof(fb, thick[1]); ra, re = .5+.5*np.sin(np.pi*fb), .5+.5*np.sin(np.pi*fa)
    hA, hE = wa*np.where(over, .62+.38*ra, .30), we*np.where(over, .30, .62+.38*re); top = hA >= hE; h = np.maximum(hA, hE); tone = np.where(top, (1+.11*g.standard_normal(nu))[i], (1+.11*g.standard_normal(nv))[j])
    twist = np.sin(2*np.pi*(np.where(top, y[:, None]*2.1+a*1.1, x[None]*2.1+b*1.1))); return h.astype('f4'), (tone*(1+.05*twist)).astype('f4'), (1-np.maximum(wa, we)).astype('f4')


def weave(look=Weave(), n=2048):
    C, H, A = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.ones((n, n), 'f4'); y = 0; s = look.seed*997; big, mid, fine = noise(s, 1, 7, 1.3), noise(s+1, 4, 30, 1.1), noise(s+2, 80, 600, .4); big, mid, fine = (np.tile(q, (2, 2))[:n, :n] if q.shape[0] < n else q[:n, :n] for q in (big, mid, fine))
    for k, tall in ROWS.items():
        a = round(y/METRES*n); y += tall; b = round(y/METRES*n); base = k if k != 'torn' else 'sacking'; w = look.yarn[('sacking', 'linen', 'wool').index(base)]; h, tone, gap = _plain(n, tall, w, s+hash_(k), dict(sacking=.34, linen=.16, wool=.24)[base], dict(sacking=.30, linen=.16, wool=.30)[base]); h, tone, gap = (q[:b-a] if len(q) >= b-a else np.pad(q, ((0, b-a-len(q)), (0, 0)), 'edge') for q in (h, tone, gap)); B, M, F = big[a:b], mid[a:b], fine[a:b]
        c = ((.06+1.0*h) if base == 'sacking' else (.30+.74*h))*tone*(1+.05*F)*(1-look.stain*.34*ease(B+.45*M, .2, 1.7))*(1+.07*M)
        if base == 'wool': nap = noise(s+9, 40, 420, .7, stretch=.5); nap = (np.tile(nap, (2, 2))[:n, :n])[a:b]; felt = np.clip(.62+.16*M, .35, .9); h = h*(1-felt)+felt*(.62+.16*nap); c = c*(1-felt*.75)+felt*.75*(.86+.10*nap+.07*tone)*(1+.05*B)
        C[a:b] = lin(getattr(look, base))*np.clip(c, .06, 1.35)[..., None]; H[a:b] = h*w*.52+.0006*M
        if look.worn and base == 'sacking' and k != 'torn': A[a:b] = np.where((gap > .34-.20*look.worn) & (ease(B-.3*M, .9, 1.9)*look.worn > .25) & (h < .30), 0, 1)
        if k == 'torn':          # the last of the cloth, then its yarns alone, each as long as it likes
            g = np.random.default_rng(s+5); nu = 2*round(METRES/w/2); x = (np.arange(n)+.5)/n*nu; t = ((np.arange(b-a)+.5)/(b-a))[:, None]; i = np.floor(x+.9*np.sin(t*5+2*np.pi*np.floor(x/7)*.37)*ease(t, .3, 1.)).astype(int) % nu; cloth = .24+.07*noise(s+6, 1, 18, 1.1)[0, np.arange(n) % 2048 if n <= 2048 else 0][None]
            long = np.clip(.42+.20*g.standard_normal(nu)+.16*np.sin(np.arange(nu)*.21), .2, .97)[i]; own = np.abs((x+.9*np.sin(t*5+2*np.pi*np.floor(x/7)*.37)*ease(t, .3, 1.)) % 1-.5) < .40; left = g.random(nu)[i] > .22; A[a:b] = np.where(t < cloth, 1, np.where((t < long) & own & left, 1, 0)); C[a:b] *= np.where(t < cloth, 1., .92)[..., None]
    c, h, sh = develop(C.clip(0, 1), H, np.full((n, n), .09, 'f4'), METRES, 'fibre', .62); c = (c*1.25).clip(0, 1); return c, h, sh, METRES, A


def hash_(k): return sum(map(ord, k))
