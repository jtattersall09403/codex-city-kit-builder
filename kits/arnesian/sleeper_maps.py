"""The Stone-Sleepers' texture set: ten sheets for the whole city.

wall     coursed grey-tan ashlar, 4 m                       wallwet  the same hands, damp and mossy, for bases and quays
trim     friezes, fillets, dressed stone, stair strip, 4 m  carve    portal, gate lintel, pier panels, slabs, 8 m
flags    worn wet paving, 4 m                               roof     long rubbed roof slabs, 4 m
wood     boards, beams, rope, woven reed, 2 m               vine     hanging growth, cut out
cloth    awning cloth, plain linen                         glow     reed lattice lit from behind
"""
from functools import partial
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from lean import Trim
from lean_maps import noise, blocks, finish, sat, step, mix, blur

STONE = np.array((160, 144, 115.))
PALE = np.array((212, 203, 182.))
DARK = np.array((78, 74, 64.))
MOSS = np.array((84, 92, 44.))
RED = np.array((160, 66, 45.))
TEAL = np.array((56, 114, 103.))
CREAM = np.array((204, 188, 152.))

# metres from the top of the 4 m sheet
_ROWS = dict(frieze=.62, fret=.34, red=.13, teal=.11, stone=.60, stone2=.60, stair=.47, cap=.42, panels=.50)
GUT = .021


def _rows():
    y, out = GUT, {}
    for k, h in _ROWS.items():
        out[k] = (y / 4, (y + h) / 4)
        y += h + GUT
    assert y <= 4.001, y
    return out


TRIM = Trim('trim', 4., _rows())
# carve atlas, 8 m: x0, y0, x1, y1 in metres
CARVE = dict(portal=(.05, .05, 4.25, 3.85), lintel=(.05, 3.95, 5.65, 5.15), pierA=(4.4, .05, 5.15, 1.75), pierB=(5.3, .05, 6.05, 1.75),
             slabA=(6.2, .05, 7.2, 1.75), slabB=(4.4, 1.9, 5.4, 3.6), medal=(5.6, 1.9, 7.3, 3.6), band=(.05, 5.3, 7.95, 6.2),
             plain=(.05, 6.35, 3.9, 7.9), disc=(4.2, 6.35, 5.7, 7.85), fretpanel=(5.9, 6.35, 7.4, 7.85))
WOOD = dict(board0=(0, .25), board1=(.25, .5), board2=(.5, .75), board3=(.75, 1.), beam=(1.0, 1.30), rope=(1.30, 1.40), end=(1.40, 1.65), weave=(1.65, 2.0))


def stone_field(n, span, seed, ident, dist, joint=.004, bevel=.016, tone=.12, moss=.35, base=STONE, rough=.0035, wear=1., joints=.62):
    r = np.random.default_rng(seed)
    k = ident.max() + 1
    big, mid, fine = noise(n, 1.9, seed + 5, 1, 24), noise(n, 1.5, seed + 6, 8, 160), noise(n, .8, seed + 7, 60)
    edge = dist + mid * .004 * wear
    # broken corners eat into some stones more than others
    chip = sat((noise(n, 1.7, seed + 8, 5, 90) - 1.0) * .9) * np.exp(-np.maximum(dist, 0) / .05) * wear
    body = step(joint * .4, joint + bevel, edge)
    lift = r.uniform(-.008, .008, k)[ident]
    tx, ty = r.normal(0, 1, k)[ident], r.normal(0, 1, k)[ident]
    pits = sat(noise(n, 1.1, seed + 9, 30, 220) - 1.15)
    h = body * (.030 + lift) - chip * .020 + mid * rough * .55 + fine * rough * .22 - pits * .006 + big * .002
    t = r.normal(0, tone, k).clip(-1.7 * tone, 1.5 * tone)[ident]
    warm = r.normal(.25, .8, k).clip(-.55, 1.6)[ident]
    rgb = base * (1 + t + big * .030 + mid * .045 + fine * .035)[..., None]
    rgb = rgb + warm[..., None] * np.array((5.0, 1.0, -5.5))
    rgb = mix(rgb, PALE * (1 + fine * .05)[..., None], sat((mid + .5 * fine - 1.25) * .8) * .55)
    rgb = mix(rgb, DARK * (1 + fine * .06)[..., None], (1 - body) * joints)
    g = sat(moss + .34 * big + .3 * mid - .55 + .75 * (1 - step(0, .07, dist)))
    g = g * sat(.6 + .4 * fine)
    rgb = mix(rgb, MOSS * (1 + .16 * fine + .1 * mid)[..., None], g * .72)
    h = h + g * .004 * (1 + .6 * fine)
    return h, rgb, g, body


def split(ident, dist, U, V, span, seed, share=.3):
    """Some stones are two: one laid on the other, or a small one let into a corner."""
    r = np.random.default_rng(seed)
    n = len(ident)
    k = ident.max() + 1
    cut = np.where(r.random(k) < share, r.uniform(.38, .62, k), 9)[ident]
    # stone height in metres from the gradient of V inside it
    hh = np.zeros(k, 'f4')
    np.maximum.at(hh, ident.ravel(), (dist * 2).ravel())
    d = np.abs(V - cut) * hh[ident]
    return np.where(V > cut, ident + k, ident), np.where(cut < 2, np.minimum(dist, d), dist)


