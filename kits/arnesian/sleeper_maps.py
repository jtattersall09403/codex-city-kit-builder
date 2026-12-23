"""The Stone-Sleepers' texture set: ten sheets for the whole city.

wall     coursed grey-tan ashlar, 4 m                       wallwet  the same hands, damp and mossy, for bases and quays
trim     friezes, fillets, dressed stone, stair strip, 4 m  carve    portal, gate lintel, pier panels, slabs, 8 m
flags    worn wet paving, 4 m                               roof     long rubbed roof slabs, 4 m
wood     boards, beams, rope, woven reed, 2 m               vine     hanging growth, cut out
cloth    awning cloth and hides                             glow     reed lattice lit from behind
"""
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
WOOD = dict(board0=(0, .25), board1=(.25, .5), board2=(.5, .75), board3=(.75, 1.), beam=(1.0, 1.32), rope=(1.32, 1.42), end=(1.42, 1.70), weave=(1.70, 2.0))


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


def wall(out, wet=False, n=2048):
    ident, dist, U, V = blocks(n, 4., [.62, .44, .70, .50, .40, .66, .68], (.50, 1.55), 31 if wet else 11, warp=.012)
    ident, dist = split(ident, dist, U, V, 4., 33)
    base = STONE * (.70 if wet else 1)
    h, rgb, g, body = stone_field(n, 4., 41 if wet else 21, ident, dist, joint=.007, bevel=.030, tone=.23, joints=.85, moss=.70 if wet else .42, base=base, wear=1.9, rough=.0048)
    # a few stones carry a pecked spiral or key, the masons' habit
    s = streaks(n, 77, .85 if not wet else 1.)
    rgb = rgb * (1 - .46 * s)[..., None]
    finish('wallwet' if wet else 'wall', out, h, rgb, .16 + .22 * wet + .05 * g, 4.)


def flags(out, n=2048):
    ident, dist, U, V = slabs(n, 4., 17, 51)
    h, rgb, g, body = stone_field(n, 4., 61, ident, dist, joint=.008, bevel=.030, moss=.06, base=np.array((128, 117, 98.)), rough=.0034, tone=.06, wear=1.5, joints=.55)
    big, mid = noise(n, 1.4, 68, 3, 14), noise(n, 1.5, 69, 6, 60)
    wet = step(-.55, .55, big + .35 * mid + .8 * (1 - body))
    rgb = rgb * (1 - .20 * wet)[..., None]
    h = h - .7 * wet * (h - blur(h, 14)) * .8
    finish('flags', out, h, rgb, .22 + .72 * wet, 4.)


