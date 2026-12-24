"""Thorn's shared sheets, painted by rule: colour, height to normal, specular in the normal's alpha.

python paint.py OUT [names]. 1024 or 2048 square, a few seconds on four cores. Arrays are y up.
"""
import math, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree
import skins

N = 1024
R = lambda s: np.random.default_rng(abs(hash(('thorn', s))) % 2**32 if isinstance(s, int) else sum(map(ord, s)))
yy, xx = np.mgrid[0:N, 0:N]/N


def noise(seed, lo=2, beta=1.8, hi=400, ax=1., ay=1.):
    """Periodic noise, 0..1, coarsest wave `lo` a sheet."""
    r = R(seed); f = np.fft.fftn(r.standard_normal((N, N))); kx = np.fft.fftfreq(N, 1/N)[None]*ay; ky = np.fft.fftfreq(N, 1/N)[:, None]*ax; k = np.hypot(kx, ky); a = np.where((k >= lo) & (k < hi), 1/np.maximum(k, 1)**beta, 0); z = np.real(np.fft.ifftn(f*a)); z = (z-z.mean())/z.std(); return np.clip(.5+z/5, 0, 1).astype(float)


C = lambda *v: np.array(v, float)/255
mix = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))


def flat(c): return np.broadcast_to(np.asarray(c, float), (N, N, 3)).copy()


def courses(seed, rows, widths, joint=.004, jit=.0):
    """Bonded blocks: id map, distance to joint in sheet units, local u,v."""
    r = R(seed); idm = np.zeros((N, N), int); d = np.zeros((N, N)); U = np.zeros((N, N)); V = np.zeros((N, N)); n = 1; y0 = 0.
    hs = r.uniform(.8, 1.2, rows); hs = hs/hs.sum(); wob = (noise(seed+'w', 3, 2., 40)-.5)*jit
    Y = (yy+wob) % 1; X0 = (xx+(noise(seed+'v', 3, 2., 40)-.5)*jit) % 1
    for h in hs:
        k = max(2, round(1/r.uniform(*widths))); w = r.uniform(.72, 1.28, k); e = np.r_[0, np.cumsum(w/w.sum())]; off = r.random(); m = (Y >= y0) & (Y < y0+h); X = (X0[m]+off) % 1; i = np.clip(np.searchsorted(e, X, 'right')-1, 0, k-1); a, b = e[i], e[i+1]; v = Y[m]-y0
        idm[m] = n+i; d[m] = np.minimum(np.minimum(X-a, b-X), np.minimum(v, h-v)); U[m] = (X-a)/(b-a); V[m] = v/h; n += k; y0 += h
    return idm, d, U, V


def cells(seed, n, relax=2, metric=(1, 1)):
    r = R(seed); P = r.random((n, 2))
    for _ in range(relax):
        q = r.random((n*40, 2)); T = tile9(P); i = cKDTree(T*metric).query(q*metric)[1]; idx, sh_ = i % n, np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])[i//n]; v = q-sh_; S = np.zeros((n, 2)); c = np.bincount(idx, minlength=n)[:, None]; np.add.at(S, idx, v); P = np.where(c > 0, S/np.maximum(c, 1), P) % 1
    w = np.stack([noise(seed+'a', 4, 1.9, 90), noise(seed+'b', 4, 1.9, 90)], -1)-.5; Q = np.stack([xx, yy], -1)+w*.03
    dd, i = cKDTree(tile9(P)*metric).query(Q.reshape(-1, 2)*metric, k=2); return (i[:, 0] % n).reshape(N, N), ((dd[:, 1]-dd[:, 0])/2).reshape(N, N)


def tile9(P): return np.concatenate([P+[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])


def per(idm, seed, lo, hi): v = R(seed).uniform(lo, hi, idm.max()+1); return v[idm]


def normal(h, strength, wrap=True):
    """h in metres-ish units over the sheet; strength scales slope."""
    if wrap: gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/2; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/2
    else: gy, gx = np.gradient(h)
    n = np.stack([-gx*strength, -gy*strength, np.ones_like(h)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)


KIND = dict(glyph='stone', thatch='fibre', weave='fibre', bark='wood')          # older painters that end in the shared `develop`


def save(out, k, col, h, strength, spec, alpha=None, wrap=True, glow=None):
    """Red right, green up in the preview; the exporter flips green for the game."""
    q = N/1024
    if k in KIND:          # slopes were painted in texels: say them in metres, then bring the sheet to Skyrim's depth
        import skins; m = skins.SKINS[k][0]; col = np.asarray(col, 'f4'); lin = np.where(col <= .04045, col/12.92, ((col+.055)/1.055)**2.4); c, h2, spec = field.develop(lin.astype('f4'), (h*strength*q*m/N).astype('f4'), np.clip(np.broadcast_to(spec, h.shape), 0, 1).astype('f4'), m, KIND[k], .8); h = h2/(strength*q*m/N); col = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
    n = normal(h, strength*q, wrap)*.5+.5; cav = np.clip(1+(h-gaussian_filter(h, 9*q, mode='wrap' if wrap else 'nearest'))*strength*.10, .72, 1.18); c = np.clip(col*cav[..., None], 0, 1); im = np.dstack([c, alpha]) if alpha is not None else c
    Image.fromarray((im[::-1]*255+.5).astype('u1')).save(out/f'{k}.png', compress_level=1); Image.fromarray((np.dstack([n, np.clip(spec, 0, 1)])[::-1]*255+.5).astype('u1')).save(out/f'{k}_n.png', compress_level=1)
    if glow is not None: Image.fromarray((np.clip(glow, 0, 1)[::-1]*255).astype('u1')).save(out/f'{k}_g.png', compress_level=1)


# ---------------------------------------------------------------- walls, ground and timber, by the shared recipes
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'kits/core'))
from sheets import roof as roofs, cloth as cloths, field, masonry, stone, metal as metals, wood as woods          # noqa: E402


def keep(o, k, c, h, shine, metres, tone, sat=1., kind=None, depth=1., alpha=None):
    """Write a shared recipe's sheet in Thorn's own colour. Its arrays run down the picture, ours run up."""
    if kind: c, h, shine = field.develop(np.clip(c, 0, 1).astype('f4'), h.astype('f4'), np.broadcast_to(np.asarray(shine, 'f4'), h.shape), metres, kind, depth)          # a sheet mixed here ends as the shared ones do
    c = np.clip(c, 0, 1); g = c.mean(-1, keepdims=True); c = g+(c-g)*sat; c = c*(np.array(tone)/c.mean((0, 1))); c = np.clip(np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055), 0, 1)
    n = field.normal(h.astype('f4'), metres)*.5+.5; a = np.clip(np.broadcast_to(shine, h.shape), 0, 1)
    Image.fromarray(((np.dstack([c, alpha]) if alpha is not None else c)*255+.5).astype('u1')).save(o/f'{k}.png', compress_level=1); Image.fromarray((np.dstack([n, a])*255+.5).astype('u1')).save(o/f'{k}_n.png', compress_level=1)


def plaster(o):
    """Limewash painted as a wall by the shared recipe: rain at its top, damp at its foot, old coats, cracks. lime.py lays it."""
    from sheets.plaster import Plaster, plaster as shared
    c, h, s, m = shared(Plaster(base=(224, 198, 154), under=(204, 174, 130), washes=(((214, 168, 116), .5),), beneathcolour=(186, 164, 130), joint=(128, 108, 80), grain='white_plaster_rough_01', brush=.6, trowel=.6, flaked=.045, fallen=.003, cracks=.4, runs=.5, damp=.5, grime=(110, 92, 66), depth=.8, seed=4))[:4]
    keep(o, 'plaster', c, h, s, m, (.60, .49, .345))


def _blocks(seed, second, *a, **k):
    """Coursed stone with some blocks from a second bed of the quarry, open joints packed with lime and earth."""
    ident, count, edge, bed, det, h, tone, g = stone._masonry(seed, *a, **k); c = stone._stone(seed+20, det, tone, .3); pick = (g.random(count) < .34)[ident]*g.uniform(.4, 1., count)[ident]; lum = c.mean(-1, keepdims=True)
    c = field.mix(c, lum*np.array(second, 'f4')*3, pick); rub = field.ease(field.cavity(h, 5), .25, 1)*field.ease(edge, 4, 14); c = field.mix(c, c*1.4, .4*rub); packed = 1-field.ease(edge, 0, 9)
    return field.mix(c, np.array([.115, .092, .066], 'f4')*(1+.3*field.noise(seed+9, 30, 300, .8)[..., None]), .72*packed), h, rub, edge, g, count, ident