def slabs(n, span, count, seed, gap=.0):
    """Irregular flagstones: relaxed cells, square enough to have been cut, never in rows. Same returns as blocks."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed)
    p = r.random((count, 2)) * span
    c = (np.arange(n) + .5) / n * span
    X, Y = np.meshgrid(c, c)
    wx, wy = noise(n, 1.6, seed + 1, 2, 30) * .016, noise(n, 1.6, seed + 2, 2, 30) * .016
    G = np.column_stack(((X + wx).ravel() % span, (Y + wy).ravel() % span))
    small = np.random.default_rng(1).random((24000, 2)) * span
    for _ in range(7):
        i = cKDTree(p, boxsize=span).query(small, p=5)[1]
        d = (small - p[i] + span / 2) % span - span / 2
        w = np.bincount(i, minlength=count).clip(1)
        p = (p + np.column_stack([np.bincount(i, d[:, a], count) / w for a in (0, 1)])) % span
    dd, ii = cKDTree(p, boxsize=span).query(G, k=2, p=5, workers=4)
    a = ((G - p[ii[:, 0]] + span / 2) % span - span / 2) / .5 + .5
    return ii[:, 0].reshape(n, n), ((dd[:, 1] - dd[:, 0]) / 2).reshape(n, n).astype('f4'), a[:, 0].reshape(n, n), a[:, 1].reshape(n, n)


def streaks(n, seed, amount):
    s = noise(n, 1.2, seed, 2, 120, aspect=(1, 7))
    return sat((s - .3) * .55) * amount


def _srgb(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055) * 255


def stones():
    """Tsonac's one quarry in four uses, for the shared recipe (sheets/masonry.py): great uneven blocks split where they
    would not lift, pecked with hammer stones, never squared to a line; moss in the joints and rain down the face."""
    from sheets.masonry import Stone, of
    w = Stone(base=(150, 137, 110), pale=(178, 166, 136), joint=(48, 43, 32), others=(((126, 113, 86), .28), ((176, 158, 122), .16), ((134, 128, 110), .12)), grain='rock_08', high=(.40, .72), long=(.50, 1.50), split=.30,
              gap=.012, deep=.016, proud=.010, tilt=.007, rough=.0050, corner=.024, crooked=.0055, chips=.24, pits=.8, tool='peck', vary=1., moss=.46, mosscolour=(88, 98, 46), runs=1., seed=1)
    return dict(wall=w, wallwet=of(w, base=(112, 106, 84), pale=(142, 138, 112), others=(((96, 90, 70), .3), ((132, 124, 98), .15)), moss=.62, runs=1., wet=.35, seed=2),
                flags=of(w, lay='slabs', slabs=44, base=(116, 107, 88), others=(((102, 95, 80), .3), ((132, 117, 91), .12)), pale=(134, 125, 103), joint=(74, 70, 46), split=0, tooled=.6, crooked=.005, gap=.012, deep=.012, proud=.006,
                         belly=.003, tilt=.005, rough=.0062, corner=.012, chips=.75, vary=.42, moss=.42, mosscolour=(78, 86, 44), runs=0, wet=.6, worn=.18, seed=3),
                roof=of(w, lay='slabs', slabs=22, base=(130, 119, 97), others=(((120, 110, 90), .3),), pale=(160, 150, 124), split=0, crooked=.010, chips=.52, tool='none', gap=.016, deep=.010, proud=.003, tilt=.002, rough=.0030, corner=.03, vary=.5, moss=.42, runs=0, wet=.25, worn=0, seed=4))


def quarry(name, out, n=2048):
    from sheets import masonry
    c, h, shine, span = masonry.stone(stones()[name], n)
    if name == 'flags':             # rain stands on it: polished high parts, water in the low
        shine = sat(shine * 1.5 + .16)
    finish(name, out, h, _srgb(c), .08 + .9 * shine, span, ao=.45)


class Paint:
    """Draw flat relief at double size: a colour index and a height mask."""

    def __init__(self, w, h, ppm):
        self.k = ppm * 2
        self.size = (int(round(w * self.k)), int(round(h * self.k)))
        self.wh = (w, h)
        self.col = Image.new('L', self.size, 0)
        self.d = ImageDraw.Draw(self.col)

    def p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def stroke(self, pts, width, c, taper=None):
        pts = np.asarray(pts, float)
        if taper is None:
            taper = np.ones(len(pts))
        for (x, y), t in zip(pts, taper):
            r = width / 2 * t * self.k
            self.d.ellipse((x * self.k - r, y * self.k - r, x * self.k + r, y * self.k + r), fill=c)

    def fill(self, pts, c):
        self.d.polygon(self.p(pts), fill=c)

    def disc(self, x, y, r, c):
        self.d.ellipse(((x - r) * self.k, (y - r) * self.k, (x + r) * self.k, (y + r) * self.k), fill=c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle((x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k), fill=c)

    def get(self):
        n = (self.size[0] // 2, self.size[1] // 2)
        a = np.asarray(self.col)
        return np.stack([np.asarray(Image.fromarray(((a == i) * 255).astype('u1')).resize(n, Image.LANCZOS), 'f4') / 255 for i in range(6)], -1)


# colour index: 0 ground (stone), 1 red, 2 teal, 3 cream line, 4 deep cut, 5 bare raised stone
def spiral(cx, cy, r0, turns, start, hand=1, n=220, r1=.012):
    t = np.linspace(0, 1, n)
    a = start + hand * turns * 2 * np.pi * t
    r = r0 + (r1 - r0) * t ** .85
    return np.column_stack((cx + r * np.cos(a), cy + r * np.sin(a)))


def serpent(p, x0, w, y0, h, period, phase=0, wide=.17):
    """The city's running mark: a red water serpent over teal, a curl and an eye in every bend."""
    p.rect(x0, y0, x0 + w, y0 + h, 2)
    amp = h * .25
    mid = y0 + h / 2
    xs = np.arange(x0 - period, x0 + w + period, .003)
    ys = mid + amp * np.sin(2 * np.pi * (xs - x0) / period + phase)
    p.stroke(np.column_stack((xs, ys)), wide * h / .62 + .035, 3)
    p.stroke(np.column_stack((xs, ys)), wide * h / .62, 1)
    k = int(round(w / period))
    for i in range(-1, k + 1):
        for s in (0, 1):
            cx = x0 + (i + .25 + .5 * s - phase / (2 * np.pi)) * period
            sg = 1 if s == 0 else -1
            cy = mid - sg * h * .20
            q = spiral(cx, cy, h * .235, 1.55, np.pi / 2 * sg + .35, 1 if s else -1)
            tp = np.linspace(1, .5, len(q))
            p.stroke(q, .085 * h / .62, 3, tp)
            p.stroke(q, .052 * h / .62, 5, tp)
            p.disc(cx, cy, .048 * h / .62, 3)
            p.disc(cx, cy, .032 * h / .62, 1)


_GRAIN = {}


def grain(H, W, seed):
    """Tone and height of our quarry's stone at the size asked for: a fresh cut of the real photograph (sheets/field.py)."""
    if not _GRAIN:
        from sheets import field
        _GRAIN[0] = field.grain('rock_08')
    d, h = _GRAIN[0]
    r = np.random.default_rng(seed)
    y, x = r.integers(0, d.shape[0], 2)
    k = [np.arange(y, y + H) % d.shape[0], np.arange(x, x + W) % d.shape[1]]
    return d[np.ix_(*k)].clip(.4, 1.7), h[np.ix_(*k)]


def relief(P, seed, wear=.32, base=STONE, depth=.016, n_edge=2.2):
    """Colour index planes to height and rgb, weathered."""
    H, W = P.shape[:2]
    m = max(H, W)
    s = 2 ** int(np.ceil(np.log2(m)))
    A, B, C = noise(s, 1.7, seed, 2, 60)[:H, :W], noise(s, 1.2, seed + 1, 12, 300)[:H, :W], noise(s, .7, seed + 2, 80)[:H, :W]
    raised = P[..., 1] + P[..., 3] * .75 + P[..., 5] * .9
    h = nd.gaussian_filter(raised, n_edge) * depth - P[..., 4] * depth * 1.4 + B * .0016 + C * .0007 + A * .001
    rgb = base * (1 + .05 * A + .06 * B + .05 * C)[..., None]
    for i, c in ((1, RED), (2, TEAL), (3, CREAM), (5, STONE * 1.06)):
        rgb = mix(rgb, c * (1 + .10 * A + .10 * B + .07 * C)[..., None], P[..., i] * .93)
    rgb = mix(rgb, DARK * .7, P[..., 4] * .8)
    paint = P[..., 1] + P[..., 2] + P[..., 3]
    bare = sat((.55 * A + .6 * B + .35 * C - 1.25 + wear * 1.5) * 1.8) * sat(paint)
    rgb = mix(rgb, base * (1.03 + .08 * C)[..., None], bare * .85)
    grime = sat(1 - nd.gaussian_filter(raised, 6) * 1.3) * sat(.55 + .4 * A) * .35
    rgb = rgb * (1 - grime * sat(paint))[..., None]
    d, g = grain(H, W, seed)
    q = 1. - .6 * sat(paint) * (1 - bare)          # paint fills the grain
    return h - bare * .0025 + .0022 * g * q, rgb * (d ** q)[..., None]


