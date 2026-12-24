"""Painted trims, carved panels and woven sheets of Tsonac, drawn as vectors and carved by distance."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from .carve import Carve
from .field import N, blur, cavity, ease, grain, mix, noise
from .stone import PALE, TAN, UMBER, _stone

RED = np.array([.185, .040, .025], 'f4')
JADE = np.array([.043, .108, .082], 'f4')
OCHRE = np.array([.30, .175, .058], 'f4')
SS = 2

# name: (top, height) in pixels of the 2048 sheet, 512 a metre. Every band runs 4 m along U and repeats.
BANDS = dict(wave=(0, 288), eye=(288, 336), glyph=(624, 208), fret=(832, 144), ripple=(976, 144), scales=(1120, 128),
             meander=(1248, 96), stripes=(1344, 80), red=(1424, 64), jade=(1488, 64), mould=(1552, 112), course=(1664, 384))


class Sheet:
    """Masks of one drawing: raised in red, raised in jade, raised in ochre, raised bare stone."""
    def __init__(self, w, h, wrap=True):
        self.w, self.h, self.wrap = w, h, wrap
        self.im = {k: Image.new('L', (w * SS, h * SS), 0) for k in ('red', 'jade', 'ochre', 'bare')}
        self.d = {k: ImageDraw.Draw(v) for k, v in self.im.items()}

    def _each(self):
        return (-self.w, 0, self.w) if self.wrap else (0,)

    def line(self, k, pts, width, v=255):
        for o in self._each():
            p = [((x + o) * SS, y * SS) for x, y in pts]
            self.d[k].line(p, fill=v, width=int(width * SS), joint='curve')
            r = width * SS / 2
            for x, y in p if len(p) < 400 else (p[0], p[-1]):
                self.d[k].ellipse((x - r, y - r, x + r, y + r), fill=v)

    def poly(self, k, pts, v=255):
        for o in self._each():
            self.d[k].polygon([((x + o) * SS, y * SS) for x, y in pts], fill=v)

    def oval(self, k, x, y, rx, ry, v=255):
        for o in self._each():
            self.d[k].ellipse(((x + o - rx) * SS, (y - ry) * SS, (x + o + rx) * SS, (y + ry) * SS), fill=v)

    def box(self, k, x0, y0, x1, y1, v=255):
        self.poly(k, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v)

    def erase(self, fn, *a):
        for k in self.im:
            fn(k, *a, 0)

    def masks(self):
        out = {k: np.asarray(v.resize((self.w, self.h), Image.BOX), 'f4') / 255 for k, v in self.im.items()}
        return out


def spiral(cx, cy, r, turns, a0=0., hand=1, n=60):
    t = np.linspace(0, 1, n)
    a = a0 + hand * 2 * np.pi * turns * t
    q = r * (1 - .86 * t)
    return list(zip(cx + q * np.cos(a), cy + q * np.sin(a)))


def _wave(s, y, h, pitch, w):
    """The river serpent: long red bodies that swell and taper head over tail, jade hooks and fins in every bend."""
    n = round(s.w / pitch)
    pitch = s.w / n
    t = np.linspace(0, 1, 70)
    for i in range(n):
        flip = 1 if i % 2 else -1
        x0 = i * pitch
        cx = x0 + pitch * (-.10 + 1.16 * t)
        cy = y + h / 2 + flip * h * .30 * np.cos(np.pi * (1.12 * t + .02))
        half = w * (.16 + .84 * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .8)
        dx, dy = np.gradient(cx), np.gradient(cy)
        L = np.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        def body(k, g):
            a = list(zip(cx + nx * (half + g), cy + ny * (half + g)))
            b = list(zip(cx - nx * (half + g), cy - ny * (half + g)))
            s.poly(k, a + b[::-1], 255 if g >= 0 or k == 'red' else 0)
        for k in s.im:
            a = list(zip(cx + nx * (half + 13), cy + ny * (half + 13))); b = list(zip(cx - nx * (half + 13), cy - ny * (half + 13)))
            s.poly(k, a + b[::-1], 0)
        body('red', 0)
        for k in s.im:
            s.line(k, list(zip(cx, cy))[14:-14], 5, 0)
        hx = x0 + pitch * (.30 if flip < 0 else .30)
        s.line('jade', spiral(x0 + pitch * .26, y + h / 2 - flip * h * -.19 * -1, h * .17, 1.25, np.pi * .5 * flip, flip), 17)
        s.line('jade', spiral(x0 + pitch * .80, y + h / 2 - flip * h * .24, h * .13, 1.1, np.pi * -.5 * flip, -flip), 14)
        for q in range(3):
            ax = x0 + pitch * (.44 + .085 * q)
            s.line('jade', [(ax, y + h / 2 + flip * h * -.40), (ax - 22, y + h / 2 + flip * h * -.24)], 12)
    return s


def _fret(s, y, h, step, low='red', high='jade', line=None):
    """A bare stone stair runs along the band, climbing and falling; one colour fills under it, the other lies above."""
    n = round(s.w / (step * 8))
    u = s.w / (n * 8)
    w = line or h * .17
    lv = [y + h * q for q in (.84, .60, .36, .15)]
    pts = []
    for i in range(n):
        x = i * 8 * u
        for k, l in enumerate((0, 1, 2, 3, 3, 2, 1, 0)):
            pts += [(x + k * u, lv[l]), (x + (k + 1) * u, lv[l])]
    s.poly(low, [(0, y + h), *pts, (s.w, y + h)])
    for a, b in zip(pts, pts[1:]):                     # square ended, as cut stone
        x0, x1 = min(a[0], b[0]) - w / 2, max(a[0], b[0]) + w / 2
        y0, y1 = min(a[1], b[1]) - w / 2, max(a[1], b[1]) + w / 2
        for q in s.im:
            s.box(q, x0, y0, x1, y1, 255 if q == 'bare' else 0)


def eye(s, cx, cy, w, h):
    """Scale and eye: overlapping lids over a slit pupil. The mark of the Stone-Sleepers."""
    a = np.linspace(np.pi, 0, 40)
    for j, (k, f) in enumerate((('red', 1), ('bare', .80), ('jade', .66), ('bare', .46), ('ochre', .34))):
        lid = [(cx + w * f * np.cos(t), cy - h * f * np.sin(t)) for t in a] + [(cx + w * f * np.cos(t), cy + h * .42 * f * np.sin(t)) for t in a[::-1]]
        for q in s.im:
            s.poly(q, lid, 0)
        s.poly(k, lid)
    s.erase(s.oval, cx, cy - h * .06, w * .045, h * .26)


def _glyph(s, x, y, u, kind, g):
    """One cartouche of about u by u: day signs invented for the town."""
    k, o = ('red', 'jade') if g.random() < .5 else ('jade', 'red')
    b = u * .08
    s.poly(k, [(x + b * 2, y + b), (x + u - 2 * b, y + b), (x + u - b, y + 2 * b), (x + u - b, y + u - 2 * b), (x + u - 2 * b, y + u - b), (x + 2 * b, y + u - b), (x + b, y + u - 2 * b), (x + b, y + 2 * b)])
    i = b * 2.1
    s.erase(s.poly, [(x + i + b, y + i), (x + u - i - b, y + i), (x + u - i, y + i + b), (x + u - i, y + u - i - b), (x + u - i - b, y + u - i), (x + i + b, y + u - i), (x + i, y + u - i - b), (x + i, y + i + b)])
    c, d, r = x + u / 2, y + u / 2, u * .24
    w = u * .085
    if kind == 0:
        s.line('bare', spiral(c, d, r, 1.6, 0, 1), w)
    elif kind == 1:                                   # drop and water line
        s.poly('bare', [(c, d - r * 1.1), (c + r * .7, d + r * .1), (c, d + r * .65), (c - r * .7, d + r * .1)])
        s.line(o, [(c - r, d + r), (c + r, d + r)], w)
    elif kind == 2:                                   # stepped hill
        for q in range(3):
            s.box('bare' if q % 2 else o, c - r + q * r * .33, d + r - (q + 1) * r * .62, c + r - q * r * .33, d + r - q * r * .62 - 2)
    elif kind == 3:                                   # eye
        s.oval('bare', c, d, r * 1.1, r * .72); s.erase(s.oval, c, d, r * .8, r * .46); s.oval(o, c, d, r * .34, r * .42)
    elif kind == 4:                                   # tree
        s.line('bare', [(c, d + r), (c, d - r * .2)], w)
        for q in (-1, 1):
            s.line('bare', [(c, d + r * .3), (c + q * r * .6, d - r * .1), (c + q * r * .9, d - r * .8)], w * .8)
            s.line('bare', [(c, d + r * .9), (c + q * r * .8, d + r * 1.0)], w * .7)
        s.line(o, [(c - r * .5, d - r * .95), (c + r * .5, d - r * .95)], w)
    elif kind == 5:                                   # claw
        for q in (-1, 0, 1):
            s.poly('bare', [(c + q * r * .75 - w * .7, d + r * .8), (c + q * r * .75 + w * .7, d + r * .8), (c + q * r * .5 + w * .2, d - r)])
        s.line(o, [(c - r, d + r), (c + r, d + r)], w)
    elif kind == 6:                                   # sun
        s.oval('bare', c, d, r * .6, r * .6); s.erase(s.oval, c, d, r * .32, r * .32)
        for t in np.arange(8) * np.pi / 4:
            s.line(o, [(c + r * .8 * np.cos(t), d + r * .8 * np.sin(t)), (c + r * 1.1 * np.cos(t), d + r * 1.1 * np.sin(t))], w * .7)
    else:                                             # three beads and a bar: a number
        for q in (-1, 0, 1):
            s.oval('bare', c + q * r * .75, d - r * .4, r * .27, r * .27)
        s.box(o, c - r, d + r * .25, c + r, d + r * .62)


def _finish(m, seed, ground, *, depth=.012, bevel=9, joint=None, base=None, metres=4.0, wear=1.0, plain=None, tess=False):
    """Carve the masks out of stone, lay pigment on them, then wear it from the arrises down."""
    H, W = m['red'].shape
    det, hd = (a[:H, :W] for a in grain('rock_08'))
    up = np.clip(sum(m.values()), 0, 1)
    dist = ndi.distance_transform_edt(np.pad(up, ((8, 8), (W // 2, W // 2)), mode='wrap') > .5)[8:-8, W // 2:-(W // 2) or None]
    lift = np.sqrt(np.clip(1 - (1 - np.clip(dist / bevel, 0, 1)) ** 2, 0, 1))
    h = depth * blur(lift.astype('f4'), .8) + .0016 * hd
    c = _stone(seed, np.ones((N, N), 'f4'), .25 * noise(seed + 1, 2, 20))[:H, :W] * np.clip(det, .45, 1.6)[..., None]
    age = (noise(seed + 2, 5, 220, 1.0) + .6 * noise(seed + 3, 2, 10))[:H, :W]
    rubbed = age * .62 + 1.0 * np.clip(cavity(h, 7), 0, 1) - .55
    keep = 1 - ease(rubbed * wear, .22, .62)
    pig = c.copy()
    pale = np.clip(det, .55, 1.35)[..., None] * (1 + .16 * age[..., None]).clip(.6, 1.4)
    if ground is not None:
        pig = mix(pig, ground * pale, .92 * (1 - up))
    for k, col in (('red', RED), ('jade', JADE), ('ochre', OCHRE)):
        pig = mix(pig, col * pale * 1.12, .95 * m[k])
    if tess:
        from .field import courses
        _, td, _, tn = courses(seed + 60, (34, 60), (44, 96), warp=1.6, round_=6)
        k = (1 - ease(td[:H, :W], .6, 3.4)) * (1 - m['bare']) * (1 if plain is None else 1 - plain)
        pig = mix(pig, UMBER, .62 * k)
        h = h - .0028 * k
    if plain is not None:
        keep = keep * (1 - plain)
    c = mix(c, pig, keep)
    shade = ease(-cavity(h, 10), .15, 1)
    c = mix(c, UMBER, .62 * shade)
    if joint is not None:
        c = mix(c, UMBER * .8, .8 * joint)
        h = h - .006 * joint
    return c.astype('f4'), h.astype('f4'), .13


def _joints(h, w, seed, pitch):
    """Fine upright joints between the stones a frieze is cut on."""
    g = np.random.default_rng(seed)
    x = np.arange(w)[None] + 1.8 * noise(seed, 4, 60)[:h, :w]
    n = round(w / pitch)
    at = (np.arange(n) + g.uniform(-.22, .22, n)) * w / n
    d = np.full((h, w), 99., 'f4')
    for a in at:
        q = np.abs((x - a + w / 2) % w - w / 2)
        d = np.minimum(d, q)
    return 1 - ease(d, 1, 4.5)


def draw_trim(seed=301):
    """The masks of every band, and which rows are plain stone."""
    s = Sheet(N, N)
    plain = np.zeros((N, N), 'f4')
    g = np.random.default_rng(seed)

    def band(k):
        return BANDS[k]
    y, h = band('wave'); b = 22
    s.box('bare', 0, y, N, y + b - 6); s.box('bare', 0, y + h - b + 6, N, y + h)
    _wave(s, y + b, h - 2 * b, 341, 40)
    y, h = band('eye')
    s.box('bare', 0, y, N, y + 26); s.box('bare', 0, y + h - 26, N, y + h)
    _fret(s, y + 34, h - 68, 44)
    for cx in (N * .25, N * .75):
        s.erase(s.box, cx - 372, y + 30, cx + 372, y + h - 30)
        t = np.linspace(np.pi, 0, 50)
        by = y + h - 62
        for q in (-1, 1):                              # jade eyes to either side
            for k, f in (('bare', 1), ('jade', .86), ('bare', .46), ('jade', .34)):
                lid = [(cx + q * 196 + 128 * f * np.cos(a), by - 92 * f * np.sin(a)) for a in t] + [(cx + q * 196 + 128 * f * np.cos(a), by + 30 * f * np.sin(a)) for a in t[::-1]]
                for m_ in s.im:
                    s.poly(m_, lid, 0)
                s.poly(k, lid)
            s.erase(s.oval, cx + q * 196, by - 30, 9, 26)
        for q in (-1, 1):                              # the great lids
            arc = [(cx + q * 186 + 178 * np.cos(a), by + 22 - 178 * np.sin(a)) for a in t]
            for m_ in ('bare', 'jade'):
                s.line(m_, arc, 54, 0)
            s.line('red', arc, 50)
        top = [(cx + 104 * np.cos(a), by - 74 - 122 * np.sin(a)) for a in t]
        s.line('red', top, 34)
        for k, w, hh in (('bare', 74, 68), ('ochre', 58, 52)):
            for m_ in s.im:
                s.oval(m_, cx, by - 104, w, hh, 0)
            s.oval(k, cx, by - 104, w, hh)
        s.erase(s.oval, cx, by - 104, 9, 46)
    y, h = band('glyph')
    s.box('bare', 0, y, N, y + 12); s.box('bare', 0, y + h - 12, N, y + h)
    u = h - 32
    n = N // u
    order = np.concatenate([g.permutation(8), g.permutation(8)])
    for i in range(n):
        _glyph(s, (i + .5) * N / n - u / 2, y + 16, u, int(order[i]), g)
    y, h = band('fret')
    s.box('bare', 0, y, N, y + 8); s.box('bare', 0, y + h - 8, N, y + h)
    _fret(s, y + 12, h - 24, 24, 'jade', 'jade')
    y, h = band('ripple')
    x = np.linspace(0, N, 900)
    for j, k in enumerate(('red', 'bare', 'jade')):
        s.line(k, list(zip(x, y + h * (.24 + .26 * j) + 13 * np.sin(2 * np.pi * x / 128))), 22)
    y, h = band('scales')
    above = {q: s.im[q].crop((0, 0, N * SS, y * SS)) for q in s.im}
    r = 32
    for row in range(5, -1, -1):
        for i in range(-1, N // (2 * r) + 1):
            cx, cy = (i + .5 * (row % 2)) * 2 * r + r, y + (row - .3) * r * .82
            for q in s.im:
                s.d[q].rectangle((0, 0, 0, 0))
            s.erase(s.oval, cx, cy, r * .98, r * 1.02)
            s.oval('jade' if (row + i) % 3 else 'red', cx, cy, r * .88, r * .92)
    for q in s.im:                                     # keep the scales inside their band
        s.im[q].paste(above[q], (0, 0))
    y, h = band('meander')
    s.erase(s.box, 0, y, N, y + h)
    n = 32
    p = N / n
    pts = []
    for i in range(n + 1):
        lo, hi = y + h * .22, y + h * .78
        a, b2 = (lo, hi) if i % 2 else (hi, lo)
        pts += [(i * p, a), (i * p, b2)]
    s.line('red', pts, 15)
    for i in range(n):
        s.line('jade', [((i + .5) * p, y + h * (.40 if i % 2 else .20)), ((i + .5) * p, y + h * (.80 if i % 2 else .60))], 12)
    y, h = band('stripes')
    s.box('red', 0, y + 6, N, y + h * .46); s.box('jade', 0, y + h * .56, N, y + h - 6)
    y, h = band('red'); s.box('red', 0, y + 2, N, y + h - 2)
    y, h = band('jade'); s.box('jade', 0, y + 2, N, y + h - 2)
    y, h = band('mould'); s.box('bare', 0, y + 5, N, y + h - 5); plain[y:y + h] = 1
    y, h = band('course'); s.box('bare', 0, y + 6, N, y + h - 6); plain[y:y + h] = 1
    return s.masks(), plain


def trim(seed=301):
    m, plain = draw_trim(seed)
    J = np.zeros((N, N), 'f4')
    for i, (k, (y, h)) in enumerate(BANDS.items()):
        J[y:y + h] = _joints(h, N, seed + 40 + i, 330 if k not in ('scales', 'meander', 'ripple') else 250)
        lim = np.zeros((h, 1), 'f4'); lim[2:-2] = 1
        for q in m:
            m[q][y:y + h] *= lim
    c, hh, sh = _finish(m, seed, JADE * .72, joint=J, plain=plain, tess=True)
    y, h = BANDS['red']; r = slice(y, y + h)
    return c, hh, sh, 4.0


def _panel(c, kind):
    """One upright carved panel, 1 wide and 2 tall. Every figure is made for this town: the keeper of the bowl, the sleeping tree,
    the river serpent and the masons' maze."""
    e = .035
    for q in ((0, 0, 1, e), (0, 2 - e, 1, 2), (0, 0, e, 2), (1 - e, 0, 1, 2)):
        c.shape([(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])], lift=.024, round=.022, z=0, cut=0)

    def bar(x0, y0, x1, y1, paint=None, **k):
        c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], paint=paint, **{'lift': .012, 'round': .012, **k})

    def glyphs(y, paint=('red', 'jade', 'red')):       # three squared signs under a figure: water, step, seed
        for i in range(3):
            x = .12 + .265 * i
            bar(x, y, x + .23, y + .20, paint[i], lift=.014)
            m, n = x + .115, y + .10
            if i == 0:
                for d in (-.05, 0, .05):
                    c.groove([(x + .03, n + d + .012), (x + .085, n + d - .014), (x + .145, n + d + .014), (x + .20, n + d - .012)], .014)
            elif i == 1:
                c.groove([(x + .03, y + .165), (x + .03, y + .115), (x + .075, y + .115), (x + .075, y + .07), (x + .12, y + .07), (x + .12, y + .035), (x + .20, y + .035)], .016, smooth=False)
                c.dot(x + .165, y + .13, .03, z=.012, lift=.012)
            else:
                c.dot(m, n, .062, z=.010, lift=.012)
                c.groove([(m, n - .05), (m, n + .05)], .014, smooth=False)
    L = c.limb
    if kind == 'keeper':                               # an elder kneeling, a bowl of sap held up in both hands
        for i in range(4):
            c.dot(.20 + .12 * i, .135, .036, paint='red', lift=.018)
        bar(.62, .10, .86, .17, 'red')
        for i in range(9):                             # the crest, swept back
            t = np.radians(97 + 14.5 * i)
            r = .33 - .013 * abs(i - 3)
            x0, y0 = .455 + .05 * np.cos(t), .475 - .05 * np.sin(t)
            L([(x0, y0, .014), (x0 + .55 * r * np.cos(t - .16), y0 - .55 * r * np.sin(t - .16), .025), (x0 + r * np.cos(t + .10), y0 - r * np.sin(t + .10), .007)],
              paint=('red', 'jade', 'ochre')[i % 3], lift=.013)
        L([(.27, 1.27, .085), (.165, 1.23, .066), (.115, 1.07, .048), (.135, .92, .034), (.205, .845, .024), (.245, .90, .014)], skin=1)      # tail
        L([(.46, .80, .05), (.63, .985, .043), (.735, .93, .034)], lift=.014, z=.002)       # the far arm
        L([(.46, .50, .070), (.405, .64, .072), (.385, .76, .10)], skin=1)                  # neck
        L([(.385, .77, .115), (.35, .92, .130), (.355, 1.08, .112), (.38, 1.22, .125)], lift=.028)       # back and belly
        L([(.30, 1.505, .052), (.56, 1.50, .056), (.76, 1.445, .062)], z=.003, skin=1)      # the shin under it
        L([(.36, 1.515, .046), (.22, 1.475, .042), (.155, 1.40, .026)])                     # the foot
        for d in (0, .028):
            L([(.20, 1.46 + d, .014), (.125, 1.375 + d, .012)], z=.012, lift=.012)
        L([(.34, 1.26, .140), (.55, 1.275, .118), (.765, 1.385, .080)], lift=.032, skin=1)  # the thigh
        c.shape([(.235, 1.135), (.49, 1.135), (.52, 1.19), (.60, 1.42), (.41, 1.445), (.235, 1.22)], lift=.010, round=.018, z=.027, paint='red')      # its cloth
        for d in (.03, .055):
            c.groove([(.235, 1.135 + d), (.36, 1.15 + d), (.50, 1.135 + d)], .009)
        c.groove([(.42, 1.40), (.51, 1.40), (.595, 1.385)], .010); c.groove([(.41, 1.425), (.51, 1.424), (.60, 1.405)], .008)
        L([(.52, .525, .052), (.64, .592, .030), (.752, .642, .019)], z=.004, lift=.018)    # the jaw
        L([(.475, .470, .088), (.555, .485, .078), (.665, .548, .050), (.770, .598, .040), (.805, .612, .030)], z=.008, lift=.026)         # skull and snout
        c.groove([(.53, .555), (.64, .590), (.70, .612), (.80, .640)], .011, .010)
        L([(.485, .408, .018), (.565, .418, .021), (.635, .468, .012)], z=.026, lift=.012)  # brow
        c.dot(.567, .468, .026, z=.022, lift=.014, paint='ochre'); c.dot(.567, .468, .010, z=.020, lift=.004)
        c.dot(.782, .588, .009, z=.018, lift=.002)
        for i in range(3):
            L([(.50 - .02 * i, .548 + .02 * i, .016), (.44 - .03 * i, .60 + .03 * i, .006)], z=.022, lift=.012)       # cheek spines
        for i in range(3):                             # a collar of three strands
            d = .035 * i
            L([(.30 - .1 * d, .70 + d, .013), (.385, .755 + 1.2 * d, .015), (.475, .70 + d, .013)], z=.026, lift=.010, paint=('jade', 'ochre', 'red')[i])
        L([(.375, .84, .078), (.425, .97, .060), (.485, 1.045, .054), (.62, .99, .043), (.715, .945, .034)], z=.018, lift=.026, skin=1)     # the near arm
        for d in (0, .022):
            L([(.605 + d, .962, .008), (.622 + d, 1.018, .008)], z=.036, lift=.008, paint='jade')                     # bracelets
        c.shape([(.665, .845), (.905, .845), (.885, .905), (.835, .955), (.735, .955), (.685, .905)], lift=.020, round=.03, z=.014, paint='jade')    # the bowl
        bar(.65, .822, .92, .856, 'ochre', z=.022, lift=.012)
        c.groove([(.70, .895), (.74, .915), (.785, .895), (.83, .915), (.87, .895)], .009)
        for i in range(3):
            L([(.70 + .026 * i, .965 + .006 * i, .013), (.735 + .030 * i, .925 + .004 * i, .011)], z=.030, lift=.010)     # fingers
        L([(.785, .80, .024), (.785, .755, .017), (.785, .715, .005)], lift=.016, paint='ochre')                        # a drop of sap
        bar(.09, 1.585, .91, 1.635, 'jade')
        glyphs(1.70)
    elif kind == 'tree':                               # the tree of the town's oath, asleep, roots deeper than crown
        bar(.12, .10, .88, .15, 'red')
        for q in (-1, 1):
            X = lambda u: .5 + q * u
            for u, v, a, b, w in ((.36, 1.72, .15, 1.50, .034), (.23, 1.82, .10, 1.55, .040), (.09, 1.86, .05, 1.60, .042), (.40, 1.52, .20, 1.40, .030)):
                L([(X(.03), 1.32, w * 1.35), (X(a), b, w), (X(u), v, w * .42)], skin=0, lift=.022)
            for u, v, a, b, w in ((.34, .66, .24, .98, .040), (.24, .44, .13, .86, .042), (.37, .92, .25, 1.06, .034)):
                L([(X(.02), 1.18, w * 1.4), (X(a), b, w), (X(u), v, w * .55)], lift=.022)
                t = np.linspace(0, 1, 26)
                th = np.pi / 2 + 2 * np.pi * 1.15 * t
                r = .100 * (1 - .82 * t)
                L([(X(u + (r[i] * np.cos(th[i]))), v - .075 + r[i] * np.sin(th[i]), .021 - .008 * t[i]) for i in range(0, 26, 2)], paint='jade', lift=.017, z=.010)
        L([(.5, 1.40, .115), (.49, 1.25, .082), (.505, 1.08, .078), (.5, .84, .052), (.5, .60, .030)], lift=.034)
        for d in (-.045, -.015, .02, .05):
            c.groove([(.5 + d * 1.4, 1.40), (.495 + d, 1.22), (.505 + d * .9, 1.02), (.5 + d * .5, .80)], .009, .006)
        t = np.linspace(0, 1, 14)
        th, r = np.pi / 2 + 2 * np.pi * 1.35 * t, .135 * (1 - .84 * t)
        L([(.5 + r[i] * np.cos(th[i]), .43 + r[i] * np.sin(th[i]), .027 - .010 * t[i]) for i in range(14)], paint='jade', lift=.020, z=.012)
        c.shape([(.5, 1.45), (.575, 1.555), (.5, 1.665), (.425, 1.555)], paint='ochre', lift=.020, round=.05, z=.020)
        c.shape([(.5, 1.49), (.545, 1.555), (.5, 1.625), (.455, 1.555)], lift=.012, round=.02, z=.026, paint='ochre')
    elif kind == 'serpent':                            # the river serpent climbing out of its own fret
        B = [(.14, 1.84), (.14, 1.60), (.36, 1.60), (.36, 1.73), (.61, 1.73), (.61, 1.86), (.87, 1.86), (.87, 1.56), (.70, 1.43), (.36, 1.38), (.18, 1.24), (.31, 1.08), (.66, 1.03), (.83, .89), (.69, .75), (.38, .69), (.22, .56), (.33, .43), (.52, .40)]
        W = np.interp(np.arange(len(B)), (0, 6, 9, 14, 18), (.030, .046, .060, .066, .070))
        q = np.array([(*p, w) for p, w in zip(B, W)])
        for i in range(8, 17):                         # the crest down its back, one leaf a stride
            for k in (0, .5):
                a = q[i] * (1 - k) + q[i + 1] * k
                d = (q[i + 1] - q[i])[:2]; d = d / np.hypot(*d)
                n = np.array([-d[1], d[0]]) * (-1 if 9 <= i <= 10 or i >= 14 else 1)     # always on the outer side of the bend
                o = a[:2] + n * a[2] * .8
                L([(*o, .030), (*(o + n * .070 - d * .04), .010)], lift=.014, z=.002, paint=('red', 'jade')[int(k * 2)])
        L([tuple(p) for p in q[7:]], lift=.032, skin=1)
        for a, b_ in zip(q[:7], q[1:8]):               # squared coils below, cut as fret
            r = (a[2] + b_[2]) / 2
            x0, x1, y0, y1 = min(a[0], b_[0]) - r, max(a[0], b_[0]) + r, min(a[1], b_[1]) - r, max(a[1], b_[1]) + r
            bar(x0, y0, x1, y1, lift=.022, round=.026, cut=0)
        for a, b_ in zip(q[:7], q[1:8]):
            c.groove([tuple(a[:2]), tuple(b_[:2])], .016, .008, smooth=False)
        L([(.585, .505, .060), (.71, .490, .040), (.865, .500, .022)], z=.006, lift=.020)     # jaw
        L([(.555, .385, .085), (.65, .355, .076), (.78, .360, .050), (.880, .385, .036), (.905, .415, .020)], z=.012, lift=.028)       # head
        for i in range(5):
            x = .70 + .040 * i
            c.shape([(x, .415 - .002 * i), (x + .026, .415 - .002 * i), (x + .013, .452)], lift=.010, round=.01, z=.018)                # teeth
        L([(.56, .300, .018), (.64, .285, .022), (.72, .315, .012)], z=.032, lift=.012, paint='red')
        c.dot(.640, .345, .029, z=.026, lift=.016, paint='ochre'); c.dot(.640, .345, .010, z=.026, lift=.004)
        for i in range(6):
            t = np.radians(52 + 19 * i)
            L([(.53 + .05 * np.cos(t), .375 - .05 * np.sin(t), .024), (.53 + .15 * np.cos(t - .1), .375 - .15 * np.sin(t - .1), .024), (.53 + .235 * np.cos(t + .12), .375 - .235 * np.sin(t + .12), .007)],
              z=.010, lift=.014, paint=('jade', 'red', 'ochre')[i % 3])
        L([(.88, .47, .013), (.80, .60, .012), (.86, .68, .011), (.90, .62, .006)], paint='red', lift=.010)     # tongue
        for x, y, k in ((.80, 1.24, 'jade'), (.16, .90, 'red'), (.52, .88, 'jade'), (.84, .66, 'red')):
            c.dot(x, y, .040, paint=k, lift=.014); c.dot(x, y, .016, z=.016, lift=.006)
        bar(.09, .09, .91, .13, 'red')
    elif kind == 'maze':                               # the square path of the masons, a jade eye where it ends
        P = [(.17, 1.84), (.17, .18), (.83, .18), (.83, 1.60), (.32, 1.60), (.32, .42), (.68, .42), (.68, 1.36), (.46, 1.36), (.46, .66), (.56, .66), (.56, 1.04)]
        r = .050
        for a, b_ in zip(P, P[1:]):
            bar(min(a[0], b_[0]) - r, min(a[1], b_[1]) - r, max(a[0], b_[0]) + r, max(a[1], b_[1]) + r, lift=.026, round=.028, cut=0)
        for a, b_ in zip(P, P[1:]):
            c.groove([a, b_], .014, .008, smooth=False)
        c.dot(.56, 1.15, .056, paint='jade', lift=.024, z=.004); c.dot(.56, 1.15, .024, z=.024, lift=.008, paint='ochre')
        bar(.30, 1.76, .89, 1.88, 'red')
        for i in range(5):
            c.dot(.37 + .11 * i, 1.82, .026, z=.012, lift=.010)
    c.scales()
    return c


