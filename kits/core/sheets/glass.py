"""Windows for every city: glass, horn, oiled paper or shell in lead, wood or stone bars, with its own light behind it.

    from sheets import glass
    colour, height, shine, metres, light = glass.window(glass.Window(pattern='lozenge', lead=(58, 56, 52)))
    field.save(folder, 'window', colour, height, shine, metres, glow=light)

From Gideon (kits/materials/glazier.py): every pane has its own tint and its own tilt, so one flashes while the next stays
dark, and that is what tells an eye it is glass. From Thorn: the light behind is brightest low in the middle, where the
lamp is, and the bars stay black in the light picture.

How bright a window glows is a number in the shader, and it is judged in the game, never in our renders.
"""
from dataclasses import dataclass, replace
import numpy as np
from . import field
from .field import ease, mix, noise
from .masonry import lin


@dataclass(frozen=True)
class Window:
    pattern: str = 'lozenge'            # lozenge, square, round (bull's eyes), scale (fish scales), step (stepped fret), slat (a louvre: panes=(1, rows))
    panes: tuple = (5, 5)               # across and down one metre: whole numbers, so the sheet repeats
    tints: tuple = (((96, 104, 92), 1.),)       # ((colour, share), ...)
    lead: tuple = (54, 52, 50)          # the bars
    bar: float = .010                   # their width in metres
    raised: float = .006                # how far they stand out: .003 for lead, .012 for wood
    clear: float = .7                   # 1 blown glass, 0 horn or paper: dull, veined and even
    tilt: float = .5                    # how unevenly the panes sit
    lamp: tuple = (232, 150, 70)        # the light behind
    inside: float = .55                 # how much the tint colours that light
    even: float = .55                   # 1 lit evenly, 0 a single lamp
    dirt: float = .4
    seed: int = 1


of = replace


