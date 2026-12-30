"""Plaster, limewash and daub for every city: one method, told apart by the city's own settings.

    from sheets.plaster import Plaster, plaster, decals
    colour, height, shine, metres = plaster(Plaster(base=(214, 178, 128), fallen=.05, beneath='stone', runs=.6, damp=.5))

A plastered wall is a history: a wall of stone, brick, laths or mud, a rough coat over it, then a wash every few years.
The painter builds it in that order and then lets the years take it off again, so whatever shows is what lies under it.
Every share is a share of the area: fallen=.05 means that one twentieth of the wall has lost its coat.

THE SHEET IS A WALL, NOT A SWATCH. Measured on Skyrim's plaster: the sheet's top row lies at the eaves and its last row at
the foot, on 15 of 15 walls in Whiterun and most of Solitude's. So it can hold what a swatch cannot: rain drawn down from the top (`runs`),
damp, salt and lost coat at the foot (`damp`). A sheet painted with either must be laid that way: `lite.parts.Lay` does
it, at any height of wall. With both at 0 the sheet repeats in every direction and may be laid anyhow.

Change MORE THAN COLOUR between two cities: what the wall under it is made of, what tool laid it, how many old washes show and
in what colours, and which end of the wall the weather works on.
"""
from dataclasses import dataclass, replace
import numpy as np
from PIL import Image, ImageDraw
from . import field
from .field import blur, courses, develop, ease, mix, noise

METRES = 4.
BODY = (.26, .70)           # of the height, from the foot: between these the sheet repeats upward, for a wall taller than itself
FADE = .05


@dataclass(frozen=True)
class Plaster:
    """Colours are sRGB 0 to 255, lengths are metres, shares run from 0 to 1."""
    base: tuple = (212, 196, 168)       # the newest wash
    under: tuple = (158, 134, 106)      # the rough coat below the washes
    washes: tuple = ()                  # ((colour, share), ...): older washes that show where the newest has flaked
    beneath: str = 'stone'              # stone, brick, lath (laths and mud) or mud: what the coat was laid on
    beneathcolour: tuple = (138, 122, 98)
    joint: tuple = (92, 78, 60)         # what lies between the stones, bricks or laths
    grain: str = 'grey_plaster_03'      # white_plaster_rough_01 rough, clay_plaster coarse, patterned_clay_plaster swept in arcs
    relief: float = .0014               # depth of the grain
    trowel: float = .5                  # flat sweeps of a float, with a ridge where each ends
    brush: float = 0.                   # limewash laid on in short strokes that cross
    ribs: float = 0.                    # ridges drawn by hand
    wave: float = .003                  # how uneven the wall is
    drift: float = .06                  # slow change of tone
    flaked: float = .10                 # share where the newest wash is gone
    fallen: float = .02                   # share where the coat is gone, down to what is beneath
    thick: float = .016                 # how thick the coat is
    mends: float = .03                  # share made good in a newer lime
    cracks: float = .4
    runs: float = 0.                    # rain and soot drawn down from the top of the wall
    damp: float = 0.                    # damp, salt and lost coat at its foot
    grime: tuple = (96, 88, 70)         # what the rain carries
    moss: float = 0.                    # green in the damp and in the runs
    mosscolour: tuple = (92, 98, 52)
    shine: float = .07
    depth: float = 1.                   # contrast and relief beside Skyrim's own: see field.develop
    seed: int = 1


def of(look, **change):
    return replace(look, **change)


def lin(c):
    c = np.asarray(c, 'f4') / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype('f4')


def cut(a, share):
    """The level above which this share of the sheet lies."""
    return float(np.quantile(a[::7, ::7], 1 - min(max(share, 0), 1))) if share > 0 else 1e9


