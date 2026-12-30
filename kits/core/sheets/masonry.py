"""Stone for every city: walls, footings, paving and roof slabs from one recipe, told apart by the city's own settings.

    from sheets import masonry
    colour, height, shine, metres = masonry.stone(masonry.Stone(base=(168, 150, 124), tool='comb', moss=.2))

How it works, and where each part came from. Every block takes its own cut of a real stone's grain (a CC0 photograph), so
no two match (Tsonac's rooms). Corners break, moss sits in the hollows and rain draws dark runs (Tsonac's streets). The
joint's width wanders and some blocks nearly touch: an even dark outline round every block is what reads as a cartoon.

Change MORE THAN COLOUR between two cities: the size and shape of the blocks, how they were faced, how they are bedded,
how many kinds of stone the masons mixed, and what the climate did afterwards.
"""
from dataclasses import dataclass, replace
import numpy as np
from . import field
from .field import cavity, courses, develop, ease, mix, noise, scatter

METRES = 4.


def lin(c):
    c = np.asarray(c, 'f4') / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype('f4')


@dataclass(frozen=True)
class Stone:
    """Colours are sRGB 0 to 255, lengths are metres, shares run from 0 to 1."""
    base: tuple = (150, 136, 116)
    pale: tuple = (188, 176, 154)       # rubbed edges and fresh chips
    joint: tuple = (72, 62, 52)         # mortar, clay or plain dirt
    others: tuple = ()                  # ((colour, share), ...): other stones the masons mixed in
    grain: str = 'rock_08'              # rock_01 fine, rock_05 rubbed, rock_08 dressed, quarry_wall split, dark_rock volcanic
    lay: str = 'courses'                # courses, or slabs: irregular stones cut to fit
    high: tuple = (.30, .52)            # height of a course
    long: tuple = (.50, 1.15)           # length of a block
    flat: float = 1.                    # slabs: how much wider than high they lie. 1.8 to 2.4 is a fieldstone wall, brought to no course
    even: int = 7                       # slabs: how alike in size they are; 2 gives a wall of big stones with small ones packed between
    slabs: int = 30                     # how many slabs in the 16 square metres, for lay='slabs'
    gap: float = .012                   # width of the joint
    deep: float = .010                  # how far the joint lies back
    proud: float = .005                 # how unevenly the faces stand
    tilt: float = .003                  # how unevenly the faces lean
    rough: float = .0028                # depth of the grain
    corner: float = .030                # roundness of the corners
    crooked: float = .006               # how far the joints wander
    split: float = 0.                   # share of blocks that are really two
    chips: float = .4                   # broken arrises
    pits: float = .5                    # weathered holes
    tool: str = 'none'                  # none, comb (slanting chisel), peck (stone hammer), margin (drafted edge)
    vary: float = .6                    # difference in tone from block to block
    flush: float = 0.                   # mortar smeared over the joints
    moss: float = 0.
    mosscolour: tuple = (82, 90, 42)
    belly: float = .004                 # how far a block swells between its edges: what makes a wall look built, not tiled
    stain: float = .4                   # weather in patches a metre or two wide, straight across the blocks
    tooled: float = 1.                  # share of the blocks that still show `tool`
    runs: float = 0.                    # dark runs left by rain
    worn: float = 0.                    # polished by feet or hands: paler, smoother, shinier
    wet: float = 0.                     # standing damp: darker and shinier in the low parts
    shine: float = .13
    depth: float = 1.                   # contrast and relief beside Skyrim's own: see field.develop
    seed: int = 1


def of(look, **change):
    """The same stone in another place: masonry.of(WALL, moss=.6, runs=.8) for its footing."""
    return replace(look, **change)


