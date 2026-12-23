"""Forged and cast metal for every city: iron, bronze, copper, brass, lead and the skins age gives them.

    from sheets import metal
    colour, height, shine, metres = metal.pair(metal.Metal(), metal.of(metal.BRONZE, green=.6))

What made Gideon's cranes, gates and lamps look like real metal (kits/materials/forgeskin.py), as settings:
* The surface is built from hammer blows, some thousands of overlapping dents, each eating part of the last one's rim.
  Noise never looks forged. Two sizes: the shaping hammer first, the finishing hammer over it.
* Oxide gathers in the dents and the high parts are rubbed bright, so SHINE follows the shape. That is what the eye reads
  as metal in Skyrim, whose colour maps know nothing of metalness: a dark colour with bright, broken highlights.
* The colour is far darker than people paint it. Iron is near black brown; bronze is brown before it is gold.

`pair` puts two metals on one sheet, the first in the top half and the second in the bottom, so a lamp of iron and bronze
is one draw. It repeats along U only; take v from `half(0)` or `half(1)`. `metal` is one metal, repeating both ways.
"""
from dataclasses import dataclass, replace
import numpy as np
from .field import blur, ease, mix, noise
from .masonry import lin

METRES = 1.


@dataclass(frozen=True)
class Metal:
    """Colours are sRGB 0 to 255. Shares run from 0 to 1. This is a black, hammered, oiled iron."""
    base: tuple = (62, 58, 54)
    bright: tuple = (128, 122, 114)     # where hands, ropes and hinges rub it
    skin: tuple = (52, 42, 34)          # the dull oxide in the dents
    blows: float = 15.                  # radius of the shaping hammer's mark in mm; 0 for a cast or rolled face
    dents: float = .9                   # their depth in mm
    fine: float = 6.                    # radius of the finishing hammer's mark
    drawn: float = .5                   # fibres drawn out along the bar (wrought iron), along U
    chased: float = 0.                  # scraper strokes across the work (cast bronze)
    pits: float = .5                    # casting holes and corrosion
    skinned: float = .6                 # how much of the oxide skin is left
    rub: float = .35                    # how much is rubbed bright
    rust: float = 0.                    # red brown, runs down. For iron in a wet climate
    green: float = 0.                   # verdigris. For copper and bronze near salt or rain
    greencolour: tuple = (84, 114, 98)
    gloss: float = .75                  # the brightest highlight
    seed: int = 1


IRON = Metal()
BRONZE = Metal(base=(116, 78, 46), bright=(196, 148, 86), skin=(74, 58, 42), blows=18., dents=.7, fine=5., drawn=0., chased=.6, gloss=.9)
LEAD = Metal(base=(104, 106, 108), bright=(148, 150, 152), skin=(128, 128, 122), blows=0., fine=0., drawn=.1, pits=.2, rub=.15, gloss=.35)
of = replace


def half(i):
    """v range of a pair's first or second metal, from the sheet's top, inset past the filter's reach."""
    return (.008 + .5 * i, .492 + .5 * i)


def _hammer(seed, w, h, radius, depth, metres):
    """Overlapping dents in mm. Each new blow flattens part of what it lands on and lifts a faint rim."""
    r = np.random.default_rng(seed)
    ppmm = w / metres / 1000
    f = np.zeros((h, w), 'f4')
    count = int(w / ppmm * h / ppmm / (radius * radius) * .62)
    reach = int(np.ceil(1.5 * radius * ppmm))
    o = np.arange(-reach, reach + 1)
    q, p = np.meshgrid(o / ppmm, o / ppmm)
    for i, j in zip(r.integers(w, size=count), r.integers(h, size=count)):
        s = radius * r.uniform(.48, 1.42)
        a = r.uniform(-1.6, 1.6)
        c, t = np.cos(a), np.sin(a)
        d = ((q * c + p * t) / s) ** 2 + ((p * c - q * t) / (s * r.uniform(.5, .92))) ** 2
        k = np.maximum(0, 1 - d)
        rows = np.ix_((j + o) % h, (i + o) % w)
        z = f[rows]
        g = r.uniform(.34, 1) * depth
        f[rows] = z * (1 - .55 * k) - g * k ** 1.22 + .085 * g * np.maximum(0, 1 - np.abs(d - .92) * 5)
    return f


def _metal(look, w, h, metres):
    s, S = look.seed * 1000 + 300, (h, w)
    tall = w // h
    def f(k, lo, hi, beta=.9, stretch=1.):
        return noise(s + k, lo, min(hi, w // 2), beta, stretch * tall, shape=S)
    dent = np.zeros(S, 'f4')
    if look.blows:
        dent += _hammer(s, w, h, look.blows, look.dents, metres)
    if look.fine:
        dent += _hammer(s + 1, w, h, look.fine, look.dents * .34, metres)
    big, mid, speck = f(2, 3, 24, 1.3), f(3, 14, 140), f(4, 90, 500, .3)
    low = -(dent - blur(dent, w / 60)) / (dent.std() + .05)     # 1 deep in a dent, -1 on its rim
    skin = ease(.55 * low + .5 * big + .35 * mid + .22 * speck, .9 - 1.6 * look.skinned, 2.1 - 1.6 * look.skinned)
    pit = look.pits * ease(.8 * speck + .7 * mid + .3 * low, 1.9, 3.2)
    height = dent + .06 * mid + .05 * speck - .5 * pit - .12 * skin
    tone = 1 + .10 * big + .07 * mid + .05 * speck - .20 * np.clip(low, -1.5, 1.5) * .5
    if look.drawn:
        d = f(5, 2, 44, .5, .1)
        height += .09 * look.drawn * d
        tone += .05 * look.drawn * d
    if look.chased:
        d = f(6, 4, 480, .5, 9.) * (1 - skin)
        height += .06 * look.chased * d
        tone += .045 * look.chased * d
    c = lin(look.base) * tone[..., None].clip(.35, 1.7)
    c = mix(c, lin(look.skin) * (1 + .10 * mid + .10 * speck)[..., None].clip(.5, 1.6), .75 * skin)
    rub = look.rub * ease(-.8 * low + .55 * big - .3 * skin, .1, 1.7)
    c = mix(c, lin(look.bright) * (1 + .08 * speck)[..., None], .75 * rub)
    shine = look.gloss * (.42 + .16 * np.clip(-low, -1, 1.5) - .26 * skin + .55 * rub)
    for amount, colour, k in ((look.rust, (92, 56, 36), 7), (look.green, look.greencolour, 8)):
        if not amount:
            continue
        a = ease(.6 * f(k, 3, 60, 1.2) + .35 * f(k + 10, 3, 90, 1.2, .3) + .35 * low + .14 * speck + .3 * mid, 1.25 - 1.9 * amount, 2.3 - 1.9 * amount)
        c = mix(c, lin(colour) * (1 + .20 * speck + .16 * mid)[..., None].clip(.4, 1.8), .85 * a)
        height += a * (.10 + .10 * speck)
        shine = shine * (1 - .8 * a)
    return c.clip(0, 1), (height * .001).astype('f4'), np.clip(shine - .3 * pit, .02, 1).astype('f4')


def metal(look=IRON, n=1024, metres=METRES):
    return *_metal(look, n, n, metres), metres


def pair(first=IRON, second=BRONZE, n=1024, metres=METRES):
    a, b = _metal(first, n, n // 2, metres), _metal(second, n, n // 2, metres)
    return *[np.concatenate(v, 0) for v in zip(a, b)], metres
