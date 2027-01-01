"""Rope, cane, matting, reed and thatch for every city, on one sheet: a hut, a basket and a mooring line are one draw.

    from sheets import fibre
    colour, height, shine, metres, alpha = fibre.sheet(fibre.Fibre(straw=(176, 146, 92), age=.3))
    S = fibre.stock('MyFibre')                      # for lite/cover.py (thatch, reed walls, mats, wattle) and lite/craft.py (rope)

`sheet` is `fibre` with the last two fifths of the thatch row cut out as loose ends, which is what makes a thatch's lip ragged: its material
wants cutout=True in LOOKS. `fibre` alone, without loose ends, is for a kit that has rope and mats and no thatch.

EVERY FIBRE RUNS ALONG U except in the two weaves. Lay U along the rope, down the slope of a roof, up a reed wall.
The rope's lay is drawn, so a rope needs only six sides: let U advance by its real length and wrap the row round once.
From Gideon (kits/materials/fibre.py): split and shadowed fibres, a second lay in the rope, a rolled edge where strands
cross. From Thorn's rooms: the herringbone panel.
"""
from dataclasses import dataclass, replace
import numpy as np
from .field import develop, ease, mix, noise
from .masonry import lin

METRES = 2.
ROWS = dict(thatch=.62, reed=.36, mat=.44, cane=.36, rope=.06, braid=.10, bark=.06)      # 'bark' is split withy, for ties


@dataclass(frozen=True)
class Fibre:
    straw: tuple = (172, 140, 88)       # thatch and matting, sRGB
    cane: tuple = (150, 116, 72)        # reed walls, woven cane
    rope: tuple = (150, 126, 88)
    dark: tuple = (62, 48, 32)          # between the strands
    dye: tuple = ()                     # a second colour woven into the mat, or none
    age: float = .3                     # greyed by weather
    wet: float = 0.                     # rotted dark in patches
    weave: str = 'twill'                # twill (herringbone), plain (over one, under one), lozenge
    strand: float = .022                # width of a mat strand, metres
    lay: float = .055                   # length of one turn of the rope
    depth: float = 1.                   # contrast and relief beside Skyrim's own: see field.develop
    seed: int = 1


of = replace


def rows(table=ROWS):
    y, out = 0., {}
    for k, h in table.items():
        out[k] = ((y + .004) / METRES, (y + h - .004) / METRES)
        y += h
    assert abs(y - METRES) < 1e-6, y
    return out


