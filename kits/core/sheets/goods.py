"""What a jar is thrown in, what a sack is woven of and what lies heaped in a basket, for every city, on one sheet.

    from sheets import goods
    LOOK = goods.Goods(wares=(goods.Ware(), goods.Ware(base=(158, 84, 50))), heaps=('peach', 'greens', 'salt'))
    colour, height, shine, metres = goods.goods(LOOK)
    field.save(folder, 'goods', colour, height, shine, metres)
    GOODS = wares.shelf(LOOK)                       # the stock that lite/wares.py takes

From Thorn's wares (cities/thorn/build/paint.py), with the colours, the belt of the pottery and the choice of heaps left to the
city. Its boards, wicker, rope and iron are not here: the shared wood, fibre and metal sheets have them.

Rows from the top: two potteries, the sacking, and three heaps seen from above, side by side, each with six skins at its left: one fruit,
leaf or root filling its square, for the pieces that stand on the heap. It repeats along U, the heaps do not.
"""
from dataclasses import dataclass, field as made, replace
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from .field import ease, mix, noise
from .masonry import lin

METRES = 2.
SKIN = .055
ROWS = dict(ware0=.52, ware1=.52, sack=.36, heap=.60)

# How many to a cell, metres across, how long they are, their colours, their shine. None: a powder or a ground thing.
HEAPS = dict(
    peach=(280, .034, 1., ((222, 128, 62), (206, 84, 56), (232, 168, 84)), .3), plum=(405, .027, 1., ((104, 34, 62), (132, 44, 58), (76, 32, 66)), .45),
    gourd=(74, .070, .8, ((198, 156, 66), (120, 128, 58), (206, 116, 48)), .25), greens=(515, .060, .34, ((74, 112, 48), (104, 138, 62), (54, 90, 44)), .15),
    roots=(210, .062, .42, ((150, 104, 72), (176, 128, 92), (122, 84, 66)), .08), shell=(320, .034, .8, ((214, 192, 164), (186, 152, 130), (232, 218, 196)), .4),
    rice=(6400, .0085, .42, ((222, 196, 138), (206, 174, 112), (234, 214, 164)), .1), salt=(2600, .016, .9, ((226, 220, 208), (206, 200, 192), (238, 234, 226)), .5),
    coal=(395, .036, .75, ((34, 32, 32), (48, 46, 46), (26, 26, 28)), .3), petals=(1100, .022, .6, ((206, 58, 112), (226, 110, 150), (222, 176, 88)), .1),
    saffron=(0, 0, 0, ((216, 142, 34),), .05), madder=(0, 0, 0, ((164, 48, 30),), .05), indigo=(0, 0, 0, ((40, 48, 118),), .05))


@dataclass(frozen=True)
class Ware:
    """One pottery. Colours are sRGB 0 to 255. This is Thorn's sea ware."""
    base: tuple = (30, 66, 108)
    belt: tuple = (24, 108, 116)        # the ground of the painted belt round the shoulder
    line: tuple = (222, 176, 92)
    foot: tuple = (150, 92, 60)         # bare clay under the glaze
    pattern: str = 'step'               # step (stepped points and lozenges), comb (waves drawn in the wet clay), coil (unpainted, the coils left to be seen)
    glaze: float = .75                  # 0 an unglazed pot
    chips: float = 1.


@dataclass(frozen=True)
class Goods:
    wares: tuple = (Ware(), Ware(base=(158, 84, 50), belt=(118, 52, 38), line=(232, 204, 150), foot=(134, 96, 70)))
    sack: tuple = (168, 140, 98)
    mark: tuple = (74, 48, 40)          # the owner's stencil on the sacking; () for none
    heaps: tuple = ('peach', 'greens', 'rice')      # three of HEAPS
    more: dict = made(default_factory=dict, hash=False)         # a city's own heaps, in the form of HEAPS
    age: float = .0                     # greyed and soiled
    seed: int = 1


of = replace


def rows():
    y, out = 0., {}
    for k, h in ROWS.items():
        out[k] = ((y+.004)/METRES, (y+h-.004)/METRES); y += h
    return out


def heaps(look):
    """{heap: (u0, v0, u1, v1)}, v from the sheet's TOP."""
    if len(look.heaps) > 3: raise ValueError('three heaps to a sheet')
    a, b = rows()['heap']; return {k: (i/3+.004+SKIN, a, (i+1)/3-.004, b) for i, k in enumerate(look.heaps)}


def skins(look):
    """{heap: (u0, u1, [(v0, v1) from the top], size, long)}: the squares one piece's skin fills. A powder and a fine grain have none."""
    a, b = rows()['heap']; kind = {**HEAPS, **look.more}; h = (b-a)/6
    return {k: (i/3+.006, i/3+SKIN-.002, [(a+j*h+.002, a+(j+1)*h-.002) for j in range(6)], kind[k][1], kind[k][2]) for i, k in enumerate(look.heaps) if kind[k][1] >= .015}