def trim(out, n=2048):
    k = n / 4.
    H = np.zeros((n, n), 'f4')
    C = np.zeros((n, n, 3), 'f4')
    C[:] = STONE
    S = np.full((n, n), .16, 'f4')

    def put(row, h, c, s=None):
        a, b = [int(round(t * n)) for t in TRIM.rows[row]]
        g = int(GUT / 2 * k)
        for y in range(a - g, b + g):
            j = min(max(y - a, 0), b - a - 1)
            j = min(j, len(h) - 1)
            H[y % n], C[y % n] = h[j], c[j]
            if s is not None:
                S[y % n] = s[j]

    def border(h, w=.03, depth=.018):
        y = np.arange(len(h)) / k
        e = np.minimum(y, y[-1] - y)
        return h + (step(0, w, e) * depth - depth)[:, None]
    p = Paint(4, _ROWS['frieze'], k)
    serpent(p, 0, 3.12, .06, .50, 1.56)
    p.rect(3.12, 0, 4, .62, 0)
    p.rect(3.16, .05, 3.96, .57, 5)
    p.stroke(spiral(3.38, .31, .17, 1.7, 0), .045, 4)
    p.stroke(spiral(3.74, .31, .17, 1.7, np.pi, -1), .045, 4)
    for y in (0, .565):
        p.rect(0, y, 4, y + .055, 5)
    # vertical joints of the blocks the frieze is cut on
    h, c = relief(p.get(), 101, wear=.52)
    for x in (.06, 1.02, 2.05, 3.12):
        i = int(x * k)
        h[:, i - 3:i + 3] -= .012
        c[:, i - 3:i + 3] *= .55
    put('frieze', h, c)
    p = Paint(4, _ROWS['fret'], k)
    p.rect(0, 0, 4, .34, 1)
    u = .5
    for i in range(-1, 9):
        x = i * u
        w = .05
        for q in ((x, .24, x + .34, .24 + w), (x + .29, .08, x + .34, .29), (x + .12, .08, x + .34, .08 + w), (x + .12, .08, x + .17, .2), (x + .12, .16, x + .24, .16 + w), (x + .34, .24, x + u, .24 + w)):
            p.rect(*q, 3)
    p.rect(0, 0, 4, .035, 5)
    p.rect(0, .305, 4, .34, 5)
    put('fret', *relief(p.get(), 111))
    for row, i, seed in (('red', 1, 121), ('teal', 2, 122)):
        p = Paint(4, _ROWS[row], k)
        p.rect(0, 0, 4, 1, i)
        h, c = relief(p.get(), seed, wear=.42)
        put(row, border(h, .02), c)
    for row, seed, moss, base in (('stone', 131, .34, STONE * 1.05), ('stone2', 141, .55, STONE * .86), ('cap', 151, .62, STONE * .98)):
        m = int(round(_ROWS[row] * k))
        big, mid, fine = [noise(n, b, seed + i, lo, hi)[:m] for i, (b, lo, hi) in enumerate(((1.8, 1, 24), (1.4, 8, 180), (.8, 60, None)))]
        pits = sat(noise(n, 1.1, seed + 5, 30, 220)[:m] - 1.2)
        h = big * .003 + mid * .0028 + fine * .0008 - pits * .007
        c = base * (1 + .06 * big + .07 * mid + .045 * fine)[..., None]
        c = mix(c, PALE * 1.04, sat((mid + .4 * fine - 1.1)) * .5)
        g = sat(moss + .4 * big + .35 * mid - .5) * sat(.6 + .4 * fine)
        c = mix(c, MOSS * (1 + .15 * fine)[..., None], g * .75)
        c = c * (1 - .25 * streaks(n, seed + 7, .8)[:m])[..., None]
        d, gh = grain(m, n, seed)
        put(row, h + g * .004 + gh * .0022, c * (d ** .95)[..., None])
    m = int(round(_ROWS['stair'] * k))
    big, mid, fine = noise(n, 1.8, 161, 1, 20)[:m], noise(n, 1.4, 162, 8, 180)[:m], noise(n, .8, 163, 60)[:m]
    y = np.arange(m)[:, None] / k                 # 0..0.29 tread from back to nosing, then riser
    # the same quarry as the walls, rubbed paler where feet fall; each stone of a step its own tone
    d, gh = grain(m, n, 161)
    h = mid * .0022 + fine * .0008 + big * .002 + gh * .0024
    c = STONE * 1.04 * (1 + .07 * big + .07 * mid + .045 * fine)[..., None] * (d ** .95)[..., None]
    joints, tones = [.42, 1.32, 2.02, 3.07, 3.87], np.random.default_rng(16).uniform(.84, 1.12, 5)
    x_ = np.arange(n) / k
    c = c * tones[np.searchsorted(joints, x_) % 5][None, :, None]
    nose = np.maximum(np.exp(-((y - .28) / .028) ** 2), np.exp(-((y - .306) / .015) ** 4))   # over the arris and down it: from below only the riser shows
    c = mix(c, PALE * 1.05, (nose * sat(.75 + .3 * mid)) * .62)
    back = np.exp(-(y / .05) ** 2) + np.exp(-((y - .47) / .035) ** 2)
    c = mix(c, DARK * .8, sat(back * .62))
    c = mix(c, MOSS * .95, sat(back * .8 + .3 * big - .35) * .7)
    under = step(.320, .334, y)                      # the riser stands in its own nosing's shade, or a flight reads as a ramp from afar
    c = c * (1 - .52 * under * (1 - .72 * step(.335, .43, y)))[..., None]
    for x in joints:                                 # each step its own run of stones
        i = int((x % 4) * k)
        c[:, i - 2:i + 2] *= .5
        h[:, i - 2:i + 2] -= .01
    put('stair', h, c, .22 + .25 * sat(big)[:m])
    # second frieze: the water eye and the glyph blocks of the shared sheet (sheets/trim.py), as the rooms inside paint them
    from sheets import trim as shared
    c, h, _, _ = shared.trim()
    m = int(round(_ROWS['panels'] * k))
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055) * 255
    grey = c.mean(2, keepdims=True)
    c = (grey + (c - grey) * 1.45) * np.array((.98, .95, .86))               # our reds and teals, under our light
    B_ = shared.BANDS
    top = lambda q: slice(B_[q][0], sum(B_[q]))
    eye = np.dstack((c[top('eye')], h[top('eye')]))
    gl = np.concatenate([np.dstack((c[top(q)], h[top(q)])) for q in ('glyph', 'fret')])
    fit = lambda v, w: np.dstack([np.asarray(Image.fromarray(v[..., j].astype('f4')).resize((w, m), Image.LANCZOS)) for j in range(4)])
    half = n // 2
    band = np.concatenate((fit(eye[:, :half], half), fit(gl[:, :half], half)), 1)
    for x in (0, half):
        band[:, max(0, x - 3):x + 3, :3] *= .55
    put('panels', band[..., 3] * 1.2, band[..., :3])
    finish('trim', out, H, C, S, 4.)


