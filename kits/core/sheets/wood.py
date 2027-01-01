"""Timber for every city: one sheet, one draw, for boards, hewn beams and cut ends.

    from sheets import wood
    colour, height, shine, metres = wood.timber(wood.Wood(base=(104, 76, 52), grey=.6, tool='adze'))
    v0, v1 = wood.rows()['beam0']          # share of the sheet from its TOP; 1-v for a mesh whose v runs up

The grain is Gideon's (kits/materials/heartwood.py): growth rings met at a slant, fibres that bend round knots, open
pores in the pale early wood, checks that start and stop. There it fills one 0.91 m tile a material at 2048 or 4096.
Here each board is cut from its own place in the log and all of them share a 2 m sheet of 1024, 512 pixels a metre.

GRAIN ALWAYS RUNS ALONG U. Lay U along the member: along a post, not round it; along a board, not across it. A cut end
takes the 'end' row, one square a beam. A round post takes a 'beam' row, U up the post.
"""
from dataclasses import dataclass, replace
import numpy as np
from . import field
from PIL import Image
from scipy import ndimage as ndi

TAU = 2 * np.pi
# name: metres of the sheet, top to bottom. Ends are squares, eight to the 2 m width.
ROWS = dict(board0=.25, board1=.25, board2=.25, board3=.25, beam0=.30, beam1=.30, edge=.15, end=.25)
METRES = 2.


@dataclass(frozen=True)
class Wood:
    base: tuple = (96, 68, 46)          # fresh colour, sRGB 0 to 255
    grey: float = .15                   # silvered by sun and rain, 0 to 1
    smoke: float = 0.                   # blackened by smoke, tar or oil, 0 to 1
    wear: float = .4                    # rubbed pale on the raised fibre, 0 to 1
    checks: float = .6                  # drying cracks, 0 to 1
    knots: float = 5.                   # knots a square metre
    rings: float = 137.                 # growth rings a metre: fewer is a coarser, faster grown wood
    tool: str = 'sawn'                  # how the BEAMS were faced: sawn, adze, hewn (long shallow axe cuts that overlap, with a stop cut here and there: for squared posts) or planed
    joints: bool = True                 # boards are butted and pegged once in 2 m
    moss: float = 0.                    # green in the joints and hollows, 0 to 1
    depth: float = 1.                   # contrast and relief beside Skyrim's own: see field.develop
    seed: int = 1


