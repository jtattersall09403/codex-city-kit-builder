"""The fixed things of each trade: what tells a stranger whose room it is, and what the shared table of held pieces has no match for.

Each stands at x 0 with its back at y 0 and looks to -y, unless it says otherwise. All are cut from the rooms' own sheets, so none brings a texture.
Loose things are never made here: they are the game's own, laid on these by the `goods` rows of the furnishing.
"""
from math import cos, pi, sin

import numpy as np
from roomcell.mesh import Piece
from sheets.trim import PANELS

CORD = lambda a, b: (.75 + .02 * b, .1 + .3 * a)       # rope, on the small things' sheet
CLAY = dict(uv0=(.03, .04), w=.42, tint=(.74, .66, .58))
BRONZE = dict(uv0=(.03, .55), w=.4)
RED, JADE, HIDE = (.86, .40, .30), (.42, .72, .62), (.80, .56, .36)


def _lash(p, x, y, z, r=.05, turns=4):
    """Cord wound where two poles cross."""
    with p.at(x, y, z):
        q = .012 * turns
        p.lathe('bits', [(r, -q), (r + .012, -q + .01), (r + .012, q - .01), (r, q)], n=7, uv0=(.75, .1), w=.2)


def knots(w=1.7, n=15, z=2.05, longest=1.25):
    """A record in knotted cord: a cord for each day, dream or stage of a road, and a knot for each thing that happened."""
    p = Piece(f'Knots-{int(w * 100)}-{n}-{int(longest * 100)}')
    r = p.rng
    p.tube('timber', (-w / 2, -.12, z), (w / 2, -.12, z), .030, .026, n=7)
    for x in (-w / 2 + .12, w / 2 - .12):
        p.tube('timber', (x, 0, z + .03), (x, -.17, z - .01), .024, .018, n=5)
    for i in range(n):
        x = -w / 2 + .22 + (w - .44) * (i + r.uniform(-.2, .2)) / (n - 1)
        L = longest * (.42 + .58 * sin(pi * (i + .7) / n) ** .7) * r.uniform(.8, 1)
        c = r.choice(((1, 1, 1), (.8, .72, .6), RED, JADE, (1, .92, .8)))
        y = -.12 - .032
        p.tube('bits', (x, y, z + .02), (x + r.uniform(-.012, .012), y, z - L), .0085, .007, n=4, caps=False, uvw=CORD, tint=c)
        for k in range(r.randint(2, 5)):
            with p.at(x, y, z - .16 - (L - .22) * (k + r.random() * .8) / 5):
                p.lathe('bits', [(0, -.026), (.021, -.010), (.021, .010), (0, .026)], n=5, uv0=(.75, .1), w=.05, tint=c)
        with p.at(x, y, z - L):
            p.lathe('bits', [(.004, -.075), (.018, -.07), (.010, 0)], n=5, uv0=(.75, .1), w=.05, tint=c)
    return p


