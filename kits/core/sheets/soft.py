"""Woven and worked things for a room, on one sheet of 2048: two wool blankets, cloth on a loom with its loose warp, a plaited straw mattress, a skin.

    colour, height, shine, metres, alpha = soft.soft(soft.Soft())
    field.save(folder, 'soft', colour, height, shine, metres, alpha=alpha)
    u0, v0, u1, v1 = CELLS['blanket-a']             # v from the sheet's TOP; metres(cell) is how much cloth it holds

What makes cloth read as cloth close to: every yarn is there in the height, over and under; the pattern is woven, so it steps by yarns and never by a
smooth line; dye differs from yarn to yarn; it is rubbed pale where it is handled; and it ends in a fringe or a hem, never in a cut.
"""
from dataclasses import dataclass
import numpy as np
from scipy import ndimage as ndi
from .field import ease, mix, noise
from .masonry import lin

N = 2048
METRES = 2.
# a blanket's cell runs from its fringe (top) to its middle; the loom's from finished cloth (top) to loose warp; the mattress repeats both ways
CELLS = {'blanket-a': (0, 0, .5, .5), 'blanket-b': (.5, 0, 1, .5), 'loom': (0, .5, .5, 1), 'plait': (.5, .5, .75, 1), 'skin': (.75, .5, 1, 1)}


@dataclass(frozen=True)
class Soft:
    wool: tuple = (168, 146, 112)       # undyed
    a: tuple = ((134, 66, 52), (78, 108, 98), (90, 68, 50))        # the first blanket's dyes: field band, figure, lines
    b: tuple = ((66, 98, 90), (172, 132, 72), (112, 56, 46))
    straw: tuple = (158, 132, 90)
    skin: tuple = ((150, 106, 68), (84, 54, 34), (206, 178, 138))    # flank, spine, rim
    seed: int = 1


def _yarn(x, y, warp, weft):
    """Plain weave: (height 0..1, which yarn lies on top). x, y in pixels; warp and weft are yarns' widths."""
    i, j = np.floor(x / warp), np.floor(y / weft)
    fx, fy = x / warp - i, y / weft - j
    up = ((i + j) % 2) > 0
    h = np.where(up, np.sin(np.pi * fx) * (.55 + .45 * np.sin(np.pi * fy)), np.sin(np.pi * fy) * (.55 + .45 * np.sin(np.pi * fx)))
    return h, up, i.astype(int), j.astype(int)


