"""Long hair on a skin: a bear's, a guar calf's, a goat's. One sheet for every fur that lies on a bed, a bench or a floor, dyed by vertex colour.

    colour, height, shine, metres, alpha = pelt.pelt()                 # LOOKS: cutout=True, two=True, gloss=14, spec=.08
    F = pelt.stock('CbPelt')                                           # rows coat, locks: for drape.fur

Hair runs along v, from its root to its tip, and gathers into locks that draw to a point: a coat is lap over lap of them, and the edge of a fur is locks alone with nothing behind."""
import numpy as np

from .field import develop, ease, noise
from .masonry import lin

METRES, ROWS = 1., dict(coat=.56, locks=.44)


def rows():
    y, out = 0., {}
    for k, h in ROWS.items(): out[k] = (y+.004, y+h-.004); y += h
    return out


def stock(mat):
    from lite import craft
    return craft.Stock(mat, rows(), METRES, 'hide')


def _lap(h, n, g, locks, hairs, short, root=0.):
    """One row of locks, h pixels long: how high each hair stands (0 where there is none) and its tone."""
    v = ((np.arange(h)+.5)/h)[:, None]; cut = np.sort((np.arange(locks)+g.uniform(-.38, .38, locks))/locks); x = (np.arange(n)+.5)/n; H, T = np.zeros((h, n), 'f4'), np.ones((h, n), 'f4')
    for lay in range(3):          # three lots of locks, each leaning its own way, the last on top
        c = (cut+lay/3/locks) % 1; lean = g.normal(0, .55, locks)/locks; long = g.uniform(short, 1., locks); hook = g.uniform(-.5, .5, locks)/locks; wide = g.uniform(.80, 1.30, locks)*(1.25 if root == 0 else .95)/locks
        for i in range(locks):
            at = c[i]+lean[i]*v**1.6+hook[i]*np.sin(v*3.0)*v; w = wide[i]*np.sqrt(np.clip(1-(v/long[i])**(1.5 if root == 0 else 2.2), 0, 1)); lo, hi = int(np.floor((at-w).min()*n))-1, int(np.ceil((at+w).max()*n))+2; K = np.arange(lo, hi); col = K % n; s = ((K[None]+.5)/n-at)/np.maximum(w, 1e-5); f = (s*.5+.5)*hairs; own = np.clip(np.floor(f).astype(int), 0, hairs+1); f = f % 1; q = g.random(hairs+2); z = g.uniform(.62, 1., hairs+2)*long[i]
            prof = np.sqrt(np.clip(1-(2*f-1)**2, 0, 1)); ok = (np.abs(s) < 1) & (v < z[own]) & (v > root*q[own]) & ((prof > .22) | (v < .45*long[i])); hh = (.35+.5*np.sqrt(np.clip(1-s*s, 0, 1))+.28*prof*(.6+.4*q[own]))*(.75+.25*lay/2); H[:, col] = np.where(ok, hh, H[:, col]); T[:, col] = np.where(ok, (.80+.34*q[own])*(.55+.45*ease(v, 0, .35))*(.82+.18*prof)*(1+.30*v), T[:, col])
    return H.astype('f4'), T.astype('f4')


def pelt(n=2048, hair=(214, 200, 180), seed=7, locks=120, hairs=9, short=.55):
    g = np.random.default_rng(seed); C, H, A = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.ones((n, n), 'f4'); b = round(ROWS['coat']*n); tone = np.full((b, n), .22, 'f4'); long = round(.085*n)
    for top in range(b-round(.05*n), -long, -round(.014*n)):          # from the tips back to the root, each lap over the last
        h, t = _lap(long, n, g, locks, hairs, short, .45); y0, y1 = max(0, top), min(b, top+long); h, t = h[y0-top:y1-top], t[y0-top:y1-top]; on = h > 0; H[y0:y1] = np.where(on, h, H[y0:y1]); tone[y0:y1] = np.where(on, t, tone[y0:y1])
    C[:b] = tone[..., None]; h, t = _lap(n-b, n, g, locks*2//3, hairs+2, .34); H[b:] = h; A[b:] = h > 0; C[b:] = np.where(h > 0, t, .75)[..., None]; A[b:b+4] = 1
    big = noise(seed+1, 1, 9, 1.2, shape=(n, n)); clump = noise(seed+2, 7, 46, 1.1, stretch=.42, shape=(n, n)); tuft = noise(seed+3, 20, 110, .9, stretch=.35, shape=(n, n)); k = np.ones(n)[:, None]; k[b:] = np.linspace(1, .25, n-b)[:, None]          # hair parts and gathers: the dark between tufts is what tells a pelt from felt
    H = H+(.28*clump+.14*tuft)*k*(H > 0); C = C*(1+.09*big+k*(.075*np.clip(clump, -1.6, 1.6)+.040*np.clip(tuft, -1.6, 1.6))).clip(.35, 1.7)[..., None]*lin(np.array(hair)); c, h, s = develop(C.clip(0, 1), (H*.0055).astype('f4'), np.full((n, n), .12, 'f4'), METRES, 'fibre', 1.); c = (c*1.35).clip(0, 1); return c, h, s, METRES, A
