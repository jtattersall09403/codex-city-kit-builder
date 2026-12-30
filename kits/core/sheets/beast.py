"""Bone, horn, hide and shell on one sheet: whatever a beast leaves that people build with.

    from sheets import beast
    colour, height, shine = beast.beast(beast.Beast())                 # 4 m by 4 m
    S = beast.stock('SrBeast')                                         # craft.Stock with a row for each

Rows run along U and close on themselves. `bone` (pale) and `black` (a wamasu's, blue where the light slides) have their cracks and
pores along the bone. `scraped` is thin amber hide with veins, `scale` dark lizard hide, `croc` broad plates in rows, `eel` a ringed wet
skin, `shell` lapped waste shell, `horn` layered growth. `beast.bone()` is a whole sheet of old bone out of the ground, for what is larger than a house.
Pale hide that is painted, or lit from behind, and single shells to lay as scales are `sheets/hide.py`. A hide's row is as high as one skin: lay it in bands, sewn edge to edge, and the
seam with its holes is already along each row's two edges. Yours to set: the colours, how old it is, how wet.
"""
from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from . import field
from .field import ease, mix, noise

METRES = 4.
SIZE = dict(bone=.40, black=.40, scraped=.80, scale=.64, croc=.64, eel=.40, shell=.48, horn=.24)       # metres of the sheet's height


@dataclass(frozen=True)
class Beast:
    bone: tuple = (196, 180, 146)
    black: tuple = (46, 44, 48)
    sheen: tuple = (78, 88, 104)          # what black bone turns to where it is rubbed
    scraped: tuple = (156, 118, 80)
    scale: tuple = (66, 58, 50)
    croc: tuple = (106, 94, 60)
    eel: tuple = (112, 84, 54)
    shell: tuple = (200, 188, 168)
    horn: tuple = (134, 108, 70)
    thread: tuple = (52, 38, 26)
    age: float = .4
    wet: float = .2
    depth: float = 1.
    seed: int = 1


def rows():
    out, y = {}, 0.
    for k, m in SIZE.items():
        out[k] = (y/METRES+.002, (y+m)/METRES-.002)
        y += m
    return out


def stock(mat):
    from lite import craft
    return craft.Stock(mat, rows(), METRES, 'bone')


def lin(c):
    c = np.asarray(c, 'f4')/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype('f4')


def cells(h, w, sx, sy, jitter, seed, lap=0.):
    """Scattered cells in lapped rows: (nearest, second nearest) in cell sizes, the cell's number, and how far down it a pixel is."""
    g = np.random.default_rng(seed)
    nx, ny = max(3, round(w/sx)), max(2, round(h/sy))
    j, i = np.mgrid[-1:ny+1, 0:nx]
    x = (i+.5*(j % 2)+g.uniform(-jitter, jitter, i.shape))/nx
    y = (j+.5+g.uniform(-jitter, jitter, i.shape))/ny
    ids = np.arange(i.size).reshape(i.shape)
    P = np.concatenate([np.stack([(x+d)*nx, y*ny], -1).reshape(-1, 2) for d in (-1, 0, 1)])
    Q = np.stack(np.meshgrid((np.arange(w)+.5)/w*nx, (np.arange(h)+.5)/h*ny), -1).reshape(-1, 2)
    d, k = cKDTree(P).query(Q, k=2, workers=-1)
    down = (Q[:, 1]-P[k[:, 0], 1]).reshape(h, w)
    return d[:, 0].reshape(h, w), d[:, 1].reshape(h, w), np.tile(ids.ravel(), 3)[k[:, 0]].reshape(h, w), down


