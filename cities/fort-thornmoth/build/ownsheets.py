"""The fort's own four sheets, by the shared recipes: bond and rock (Thorn's painters of 52fcc431, copied), daub and court.

    python ownsheets.py OUT [names]       # the other eleven are Thorn's: python cities/thorn/build/paint.py OUT ashlar rubble tile wood timber metal thatch weave wares leaf openings
"""
import sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from kit import *
import paint
from paint import keep
from sheets import field, masonry, stone
S = masonry.Stone


def bond(o):
    """Squared stone of three beds in uneven courses, tied every two metres by three rows of thin red tile, the lime washed out in places."""
    paint.bond(o)


def rock(o): paint.rock(o)


def court(o):
    """The yard, 4 m: the Legion's setts, sunk and polished; where they are lost, river cobbles set on edge, and in one place mud brick laid flat. Earth and moss between."""
    c, h, s, m = masonry.stone(S(base=(128, 118, 104), pale=(164, 152, 132), joint=(64, 54, 42), others=(((112, 106, 100), .24), ((140, 118, 94), .16)), grain='rock_08', high=(.13, .21), long=(.17, .36), gap=.014, deep=.012, proud=.011, tilt=.010, rough=.0024, corner=.030, crooked=.012, chips=.6, vary=.75, pits=.4, worn=.45, moss=.12, stain=.6, belly=.007, wet=.12, seed=61)); n = c.shape[0]; s = np.broadcast_to(s, h.shape)
    c2, h2, s2, _ = masonry.stone(S(base=(122, 114, 104), pale=(158, 150, 138), joint=(84, 68, 50), others=(((98, 96, 96), .3), ((150, 128, 100), .2)), grain='rock_05', lay='slabs', slabs=1500, gap=.020, deep=.020, proud=.014, tilt=.012, rough=.002, corner=.055, crooked=.006, chips=.2, vary=.95, pits=.2, worn=.3, moss=.10, stain=.5, belly=.022, seed=67)); s2 = np.broadcast_to(s2, h.shape)
    c3, h3, s3, _ = masonry.stone(S(base=(148, 116, 80), pale=(176, 144, 104), joint=(92, 74, 52), others=(((132, 98, 68), .3),), grain='rock_01', high=(.145, .155), long=(.29, .32), gap=.012, deep=.010, proud=.008, tilt=.010, rough=.003, corner=.028, crooked=.006, chips=.8, vary=.6, pits=.6, worn=.2, stain=.7, belly=.004, seed=71)); s3 = np.broadcast_to(s3, h.shape)
    a, b = field.noise(6101, 1, 5, 1.2), field.noise(6102, 2, 26, 1.1); w = field.ease(a+.22*b, .55, .72); q = field.noise(6107, 1, 4, 1.2); w3 = field.ease(q+.20*b, 1.25, 1.36)
    c = field.mix(c, c2, w); h = h*(1-w)+(h2-.004)*w; s = s*(1-w)+s2*w; c = field.mix(c, c3, w3); h = h*(1-w3)+(h3-.006)*w3; s = s*(1-w3)+s3*w3
    dirt = field.ease(field.noise(6110, 2, 18, 1.3)-9*(h-field.blur(h, 20)), .9, 2.0)*.75; c = field.mix(c, np.array([.105, .080, .052], 'f4')*(1+.25*field.noise(6111, 40, 400, .7))[..., None], dirt); s = s*(1-.6*dirt)
    keep(o, 'court', c, h, .9*s, 4., (.188, .160, .122), .9, 'stone', .9)


def daub(o):
    """Mud brick under a coat of river mud and chopped reed, 3 m: the coat cracks as it dries and falls off in plates, and the bricks show."""
    c, h, s, m = masonry.stone(S(base=(150, 112, 74), pale=(182, 146, 104), joint=(112, 86, 58), others=(((128, 92, 62), .3), ((164, 134, 96), .15)), grain='rock_01', high=(.118, .132), long=(.27, .33), gap=.013, deep=.012, proud=.010, tilt=.009, rough=.0036, corner=.026, crooked=.007, chips=.9, vary=.6, pits=.8, stain=.7, runs=.3, belly=.004, seed=83)); n = c.shape[0]
    f = field.noise; big, mid, fine = f(8301, 1, 6, 1.2), f(8302, 5, 40, 1.1), f(8303, 60, 500, .6); straw = f(8304, 60, 420, .4, stretch=.12)
    lie = field.ease(big+.35*mid, -.15, -.02); edge = np.exp(-((big+.35*mid+.08)/.07)**2)
    r = np.random.default_rng(84); from scipy.spatial import cKDTree
    P = r.random((260, 2)); T = np.concatenate([P+[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); y, x = (np.mgrid[0:n, 0:n]+.5)/n; w = np.stack([mid, f(8306, 5, 40, 1.1)], -1)*.006; d, i = cKDTree(T).query(np.stack([x, y], -1).reshape(-1, 2)+w.reshape(-1, 2), k=2); d = ((d[:, 1]-d[:, 0])).reshape(n, n).astype('f4')*3; crack = (1-field.ease(d, .002, .012))*field.ease(f(8307, 2, 10, 1.2), -.3, .7)
    coat = np.array([.335, .235, .135], 'f4')*(1+.16*mid+.10*fine+.10*straw+.12*big)[..., None]; coat = coat*(1-.55*crack)[..., None]; hc = .016+.004*mid+.0012*fine+.0011*straw-.006*crack
    c = field.mix(c*.92, coat, lie); c = c*(1-.42*edge*(1-lie))[..., None]; h = h*(1-lie)+hc*lie; damp = field.ease(f(8310, 1, 5, 1.3), .4, 1.6)[..., None]*.35; c = c*(1-damp)+c*np.array([.62, .70, .52], 'f4')*damp
    keep(o, 'daub', c, h, .07, 3., (.300, .215, .128), .95, 'stone', .9)


ALL = dict(bond=bond, rock=rock, court=court, daub=daub)
def one(a): paint.N = 2048; ALL[a[1]](Path(a[0])); return a[1]


if __name__ == '__main__':
    t = time.time(); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as e: print(*e.map(one, [(str(out), k) for k in (sys.argv[2:] or ALL)]), round(time.time()-t, 1), 's')