def roof(out, n=1024):
    ident, dist, U, V = slabs(n, 4., 17, 73)
    h, rgb, g, body = stone_field(n, 4., 81, ident, dist, joint=.008, bevel=.03, moss=.36, base=np.array((126, 116, 98.)), rough=.0034, tone=.10, wear=1.4)
    # even at arm's length and from a hill: any patch bigger than a stone would show the tile
    wet = step(-.6, .8, noise(n, 1.6, 88, 5, 40))
    rgb = rgb * (1 - .12 * wet)[..., None]
    finish('roof', out, h, rgb, .22 + .55 * wet, 4.)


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
    h = h - bare * .0025
    return h, rgb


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
        put(row, h + g * .004, c)
    m = int(round(_ROWS['stair'] * k))
    big, mid, fine = noise(n, 1.8, 161, 1, 20)[:m], noise(n, 1.4, 162, 8, 180)[:m], noise(n, .8, 163, 60)[:m]
    y = np.arange(m)[:, None] / k                 # 0..0.29 tread from back to nosing, then riser
    h = mid * .0022 + fine * .0007 + big * .002
    c = np.array((176, 170, 154.)) * (1 + .09 * big + .06 * mid + .045 * fine)[..., None]
    nose = np.exp(-((y - .28) / .028) ** 2)
    c = mix(c, PALE * 1.05, (nose * sat(.65 + .3 * mid)) * .55)
    back = np.exp(-(y / .05) ** 2) + np.exp(-((y - .47) / .035) ** 2)
    c = mix(c, DARK * .8, sat(back * .62))
    c = mix(c, MOSS * .95, sat(back * .8 + .3 * big - .35) * .7)
    under = step(.292, .33, y) * (1 - step(.33, .40, y))
    c = c * (1 - .20 * under)[..., None]
    for x in np.cumsum([.4, .9, .7, 1.05, .8]):      # each step its own run of stones
        x += .02
        i = int((x % 4) * k)
        c[:, i - 2:i + 2] *= .5
        h[:, i - 2:i + 2] -= .01
    put('stair', h, c, .22 + .25 * sat(big)[:m])
    # second frieze: cut panels, teal ground, red frames, divided by bare stone
    p = Paint(4, _ROWS['panels'], k)
    x = 0
    for i, (w, kind) in enumerate(((1.08, 'key'), (.62, 'eye'), (1.20, 'wave'), (.50, 'curl'), (.60, 'bare'))):
        if kind == 'bare':
            p.rect(x + .02, .03, x + w - .02, .47, 5)
            for j in range(3):
                p.rect(x + .1, .12 + j * .11, x + w - .1, .155 + j * .11, 4)
            x += w
            continue
        p.rect(x + .02, .02, x + w - .02, .48, 1)
        p.rect(x + .055, .055, x + w - .055, .445, 3)
        p.rect(x + .075, .075, x + w - .075, .425, 2)
        cx = x + w / 2
        if kind == 'key':
            for s_ in (-1, 1):
                pts = [(.06, .37), (.42, .37), (.42, .14), (.16, .14), (.16, .27), (.31, .27)]
                for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
                    p.stroke(np.column_stack((cx + s_ * np.linspace(a0, a1, 70), np.linspace(b0, b1, 70))), .05, 5)
        elif kind == 'eye':
            for rr, c_ in ((.165, 3), (.145, 1), (.09, 3), (.06, 4)):
                p.disc(cx, .25, rr, c_)
        elif kind == 'wave':
            t = np.linspace(0, 1, 260)
            q_ = np.column_stack((x + .12 + (w - .24) * t, .25 + .085 * np.sin(t * 6.283 * 2)))
            p.stroke(q_, .115, 3)
            p.stroke(q_, .085, 1)
        else:
            p.stroke(spiral(cx, .25, .15, 1.8, 1.), .055, 3)
        x += w
    h, c = relief(p.get(), 171, wear=.5)
    put('panels', h, c)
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
    # portal field: mirrored scrolls climbing to a brow with two eyes
    w, h = size('portal')
    p = Paint(w, h, k)
    p.rect(0, 0, w, h, 2)
    for s in (-1, 1):
        fx = lambda x: w / 2 + s * x
        for j, (x, y, r, t) in enumerate(((1.55, .75, .42, 1.7), (1.62, 1.75, .36, 1.6), (1.62, 2.65, .34, 1.6), (1.66, 3.4, .28, 1.4), (.72, .62, .34, 1.6))):
            q = spiral(0, 0, r, t, .6 + j, 1 if j % 2 else -1)
            q = np.column_stack((fx(x) + s * q[:, 0], y + q[:, 1]))
            p.stroke(q, .16, 3, np.linspace(1, .45, len(q)))
            p.stroke(q, .115, 1, np.linspace(1, .45, len(q)))
            p.disc(fx(x), y, .07, 3)
        xs = np.linspace(0, 1, 160)
        brow = np.column_stack((fx(.05 + 1.95 * xs), .38 - .22 * np.sin(np.pi * xs) + .5 * xs ** 3))
        p.stroke(brow, .17, 3)
        p.stroke(brow, .12, 1)
        p.disc(fx(.55), .62, .13, 3)
        p.disc(fx(.55), .62, .09, 4)
        p.disc(fx(.55), .62, .045, 3)
        side = np.column_stack((fx(1.18 + .07 * np.sin(np.linspace(0, 12, 200))), np.linspace(1.1, 3.75, 200)))
        p.stroke(side, .11, 3)
        p.stroke(side, .07, 1)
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
    k = n / 2.
    grain = noise(n, 1.3, 401, 2, 400, aspect=(9, 1))
    fine = noise(n, .7, 402, 30, None, aspect=(6, 1))
    big = noise(n, 1.8, 403, 1, 12)
    y = np.arange(n)[:, None] / k
    H = grain * .0022 + fine * .0008
    base = np.array((118, 88, 58.))
    C = base * (1 + .13 * grain + .08 * fine + .06 * big)[..., None]
    for i, t in enumerate((1.0, .86, 1.1, .94)):
        a, b = int(i * .25 * k), int((i + 1) * .25 * k)
        C[a:b] *= t
        e = np.minimum(np.arange(b - a), np.arange(b - a)[::-1])[:, None] / k
        H[a:b] += step(0, .014, e) * .012 - .012
        C[a:b] *= (.45 + .55 * step(0, .012, e))[..., None]
    a, b = [int(v * k) for v in WOOD['beam']]
    C[a:b] *= .82
    a, b = [int(v * k) for v in WOOD['rope']]
    x = np.arange(n)[None] / k
    yy = (np.arange(b - a)[:, None] / k)
    tw = np.sin((x + yy * .9) * 2 * np.pi / .0625) * .5 + .5
    round_ = np.sqrt(sat(1 - ((yy - .05) / .05) ** 2))
    H[a:b] = tw * .006 + round_ * .02
    C[a:b] = np.array((164, 132, 86.)) * (.5 + .5 * tw[..., None] * round_[..., None] + .08 * fine[a:b][..., None])
    a, b = [int(v * k) for v in WOOD['end']]
    m = b - a
    yy, xx = np.mgrid[0:m, 0:n] / k
    r = np.hypot((xx % .25) - .125, yy - .14)
    rings = np.sin(r * 230 + 2 * big[a:b]) * .5 + .5
    H[a:b] = rings * .002 + step(.13, .11, r) * .01
    C[a:b] = np.array((150, 116, 76.)) * (.62 + .32 * rings + .08 * fine[a:b])[..., None] * step(.14, .115, r)[..., None].clip(.3, 1)
    a, b = [int(v * k) for v in WOOD['weave']]
    yy, xx = np.mgrid[0:b - a, 0:n] / k
    i, j = np.floor(yy / .025), np.floor(xx / .0625)
    over = ((i + j) % 2)
    s = np.sin((xx % .0625) / .0625 * np.pi) * np.sqrt(np.sin((yy % .025) / .025 * np.pi).clip(0))
    H[a:b] = (.4 + .6 * over) * s * .008
    C[a:b] = np.array((172, 142, 88.)) * ((.45 + .55 * over * s + .25 * s) * (1 + .1 * big[a:b]))[..., None]
    finish('wood', out, H, C, .12, 2., ao=.7)