def _slabs(seed, count, n, crooked, flat=1., even=7):
    """Irregular stones cut to fit, never in rows. The same answers as field.courses. flat: how much wider than high they lie; even: how alike in size they are made."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    span = METRES
    box = np.array((span, span * flat))
    p = r.random((count, 2)) * box
    c = (np.arange(n) + .5) / n * span
    X, Y = np.meshgrid(c, c)
    wx, wy = [noise(seed + k, 2, 30, 1.6, shape=(n, n)) * crooked * 2.4 for k in (1, 2)]
    G = np.column_stack(((X + wx).ravel() % span, ((Y + wy).ravel() % span) * flat))
    small = np.random.default_rng(1).random((24000, 2)) * box
    for _ in range(even):                                      # even the cells out, or slivers appear
        i = cKDTree(p, boxsize=box).query(small, p=5)[1]
        d = (small - p[i] + box / 2) % box - box / 2
        w = np.bincount(i, minlength=count).clip(1)
        p = (p + np.column_stack([np.bincount(i, d[:, a], count) / w for a in (0, 1)])) % box
    dd, ii = cKDTree(p, boxsize=box).query(G, k=2, p=5, workers=4)
    a = ((G - p[ii[:, 0]] + box / 2) % box - box / 2) * 2
    ppm = n / span
    return ii[:, 0].reshape(n, n), ((dd[:, 1] - dd[:, 0]) / 2 * ppm).reshape(n, n).astype('f4'), a.reshape(n, n, 2).astype('f4'), count


def _halve(ident, d, local, count, seed, share):
    """Some blocks are two: one laid on the other."""
    r = np.random.default_rng(seed)
    cut = np.where(r.random(count) < share, r.uniform(-.24, .24, count), 9.)[ident]
    high = np.zeros(count, 'f4')
    np.maximum.at(high, ident.ravel(), d.ravel())
    v = local[..., 1]
    return np.where(v > cut, ident + count, ident), np.where(cut < 2, np.minimum(d, np.abs(v - cut) * high[ident]), d), count * 2


def _grain(name, n):
    k = field.N // n
    return [a.reshape(n, k, n, k).mean((1, 3)) if k > 1 else a for a in field.grain(name)]


def stone(look=Stone(), n=2048):
    """Colour (linear), height in metres, shine, metres across. 2048 for walls and floors near the player."""
    s, ppm, S = look.seed * 1000, n / METRES, (n, n)
    f = lambda k, lo, hi, beta=1.5, **q: noise(s + k, lo, min(hi, n // 2), beta, shape=S, **q)
    g = np.random.default_rng(s + 90)
    if look.lay == 'slabs':
        ident, d, local, count = _slabs(s, look.slabs, n, look.crooked, look.flat, look.even)
    else:
        ident, d, local, count = courses(s, [v * ppm for v in look.high], [v * ppm for v in look.long], warp=look.crooked * ppm, round_=look.corner * ppm, shape=S)
    if look.split:
        ident, d, count = _halve(ident, d, local, count, s + 4, look.split)
    det, hd = _grain(look.grain, n) if look.lay == 'slabs' and look.slabs == 1 else scatter(ident, count, s + 3, *_grain(look.grain, n))
    if look.lay == 'slabs' and look.slabs == 1: d = np.full_like(d, 9e5)     # one stone's own face has no edge in it: its sheet runs on without a joint
    d = d / ppm                                             # metres from here on
    chips, fine, big = f(7, 8, 90), f(8, 60, 420, .7), f(9, 2, 12)
    # The joint opens and closes along its length, and every block has its own fit.
    half = look.gap / 2 * (1 + .55 * f(10, 6, 60)) * g.uniform(.45, 1.5, count)[ident]
    edge = d - half.clip(0) + chips * look.gap * (.04 + .24 * look.chips)
    ease_ = .006 + look.corner * .45
    bed = ease(edge, 0, ease_)
    broken = look.chips * ease(f(11, 5, 90, 1.7), .9, 1.9) * np.exp(-np.maximum(edge, 0) / .05)
    h = look.deep * bed * (1 - .8 * look.flush) + look.rough * hd * (.35 + .65 * bed) * (1 - .6 * look.worn)
    h += (g.uniform(-1, 1, count) * look.proud)[ident] * bed
    h += (g.uniform(-1, 1, count)[ident] * local[..., 0] + g.uniform(-1, 1, count)[ident] * local[..., 1]) * look.tilt * bed
    swell = look.belly * g.uniform(.3, 1.6, count)[ident] * (1 - np.exp(-np.maximum(edge, 0) / .055))
    h += swell * (1 + .35 * f(21, 4, 26))                   # lopsided, or every block is a cushion
    h += .0014 * chips * bed - broken * (.006 + look.deep * .5)
    pits = look.pits * ease(-fine, 1.35, 2.3) * bed
    h -= .0024 * pits
    # What each block is made of.
    kinds = np.array([look.base] + [c for c, _ in look.others], 'f4')
    share = np.array([1 - sum(q for _, q in look.others)] + [q for _, q in look.others])
    C = lin(kinds)[g.choice(len(kinds), count, p=share)][ident]
    pale, joint = lin(look.pale), lin(look.joint)
    tone = (g.normal(0, .17, count).clip(-.32, .32) * look.vary)[ident] + .035 * f(12, 3, 40) + .03 * big
    warm = (g.normal(0, .05, count) * look.vary)[ident] + .03 * f(13, 2, 18)
    c = C * (1 + tone)[..., None] * (1 + warm[..., None] * np.array((1, .15, -1), 'f4'))
    c = c * np.clip(det, .4, 1.7)[..., None] ** 1.25
    if look.tool != 'none':
        on = (np.random.default_rng(s + 91).random(count) < look.tooled)[ident].astype('f4')
        y, x = np.mgrid[0:n, 0:n].astype('f4') / n
        lean = g.uniform(-.35, .35, count)[ident]
        if look.tool == 'comb':                             # a toothed chisel drawn slantwise, a new slant each block
            a = .7 + lean
            t = np.sin(2 * np.pi * METRES * 21 * (x * np.sin(a) + y * np.cos(a)) + 1.3 * f(14, 3, 22)) * ease(f(15, 2, 14), -.5, .9)
            t = t * on
            h += .0008 * t * bed
            c *= (1 + .045 * t * bed)[..., None]
        elif look.tool == 'peck':
            t = ease(f(16, 90, 240, .3), .35, 1.5) * on
            h -= .0017 * t * bed
            c *= (1 + .07 * t * bed)[..., None]
        elif look.tool == 'margin':                         # a flat drafted border round a rougher face
            t = ease(edge + .012 * chips, .030, .062)
            h += (.006 + .0022 * chips) * t * on
            c *= (1 - on * (.03 - .05 * t))[..., None]
            c = mix(c, pale, .20 * on * ease(edge, .030, .045) * (1 - ease(edge, .050, .068)))
        else:
            raise ValueError(look.tool)
    c = mix(c, pale, (.34 * ease(cavity(h, n / 340), .3, 1) + .5 * broken).clip(0, .7) * bed)
    c *= (1 - .45 * pits)[..., None]
    fill = (1 - ease(edge, -look.gap * .2, ease_ * .55)) * (.80 + .12 * chips).clip(.45, .95)
    if look.flush:
        fill = np.maximum(fill, look.flush * ease(.05 * look.flush - edge + .012 * f(17, 6, 60), 0, .02))
    c = mix(c, joint * (1 + .10 * fine)[..., None].clip(.6, 1.4), fill)
    shine = look.shine * (.4 + .6 * bed)
    if look.stain:                                          # one wall, one weather: it does not stop at a joint
        a, b = ease(f(22, 2, 14, 1.5) + .35 * chips, .1, 1.8) * look.stain, ease(f(23, 2, 10, 1.5) + .25 * chips, .3, 1.9) * look.stain
        c = c * (1 - .42 * a)[..., None] * (1 - b[..., None] * np.array((.10, .22, .42), 'f4'))
    if look.runs:
        run = ease(f(18, 2, 120, 1.2, stretch=7.), .3, 2.2) * look.runs
        c *= (1 - .46 * run)[..., None]
    if look.worn:
        w = look.worn * ease(f(19, 2, 12), -.9, 1.) * ease(edge, .006, .07)
        c = mix(c, pale * .95, .30 * w)
        shine = shine + .40 * w
    if look.moss:
        m = ease(look.moss * 1.7 - .95 + .34 * big + .30 * chips + .7 * (1 - ease(edge, 0, .07)) * look.moss ** .5, 0, 1) * (.62 + .38 * fine).clip(0, 1)
        c = mix(c, lin(look.mosscolour) * (1 + .30 * fine + .12 * chips)[..., None].clip(.4, 1.8), .8 * m)
        h += .0035 * m * (1 + .5 * fine)
        shine = shine * (1 - .7 * m)
    if look.wet:
        w = look.wet * ease(.9 * f(20, 2, 14, 1.4) + .9 * (1 - bed) - 60 * (h - look.deep), -.6, .8)
        c *= (1 - .34 * w)[..., None]
        shine = shine + .62 * w
    return *develop(c.clip(0, 1), h.astype('f4'), np.clip(shine, 0, 1).astype('f4'), METRES, 'stone', look.depth), METRES


from .plaster import Plaster, plaster  # noqa: E402,F401   plaster has a file of its own; its old address still answers


def curled(look=Stone(), n=2048, seed=85):
    """Ashlar with a course of running curls cut in it, .62 m high, at the head of the sheet and again half way down it: Dunmer work. v of the course, up: 1-.62/4 to 1."""
    from PIL import Image, ImageDraw, ImageFilter
    c, h, s, m = stone(look, n)[:4]; I = Image.new('L', (n, n), 0); d = ImageDraw.Draw(I); px = n / 4
    for y0 in (.0, 2.):
        d.rectangle([0, y0 * px, n, (y0 + .62) * px], fill=70)
        for v in (.05, .57):
            d.line([(0, (y0 + v) * px), (n, (y0 + v) * px)], fill=255, width=int(.045 * px))
        for x in np.arange(0, 4, .5):
            for sg in (1, -1):
                q = [(x + .25 * (sg < 0) + .25 + sg * .145 * np.cos(a) * np.exp(-.16 * a) - sg * .02, y0 + .31 + sg * .03 - sg * .19 * np.sin(a) * np.exp(-.16 * a)) for a in np.linspace(-.6, 9.5, 44)]
                for o in (-4, 0, 4):
                    d.line([((u + o) * px, v * px) for u, v in q], fill=255, width=int(.034 * px), joint='curve')
    k = np.asarray(I.filter(ImageFilter.GaussianBlur(.006 * px)), 'f4') / 255; on = np.zeros((n, n), 'f4'); y = np.mgrid[0:n, 0:n][0] / px; on[(y % 2) < .62] = 1.; f = lambda a, lo, hi, e=1.: field.noise(a, lo, hi, e, shape=(n, n))
    cut = k * on * (.55 + .45 * field.ease(f(seed, 4, 40), -1., .8)); flat = c.mean((0, 1)); face = (flat * (.80 + .10 * f(seed + 1, 30, 400, .5))[..., None]) * (.62 + .62 * cut[..., None])
    return (c * (1 - on[..., None]) + face * on[..., None]).clip(0, 1), h * (1 - on) + .022 * cut, s, m