def ashlar(o):
    """Dressed stone in uneven courses, some blocks split, dark deep joints; warm buff with a little brown and grey."""
    c, h, sh_, m = masonry.stone(masonry.Stone(base=(190, 164, 126), pale=(214, 194, 158), joint=(88, 74, 56), others=(((166, 136, 102), .16), ((154, 148, 134), .12)), grain='rock_01', high=(.24, .46), long=(.40, 1.05), split=.16, chips=.7, tool='margin', tooled=.4, vary=.6, deep=.015, proud=.007, tilt=.003, corner=.014, crooked=.005, gap=.011, pits=.4, belly=.006, stain=.6, runs=0, rough=.0022, seed=2)); keep(o, 'ashlar', c, h, sh_, m, (.262, .205, .142))


def rubble(o):
    c, h, rub, *_ = _blocks(1301, (.345, .335, .32), (110, 210), (150, 380), 'quarry_wall', joint=11, lift=.018, proud=.013, tilt=.008, rough=.0045, warp=7, corner=30); keep(o, 'rubble', c, h, .08+.05*rub, 3., (.185, .163, .137), .8, 'stone')


def flags(o):
    c, h, rub, edge, *_ = _blocks(1401, (.345, .333, .322), (250, 440), (300, 700), 'rock_08', joint=5, lift=.007, proud=.0025, tilt=.0022, rough=.0011, warp=4.5, corner=26); worn = field.ease(field.noise(1433, 2, 12), -.6, 1.1)*field.ease(edge, 6, 60)
    keep(o, 'flags', c*(1+.12*worn)[..., None], h, .22+.38*worn, 4., (.240, .195, .148), .85, 'stone', .45)


def setts(o):
    c, h, rub, edge, *_ = _blocks(1501, (.345, .333, .322), (84, 132), (120, 270), 'rock_08', joint=9, lift=.014, proud=.006, tilt=.006, rough=.0016, warp=4, corner=26); keep(o, 'setts', c, h, .2+.3*field.ease(edge, 6, 30), 3., (.205, .167, .126), .85, 'stone', .8)


def wood(o):
    """Eight sawn boards; the grain runs along U, so along every post, beam and rail."""
    c, h, s, m = woods.timber(woods.Wood(base=(112, 74, 48), grey=.10, wear=.45, checks=.55, knots=4., joints=False, seed=12), n=1024, table={f'board{i}': .25 for i in range(8)}); keep(o, 'wood', c, h, s, m, (.128, .072, .040))


def keyblock(u, v, k):
    """Stepped square spiral, 1 raised."""
    x, y = np.abs(u-.5)*2, np.abs(v-.5)*2; r = np.maximum(x, y); a = ((r*3.2+.12*k) % 1 < .62)*(r < .84); gap = ((u > .5) & (np.abs(v-.5) < .11) & (r > .28)); return np.where(gap, 0., a)


def glyph(o):
    idm, d, U, V = courses('gl', 7, (.16, .27), jit=.006); f, g = noise('g1', 24, .8), noise('g2', 3, 1.5); pick = per(idm, 'gp', 0, 1); carve = np.where(pick > .62, keyblock(U, V, 0), np.where(pick > .5, ((V*3 % 1) > .3)*((U*4+np.floor(V*3)*.5) % 1 > .22), 1.)); carve = gaussian_filter(carve.astype(float), 1.6)
    c = flat(C(112, 106, 92))*per(idm, 'gc', .74, 1.15)[..., None]; c = mix(c, C(134, 112, 84), per(idm, 'gd', 0, .45)); c = c*(.62+.38*carve)[..., None]; moss = ss(.55, .70, g+.12*(1-carve)+.06*(f-.5)); c = mix(c, C(92, 104, 46), moss*.72); c = mix(c, C(40, 36, 30), 1-ss(.001, .007, d)); c *= (1+.25*(f-.5))[..., None]
    save(o, 'glyph', c, ss(0, .014, d)*.22+carve*.13+.07*f+moss*.03, 17., .4*(1-moss)*(.5+.5*f)+.08)


def rows(o, k, n, m, base, alt, dark, spec, strength):
    """Half-round tiles in n columns and m overlapping rows."""
    u = xx*n; v = yy*m; ci, ri = np.floor(u).astype(int), np.floor(v).astype(int); idm = ci+n*(ri % m); fu, fv = u % 1, v % 1; r = R(k); jit = r.uniform(-.06, .06, n*m+1)[idm]; arch = np.sqrt(np.clip(1-((fu-.5)*2.05)**2, 0, 1)); lip = 1-ss(.0, .10, fv+jit); f, g = noise(k+'1', 20, .9), noise(k+'2', 3, 1.6)
    c = flat(base)*r.uniform(.72, 1.18, n*m+1)[idm][..., None]; c = mix(c, alt, r.uniform(0, .7, n*m+1)[idm]); c = c*(.42+.58*arch)[..., None]*(1-.42*np.exp(-((fv+jit)/.05)**2))[..., None]; c = mix(c, dark, ss(.56, .74, g)*.5); c *= (1+.22*(f-.5))[..., None]
    save(o, k, c, arch*.42+(1-fv)*.24+.03*f, strength, spec*(.5+.5*arch)*(1-.5*ss(.56, .74, g)))


def tile(o):
    """Fired barrel tiles in the shared recipe: 12 across and 8 down a 2.4 m repeat."""
    c, h, s, _ = roofs.roof(roofs.Roof(base=(170, 88, 56), others=(((146, 72, 50), .3), ((184, 112, 74), .22)), across=12, down=8, vary=.34, moss=.22, grime=.55, broken=.12, askew=.4, seed=2), n=N); keep(o, 'tile', c, h, s*.45, 2.4, (.34, .135, .066))


def glaze(o):
    """The same tile glazed: sea blue, with a few teal and violet firings and biscuit showing where the glass has gone."""
    c, h, s, _ = roofs.roof(roofs.Roof(base=(46, 88, 122), others=(((40, 106, 120), .34), ((58, 72, 118), .18)), across=12, down=8, glaze=.9, vary=.3, moss=.05, broken=.06, askew=.25, grime=.4, seed=3), n=N); keep(o, 'glaze', c, h, s, 2.4, tuple(c.mean((0, 1))))


def worn(o):
    """Where the lime has fallen: the rubble of the wall behind it, cut out along the broken edge of the coat. Cells in skins.WORN."""
    from sheets.field import noise as fn, ease
    c, h, s, m = masonry.stone(masonry.Stone(base=(158, 138, 108), pale=(196, 176, 142), others=(((128, 112, 92), .3), ((174, 138, 98), .22)), joint=(140, 122, 94), grain='quarry_wall', high=(.12, .25), long=(.18, .5), flush=.35, gap=.02, deep=.018, corner=.03, chips=.6, vary=.55, seed=6), n=N)
    q = N/4.; y, x = np.mgrid[0:N, 0:N].astype('f4'); X = (x+.5)/q; Y = 4-(y+.5)/q; wob = .10*fn(6101, 3, 12, 1.2)+.030*fn(6102, 12, 45, 1.2)-.030*np.abs(fn(6105, 14, 60, 1.))+.012*np.abs(fn(6106, 30, 120, 1.))+.005*fn(6103, 60, 300, .5); D = np.full((N, N), -1., 'f4'); r = np.random.default_rng(61)          # lime snaps: corners and short straight breaks, no soft curves
    def cell_(k): u0, v0, u1, v1 = skins.WORN[k]; return (X >= u0*4) & (X < u1*4) & (Y >= v0*4) & (Y < v1*4), X-u0*4, Y-v0*4, (u1-u0)*4, (v1-v0)*4
    for k in skins.WORN:
        M, a, b, w, t = cell_(k)
        if k == 'foot': d = t*.52-b+1.5*wob          # gone from the ground up, tiles along the wall
        elif k == 'head': d = b-t*.62+.8*wob
        elif k.startswith('corner'): e = w*(.50+.26*np.sin(b*2.1+(k == 'corner2')*2)); d = np.minimum(e-a+1.3*wob, np.minimum(b, t-b)*1.0-.16+.9*wob)
        else: d = (1-np.hypot((a-w/2)/(w*.36), (b-t/2)/(t*.34)))*min(w, t)*.42+1.*wob
        side = np.minimum(np.minimum(a, w-a), np.minimum(b, t-b))-.012          # nothing runs out of its cell
        if k == 'foot': side = t-b-.012
        if k == 'head': side = b-.012
        if k.startswith('corner'): side = np.minimum(w-a, np.minimum(b, t-b))-.012
        D = np.where(M, np.minimum(d, side), D)
    lip = 1-ease(D, .006, .012); under_ = .030+.026*fn(6107, 6, 40, 1.)+.010*np.abs(fn(6108, 40, 160, .8)); base = (1-ease(D, under_, under_+.007))*(1-lip); inner = ease(D-np.maximum(under_, 0), .0, .10)          # the white coat's broken edge, the brown coat under it, then the stone
    up = np.roll(D, int(.035*q), 0); under = 1-ease(up, .0, .05)      # shade under the upper edge
    grit = fn(6109, 120, 700, .2); lime = np.array([.60, .49, .345], 'f4')*1.12; brown = np.array([.335, .235, .150], 'f4'); c = c*(.66+.34*inner)[..., None]*(1-.42*under*(1-lip))[..., None]
    thin = ease(fn(6104, 6, 60, .8)+.45*grit-1.35-1.2*inner, .0, .35)*(1-lip)*(1-base); c = field.mix(c, brown*1.25, .6*thin)          # what is left of the brown coat in the hollows of the stone
    c = field.mix(c, brown*(1+.16*grit+.10*fn(6110, 10, 60, 1.))[..., None]*(1-.35*under*(1-lip))[..., None], base); c = field.mix(c, lime*(1+.03*grit)[..., None], lip)
    h = h*.8+.012*base+.0012*grit*base+.026*lip; near = distance_transform_edt(D < -.01, return_distances=False, return_indices=True); keep(o, 'worn', c[near[0], near[1]], h[near[0], near[1]], .06, m, (.47, .385, .275), alpha=(D > 0).astype('f4'))