PANELS = dict(keeper=(0, 0, 512, 1024), tree=(512, 0, 512, 1024), serpent=(1024, 0, 512, 1024), maze=(1536, 0, 512, 1024))


@lru_cache(1)
def draw_relief():
    """Height in metres, what is raised, and each pigment, for the four panels side by side."""
    h, up, paint = np.zeros((1024, N), 'f4'), np.zeros((1024, N), 'f4'), {k: np.zeros((1024, N), 'f4') for k in ('red', 'jade', 'ochre')}
    for k, (x, y, w, t) in PANELS.items():
        c = _panel(Carve(w, t), k)
        s = np.s_[y:y + t, x:x + w]
        h[s], up[s] = c.h, c.parts
        for n, m in c.paint.items():
            paint[n][s] = m
    return h, np.clip(up, 0, 1), paint


def relief(seed=331):
    """Four pier panels 1.0 m wide by 2.0 m tall at 512 a metre, one row of a 2048 by 1024 sheet. Pale stone figures stand on a ground
    once painted red; paint is left where no hand or cloth has rubbed it."""
    h, up, paint = draw_relief()
    det, hd = (a[:1024] for a in grain('rock_08'))
    age = (noise(seed + 2, 5, 220, 1.0) + .6 * noise(seed + 3, 2, 10))[:1024]
    c = _stone(seed, np.ones((N, N), 'f4'), .25 * noise(seed + 1, 2, 20))[:1024] * np.clip(det, .5, 1.5)[..., None] * 1.12
    grit = np.clip(det, .55, 1.35)[..., None]
    high = np.clip(cavity(h, 9), -1.5, 1.5)
    keep = 1 - ease(age * .40 + .35 * noise(seed + 9, 40, 500, .6)[:1024] + 1.1 * np.clip(high, 0, 1) - .35, .25, .75)
    worn = .7 * age + .8 * (det - 1) + .5 * noise(seed + 9, 40, 500, .6)[:1024]
    c = mix(c, UMBER * 1.25 * grit, .55 * (1 - up))
    c = mix(c, (.65 * RED + .35 * UMBER) * .62 * grit, .85 * (1 - up) * (1 - ease(worn, -.35, .95)))      # the ground
    for k, col in (('red', RED), ('jade', JADE), ('ochre', OCHRE)):
        c = mix(c, col * grit * 1.15, .9 * np.clip(paint[k], 0, 1) * keep)
    c = mix(c, UMBER * .75, .80 * ease(-high, .10, .95))                          # dirt and shade in every cut
    c = mix(c, UMBER, .45 * ease(-cavity(h, 30), .15, 1.1))
    c = c * (1 + .30 * ease(high, .2, 1.1))[..., None]                            # rubbed edges
    return c.astype('f4'), (h + .0016 * hd).astype('f4'), .15, 4.0