def beast(look=Beast(), n=2048):
    s, ppm = look.seed*97, n/METRES
    C, H, S = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.zeros((n, n), 'f4')
    long = noise(s, 2, 400, .8, stretch=.07, shape=(n, n))              # lines along U
    fine = noise(s+1, 30, 700, .5, shape=(n, n))
    broad = noise(s+2, 2, 14, 1.3, shape=(n, n))
    mid = noise(s+3, 10, 90, 1., shape=(n, n))
    g = np.random.default_rng(s+4)
    for k, (a, b) in rows().items():
        i, j = round(a*n), round(b*n)
        q = np.s_[i:j]
        h = j-i
        L, F, B, M = long[q], fine[q], broad[q], mid[q]
        base = lin(getattr(look, k))
        edge = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]/ppm      # metres from the row's edge
        if k in ('bone', 'black', 'horn'):
            crack = ease(np.abs(noise(s+7+len(k), 3, 120, 1., stretch=.05 if k != 'bone' else .22, shape=(n, n))[q]), .055 if k != 'bone' else .038, .0)*ease(B, -.3 if k != 'bone' else .0, .7)
            pore = ease(noise(s+9, 90, 600, .2, stretch=.35, shape=(n, n))[q], 1.5, 2.3)
            ring = np.sin(np.arange(n)[None]/n*2*np.pi*(46 if k == 'horn' else 9)+1.6*B+.5*M)
            z = (.0016 if k != 'bone' else .0007)*L+(.0011*M if k == 'bone' else 0)+.0005*F-.006*crack-.0022*pore+(.0026 if k == 'horn' else .0008)*ring
            c = base*((1+.13*L+.10*B+.05*F) if k != 'bone' else (1+.045*L+.13*B+.10*M+.05*F))[..., None]          # old bone is mottled and pitted; only a little of it runs with the grain
            if k == 'black':
                c = mix(c, lin(look.sheen), .50*ease(.45*L+.9*M+.3*B, .3, 1.9))
            else:
                c = mix(c, base*np.array([.52, .43, .32], 'f4'), (.25+.6*look.age)*(ease(-L-.5*M+.6*B, .3, 2.) if k != 'bone' else ease(-.35*L-.8*M-.8*B, .2, 1.9)))
                c = mix(c, np.array([.10, .115, .055], 'f4'), .5*look.age*ease(M+B, 1.1, 2.6))
            c = c*(1-.72*crack-.5*pore)[..., None]
            shine = .22+.12*ease(L, 0, 2)+(.18 if k == 'black' else 0)
        elif k == 'scraped':
            v = ease(np.abs(noise(s+11, 4, 40, 1.4, shape=(n, n))[q]), .06, .0)*ease(M, -.6, .9)          # veins
            fold = noise(s+12, 3, 30, 1.5, stretch=.4, shape=(n, n))[q]
            c = base*(1+.17*B+.08*M+.06*F)[..., None]
            c = mix(c, base*np.array([.42, .30, .22], 'f4'), .75*v+.35*ease(-B+.3*M, .5, 1.8))
            c = mix(c, base*np.array([1.35, 1.36, 1.3], 'f4'), .5*ease(B-.4*M, .5, 1.7))
            z = .0035*fold+.0006*F+.0010*v+.0008*M
            shine = .13+.10*ease(fold, 0, 1.5)
        elif k in ('scale', 'croc'):
            sx, sy = (.045, .036) if k == 'scale' else (.105, .105)
            d0, d1, num, down = cells(h, n, sx*ppm, sy*ppm, .20 if k == 'scale' else .10, s+13)
            gap = ease(d1-d0, .02, .30)
            t = g.normal(0, .16, num.max()+1)[num]
            keel = ease(np.abs(down), .22, .0)*gap if k == 'croc' else 0
            z = (.0030 if k == 'scale' else .0075)*gap*(1-.45*ease(d0, 0, .8))+.004*keel+.0005*F+.0012*M
            c = base*(1+t+.12*B+.05*F)[..., None]*(.40+.60*gap)[..., None]
            c = mix(c, base*np.array([1.75, 1.62, 1.35], 'f4'), (.35*ease(d0, .5, .0)*ease(t+.2*B, -.1, .4))+.3*keel)
            shine = .10+.22*gap
        elif k == 'eel':
            x = np.arange(n)[None]/n
            ring = np.sin(2*np.pi*26*x+.9*B+.25*M)
            c = mix(base*(1+.12*B+.06*F)[..., None], base*np.array([.46, .42, .40], 'f4'), ease(ring, .1, .8))
            c = mix(c, base*np.array([1.6, 1.6, 1.5], 'f4'), .5*ease(-ring, .86, 1.))
            z = .003*np.sin(2*np.pi*52*x+.5*B)+.0010*L+.0004*F
            shine = .32+.2*ease(L, 0, 1.6)
        else:          # shell: scallops, each lapping the one below it
            d0, d1, num, down = cells(h, n, .11*ppm, .080*ppm, .13, s+17)
            lip = ease(d1-d0, .0, .16)
            t = g.normal(0, .13, num.max()+1)[num]
            ray = np.sin(18*np.arctan2(down+.9, 1e-3+d0*np.sign(F+1e-6))+t*30)
            z = .009*lip*(1-.5*ease(-down, 0, .6))+.0006*ray+.0004*F
            c = base*(1+t+.05*ray+.07*B)[..., None]*(.38+.62*lip)[..., None]
            c = mix(c, base*np.array([.86, .72, .66], 'f4'), .6*ease(t, .05, .25))
            shine = .30+.25*lip
        if k in ('scraped', 'scale', 'croc', 'eel'):          # the seam: a hem that puckers, holes and thread through them
            x = np.arange(n)[None]/ppm
            hole = ease(np.abs((x+.012*M) % .0625-.03125), .010, .004)*ease(np.abs(edge-.028), .012, .004)
            slant = ease(np.abs((x+edge*.55) % .0625-.03125), .009, .003)*ease(edge, .030, .024)
            pucker = np.sin(2*np.pi*x/.0625+M)*ease(edge, .09, .02)
            z = z+.0045*ease(edge, .05, .028)+.0016*pucker-.004*hole+.005*slant
            c = c*(1-.45*ease(edge, .07, .03)*(1-.4*slant)-.3*hole)[..., None]
            c = mix(c, lin(look.thread)*(1+.2*F)[..., None], .85*slant)
        c = mix(c, c*np.array([.62, .64, .50], 'f4'), .5*look.wet*ease(B+.5*M, .2, 1.7))
        C[q], H[q], S[q] = c, z, shine
    return field.develop(C.clip(0, 1), H, S.clip(0, 1), METRES, 'wood', look.depth*.8)