def wares(o):
    """What Thorn sells and carries, on one sheet: boards, wicker, sacking, rope and iron, two glazed potteries, dyed bolts, a rug, and fourteen heaps from above."""
    from sheets.field import noise as fn, ease
    lin = lambda q: (lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4).astype('f4'))(np.asarray(q, float)/255); c = np.zeros((N, N, 3), 'f4'); h = np.zeros((N, N), 'f4'); s = np.full((N, N), .1, 'f4'); r = np.random.default_rng(71)
    def row(k): a, b = skins.WARES[k]; i0, i1 = round((1-b)*N), round((1-a)*N); return np.s_[i0:i1], np.broadcast_to((np.arange(N)+.5)[None]/N*4, (i1-i0, N)).astype('f4'), np.broadcast_to((1-(np.arange(i1-i0)+.5)/(i1-i0))[:, None], (i1-i0, N)).astype('f4'), (b-a)*4          # u in metres, v from 0 at the foot to 1 at the top
    big, mid, fine = fn(7101, 2, 16, 1.4), fn(7102, 10, 80, 1.), fn(7103, 80, 500, .3)
    # boards: from the shared timber recipe
    wc, wh, ws, _ = woods.timber(woods.Wood(base=(122, 86, 56), grey=.18, wear=.28, checks=.35, knots=4., joints=False, seed=21), n=1024, table={f'board{i}': .25 for i in range(8)}); g, u, v, t = row('boards'); n = g.stop-g.start; k = min(n, 1024); q = lambda a: np.concatenate([a[:k]]*2, 1); c[g][:k], h[g][:k], s[g][:k] = q(wc), q(wh), q(ws); c[g][k:] = c[g][k-1:k]
    # wicker: withies over and under upright rods
    g, u, v, t = row('wicker'); a, b = u/.05, v*t/.018; j = np.floor(b).astype(int); over = np.sin(math.pi*(a+(j % 2))); lay = np.sqrt(np.clip(1-((b % 1)*2-1)**2, 0, 1)); tone = np.random.default_rng(5).uniform(.7, 1.2, 64)[j % 64]
    h[g] = .006*lay*(.6+.4*over); c[g] = lin((178, 132, 78))*(tone*(.42+.58*lay)*(.75+.25*over)*(1+.10*mid[g]))[..., None]; c[g] = field.mix(c[g], lin((108, 70, 40)), ease(over, .8, 1)*0+(np.isin(j % 12, (4, 5)))*.75)
    # sacking: a coarse weave with a stitched seam and a stencilled mark of the counted house
    g, u, v, t = row('sack'); w = .5*np.sin(2*math.pi*u/.008)+.5*np.sin(2*math.pi*v*t/.008); fold = np.sin(2*math.pi*u*7+1.6*big[g]+2.*np.sin(u*9))*ease(v, .45, .95)+.5*fn(7104, 3, 20, 1.4)[g]; h[g] = .0009*w+.012*fold; c[g] = lin((168, 140, 98))*(1+.07*w+.12*mid[g]+.10*big[g]+.06*fine[g]+.17*fold)[..., None]*(.62+.38*ease(v, .0, .25))[..., None]
    m = np.abs((u % 1.)-.5); y_ = np.abs((v-.44)*t); st = (np.floor(m/.010)+np.floor(y_/.010))*.010; ink = ((st < .115) & (st > .085)) | (st < .035) | ((y_ > .118) & (y_ < .128) & (m < .13)); c[g] = field.mix(c[g], lin((74, 48, 40)), .72*ink*ease(fine[g]+mid[g], -1.5, .5))          # the stencil: a stepped diamond, a counted house's mark
    # rope: strands laid slantwise
    g, u, v, t = row('rope'); b = v*t/.028; p_ = (u/.05+(b % 1)*.8) % 1; round_ = np.sqrt(np.clip(1-((b % 1)*2-1)**2, 0, 1)); h[g] = .010*round_*(.7+.3*np.sin(math.pi*p_)); c[g] = lin((170, 140, 92))*((.35+.65*round_)*(.55+.45*np.sin(math.pi*p_)))[..., None]*(1+.12*mid[g])[..., None]
    g, u, v, t = row('iron'); c[g] = lin((62, 56, 50))*(1+.25*mid[g]+.2*fine[g])[..., None]; c[g] = field.mix(c[g], lin((112, 62, 34)), .5*ease(mid[g], .3, 1.4)); s[g] = .35; h[g] = .001*mid[g]
    # two potteries; the pattern runs four times round the sheet, so any jar of a metre and more round shows it whole
    for k_, base, alt, line, foot in (('sea', (30, 66, 108), (24, 108, 116), (222, 176, 92), (150, 92, 60)), ('earth', (158, 84, 50), (118, 52, 38), (232, 204, 150), (92, 110, 106))):
        g, u, v, t = row(k_); a = (u*2) % 1; f = lin(base)*(1+.16*mid[g]+.14*big[g])[..., None]; f = field.mix(f, lin(foot)*(1+.2*mid[g])[..., None], ease(v, .15, .10)); band_ = lambda lo, hi: ease(v, lo, lo+.012)*(1-ease(v, hi-.012, hi)); f = field.mix(f, lin(alt), band_(.42, .72))
        z = np.abs((a*3) % 1-.5)*2; y_ = (v-.42)/.30; st = np.floor(z*5)/5; f = field.mix(f, lin(line), band_(.44, .70)*(np.abs(y_-.12-st*.62) < .07)); f = field.mix(f, lin(line)*.8, band_(.44, .70)*((np.abs(z-.5)+np.abs(y_-(.72 if k_ == 'sea' else .25))*1.0) < .14))
        for y0 in (.40, .73, .80): f = field.mix(f, lin(line), band_(y0, y0+.022))
        d_ = np.abs((a*8) % 1-.5)*2; f = field.mix(f, lin(line), band_(.25, .37)*(d_ < (v-.25)/.12)*.9); chip = ease(fn(7110+len(k_), 8, 120, 1.)[g], 1.75, 1.95); f = field.mix(f, lin((176, 134, 98)), chip); thr = .0008*np.sin(2*math.pi*v*46); c[g] = f; h[g] = thr+.002*big[g]-.0012*chip; s[g] = .75*(1-chip)*ease(v, .1, .16)+.1
    # bolts: eight dyed cloths, each half a metre of the row, folds across it
    g, u, v, t = row('bolts'); i = np.floor(u*2).astype(int) % 8; dye = lin([(122, 30, 48), (38, 52, 112), (198, 136, 50), (40, 98, 92), (168, 72, 40), (104, 58, 104), (206, 188, 150), (84, 104, 52)])[i]; sec = lin([(210, 164, 84), (208, 172, 104), (110, 36, 40), (222, 198, 140), (226, 188, 116), (214, 172, 108), (128, 44, 48), (218, 190, 110)])[i]; a = (u*2) % 1; f = dye
    z = np.abs((a*6) % 1-.5)*2; f = np.where(((np.abs(v-.5) < .16) & (np.floor(z*4)/4 > np.abs(v-.5)*5))[..., None], sec, f); f = np.where(((np.abs(v-.24) < .02) | (np.abs(v-.76) < .02))[..., None], sec, f); fold = np.sin(2*math.pi*v*5+.6*mid[g]); h[g] = .005*fold; c[g] = f*(.82+.18*fold+.05*fine[g])[..., None]
    g, u, v, t = row('rug'); a = (u) % 1; z = np.abs((a*4) % 1-.5)*2; dia = np.floor(z*6)/6+np.abs(v-.5)*1.7; f = np.broadcast_to(lin((116, 34, 40)), (*u.shape, 3)).copy(); f[dia < .85] = lin((34, 48, 92)); f[dia < .62] = lin((204, 150, 76)); f[dia < .42] = lin((116, 34, 40)); f[dia < .2] = lin((214, 190, 140)); e_ = np.minimum(v, 1-v)*t; f[e_ < .05] = lin((204, 150, 76)); f[e_ < .035] = lin((40, 30, 36)); w = np.sin(2*math.pi*u/.012)*np.sin(2*math.pi*v*t/.012); h[g] = .0015*w; c[g] = f*(1+.10*w+.10*mid[g]+.06*fine[g])[..., None]
    # heaps: many small things, each a round of its own, the higher hiding the lower
    LOOK = dict(peach=(230, .034, 1., [(222, 128, 62), (206, 84, 56), (232, 168, 84)], .3), plum=(330, .027, 1., [(104, 34, 62), (132, 44, 58), (76, 32, 66)], .45), gourd=(60, .070, .8, [(198, 156, 66), (120, 128, 58), (206, 116, 48)], .25), greens=(420, .060, .34, [(74, 112, 48), (104, 138, 62), (54, 90, 44)], .15), roots=(170, .062, .42, [(150, 104, 72), (176, 128, 92), (122, 84, 66)], .08),
                stone=(0, 0, 0, [(150, 140, 122)], .05), shell=(260, .034, .8, [(214, 192, 164), (186, 152, 130), (232, 218, 196)], .4), rice=(5200, .0085, .42, [(222, 196, 138), (206, 174, 112), (234, 214, 164)], .1), saffron=(0, 0, 0, [(216, 142, 34)], .05), madder=(0, 0, 0, [(164, 48, 30)], .05), indigo=(0, 0, 0, [(40, 48, 118)], .05), salt=(900, .016, .9, [(226, 220, 208), (206, 200, 192), (238, 234, 226)], .5), coal=(320, .036, .75, [(34, 32, 32), (48, 46, 46), (26, 26, 28)], .3), petals=(900, .022, .6, [(206, 58, 112), (226, 110, 150), (222, 176, 88)], .1))
    for k_, (n, R_, asp, cols, sh_) in LOOK.items():
        u0, v0, u1, v1 = skins.HEAPS[k_]; j0, j1 = round(u0*N), round(u1*N); i0, i1 = round((1-v1)*N), round((1-v0)*N); W, T = j1-j0, i1-i0; z = np.zeros((T, W), 'f4'); f = np.broadcast_to(lin(cols[0])*(.62 if k_ in ('salt', 'rice') else .22), (T, W, 3)).copy(); q = N/4
        if not n: z = .004*fn(7120+j0, 60, 400, .4)[i0:i1, j0:j1]+.006*mid[i0:i1, j0:j1]; f = lin(cols[0])*(1+.10*fine[i0:i1, j0:j1]+.12*mid[i0:i1, j0:j1])[..., None]
        if k_ == 'stone':          # one dressed stone: tooled in slanting strokes, pitted, its edges knocked and pale
            X, Y = np.meshgrid((np.arange(W)+.5)/W, (np.arange(T)+.5)/T); e_ = np.minimum(np.minimum(X, 1-X), np.minimum(Y, 1-Y))+.012*mid[i0:i1, j0:j1]; pit = ease(fn(7140, 60, 240, .6)[i0:i1, j0:j1], 1.2, 2.); tool = np.sin(2*math.pi*(X*15+Y*9+.35*mid[i0:i1, j0:j1]))*ease(big[i0:i1, j0:j1]+.4*mid[i0:i1, j0:j1], -.6, .6); z = .0022*tool-.006*pit+.004*mid[i0:i1, j0:j1]-.012*(1-ease(e_, 0, .06)); f = f*(1+.10*tool-.45*pit+.10*big[i0:i1, j0:j1]+.22*(1-ease(e_, .0, .05)))[..., None]*np.array([1., .985, .95])
        for _ in range(n):
            x_, y_, th, lift, a_ = r.uniform(0, W), r.uniform(0, T), r.uniform(0, math.pi), r.uniform(0, .6)*R_, R_*r.uniform(.8, 1.15); rad = int(a_*q)+2; l0, l1, m0, m1 = max(0, int(x_)-rad), min(W, int(x_)+rad+1), max(0, int(y_)-rad), min(T, int(y_)+rad+1)
            if l1 <= l0 or m1 <= m0: continue
            Y, X = np.mgrid[m0:m1, l0:l1]; X = (X-x_)/q/a_; Y = (Y-y_)/q/a_; U = X*math.cos(th)+Y*math.sin(th); V = (-X*math.sin(th)+Y*math.cos(th))/asp
            if k_ == 'fish': V = V/np.clip(1-np.abs(U+.15)**2.2*.9+(U > .72)*.9, .12, 1.3)
            if k_ == 'greens': V = V/np.clip(1-np.abs(U)*.55, .3, 1)
            d_ = 1-U**2-V**2; z1 = lift+R_*asp*.8*np.sqrt(np.clip(d_, 0, 1)); see = (d_ > 0) & (z1 > z[m0:m1, l0:l1]); col = lin(cols[int(r.integers(len(cols)))])*r.uniform(.75, 1.2); tone = (.45+.55*np.sqrt(np.clip(d_, 0, 1)))
            if k_ in ('greens',): tone = tone*(1-.35*(np.abs(V) < .12))
            if k_ == 'fish': tone = tone*np.where(V > .1, 1.25, .72); 
            if k_ == 'peach': col = col*np.where((U+.3*V)[..., None] > .2, [1., .62, .7], [1, 1, 1])
            z[m0:m1, l0:l1][see] = z1[see]; f[m0:m1, l0:l1][see] = (np.broadcast_to(col, (*see.shape, 3))*tone[..., None])[see]
        if n: f = f*(.35+.65*ease(z-gaussian_filter(z, 9), -.35*R_, .25*R_))[..., None]*1.35
        c[i0:i1, j0:j1] = f; h[i0:i1, j0:j1] = z*.8; s[i0:i1, j0:j1] = sh_
    keep(o, 'wares', np.clip(c, 0, 1), h, s, 4., tuple(np.clip(c, 0, 1).mean((0, 1))))