def mat(seed=351):
    """Reed mat in a two by two twill, 2 m across, with a red and a jade stripe."""
    n = 1024
    k = 48                                             # reeds across
    y, x = np.mgrid[0:n, 0:n].astype('f4')
    u, v = x * k / n + .06 * noise(seed, 3, 20)[:n, :n] * 0, y * k / n
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - i, v - j
    over = ((i + j) % 4) < 2                           # weft on top
    along, across = np.where(over, fu, fv), np.where(over, fv, fu)
    run = np.where(over, (i + j) % 4 + fu, 3 - ((i + j) % 4) + fv * 1.0)
    crown = np.sin(np.pi * np.clip(across, 0, 1)) ** .6 * (.55 + .45 * np.sin(np.pi * np.clip(((run % 2)) / 2, 0, 1)))
    g = np.random.default_rng(seed)
    tone = np.where(over, g.normal(0, .16, k)[j % k], g.normal(0, .16, k)[i % k])
    fib = noise(seed + 2, 8, 500, .5, shape=(n, n)) * .10
    c = np.array([.33, .215, .095], 'f4') * (1 + tone + fib)[..., None].clip(.3, 2) * (.42 + .68 * crown)[..., None]
    for a, col in ((6, RED), (7, RED), (9, JADE), (38, JADE), (40, RED), (41, RED)):
        c = np.where(((j == a) & over)[..., None], col * 1.5 * (1 + tone)[..., None] * (.4 + .7 * crown)[..., None], c)
    return c.astype('f4'), (.004 * crown).astype('f4'), .08, 2.0