def _pot(w, u, v, t, big, mid, fine, s, r):
    f = lin(w.base)*(1+.16*mid+.14*big)[..., None]; f = mix(f, lin(w.foot)*(1+.2*mid)[..., None], ease(v, .15, .10)); band = lambda lo, hi: ease(v, lo, lo+.012)*(1-ease(v, hi-.012, hi)); a = (u*2) % 1; line = lin(w.line); h = .0008*np.sin(2*math.pi*v*46)+.002*big; k = np.zeros_like(v)
    if w.pattern == 'step':
        f = mix(f, lin(w.belt), band(.42, .72)); z = np.abs((a*3) % 1-.5)*2; y = (v-.42)/.30; st = np.floor(z*5)/5; f = mix(f, line, band(.44, .70)*(np.abs(y-.12-st*.62) < .07)); f = mix(f, line*.8, band(.44, .70)*((np.abs(z-.5)+np.abs(y-.72)) < .14))
        for y0 in (.40, .73, .80): f = mix(f, line, band(y0, y0+.022))
        d = np.abs((a*8) % 1-.5)*2; f = mix(f, line, band(.25, .37)*(d < (v-.25)/.12)*.9)
    elif w.pattern == 'comb':
        wave = .035*np.sin(2*math.pi*a*3); q = np.abs(((v-.50-wave)/.026) % 1-.5)*2; k = band(.40, .74)*ease(np.abs(v-.57-wave), .13, .11)*(1-ease(q, .30, .62)); f = mix(f, lin(w.belt), band(.40, .74)*.55); f = mix(f, line, .75*k); h = h-.0016*k
        for y0 in (.385, .75, .84): k = band(y0, y0+.018); f = f*(1-.45*k)[..., None]; h = h-.0015*k
    else:
        c = np.sqrt(np.clip(1-(((v*t+.004*big)/.034) % 1*2-1)**2, 0, 1)); f = f*(.62+.42*c)[..., None]; h = h+.0045*c; k = ease(fine+.6*mid, .9, 1.8); f = mix(f, lin(w.belt), .5*k)
        run = ease(v+.10*mid+.05*np.sin(2*math.pi*u*4), .72, .80); f = mix(f, line*(1+.2*mid)[..., None], .85*run); k = run          # a glaze poured over the shoulder
    chip = ease(noise(s, 8, 120, 1., shape=big.shape), 2.05-.3*w.chips, 2.25-.3*w.chips); f = mix(f, lin(w.foot)*1.25, chip); shine = w.glaze*(1-chip)*ease(v, .1, .16)
    if w.pattern == 'coil': shine = shine*(.15+.85*run)
    return f, h-.0012*chip, shine+.1


def _heap(kind, T, W, q, r, big, mid, fine):
    n, size, long, cols, shine = kind; z = np.zeros((T, W), 'f4'); f = np.broadcast_to(lin(cols[0])*(.62 if n > 1000 else .22), (T, W, 3)).copy()
    if not n: return lin(cols[0])*(1+.10*fine+.12*mid)[..., None], .8*(.004*fine+.006*mid), shine
    for _ in range(n):          # many small things, each a round of its own, the higher hiding the lower
        x, y, th, lift, a = r.uniform(0, W), r.uniform(0, T), r.uniform(0, math.pi), r.uniform(0, .6)*size, size*r.uniform(.8, 1.15); rad = int(a*q)+2; l0, l1, m0, m1 = max(0, int(x)-rad), min(W, int(x)+rad+1), max(0, int(y)-rad), min(T, int(y)+rad+1)
        Y, X = np.mgrid[m0:m1, l0:l1]; X = (X-x)/q/a; Y = (Y-y)/q/a; U = X*math.cos(th)+Y*math.sin(th); V = (-X*math.sin(th)+Y*math.cos(th))/long; leaf = .3 < long < .4
        if leaf: V = V/np.clip(1-np.abs(U)*.55, .3, 1)
        d = 1-U**2-V**2; z1 = lift+size*long*.8*np.sqrt(np.clip(d, 0, 1)); see = (d > 0) & (z1 > z[m0:m1, l0:l1]); col = lin(cols[int(r.integers(len(cols)))])*r.uniform(.75, 1.2); tone = .45+.55*np.sqrt(np.clip(d, 0, 1))
        if leaf: tone = tone*(1-.35*(np.abs(V) < .12))
        if long == 1.: t = ease(U+.3*V, -.2, .6)[..., None]; col = col*(1-t*np.array([.04, .32, .28]))          # a fruit has a riper cheek
        z[m0:m1, l0:l1][see] = z1[see]; f[m0:m1, l0:l1][see] = (np.broadcast_to(col, (*see.shape, 3))*tone[..., None])[see]
    return f*(.35+.65*ease(z-gaussian_filter(z, 9), -.35*size, .25*size))[..., None]*1.35, z*.8, shine