def _whole(sheet, row, tall, make):
    """A shared sheet that holds several rows, drawn as one of its rows from edge to edge."""
    old = sheet.ROWS, getattr(sheet, 'EDGED', ()); sheet.ROWS = {row: tall}
    if hasattr(sheet, 'EDGED'): sheet.EDGED = ()
    try: return make()
    finally:
        sheet.ROWS = old[0]
        if hasattr(sheet, 'EDGED'): sheet.EDGED = old[1]


def gilt(o):
    """The shared gilded bronze, in the raised ribs Thorn's domes are plated with."""
    from sheets import metal
    c, h, s, _ = _whole(metal, 'plate', (-1., 2.), lambda: metal.metal(metal.of(metal.GILT, drawn=.3, chased=.5, rub=.6) if hasattr(metal, 'of') else metal.GILT, n=N, metres=2.)); x = (np.arange(N)[None]+.5)/N*10 % 1; y = (np.arange(N)[:, None]+.5)/N*8 % 1; rib = np.abs(x-.5)*2; low = field.ease(rib, 0., .16); seam = 1-field.ease(np.minimum(y, 1-y), .0, .03)
    keep(o, 'gilt', c*(.50+.50*low)[..., None]*(1-.35*seam)[..., None], h+.006*field.ease(rib, 0., .5)-.002*seam, s*(.5+.5*low), 2., (.66, .36, .080), 1.15)


def thatch(o):
    """Reed laid in four courses down 2.4 m of roof: every stalk its own, tied in bundles, each course cut to an uneven edge that shades the one below."""
    from sheets.field import noise as fn, ease; from scipy.ndimage import zoom
    m = 2.4; v = 1-(np.arange(N, dtype='f4')+.5)[:, None]/N*np.ones((1, N), 'f4'); u = np.ones((N, 1), 'f4')*(np.arange(N, dtype='f4')+.5)[None]/N; big, mid = fn(7301, 2, 10, 1.3), fn(7302, 10, 40, 1.)
    bundle = np.random.default_rng(73).uniform(-1, 1, (4, 27)).astype('f4'); edge = np.floor(v*4+.5).astype(int) % 4; b0 = np.floor(((u+.018*mid) % 1)*27).astype(int) % 27; cut = v*4+.10*bundle[edge, b0]+.05*fn(7303, 60, 300, .4); k = np.floor(cut).astype(int) % 4; t = cut % 1          # t: 0 at a course's cut foot, 1 where the next covers it
    stalk = fn(7304, 60, 420, .35, stretch=.03).T; hair = fn(7305, 200, 900, .2, stretch=.05).T; tone = bundle[k, b0]; x = ((u+.018*mid)*27) % 1; round_ = np.sin(np.pi*np.clip(x, .02, .98))**.5
    h = .040*(1-t)+.012*round_+.0045*stalk+.0016*hair; c = np.array([.40, .285, .135], 'f4')*(1+.26*stalk+.10*hair+.16*tone+.12*big)[..., None].clip(.25, 2.); grey = ease(big+.5*mid+.6*(1-t), -.2, 1.6)[..., None]; c = c*(1-.55*grey)+c.mean(-1, keepdims=True)*np.array([1.02, 1., .92], 'f4')*.55*grey
    c = c*(.45+.55*ease(1-t, .02, .22))[..., None]*(.78+.22*round_)[..., None]*(1+.22*(1-ease(t, .0, .10)))[..., None]; keep(o, 'thatch', c, h, .06, m, (.315, .235, .125), kind='wood', depth=.8)


