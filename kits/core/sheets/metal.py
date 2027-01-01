"""Forged and cast metal for every city: iron, bronze, copper, brass, lead and the skins age gives them.

    from sheets import metal
    colour, height, shine, metres = metal.pair(metal.Metal(), metal.of(metal.BRONZE, green=.6))
    IRON = craft.Stock('metal', metal.rows(0), metal.METRES, 'iron', whole=metal.EDGED)
    LOOKS = dict(metal=dict(**metal.LOOK))                  # gloss and specular for the game's file

Skyrim has no metalness, so metal is a matter of light. Measured on 61 metal sheets in 1,324 of its own models:
* The colour is dark: the middle of the Dwemer sheets is sRGB 60 48 24, of Markarth's iron door 33 28 24.
* The shine (the normal map's alpha) is LOW nearly everywhere, 10 to 60 of 255, and climbs to 80 to 140 only on what is
  rubbed. It follows the colour (0.8 to 0.97 correlated): bright metal shines, dark skin does not. Even shine reads as stone.
* The highlight is tight: gloss 80 to 400 with specular .5 to 1. Bronze, brass and polished iron also mirror a cube map.
So the eye is given four things, and each has a cause:
* Facets. A hammer leaves shallow dishes that meet in crisp ridges, and the ridges are what gets rubbed bright.
* Direction. A file and a scraper leave lines along the bar. Cast work has a fine skin and no dishes.
* Edges. `rows` gives a strap and a bar with their own two edges painted: bright on the edge, dirt lying just inside it.
* Water. Rust starts at the edges and in the dishes and runs down from there. Verdigris lies in the hollows as a powder.
It is never spots spread evenly by noise.

`pair` puts two metals on one sheet, the first in the top half and the second in the bottom, so a lamp of iron and bronze
is one draw. Each half has the rows of ROWS. It repeats along U only.
"""
from dataclasses import dataclass, replace
import numpy as np
from scipy.spatial import cKDTree
from .field import ease, mix, noise
from .masonry import lin

METRES = .5             # half a metre across, so a strap of 60 mm has 120 texels
LOOK = dict(gloss=160., spec=1.)
ROWS = dict(plate=(0, .50), strap=(.51, .74), bar=(.75, .90), worn=(.91, 1.))        # of one half, from its top
EDGED = ('strap', 'bar')                    # these carry their own edges: always lay the whole row across the piece


@dataclass(frozen=True)
class Metal:
    """Colours are sRGB 0 to 255. Shares run from 0 to 1. This is a black, hammered, oiled iron."""
    base: tuple = (50, 47, 45)
    bright: tuple = (136, 131, 124)     # where hands, ropes and hinges rub it
    skin: tuple = (31, 28, 27)          # the dull oxide in the dishes and beside the edges
    blows: float = 11.                  # radius of a hammer's dish in mm; 0 for a cast or rolled face
    dents: float = .85                  # its depth in mm
    drawn: float = .5                   # file lines along the bar
    chased: float = 0.                  # a cast face: fine skin, scraped across
    pits: float = .4                    # casting holes and corrosion
    skinned: float = .6                 # how much of the oxide skin is left
    rub: float = .35                    # how much is rubbed bright
    rust: float = 0.                    # red brown, from the edges, running down. For iron in a wet climate
    grain: float = 0.                   # of that rust: 0 lies in patches, 1 is a fine bloom of many browns over the whole face
    rusty: tuple = (112, 62, 34)        # its light tone
    green: float = 0.                   # verdigris in the hollows. For copper and bronze near salt or rain
    greencolour: tuple = (88, 124, 106)
    gloss: float = .80                  # the shine of the brightest metal
    seed: int = 1


IRON = Metal()
BRONZE = Metal(base=(92, 63, 34), bright=(190, 142, 76), skin=(50, 36, 24), blows=0., dents=.3, drawn=.2, chased=.6, gloss=.95)
LEAD = Metal(base=(84, 86, 88), bright=(128, 130, 132), skin=(66, 67, 66), blows=0., drawn=.1, chased=.2, pits=.2, rub=.15, gloss=.25)
# Gold leaf over a domed cap or a finial: smooth, soft lights, a warm brown where the leaf has worn to its size. Real gold is dark in a
# diffuse sheet and lit by its shine; paint it yellow and it reads as plastic.
GILT = Metal(base=(150, 104, 40), bright=(226, 178, 88), skin=(92, 58, 28), blows=0., dents=.15, drawn=.1, chased=.35, pits=.15, skinned=.35, rub=.5, gloss=1.)
of = replace