def _blanket(n, look, dye, seed, figure):
    y, x = np.mgrid[0:n, 0:n].astype('f4') + .5
    r = np.random.default_rng(seed)
    wide, high = 8, 8                                   # 8 mm yarns at 1024 to the metre: spun thick, and still there from a man's height
    h, up, i, j = _yarn(x, y, wide, high)
    wool, (band, fig, line) = lin(look.wool), map(lin, dye)
    X, Y = (i + .5) * wide / n, (j + .5) * high / n     # what is woven steps from yarn to yarn
    c = np.broadcast_to(wool, (n, n, 3)).copy()
    def lay(col, on, much=1.):
        c[:] = mix(c, col, (on * much).astype('f4'))
    in_ = lambda a, b: (Y > a) & (Y < b)
    lay(band, in_(.085, .135)); lay(line, in_(.143, .151)); lay(line, in_(.069, .077))
    m = 8 if figure == 'diamond' else 10
    q, v = np.abs((X * m) % 1 - .5) * 2, (Y - .235) / .068
    if figure == 'diamond':
        d = q + np.abs(v)
        lay(band, in_(.160, .310) & (d < 1.02)); lay(wool, in_(.160, .310) & (d < .72)); lay(fig, in_(.160, .310) & (d < .46))
        lay(fig, in_(.160, .310) & (d > 1.42) & (np.abs(v) < 1.02))
    else:                                               # steps, one stair turned over on the next
        d = q - (v + 1) / 2
        lay(band, in_(.166, .304)); lay(fig, in_(.166, .304) & (d > 0)); lay(line, in_(.166, .304) & (np.abs(d) < .13))
    lay(line, in_(.319, .327)); lay(band, in_(.335, .367)); lay(fig, in_(.375, .391)); lay(line, in_(.399, .407))
    for a in (.58, .78):                                # a thin stripe now and then in the plain field
        lay(band, in_(a, a + .016), .8); lay(fig, in_(a + .024, a + .032), .8)
    tone = np.where(up, r.normal(0, .10, n)[i % (n // wide)], r.normal(0, .13, n)[j])
    fuzz, big = noise(seed + 1, 90, 500, .3, shape=(n, n)), noise(seed + 2, 2, 12, 1.5, shape=(n, n))
    c *= ((1 + tone + .10 * fuzz + .07 * big) * (.50 + .58 * h))[..., None].clip(.2, 1.7)
    c = mix(c, c.mean(-1, keepdims=True) * np.array((1.25, 1.12, .92), 'f4'), .30 * ease(big, -.2, 1.8))      # washed and sat on
    alpha = np.ones((n, n), 'f4')
    end = .062 * n                                      # the fringe: warp ends knotted by sixes
    k = 26
    t = np.floor(x / n * k).astype(int)
    f = (x / n * k) % 1 - .5
    sway = .10 * np.sin(y / n * 60 + 2.4 * t) * ease(end - y, 0, end)
    top = np.array(r.uniform(.0, .016, k))[t] * n
    knot = np.exp(-((y - end * .80) / 6) ** 2)
    half = .20 + .10 * ease(end * .72 - y, 0, end * .7) + .14 * knot
    on = (np.abs(f + sway) < half) & (y > top)
    fr = y < end
    alpha[fr] = on[fr]
    strand = np.sin((f + sway) * 2 * np.pi * 7 + y * .35)
    fh = (np.sqrt(np.clip(1 - ((f + sway) / half) ** 2, 0, 1)) * (.75 + .25 * strand))
    c[fr] = (wool * (.42 + .62 * fh)[..., None])[fr]
    h = np.where(fr, fh, h)
    hem = np.exp(-((y - end - 4) / 5) ** 2)
    c *= (1 - .35 * hem)[..., None]
    return c, .0032 * h + .0009 * fuzz * (~fr) + .002 * knot * fr, alpha


def _loom(n, look, seed):
    """Finished cloth in the upper half and only its warp in the lower. The stripes are the warp's own, so they run through both, and repeat each half metre."""
    y, x = np.mgrid[0:n, 0:n].astype('f4') + .5
    r = np.random.default_rng(seed)
    w = 8
    h, up, i, j = _yarn(x, y, w, w)
    wool, green, red, ochre = lin(look.wool), lin(look.b[0]), lin(look.a[0]), lin(look.b[1])
    p = np.abs(((i + .5) * w / n * 2) % 1 - .5) * 2     # 0 at the middle of a repeat, 1 at its edge
    col = np.broadcast_to(wool, (n, n, 3)).copy()
    for a, b, q in ((.84, 1.01, green), (.66, .74, red), (.40, .46, ochre), (.26, .34, green), (.0, .12, red)):
        col = np.where(((p >= a) & (p < b))[..., None], q, col)
    c = col.copy()
    Y = (j + .5) * w / n
    for a, b, q in ((.03, .055, red), (.065, .075, green), (.19, .215, green), (.225, .235, red), (.33, .345, ochre), (.40, .43, red)):
        c = np.where(((Y > a) & (Y < b) & ~up)[..., None], q, c)
    c = np.where(up[..., None], c, c * .65 + wool * .35)
    tone = np.where(up, r.normal(0, .10, n)[i % (n // w)], r.normal(0, .12, n)[j])
    c = c * ((1 + tone) * (.50 + .58 * h))[..., None].clip(.2, 1.7)
    s = 16                                              # loose warp: a cord each 16 mm, more air than cord
    k = np.floor(x / s).astype(int)
    f = (x / s - k - .5) * 2 + .22 * np.sin(y / n * 9 + r.uniform(0, 6, n)[k])
    on = np.abs(f) < .52
    round_ = np.sqrt(np.clip(1 - (f / .52) ** 2, 0, 1))
    twist = np.sin(f * 3 + y * .8)
    lc = col * ((.45 + .60 * round_) * (1 + .14 * twist + r.normal(0, .12, n)[k]))[..., None]
    ragged = n * .5 + 5 * np.sin(x * .11) + 4 * noise(seed + 3, 20, 200, .8, shape=(n, n))
    low = y > ragged
    return np.where(low[..., None], lc, c), np.where(low, .003 * round_, .003 * h), np.where(low, on, 1).astype('f4')


def _plait(n, look, seed):
    """Straw plaited in flat braids of three and the braids sewn side by side, each turned against the next. n high, n/2 wide."""
    y, x = np.mgrid[0:n, 0:n // 2].astype('f4') + .5
    rows, k = 16, 8                                     # a braid is 62 mm wide, and a strand crosses it each 62 mm
    r = np.random.default_rng(seed)
    v = y / n * rows
    j = np.floor(v).astype(int)
    f = v - j - .5                                      # across one braid
    s = x / (n / 2) * k + np.abs(f) * 1.5 * np.where(j % 2, 1, -1) + .5 * (f > 0)
    i = np.floor(s).astype(int)
    q = s - i
    crown = np.sin(np.pi * q) ** .55
    body = np.sqrt(np.clip(1 - (2.02 * f) ** 2, 0, 1))
    split = np.abs(np.sin(q * np.pi * 5 + .8 * np.sin(f * 9)))          # the straws of a strand
    h = body * (.45 + .55 * crown)
    tone = r.normal(0, .13, (rows, k, 2))[j, i % k, (f > 0).astype(int)]
    fib = noise(seed + 1, 40, 500, .4, shape=(n, n))[:, :n // 2]
    c = lin(look.straw) * ((1 + tone + .08 * fib) * (.22 + .78 * h) * (.80 + .22 * split))[..., None].clip(.1, 1.6)
    c = mix(c, c * np.array((.80, .92, .62), 'f4'), (r.random((rows, k)) < .10)[j, i % k] * .5)       # one cut green now and then
    return c, .010 * h + .0010 * split * h, np.ones_like(h)


def _skin(n, look, seed):
    """A whole skin, neck up: about 0.95 m by 1.45 m in life. Hair lies back and out from a dark spine, and the scraped rim is pale."""
    y, x = np.mgrid[0:n, 0:n // 2].astype('f4')
    y, x = (y + .5) / n, (x + .5) / (n / 2) - .5
    a, b = noise(seed, 3, 14, 1.2, shape=(n, n))[:, :n // 2], noise(seed + 1, 12, 60, 1., shape=(n, n))[:, :n // 2]
    side = np.sign(x)
    w = np.interp(y, [.015, .04, .09, .14, .19, .24, .31, .45, .60, .70, .78, .85, .91, .95, .985], [.03, .12, .15, .19, .46, .44, .33, .29, .32, .36, .47, .45, .26, .07, .015])
    d = w + .010 * a * side + .007 * b - np.abs(x)
    alpha = ease(d, 0, .006)
    flank, spine, rim = map(lin, look.skin)
    lean = np.clip(np.abs(x) * 2.2, 0, 1)
    hair = noise(seed + 4, 20, 500, .55, shape=(n, n), stretch=.16)[:, :n // 2]
    dark = np.exp(-(np.abs(x) / (.055 + .02 * a)) ** 2 * .8)
    c = np.broadcast_to(flank, y.shape + (3,)).copy()
    c = mix(c, spine, .85 * dark + .30 * ease(a + .6 * b, .5, 1.6) * (1 - lean))
    c = mix(c, rim, .5 * ease(.06 + .03 * b - d, 0, .07))
    c = c * (1 + .17 * hair + .06 * b)[..., None].clip(.3, 1.6)
    c = mix(c, spine * .7, .6 * (1 - ease(d, .002, .012)))
    return c, .0016 * hair * ease(d, .02, .08) + .004 * dark + .002 * b, alpha


def soft(look=Soft()):
    n, s = N // 2, look.seed * 1000 + 700
    C, H, A = np.zeros((N, N, 3), 'f4'), np.zeros((N, N), 'f4'), np.zeros((N, N), 'f4')
    for (x, y), part in (((0, 0), _blanket(n, look, look.a, s, 'diamond')), ((n, 0), _blanket(n, look, look.b, s + 10, 'step')), ((0, n), _loom(n, look, s + 20)),
                         ((n, n), _plait(n, look, s + 30)), ((n + n // 2, n), _skin(n, look, s + 40))):
        h, w = part[1].shape
        q = slice(y, y + h), slice(x, x + w)
        c, a = part[0], part[2]
        near = ndi.distance_transform_edt(a < .5, return_distances=False, return_indices=True)     # colour runs on under the cut
        C[q], H[q], A[q] = c[near[0], near[1]], part[1] * (a > .5), a
    return C.clip(0, 1), H, np.full((N, N), .04, 'f4'), METRES, A