def weave(o):
    """The shared matting, split cane in a herringbone: the walls of the stilt row and every basket's side."""
    from sheets import fibre
    c, h, s, m = _whole(fibre, 'mat', 2., lambda: fibre.fibre(fibre.Fibre(straw=(176, 136, 84), strand=.034, age=.35, wet=.18, weave='twill', seed=5), n=N)); keep(o, 'weave', c, h, s*.6, m, (.36, .245, .125))


def bark(o):
    g = noise('b1', 5, 1.05, 400, 1., .14); f = noise('b2', 3, 1.6); r = 1-np.abs(g-.5)*4; c = mix(C(120, 98, 72), C(58, 44, 32), ss(.1, .9, r)); c = mix(c, C(96, 104, 56), ss(.52, .68, f)*.55); save(o, 'bark', c, -.35*np.clip(r, 0, 1)+.1*f, 10., .08+.05*f)


def land(o):
    f, g, k = noise('l1', 2, 1.4), noise('l2', 20, .7), noise('l3', 4, 1.5); c = mix(C(94, 104, 42), C(128, 130, 58), ss(.35, .65, f)); c = mix(c, C(122, 96, 62), ss(.56, .68, k)*.75); c *= (.75+.5*g)[..., None]; save(o, 'land', c, .3*g+.2*f, 6., .05+.05*g)


def mud(o): f, g = noise('m1', 3, 1.5), noise('m2', 14, 1.1); c = mix(C(74, 72, 50), C(52, 56, 44), ss(.35, .65, f)); save(o, 'mud', c*(.85+.3*g)[..., None], .3*f+.12*g, 1.2, .75+.2*ss(.5, .35, f))


# ---------------------------------------------------------------- atlases
class Sheet:
    """Draw in 0..1 atlas space, y up, at twice size."""
    K = 2
    def __init__(self, bg=(0, 0, 0), h=0): S = N*self.K; self.c = Image.new('RGB', (S, S), bg); self.h = Image.new('F', (S, S), h); self.a = Image.new('L', (S, S), 0); self.g = Image.new('RGB', (S, S)); self.d = [ImageDraw.Draw(i) for i in (self.c, self.h, self.a, self.g)]
    def p(self, pts): S = N*self.K; return [(float(x)*S, (1-float(y))*S) for x, y in pts]
    def poly(self, pts, col=None, h=None, a=None, g=None):
        q = self.p(pts)
        for d, v in zip(self.d, (tuple(int(c) for c in col) if col is not None else None, h, a, tuple(int(c) for c in g) if g is not None else None)):
            if v is not None: d.polygon(q, fill=v)
    def line(self, pts, w, col=None, h=None, a=None, g=None):
        q = self.p(pts); W = max(1, int(w*N*self.K))
        for d, v in zip(self.d, (tuple(int(c) for c in col) if col is not None else None, h, a, tuple(int(c) for c in g) if g is not None else None)):
            if v is not None: d.line(q, fill=v, width=W, joint='curve')
    def out(self):
        f = lambda i: np.asarray(i.resize((N, N), Image.LANCZOS if i.mode != 'F' else Image.BOX), float)[::-1]; return f(self.c)/255, f(self.h), f(self.a)/255, f(self.g)/255


class At:
    """A sub-rectangle of a Sheet in its own 0..1 frame."""
    def __init__(self, s, r): self.s, self.r = s, r
    def q(self, p): a, b, c, d = self.r; return [(a+x*(c-a), b+y*(d-b)) for x, y in p]
    def poly(self, p, **k): self.s.poly(self.q(p), **k)
    def rect(self, x0, y0, x1, y1, **k): self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)
    def line(self, p, w, **k): self.s.line(self.q(p), w*(self.r[2]-self.r[0]), **k)


def pointed(w=.8, n=10):
    t = np.linspace(0, 1, n); L = [(.5-w/2*(1-u**1.9), .42+.56*u) for u in t]; return [(.5+w/2, 0), *[(1-x, y) for x, y in L], *L[::-1], (.5-w/2, 0)]