def _weave(kind, u, v, w):
    """Which way the top strand runs, how high it stands (0 to 1) and which strand it is. u, v in metres."""
    a, b = u / w, v / w
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    if kind == 'plain':
        over = (i + j) % 2 == 0
    elif kind == 'twill':
        fold = np.where((i // 12) % 2 == 0, i, -i)          # the slant turns back every twelve strands
        over = (fold + j) % 4 < 2
    elif kind == 'lozenge':
        p, q = np.abs((i + j) % 24 - 12), np.abs((i - j) % 24 - 12)
        over = np.minimum(p, q) % 4 < 2
    else:
        raise ValueError(kind)
    fu, fv = a % 1, b % 1
    across, along = np.where(over, fv, fu), np.where(over, fu, fv)
    h = np.sin(np.pi * across.clip(.02, .98)) ** .5 * (.72 + .28 * np.sin(np.pi * along))
    return over, h.astype('f4'), np.where(over, j, i)


def fibre(look=Fibre(), n=1024):
    s, S = look.seed * 1000 + 700, (n, n)
    f = lambda k, lo, hi, beta=1., **q: noise(s + k, lo, min(hi, n // 2), beta, shape=S, **q)
    x = (np.arange(n, dtype='f4') + .5)[None] / n * METRES
    y = (np.arange(n, dtype='f4') + .5)[:, None] / n * METRES
    hair, stem, big, fine = f(1, .5, 16, .5, stretch=.035), f(2, .5, 7, .7, stretch=.05), f(3, 2, 14, 1.4), f(4, 80, 500, .3)
    r = np.random.default_rng(s)
    C, H, G = np.zeros((n, n, 3), 'f4'), np.zeros(S, 'f4'), np.full(S, .10, 'f4')
    y0 = 0.
    for k, tall in ROWS.items():
        a, b = round(y0 / METRES * n), round((y0 + tall) / METRES * n)
        y0 += tall
        t = slice(a, b)
        v = y[t] - a / n * METRES
        g, m, z, e = hair[t], stem[t], big[t], fine[t]
        if k == 'thatch':                                   # stems of many lengths, broken ends showing
            end = ease(f(5, 2, 34, .5, stretch=.13)[t], .9, 2.)
            long = f(6, .5, 9, .4, stretch=.020)[t]
            h = .0022 * g + .0040 * long + .0020 * m - .0050 * end
            tone = .82 + .12 * g + .24 * long + .10 * m - .30 * end + .05 * e
            c = lin(look.straw) * tone[..., None].clip(.12, 1.7)
        elif k == 'reed':                                   # round canes side by side, with their knuckles
            w = r.uniform(.70, 1.30, 24)
            w = np.concatenate(([0], np.cumsum(w / w.sum() * tall)))
            i = np.clip(np.searchsorted(w, v[:, 0], 'right') - 1, 0, 23)
            q = ((v[:, 0] - w[i]) / (w[i + 1] - w[i]))[:, None]
            round_ = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1))
            gap = r.uniform(.24, .42, 24)[i][:, None]
            kn = np.abs(((x + r.random(24)[i][:, None] * METRES) / (METRES / np.rint(METRES / gap))) % 1 - .5)
            knot = 1 - ease(kn * gap, .003, .010)
            tone = (.30 + .75 * round_) * (1 + r.normal(0, .13, 24)[i][:, None] + .08 * g + .05 * z) * (1 - .32 * knot)
            c, h = lin(look.cane) * tone[..., None].clip(.1, 1.8), .008 * round_ + .0012 * knot + .0003 * g
            G[t] = .10 + .22 * round_
        elif k in ('mat', 'cane'):
            count = max(4, 4 * round(tall / (look.strand if k == 'mat' else look.strand * .55) / 4))
            w = tall / count
            across = METRES / w                             # whole repeats along U, or the seam shows
            unit = 24 if look.weave != 'plain' else 2
            across = unit * max(1, round(across / unit))
            over, hh, ident = _weave(look.weave if k == 'mat' else 'plain', np.broadcast_to(x / METRES * across * w, g.shape), np.broadcast_to(v, g.shape), w)
            tone = (.34 + .72 * hh) * (1 + r.normal(0, .10, 2048)[ident % 2048] + .07 * np.where(over, g, e) + .06 * z)
            base = lin(look.straw if k == 'mat' else look.cane)
            c = np.broadcast_to(base, g.shape + (3,))
            if k == 'mat' and look.dye:
                c = np.where(over[..., None], c, lin(look.dye))
            c, h = c * tone[..., None].clip(.08, 1.8), .0035 * hh + .0002 * g
            G[t] = .08 + .10 * hh
        else:                                               # three strands laid over each other, fibres twisted back
            q = (v / tall).clip(0, 1)
            turns = round(METRES / look.lay) * (1 if k == 'rope' else 2)
            p = (x / METRES * turns + (1. if k == 'rope' else 0.) * q + (0 if k == 'rope' else np.abs(q * 2 - 1) * .9)) * 3 % 1
            if k == 'bark':
                p = np.broadcast_to(q, g.shape)
            strand = np.sqrt(np.clip(1 - (2 * p - 1) ** 2, 0, 1))
            twist = np.sin(2 * np.pi * (x * 260 - q * 5)) if k != 'bark' else g
            tone = (.24 + .80 * strand) * (1 + .10 * twist + .08 * e + .07 * z)
            c, h = lin(look.rope if k != 'bark' else look.cane) * tone[..., None].clip(.08, 1.8), .0060 * strand + .0004 * twist
        low = ease(-h / (h.std() + 1e-6) + h.mean() / (h.std() + 1e-6), .9, 2.4)
        C[t], H[t] = mix(c, lin(look.dark), .5 * low), h
    grey = C.mean(-1, keepdims=True) * np.array((1.06, 1., .90), 'f4')
    C = mix(C, grey, np.clip(look.age * (.9 + .35 * big + .2 * hair), 0, .92))
    if look.wet:
        w = look.wet * ease(.6 * big + .7 * stem, -.2, 1.9)
        C *= 1 - w[..., None] * np.array((.46, .52, .62), 'f4')
        G = G + .25 * w
    return *develop(C.clip(0, 1), H, G.clip(0, 1), METRES, 'fibre', look.depth), METRES


FRINGE = .60                        # the thatch row's share that stays whole; below it, five tufts of loose ends


def stock(mat, coat=False):
    """The sheet's rows for lite/cover.py and lite/craft.py. coat=True: its thatch is laid by lite/reed.py, in round bundles whose lips wander."""
    from lite import craft
    r = rows()
    a, b = r['thatch']
    return craft.Stock(mat, {**r, 'thatch': (a, a + (b - a) * (FRINGE - .015)), 'fringe': (a + (b - a) * (FRINGE + .002), b)}, METRES, 'fibre', coat=coat)


def sheet(look=Fibre(), n=1024):
    """fibre(), softened between the stems of its thatch, and its alpha: five tufts of ends, every stem its own length. From Fort Thornmoth."""
    c, h, s, m = fibre(look, n)
    c, h, s = np.array(c), np.array(h), np.array(np.broadcast_to(s, h.shape))
    a, b = (round(v * n) for v in rows()['thatch'])
    c[a:b] = c[a:b] * .74 + c[a:b].mean((0, 1)) * .26
    k0, g, al, x = a + round((b - a) * FRINGE), np.random.default_rng(look.seed + 270), np.ones((n, n), 'f4'), np.arange(n // 5)
    clump = np.convolve(g.normal(size=b - k0 + 64), np.hanning(33) / 16.5, 'same')[:b - k0]
    for t in range(5):
        x0, y, cl = t * n // 5, k0, np.roll(clump, 97 * t)
        while y < b:
            w = int(g.integers(max(1, 3 * n // 2048), 1 + 9 * n // 2048))
            long = n * .170 * float(np.clip(.60 + .55 * cl[min(y - k0, b - k0 - 1)] + g.uniform(-.34, .26), .16, 1.))
            for j in range(w):
                if y + j < b:
                    e = abs(j - (w - 1) / 2) / w
                    al[y + j, x0:x0 + n // 5] = x < long * (1 - .35 * 4 * .55 * e * e)
                    c[y + j, x0:x0 + n // 5] *= (.80 + .42 * np.clip(x / (n * .12), 0, 1))[:, None] * g.uniform(.94, 1.06)
            y += w
            if g.random() < .30:
                al[y:min(y + int(g.integers(1, 4)), b), x0 + int(n * .012):x0 + n // 5] = 0
                y += 2
    return c, h, s, m, al