def carve(out, n=2048):
    k = n / 8.
    H = np.zeros((n, n), 'f4')
    C = np.broadcast_to(STONE, (n, n, 3)).astype('f4').copy()

    def put(name, p, seed, **kw):
        x0, y0, x1, y1 = [int(round(v * k)) for v in CARVE[name]]
        h, c = relief(p.get(), seed, **kw)
        h, c = h[:y1 - y0, :x1 - x0], c[:y1 - y0, :x1 - x0]
        g = 6
        H[y0 - g:y0 - g + h.shape[0] + 2 * g, x0 - g:x0 - g + h.shape[1] + 2 * g] = np.pad(h, g, mode='edge')[:, :]
        C[y0 - g:y0 - g + h.shape[0] + 2 * g, x0 - g:x0 - g + h.shape[1] + 2 * g] = np.pad(c, ((g, g), (g, g), (0, 0)), mode='edge')

    def size(name):
        x0, y0, x1, y1 = CARVE[name]
        return x1 - x0, y1 - y0
    # portal field, a door front in parts: the sleeper's brow and open eye over the door, stepped water at its ends, a framed panel each side
    w, h = size('portal')
    p = Paint(w, h, k)
    p.rect(0, 0, w, h, 0)
    L = lambda *q: np.column_stack([np.concatenate([np.linspace(a[n_], b[n_], 60) for a, b in zip(q, q[1:])]) for n_ in (0, 1)])
    def line(q, wide, c, cream=.045, taper=None):
        p.stroke(q, wide + cream, 3, taper); p.stroke(q, wide, c, taper)
    p.rect(.10, .10, w - .10, .84, 3); p.rect(.135, .135, w - .135, .805, 2)
    for s in (-1, 1):
        fx = lambda x: w / 2 + s * x
        t = np.linspace(0, 1, 160)
        for wide, x0, x1, y0, lift, c in ((.115, .03, 1.20, .70, .44, 1), (.05, .20, 1.03, .715, .29, 5), (.05, .33, .90, .735, .17, 1)):
            line(np.column_stack((fx(x0 + (x1 - x0) * t), y0 - lift * np.sin(np.pi * t) ** .8)), wide, c)
        for n_ in range(3):                                  # water going down in steps from the brow to the corner
            x0 = 1.27 + .22 * n_
            p.fill([(fx(x0), .79), (fx(x0), .29 + .13 * n_), (fx(x0 + .22), .29 + .13 * n_), (fx(x0 + .22), .79)], 1)
            line(L((fx(x0), .76), (fx(x0), .29 + .13 * n_), (fx(x0 + .22), .29 + .13 * n_)), .02, 3, .012)
            p.disc(fx(x0 + .11), .66, .045, 3); p.disc(fx(x0 + .11), .66, .022, 4)
        # side panel: half sun, climbing serpent, square key
        a, b = sorted((fx(1.10), fx(2.00)))
        p.rect(a, .95, b, h - .10, 3); p.rect(a + .035, .985, b - .035, h - .135, 5)
        c = (a + b) / 2
        p.rect(a + .09, 1.04, b - .09, 1.50, 3); p.rect(a + .115, 1.065, b - .115, 1.475, 1)
        for r_, q in ((.30, 3), (.275, 2), (.19, 3), (.165, 1), (.085, 3), (.06, 4)):
            u = np.linspace(np.pi, 2 * np.pi, 60); p.fill(np.column_stack((c + r_ * np.cos(u), 1.475 + r_ * np.sin(u))), q)
        for q in range(7):
            u = np.pi * (1 + (q + .5) / 7); p.disc(c + .235 * np.cos(u), 1.475 + .235 * np.sin(u), .02, 3)
        y0, y1 = 1.57, 3.02
        p.rect(a + .09, y0, b - .09, y1, 3); p.rect(a + .115, y0 + .025, b - .115, y1 - .025, 2)
        y = np.linspace(y0 + .10, y1 - .05, 300); f = (y - y0) / (y1 - y0)
        wave = lambda y_: c + s * .13 * np.sin(2 * np.pi * 1.5 * (y_ - y0) / (y1 - y0))
        for n_ in range(3):                                  # a curl grown out of every bend, joined to the body
            ym = y0 + (y1 - y0) * (n_ + .5) / 3; side = s * (1 if n_ % 2 == 0 else -1); r_ = .125
            cx = wave(ym) - side * .27
            sp = spiral(0, 0, r_, 1.35, np.pi * .5, -1); sp = np.column_stack((cx + side * -sp[:, 0], ym + .02 + sp[:, 1]))
            line(np.vstack((L((wave(ym + .15), ym + .19), tuple(sp[0])), sp)), .05, 1, .035, np.concatenate((np.ones(60), np.linspace(1, .5, len(sp)))))
            p.disc(cx, ym + .02, .03, 3)
        line(np.column_stack((wave(y), y)), .125, 1, .05, .55 + .45 * np.minimum(1, f * 2.2))
        for n_ in range(10):
            ye = y0 + .30 + n_ * .115; p.disc(wave(ye), ye, .018, 3)
        p.disc(wave(y0 + .13), y0 + .13, .085, 3); p.disc(wave(y0 + .13), y0 + .13, .062, 1); p.disc(wave(y0 + .13), y0 + .12, .03, 3); p.disc(wave(y0 + .13), y0 + .12, .017, 4)
        p.rect(a + .09, 3.09, b - .09, 3.61, 3); p.rect(a + .115, 3.115, b - .115, 3.585, 1)
        X = lambda v: c + s * v
        line(L((X(-.27), 3.54), (X(-.27), 3.17), (X(.27), 3.17), (X(.27), 3.53), (X(-.13), 3.53), (X(-.13), 3.29), (X(.14), 3.29), (X(.14), 3.41), (X(-.02), 3.41)), .048, 5, .0)
    u = np.linspace(0, np.pi, 60)                             # the eye: lidded, slit, awake
    eye = np.vstack((np.column_stack((w / 2 - .20 * np.cos(u), .47 - .17 * np.sin(u))), np.column_stack((w / 2 + .20 * np.cos(u), .47 + .17 * np.sin(u)))))
    p.fill(eye, 3); line(eye, .03, 1, .03); p.disc(w / 2, .47, .115, 1); p.disc(w / 2, .47, .09, 3)
    p.fill([(w / 2, .37), (w / 2 + .03, .47), (w / 2, .57), (w / 2 - .03, .47)], 4)
    for a in ((0, 0, w, .07), (0, h - .06, w, h), (0, 0, .07, h), (w - .07, 0, w, h)):
        p.rect(*a, 5)
    put('portal', p, 201)
    # gate lintel: one eye, two serpents
    w, h = size('lintel')
    p = Paint(w, h, k)
    p.rect(0, 0, w, h, 2)
    for s in (-1, 1):
        t = np.linspace(0, 1, 400)
        x = .28 + 2.35 * t
        y = h / 2 + .24 * np.sin(t * 2 * np.pi * 1.25 + .6) * (1 - .25 * t)
        q = np.column_stack((w / 2 + s * x, y))
        p.stroke(q, .27, 3, 1 - .45 * t)
        p.stroke(q, .215, 1, 1 - .45 * t)
        for (cx, cy, r) in ((.95, .93, .20), (1.62, .28, .20), (2.2, .86, .17)):
            sp = spiral(0, 0, r, 1.5, .4)
            sp = np.column_stack((w / 2 + s * (cx + sp[:, 0]), cy + sp[:, 1]))
            p.stroke(sp, .085, 3)
            p.stroke(sp, .05, 5)
    p.disc(w / 2, h / 2, .36, 3)
    p.disc(w / 2, h / 2, .31, 1)
    p.disc(w / 2, h / 2, .2, 3)
    p.disc(w / 2, h / 2, .15, 4)
    p.disc(w / 2 - .03, h / 2 - .03, .06, 3)
    p.rect(0, 0, w, .07, 5)
    p.rect(0, h - .07, w, h, 5)
    put('lintel', p, 211)
    for name, seed in (('pierA', 221), ('pierB', 231)):
        w, h = size(name)
        p = Paint(w, h, k)
        p.rect(.06, .06, w - .06, h - .06, 5)
        p.rect(.10, .10, w - .10, h - .10, 0)
        if name == 'pierA':       # square key over a curl
            a = [(.17, .2), (.58, .2), (.58, .8), (.28, .8), (.28, .42), (.46, .42), (.46, .62)]
            for (x, y), (X, Y) in zip(a, a[1:]):
                p.stroke(np.column_stack((np.linspace(x, X, 60), np.linspace(y, Y, 60))), .075, 5)
            p.stroke(spiral(w / 2, 1.24, .24, 1.8, 2.2), .075, 5)
        else:                     # a seated reptile: back, tail, crest, eye
            t = np.linspace(0, 1, 160)
            back = np.column_stack((.22 + .30 * np.sin(t * 2.6), .28 + 1.0 * t))
            p.stroke(back, .12, 5, .6 + .7 * np.sin(np.pi * t))
            p.stroke(spiral(.36, 1.32, .2, 1.4, 5.2, -1), .07, 5)
            for i in range(6):
                x, y = back[14 + 16 * i]
                p.fill([(x + .05, y - .05), (x + .19, y - .03), (x + .06, y + .06)], 5)
            p.fill([(.13, .2), (.42, .18), (.46, .32), (.16, .38)], 5)
            p.disc(.3, .26, .03, 4)
        put(name, p, seed, depth=.026)
    for name, seed in (('slabA', 241), ('slabB', 251)):
        w, h = size(name)
        p = Paint(w, h, k)
        p.rect(.05, .05, w - .05, h - .05, 5)
        if name == 'slabA':
            for i in range(5):
                x = np.linspace(.12, w - .12, 160)
                p.stroke(np.column_stack((x, .28 + i * .27 + .09 * np.sin(x * 11 + i * 1.2))), .06, 4)
        else:
            p.stroke(spiral(w / 2, .62, .36, 2.2, 1), .065, 4)
            p.stroke(spiral(w / 2, 1.28, .24, 1.6, 4, -1), .06, 4)
        put(name, p, seed, depth=.022)
    w, h = size('medal')
    p = Paint(w, h, k)
    p.rect(0, 0, w, h, 2)
    p.disc(w / 2, h / 2, .8, 3)
    p.disc(w / 2, h / 2, .74, 1)
    for i in range(12):
        a = i * np.pi / 6
        p.fill([(w / 2 + r * np.cos(a + o), h / 2 + r * np.sin(a + o)) for r, o in ((.42, -.2), (.7, 0), (.42, .2))], 3)
    p.disc(w / 2, h / 2, .4, 3)
    p.disc(w / 2, h / 2, .34, 2)
    p.stroke(spiral(w / 2, h / 2, .26, 1.8, 0), .06, 3)
    put('medal', p, 261)
    w, h = size('band')
    p = Paint(w, h, k)
    serpent(p, 0, w, .07, h - .14, w / 4, wide=.15)
    p.rect(0, 0, w, .075, 5)
    p.rect(0, h - .075, w, h, 5)
    put('band', p, 271)
    w, h = size('plain')
    p = Paint(w, h, k)
    put('plain', p, 281)
    w, h = size('disc')
    p = Paint(w, h, k)
    p.disc(w / 2, h / 2, .74, 3)
    for i in range(11):
        p.disc(w / 2, h / 2, .72 - i * .06, 4 if i % 2 else 3)
    put('disc', p, 291, base=np.array((150, 116, 70.)))
    w, h = size('fretpanel')
    p = Paint(w, h, k)
    p.rect(0, 0, w, h, 1)
    a = [(.2, 1.3), (1.3, 1.3), (1.3, .2), (.42, .2), (.42, 1.04), (1.04, 1.04), (1.04, .46), (.68, .46), (.68, .8)]
    for (x, y), (X, Y) in zip(a, a[1:]):
        p.stroke(np.column_stack((np.linspace(x, X, 80), np.linspace(y, Y, 80))), .11, 3)
    put('fretpanel', p, 301)
    finish('carve', out, H, C, .16, 8.)