def screen(seed=371):
    """Open reed screen, 1 m by 2 m, light passing between the reeds. Alpha tested."""
    W, H = 512, 1024
    y, x = np.mgrid[0:H, 0:W].astype('f4')
    g = np.random.default_rng(seed)
    nr = 40
    wob = 1.5 * noise(seed, 1, 6, 1.6, shape=(H, W))
    v = (y + wob) * nr / H * 1.0
    j = np.floor(v).astype(int) % nr
    fv = v - np.floor(v)
    r = np.clip(1 - np.abs(fv - .5) / .36, 0, 1)
    c = np.array([.36, .235, .105], 'f4') * (1 + g.normal(0, .2, nr)[j] + .12 * noise(seed + 1, 4, 200, .7, .2, shape=(H, W)))[..., None].clip(.3, 2) * (.35 + .8 * r ** .6)[..., None]
    a = (r > .04).astype('f4')
    h = .006 * np.sqrt(r)
    for q in range(6):                                 # upright ties
        d = np.abs(x - (q + .5) * W / 6 - 2 * noise(seed + 5 + q, 1, 8, 1.4, shape=(H, W)))
        t = np.clip(1 - d / 7, 0, 1)
        k = t > 0
        c[k] = (np.array([.17, .10, .05], 'f4') * (.5 + .7 * t[k])[:, None] * (1 + .3 * np.sin(y[k] * .5))[:, None])
        a[k] = 1
        h[k] = .009 * np.sqrt(t[k])
    edge = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y))
    k = edge < 22
    c[k] = np.array([.13, .080, .045], 'f4') * (.6 + .5 * np.sin(np.pi * edge[k] / 22))[:, None] * (1 + .25 * noise(seed + 9, 6, 200, .7, shape=(H, W))[k])[:, None]
    a[k] = 1
    h[k] = .016 * np.sin(np.pi * np.clip(edge[k] / 22, 0, 1))
    return c.astype('f4'), h.astype('f4'), .1, 1.0, a