def soft(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def rows(metres=METRES, table=ROWS):
    y, out = 0., {}
    for k, h in table.items():
        out[k] = (y / metres, (y + h) / metres)
        y += h
    assert abs(y - metres) < 1e-6, y
    return out


class Field:
    """Wrapped noise over a square of `metres`; x counts across the grain and y along it, in cells a metre."""
    def __init__(self, seed, n, metres):
        self.r, self.n, self.m = np.random.default_rng(seed), n, metres
        self.across = ((np.arange(n, dtype='f4') + .5) / n * metres)[:, None]
        self.along = ((np.arange(n, dtype='f4') + .5) / n * metres)[None]

    def __call__(self, x, y=None, at=None):
        w, h = [max(1, min(self.n, round(v * self.m))) for v in (x, y or x)]
        a = self.r.standard_normal((w, h), dtype='f4')
        if at is not None:
            return ndi.map_coordinates(a, (at / self.m * w, np.broadcast_to(self.along, at.shape) / self.m * h), order=1, mode='grid-wrap')
        im = Image.fromarray(np.pad(a, 2, 'wrap'))
        return np.asarray(im.resize((self.n, self.n), Image.BICUBIC, box=(2, 2, h + 2, w + 2)))


def log(look, n=1024, metres=METRES):
    """Side grain of one great log. Returns colour (sRGB 0 to 255), height in millimetres and shine 0 to 1."""
    f = Field(look.seed * 7919 + 3, n, metres)
    r = f.r
    x = f.across + .0037 * f(6.6, 3.3) + .0017 * f(15, 3.3) + .00035 * f(43, 6.6)
    knot, eye, core = (np.zeros((n, n), 'f4') for _ in range(3))
    bark = .088 * f(30, 25) + .032 * f(79, 46)
    pith = .22 * f(52, 42) + .083 * f(210, 130)
    for _ in range(r.poisson(look.knots * metres ** 2)):
        cx, cy, q = r.random() * metres, r.random() * metres, r.uniform(.008, .020)
        dx = (f.across - cx + metres / 2) % metres - metres / 2
        dy = (f.along - cy + metres / 2) % metres - metres / 2
        rad = np.hypot(dx + .19 * dy, dy * .691) / q
        x = x - (dx + .19 * dy) * 1.21 * np.exp(-.465 * rad ** 2)
        rad = rad * (1 + bark) + .028 * pith
        inside = soft((1.06 - rad) * 7.7)
        t = (rad * q * 390 + .231 * np.sin(9.2 * rad) + pith) % 1
        knot += inside
        eye += (soft((t - .34) * 2.21) * soft((1 - t) * 6.9) - .28) * inside
        core += soft((.39 - rad) * 3.4) + soft((rad - .84) * 8) * inside
    knot = knot.clip(0, 1)
    broad = f(12, 3.3)
    gx = x + .00028 * f(181, 26) + .00009 * f(400, 96)
    rings = round(look.rings * metres) / metres
    ring = gx * rings + .098 * f(49, 7.7) + .119 * f(74, 6.6, x) + .123 * broad
    ring += 1.76 * np.sin(TAU * round(4.4 * metres) / metres * x + .51 * f(10, 3.3))
    w = ring % 1
    band = soft((w - .49) * 2.86) * soft((1 - w) * 13.3)
    edge = soft((w - .81) * 11) * soft((1 - w) * 18)
    long = f(400, 24, gx) * .82 + f(240, 8.8, gx) * .58
    fibre, splinter, dust = f(500, 96, gx), f(500, 200, gx), f(500, 500)
    fissure = f(330, 20, gx) + .41 * long + .17 * splinter
    k = look.checks * 1.65
    opening = soft((-fissure - 1.14) * 2.41) * soft((f(84, 7.7, gx) + .27) * 1.44) * k
    mouth = soft((-fissure - .61) * 1.68) * soft((f(320, 21, gx) + .48) * 1.12) * k
    pores = soft((.91 * fibre + .62 * splinter + .24 * dust - .83) * 2.03) * (.39 + .61 * soft((.56 - w) * 6))
    broad = .68 * broad + .51 * f(45, 5.5, x) + .48 * f(91, 5.5, x)
    grain = .55 * long + .73 * fibre + .48 * splinter
    rub = soft((.43 * f(27, 7.7) + .39 * long + .26 * w + .26 * fibre + .24 * f(146, 25) - .96 + look.wear) * 2.1)
    sun = soft((f(17, 5.5) * .68 + .27 * long - .13) * 1.1)
    tone = 1.013 + .15 * broad + .19 * grain + .048 * dust - .284 * (band - .25) - .095 * edge
    tone = tone - .38 * opening - .176 * mouth - .30 * pores
    tone = tone * (1 - knot) + knot * (.85 + .08 * broad + .1 * splinter) - .263 * eye - .372 * core
    c = tone[..., None] * np.asarray(look.base, 'f4') + rub[..., None] * np.array((15, 14, 11.)) * (look.wear * 2.2)
    c += broad[..., None] * np.array((4, 0, -2.)) + sun[..., None] * np.array((2, 4, 6.))
    # Weather takes the colour out of the raised fibre first and leaves it in the pores and round the knots.
    s = np.clip(look.grey * (1.15 + .5 * sun + .22 * long) - .35 * knot - .3 * opening, 0, .97)[..., None]
    silver = np.array((112, 106, 96.)) * (.62 + .40 * tone)[..., None] * (.72 + .28 * np.mean(look.base) / 70)
    c = c * (1 - s) + silver * s
    c *= 1 - look.smoke * np.array((.60, .64, .68)) * (.8 + .2 * soft(broad + .5))[..., None]
    h = .34 * broad + .221 * long + .108 * fibre + .067 * splinter + .141 * band + .069 * rub
    h = h - .89 * opening - .148 * pores - .187 * mouth
    h = (h * (1 - knot) + knot * .2 * broad - .11 * eye - .352 * core) * (1 + 1.1 * look.grey)
    shine = .26 + .16 * band + .10 * rub - .24 * opening - .18 * pores - .16 * look.grey + .22 * look.smoke
    return c, h, shine.clip(.02, .8)


def ends(look, px, count):
    """Cut ends in a row: rings about the heart, forked checks, saw lines. px pixels to a square of 0.25 m."""
    out = []
    for i in range(count):
        f = Field(look.seed * 104729 + i, px, .25)
        r = f.r
        heart = r.uniform(-.03, .03, 2)
        x, y = f.across - .125 - heart[0], f.along - .125 - heart[1]
        coarse, mid, fine = f(30), f(180), f(480)
        rad = np.hypot(x + .0011 * coarse + .0002 * mid, y + .0009 * f(24))
        t = (rad * look.rings * 1.1 + .4 * coarse + .1 * mid) % 1
        band = soft((t - .49) * 2.94) * soft((1 - t) * 14)
        a = np.arctan2(y, x)
        crack = np.zeros((px, px), 'f4')
        for _ in range(r.integers(3, 7)):
            q, r0, r1 = r.uniform(-np.pi, np.pi), r.uniform(.004, .02), r.uniform(.05, .13)
            along, off = x * np.cos(q) + y * np.sin(q), y * np.cos(q) - x * np.sin(q) + .0012 * mid * .5 + .02 * coarse * rad * .2
            crack = np.maximum(crack, soft((.0016 * (1.2 - along / r1).clip(0) - np.abs(off)) * 1400) * soft((along - r0) * 200) * soft((r1 - along) * 90))
        ray = soft((np.cos(a * 60 + .55 * mid) - .7) * 3) * soft((rad - .02) * 60)
        tone = .92 + .08 * coarse + .06 * mid + .08 * fine - .30 * (band - .25) + .10 * ray - .62 * crack * (.5 + look.checks)
        c = tone[..., None] * np.asarray(look.base, 'f4') * (1.06, 1.03, .98)
        s = look.grey * .75
        c = c * (1 - s) + np.array((104, 98, 87.)) * tone[..., None] * s
        c *= 1 - look.smoke * np.array((.60, .64, .68))
        rim = np.minimum(np.minimum(f.across, .25 - f.across), np.minimum(f.along, .25 - f.along))
        d = soft(rim / .010)
        out.append((c * (.55 + .45 * d)[..., None], .15 * coarse + .09 * band - 1.4 * crack + 2.2 * (d - 1), (.16 + .1 * band - .12 * crack).clip(0, 1)))
    return [np.concatenate(v, 1) for v in zip(*out)]


def timber(look=Wood(), n=1024, metres=METRES, table=ROWS):
    """The city's timber sheet: colour (linear), height in metres, shine, metres across."""
    C, H, S = log(look, n, metres)
    r = np.random.default_rng(look.seed + 11)
    c, h, s = np.zeros_like(C), np.zeros_like(H), np.zeros_like(S)
    ppm = n / metres
    u = np.arange(n) / ppm
    for k, (a, b) in rows(metres, table).items():
        a, b = round(a * n), round(b * n)
        m = b - a
        v = (np.arange(m) + .5)[:, None] / ppm
        if k.startswith('end'):
            q = ends(look, m, round(n / m))
            if q[0].shape[1] != n:                          # the row is not a whole number of squares
                raise ValueError('a row of ends must divide the sheet')
            c[a:b], h[a:b], s[a:b] = q
            continue
        i, j = (np.arange(m) + r.integers(n)) % n, (np.arange(n) + r.integers(n)) % n
        q, g, t = C[np.ix_(i, j)] * r.uniform(.86, 1.12), H[np.ix_(i, j)].copy(), S[np.ix_(i, j)].copy()
        rim = np.minimum(v, m / ppm - v) + .0016 * ndi.gaussian_filter1d(r.standard_normal(n), 9, mode='wrap')[None] * 3
        if k.startswith('board'):
            d = np.broadcast_to(rim, g.shape)
            if look.joints:                                 # one butt joint a board, a peg either side of it
                x = r.uniform(0, metres)
                off = (u - x + metres / 2) % metres - metres / 2
                d = np.minimum(d, np.abs(off)[None] + .003)
                for px in (-.05, .05):
                    for py in (.22, .78):
                        e = np.hypot(off[None] - px, v - py * m / ppm)
                        q *= (1 - .5 * soft((.0095 - e) / .002) * soft((e - .006) / .002))[..., None]
                        g += .5 * soft((.008 - e) / .003)
                        q *= (1 - .22 * np.exp(-((v - py * m / ppm) / .006) ** 2) * soft((.09 - np.abs(off[None] - px)) / .09))[..., None]
            e = soft(d / .009)
            q *= (.22 + .78 * e)[..., None]
            g += 5. * (e - 1)
        else:
            e = soft(rim / .012)                            # beams keep an eased arris, not a gap
            q *= (.72 + .28 * e)[..., None]
            g += 1.6 * (e - 1)
            if look.tool == 'adze' and k.startswith('beam'):
                f = Field(look.seed + 77 + a, n, metres)
                lane = np.floor((v / (m / ppm) + .10 * f(3, 4)[:m]) * 3).astype(int) % 3          # three passes down the face
                w = ((u[None] + r.random(3)[lane] + .020 * f(6, 6)[:m]) * 8) % 1                     # scoops 12 cm long
                y = (v / (m / ppm) * 3) % 1
                scoop = (w * (1 - w) * 4) ** .8 * (.55 + .45 * (y * (1 - y) * 4))
                g += 2.6 * scoop * -1
                q *= (1.05 - .14 * scoop)[..., None]
            elif look.tool == 'hewn':
                f = Field(look.seed + 77 + a, n, metres); hh = m / ppm; y = v / hh * 4 + .22 * f(2, 3)[:m]; lane = np.floor(y).astype(int) % 4; cutn = r.integers(5, 9, 4)          # four passes, each with cuts of its own length
                w = ((u[None] / metres * cutn[lane] + r.random(4)[lane] + .10 * f(3, 3)[:m] + .18 * (y % 1)) % 1); edge_ = y % 1; deepn = r.uniform(.4, 1.2, (4, 9))[lane, np.minimum(((u[None] / metres * cutn[lane] + r.random(4)[lane]) % cutn[lane]).astype(int), 8)]
                g += (-1.5 * w ** 1.6 * deepn + .5 * np.abs(edge_ - .5)); q *= (1.04 - .13 * w ** 2 * deepn)[..., None]; stop = soft((w - .97) * 40) * (deepn > 1.14) * soft(f(6, 9)[:m] + .6); g -= .5 * stop; q *= (1 - .22 * stop)[..., None]
            elif look.tool == 'sawn':
                f = Field(look.seed + 78 + a, n, metres)
                g += .05 * np.sin((u[None] + .012 * f(2, 3)[:m]) * TAU * 90) * soft(f(4, 6)[:m] + .4)
        t *= .4 + .6 * e
        if look.moss:
            f = Field(look.seed + 79 + a, n, metres)
            z = soft(look.moss * 1.5 - .9 + .35 * f(5, 3)[:m] + .3 * f(40, 40)[:m] + .5 * (1 - e)) * look.moss ** .3
            q = q * (1 - .8 * z[..., None]) + np.array((74, 84, 38.)) * (.8 + .2 * f(200, 200)[:m])[..., None] * .8 * z[..., None]
            g += 1.4 * z
            t *= 1 - .7 * z
        c[a:b], h[a:b], s[a:b] = q, g, t
    c = (c / 255).clip(.004, 1)
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return *field.develop(c.astype('f4'), (h * .001).astype('f4'), s.astype('f4'), metres, 'wood', look.depth), metres


def of(look, **change):
    return replace(look, **change)


def painted(look=None, n=2048, gone=.35, coats=1.):
    """Old paint over hewn boards, white, so that one sheet serves every colour: lay it with the paint's own tone as the vertex colour. The grain and the checks stand through it, it is thin on the raised
    fibre, cracked along the boards, streaked by rain, and where it has gone the weathered wood is bare. gone: how much of it, 0 to 1. Same rows as `timber`."""
    look = look or Wood(base=(236, 228, 212), grey=.1, tool='hewn', rings=80, checks=.7, joints=False, seed=9); c, h, s, m = timber(look, n)[:4]
    f = lambda k, lo, hi, b=1., st=1.: field.noise(look.seed*77+k, lo, hi, b, stretch=st, shape=(n, n)); lum = c.mean(-1); lum = lum/np.median(lum); up = (h-field.blur(h, n/170)); up = up/(up.std()+1e-9)
    worn = f(1, 3, 120, 1.1, .16)+.55*f(2, 20, 700, .6, .05)+.28*up*.5; t = 1.9-1.7*gone; bare = field.ease(worn, t, t+.16); thin = field.ease(worn, t-1.1, t+.1); rain = f(3, 2, 60, 1., 6.)
    brush = f(4, 40, 900, .5, .03); paint = .66*np.clip(lum, .25, 1.5)**(.50)*(1+.06*brush+.06*rain+.07*f(5, 1, 8, 1.4))*(1-.26*thin); rim = np.clip(np.roll(bare, 2, 0)-bare, 0, 1)
    wood_ = np.array([.150, .108, .072], 'f4')*np.clip(lum, .2, 1.8)[..., None]**1.15; C = paint[..., None]*np.array([1., .985, .95], 'f4')*(1-.5*rim)[..., None]; C = C*(1-bare)[..., None]+wood_*bare[..., None]
    return C.clip(0, 1).astype('f4'), (h*.9+.0007*coats*(1-bare)).astype('f4'), np.clip(s+.05*(1-bare), 0, 1).astype('f4'), m
