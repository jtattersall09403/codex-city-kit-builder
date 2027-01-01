"""Fur, hair by hair: a pile that lies all one way, and five tufts whose tips are cut out, to lay over it like shingles. For lite/pelt.py.

    colour, height, shine, metres, alpha = fur.fur()                    # LOOKS: cutout=True, two=True, gloss=14, spec=.10
    S = fur.stock('CbFur')                                              # rows `pile` and `tuft`

Pale, so that vertex colour dyes it: one sheet gives a deer's red back and its white belly. The hair runs up v, from its root to its tip."""
import numpy as np
from PIL import Image, ImageDraw

from .field import develop

METRES, TUFTS = .5, 5
ROWS = dict(pile=(.0, .5), tuft=(.5, 1.))


def rows(): return {k: (a+.004, b-.004) for k, (a, b) in ROWS.items()}


def stock(mat):
    from lite import craft
    return craft.Stock(mat, rows(), METRES, 'cloth')


def _hairs(d, g, n, x0, x1, y0, y1, long, wide, wrap, tone, lean=.0, dark=.36):
    """n hairs rooted between y0 and y1 (down the picture), growing up it; the later ones lie over the earlier."""
    X, Y = g.uniform(x0, x1, n), np.sort(g.uniform(y0, y1, n))          # the lowest root last: its hair lies over the roots above it
    for x, y in zip(X, Y):
        l, w, c = g.uniform(*long), g.uniform(*wide), np.clip(g.normal(1., .22)*tone, .30, 1.4)
        b, k = lean+g.normal(0, .16), g.normal(0, .22)
        t = np.linspace(0, 1, 7); P = np.stack([x+l*(b*t+k*t*t), y-l*t], 1)
        for i in range(6):
            s = np.clip(c*(dark+(1.08-dark)*t[i]**.8), 0, 1.15); col = tuple(int(min(255, v*s)) for v in ((166, 138, 106) if i < 5 else (206, 180, 146)))+(255,)
            for o in ((0, -wrap, wrap) if wrap else (0,)):
                if -l < P[i, 0]+o < (wrap or 1e9)+l: d.line([(P[i, 0]+o, P[i, 1]), (P[i+1, 0]+o, P[i+1, 1])], fill=col, width=max(1, round(w*(1-.75*t[i]))))


def fur(n=1024, seed=5):
    g, N = np.random.default_rng(seed), n*2          # drawn twice as large, for thin tips
    a = Image.new('RGBA', (N, N), (58, 44, 34, 255)); d = ImageDraw.Draw(a); h = N//2
    _hairs(d, g, 15000, 0, N, -60, h+240, (N*.035, N*.075), (2, 5), N, 1.)
    b = Image.new('RGBA', (N, N//2), (120, 98, 76, 0)); d = ImageDraw.Draw(b); w = N//TUFTS
    for k in range(TUFTS):          # a tuft: dense at its root, its tips of every length, gathered in locks
        locks, own = g.uniform(.12, .88, 7), g.uniform(.62, 1.18, 7)
        for j in range(420):
            i_ = g.integers(7); q = np.clip(locks[i_]+g.normal(0, .06), .07, .93); e = 1-abs(2*q-1)**2.4
            _hairs(d, g, 1, k*w+q*w, k*w+q*w+1, h*(.86+.12*g.random()), h*.99, (h*.20*e+h*.06, h*.86*e+h*.10), (3, 6), 0, own[i_], (q-.5)*.22, .66)
    a.paste(Image.new('RGBA', (N, h), (0, 0, 0, 0)), (0, h)); im = np.asarray(Image.fromarray(np.vstack([np.asarray(a)[:h], np.asarray(b)]))).astype('f4')/255
    A = im[..., 3]; C = im[..., :3]
    q = lambda z: z.reshape(n, 2, n, 2, -1).mean((1, 3))
    wgt = np.maximum(q(A), 1e-4); C = np.where(wgt > .02, q(C*A[..., None])/wgt, np.array([.47, .38, .30])); A = q(A)[..., 0]
    C = C**2.2; L = C.mean(-1); al = np.ones((n, n), 'f4'); al[n//2:] = np.clip(A[n//2:]*1.7, 0, 1)
    H = (L-L.min())*.006
    C, H, s = develop(C.astype('f4'), H.astype('f4'), np.full((n, n), .16, 'f4'), METRES, 'fibre', .6)
    return C, H, s, METRES, al