def _skin(kind, T, W, r, mid, fine):
    """Six pieces' skins, one above another, each to be laid over one thing from above."""
    n, size, long, cols, shine = kind; f, h = np.zeros((T, W, 3), 'f4'), np.zeros((T, W), 'f4')
    for i in range(6):
        a, b = round(i*T/6), round((i+1)*T/6); Y, X = np.meshgrid(np.linspace(-1, 1, b-a), np.linspace(-1, 1, W), indexing='ij'); q = np.s_[a:b]; c = lin(cols[i % len(cols)])*r.uniform(.85, 1.15); k = 1+.10*mid[q]+.08*fine[q]; z = .0001*fine[q]
        if .3 < long < .4: vein = np.minimum(np.abs(Y)/.10, np.abs((X*3+np.abs(Y)*2.2) % 1-.5)/.10); g = 1-np.clip(vein, 0, 1); k = k*(1+.30*g); z = z-.0004*g          # a midrib and its veins
        elif long < .7: g = ease(np.abs((X*4+.35*mid[q]) % 1-.5), .10, .02)*ease(noise(i+7, 3, 12, 1., shape=(b-a, W)), -.4, .6); k = k*(1-.38*g); z = z-.0005*g          # the rings of a root
        elif long < 1.: k = k*(1-.22*ease(mid[q]+.5*fine[q], .9, 1.6))
        t = ease(X+.3*Y+.25*mid[q], -.2, .7)[..., None] if long == 1. else 0.; f[q] = (c*(1-t*np.array([.04, .32, .28])))*k[..., None]; h[q] = z
    return f*(1.1 if long < 1 else 1.), h, shine


def goods(look=Goods(), n=1024):
    s, S = look.seed*1000+7100, (n, n); c, h, g = np.zeros((n, n, 3), 'f4'), np.zeros(S, 'f4'), np.full(S, .1, 'f4'); r = np.random.default_rng(s); big, mid, fine = noise(s+1, 1, 8, 1.4, shape=S), noise(s+2, 5, 40, 1., shape=S), noise(s+3, 40, n//2, .3, shape=S); y0 = 0.
    x = (np.arange(n, dtype='f4')+.5)[None]/n*METRES
    for k, t in ROWS.items():
        i0, i1 = round(y0/METRES*n), round((y0+t)/METRES*n); y0 += t; q = np.s_[i0:i1]; u = np.broadcast_to(x, (i1-i0, n)); v = np.broadcast_to(1-(np.arange(i1-i0, dtype='f4')[:, None]+.5)/(i1-i0), u.shape); b, m, e = big[q], mid[q], fine[q]
        if k[:4] == 'ware': c[q], h[q], g[q] = _pot(look.wares[int(k[4]) % len(look.wares)], u, v, t, b, m, e, s+10+int(k[4]), r)
        elif k == 'sack':
            w = .45*gaussian_filter(r.normal(0, 1, u.shape), (6, .5), mode='wrap')*4+.45*gaussian_filter(r.normal(0, 1, u.shape), (.5, 6), mode='wrap')*4; fold = np.sin(2*math.pi*u*7+1.6*b+2.*np.sin(2*math.pi*u*1.5))*ease(v, .45, .95)+.5*noise(s+4, 2, 10, 1.4, shape=S)[q]; h[q] = .0006*w+.012*fold; f = lin(look.sack)*((1+.07*w+.12*m+.10*b+.06*e+.17*fold)*(.62+.38*ease(v, .0, .25)))[..., None]
            if look.mark: M, Y = np.abs((u % 1.)-.5), np.abs((v-.44)*t); st = (np.floor(M/.010)+np.floor(Y/.010))*.010; ink = ((st < .115) & (st > .085)) | (st < .035) | ((Y > .118) & (Y < .128) & (M < .13)); f = mix(f, lin(look.mark), .72*ink*ease(e+m, -1.5, .5))          # a stepped diamond
            c[q] = f
        else:
            for name, (a, _, d, _) in heaps(look).items(): s0 = round((a-SKIN-.004)*n); j = np.s_[i0:i1, s0:round(a*n)]; kind = look.more.get(name) or HEAPS[name]; c[j], h[j], g[j] = _skin(kind, i1-i0, c[j].shape[1], r, mid[j], fine[j]); j = np.s_[i0:i1, round(a*n):round((d+.004)*n)]; c[j], h[j], g[j] = _heap(kind, i1-i0, c[j].shape[1], n/METRES, r, big[j], mid[j], fine[j])
    if look.age: grey = c.mean(-1, keepdims=True)*np.array((1.04, 1., .92), 'f4'); c = mix(c, grey*.85, np.clip(look.age*(.8+.4*big), 0, .9))
    return np.clip(c, 0, 1).astype('f4'), h.astype('f4'), np.clip(g, 0, 1).astype('f4'), METRES