def rows(i):
    """The rows of a pair's first or second metal, for craft.Stock, inset past the filter's reach."""
    return {k: ((i + a) / 2 + .004, (i + b) / 2 - .004) for k, (a, b) in ROWS.items()}


def half(i):
    """v range of the open face of a pair's first or second metal."""
    return rows(i)['plate']


def _dishes(seed, w, h, radius, ppmm):
    """A hammered face: (height, -1 in the middle of a dish and up to its rim; ridge 0..1). Dishes meet in crisp lines."""
    r = np.random.default_rng(seed)
    W, H = w / ppmm, h / ppmm
    n = max(8, int(W * H / (1.9 * radius * radius)))
    p = np.column_stack((r.uniform(0, W, n), r.uniform(-radius, H + radius, n)))
    size = r.uniform(.75, 1.35, n)
    p3, s3 = np.concatenate([p - [W, 0], p, p + [W, 0]]), np.tile(size, 3)
    y, x = np.mgrid[0:h, 0:w].astype('f4') / ppmm
    warp = noise(seed + 9, 4, 60, 1.2, shape=(h, w)) * radius * .10
    q = np.column_stack(((x + warp).ravel(), (y * 1.18 - warp).ravel()))
    d, i = cKDTree(p3 * [1, 1.18]).query(q, k=5)
    e = np.sort((d / (radius * s3[i])) ** 2, 1)                 # smaller blows own less ground
    return np.minimum(e[:, 0], 1.6).reshape(h, w).astype('f4') - 1, np.exp(-(e[:, 1] - e[:, 0]) * 3.2).reshape(h, w).astype('f4')


def _run(a, reach, axis, wrap):
    """What a stain leaves below itself: a trail that fades over `reach` texels, one way."""
    a = np.moveaxis(a, axis, 0)
    out, k, c = np.empty_like(a), np.exp(-1 / reach), np.zeros_like(a[0])
    for _ in range(2 if wrap else 1):
        for i in range(len(a)):
            c = np.maximum(c * k, a[i])
            out[i] = c
    return np.moveaxis(out, 0, axis)