def window(look=Window(), n=1024, metres=1.):
    s, S = look.seed * 1000 + 1100, (n, n)
    f = lambda k, lo, hi, beta=1.2, **q: noise(s + k, lo, min(hi, n // 2), beta, shape=S, **q)
    r = np.random.default_rng(s)
    y, x = (np.mgrid[0:n, 0:n].astype('f4') + .5) / n
    big, mid, fine = f(1, 2, 14), f(2, 12, 90), f(3, 60, 480, .4)
    a, b = look.panes
    X, Y = x * a + .010 * f(7, 2, 7), y * b + .010 * f(4, 2, 7)             # bars bent by hand
    size = metres / max(a, b)
    if look.pattern == 'lozenge':
        p, q = X + Y, X - Y
        i, j = np.floor(p).astype(int), np.floor(q).astype(int)
        d = np.minimum(.5 - np.abs(p % 1 - .5), .5 - np.abs(q % 1 - .5)) * .707
        u, v = p % 1 - .5, q % 1 - .5
        ident = ((i + j) % (2 * a)) * 97 + (i - j) % (2 * b)
    elif look.pattern == 'square':
        i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
        u, v = X % 1 - .5, Y % 1 - .5
        d, ident = .5 - np.maximum(np.abs(u), np.abs(v)), (i % a) * 97 + j % b
    elif look.pattern == 'slat':                            # slats lean, so light comes in thin lines between them
        i, j = np.zeros(S, int), np.floor(Y).astype(int)
        u, v = X % 1 - .5, Y % 1 - .5
        d, ident = np.maximum(.14 - np.abs(v), 0) + look.bar * .4 / size * (np.abs(v) < .14), j % b
    elif look.pattern in ('round', 'scale'):
        best, ident, u, v = np.full(S, 9., 'f4'), np.zeros(S, int), np.zeros(S, 'f4'), np.zeros(S, 'f4')
        if look.pattern == 'scale' and b % 2:
            raise ValueError('scales need an even number of rows')
        for dj in (0, 1) if look.pattern == 'scale' else (0,):
            j = np.floor(Y).astype(int) + dj
            off = .5 * (j % 2) if look.pattern == 'scale' else 0.
            i = np.floor(X + off).astype(int)
            uu, vv = X + off - i - .5, Y - j - (0. if look.pattern == 'scale' else .5)
            if look.pattern == 'scale':                     # each scale hangs over the row below
                inside = (vv >= 0) & (np.hypot(uu, np.maximum(vv - .5, 0) * 1.) < .5)
                take = inside & (best > 1)
            else:
                take = np.ones(S, bool)
            best = np.where(take, np.hypot(uu, np.maximum(vv - .5, 0)) if look.pattern == 'scale' else np.hypot(uu, vv), best)
            ident = np.where(take, (i % a) * 97 + j % b, ident)
            u, v = np.where(take, uu, u), np.where(take, vv, v)
        d = np.abs(.47 - best) if look.pattern == 'round' else np.where(best < 1, np.minimum(.5 - best, np.abs(v)), 0)
        if look.pattern == 'round':                         # small filler panes in the corners between the rounds
            ident = np.where(best > .47, ident + 31, ident)
    elif look.pattern == 'step':
        c = 10
        i, j = np.floor(X * c).astype(int) % (a * c), np.floor(Y * c).astype(int) % (b * c)
        ii, jj = i % c, j % c
        k = np.minimum(ii, c - 1 - ii) + np.minimum(jj, c - 1 - jj)
        solid = (k == 3) | (k == 4)
        from scipy.ndimage import distance_transform_edt
        t = np.tile(~solid, (3, 3))
        d = distance_transform_edt(t)[n:2 * n, n:2 * n].astype('f4') / n * a
        d = np.where(d > 0, d + look.bar * .4 / size, 0)
        near = k > 3
        u, v = np.where(near, X % 1 - .5, (X + .5) % 1 - .5), np.where(near, Y % 1 - .5, (Y + .5) % 1 - .5)
        ident = np.where(k > 3, np.floor(X).astype(int) % a * 97 + np.floor(Y).astype(int) % b, np.floor(X + .5).astype(int) % a * 97 + np.floor(Y + .5).astype(int) % b + 31)
    else:
        raise ValueError(look.pattern)
    ident = ident % 4096
    d = d * size                                            # metres to the middle of the nearest bar
    pane = ease(d, look.bar * .42, look.bar * .42 + .0022)
    tints = lin(np.array([c for c, _ in look.tints], 'f4'))
    share = np.array([q for _, q in look.tints])
    T = tints[r.choice(len(tints), 4096, p=share / share.sum())][ident]
    val = r.normal(0, .22, 4096).clip(-.45, .5)[ident]
    ripple = np.sin(26 * np.hypot(u, v) + 2 * mid) if look.pattern == 'round' else .8 * mid + .5 * f(5, 20, 60)
    vein = f(6, 2, 30, .9, stretch=.14)
    tone = 1 + val + look.clear * .08 * ripple + (1 - look.clear) * (.16 * vein + .06 * fine) + .06 * big
    dirt = look.dirt * ease(1 - d / .03 + .4 * mid + .3 * big, .2, 1.5) * pane
    c = T * tone[..., None].clip(.2, 2) * (1 - .55 * dirt)[..., None]
    bars = lin(look.lead) * (1 + .12 * mid + .10 * fine)[..., None].clip(.4, 1.6)
    c = mix(bars, c, pane)
    g = r.normal(0, look.tilt, (4096, 2))
    h = look.raised * (1 - pane) * (.6 + .4 * np.sqrt(np.clip(1 - (d / (look.bar * .6)) ** 2, 0, 1)))
    h = h + pane * (.030 * size * (g[ident, 0] * u + g[ident, 1] * v) + .00035 * look.clear * ripple + .0001 * fine)
    shine = pane * (.16 + .74 * look.clear) * (1 - .7 * dirt) + (1 - pane) * .22
    lamp = look.even + (1 - look.even) * 1.25 * np.exp(-((x - .5) ** 2 + (y - .60) ** 2) * 7)
    tintlight = mix(np.ones(3, 'f4'), T / T.max(-1, keepdims=True), np.full(S, look.inside, 'f4'))
    light = lin(look.lamp) * tintlight * (lamp * pane * (1 - .6 * dirt) * (1 + .8 * val + .10 * ripple * look.clear + .14 * vein * (1 - look.clear)))[..., None]
    return c.clip(0, 1), h.astype('f4'), shine.clip(0, 1).astype('f4'), metres, light.clip(0, 1)


HOURS = dict(day=((150, 164, 158), (196, 206, 204), (88, 106, 84)), dusk=((92, 104, 118), (72, 92, 124), (22, 30, 36)))          # what stands low, the sky over it, and leaves before it


def sky(hours=HOURS, n=1024, metres=2., seed=19):
    """What is out of doors as a room sees it through a hole in its wall: one strip of the sheet for each hour, far trees in the mist at its foot and leaves near by. It is all light: a
    room's lamps do not reach it. Strips from the sheet's top in the order of `hours`: strip k of n takes v from 1-(k+1)/n to 1-k/n."""
    S = (n, n)
    f = lambda i, lo, hi, q=1.: noise(seed*100+i, lo, hi, 1.1, stretch=q, shape=S)
    y = (np.arange(n)/n*len(hours)) % 1          # 0 at a strip's head
    y = y[:, None]
    ridge = .60+.10*f(1, 2, 9)[:1]+.05*f(2, 8, 40)[:1]
    far = ease(y+.03*f(3, 8, 60), ridge-.03, ridge+.05)*(.55+.12*f(4, 6, 50))
    near = ease(f(5, 5, 30)+.75*f(6, 14, 70)+1.5*np.abs(y-.42)-2.0, 0, .5)*.35
    c = np.zeros((*S, 3), 'f4')
    for k, (low, high, leaf) in enumerate(hours.values()):
        a, b = round(k*n/len(hours)), round((k+1)*n/len(hours))
        q = mix(np.broadcast_to(lin(high), (b-a, n, 3)), lin(low), ease(y[a:b], .1, .9)*np.ones((b-a, n)))
        q = mix(q, lin(leaf)*1.5, far[a:b])
        c[a:b] = mix(q, lin(leaf)*(1+.3*f(7, 20, 90)[a:b, :, None]), near[a:b])
    c = c.clip(0, 1)
    return c*.12, np.zeros(S, 'f4'), np.full(S, .04, 'f4'), metres, c


def four(looks, n=1024, metres=1.):
    """Four windows on one sheet, so a room or a street of mixed windows is one draw: (window(...)'s five, cells by name).

        r, cells = four(dict(hall=Window(...), bedroom=Window('slat', (1, 11)), ...))
        u0, v0, u1, v1 = cells['hall']      # v from the sheet's TOP. Each cell is one whole window: it does not repeat"""
    if len(looks) != 4:
        raise ValueError('four windows to a sheet')
    parts = [window(w, n // 2, metres) for w in looks.values()]
    join = lambda i: np.concatenate([np.concatenate([parts[0][i], parts[1][i]], 1), np.concatenate([parts[2][i], parts[3][i]], 1)], 0)
    cells = {k: (i % 2 / 2 + .002, i // 2 / 2 + .002, i % 2 / 2 + .498, i // 2 / 2 + .498) for i, k in enumerate(looks)}
    return (join(0), join(1), join(2), 2 * metres, join(4)), cells


def silk(colours=((236, 168, 92), (206, 62, 44), (92, 120, 176)), n=256, bright=1.):
    """Oiled silk or paper with a flame behind it, one colour beside another across the sheet, for lanterns: (window(...)'s five). The third colour of three has u from 2/3 to 1."""
    f = lambda k, a, b, **q: field.noise(k, a, b, shape=(n, n), **q); y, x = np.mgrid[0:n, 0:n] / n; hue = np.array([lin(c) for c in colours], 'f4')[np.minimum((x * len(colours)).astype(int), len(colours) - 1)]
    thread = field.noise(132, 60, 120, .5, stretch=4., shape=(n, n)); c = np.clip(.74 + .06 * f(131, 2, 12) + .05 * thread, 0, 1)[..., None] * hue
    return c, (.001 * thread).astype('f4'), np.full((n, n), .3, 'f4'), 1., c * ((.40 + .35 * np.sin(np.pi * y)) * bright)[..., None]