def openings(o):
    s = Sheet((26, 18, 14)); r = R('op'); A = {k: At(s, v) for k, v in skins.OPEN.items()}
    def lit(c, x0, y0, x1, y1, n=40, low=.34, warm=(214, 132, 48)):
        for i in range(n):
            for j in range(n):
                X, Y = (i+.5)/n, (j+.5)/n; k = math.exp(-((X-.5)**2+(Y-.40)**2)*4.); q = np.array(warm)*(low+.6*k)*(.93+.07*math.sin(9*X+4*Y)); c.rect(x0+(x1-x0)*i/n, y0+(y1-y0)*j/n, x0+(x1-x0)*(i+1)/n, y0+(y1-y0)*(j+1)/n, col=np.clip(q, 0, 255), g=np.clip(q*.40*(low+.8*k), 0, 255), h=0.)
    W = (78, 50, 32)
    c = A['win_amber']; lit(c, 0, 0, 1, 1)
    for i in range(-4, 5): c.line([(.5+i*.17-.6, -.1), (.5+i*.17+.6, 1.1)], .018, col=W, g=(0, 0, 0), h=.6); c.line([(.5+i*.17+.6, -.1), (.5+i*.17-.6, 1.1)], .018, col=W, g=(0, 0, 0), h=.6)
    c.line([(0, .04), (1, .04), (1, .97), (0, .97), (0, .04)], .07, col=W, g=(0, 0, 0), h=1.)
    c = A['win_lattice']; lit(c, 0, 0, 1, 1)
    for i in range(5): c.line([((i+.5)/5, 0), ((i+.5)/5, 1)], .05, col=(96, 70, 48), g=(0, 0, 0), h=.8); c.line([(0, (i+.5)/5), (1, (i+.5)/5)], .05, col=(96, 70, 48), g=(0, 0, 0), h=.8)
    c.line([(0, .03), (1, .03), (1, .97), (0, .97), (0, .03)], .06, col=W, g=(0, 0, 0), h=1.)
    c = A['win_grille']; lit(c, 0, 0, 1, 1)
    for i in range(6): c.line([((i+.5)/6, 0), ((i+.5)/6, 1)], .03, col=(54, 38, 28), g=(0, 0, 0), h=.7); c.line([(0, (i+.5)/6), (1, (i+.5)/6)], .022, col=(54, 38, 28), g=(0, 0, 0), h=.7)
    c.line([(0, .02), (1, .02), (1, .98), (0, .98), (0, .02)], .1, col=W, g=(0, 0, 0), h=1.); c.line([(.5, 0), (.5, 1)], .07, col=W, g=(0, 0, 0), h=1.)
    c = A['dark']
    for j in range(24): k = 1-j/24; c.rect(0, j/24, 1, (j+1)/24, col=(np.array([62, 36, 18])*k+np.array([14, 10, 8])), g=np.array([54, 26, 8])*k*k)
    def leaf(c, x0, x1, y1, col, n, arch):
        c.rect(x0, 0, x1, y1, col=col, h=.5)
        for i in range(n): a = x0+(x1-x0)*i/n; q = np.array(col)*r.uniform(.72, 1.15); c.rect(a, 0, a+(x1-x0)/n*.94, y1, col=q, h=.6); c.rect(a+(x1-x0)/n*.94, 0, a+(x1-x0)/n, y1, col=(20, 13, 10), h=.3)
    c = A['door_dres']; leaf(c, 0, 1, 1, (96, 60, 38), 6, 1)
    for y in (.12, .36, .62, .86): c.rect(0, y, 1, y+.05, col=(92, 82, 62), h=1.2); [c.poly([(x-.02, y+.025), (x, y+.045), (x+.02, y+.025), (x, y+.005)], col=(182, 140, 70), h=1.5) for x in np.linspace(.08, .92, 7)]
    c.line([(.5, 0), (.5, 1)], .02, col=(16, 10, 8), h=.1); [c.line([(g(.5), .16), (g(.18), .34), (g(.18), .6), (g(.5), .84)], .035, col=(150, 112, 58), h=1.3) for g in (lambda x: x, lambda x: 1-x)]; [c.poly([(x+.03*math.cos(t), .5+.02*math.sin(t)) for t in np.linspace(0, 6.28, 10)], col=(206, 158, 74), h=1.8) for x in (.44, .56)]
    c = A['door_wood']; leaf(c, 0, 1, 1, (112, 76, 48), 5, 0); [c.rect(0, y, 1, y+.075, col=(80, 52, 34), h=1.) for y in (.1, .46, .84)]; c.rect(.04, .12, .5, .145, col=(52, 48, 44), h=1.3); c.rect(.04, .86, .5, .885, col=(52, 48, 44), h=1.3); c.poly([(.86+.035*math.cos(t), .5+.017*math.sin(t)) for t in np.linspace(0, 6.28, 10)], col=(60, 54, 48), h=1.6)
    c = A['gate']; leaf(c, 0, 1, 1, (92, 58, 38), 8, 1)
    for y in (.06, .30, .54, .78): c.rect(0, y, 1, y+.05, col=(112, 88, 48), h=1.3); [c.poly([(x+.014*math.cos(t), y+.025+.014*math.sin(t)) for t in np.linspace(0, 6.28, 8)], col=(214, 166, 80), h=1.8) for x in np.linspace(.05, .95, 9)]
    c.line([(.5, 0), (.5, 1)], .016, col=(14, 9, 7), h=.1); [c.poly([(.5+.09*math.cos(t)*k, .44+.09*math.sin(t)*k) for t in np.linspace(0, 6.28, 16)], col=q, h=v) for k, q, v in ((1, (156, 116, 58), 1.6), (.6, (70, 46, 30), 1.2))]
    # A shop seen through its front: a lamplit back wall, shelves of ware, a counter's dark below.
    c = A['shop']; lit(c, 0, 0, 1, 1, 48, .20, (176, 104, 46)); ware = np.array([[132, 72, 44], [46, 92, 92], [160, 124, 66], [104, 40, 44], [92, 78, 58]])
    def pot(x, y, w, t, col, k):       # a turned jar with a lit side
        pro = [(.45, 0), (.95, .22), (1., .48), (.62, .74), (.42, .82), (.55, 1.)] if k == 0 else [(.8, 0), (.92, .1), (.92, .82), (.7, 1.)] if k == 1 else [(.5, 0), (1., .5), (1.1, .62)]
        for a, b, q in ((-1, 1, .62), (-.25, .8, .95), (.2, .55, 1.25)): c.poly([(x+a*w*r_, y+t*v) for r_, v in pro]+[(x+b*w*r_, y+t*v) for r_, v in pro[::-1]], col=np.clip(col*q, 0, 255), g=np.clip(col*q*.10, 0, 255), h=.8)
    for y, d in ((.34, .15), (.56, .14), (.76, .12)):
        c.rect(.04, y-.05, .96, y-.026, col=(30, 19, 13), g=(2, 1, 0), h=.2); c.rect(.04, y-.026, .96, y, col=(104, 68, 42), g=(14, 8, 3), h=.6); x = .1
        while x < .92:
            w = r.uniform(.018, .034); k = int(r.integers(3))
            if r.random() < .86: pot(x, y, w, d*r.uniform(.5, .95)*(.6 if k == 2 else 1), ware[int(r.integers(5))], k)
            x += w*2+r.uniform(.012, .03)
    c.rect(.03, 0, .97, .2, col=(58, 37, 24), g=(3, 1, 0), h=.7); c.rect(.03, .19, .97, .235, col=(132, 90, 56), g=(18, 10, 4), h=1.); [c.rect(x, 0, x+.012, .19, col=(34, 22, 15), h=.4) for x in np.arange(.12, .95, .13)]
    c.line([(0, .01), (1, .01), (1, .98), (0, .98), (0, .01)], .035, col=W, g=(0, 0, 0), h=1.)
    c = A['shutter']; [c.rect(i*.5+.02, .02, i*.5+.48, .98, col=(118, 74, 44), h=.8) for i in (0, 1)]; [c.rect(i*.5+.07, y, i*.5+.43, y+.05, col=(80, 48, 30) if k % 2 else (142, 94, 58), h=.5+.4*(k % 2)) for i in (0, 1) for k, y in enumerate(np.arange(.08, .9, .056))]
    c = A['louvre']; [c.rect(.06, y, .94, y+.045, col=np.array([126, 88, 56])*r.uniform(.8, 1.1), h=1.) for y in np.arange(.05, .95, .075)]
    c = A['fret']; lit(c, 0, 0, 1, 1)
    for i in range(4):
        for j in range(4): x, y = (i+.5)/4, (j+.5)/4; c.line([(x+.12*math.cos(t), y+.12*math.sin(t)) for t in np.linspace(0, 6.283, 9)], .04, col=(150, 120, 84), g=(0, 0, 0), h=.9)
    [c.line([(0, i/4), (1, i/4)], .04, col=(150, 120, 84), g=(0, 0, 0), h=.9) for i in range(5)]; [c.line([(i/4, 0), (i/4, 1)], .04, col=(150, 120, 84), g=(0, 0, 0), h=.9) for i in range(5)]
    c_, h, a, g = s.out(); f, q = noise('of', 30, .8), noise('og', 3, 1.2, 400, 1., .15); lit_ = g.max(-1) > .02; c_ *= np.where(lit_, 1., .8+.4*q)[..., None]*(1+.15*(f-.5))[..., None]; save(o, 'openings', c_, gaussian_filter(h, 1.2)*.30+.03*q, 8., .22+.1*f, wrap=False, glow=g*(.8+.4*q)[..., None])


def trim(o):
    s = Sheet((90, 60, 50)); r = R('tr')
    def strip(k, base, edge, h=.5): v0, v1 = skins.TRIM[k][:2]; a = At(s, (0, v0, 1, v1)); a.rect(0, 0, 1, 1, col=base, h=h); a.rect(0, 0, 1, .10, col=edge, h=.9); a.rect(0, .90, 1, 1, col=edge, h=.9); return a
    a = strip('wine', (138, 44, 42), (196, 150, 96)); n = 16
    for i in range(n): x = (i+.5)/n; a.poly([(x-.026, .2), (x+.026, .2), (x, .78)], col=(204, 158, 92), h=.8); a.poly([(x-.012, .26), (x+.012, .26), (x, .56)], col=(112, 34, 36), h=.5); y = i/n; a.poly([(y-.010, .5), (y, .68), (y+.010, .5), (y, .32)], col=(48, 88, 104), h=.8)
    a.poly([(.99, .5), (1., .68), (1., .32)], col=(48, 88, 104), h=.8)
    a = strip('glyphs', (198, 168, 128), (132, 100, 70)); n = 20
    for i in range(n):
        x = (i+.5)/n; k = (i*3+int(r.integers(2))) % 7; c = dict(col=(92, 48, 40), h=.15); e = lambda x_, y_, q, f=1., t0=0, t1=6.3, m=14: [(x_+.0135*q*f*math.cos(t), y_+.26*q*math.sin(t)) for t in np.linspace(t0, t1, m)]          # little pictures, nothing that reads as a letter
        if k == 0: a.line(e(x, .5, 1.), .005, **c); a.poly(e(x, .5, .4), **c)                                      # sun
        elif k == 1: [a.poly([(x+d-.007, y), (x+d+.007, y), (x+d, y+.24)], **c) for d, y in ((-.010, .22), (.010, .22), (0, .54))]          # the three marks
        elif k == 2: [a.line([(x-.016+.004*q, y+.09*math.sin(q*1.6)) for q in range(9)], .005, **c) for y in (.32, .52, .72)]          # water
        elif k == 3: a.line([(x+.0135*(1-t/9)*math.cos(t), .5+.27*(1-t/9)*math.sin(t)) for t in np.linspace(0, 8.4, 22)], .005, **c)          # shell
        elif k == 4: a.poly(e(x, .5, 1.1, 1, .5, 5.8)+[(x+.002+.009*math.cos(t), .5+.19*math.sin(t)) for t in np.linspace(5.6, .7, 10)], **c)          # moon
        elif k == 5: a.poly([(x, .2), (x+.012, .42), (x+.007, .7), (x, .82), (x-.007, .7), (x-.012, .42)], **c); a.line([(x, .26), (x, .74)], .003, col=(198, 168, 128), h=.5)          # leaf
        else: a.line(e(x, .38, 1.15, 1.1, .4, 2.75), .005, **c); a.line(e(x, .62, 1.15, 1.1, 3.55, 5.9), .005, **c); a.poly(e(x, .5, .32), **c)          # eye
    a = strip('key', (156, 138, 110), (120, 104, 82)); n = 12
    for i in range(n): x = i/n; w = 1/n; q = [(.08, .2), (.08, .8), (.88, .8), (.88, .36), (.34, .36), (.34, .6), (.62, .6)]; a.line([(x+u*w, v) for u, v in q], .008, col=(196, 178, 146), h=1.1)
    a = strip('blue', (44, 62, 108), (178, 140, 84)); n = 16
    for i in range(n): x = (i+.5)/n; a.line([(x-.03, .5), (x-.012, .74), (x+.012, .26), (x+.03, .5)], .007, col=(196, 162, 100), h=.8); a.poly([(x-.007, .5), (x, .6), (x+.007, .5), (x, .4)], col=(66, 130, 132), h=.8)
    a = strip('gold', (196, 144, 66), (124, 84, 40)); [a.line([(i/32, .25), ((i+.5)/32, .75), ((i+1)/32, .25)], .005, col=(112, 74, 36), h=.2) for i in range(32)]
    a = strip('cope', (184, 154, 118), (160, 130, 98)); [a.line([(x, 0), (x, 1)], .003, col=(96, 74, 54), h=.1) for x in np.cumsum(r.uniform(.22, .40, 5)) if x < .98]
    a = strip('fretstone', (112, 106, 92), (92, 86, 74)); n = 8
    for i in range(n):
        x = i/n; w = 1/n; q = [(.1, .16), (.1, .84), (.9, .84), (.9, .3), (.3, .3), (.3, .64), (.68, .64), (.68, .48), (.48, .48)]; a.line([(x+u*w, v) for u, v in q], .010, col=(158, 148, 124), h=1.3)
        if i % 2: a.rect(x+.40*w, .40, x+.56*w, .56, col=(60, 142, 134), h=1.2)
    a = strip('bronze', (96, 104, 76), (150, 112, 60)); [a.poly([((i+.5)/28+.009*math.cos(t), .5+.26*math.sin(t)) for t in np.linspace(0, 6.28, 9)], col=(188, 140, 72), h=1.2) for i in range(28)]
    a = strip('dark', (52, 38, 32), (70, 52, 42))
    c, h, _, _ = s.out(); f, g, w = noise('tf', 20, .9), noise('tg', 3, 1.4), noise('tw', 6, 1.2); wear = ss(.56, .70, w); c = mix(c, C(186, 158, 122), wear*.5); c = mix(c, C(82, 66, 48), ss(.55, .8, g)*.35); c *= (1+.25*(f-.5))[..., None]; grain = .05*f
    v0, v1 = (int(q*N) for q in skins.TRIM['cope'][:2]); st = _blocks(1701, (.36, .33, .31), (600, 900), (1200, 1900), 'rock_08', joint=2, proud=.0, tilt=.0)[0]
    lum = st.mean(-1); lum = np.clip(lum/gaussian_filter(lum, 90), .55, 1.5)**.3; c[v0:v1] *= lum[v0:v1, :, None]; grain[v0:v1] = .35*(lum[v0:v1]-1)          # copings and treads are cut stone: the grain has no direction
    save(o, 'trim', c, gaussian_filter(h, 1.4)*.28+grain, 8., .22+.25*(1-wear)*f)