def loom(w=1.45, h=1.95, done=.52):
    """An upright loom with the cloth half made. A bench for the weaver goes before it."""
    p = Piece(f'Loom-{int(w * 100)}-{int(done * 100)}')
    r = p.rng
    for x in (-w / 2, w / 2):
        p.box('timber', x - .055, -.40, 0, x + .055, .02 - .0, .11, .015, 'z')
        p.tube('timber', (x, -.30, .06), (x, -.05, h + .12), .048, .040, n=7)
    at = lambda z: -.30 + .25 * (z - .06) / (h + .06)      # the slope of the frame
    for z, q in ((.34, .050), (h - .05, .050)):
        p.tube('timber', (-w / 2 - .12, at(z), z), (w / 2 + .12, at(z), z), q, n=8)
    z0, z1, zc = .34, h - .05, .34 + (h - .39) * done
    b = w / 2 - .13
    y = lambda z: at(z) - .052
    p.face('mat', [(-b, y(z0), z0), (b, y(z0), z0), (b, y(zc), zc), (-b, y(zc), zc)], uv=[(0, 0), (2 * b, 0), (2 * b, .98), (0, .98)], two=True)
    n = 22
    for i in range(n):
        x = -b + .02 + (2 * b - .04) * i / (n - 1)
        p.tube('bits', (x, y(zc), zc), (x, y(z1), z1), .0042, n=3, caps=False, uvw=CORD, tint=(1, .95, .86))
    for z, dy in ((zc + .04, -.02), (zc + .36, -.03)):       # the beater and the heddle rod
        p.tube('timber', (-b - .06, y(z) + dy, z), (b + .06, y(z) + dy, z), .015, n=5)
    for i, c in enumerate((RED, JADE, (1, .9, .7), RED)):    # what is still to be woven in, wound at the foot
        with p.at(-b + .2 + i * .26, -.42, .13):
            p.lathe('bits', [(.02, -.13), (.055, -.10), (.065, 0), (.055, .10), (.02, .13)], n=7, uv0=(.75, .1), w=.18, tint=c)
    p.solid(-w / 2 - .06, -.42, 0, w / 2 + .06, .02, h)
    return p


def hideframe(w=1.35, h=1.85):
    """A hide laced into a frame of poles to be scraped, leaning on the wall."""
    p = Piece(f'HideFrame-{int(w * 100)}-{int(h * 100)}')
    r = p.rng
    with p.at(0, -.42, 0, rx=-.19):
        for x in (-w / 2, w / 2):
            p.tube('timber', (x, 0, 0), (x * .97, 0, h + .12), .040, .032, n=6)
        for z in (.22, h - .06):
            p.tube('timber', (-w / 2 - .14, -.05, z), (w / 2 + .14, -.05, z), .034, .030, n=6)
            for x in (-w / 2, w / 2):
                _lash(p, x, -.02, z, .062)
        c, a, b = (h + .16) / 2, w / 2 - .19, h / 2 - .32
        ring = [(-.62, 1.), (-.18, .86), (.18, .86), (.62, 1.), (.78, .74), (.62, .40), (.68, -.10), (.80, -.58), (.98, -.86), (.55, -.92), (.16, -1.), (-.16, -1.), (-.55, -.92), (-.98, -.86), (-.80, -.58), (-.68, -.10), (-.62, .40), (-.78, .74)]
        q = [(x * a, z * b + c) for x, z in ring]
        for i in range(len(q)):
            (xa, za), (xb, zb) = q[i], q[(i + 1) % len(q)]
            p.face('plaster', [(0, -.035, c), (xb, -.05, zb), (xa, -.05, za)], tint=[(1., .74, .50), (.62, .40, .25), (.62, .40, .25)], two=True)
        for x, z in q[::1]:
            s = min((w / 2) / max(abs(x), 1e-6), (h / 2 - .14) / max(abs(z - c), 1e-6))
            p.tube('bits', (x * .97, -.052, c + (z - c) * .97), (x * s, -.04, c + (z - c) * s), .006, n=3, caps=False, uvw=CORD)
    p.solid(-w / 2 - .05, -.46, 0, w / 2 + .05, 0, h * .95)
    return p