def vine(out, n=1024):
    """Four hanging curtains side by side, each a quarter wide: long, short, full, thin. Cut-out alpha."""
    s = 2
    N = n * s
    col, mask, hgt = Image.new('RGB', (N, N), (54, 66, 28)), Image.new('L', (N, N), 0), Image.new('L', (N, N), 90)
    dc, dm, dh = ImageDraw.Draw(col), ImageDraw.Draw(mask), ImageDraw.Draw(hgt)
    r = np.random.default_rng(9)
    w = N / 4
    for c in range(4):
        x0 = c * w
        dens, reach = [(.9, .98), (1.0, .80), (1.2, .92), (.5, .98)][c]
        strands = []
        for i in range(int(13 * dens) + 4):
            x = x0 + w * r.uniform(.12, .88)
            L = N * reach * r.uniform(.12, 1) ** 1.25 * (1 - .45 * abs((x - x0) / w - .5) * 2)
            strands.append((x, L, r.uniform(0, 6)))
        leaves = []
        for x, L, ph in strands:
            ys = np.linspace(0, L, 60)
            xs = x + np.sin(ys / N * 9 + ph) * w * .035
            for a, b in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
                dc.line([*a, *b], fill=(74, 62, 36), width=5 * s)
                dm.line([*a, *b], fill=255, width=5 * s)
            for t in range(int(L / (15 * s))):
                y = r.uniform(0, L) ** 1.0
                k = np.interp(y, ys, xs)
                size = s * r.uniform(15, 27) * (1.15 - .45 * y / N)
                leaves.append((r.random(), k + r.normal(0, w * .03), y, size, r.uniform(.4, 2.74)))
        for i in range(int(150 * dens)):           # a full head where it spills over the stone
            leaves.append((r.random(), x0 + w * r.uniform(.07, .93), r.uniform(0, N * .13), s * r.uniform(15, 27), r.uniform(.3, 2.84)))
        for z, x, y, q, a in sorted(leaves):
            ux, uy = np.cos(a), np.sin(a)
            shape = [(0, 0), (.12, .46), (.55, .56), (1.05, .36), (1.7, 0), (1.05, -.36), (.55, -.56), (.12, -.46)]
            pts = [(x + q * (u * ux - v * uy), y + q * (u * uy + v * ux)) for u, v in shape]
            if min(p[0] for p in pts) < x0 + 6 or max(p[0] for p in pts) > x0 + w - 6:
                continue
            t = .42 + .75 * z
            if r.random() < .07:
                t *= 1.5
            hue = r.uniform(-1, 1)
            g = (int((56 + 18 * hue) * t), int((76 + 5 * hue) * t), int((27 - 6 * hue) * t))
            dc.polygon(pts, fill=g)
            dc.line([pts[0], pts[4]], fill=tuple(int(v * 1.25) for v in g), width=s)
            dm.polygon(pts, fill=255)
            dh.polygon(pts, fill=int(60 + 190 * z))
    col, mask, hgt = [i.resize((n, n), Image.LANCZOS) for i in (col, mask, hgt)]
    A = np.asarray(mask)
    rgb = np.asarray(col, 'f4')
    # bleed colour under the cut so mips do not fringe
    solid = A > 127
    idx = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = rgb[idx[0], idx[1]]
    finish('vine', out, nd.gaussian_filter(np.asarray(hgt, 'f4') / 255, 1) * .02, rgb, .12, 2., ao=.35)
    Image.fromarray(np.dstack((np.asarray(Image.open(out / 'vine.png').convert('RGB')), A))).save(out / 'vine.png')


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
    # scraped hides: pale at the middle, dark where the legs were
    v = sat((y - 2 / 3) * 3)
    blot = noise(n, 1.7, 505, 3, 40)
    hide = np.array((158, 122, 84.)) * (1 + .16 * blot)[..., None] * (.62 + .5 * np.sin(np.pi * v))[..., None]
    C = np.where((y >= 2 / 3)[..., None], hide, C)
    C = C * (1 + .10 * big + .05 * weave)[..., None]
    finish('cloth', out, fold * .006 + weave * .0005, C, .04, 1.5, ao=.4)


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


def soil(out, n=1024):
    """Dark leaf mould with moss and small stones, for beds and root rings."""
    big, mid, fine = noise(n, 1.8, 701, 1, 16), noise(n, 1.3, 702, 8, 160), noise(n, .7, 703, 60)
    ident, dist, U, V = blocks(n, 3., [.11, .14, .09, .12, .10, .13, .12, .10, .14, .15] * 2 + [.6], (.08, .2), 705, warp=.05)
    st = step(.01, .03, dist) * (noise(n, 1.5, 706, 6, 60) > 1.0)
    c = np.array((92, 74, 48.)) * (1 + .12 * big + .16 * mid + .12 * fine)[..., None]
    c = mix(c, np.array((86, 104, 40.)) * (1 + .15 * fine)[..., None], sat(big * .6 + mid * .4 + .15) * .8)
    c = mix(c, STONE * .7, st * .7)
    finish('soil', out, mid * .012 + fine * .004 + st * .02, c, .10, 3.)


ALL = dict(wall=wall, wallwet=lambda o: wall(o, True), flags=flags, roof=roof, trim=trim, carve=carve, wood=wood, vine=vine, cloth=cloth, glow=glow, soil=soil)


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