def wood(out, n=1024):
    """The shared timber (sheets/wood.py) in Tsonac's hand: adzed hardwood, sun-greyed, with our rope and reed on the same sheet."""
    from sheets import wood as W
    k = n / 2.
    look = W.Wood(base=(116, 90, 56), grey=.42, wear=.6, checks=.85, knots=6., rings=110., tool='adze', moss=.18, seed=44)
    c, H, shine, _ = W.timber(look, n, 2., {q: b - a for q, (a, b) in WOOD.items()})
    C = _srgb(c)
    spec = .06 + .3 * shine
    from sheets import fibre as F
    c, h, sh, _ = F.fibre(F.Fibre(straw=(196, 160, 98), cane=(140, 116, 72), rope=(158, 132, 88), age=.35, wet=.2, weave='plain', strand=.032, lay=.075, seed=3), n)
    for row, name in (('rope', 'rope'), ('weave', 'thatch')):
        a, b = [int(v * k) for v in WOOD[row]]
        p, q = [int(round(v * n)) for v in F.rows()[name]]
        q = q if row == 'rope' else p + b - a
        fit = lambda v: np.asarray(Image.fromarray(v[p:q].astype('f4')).resize((n, b - a), Image.LANCZOS))
        H[a:b], spec[a:b] = fit(h), .06 + .3 * fit(sh)
        C[a:b] = _srgb(np.dstack([fit(c[..., j]) for j in range(3)]).clip(0, 1))
    finish('wood', out, H, C, spec, 2., ao=.35)


def vine(out, n=2048):
    """Four hanging curtains side by side, each a quarter wide: long, short, full, thin. Cut-out alpha."""
    N = n * 2                                       # drawn at double size
    s = N / 1024.
    col, mask, hgt = Image.new('RGB', (N, N), (40, 50, 22)), Image.new('L', (N, N), 0), Image.new('L', (N, N), 90)
    dc, dm, dh = ImageDraw.Draw(col), ImageDraw.Draw(mask), ImageDraw.Draw(hgt)
    lean = Image.new('RGB', (N, N), (128, 128, 0))
    dl = ImageDraw.Draw(lean)
    r = np.random.default_rng(9)
    w = N / 4
    u_ = np.linspace(0, 1, 11)
    half = .50 * np.sin(np.pi * u_ ** .62) ** .85 * (1 - .25 * u_)                # a heart at the stalk, drawn out to a drip tip
    half[-2] *= .45

    def leaf(x, y, q, a, g, z):
        """A curved leaf with a rib, side veins and a shaded fold; it bends along its length and each half turns its own way."""
        bend = r.uniform(-.35, .35); wide = r.uniform(.75, 1.1); L = 1.55 * q
        an = a + bend * (u_ - .3); X = x + np.concatenate(([0], np.cumsum(np.cos(an[:-1]) * L / 10))); Y = y + np.concatenate(([0], np.cumsum(np.sin(an[:-1]) * L / 10)))
        side = np.column_stack((-np.sin(an), np.cos(an))); rib = np.column_stack((X, Y))
        edge = {k: rib + k * side * (half * wide * q)[:, None] for k in (-1, 1)}
        outline = [tuple(v) for v in np.vstack((edge[1], edge[-1][::-1]))]
        off = np.array((.06, .16)) * q
        dc.polygon([(v[0] + off[0], v[1] + off[1]) for v in outline], fill=tuple(int(v * .30) for v in g))          # its shade on what lies under
        tip = np.array((np.cos(a), np.sin(a))) * r.uniform(.05, .45)
        for k in (-1, 1):
            t0 = tip + k * np.array((-np.sin(a), np.cos(a))) * r.uniform(.12, .5) + r.normal(0, .10, 2)
            for m_, (f0, f1) in enumerate(((0, .4), (.4, .75), (.75, 1.))):              # rolling away from the rib
                t = t0 * (.55 + .5 * m_); t = t / max(1, np.hypot(*t) / .8)
                for b0, b1, sh in ((0, 4, .80), (3, 8, 1.), (7, 10, 1.14)):
                    A_, B_ = rib + (edge[k] - rib) * f0, rib + (edge[k] - rib) * f1
                    lit = (1 + .40 * (-.35 * t[0] - .94 * t[1])) * sh * (1.06 - .10 * m_)
                    P = [tuple(v) for v in np.vstack((A_[b0:b1 + 1], B_[b0:b1 + 1][::-1]))]
                    dc.polygon(P, fill=tuple(int(max(0, min(255, v * lit))) for v in g)); dl.polygon(P, fill=(int(128 + 127 * t[0]), int(128 + 127 * t[1]), 0))
            for v in (2, 4, 6):
                dc.line([tuple(rib[v]), tuple(rib[v + 2] + (edge[k][v + 2] - rib[v + 2]) * .82)], fill=tuple(int(c * 1.16) for c in g), width=max(1, int(s * .35)))
        dc.line([tuple(v) for v in rib], fill=tuple(int(min(255, c * 1.34)) for c in g), width=max(1, int(s * .55)))
        dm.polygon(outline, fill=255); dh.polygon(outline, fill=int(60 + 190 * z)); dh.line([tuple(v) for v in rib], fill=int(40 + 175 * z), width=int(s * .8))

    def green(z, r):
        t = .40 + .72 * z
        k = r.random()
        base = (66, 80, 34) if k < .55 else (48, 74, 38) if k < .85 else (88, 92, 36) if k < .97 else (104, 82, 40)
        return tuple(int(c * t * f) for c, f in zip(base, r.uniform(.88, 1.12, 3)))
    for c in range(4):
        x0 = c * w
        dens, reach = [(.9, .98), (1.0, .80), (1.2, .92), (.5, .98)][c]
        strands = []
        for i in range(int(13 * dens) + 4):
            x = x0 + w * r.uniform(.14, .86)
            L = N * reach * r.uniform(.12, 1) ** 1.25 * (1 - .75 * (abs((x - x0) / w - .5) * 2) ** 1.6)
            strands.append((x, L, r.uniform(0, 6)))
        leaves = []
        for x, L, ph in strands:
            ys = np.linspace(0, L, 60)
            xs = x + np.sin(ys / N * 9 + ph) * w * .045
            for a, b in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
                dc.line([*a, *b], fill=(74, 62, 36), width=int(3 * s)); dm.line([*a, *b], fill=255, width=int(3 * s))
            for t in range(int(L / (8.5 * s))):
                y = r.uniform(0, L)
                k = np.interp(y, ys, xs)
                leaves.append((r.random(), k + r.normal(0, w * .034), y, s * r.uniform(9, 19) * (1.15 - .45 * y / N), r.uniform(.4, 2.74)))
        for i in range(int(330 * dens)):           # a full head where it spills over the stone, round at its shoulders
            f = r.uniform(-1, 1); leaves.append((r.random(), x0 + w * (.5 + .43 * f), r.uniform(0, 1) * N * .14 * max(.12, 1 - abs(f) ** 2.4), s * r.uniform(9, 19), r.uniform(.3, 2.84)))
        for z, x, y, q, a in sorted(leaves):
            if not x0 + 4 * s + 1.4 * q * max(0, -np.cos(a)) + .5 * q < x < x0 + w - 4 * s - 1.4 * q * max(0, np.cos(a)) - .5 * q:
                continue
            leaf(x, y, q, a, green(z, r), z)
    # under the short curtain, a bush that stands up from the foot of the sheet, its crown uneven
    for z in np.sort(r.random(620)):
        f = r.uniform(-1, 1); crown = (1 - abs(f) ** 2.2) * (.80 + .2 * np.sin(f * 7 + 1))
        x, up = w * (1.5 + .40 * f), r.random() ** .8 * crown
        y, q, a = N * (1 - .148 * up), s * r.uniform(8, 16), -np.pi / 2 + f * 1.1 + r.normal(0, .55)
        if y + 1.6 * q * np.sin(a) < N * .836 or not w + 4 * s + 1.6 * q < x < 2 * w - 4 * s - 1.6 * q:
            continue
        leaf(x, y, q, a, green(z, r), z)
    # and at the foot of the other two, what falls: loose leaves lying flat, thick along the wall and thin away from it
    for c in (2, 3):
        for z in np.sort(r.random(150)):
            f, d = r.uniform(-1, 1), r.random() ** 1.9
            q, a = s * r.uniform(6, 13), r.uniform(0, 2 * np.pi)
            x, y = w * (c + .5 + .44 * f), N * (.911 + .078 * d)
            if abs(f) > 1 - .5 * d * r.random() or not N * .908 + q * 1.6 < y < N - 1.6 * q or not c * w + 1.8 * q < x < (c + 1) * w - 1.8 * q:
                continue
            g = np.array(((92, 72, 40), (74, 56, 34), (104, 88, 42), (62, 70, 34))[r.integers(4)]) * r.uniform(.7, 1.15)
            leaf(x, y, q, a, tuple(int(v) for v in g), z)
    col, mask, hgt = [i.resize((n, n), Image.LANCZOS) for i in (col, mask, hgt)]
    A = np.asarray(mask)
    rgb = np.asarray(col, 'f4')
    # bleed colour under the cut so mips do not fringe
    solid = A > 127
    idx = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = rgb[idx[0], idx[1]]
    finish('vine', out, nd.gaussian_filter(np.asarray(hgt, 'f4') / 255, 1) * .02, rgb * (1.02, 1.12, .92), .05, 2., ao=.35)
    Image.fromarray(np.dstack((np.asarray(Image.open(out / 'vine.png').convert('RGB')), A))).save(out / 'vine.png')
    t = np.asarray(lean.resize((n, n), Image.LANCZOS), 'f4')[idx[0], idx[1], :2] / 127.5 - 1
    old = np.asarray(Image.open(out / 'vine_n.png'))
    v = np.dstack((t, np.ones((n, n), 'f4'))) + (old[..., :3] / 127.5 - 1) * (.5, .5, 0)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    Image.fromarray(np.dstack((np.rint((v * .5 + .5) * 255).astype('u1'), old[..., 3]))).save(out / 'vine_n.png')