def wheel(r=.52, lean=.20, y=-.34):
    """A solid cart wheel of three planks with two battens and a bronze tyre, leaning on the wall."""
    p = Piece(f'Wheel-{int(r * 100)}-{int(lean * 100)}-{int(-y * 100)}')
    n = 22
    with p.at(0, y, 0, rx=-lean):
        ring = [(r * cos(2 * pi * i / n), r + r * sin(2 * pi * i / n)) for i in range(n)]
        for d, s in ((-.045, 1), (.045, -1)):
            for lo, hi in ((-r, -r / 3), (-r / 3, r / 3), (r / 3, r)):
                m = _slice(ring, lo + .003, hi - .003)
                p.face('timber', [(x, d, z) for x, z in (m if s > 0 else m[::-1])], turn=1)
            p.face('bits', [(x * .995, d * .4, r + (z - r) * .995) for x, z in (ring if s > 0 else ring[::-1])], uv=[(.55, .55)] * n, tint=(.2, .2, .2))
        for i in range(n):
            (xa, za), (xb, zb) = ring[i], ring[(i + 1) % n]
            k = 1.022
            A, B_ = (xa * k, r + (za - r) * k), (xb * k, r + (zb - r) * k)
            u = [(.03 + .42 * i / n, v) for v in (.55, .62)] + [(.03 + .42 * (i + 1) / n, v) for v in (.62, .55)]
            p.face('bits', [(A[0], -.05, A[1]), (A[0], .05, A[1]), (B_[0], .05, B_[1]), (B_[0], -.05, B_[1])], uv=u)
            p.face('bits', [(xa * .95, -.05, r + (za - r) * .95), (A[0], -.05, A[1]), (B_[0], -.05, B_[1]), (xb * .95, -.05, r + (zb - r) * .95)], uv=u)
        for z in (r - .24, r + .24):
            b = (r * r - .25 ** 2) ** .5 - .05
            p.box('timber', -b, -.085, z - .045, b, -.045, z + .045, .012, 'Y')
        with p.at(0, -.045, r, rx=pi / 2):
            p.lathe('bits', [(.13, 0), (.125, .05), (.10, .085), (.055, .09), (.05, .02)], n=12, **BRONZE)
            p.face('bits', [(.05 * cos(2 * pi * i / 8), .05 * sin(2 * pi * i / 8), .02) for i in range(8)], uv=[(.55, .55)] * 8, tint=(.15, .14, .13))
    p.solid(-r, y - .12, 0, r, 0, 2 * r)
    return p