def relief(o):
    s = Sheet((118, 110, 94), .3); B = (150, 140, 118); D = (84, 78, 66); T = (62, 140, 130); A = {k: At(s, v) for k, v in skins.RELIEF.items()}; r = R('re')
    def frame(c, w=.05): c.rect(0, 0, 1, 1, col=B, h=1.); c.rect(w, w, 1-w, 1-w, col=D, h=.1)
    c = A['serpent']; frame(c, .07); t = np.linspace(0, 1, 60); path = [(.5+.24*math.sin(u*9.5+.5)*(1-.25*u), .07+.76*u) for u in t]
    for i in range(59): c.line(path[i:i+2], .20*(.55+.45*math.sin(min(1, i/14)*1.57)), col=(134, 126, 104), h=.75)
    for i in range(1, 58, 2): x, y = path[i]; c.line([(x-.09, y), (x, y+.012), (x+.09, y)], .018, col=(176, 164, 136), h=1.15)
    c.poly([(.32, .83), (.68, .83), (.78, .89), (.6, .95), (.4, .95), (.24, .89)], col=B, h=1.3); [c.poly([(x-.04, .885), (x, .9), (x+.04, .885), (x, .87)], col=T, h=1.5) for x in (.38, .62)]
    c = A['mask']; c.rect(0, 0, 1, 1, col=D, h=.15); n = 13
    for i in range(n): a0, a1 = math.pi*i/n, math.pi*(i+1)/n; R0, R1 = .20, .49; P = lambda a, q: (.5+q*math.cos(a), q*2*math.sin(a)*.98); c.poly([P(a0+.03, R0), P(a0+.03, R1), P(a1-.03, R1), P(a1-.03, R0)], col=T if i % 2 else B, h=.9); c.poly([P((a0*3+a1)/4, R0+.08), P((a0*3+a1)/4, R1-.05), P((a0+a1*3)/4, R1-.05), P((a0+a1*3)/4, R0+.08)], col=B if i % 2 else (176, 164, 136), h=1.2)
    c.poly([(.5+.23*math.cos(a), .46*math.sin(a)) for a in np.linspace(0, math.pi, 20)], col=(138, 128, 106), h=1.2)
    for g in (-1, 1): X = lambda x: .5+g*x; c.poly([(X(.05), .27), (X(.15), .31), (X(.17), .25), (X(.07), .22)], col=(30, 26, 22), h=.5); c.poly([(X(.08), .262), (X(.12), .285), (X(.135), .255), (X(.095), .24)], col=(224, 176, 78), h=1.); c.line([(X(.02), .30), (X(.10), .36), (X(.19), .33)], .02, col=(178, 166, 138), h=1.6); c.poly([(X(.02), .18), (X(.05), .19), (X(.04), .165)], col=(34, 28, 24), h=.6)
    c.poly([(.33, .14), (.67, .14), (.64, .02), (.36, .02)], col=(34, 26, 22), h=.2); [c.poly([(x, .14), (x+.03, .14), (x+.015, .07)], col=(214, 200, 166), h=1.3) for x in np.arange(.35, .64, .042)]
    c = A['spiral']; c.rect(0, 0, 1, 1, col=B, h=1.); q = [(.1, .1), (.1, .9), (.9, .9), (.9, .12), (.28, .12), (.28, .72), (.72, .72), (.72, .3), (.46, .3), (.46, .54)]; c.line(q, .075, col=D, h=.1)
    c = A['square']; frame(c, .09); c.rect(.22, .22, .78, .78, col=B, h=1.); c.rect(.33, .33, .67, .67, col=T, h=.6); c.poly([(.5, .36), (.64, .5), (.5, .64), (.36, .5)], col=(180, 168, 138), h=1.2)
    c = A['panel']; frame(c, .04); [c.poly([(x, .16), (x+.075, .16), (x+.0375, .8)], col=B, h=.9) for x in np.arange(.08, .9, .093)]; [c.rect(x+.03, .28, x+.045, .5, col=T, h=.6) for x in np.arange(.08, .9, .093)]
    c = A['eagle']; frame(c, .04); [c.line([(.5+g*.05, .3+i*.12), (.5+g*(.44-.07*i), .5+.12*i)], .035, col=B, h=1.) for g in (-1, 1) for i in range(3)]; c.poly([(.45, .16), (.55, .16), (.53, .84), (.47, .84)], col=B, h=1.2)
    c = A['rosette']; frame(c, .08); [c.poly([(.5+.34*q*math.cos(a+d), .5+.34*q*math.sin(a+d)) for d, q in ((0, .3), (-.3, .8), (0, 1.1), (.3, .8))], col=B, h=1.) for a in np.arange(8)*math.tau/8]
    c = A['steps']; c.rect(0, 0, 1, 1, col=D, h=.1); [c.rect(.12*i, 0, 1-.12*i, .22*(i+1), col=np.array(B)*(.8+.07*i), h=.3+.25*i) for i in range(4)]
    c, h, _, _ = s.out(); f, g = noise('ref', 24, .8), noise('reg', 3, 1.5); m = ss(.55, .72, g); c = mix(c, C(94, 106, 50), m*.6)*(1+.3*(f-.5))[..., None]; save(o, 'relief', c, gaussian_filter(h, 1.6)*.42+.05*f, 9., .36*(1-m)+.08, wrap=False)


def cloth(o):
    """The four awnings by the shared recipe, woven all over; the banner is ours and takes a corner of the last row."""
    c, h, s, m, a = cloths.cloth(cloths.Cloth(cells=dict(wine=((116, 30, 48), (204, 152, 74), 'scallop:rich'), ochre=((196, 134, 56), (112, 38, 42), 'dagged:rich'), indigo=((48, 50, 104), (200, 158, 88), 'scallop:rich'), rust=((160, 66, 42), (214, 168, 98), 'dagged:rich')), fade=.22, dirt=.3, folds=.8, weave=1., seed=2), n=N)
    s_ = Sheet((116, 30, 48)); b = At(s_, skins.CLOTH['banner']); g, e = (120, 28, 40), (206, 158, 80); b.poly([(.08, .06), (.5, .0), (.92, .06), (.92, 1), (.08, 1)], col=g, a=255, h=.3)
    [b.rect(x, .05, x+.05, 1, col=e, h=.4) for x in (.13, .82)]; b.line([(.5, .34), (.33, .58), (.5, .82), (.67, .58), (.5, .34), (.5, .2)], .045, col=e, h=.5); b.line([(.5, .46), (.42, .58), (.5, .70), (.58, .58), (.5, .46)], .03, col=e, h=.5); b.rect(.08, .92, .92, .96, col=e, h=.4)
    for i in range(6): b.poly([(.2+.1*i, .10), (.3+.1*i, .10), (.25+.1*i, .16)], col=e, h=.4)
    cb, hb, ab, _ = s_.out(); cb, hb, ab = cb[::-1], hb[::-1], ab[::-1]; n = N//4; lin = np.where(cb <= .04045, cb/12.92, ((cb+.055)/1.055)**2.4); sl = np.s_[N-n:, :n]; w = field.noise(77, 2, 40, 1.2, stretch=8., shape=(n, n))
    c[sl] = lin[sl]*(1+.16*w)[..., None]; h[sl] = .010*w; a[sl] = ab[sl] > .5; keep(o, 'cloth', c, h, s, m, tuple(c.mean((0, 1))), alpha=(a > .5).astype('f4'))