def tree(seed=411):
    """The Hist in dark cord on open reed cloth, 2.4 by 1.95 m. Grown by code: a trunk that divides, roots that answer it."""
    n = 1024
    c, h, k, _, a = screen(seed)
    fy, fx = np.mgrid[0:n, 0:n]
    c = c[(fy * 2) % 1024 * 900 // 1024 + 60, (fx * 2) % 512 * 460 // 512 + 26] * np.array([1.35, 1.35, 1.3], 'f4')
    a = a[(fy * 2) % 1024 * 900 // 1024 + 60, (fx * 2) % 512 * 460 // 512 + 26]
    im = Image.new('L', (n * 2, n * 2))
    d = ImageDraw.Draw(im)
    g = np.random.default_rng(seed)

    def limb(x, y, q, L, w, depth, down):
        for i in range(7):
            q += .055 * g.normal() + (.05 if down else -.03) * np.sin(q)
            u, v = x + L / 7 * np.sin(q), y - L / 7 * np.cos(q)
            r = w * (1 - .35 * i / 7) / 2
            d.line([(x, y), (u, v)], fill=255, width=max(4, int(2 * r)))
            d.ellipse([u - r, v - r, u + r, v + r], fill=255)
            x, y = u, v
        if depth:
            for s in (-1, 1) if depth > 1 or g.random() < .8 else (0,):
                limb(x, y, q + s * g.uniform(.30, .52), L * g.uniform(.66, .80), w * .60, depth - 1, down)
    X = n
    limb(X, 1290, 0, 330, 120, 6, 0)
    for s in (-1.15, -.55, .5, 1.1):
        limb(X + 28 * s, 1270, np.pi - s * .62, 210, 58, 3, 1)
    m = np.asarray(im.resize((n, n), Image.LANCZOS), 'f4') / 255
    c = mix(c, np.array([.045, .032, .022], 'f4'), ease(m, .3, .6))
    a = np.maximum(a, (m > .45).astype('f4'))
    edge = np.minimum(np.minimum(fx, n - 1 - fx), np.minimum(fy, n - 1 - fy))
    c[edge < 14] = (.10, .065, .035)
    a[edge < 14] = 1
    return c.astype('f4'), (h[(fy * 2) % 1024, (fx * 2) % 512] + .006 * m).astype('f4'), .08, 2.4, a


# Small stuff shares one sheet: four 1024 quarters, each 1 m across. (u, v) origins in quarters, v down.
QUARTERS = dict(bronze=(0, 0), iron=(1, 0), clay=(0, 1), rope=(1, 1))


def bits(seed=391):
    n = N // 2
    c = np.zeros((N, N, 3), 'f4'); h = np.zeros((N, N), 'f4'); s = np.zeros((N, N), 'f4')
    sh = (n, n)
    a, b = noise(seed, 3, 60, 1.2, shape=sh), noise(seed + 1, 30, 400, .7, shape=sh)
    q = (slice(0, n), slice(0, n))
    c[q] = mix(np.array([.21, .120, .042], 'f4') * (1 + .14 * b)[..., None], np.array([.030, .105, .078], 'f4'), .8 * ease(a, .5, 1.6)); h[q] = .0008 * b + .0008 * a; s[q] = .62 - .4 * ease(a, .5, 1.6)
    q = (slice(0, n), slice(n, N))
    c[q] = mix(np.array([.040, .037, .035], 'f4') * (1 + .2 * b)[..., None], np.array([.115, .043, .018], 'f4'), .7 * ease(a, .7, 1.8)); h[q] = .0014 * b + .001 * a; s[q] = .45 - .3 * ease(a, .7, 1.8)
    q = (slice(n, N), slice(0, n))
    y = np.mgrid[0:n, 0:n][0].astype('f4')
    c[q] = np.array([.225, .098, .050], 'f4') * (1 + .13 * a + .10 * b + .05 * np.sin(y * 2 * np.pi * 40 / n))[..., None]; h[q] = .0010 * b + .0007 * np.sin(y * 2 * np.pi * 40 / n); s[q] = .16
    q = (slice(n, N), slice(n, N))
    yy, xx = np.mgrid[0:n, 0:n].astype('f4')
    st = np.abs(np.sin(np.pi * ((xx + yy) * 32 / n))) ** .7
    c[q] = np.array([.22, .150, .080], 'f4') * (.35 + .75 * st + .14 * b)[..., None]; h[q] = .005 * st; s[q] = .05
    return c, h, s, 2.0


def reed():
    """One sheet of 2048: the four carved pier panels above, and below them all that is woven: the corded tree, the open screen, the mat."""
    a, b, c = tree(), screen(), mat()
    join = lambda i: np.concatenate([a[i], b[i], c[i][:, :512]], 1)
    p = relief()
    on = np.ones((1024, 2048), 'f4')
    shine = np.concatenate([on * p[2], on * .09])
    return np.concatenate([p[0], join(0)]), np.concatenate([p[1], join(1)]), shine, 4.0, np.concatenate([on, np.concatenate([a[4], b[4], on[:, :512]], 1)])


SHEETS = dict(trim=trim, reed=reed, bits=bits)