def fissures(shape, starts, seed=1, wrap=False, px=512.):
    """Cracks as bone and dry clay split: each start is (x, y, way in radians, length, width), all in pixels but the way; it wanders, thins and forks.
    Gives (the crack 0 to 1, a lip beside it 0 to 1). wrap: they run on over the sheet's left and right edge. px: pixels a metre, for the lip."""
    from PIL import Image, ImageDraw
    from scipy import ndimage
    h, w = shape
    im = Image.new('L', (w*2, h*2))
    d = ImageDraw.Draw(im)
    g = np.random.default_rng(seed)

    def run(x, y, a, L, r, deep=0):
        a0 = a
        while L > 0 and r > .5:
            s = g.uniform(5, 15)
            a = a0+.6*(a-a0)+g.normal(0, .42)
            x1, y1 = x+s*np.cos(a), y+s*np.sin(a)
            for o in ((-2*w, 0, 2*w) if wrap else (0,)):
                d.line([(2*x+o, 2*y), (2*x1+o, 2*y1)], fill=255, width=max(1, round(2*r*g.uniform(.6, 1.35))))
            if deep < 3 and g.random() < .085:
                run(x1, y1, a+g.choice([-1, 1])*g.uniform(.5, 1.2), L*g.uniform(.25, .6), r*.65, deep+1)
            x, y, L, r = x1, y1, L-s, r*(1-s/max(L, s)*.45)
    for q in starts:
        run(*q)
    c = np.asarray(im.resize((w, h), Image.BOX), 'f4')/255
    lip = ndimage.gaussian_filter(c, .010*px)*2.2
    return c, np.clip(lip-c, 0, 1)


def old_bone(shape, px, base=(178, 160, 126), seed=5, grain=1., wrap=True, cracks=26):
    """A great beast's bone long out of doors: flaked in thin leaves, split along its grain, pitted, brown in every hollow, a little green. (colour, height, shine);
    px: pixels a metre. Grain runs along U."""
    h, w = shape
    s = seed*131
    k = w/px                                   # the width in metres: a wave of so many a metre is k times that across
    N = lambda i, lo, hi, b=1., st=1.: noise(s+i, lo*k, hi*k, b, stretch=st, shape=(w, w))[:h]
    broad, mid, fine = N(1, .5, 3, 1.2), N(2, 2.5, 20, 1.), N(3, 20, 200, .7, .35)
    long = N(4, 3, 120, .8, .09)
    g = np.random.default_rng(s)
    leaf = N(5, 1.5, 30, 1.25, .45)
    step = sum(ease(leaf, t, t+.07) for t in (-.7, .1, .9))                      # thin leaves flaked off, each with an edge
    where = ease(N(6, .8, 5, 1.2), .0, .9)
    pore = ease(N(7, 40, 170, .1, .6), 1.45, 2.3)*where
    pit = ease(N(8, 12, 45, .3), 1.9, 2.6)
    C, lip = fissures(shape, [(g.uniform(0, w), g.uniform(0, h), g.normal(0, .28)+np.pi*g.integers(0, 2), g.uniform(.25, 1.3)*px, g.uniform(.002, .0055)*px+.6) for _ in range(cracks)], s+9, wrap, px)
    z = .0022*mid+.0026*step+grain*.0011*long+.0005*fine-.0045*pore-.007*pit-.011*C+.0018*lip+.004*broad
    b = lin(base)
    c = b*(1+.10*broad+.09*mid+.05*long*grain+.05*fine+.05*(step-1.5))[..., None]
    c = mix(c, b*np.array([.60, .47, .32], 'f4'), .62*ease(-mid*.7-broad*.8+.35*long, .1, 1.9))
    c = mix(c, b*np.array([1.22, 1.24, 1.26], 'f4'), .5*ease(mid+.6*step-1.1, .3, 1.7))
    c = mix(c, np.array([.11, .125, .055], 'f4'), .42*ease(broad+.8*N(10, 3, 40, .9), 1.1, 2.5))
    c = c*(1-.80*C-.42*pore-.62*pit)[..., None]
    return c, z, .20+.10*ease(mid, 0, 1.6)