def cloth(out, n=1024):
    big, weave = noise(n, 1.8, 501, 1, 14), noise(n, .5, 502, 60)
    y, x = np.mgrid[0:n, 0:n] / n
    fold = noise(n, 2.0, 503, 2, 9, aspect=(1, 5))
    C = np.zeros((n, n, 3), 'f4')
    third = n // 3
    C[:third] = np.array((142, 70, 52.))
    C[third:2 * third] = np.array((112, 118, 84.))
    band = (np.abs(((y * 12) % 1) - .5) < .11) & (y < 2 / 3)
    C = np.where(band[..., None], CREAM * .8, C)
    # plain linen, pale and unstriped: any dye is laid over it by vertex colour
    linen = y >= 2 / 3
    C = np.where(linen[..., None], np.array((214, 206, 188.)), C)
    slub = noise(n, .8, 504, 8, 200, aspect=(6, 1))
    C = C * (1 + .10 * big + .05 * weave + np.where(linen, .05 * slub, 0))[..., None]
    finish('cloth', out, fold * .006 + weave * .0005, C, .04, 1.5, ao=.4)


def hides(out, n=1024):
    """Two scraped skins side by side, neck down, cut out by alpha: a skin's own outline, smoke at the spine, thin pale flanks, peg holes, a fringe of hair."""
    C, H, A = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.zeros((n, n), bool)
    big, mid, fine = noise(n, 1.7, 511, 2, 14), noise(n, 1.5, 512, 8, 70), noise(n, .8, 513, 60)
    # half outline from hind legs to neck: (down, out), both as parts of the skin
    line = np.array(((.045, 0), (.05, .09), (.035, .20), (.02, .33), (.03, .42), (.075, .45), (.12, .40), (.17, .325), (.25, .30), (.36, .335), (.48, .37), (.58, .355),
                     (.65, .33), (.69, .37), (.72, .445), (.765, .465), (.80, .43), (.815, .33), (.835, .22), (.88, .15), (.93, .13), (.965, .09), (.975, 0)))
    w = n // 2
    for k in range(2):
        r = np.random.default_rng(520 + k)
        half = [np.column_stack((line[:, 0] + r.normal(0, .007, len(line)), line[:, 1] * r.uniform(.93, 1.03, len(line)))) for _ in (0, 1)]
        t = np.linspace(0, len(line) - 1, 160)
        def smooth(q):
            q = np.column_stack([np.interp(t, np.arange(len(line)), q[:, j]) for j in (0, 1)])
            return nd.gaussian_filter1d(q, 3.2, axis=0, mode='nearest')
        a, b = map(smooth, half)
        im = Image.new('L', (w * 2, n * 2))
        ImageDraw.Draw(im).polygon([((.5 + x) * w * 2, y * n * 2) for y, x in a] + [((.5 - x) * w * 2, y * n * 2) for y, x in b[::-1]], fill=255)
        m = np.asarray(im.resize((w, n), Image.LANCZOS), 'f4') / 255
        s = (slice(None), slice(k * w, k * w + w))
        ragged = nd.gaussian_filter(m, 5) + .10 * mid[s] + .06 * fine[s] > .5
        ragged, _ = nd.label(ragged)
        ragged = ragged == ragged[n // 2, w // 2]
        y, x = np.mgrid[0:n, 0:w]
        y, x = y / n, x / w - .5
        d = nd.distance_transform_edt(ragged) / n                         # from the edge, in skin lengths
        spine = np.exp(-(np.abs(x + .012 * big[s]) / .055) ** 1.3) * step(.05, .15, y)
        ribs = np.sin((y * 34 + abs(x) * 9 + .5 * big[s])) * np.exp(-((y - .47) / .17) ** 2) * step(.05, .12, abs(x)) * (1 - step(.24, .32, abs(x)))
        flank = np.exp(-((abs(x) - .24) / .07) ** 2) * np.exp(-((y - .42) / .2) ** 2)
        base = np.array((186, 148, 104.)) if k == 0 else np.array((170, 142, 108.))
        c = base * (1 + .09 * big[s] + .05 * mid[s] + .035 * fine[s] + .05 * ribs)[..., None]
        c = mix(c, np.array((112, 76, 48.)), sat(.62 * spine + .12 * step(.4, 1.5, big[s])))
        c = mix(c, np.array((205, 172, 122.)), sat(.55 * flank * (1 + .5 * mid[s])))
        edge = 1 - step(.0, .020, d)
        c = mix(c, np.array((66, 44, 28.)) * (1 + .3 * fine[s])[..., None], sat(edge * .85))         # hair left at the rim
        h = .010 * (1 - np.exp(-d / .012)) * -1 * .5 + .0018 * ribs + .0006 * mid[s] + .0004 * fine[s] + .002 * spine
        for py, px in ((.04, .36), (.055, -.36), (.745, .42), (.75, -.42), (.13, .36), (.13, -.36), (.50, .345), (.50, -.345), (.95, .06), (.95, -.06)):
            q = np.hypot((x - px) * .5, y - py)
            h -= .003 * np.exp(-(q / .010) ** 2)
            c = mix(c, np.array((38, 26, 18.)), np.exp(-(q / .0055) ** 4) * .9)
            c = c * (1 + .14 * np.exp(-(q / .03) ** 2))[..., None]
        C[s], H[s], A[s] = c, h, ragged
    idx = nd.distance_transform_edt(~A, return_distances=False, return_indices=True)
    finish('hide', out, H[idx[0], idx[1]], C[idx[0], idx[1]], .10, 1.7, ao=.5)
    Image.fromarray(np.dstack((np.asarray(Image.open(out / 'hide.png').convert('RGB')), A.astype('u1') * 255))).save(out / 'hide.png')


def glow(out, n=256):
    y, x = np.mgrid[0:n, 0:n] / n
    g = 7
    a, b = np.abs(((x + y) * g) % 1 - .5), np.abs(((x - y) * g) % 1 - .5)
    lat = np.maximum(step(.36, .42, a), step(.36, .42, b))
    f = noise(n, 1.8, 601, 1, 8)
    light = (1 - lat) * (.75 + .2 * f + .25 * (1 - y))
    C = np.array((120, 88, 50.)) * lat[..., None] + np.array((118, 72, 34.)) * sat(light)[..., None]
    finish('glow', out, lat * .012, C, .08, 1., ao=.2)
    Image.fromarray(np.rint((np.array((235, 128, 46.)) * (sat(light) * (.35 + .65 * step(1.0, .2, np.maximum(abs(x - .5), abs(y - .5)) * 2)))[..., None]).clip(0, 255)).astype('u1')).save(out / 'glow_g.png')


def lantern(out, n=128):
    """A lantern's panes, on a sheet nothing else uses so the game can light them: oiled reed paper behind three slats, bright at its middle. One pane to the sheet."""
    y, x = np.mgrid[0:n, 0:n] / n
    slat = np.maximum(step(.40, .46, np.abs((x * 4) % 1 - .5)), step(.44, .47, np.abs((y * 3) % 1 - .5)))
    f = noise(n, 1.8, 611, 1, 12)
    heart = np.exp(-((x - .5) ** 2 / .10 + (y - .58) ** 2 / .16))
    light = (1 - slat) * (.42 + .65 * heart + .10 * f)
    C = np.array((104, 74, 42.)) * slat[..., None] + np.array((168, 104, 46.)) * sat(light)[..., None]
    finish('lantern', out, slat * .006, C, .08, .3, ao=.2)
    Image.fromarray(np.rint((np.array((255, 158, 66.)) * sat(light)[..., None]).clip(0, 255)).astype('u1')).save(out / 'lantern_g.png')


def soil(out, n=1024):
    """Dark leaf mould with moss and small stones, for beds and root rings."""
    big, mid, fine = noise(n, 1.8, 701, 1, 16), noise(n, 1.3, 702, 8, 160), noise(n, .7, 703, 60)
    ident, dist, U, V = blocks(n, 3., [.11, .14, .09, .12, .10, .13, .12, .10, .14, .15] * 2 + [.6], (.08, .2), 705, warp=.05)
    st = step(.01, .03, dist) * (noise(n, 1.5, 706, 6, 60) > 1.0)
    c = np.array((92, 74, 48.)) * (1 + .12 * big + .16 * mid + .12 * fine)[..., None]
    c = mix(c, np.array((86, 104, 40.)) * (1 + .15 * fine)[..., None], sat(big * .6 + mid * .4 + .15) * .8)
    c = mix(c, STONE * .7, st * .7)
    finish('soil', out, mid * .012 + fine * .004 + st * .02, c, .10, 3.)


def rock(out, n=2048):
    """The hill the city is cut from, still in the ground: river-dark, split along the grain, freckled with lichen. Four metres."""
    from sheets import field
    ease, nz = field.ease, field.noise
    d1, h1 = field.grain('dark_rock'); d2, h2 = field.grain('quarry_wall')
    k = ease(nz(811, 2, 9), -.3, .9)
    def cracks(seed, cells, wide, shake):           # rock breaks in straight runs that meet at corners: the edges of cells, bent a little, most of them healed
        from scipy.spatial import cKDTree
        g = np.random.default_rng(seed); P = g.random((cells, 2)); P = np.concatenate([P + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
        q = np.linspace(0, 1, n // 2, endpoint=False); Y, X = np.meshgrid(q, q, indexing='ij'); sh = lambda a: a[::2, ::2] * shake
        d = cKDTree(P * (1., 1.6)).query(np.stack((X + sh(nz(seed + 1, 3, 60, 1.4)), (Y + sh(nz(seed + 2, 3, 60, 1.4))) * 1.6), -1), k=2)[0]
        e = np.asarray(Image.fromarray((d[..., 1] - d[..., 0]).astype('f4')).resize((n, n), Image.BILINEAR))
        return (1 - ease(e, 0, wide)) * ease(nz(seed + 3, 2, 9), .0, .9)
    split, fine = cracks(812, 26, .016, .012), cracks(830, 190, .008, .006)
    h = .010 * h1 * (1 - k) + .012 * h2 * k + .020 * nz(816, 2, 14, 1.7) - .025 * split - .007 * fine
    tone = .5 + .20 * nz(817, 2, 10) + .16 * nz(818, 10, 60)
    c = field.mix(np.array((.030, .029, .026), 'f4'), np.array((.082, .077, .064), 'f4'), tone.clip(0, 1)) * np.clip(d1 * (1 - k) + d2 * k, .4, 1.7)[..., None] ** 1.3
    lich = ease(nz(819, 26, 160, .9) + .7 * nz(820, 2, 9), 1.5, 2.2); c = field.mix(c, np.array((.15, .155, .12), 'f4'), .5 * lich)
    c = field.mix(c, np.array((.022, .032, .010), 'f4'), .8 * ease(nz(821, 3, 40, 1.2) - .12 * h / h.std(), .75, 1.5))
    c = c * (1 - .6 * split - .35 * fine)[..., None]
    c, h, shine = field.develop(c.clip(0, 1).astype('f4'), h.astype('f4'), .16 + .1 * ease(tone, .4, .9), 4., 'stone', 1.15)
    finish('rock', out, h, _srgb(c), .08 + .9 * shine, 4., ao=.45)


MONTHS = ('Vakka', 'Xeech', 'Sisei', 'Hist-Deek', 'Hist-Dooka', 'Hist-Tsoko', 'Thtithil-Gah', 'Thtithil', 'Nushmeeko', 'Shaja-Nushmeeko', 'Saxhleel', 'Xulomaht')


def months(out, n=2048):
    """Sixteen carved signs, four by four: the twelve months of the Argonian year in order (sun, nut, sprout, sapling, tree, elder
    tree, basket of eggs, egg, lizard, walking lizard, one of the people, the dead), then heron, fern, a watching face and a knot."""
    H, C = np.zeros((n, n), 'f4'), np.zeros((n, n, 3), 'f4')
    q = n // 4
    line = lambda *p: np.concatenate([np.linspace(a, b, 60) for a, b in zip(p, p[1:])])
    ring = lambda x, y, rx, ry, a=0., b=2 * np.pi: np.column_stack((x + rx * np.cos(np.linspace(a, b, 120)), y + ry * np.sin(np.linspace(a, b, 120))))

    def leaf(p, x, y, a, L, w, c=3, vein=4):
        t = np.linspace(0, 1, 40)
        d, s = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
        half = (np.sin(np.pi * t ** .8) * w / 2)[:, None] * s
        mid = np.array((x, y)) + t[:, None] * L * d
        p.fill(np.concatenate((mid + half, (mid - half)[::-1])), c)
        p.stroke(mid[4:-6], .012, vein)

    def tree(p, x, y, h, k, c=5):
        """k: 0 a sapling, 1 grown, 2 old."""
        t = np.linspace(0, 1, 60)
        p.stroke(np.column_stack((x + .04 * np.sin(t * 5) * (k + 1), y - h * .62 * t)), (.05, .10, .19)[k], c, 1.25 - .5 * t)
        for i in range((3, 5, 7)[k]):
            a = -np.pi / 2 + (i - (2, 4, 6)[k] / 2) * (.75, .5, .40)[k]
            b = np.array((x, y - h * .5))
            e = b + np.array((np.cos(a), np.sin(a))) * h * (.42, .47, .50)[k]
            p.stroke(line(b, e), .035 + .012 * k, c)
            for j in (-.55, 0, .55):
                leaf(p, *(b + (e - b) * .72), a + j, h * .24, h * .13)
        for i in range((2, 4, 7)[k]):
            s = (i - ((2, 4, 7)[k] - 1) / 2) * .16
            u = np.linspace(0, 1, 50)
            p.stroke(np.column_stack((x + s * u * (1 + k * .55), y - .04 + .14 * u ** 1.5)), .03 + .012 * k, c, 1 - .5 * u)

    def lizard(p, x, y, s, up=False):
        t = np.linspace(0, 1, 150)
        if not up:
            b = np.column_stack((x + (t - .5) * 1.45 * s, y + .13 * s * np.sin(t * 7.6)))
            p.stroke(b, .17 * s, 5, np.interp(t, (0, .10, .2, .45, .62, 1), (.75, 1.1, .65, 1.15, .75, .1)))
            for i, o in ((38, -1), (42, 1), (84, -1), (88, 1)):
                c = b[i]
                p.stroke(line(c, c + (-.10 * s, o * .19 * s), c + (.03 * s, o * .30 * s)), .045 * s, 5)
                for z in (-.05, 0, .05):
                    p.stroke(line(c + (.03 * s, o * .29 * s), c + ((.03 + z) * s, o * .36 * s)), .016 * s, 5)
            p.disc(*(b[8] + (0, -.035 * s)), .022 * s, 4)
            for i in range(24, 110, 9):
                p.disc(*b[i], .016 * s, 2)
        else:
            b = np.column_stack((x + .16 * s * np.sin(t * 4.4 - .5), y - .52 * s + t * 1.0 * s))
            p.stroke(b, .18 * s, 5, np.interp(t, (0, .12, .22, .5, .68, 1), (.55, .85, .55, 1.15, .9, .15)))
            p.stroke(line(b[0], b[0] + (-.19 * s, .03 * s)), .085 * s, 5)
            p.disc(*(b[5] + (-.02 * s, -.01)), .02 * s, 4)
            for o in (-1, 1):
                p.stroke(line(b[45], b[45] + (o * .24 * s, .10 * s), b[45] + (o * .30 * s, -.12 * s)), .05 * s, 5)
                p.stroke(line(b[95], b[95] + (o * .20 * s, .14 * s), b[95] + (o * .14 * s, .36 * s), b[95] + (o * .26 * s, .38 * s)), .06 * s, 5)

    def face(p, x, y, s, dead=False):
        """One of the people from the front: horns, brow, two eyes, a toothed jaw."""
        p.fill([(x + a * s, y + b * s) for a, b in ((-.33, -.24), (-.22, -.40), (0, -.46), (.22, -.40), (.33, -.24), (.31, -.02), (.17, .10), (.15, .30), (.20, .38), (.10, .47), (-.10, .47), (-.20, .38), (-.15, .30), (-.17, .10), (-.31, -.02))], 3 if dead else 5)
        for o in (-1, 1):
            for a, L in ((.30, .30), (.18, .38), (.05, .42)):
                p.stroke(line((x + o * a * s, y - .36 * s), (x + o * (a * 1.7 + .02) * s, y - (.36 + L * .55) * s)), .05 * s, 5 if dead else 3, np.linspace(1, .3, 60))
            p.disc(x + o * .17 * s, y - .12 * s, .10 * s, 4 if dead else 3)
            if not dead:
                p.fill(ring(x + o * .17 * s, y - .12 * s, .028 * s, .085 * s), 4)
            p.stroke(ring(x + o * .17 * s, y - .12 * s, .145 * s, .135 * s, -2.9, -.24), .035 * s, 2)
            p.stroke(line((x + o * .035 * s, y + .21 * s), (x + o * .075 * s, y + .17 * s)), .03 * s, 4)
        p.stroke(line((x - .16 * s, y + .33 * s), (x + .16 * s, y + .33 * s)), .025 * s, 4)
        for i in range(5):
            z = x + (i - 2) * .062 * s
            p.fill([(z - .022 * s, y + .33 * s), (z + .022 * s, y + .33 * s), (z, y + .40 * s)], 4)
    for i in range(16):
        w, h = (1.83, 1.30) if i < 12 else (.80, 1.30) if i < 14 else (1.1, 1.1)
        p = Paint(w, h, 360)
        p.rect(0, 0, w, h, 5); p.rect(.05, .05, w - .05, h - .05, 1 if i % 3 != 1 else 2); 
        x, y, back = w / 2, h / 2, 2 if i % 3 != 1 else 1
        if i == 0:
            for j in range(16):
                a = j * np.pi / 8
                L = .50 if j % 2 == 0 else .40
                p.fill([(x + .27 * np.cos(a - .13), y + .27 * np.sin(a - .13)), (x + .27 * np.cos(a + .13), y + .27 * np.sin(a + .13)), (x + L * np.cos(a), y + L * np.sin(a))], 3)
            p.disc(x, y, .25, 5); p.stroke(spiral(x, y, .19, 2.2, 0), .035, 4)
        elif i == 1:
            for o in (-1, 0, 1):
                cx, cy = x + o * .47, y + .08 + .06 * abs(o)
                p.fill(ring(cx, cy, .19, .25), 5); p.fill(ring(cx, cy - .17, .21, .11, np.pi, 2 * np.pi), back)
                p.stroke(line((cx, cy - .27), (cx + .03, cy - .40)), .035, 3); p.stroke(ring(cx, cy + .02, .09, .19, -1.3, 1.3), .016, 4)
        elif i == 2:
            p.stroke(ring(x, y + .62, .62, .26, np.pi, 2 * np.pi), .08, back)
            p.stroke(line((x, y + .38), (x - .02, y + .1), (x + .02, y - .12)), .06, 5)
            for a, L in ((-2.6, .46), (-.55, .46), (-1.95, .40), (-1.15, .40)):
                leaf(p, x + .01, y + .02 - .1 * (L < .45), a, L, .18)
        elif i in (3, 4, 5):
            tree(p, x, y + .44, (.72, .98, 1.02)[i - 3], i - 3)
            if i == 5:
                for o in (-1, 1):
                    tree(p, x + o * .66, y + .48, .5, 0)
        elif i == 6:
            for a, b in ((-.27, -.06), (0, -.13), (.27, -.06), (-.14, -.24), (.14, -.24)):
                p.fill(ring(x + a, y + b, .12, .16), 3)
            p.fill([(x - .52, y - .02), (x + .52, y - .02), (x + .36, y + .42), (x - .36, y + .42)], 5)
            for j in range(4):
                p.stroke(line((x - .50 + j * .04, y + .05 + j * .10), (x + .50 - j * .04, y + .05 + j * .10)), .02, 4)
            for j in range(-4, 5):
                p.stroke(line((x + j * .11, y), (x + j * .08, y + .41)), .014, 4)
        elif i == 7:
            p.fill(ring(x, y, .33, .45), 3); p.stroke(ring(x, y, .43, .54), .03, 5)
            p.stroke(line((x - .30, y - .05), (x - .16, y + .06), (x - .05, y - .07), (x + .08, y + .06), (x + .19, y - .06), (x + .31, y + .05)), .025, 4)
            p.stroke(spiral(x, y + .22, .11, 1.4, 0), .03, 1)
        elif i == 8:
            lizard(p, x, y, 1.0)
        elif i == 9:
            lizard(p, x, y + .02, 1.0, True)
            for o in (-1, 1):
                p.stroke(spiral(x + o * .60, y, .19, 1.6, 0, o), .04, 3)
        elif i == 10:
            face(p, x, y + .10, 1.0)
            for o in (-1, 1):
                leaf(p, x + o * .42, y + .42, -np.pi / 2 + o * .25, .62, .16)
        elif i == 11:
            face(p, x, y + .10, .92, True)
            for o in (-1, 1):
                for j in range(3):
                    p.stroke(np.column_stack((x + o * (.50 + .13 * j) + .035 * np.sin(np.linspace(0, 9, 80)), np.linspace(y - .40, y + .42, 80))), .03, 5)
        elif i == 12:       # heron
            t = np.linspace(0, 1, 120)
            p.stroke(np.column_stack((x + .02 - .17 * np.sin(t * 5.2), y - .42 + .55 * t)), .06, 5, .8 + .8 * t ** 3)
            p.fill(ring(x + .07, y + .16, .20, .13), 5); leaf(p, x - .08, y + .1, .5, .44, .17)
            p.stroke(line((x + .02, y - .42), (x - .24, y - .37)), .04, 3, np.linspace(1.1, .3, 60)); p.disc(x + .02, y - .425, .055, 5); p.disc(x, y - .43, .016, 4)
            for o in (0, .12):
                p.stroke(line((x + o, y + .26), (x + o - .03, y + .42), (x + o + .02, y + .54), (x + o - .10, y + .55)), .025, 5)
            for o in (.1, .17):
                p.stroke(line((x + .05, y - .45), (x + .05 + o, y - .54 + o * .5)), .02, 3)
        elif i == 13:       # fern in a pot of earth
            for j in range(9):
                a = -np.pi / 2 + (j - 4) * .20
                leaf(p, x + (j - 4) * .012, y + .30, a, .80 - .075 * abs(j - 4), .10)
            p.fill([(x - .2, y + .28), (x + .2, y + .28), (x + .14, y + .54), (x - .14, y + .54)], 5); p.stroke(line((x - .17, y + .36), (x + .17, y + .36)), .02, 4)
        elif i == 14:
            face(p, x, y + .06, 1.02)
        else:
            t = np.linspace(0, 2 * np.pi, 500)
            z = np.column_stack((x + .36 * np.sin(2 * t), y + .36 * np.sin(3 * t + .6)))
            p.stroke(z, .12, 3, np.ones(500)); p.stroke(z, .075, back, np.ones(500))
        hh, c = relief(p.get(), 900 + i, wear=.50, depth=.030, n_edge=3.2)
        a, b = i // 4 * q, i % 4 * q
        g = lambda v: np.asarray(Image.fromarray(v.astype('f4')).resize((q, q), Image.LANCZOS))
        H[a:a + q, b:b + q] = g(hh)
        C[a:a + q, b:b + q] = np.dstack([g(c[..., k]) for k in range(3)])
    finish('months', out, H, C, .16, 5.6)


def metal(out, n=512):
    """Black iron above, bronze below (sheets/metal.py): straps, pins, hooks and lamp brackets. A metre across."""
    from sheets import metal as F
    c, h, shine, span = F.pair(F.of(F.IRON, rust=.55, pits=.7, rub=.25, blows=21, dents=1.3, seed=3), F.of(F.BRONZE, green=.6, rub=.3, seed=3), n)
    finish('metal', out, h, _srgb(c), .1 + .8 * shine, span, ao=.4)


ALL = dict(metal=metal, months=months, **{q: partial(quarry, q) for q in ('wall', 'wallwet', 'flags')}, roof=partial(quarry, 'roof', n=1024), trim=trim, carve=carve, wood=wood, vine=vine, cloth=cloth, hide=hides, glow=glow, lantern=lantern, soil=soil, rock=rock)


def bake(out, only=None):
    from concurrent.futures import ProcessPoolExecutor
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    names = only or list(ALL)
    if len(names) == 1:
        ALL[names[0]](out)
        return
    with ProcessPoolExecutor(4) as pool:
        for job in [pool.submit(bake, out, [k]) for k in names]:
            job.result()


if __name__ == '__main__':
    bake(sys.argv[1], sys.argv[2:] or None)
