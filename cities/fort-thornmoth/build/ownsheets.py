"""The fort's own sheets, by the shared recipes: bond (Thorn's painter of 52fcc431), court, reed and spar; and rock, offered to every kit of this river.

    python ownsheets.py OUT [names]       # the other eleven are Thorn's: python cities/thorn/build/paint.py OUT ashlar rubble tile wood timber metal thatch weave wares leaf openings
"""
import sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from kit import *
import paint
from paint import keep
from sheets import field, masonry, stone, fibre, wood as woods
S = masonry.Stone


def bond(o):
    """Squared stone of three beds in uneven courses, tied every two metres by three rows of thin red tile, the lime washed out in places."""
    paint.bond(o)


def rock(o): paint.rock(o)


def court(o):
    """The yard, 4 m: the Legion's setts, sunk and polished; where they are lost, river cobbles set on edge, and in one place mud brick laid flat. Earth and moss between."""
    c, h, s, m = masonry.stone(S(base=(128, 118, 104), pale=(164, 152, 132), joint=(64, 54, 42), others=(((112, 106, 100), .24), ((140, 118, 94), .16)), grain='rock_08', high=(.13, .21), long=(.17, .36), gap=.014, deep=.012, proud=.011, tilt=.010, rough=.0024, corner=.030, crooked=.012, chips=.6, vary=.75, pits=.4, worn=.45, moss=.12, stain=.6, belly=.007, wet=.12, seed=61)); n = c.shape[0]; s = np.broadcast_to(s, h.shape)
    c2, h2, s2, _ = masonry.stone(S(base=(122, 114, 104), pale=(158, 150, 138), joint=(84, 68, 50), others=(((98, 96, 96), .3), ((150, 128, 100), .2)), grain='rock_05', lay='slabs', slabs=1500, gap=.020, deep=.020, proud=.014, tilt=.012, rough=.002, corner=.055, crooked=.006, chips=.2, vary=.95, pits=.2, worn=.3, moss=.10, stain=.5, belly=.022, seed=67)); s2 = np.broadcast_to(s2, h.shape)
    c3, h3, s3, _ = masonry.stone(S(base=(148, 116, 80), pale=(176, 144, 104), joint=(92, 74, 52), others=(((132, 98, 68), .3),), grain='rock_01', high=(.145, .155), long=(.29, .32), gap=.012, deep=.010, proud=.008, tilt=.010, rough=.003, corner=.028, crooked=.006, chips=.8, vary=.6, pits=.6, worn=.2, stain=.7, belly=.004, seed=71)); s3 = np.broadcast_to(s3, h.shape); g = c3.mean(-1, keepdims=True); c3 = .74*(g+(c3-g)*.8)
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
    coat = np.array([.330, .218, .118], 'f4')*(1+.16*mid+.10*fine+.10*straw+.12*big)[..., None]; coat = coat*(1-.55*crack)[..., None]; hc = .016+.004*mid+.0012*fine+.0011*straw-.006*crack
    c = field.mix(c*.92, coat, lie); c = c*(1-.42*edge*(1-lie))[..., None]; h = h*(1-lie)+hc*lie; damp = field.ease(f(8310, 1, 5, 1.3), .4, 1.6)[..., None]*.35; c = c*(1-damp)+c*np.array([.62, .70, .52], 'f4')*damp
    keep(o, 'daub', c, h, .07, 3., (.300, .215, .128), .95, 'stone', .9)


def daubed():
    """The daub's colour and height as arrays, for its row in the reed sheet."""
    got = {}; old = globals()['keep']; globals()['keep'] = lambda o, k, c, h, *a, **q: got.update(c=c, h=h); daub(None); globals()['keep'] = old; return got['c'], got['h']


def reed(o):
    """Everything the keepers tie, weave or plaster, on one sheet by the shared fibre recipe: marsh reed cut green and gone grey, bone-pale cord; and in the row for fine cane, mud brick under its coat."""
    n = 2048; look = fibre.Fibre(straw=(158, 138, 96), cane=(128, 122, 84), rope=(168, 150, 116), dark=(44, 38, 26), age=.42, wet=.30, weave='twill', strand=.030, seed=27); c, h, s, m = fibre.fibre(look, n)
    dc, dh = daubed(); a, b = (round(v*n) for v in fibre.rows()['cane']); q = dc.shape[0]; k = round(q*(fibre.ROWS['cane'])/3.); y0 = round(q*.36); from PIL import Image
    def fit(z, w): return np.asarray(Image.fromarray(z.astype('f4')).resize((w, b-a), 3), 'f4')
    t = np.stack([fit(dc[y0:y0+k, :, i], n) for i in range(3)], -1); f = fit(dh[y0:y0+k], n); f = f-f.mean()          # 3 m of wall squeezed to 2: bricks of .20, the marsh's own small brick
    c = np.array(c); h = np.array(h); s = np.array(np.broadcast_to(s, h.shape)); c[a:b] = np.clip(t*c.mean()/t.mean()*.98, 0, 1); h[a:b] = f*.8; s[a:b] = .06
    a, b = (round(v*n) for v in fibre.rows()['thatch']); c[a:b] = c[a:b]*.74+c[a:b].mean((0, 1))*.26; k0 = a+round((b-a)*.60); g = np.random.default_rng(271); al = np.ones((n, n), 'f4'); y = k0          # softer hollows between the stems, and then the last two fifths cut out: five tufts of ends, every stem its own length
    clump = np.convolve(g.normal(size=b-k0+64), np.hanning(33)/16.5, 'same')[:b-k0]; x = np.arange(n)
    for t in range(5):
        x0 = t*n//5; y = k0; cl = np.roll(clump, 97*t)
        while y < b:
            w = int(g.integers(3, 9)); L = n*.170*float(np.clip(.60+.55*cl[min(y-k0, b-k0-1)]+g.uniform(-.34, .26), .16, 1.)); sl = g.uniform(-.05, .05)
            for j in range(w):
                if y+j < b: e = abs(j-(w-1)/2)/w; al[y+j, x0:x0+n//5] = (x[:n//5] < L*(1-.55*e*e*4*.35)); c[y+j, x0:x0+n//5] *= (.80+.42*np.clip(x[:n//5]/(n*.12), 0, 1))[:, None]*g.uniform(.94, 1.06)
            y += w
            if g.random() < .30: al[y:min(y+int(g.integers(1, 4)), b), x0+int(n*.012):x0+n//5] = 0; y += 2
    keep(o, 'reed', c, h, .8*s, m, (.265, .212, .118), 1., alpha=al)


def spar(o):
    """The fort's timber by the shared recipe: river cypress, adzed, silvered by sun and wet, green in its checks; boards, squared beams, cut ends."""
    c, h, s, m = woods.timber(woods.Wood(base=(112, 86, 60), grey=.46, wear=.42, checks=.8, knots=4., rings=110., tool='adze', moss=.30, joints=False, seed=31), n=2048); keep(o, 'spar', c, h, s, m, (.150, .112, .072), 1.)


ALL = dict(bond=bond, rock=rock, court=court, reed=reed, spar=spar)
def one(a): paint.N = 2048; ALL[a[1]](Path(a[0])); return a[1]


if __name__ == '__main__':
    t = time.time(); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as e: print(*e.map(one, [(str(out), k) for k in (sys.argv[2:] or ALL)]), round(time.time()-t, 1), 's')