def rawhide(shape, px, base=(180, 136, 98), blood=(118, 46, 32), seed=6):
    """A scraped skin seen close: creased, veined, mottled amber to raw red, thin places paler, with nicks from the knife. (colour, height, shine)"""
    h, w = shape
    s = seed*137
    k = w/px
    N = lambda i, lo, hi, b=1., st=1.: noise(s+i, lo*k, hi*k, b, stretch=st, shape=(w, w))[:h]
    broad, mid, fine = N(1, .7, 4, 1.3), N(2, 3, 26, 1.1), N(3, 40, 240, .4)
    def lines(q, lo, hi, thin, b=1.35, st=1.):          # where a wandering field crosses nothing: a thread of even width, however steep the field is there
        f = N(q, lo, hi, b, st)
        gy, gx = np.gradient(f)
        return np.clip(1.25-np.abs(f)/(np.hypot(gx, gy)*thin*px+1e-6), 0, 1)
    vein = lines(4, 1.2, 9, .0060)*ease(N(5, 1, 6, 1.2), -.3, .8)+.75*lines(14, 3, 22, .0036)*ease(N(15, 1.5, 8, 1.2), -.1, .9)
    vein = np.clip(vein, 0, 1)
    # it lies as leather lies: broad cushions between sharp folds that cross one another, lit on one lip and dark on the other
    wx, wy = (.014*px*N(q, 2, 20, 1.4) for q in (20, 21))
    Y, X = np.mgrid[:h, :w]
    warp = lambda a: a[(Y+wy).astype(int).clip(0, h-1), (X+wx).astype(int) % w]
    bill = lambda q, lo, hi, b, st: 1-np.minimum(1, np.abs(warp(N(q, lo, hi, b, st)))/1.1)**.62
    fold = bill(6, 1.5, 5, 1.4, .6)*ease(N(16, .6, 3, 1.2), -.6, .8)+.55*bill(17, 4, 13, 1.3, 1.4)*ease(N(18, .7, 4, 1.2), -.4, .9)
    from .field import blur
    soft = blur(fold.astype('f4'), px*.004)
    lip = soft-np.roll(soft, (round(px*.009), round(px*.006)), (0, 1))
    crease = np.clip(soft-.62, 0, 1)*1.1
    c = lin(base)*(1+.12*broad+.06*mid+.05*fine)[..., None]*(1+np.clip(1.15*lip, -.42, .42))[..., None]
    c = mix(c, lin(blood)*(1+.20*mid)[..., None], .62*ease(broad+.45*mid, .0, 2.3))
    c = mix(c, lin(base)*np.array([1.30, 1.42, 1.5], 'f4'), .55*ease(-broad+.4*mid, .5, 1.9))
    c = mix(c, lin(base)*np.array([.34, .20, .15], 'f4'), .58*vein+.50*crease)
    c = c*(1-.40*ease(N(7, 14, 60, .5), 2.0, 2.8))[..., None]
    z = .0006*mid+.0013*vein-.0050*soft+.0004*fine+.0035*broad
    return c, z, .20+.16*ease(mid+.3*broad, -.2, 1.6)


def bone(pale=(206, 188, 146), deep=(150, 116, 72)):
    """One bone over the whole sheet, for ribs and beasts larger than a house. It has lain in earth: ivory, stained brown in clouds, its grain and its cracks along its length (the sheet's across), a few pores. Two metres a repeat."""
    N = 1024
    n = lambda s, *a, **k: field.noise(s, *a, shape=(N, N), **k)
    big, cloud, grain, fine, crack, pore = n(71, 2, 6, 1.4), n(75, 3, 16, 1.4), n(72, 10, 160, .9, stretch=.06), n(73, 60, 480, .5, stretch=.05), n(74, 5, 40, 1., stretch=.05), n(76, 60, 200, .5, stretch=.35)
    C = field.mix(np.broadcast_to(lin(pale), (N, N, 3)), lin(deep), .85*field.ease(.7*big+.6*cloud, -.1, 1.6))
    C = C*(1+.10*grain+.06*fine)[..., None]
    c = np.exp(-(crack/.035)**2)*field.ease(big+.5*cloud, .0, .8)
    k = field.ease(pore, 2.0, 2.6)
    C = field.mix(C, lin((74, 54, 36)), np.maximum(.65*c, .5*k))
    h = .003*big+.0007*grain+.0003*fine-.003*c-.0015*k
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.24+.05*grain).clip(.05, .5).astype("f4"), 2., "stone", .5), 2., None)