def _metal(look, w, h, metres):
    s, S = look.seed * 1000 + 300, (h, w)
    ppmm = w / metres / 1000

    def f(k, lo, hi, beta=.9, stretch=1.):
        return noise(s + k, lo, min(hi, w // 2), beta, stretch * w / h, shape=S)
    big, mid, speck = f(2, 2, 9, 1.2), f(3, 10, 70, 1.1), f(4, 120, 512, .2)
    # Where each texel lies in its row: mm to the nearest edge (far away on the open face), and how worn the row is.
    y = (np.arange(h) + .5) / h
    edge, worn, down = np.full(h, 99.), np.zeros(h), np.zeros(h)
    for k, (a, b) in ROWS.items():
        inside = (y >= a - .005) & (y < b + .005)
        if k in EDGED:
            edge[inside] = (np.minimum(y - a, b - y)[inside] * h / ppmm).clip(0)
        worn[inside] = dict(plate=0, strap=.05, bar=.18, worn=.6)[k]
        down[inside] = k == 'bar'                               # water runs along a hanging bar, across a strap
    edge, worn, down = edge[:, None] + .55 * mid + .22 * f(11, 40, 200, .8), worn[:, None], down[:, None]
    lip = (1 - ease(edge, .4, 1.9)) * (.75 + .25 * ease(big + .5 * mid, -1, .8))                               # the arris itself
    lee = np.exp(-((edge - 4.2) / 2.2) ** 2)                    # dirt lies just inside it
    if look.blows:
        dish, ridge = _dishes(s, w, h, look.blows, ppmm)
        fine, r2 = _dishes(s + 1, w, h, look.blows * .42, ppmm)
        height, ridge = look.dents * (dish + .16 * fine), np.maximum(ridge, .3 * r2)
        low = ease(-dish, .35, 1.)
    else:
        height = look.dents * (.45 * mid + .10 * f(12, 60, 400, .5))
        ridge, low = .55 * ease(big + .25 * mid, -.6, 2.4), ease(-mid - .3 * big, .2, 2.)
    lines = f(5, 3, 480, .15, .03) * ease(big + .4 * mid, -1.2, .8)        # long, thin, in patches, along the bar
    height = height + .035 * look.drawn * lines
    if look.chased:
        c = f(6, 6, 480, .35, 5.) * ease(f(13, 3, 12), -.6, 1.)
        height = height + .035 * look.chased * c
        lines = lines * look.drawn + c * look.chased
    pit = look.pits * ease(speck * .55 + mid * .5 + .3 * low, 1.35, 2.1)
    height = height - .12 * pit - .35 * lip
    # Oxide: in the dishes, inside the edges, thick in some places and thin in others. Never on a ridge.
    dull = np.clip(look.skinned * (.55 + .30 * big + .5 * low + .7 * lee) * (1 - .85 * ridge) * (1 - lip) * (1 - worn), 0, 1)
    rub = np.clip(look.rub * (.26 * ridge * ease(big + .3 * mid, -1.6, 1.6) * (1 + .22 * lines) + .10 * np.clip(lines, 0, 3)) + lip * (.45 + .55 * look.rub)
                  + worn * (.45 + .5 * look.rub) * (1 - .4 * low), 0, 1)
    tone = 1 + .07 * big + .04 * mid + .035 * lines + .025 * speck
    c = mix(lin(look.base) * tone[..., None], lin(look.skin) * (1 + .05 * mid)[..., None], dull)
    c = mix(c, lin(look.bright) * (1 + .06 * lines)[..., None].clip(.6, 1.5), .62 * rub)
    shine = look.gloss * (.16 + .02 * lines + .84 * rub ** 1.2) * (1 - .8 * dull) * (1 - .6 * pit)
    c = c * (1 - .5 * pit)[..., None]
    if look.rust:
        seat = .8 * lee + .45 * low + .55 * f(7, 2, 14, 1.3) + .22 * mid + .12 * speck - .45 * ridge - .5 * worn
        t = 1.75 - 1.75 * look.rust
        bloom = look.grain and .75 * f(15, 30, 180, .7) + .55 * f(16, 150, 512, .3) + .25 * mid
        if look.grain:
            seat = seat * (1 - .62 * look.grain) + look.grain * bloom + .2 * look.grain
        a = ease(seat, t, t + .5 + .8 * look.grain)
        drops = ease(seat + .5 * f(9, 30, 200, .5), t + .55, t + .9)
        fall = _run(drops, 16 * ppmm, 0, False) * (1 - down) + _run(drops, 45 * ppmm, 1, True) * down
        fall = np.clip(fall * (.75 + .25 * (f(10, 20, 220, .6, 9.) * (1 - down) + f(14, 20, 220, .6, .08) * down)), 0, 1)
        c = mix(c, lin((104, 58, 32)) * (1 + .1 * mid)[..., None], .55 * fall * (1 - a))
        rust = mix(np.broadcast_to(lin(look.rusty), c.shape), lin((56, 34, 25)), ease(seat, t + .35, t + 1.2))
        c = mix(c, rust * (1 + .12 * speck + .08 * mid)[..., None].clip(.4, 1.7), .92 * a)
        shine = shine * (1 - .93 * a) * (1 - .6 * fall)
        height = height + a * (.05 + .035 * speck + .03 * mid)
    if look.green:
        seat = .8 * lee + .45 * low + .55 * f(8, 2, 14, 1.3) + .22 * mid + .12 * speck - .9 * ridge - .5 * worn
        t = 1.75 - 1.75 * look.green
        a = ease(seat, t, t + .8)
        c = mix(c, lin(look.greencolour) * (.55 + .30 * ease(seat, t + .3, t + 1.3) + .05 * speck + .06 * mid)[..., None].clip(.2, 1.4), .85 * a)
        shine = shine * (1 - .9 * a)
        height = height + a * .02 * speck
    return c.clip(0, 1).astype('f4'), (height * .001).astype('f4'), np.clip(shine, .01, 1).astype('f4')


def metal(look=IRON, n=1024, metres=METRES):
    """One metal over the whole sheet, its rows twice as tall as `pair`'s."""
    return *_metal(look, n, n, metres), metres


def pair(first=IRON, second=BRONZE, n=1024, metres=METRES):
    a, b = _metal(first, n, n // 2, metres), _metal(second, n, n // 2, metres)
    return *[np.concatenate(v, 0) for v in zip(a, b)], metres