def _slice(q, lo, hi):
    """The part of a convex outline between two x."""
    for lim, s in ((lo, 1), (hi, -1)):
        out = []
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            da, db = s * (a[0] - lim), s * (b[0] - lim)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append((lim, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


SHAPES = (((0, .16, .30), (.16, .24, .22), (.24, .52, .13), (.52, .62, .26)), ((0, .10, .34), (.10, .20, .27), (.20, .30, .20), (.30, .40, .13), (.40, .70, .09)),
          ((0, .44, .10), (.44, .52, .19), (.52, .60, .28), (.60, .68, .36)), ((0, .30, .24), (.30, .36, .32), (.36, .66, .24)), ((0, .08, .40), (.08, .16, .30), (.16, .54, .07)))


def templates(w=1.9, n=5):
    """A mason's templates: thin boards cut to each moulding, hung on a rail. Every stone in the house was marked from one."""
    p = Piece(f'Templates-{int(w * 100)}-{n}')
    z = 1.98
    p.box('timber', -w / 2, -.05, z - .05, w / 2, 0, z + .06, .012, 'Y')
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n
        s = SHAPES[i % len(SHAPES)]
        top = z - .06 - .05 * (i % 2)
        p.tube('timber', (x, -.04, z), (x, -.11, z + .02), .011, n=4)
        p.tube('bits', (x, -.085, z + .02), (x, -.075, top), .005, n=3, caps=False, uvw=CORD)
        L = s[-1][1]
        for a, b, wide in s:                            # one straight side, one cut to the moulding
            p.box('timber', x - .16, -.088, top - L + a, x - .16 + wide, -.066, top - L + b, .002, turn=0)
    return p


def carving(panel='serpent', w=.82, h=1.62):
    """A slab half carved, wedged upright on a timber sled, its chips below it. The upper part is finished and the rest only dressed."""
    p = Piece(f'Carving-{panel}-{int(w * 100)}-{int(h * 100)}')
    r = p.rng
    for x in (-w / 2 - .02, w / 2 - .12):
        p.box('timber', x, -.78, 0, x + .14, .06, .13, .02, 'z')
    with p.at(0, -.30, .13, rx=-.10):
        p.box('slab', -w / 2, -.10, 0, w / 2, .10, h, .03, jit=.008, tint=(.96, .93, .88))
        px, py, pw, ph = PANELS[panel]
        s = (w - .14) / pw
        z1, z0 = h - .06, h * .42
        v = lambda z: 1 - (py + (z1 - z) / s) / 1024
        a, b = -(w - .14) / 2, (w - .14) / 2
        q = [(a, z0 + .10), (a + .22 * (b - a), z0 - .02), (a + .55 * (b - a), z0 + .07), (b, z0 - .05), (b, z1), (a, z1)]     # where the carver stopped
        p.face('relief', [(x, -.113, z) for x, z in q], uv=[((px + (x - a) / s) / 2048, v(z)) for x, z in q], tint=(.93, .88, .80))
        p.relief('relief', 'panel-' + panel, a + .02, b - .02, z0 + .10, z1 - .02, u0=px - a / s, v0=py + z1 / s, lift=.03, s=s, y=-.113, wrap=0, tall=1024, tint=(.93, .88, .80))
    for i in range(9):
        c = r.uniform(.03, .08)
        with p.at(r.uniform(-w / 2, w / 2), r.uniform(-.80, -.48), 0, a=r.random() * 6):
            p.box('slab', -c, -c * .7, 0, c, c * .7, c * .8, .01, 'z', jit=.015, taper=.01)
    p.solid(-w / 2 - .02, -.52, 0, w / 2 + .02, 0, h + .1)
    return p


def trays(w=1.25, d=.58, rows=4, h=1.72):
    """A drying frame: reed trays on pegs, one over the other, with a hand's room between."""
    p = Piece(f'Trays-{int(w * 100)}-{int(d * 100)}-{rows}')
    for x in (-w / 2, w / 2):
        for y in (-d, -.05):
            p.tube('timber', (x, y, 0), (x, y, h), .030, .026, n=6)
        for z in (.10, h - .05):
            p.tube('timber', (x, -d - .05, z), (x, 0, z), .022, n=5)
    for i in range(rows):
        z = .34 + i * (h - .55) / (rows - 1)
        for y in (-d - .02, -.03):
            p.tube('timber', (-w / 2 - .05, y, z - .025), (w / 2 + .05, y, z - .025), .020, n=5)
        p.face('mat', [(-w / 2 + .03, -d, z), (w / 2 - .03, -d, z), (w / 2 - .03, -.05, z), (-w / 2 + .03, -.05, z)], uv=[(0, 0), (w, 0), (w, d), (0, d)], two=True)
        for y in (-d - .012, -.048):
            p.box('timber', -w / 2 + .02, y, z - .005, w / 2 - .02, y + .022, z + .030, .004)
        p.solid(-w / 2, -d, z - .03, w / 2, -.04, z)
        p.socket('shelf', 0, -d / 2 - .02, z, 0, w=w - .1, d=d - .1, h=(h - .55) / (rows - 1))
    p.solid(-w / 2 - .03, -d - .03, 0, w / 2 + .03, 0, .10)
    return p


def coil(r=.30, turns=5):
    """Mooring rope, coiled down on the floor. Its middle is at x 0, y 0."""
    p = Piece(f'Coil-{int(r * 100)}-{turns}')
    q, z = [(r + .012, 0)], 0.
    for i in range(turns):
        c = .024
        o = .012 * (i % 2)
        q += [(r + .010 - o, z + .004), (r + .024 - o, z + c), (r + .010 - o, z + 2 * c - .004)]
        z += 2 * c - .003
    q += [(r - .02, z + .012), (r - .05, z + .004), (r - .062, z - .03), (r - .066, .05), (r - .06, 0)]
    p.lathe('bits', q, n=16, uv0=(.55, .06), w=.40)
    p.tube('bits', (r - .02, 0, z - .01), (r + .20, -.12, .02), .022, n=6, uvw=lambda a, b: (.55 + .1 * b, .1 + .3 * a))
    p.tube('bits', (r + .20, -.12, .022), (r + .16, -.38, .022), .022, n=6, uvw=lambda a, b: (.55 + .1 * b, .1 + .3 * a))
    p.solid(-r, -r, 0, r, r, z)
    return p


def poles(n=6, L=2.7, w=.8):
    """Raft poles stood in a notched rail."""
    p = Piece(f'Poles-{n}-{int(L * 100)}-{int(w * 100)}')
    r = p.rng
    p.box('timber', -w / 2, -.16, 1.42, w / 2, 0, 1.51, .012, 'Y')
    p.box('timber', -w / 2, -.34, 0, w / 2, -.26, .10, .015, 'z')
    for i in range(n):
        x = -w / 2 + .08 + (w - .16) * i / (n - 1)
        k = L * r.uniform(.9, 1)
        p.tube('timber', (x + r.uniform(-.03, .03), -.22, .015), (x, -.115 + .06 * (k - 1.46) / 1.46 * .6 - .03, k), .027, .021, n=6)
        if i % 2 == 0:
            with p.at(x, -.215, 0):
                p.lathe('bits', [(.036, .01), (.036, .20), (.028, .22)], n=6, **BRONZE)
    p.solid(-w / 2, -.34, 0, w / 2, 0, L * .9)
    return p


def vat(r=.40, h=.92, lid=1):
    """A clay vat as wide as a person's arms, bedded in a ring of stones, with a plank lid or open to the brew."""
    p = Piece(f'Vat-{int(r * 100)}-{int(h * 100)}-{lid}')
    k = 9
    for i in range(k):
        with p.at(a=2 * pi * i / k):
            p.box('slab', r * .80, -r * .30, 0, r * 1.08, r * .30, .15 + .03 * (i % 3), .02, 'zx', jit=.008, tint=(.86, .82, .76))
    q = [(.80, .02), (.93, .30), (1., .58), (.97, .80), (.84, .93), (.86, .97), (.92, 1.), (.84, 1.), (.78, .95)]
    for part in (q[:4], q[3:]):                         # the clay is half a metre deep on its sheet
        p.lathe('bits', [(r * a, h * b) for a, b in part], n=16, **CLAY)
    for a in (.4, .4 + pi):                              # two lugs, corded
        p.tube('bits', (r * .99 * cos(a - .16), r * .99 * sin(a - .16), h * .74), (r * 1.10 * cos(a), r * 1.10 * sin(a), h * .74), .022, n=5, uvw=lambda s, b: (.06 + .1 * b, .1 + .1 * s), tint=(.74, .66, .58))
        p.tube('bits', (r * 1.10 * cos(a), r * 1.10 * sin(a), h * .74), (r * .99 * cos(a + .16), r * .99 * sin(a + .16), h * .74), .022, n=5, uvw=lambda s, b: (.06 + .1 * b, .1 + .1 * s), tint=(.74, .66, .58))
    if lid:
        n = 16
        ring = [(r * .90 * cos(2 * pi * i / n), r * .90 * sin(2 * pi * i / n)) for i in range(n)]
        for lo, hi in ((-r, -r * .3), (-r * .3, r * .3), (r * .3, r)):
            p.face('timber', [(x, y, h + .035) for x, y in _slice(ring, lo + .004, hi - .004)], turn=1)
        p.lathe('timber', [(r * .90, h + .002), (r * .90, h + .035)], n=n)
        p.box('timber', -r * .55, -.05, h + .034, r * .55, .05, h + .075, .012, 'z')
    else:
        n = 14
        p.face('bits', [(r * .80 * cos(2 * pi * i / n), r * .80 * sin(2 * pi * i / n), h * .86) for i in range(n)], uv=[(.25 + .15 * cos(2 * pi * i / n), .75 + .15 * sin(2 * pi * i / n)) for i in range(n)], tint=(.55, .42, .22))
    for a in (0, pi / 4):
        p.hull(0, 0, h / 2, r * 1.75, r * 1.75, h, a=a)
    return p


def quern(w=.72):
    """A grinding stone on a low block: the upper stone, its hollow, its peg, and the lip the meal runs over."""
    p = Piece(f'Quern-{int(w * 100)}')
    h = .52
    p.box('slab', -w / 2, -w / 2 - .06, 0, w / 2, w / 2 + .06, h, .035, 'z', jit=.012, taper=.02, tint=(.88, .84, .78))
    with p.at(0, 0, h - .004):
        p.lathe('slab', [(.31, 0), (.31, .075), (.29, .09), (.20, .10)], n=16, tint=(.80, .76, .70))
        p.lathe('slab', [(.225, .095), (.235, .11), (.235, .185), (.22, .20), (.09, .195), (.05, .15), (0, .15)], n=16, tint=(.70, .67, .62))
        p.tube('timber', (.17, 0, .19), (.18, .01, .36), .018, .015, n=6)
    p.solid(-w / 2, -w / 2 - .06, 0, w / 2, w / 2 + .06, h + .2)
    return p


def hides(L=3.0, n=3, drop=.8, seed=1):
    """Skins thrown over a pole to smoke, no two of a size. The pole runs along x at z 0; they hang from it."""
    p = Piece(f'Hides-{int(L * 100)}-{n}-{int(drop * 100)}-{seed}')
    r = p.rng
    for i in range(n):
        c, w_ = -L / 2 + L * (i + .5) / n + r.uniform(-.05, .05), L / n * r.uniform(.36, .43)
        tone = r.choice(((.98, .74, .50), (.82, .58, .40), (1., .86, .64), (.74, .56, .42)))
        for s in (-1, 1):
            d = drop * r.uniform(.72, 1.)
            # a skin hangs in soft folds: neck and hind legs run long, flanks draw in; one smooth sheet, so no fold is a hard wedge
            us, ph = np.linspace(-1, 1, 7), r.uniform(0, 6.28)
            foot = np.array([.89, .95, .93, .96, 1., .95, .88][::r.choice((1, -1))]) * [r.uniform(.99, 1.01) for _ in range(7)]
            side = (1., 1.02, .95, .93, 1.02)
            q = np.array([[(c + u * w_ * side[k] * (1 if s < 0 else -1), s * (.045 + .035 * t) + .022 * t * sin(3.1 * u + ph), .03 - t * d * (f if k == 4 else 1)) for u, f in zip(us, foot)] for k, t in enumerate((0, .3, .58, .82, 1.))])
            du, dv = np.gradient(q, axis=1), np.gradient(q, axis=0)
            nn = np.cross(dv, du)
            nn /= np.linalg.norm(nn, axis=2, keepdims=True)
            tint = lambda k, m: tuple(v * (1 - .16 * (abs(us[m]) > .9) - .12 * (k == 4) - .06 * (k == 0)) for v in tone)
            for k in range(4):
                for m in range(6):
                    at = ((k + 1, m), (k + 1, m + 1), (k, m + 1), (k, m))
                    p.face('plaster', [tuple(q[a]) for a in at], normals=[tuple(nn[a]) for a in at], tint=[tint(*a) for a in at], two=True)
        p.face('plaster', [(c - .86 * w_, -.045, .03), (c + .86 * w_, -.045, .03), (c + .86 * w_, .045, .03), (c - .86 * w_, .045, .03)], tint=tone, two=True)
    return p


MAKERS = {f.__name__: f for f in (knots, loom, hideframe, wheel, templates, carving, hides, trays, coil, poles, vat, quern)}