def leaf(o):
    s = Sheet((52, 70, 24)); r = R('lf'); A = {k: At(s, v) for k, v in skins.LEAF.items()}; asp = {k: (v[3]-v[1])/(v[2]-v[0]) for k, v in skins.LEAF.items()}
    def blade(c, k, x, y, L, w, t, col, h=.5):
        u = np.array([math.cos(t), math.sin(t)/asp[k]]); v = np.array([-math.sin(t), math.cos(t)/asp[k]]); p = np.array([x, y]); q = [p, p+u*L*.35+v*w, p+u*L*.7+v*w*.8, p+u*L, p+u*L*.7-v*w*.8, p+u*L*.35-v*w]
        c.poly(q, col=col, a=255, h=h); c.poly([q[0], q[1], q[2], q[3]], col=np.array(col)*1.16, h=h+.2)
    G = lambda a, b: np.array(a)+(np.array(b)-np.array(a))*r.random()
    k = 'canopy'; c = A[k]
    for x, y, t, L in [(.5, .02, 1.57+d, l) for d, l in ((-.9, .5), (-.45, .7), (0, .8), (.45, .7), (.9, .5))]: c.line([(x, y), (x+L*math.cos(t), y+L*math.sin(t))], .018, col=(74, 54, 34), a=255)
    for i in range(620): d = math.sqrt(r.random())*.47; a = r.uniform(0, 6.28); x, y = .5+d*math.cos(a), .52+d*.94*math.sin(a); blade(c, k, x-.03, y, r.uniform(.07, .12), .018, r.uniform(0, 6.28), G((58, 78, 24), (150, 158, 58))*(.62+.5*y), r.uniform(.2, .8))
    k = 'broad'; c = A[k]
    for i in range(46): t = r.uniform(.25, 2.9); L = r.uniform(.35, .62)*(.7+.35*math.sin(t)); blade(c, k, .5+r.uniform(-.1, .1), .02+r.uniform(0, .12), L, .06, t, G((48, 84, 30), (126, 156, 62)), r.uniform(.2, .8))
    k = 'fern'; c = A[k]
    for i in range(22):
        t = .3+2.54*i/21+r.uniform(-.06, .06); L = r.uniform(.6, .95)*(.62+.35*math.sin(t)); P = [(.5+L*.62*q*math.cos(t)*(1+.2*q), .03+L*q*math.sin(t)-.18*q*q) for q in np.linspace(0, 1, 12)]; col = G((58, 96, 36), (138, 170, 72)); c.line(P, .012, col=col*.8, a=255)
        for (x, y), (x2, y2) in zip(P[1:], P[2:]): d = math.atan2(y2-y, x2-x); [blade(c, k, x, y, .12, .016, d+g, col*r.uniform(.8, 1.1), .5) for g in (-.9, .9)]
    k = 'grass'; c = A[k]
    for i in range(120): x = r.uniform(.02, .98); t = 1.57+r.uniform(-.28, .28); L = r.uniform(.5, .97); blade(c, k, x, 0, L, .012, t, G((92, 122, 36), (184, 190, 84))*r.uniform(.8, 1.05), r.uniform(.2, .8))
    k = 'palm'; c = A[k]; c.line([(0, .5), (1, .5)], .012, col=(140, 132, 70), a=255)
    for i in range(62):
        x = .02+.95*i/61; L = .13*(1-.78*x)*(1.1 if x > .06 else .6)
        for g in (-1, 1): blade(c, k, x, .5, L*1.35, .0065, g*(1.0-.35*x), G((62, 92, 32), (142, 160, 70)), .5)
    k = 'bloom'; c = A[k]; lobes = [(.5, .82, .40, .13), (.22, .66, .15, .26), (.45, .55, .17, .38), (.68, .62, .16, .30), (.84, .74, .11, .17), (.34, .36, .10, .24), (.60, .30, .08, .22)]; dens = lambda x, y: max(1.-((x-a)/w)**2-((y-b)/h)**2 for a, b, w, h in lobes)*.75+.12
    for i in range(3000):
        x, y = r.random(2)
        if dens(x, y) < .22+.4*r.random(): continue
        if r.random() < .30: blade(c, k, x, y, .055, .013, r.uniform(0, 6.28), G((56, 88, 34), (122, 146, 58)), .3)
        else: b = G((206, 34, 110), (255, 112, 168))*r.uniform(.72, 1.); [blade(c, k, x, y, .034, .012, a+r.uniform(-.3, .3), np.clip(b, 0, 255), r.uniform(.5, .9)) for a in (0, 2.1, 4.2)]
    k = 'ivy'; c = A[k]
    for i in range(14):
        x = .06+.88*i/13+r.uniform(-.02, .02); L = r.uniform(.38, .90); P = [(x+.02*math.sin(q*9+i), 1-L*q) for q in np.linspace(0, 1, 26)]; c.line(P, .006, col=(70, 62, 34), a=255)
        for x_, y_ in P: [blade(c, k, x_, y_, r.uniform(.04, .07), .016, r.uniform(-2.9, -.2), G((58, 84, 30), (134, 148, 60)), r.uniform(.3, .8)) for _ in range(3)]
    c = A['pot']; [c.rect(-.02, y/20-.05, 1.02, y/20+.06, col=np.array([44, 78, 128])*r.uniform(.86, 1.12)*(1 if y % 9 else .7), a=255, h=.4) for y in range(-1, 22)]; [c.rect(x, 0, x+.012, 1, col=(66, 104, 150), a=255, h=.45) for x in r.random(9)]
    c, h, a, _ = s.out(); m = a > .5; d, ix = distance_transform_edt(~m, return_indices=True); c = np.where(m[..., None], c, c[ix[0], ix[1]]); f = noise('lff', 30, .8); save(o, 'leaf', c*(1+.18*(f-.5))[..., None], gaussian_filter(h, 1.)*.25, 6., np.full((N, N), .2), alpha=np.clip((a-.25)*2, 0, 1), wrap=False)


def timber(o):
    """Squared working timber with its cut ends: cranes, stalls, posts. Adzed, oiled, a little redder than the boards."""
    c, h, s, m = woods.timber(woods.Wood(base=(118, 74, 46), grey=.10, wear=.5, checks=.5, knots=3., tool='adze', joints=False, seed=14)); keep(o, 'timber', c, h, s, m, (.150, .082, .045))


def metal(o):
    """Top half warm brass, bottom half blackened iron."""
    c, h, s, m = metals.pair(metals.of(metals.BRONZE, base=(122, 80, 32), bright=(214, 156, 70), skin=(58, 46, 26), green=.18, rub=.6, seed=7), metals.of(metals.IRON, base=(58, 56, 56), rub=.25, rust=.12, blows=13, seed=7)); keep(o, 'metal', c, h, s, m, tuple(c.mean((0, 1))))



ALL = dict(timber=timber, metal=metal, plaster=plaster, ashlar=ashlar, glyph=glyph, rubble=rubble, trim=trim, tile=tile, glaze=glaze, worn=worn, gilt=gilt, wood=wood, thatch=thatch, weave=weave, flags=flags, setts=setts, cloth=cloth, openings=openings, leaf=leaf, relief=relief, bark=bark, land=land, mud=mud, wares=wares)
BIG = {'plaster', 'ashlar', 'glyph', 'rubble', 'flags', 'setts', 'tile', 'worn', 'cloth', 'wares', 'trim', 'openings', 'leaf'}      # 2048: walls, floors, roofs, trim and the two atlases
def one(a):
    global N, yy, xx
    N = 2048 if a[1] in BIG else 1024; yy, xx = np.mgrid[0:N, 0:N]/N; ALL[a[1]](Path(a[0])); return a[1]


if __name__ == '__main__':
    import time; t = time.time(); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as e: print(*e.map(one, [(str(out), k) for k in (sys.argv[2:] or ALL)]), round(time.time()-t, 1), 's')