def strokes(n, ppm, seed, count, long, wide, lean, bristle=0.):
    """Strokes of a tool laid one over another: (height -1..1 across each stroke, tone of each stroke). Wraps at the edges.
    The last stroke wins, and the step where it ends on the one before is the ridge that catches the light."""
    if n > 512:                                                                  # a stroke is broad: half size is enough
        return [blur(np.kron(a, np.ones((2, 2), 'f4')), .8) for a in strokes(n // 2, ppm / 2, seed, count, long, wide, lean, bristle)]
    r = np.random.default_rng(seed)
    H, C = np.zeros((n, n), 'f4'), np.zeros((n, n), 'f4')
    hair = noise(seed + 1, 8, n // 2, .4, shape=(64, n))
    for _ in range(count):
        L, w, a = r.uniform(*long) * ppm / 2, r.uniform(*wide) * ppm / 2, r.normal(0, lean) + (np.pi if r.random() < .5 else 0)
        k = int(L + w) + 2
        cy, cx = r.integers(0, n, 2)
        v, u = np.mgrid[-k:k + 1, -k:k + 1].astype('f4')
        p, q = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a)
        q = q + r.normal(0, .35) * p * p / max(L, 1) / 2                        # a wrist turns
        edge = np.minimum(L - np.abs(p), w - np.abs(q))
        on = ease(edge, 0, max(2., .10 * w))
        tilt = q / w * r.choice((-1, 1)) * .8 + .35 * p / L
        if bristle:
            tilt = (1 - bristle) * tilt + bristle * .8 * hair[r.integers(64), ((q + w).astype(int) * 3 + r.integers(n)) % n]
        iy, ix = (np.arange(-k, k + 1) + cy) % n, (np.arange(-k, k + 1) + cx) % n
        g = np.ix_(iy, ix)
        H[g] += (tilt - H[g]) * on
        C[g] += (r.normal() - C[g]) * on
    return H, C


def fissures(n, seed, count, long, wide, way, sway=.38, fork=.13, start=None):
    """Cracks as a coat splits: straight-ish runs that turn in corners, fork, and thin to nothing. 0 to 1, wraps at the edges.
    way: the direction they follow (0 along the wall, pi/2 up it). long and wide are shares of the sheet and pixels at 1024.
    Contours of a noise make loops and squiggles instead, which no wall has."""
    r = np.random.default_rng(seed)
    q = 2 if n <= 1024 else 1
    N = n * q
    im = Image.new('L', (N, N))
    draw = ImageDraw.Draw(im)
    def walk(p, turn, w, left):
        a, first = turn + r.normal(0, sway), w
        while left > 0 and w > .22 * first:
            a += r.normal(0, sway) - .45 * (a - turn)
            step = min(left, r.uniform(.006, .026))
            e = p + step * np.array((np.cos(a), np.sin(a)))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if -.05 < min(p[0], e[0]) + dx < 1.05 and -.05 < min(p[1], e[1]) + dy < 1.05:
                        draw.line([((p[0] + dx) * N, (p[1] + dy) * N), ((e[0] + dx) * N, (e[1] + dy) * N)], fill=255, width=max(1, round(w * N / 1024)))
            left -= step
            w *= .985
            if left > .04 and r.random() < fork:
                walk(e, turn + r.choice((-1, 1)) * r.uniform(.6, 1.35), w * .62, left * r.uniform(.2, .6))
            p = e % 1 if start is None else e
    for i in range(count):
        walk(np.array(start[i]) if start else r.random(2), way, r.uniform(*wide), r.uniform(*long))
    a = np.asarray(im, 'f4') / 255
    a = a.reshape(n, q, n, q).mean((1, 3)) if q > 1 else blur(a, .6)
    y, x = np.mgrid[0:n, 0:n]                                                   # no crack is drawn with a ruler, nor with one pen
    a = a[(y + n / 700 * noise(seed + 1, 12, 130, 1., shape=(n, n))).astype(int) % n, (x + n / 700 * noise(seed + 2, 12, 130, 1., shape=(n, n))).astype(int) % n]
    return a * (.72 + .28 * noise(seed + 3, 6, 90, 1., shape=(n, n))).clip(.15, 1)


def _beneath(look, n, ppm, f, det):
    """The wall under the coat: height below its own face, and colour."""
    s, S = look.seed * 1000 + 700, (n, n)
    g = np.random.default_rng(s)
    c0, cj = lin(look.beneathcolour), lin(look.joint)
    grain = np.clip(det, .5, 1.5)[..., None]
    if look.beneath == 'mud':
        straw = ease(noise(s + 1, 30, 400, .3, stretch=.22, shape=S), 1.4, 2.4)
        return -.004 * (1 - f(41, 6, 60)) + .0016 * straw, c0 * (1 + .10 * f(42, 3, 40)[..., None]) * grain * (1 + .5 * straw[..., None]), None
    if look.beneath == 'lath':
        y = np.arange(n, dtype='f4')[:, None] / ppm + .010 * f(43, 2, 12) / 3
        rows = round(METRES / .042)
        t = (y / METRES * rows) % 1
        k = ((y / METRES * rows).astype(int) % rows)
        on = ease(np.minimum(t, 1 - t), .10, .20)
        c = c0 * (1 + g.normal(0, .16, rows)[k])[..., None] * (1 + .16 * noise(s + 2, 4, 500, .7, stretch=.06, shape=S))[..., None]
        return .008 * on - .010, mix(cj * grain, c, on), None
    high, long = dict(stone=((.13, .30), (.18, .52)), brick=((.066, .076), (.21, .25)))[look.beneath]
    ident, d, _, count = courses(s, [v * ppm for v in high], [v * ppm for v in long], warp=(.012 if look.beneath == 'stone' else .003) * ppm, round_=(.03 if look.beneath == 'stone' else .006) * ppm, shape=S)
    d = d / ppm
    bed = ease(d + .002 * f(44, 8, 90), .002, .012 if look.beneath == 'brick' else .022)
    h = -.011 + .009 * bed + (g.uniform(-1, 1, count) * .003)[ident] * bed + .0012 * f(45, 20, 300, .8) * bed
    c = c0 * (1 + g.normal(0, .17, count).clip(-.35, .35)[ident])[..., None] * (1 + g.normal(0, .05, count)[ident][..., None] * np.array((1, .1, -1), 'f4')) * grain
    return h, mix(cj * grain, c, bed), (ident, d)


def _cells(n, seed, count):
    """Distance to the border of irregular cells: fine crazing."""
    from scipy.spatial import cKDTree
    k = n // 2
    r = np.random.default_rng(seed)
    p = r.random((count, 2))
    w = [noise(seed + i, 3, 60, 1.5, shape=(k, k)) * .006 for i in (1, 2)]
    c = (np.arange(k) + .5) / k
    X, Y = np.meshgrid(c, c)
    dd = cKDTree(p, boxsize=1.).query(np.column_stack(((X + w[0]).ravel() % 1, (Y + w[1]).ravel() % 1)), k=2, workers=4)[0]
    a = ((dd[:, 1] - dd[:, 0]) / 2).reshape(k, k).astype('f4')
    return np.kron(a, np.ones((2, 2), 'f4')) if n % 2 == 0 else a


def _paint(look, n, loss=None):
    """Every layer. loss: a field that says where the coat goes first, for `decals`; else noise and the foot decide."""
    s, S, ppm = look.seed * 1000 + 500, (n, n), n / METRES
    f = lambda k, lo, hi, beta=1.5, **q: noise(s + k, lo, max(min(hi, n // 2), lo + 1), beta, shape=S, **q)
    k = field.N // n
    det, hd = [a.reshape(n, k, n, k).mean((1, 3)) if k > 1 else a for a in field.grain(look.grain)]
    up = 1 - (np.arange(n, dtype='f4')[:, None] + .5) / n                       # 0 at the foot, 1 at the top
    x = noise(s + 60, 2, 60, 1.1, shape=S)[:1]             # one row: how far each run falls
    # --- the coats, whole and new
    under, base = lin(look.under), lin(look.base)
    rough = under * np.clip(det, .5, 1.5)[..., None] ** 1.3 * (1 + .07 * f(1, 40, 500, .5))[..., None]
    c = base * np.clip(det, .55, 1.45)[..., None] ** 1.1
    h = look.relief * hd + look.wave * .6 * f(2, 2, 14, 1.8)
    tone = f(0, 2, 16)
    if look.trowel:
        t, each = strokes(n, ppm, s + 61, 420, (.35, .95), (.16, .34), .55)
        h += look.trowel * .0016 * t
        c = c * (1 + look.trowel * (.035 * each + .03 * t))[..., None]
    if look.brush:
        t, each = strokes(n, ppm, s + 62, 1500, (.22, .60), (.07, .15), .9, .75)
        h += look.brush * .0005 * t
        c = c * (1 + look.brush * (.045 * each + .055 * t))[..., None]
    if look.ribs:
        r = np.sin(2 * np.pi * (1 - up) * 18 + .8 * f(4, 2, 9)) * ease(f(5, 2, 12), -1.2, .8)
        h += .0055 * look.ribs * r
        c = c * (1 + .10 * look.ribs * r)[..., None]
    c = c * (1 + look.drift * tone[..., None] * np.array((1, .8, .5), 'f4')) * (1 + .5 * look.drift * f(9, 2, 9)[..., None] * np.array((.6, 0, -1.2), 'f4'))
    # --- where it goes first
    foot = look.damp * (1 - ease(up, .02, .19 + .05 * np.clip(x, -1, 1))) if look.damp else 0.
    crest = look.runs * ease(up, .90, 1.02) if look.runs else 0.
    ragged = f(6, 3, 60, 1.9) + .13 * f(7, 40, 420, .9)      # few and whole, not a scatter of crumbs
    weak = ragged + 1.5 * foot + .5 * crest if loss is None else loss + .22 * f(6, 5, 60, 1.6) + .035 * f(7, 40, 300, .9)
    hb, cb, bond = _beneath(look, n, ppm, f, det)
    # --- cracks: along what is hidden, down through the coat, and fine crazing where it is weak
    crack = np.zeros(S, 'f4')
    if look.cracks:
        line = lambda a, w: 1 - ease(np.abs(a), .25 * w, w)
        lots = 1.5 * look.cracks
        crack = fissures(n, s + 63, round(16 * lots), (.06, .30), (1.0, 2.0), 0.)
        crack = np.maximum(crack, fissures(n, s + 65, round(5 * lots), (.18, .75), (1.6, 3.0), np.pi / 2))
        craze = line(_cells(n, s + 67, 900) * METRES, .0022 + .9 / ppm) * ease(weak + .4 * f(68, 4, 30), 1.05 - .5 * look.cracks, 1.9 - .5 * look.cracks)
        crack = np.maximum(crack, .75 * craze) * min(1, .45 + look.cracks)
    # --- what the years took. Each deeper coat goes inside the one above it.
    old = weak + .22 * f(10, 6, 70, 1.2) + .30 * crack
    share = look.flaked + look.fallen * 1.6
    at = cut(old, share)
    flake = ease(old, at - .05, at + .05)
    if look.washes:                                                             # older washes, each inside the last
        inner = np.zeros(S, 'f4')
        for q, (colour, part) in enumerate(look.washes):
            a2 = cut(old, share * (1 - part) if q == 0 else share * max(.1, 1 - sum(p for _, p in look.washes[:q + 1])))
            layer = lin(colour) * np.clip(det, .55, 1.45)[..., None]
            c = mix(c, layer, flake) if q == 0 else mix(c, layer, inner)
            inner = ease(old, a2 - .05, a2 + .05)
        bared = inner
    else:
        bared = flake
    c = mix(c, rough, .92 * bared)
    lip = ease(old, at - .30, at) * (1 - flake)                                 # the wash lifts and pales before it goes
    c = c * (1 + .10 * lip)[..., None]
    h = h - .0011 * flake - .0012 * bared + .0007 * bared * f(11, 60, 500, .5) + .0006 * lip
    deep = weak + (.10 if loss is None else .015) * f(12, 60, 420, .7)
    if bond is not None:                                                        # it breaks along the joints below
        deep = deep + .10 * np.random.default_rng(s + 69).normal(0, 1, bond[0].max() + 1)[bond[0]]
    ad = cut(deep, look.fallen) if loss is None else .5
    gone = ease(deep, ad, ad + .06)
    step = ease(deep, ad - (.10 if loss is None else .22), ad - (0 if loss is None else .12)) * (1 - gone)          # the rough coat shows as a rim round the hole
    if look.fallen or loss is not None:
        c = mix(c, rough * .86, .85 * step)                                     # the broken edge shows the rough coat
        c = mix(c, cb, gone)
        shade = blur(1 - gone, .012 * ppm) * gone                               # the thickness of the coat stands over the wall
        c = c * (1 - .34 * shade)[..., None]
        h = h * (1 - gone) + gone * (hb - look.thick) - .003 * step
    if look.mends:
        m = f(13, 2, 9, 1.7) + .10 * f(14, 20, 200, .9) - 3 * gone
        am = cut(m, look.mends)
        m = ease(m, am - .02, am + .03)
        c = mix(c, (base * np.array((1.02, 1.03, 1.05), 'f4') * (1 + .05 * f(15, 3, 200, .9)[..., None])).clip(0, .9), .72 * m)
        h = h * (1 - .6 * m) + .0022 * m
        crack = crack * (1 - .9 * m)
    crack = crack * (1 - .8 * gone)
    c = c * (1 - .62 * crack)[..., None]
    h = h - .0032 * crack
    # --- water. It starts at an end of the wall, so these two need the sheet laid as a wall.
    shine = np.full(S, look.shine, 'f4') * (1 - .5 * gone) * (1 - .35 * bared)
    grime, green = lin(look.grime) / lin(look.grime).max(), lin(look.mosscolour) / lin(look.mosscolour).max()
    if look.runs:
        thin = noise(s + 70, 6, 300, .9, stretch=26., shape=S)
        fall = (.10 + .13 * ease(x, -.8, 1.6) + .03 * thin).clip(.04, .27)
        wet = look.runs * (np.exp(-((1 - up) / fall) ** 1.6) * (.62 + .22 * thin + .16 * np.clip(x, -1, 1.5))).clip(0, 1) * (1 - .3 * gone) * ease(up, BODY[1] + FADE, BODY[1] + FADE + .06)
        hue = grime * (1 - .5 * look.moss) + green * .5 * look.moss
        c = c * (1 - .72 * wet[..., None] * (1 - .55 * hue))
        shine = shine * (1 - .4 * wet)
    if look.damp:
        top = .085 + .035 * np.clip(x, -1.2, 1.6) + .008 * f(16, 8, 90)[:1]
        edge = ease(BODY[0] - FADE - up, 0, .04)
        wet = look.damp * ease(top + .03 * f(17, 3, 60) / 2 - up, -.03, .06) * edge
        salt = look.damp * np.exp(-((up - top - .012 * f(17, 3, 60)) / .012) ** 2) * ease(f(18, 4, 60), -.3, 1.2) * edge * (1 - gone)
        c = c * (1 - .55 * wet[..., None] * (1 - .6 * grime) * (1 - .5 * gone)[..., None])
        c = mix(c, base.max() * np.array((1., .98, .93), 'f4'), .40 * salt)
        if look.moss:
            m = look.moss * ease(look.damp * (1.35 - up / .10) + .45 * f(19, 4, 50) + .35 * f(20, 50, 400, .7), .55, 1.5) * edge
            c = mix(c, lin(look.mosscolour) * (1 + .3 * f(21, 40, 400, .6)[..., None]).clip(.4, 1.8), .75 * m)
            h = h + .0016 * m
        shine = shine + .10 * wet
    return c, h, np.clip(shine, 0, 1), gone, step, deep - ad


def _tall(seed, *arrays):
    """Make the middle of the sheet repeat upward: just under BODY's top the sheet turns into what lies under BODY's foot, and out again.
    Slow tones cross over slowly and marks change along a ragged line, or a hole on the join would come out half faded."""
    n = arrays[0].shape[0]
    up = 1 - (np.arange(n) + .5) / n
    a, b = BODY
    jump = round((b - a) * n)
    t = np.where(up < b, ease(up, b - FADE, b), 1 - ease(up, b, b + FADE)).astype('f4')
    rows = np.where(t > 0)[0]
    slow = t[rows][:, None]
    sharp = ease(slow + 1.6 * slow * (1 - slow) * noise(seed, 5, min(200, n // 2), 1.4, shape=(n, n))[rows], .42, .58)
    out = []
    for q in arrays:
        k, r = (slow[..., None], sharp[..., None]) if q.ndim == 3 else (slow, sharp)
        low = np.stack([blur(q[..., i], .03 * n) for i in range(3)], -1) if q.ndim == 3 else blur(q, .03 * n)
        fine, q, other = q - low, q.copy(), (rows + jump) % n                    # a row lower on the picture is lower on the wall
        q[rows] = low[rows] * (1 - k) + low[other] * k + fine[rows] * (1 - r) + fine[other] * r
        out.append(q)
    return out


def plaster(look=Plaster(), n=2048):
    """Colour (linear), height in metres, shine, metres across. Repeats sideways always; upward too while runs and damp are 0."""
    c, h, shine, *_ = _paint(look, n)
    c, h, shine = develop(c.clip(0, 1).astype('f4'), h.astype('f4'), shine.astype('f4'), METRES, 'plaster', look.depth)
    if look.runs or look.damp:
        c, h, shine = _tall(look.seed * 1000 + 590, c, h, shine)
        c, shine = c.clip(0, 1), shine.clip(0, 1)
    return c, h, shine, METRES


# Cells of the sheet of losses (u0, v0, u1, v1), v up, and the metres each stands for.
CELLS = dict(patch=(0, .5, .5, 1), corner=(.5, .5, 1, 1), foot=(0, 0, 1, .28), crack=(0, .28, .5, .5), scar=(.5, .28, 1, .5))
SPAN = 3.2


def size(name):
    """Width and height in metres of one cell as it was painted."""
    a, b, c, d = CELLS[name]
    return (c - a) * SPAN, (d - b) * SPAN


def decals(look=Plaster(), n=1024):
    """What has fallen off, as cut-outs to lay a finger proud of a wall where a player should see it: under a window, at a door's side,
    at a corner's foot. Skyrim does it with a strip sheet on half of Whiterun's houses. `patch` and `corner` are broken places with the wall
    showing, `foot` a run of lost coat that repeats sideways, `crack` a branching crack lying on its side, `scar` a long narrow loss.
    Two triangles each, one draw a building, and no hole to cut. Colour, height, shine, metres and the cut-out."""
    v, u = (np.mgrid[0:n, 0:n].astype('f4') + .5) / n
    v = 1 - v
    E = np.full((n, n), -3., 'f4')
    def bowl(name, power, rx, ry, cx=.5, cy=.5):
        a, b, c, d = CELLS[name]
        inside = (u >= a) & (u < c) & (v >= b) & (v < d)
        p, q = ((u - a) / (c - a) - cx) / rx, ((v - b) / (d - b) - cy) / ry
        rim = np.minimum(np.minimum(u - a, c - u) / (c - a), np.minimum(v - b, d - v) / (d - b))
        E[inside] = (1.5 - 1.25 * (np.abs(p) ** power + np.abs(q) ** power) ** (1 / power) - 2.5 * (1 - ease(rim, .02, .10)))[inside]
    bowl('patch', 2, .34, .30)
    bowl('corner', 2, .30, .38)
    bowl('scar', 2.4, .42, .22)
    a, b, c, d = CELLS['foot']
    in_ = v < d
    E[in_] = (1.35 - 2.3 * (v / d) + .55 * noise(look.seed + 900, 2, 14, 1.3, shape=(n, n))[0][None] - 2.5 * ease(v / d, .80, .92))[in_]
    k = replace(look, runs=0, damp=0, mends=0, moss=0, flaked=.0, cracks=0.)
    c_, h, shine, gone, step, _ = _paint(k, n, loss=E * .9)
    alpha = np.maximum(gone, ease(step, .25, .6))
    a, b, c, d = CELLS['crack']
    fine = fissures(n, look.seed + 77, 1, (.44, .45), (3.4, 3.5), 0., sway=.42, fork=.3, start=[(a + .015, 1 - (b + d) / 2)])
    in_ = (u >= a) & (u < c) & (v >= b) & (v < d)
    dark = lin(look.under) * .20
    c_[in_], h[in_], alpha[in_] = dark, -.004 * fine[in_], ease(fine, .15, .5)[in_]
    c_, h, shine = develop(c_.clip(0, 1).astype('f4'), h.astype('f4'), shine.astype('f4'), SPAN, 'plaster', look.depth * .6)
    return c_, h, shine, SPAN, alpha.astype('f4')


def coiled(look=Plaster(), n=2048, every=.2, seed=79):
    """Clay laid in fat coils and thumbed together: rings `every` metres high that run round a room or a jar, on any plaster. The sheet is 4 m: `every` goes into it evenly."""
    c, h, s, m = plaster(look, n); f = lambda k, a, b: field.noise(k, a, b, shape=(n, n)); y = np.mgrid[0:n, 0:n][0] / n * 4; t = ((y + .05 * f(seed, 1, 6)) / every) % 1
    ring = np.sin(np.pi * t) ** .6; thumb = f(seed + 1, 24, 60) * (1 - ring); gap = np.exp(-(np.minimum(t, 1 - t) / .06) ** 2); hold = field.ease(f(seed + 2, 2, 7), -1.3, .3)
    return c * (1 - (.34 * gap + .06 * thumb) * hold)[..., None], h + (.016 * ring + .004 * thumb) * hold * every / .2, s, m
