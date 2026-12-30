"""The fixed things of each trade: what tells a stranger whose room it is, and what the shared table of held pieces has no match for.

Each stands at x 0 with its back at y 0 and looks to -y, unless it says otherwise. All are cut from the rooms' own sheets, so none brings a texture.
Loose things are never made here: they are the game's own, laid on these by the `goods` rows of the furnishing.
"""
from math import cos, hypot, pi, sin

import numpy as np
from interior import soft as S
from roomcell.mesh import Piece
from sheets.trim import PANELS

CLAY = dict(uv0=(.03, .04), w=.42, tint=(.74, .66, .58))
BRONZE = dict(uv0=(.03, .55), w=.4)
RED, JADE, HIDE = (.86, .40, .30), (.42, .72, .62), (.80, .56, .36)


def knots(w=1.7, n=15, z=2.05, longest=1.25):
    """A record in knotted cord: a cord for each day, dream or stage of a road, and a knot for each thing that happened. Two rows, the older behind."""
    p = Piece(f'Knots-{int(w * 100)}-{n}-{int(longest * 100)}')
    r = p.rng
    S.crooked(p, (-w / 2, -.13, z), (w / 2, -.13, z + r.uniform(-.015, .015)), .030, .025, 7, .010)
    for x in (-w / 2 + .12, w / 2 - .12):                # pegs in the wall carry it, and it is tied down to them
        S.bent(p, [(x, 0, z - .045), (x, -.12, z - .040), (x, -.185, z - .015), (x, -.20, z + .02)], .021, .015, 6)
        for d in (-.012, .012):
            S.ring(p, (x + d, -.13, z - .012), (0, 1, 0), (0, 0, 1), .038, .018, .010, 7, squash=1.25)
    for row in (1, 0):
        m = n if row == 0 else n // 2
        for i in range(m):
            x = -w / 2 + .22 + (w - .44) * (i + r.uniform(-.25, .25)) / max(m - 1, 1)
            L = longest * (.42 + .58 * sin(pi * (i + .7) / m) ** .7) * r.uniform(.78, 1) * (1 if row == 0 else .8)
            c = r.choice(((1, .96, .88), (.80, .72, .60), RED, JADE, (.94, .74, .42), (.62, .50, .40)))
            c = tuple(v * (1 if row == 0 else .72) for v in c)
            y = -.13 - .034 + .062 * row
            q, th = r.uniform(-.018, .018), r.uniform(.0075, .0105)
            S.bent(p, [(x, y, z + .02), (x + q * .3, y, z - L * .35), (x + q, y, z - L * .7), (x + q * .8, y, z - L)], th, th * .85, 4, 'bits', c, lambda s, k: (.55 + s * .4, .06 + .03 * k), False)
            k = r.randint(2, 5) if row == 0 else r.randint(1, 3)
            for g in range(k):
                f = (.12 + .80 * (g + r.random() * .7) / k)
                with p.at(x + q * f, y, z - L * f, a=r.random() * 3, rx=r.uniform(-.25, .25)):
                    big = r.choice((1, 1, 1.5))          # an overhand knot, or a long one for a thing that lasted
                    p.lathe('bits', [(0, -.024 * big), (.021, 0), (0, .024 * big)], n=5, uv0=(.75, .1), w=.06, tint=c)
            with p.at(x + q * .8, y, z - L):             # its end frayed
                p.lathe('bits', [(.020, -.085), (.008, 0)], n=5, uv0=(.75, .1), w=.05, tint=tuple(v * .9 for v in c))
    return p


def loom(w=1.45, h=1.95, done=.52):
    """An upright loom leaning on its two back legs: four beams lashed to two posts, the cloth wound down from the top, its warp hanging loose below the work
    and held straight by clay weights. A bench for the weaver goes before it."""
    p = Piece(f'Loom-{int(w * 100)}-{int(done * 100)}')
    r = p.rng
    lean = .26
    at = lambda z: -.42 + lean * z / h                  # the posts' own slope
    top, low, X = h - .16, .40, w / 2 - .10
    for s in (-1, 1):
        S.bent(p, [(s * (w / 2 + .02), at(0) - .0, 0), (s * (w / 2 - .03), at(h * .5), h * .5), (s * (w / 2 - .06), at(h), h)], .050, .040, 8)
        S.crooked(p, (s * (w / 2 - .0), -.05, 0), (s * (w / 2 - .035), at(top) + .075, top - .28), .038, .030, 7, .012)
        S.crooked(p, (s * (w / 2 + .055), at(.16) - .10, .15), (s * (w / 2 + .055), -.02, .17), .028, .024, 6, .008)
        S.lash(p, (s * (w / 2 + .03), at(.16), .16), (0, 1, 0), (0, lean / h, 1), .048, .026)
    post = (0, lean / h, 1)
    beams = ((top, .044, .16), (low + .02, .042, .14), (low + (top - low) * .50, .032, .20))
    for z, q, over in beams:
        dy = -.085 if z != beams[2][0] else -.095
        S.crooked(p, (-w / 2 - over, at(z) + dy, z), (w / 2 + over * .8, at(z) + dy, z + r.uniform(-.012, .012)), q, q * .88, 8, .006)
        for s in (-1, 1):
            S.lash(p, (s * (w / 2 - .06 * z / h), at(z) + dy / 2, z), (1, 0, 0), post, q, .045, tail=.16 if s > 0 or z > 1 else 0)
    y = lambda z: at(z) - .125
    z1 = top - .10                                      # the cloth starts under the beam, laced to it by a rod
    p.tube('timber', (-X - .05, y(z1), z1), (X + .05, y(z1), z1), .013, n=6)
    k = max(5, int(2 * X / .16))
    for i in range(k):
        x = -X + .05 + (2 * X - .10) * i / (k - 1)
        for d in (-.012, .012):
            S.bent(p, [(x + d, y(z1), z1), (x + d * 2, at(top) - .134, top), (x + d * .5, at(top) - .085, top + .050)], .0055, .0055, 3, 'bits', (1, .96, .88), lambda s, k: (.55 + s, .06 + .02 * k), False)
    zc = z1 - (z1 - low) * done
    n = 8
    wide = lambda z: X * (1 - .035 * sin(pi * (z1 - z) / (z1 - low)))
    for (za, zb, v0, v1, m, tone) in ((z1, zc, .0, .497, 3, 1.), (zc, low - .12, .503, .97, 4, .92)):
        for half in (-1, 1):                            # two pictures side by side, each half a metre of stripes wide or more
            q = [[((0 if half > 0 else -1) + j / (n // 2)) * wide(z) for j in range(n // 2 + 1)] for z in np.linspace(za, zb, m + 1)]
            zs = np.linspace(za, zb, m + 1)
            pts = np.array([[(x, y(z) + (.010 * sin(5 * x + 3 * z) if 0 < i < m else 0) + (.02 if z < low else 0), z) for x in q[i]] for i, z in enumerate(zs)])
            S.sheet(p, 'soft', pts, lambda i, j: S.cell('loom', (.0 if half > 0 else .5) + .5 * j / (n // 2), v0 + (v1 - v0) * i / m), np.full(3, tone))
    z = beams[2][0]                                     # the heddle beam carries a loop for each cord it lifts
    L = min(2 * X * .94, 1.3)
    S.bent(p, [(-L / 2, at(z) - .098, z), (0, at(z) - .098, z), (L / 2, at(z) - .098, z)], .046, .046, 7, 'bits', (1, .95, .84), lambda s, k: (.55 + .35 * k, .06 + s * .3), False)
    for z in (zc + .07, zc - .12, low + .16):           # the sword, the shed rod, the spacing rod
        p.tube('timber', (-X - .13, y(z) - .012, z), (X + r.uniform(.06, .16), y(z) - .014, z + r.uniform(-.01, .01)), .012, n=5)
    m = max(5, int(2 * X / .17))
    for i in range(m):                                  # a weight to each hank of warp
        x, z = -X + .06 + (2 * X - .12) * i / (m - 1), low - .20 - .025 * (i % 2) - r.uniform(0, .015)
        S.bent(p, [(x, y(low - .1) + .02, low - .06), (x, y(low - .1) + .022, z + .05)], .010, .006, 4, 'bits', (1, .95, .84), lambda s, k: (.55 + s, .06 + .03 * k), False)
        with p.at(x, y(low - .1) + .022, z, a=r.random() * 3):
            p.lathe('bits', [(0, -.075), (.030, -.066), (.043, -.030), (.036, .015), (.016, .050), (0, .056)], n=8, uv0=(.03 + .05 * i % .3, .04), w=.14, tint=(.86, .76, .68))
    p.solid(-w / 2 - .06, -.56, 0, w / 2 + .06, .02, h)
    return p


def hideframe(w=1.35, h=1.85):
    """A skin laced into a frame of poles to be scraped, leaning on the wall: a cord from each point of its edge, pulled till it is flat."""
    p = Piece(f'HideFrame-{int(w * 100)}-{int(h * 100)}')
    r = p.rng
    with p.at(0, -.42, 0, rx=-.19):
        for s in (-1, 1):
            S.crooked(p, (s * w / 2, 0, 0), (s * w / 2 * .96, 0, h + .12), .038, .030, 7, .014)
        for z in (.20, h - .06):
            S.crooked(p, (-w / 2 - .15, -.062, z), (w / 2 + .13, -.062, z + r.uniform(-.015, .015)), .034, .028, 7, .010)
            for s in (-1, 1):
                S.lash(p, (s * w / 2 * .98, -.031, z), (1, 0, 0), (0, 0, 1), .032, .034, tail=.13 if s > 0 else 0)
        c, b = (h + .14) / 2, (h - .26) / 2 - .10
        a = min(w / 2 - .13, b * .66)
        n = 8
        q = np.array([[((j / n - .5) * 2 * a * (1 + .02 * sin(i)), -.066 - .012 * cos(pi * (j / n - .5)) * sin(pi * i / 8) + .004 * sin(3 * i + 2 * j), c + b - 2 * b * i / 8) for j in range(n + 1)] for i in range(9)])
        S.sheet(p, 'soft', q, lambda i, j: S.cell('skin', j / n, i / 8), (1, .93, .84))
        edge = ((.03, .97), (.13, .90), (.32, .81), (.46, .81), (.42, .75), (.33, .66), (.285, .52), (.30, .40), (.355, .30), (.47, .20), (.44, .15), (.26, .09), (.07, .05))
        for i, (u, v) in enumerate(edge):
            for s in (-1, 1):
                x, z = s * u * 2 * a * .97, c - b + 2 * b * v
                if u > .2 and v > .13 and v < .84:      # to the post beside it
                    to = (s * (w / 2 * .98 - .034), -.035, z + (.05 if i % 2 else -.03))
                else:
                    zz = h - .06 if v > .5 else .20
                    to = (x * 1.12 + s * .03, -.092, zz + (-.03 if v > .5 else .03))
                S.bent(p, [(x, -.072, z), to], .0055, .0055, 3, 'bits', (1, .95, .84), lambda d, k: (.55 + d, .06 + .02 * k), False)
                if i % 2 == 0:
                    if to[1] == -.035:
                        S.ring(p, (s * w / 2 * .98, 0, to[2]), (1, 0, 0), (0, 1, 0), .036, .016, .008, 6)
                    else:
                        S.ring(p, (to[0], -.062, h - .06 if v > .5 else .20), (0, 1, 0), (0, 0, 1), .034, .016, .008, 6)
    p.solid(-w / 2 - .05, -.50, 0, w / 2 + .05, 0, h * .95)
    return p


def wheel(r=.52, lean=.20, y=-.34):
    """A cart wheel leaning on the wall: six felloes pegged end to end under an iron tyre, twelve spokes let into a turned hub bound with two hoops. One spoke
    in the older wheels has been changed."""
    p = Piece(f'Wheel-{int(r * 100)}-{int(lean * 100)}-{int(-y * 100)}')
    n, g = 24, p.rng
    with p.at(0, y, 0, rx=-lean):
        with p.at(0, 0, r + .008):
            a = [2 * pi * i / n for i in range(n + 1)]
            ro, ri, d = r - .010, r - .085, .034
            P = lambda q, t, yy: (q * cos(t), yy, q * sin(t))
            for i in range(n):
                A, B = a[i], a[i + 1]
                f = i // 4                              # which felloe it is of
                A_, B_ = A + (.010 if i % 4 == 0 else 0), B - (.010 if i % 4 == 3 else 0)
                s = lambda t: (.31 * f + t * r / 2 * 1.0)
                row = lambda k: 1 - (1.01 + .3 * (f % 2) + .28 * k) / 2
                tone = (.90 + .10 * (f % 3) / 2,) * 3
                for yy in (-d, d):
                    m = [P(ri + .010, A_, yy), P(ro, A_, yy), P(ro, B_, yy), P(ri + .010, B_, yy)]
                    uv = [(s(A), row(0)), (s(A), row(.5)), (s(B), row(.5)), (s(B), row(0))]
                    fl = np.cross(np.subtract(m[1], m[0]), np.subtract(m[2], m[0]))[1] * yy < 0
                    p.face('timber', m[::-1] if fl else m, uv=uv[::-1] if fl else uv, tint=tone)
                    m = [P(ri, A_, yy * .7), P(ri + .010, A_, yy), P(ri + .010, B_, yy), P(ri, B_, yy * .7)]
                    fl = np.cross(np.subtract(m[1], m[0]), np.subtract(m[2], m[0]))[1] * yy < 0
                    p.face('timber', m[::-1] if fl else m, uv=[(s(A), row(.9)), (s(A), row(1)), (s(B), row(1)), (s(B), row(.9))], tint=tone)
                m = [P(ri, A_, -d * .7), P(ri, A_, d * .7), P(ri, B_, d * .7), P(ri, B_, -d * .7)]
                fl = np.dot(np.cross(np.subtract(m[1], m[0]), np.subtract(m[2], m[0])), P(1, (A + B) / 2, 0)) > 0
                p.face('timber', m[::-1] if fl else m, uv=[(s(A), row(.6)), (s(A), row(.9)), (s(B), row(.9)), (s(B), row(.6))], tint=(.8, .8, .8))
                if i % 4 == 0:                          # the dark of the joint
                    m = [P(ri + .004, A - .012, -d + .006), P(ro, A - .012, -d + .006), P(ro, A + .012, -d + .006), P(ri + .004, A + .012, -d + .006)]
                    p.face('timber', m, uv=[(.1, .3)] * 4, tint=(.2, .16, .12), two=True)
            with p.at(rx=pi / 2):
                q = [(ro - .002, -d - .004), (r + .002, -d - .002), (r + .007, -d + .006), (r + .007, d - .006), (r + .002, d + .002), (ro - .002, d + .004)]
                p.lathe('bits', q, n=n, uv0=(.53, .55), w=.42, tint=(1, .96, .92))
                hub = [(.040, .118), (.062, .122), (.070, .112), (.076, .070), (.094, .045), (.100, 0), (.094, -.045), (.076, -.070), (.070, -.112), (.062, -.122), (.040, -.118)]
                p.lathe('timber', hub[::-1], n=12, uv0=(.1, .02), w=.13)
                for z in (.088, -.088):
                    p.lathe('bits', [(.074, z - .014), (.082, z - .011), (.082, z + .011), (.074, z + .014)], n=12, uv0=(.55, .7), w=.24)
                for z in (1, -1):                        # the eye, worn dark by its axle
                    ring = [(.041 * cos(t), .041 * sin(t), z * .112) for t in np.linspace(0, 2 * pi, 9)[:-1]]
                    p.face('bits', ring if z > 0 else ring[::-1], uv=[(.6, .6)] * 8, tint=(.18, .16, .14))
            new = g.randrange(12) if r > .5 else -1
            for i in range(12):
                t = 2 * pi * (i + .5) / 12
                u, v = np.array([cos(t), 0, sin(t)]), np.array([-sin(t), 0, cos(t)])
                dish = .018 * (-1) ** i
                S.bent(p, [u * .075 + (0, dish, 0), u * (r * .5), u * (ri + .012)], .023, .017, 6, tint=(1, 1, .96) if i == new else (.86 + .1 * g.random(),) * 3, caps=False)
                S.bent(p, [u * (ri - .012), u * (ri + .001)], .023, .023, 6, tint=(.7, .7, .7), caps=False)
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


def _mould(k):
    """The edge of a template, (height from its foot, width): the mouldings of this city's own walls, each drawn whole."""
    u = np.linspace(0, 1, 9)
    round_ = lambda z0, z1, a, b: [(z0 + (z1 - z0) * t, a + (b - a) * sin(pi * t)) for t in u]
    wave = lambda z0, z1, a, b: [(z0 + (z1 - z0) * t, a + (b - a) * (.5 - .5 * cos(pi * t))) for t in u]
    return ([(0, .30), (.05, .30), *wave(.06, .30, .29, .15), *wave(.32, .52, .15, .24), (.56, .24)],                 # a base: two waves
            [(0, .13), (.22, .15), *round_(.23, .33, .16, .235), (.34, .17), *wave(.36, .56, .17, .31), (.62, .31)],      # a ring under a cornice
            [(0, .27), (.07, .27), *round_(.08, .30, .25, .145), *round_(.31, .40, .22, .29), (.41, .20), (.60, .17)],     # a hollow and a roll
            [(0, .32), *wave(.02, .44, .32, .14), (.45, .19), (.50, .19)],                                              # a sloping foot
            [(0, .16), *round_(.02, .20, .16, .27), *round_(.21, .39, .16, .27), (.40, .18), (.64, .15)])[k % 5]            # two rolls


def templates(w=1.9, n=5):
    """A mason's templates: thin boards cut to each moulding, hung by a thong from a pegged rail, a stroke of red on each to say whose it is. Every stone in the
    house was marked from one."""
    p = Piece(f'Templates-{int(w * 100)}-{n}')
    r, z = p.rng, 1.98
    p.box('timber', -w / 2, -.040, z - .07, w / 2, 0, z + .08, .010, 'Y')
    for x in (-w / 2 + .10, w / 2 - .10):                # what nails it to the wall
        with p.at(x, -.040, z + .01, rx=pi / 2):
            p.lathe('bits', [(.020, 0), (.017, .008), (.0, .013)], n=7, uv0=(.55, .6), w=.08)
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n + r.uniform(-.02, .02)
        s = _mould(i)
        L, top, tip = s[-1][0], z - .13 - .05 * (i % 2), r.uniform(-.035, .035)
        S.bent(p, [(x, -.030, z - .005), (x, -.090, z + .004), (x, -.122, z + .028)], .013, .010, 6)
        with p.at(x, -.098, z + .018, ry=tip):
            t0 = -(z + .018 - top)
            for d in (-.020, .020):
                S.bent(p, [(0, 0, .006), (d * .8, .002, t0 * .5), (d, .004, t0 - .045)], .0048, .0048, 4, 'bits', (1, .95, .84), lambda a, k: (.55 + a, .06 + .02 * k), False)
            # one board, hung by its long straight edge; the moulding is cut along the other, so it is read as the stone will lie
            f, b = .011, 2 * r.random()
            tone = r.choice(((1, .96, .90), (.86, .80, .72), (.94, .90, .86)))
            s = [(za * .52 - L * .26, t0 - .07 - a) for za, a in s]
            uv = lambda x_, z_: (b + x_ / 2, .34 - .13 * (t0 - z_) / .42)
            for y, k in ((-f, 1), (f, -1)):
                for (xa, a), (xb, c) in zip(s, s[1:]):
                    m = [(xa, y, a), (xb, y, c), (xb, y, t0), (xa, y, t0)]
                    p.face('timber', m[::k], uv=[uv(v[0], v[2]) for v in m[::k]], tint=tone if k > 0 else (.6, .6, .6))
            q = [(s[-1][0], t0), (s[0][0], t0), *s]      # round its edge
            for (xa, za), (xb, zb) in zip(q, q[1:] + q[:1]):
                if hypot(xb - xa, zb - za) > .001:
                    p.face('timber', [(xa, f, za), (xa, -f, za), (xb, -f, zb), (xb, f, zb)][::-1], uv=[(b, .19), (b, .20), (b + hypot(xb - xa, zb - za) / 2, .20), (b + hypot(xb - xa, zb - za) / 2, .19)][::-1], tint=(.72, .66, .58))
            for g in range(1 + i % 3):                  # the family's strokes
                xx = -L * .22 + g * .026
                p.face('plaster', [(xx, -f - .0012, t0 - .062), (xx + .011, -f - .0012, t0 - .064), (xx + .013, -f - .0012, t0 - .016), (xx + .003, -f - .0012, t0 - .015)], tint=(.62, .20, .14))
    return p


def carving(panel='serpent', w=.82, h=1.62):
    """A slab half carved, stood on two timber bearers and wedged, a prop behind it, its chips below. The upper part is finished and the rest is only dressed:
    the drawing is scratched ahead of the chisel."""
    p = Piece(f'Carving-{panel}-{int(w * 100)}-{int(h * 100)}')
    r = p.rng
    for x in (-w / 2 + .02, w / 2 - .16):
        p.box('timber', x, -.80, 0, x + .14, -.02, .12, .018, 'z', jit=.006)
        for yy, sg in ((-.44, -1), (-.155, 1)):        # a pair of wedges to each bearer
            q = [(x + .02, yy), (x + .12, yy)]
            a, b = yy, yy + sg * .11
            m = [(x + .025, a, .118), (x + .115, a, .118), (x + .115, b, .118), (x + .025, b, .118)]
            t = [(x + .025, a, .185), (x + .115, a, .185)]
            f = lambda v, tint=(.95, .9, .82): p.face('timber', v if np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])) @ (np.mean(v, 0) - (x + .07, (a + b) / 2, .13)) > 0 else v[::-1], tint=tint)
            f([t[0], t[1], m[2], m[3]]); f([m[0], m[1], t[1], t[0]]); f([m[1], m[2], t[1]]); f([m[0], m[3], t[0]])
    with p.at(0, -.30, .12, rx=-.10):
        # the block as it was split: one face dressed, its edges knocked about
        p.box('slab', -w / 2, -.10, 0, w / 2, .10, h, .028, jit=.012, tint=(.96, .93, .88))
        for k in range(7):                              # bites along the arris that has still to be cleaned
            zz, s = h * (.05 + .05 * k + r.uniform(-.01, .01)), r.choice((-1, 1))
            with p.at(s * (w / 2 - .012), -.092, zz, a=.78 * s, ry=r.uniform(-.4, .4)):
                p.box('slab', -.018, -.012, -.030, .018, .012, .030, .008, tint=(1, .98, .94), jit=.006)
        px, py, pw, ph = PANELS[panel]
        s = (w - .14) / pw
        z1, z0 = h - .06, h * .42
        v = lambda z: 1 - (py + (z1 - z) / s) / 1024
        a, b = -(w - .14) / 2, (w - .14) / 2
        q = [(a, z0 + .10), (a + .22 * (b - a), z0 - .02), (a + .55 * (b - a), z0 + .07), (b, z0 - .05), (b, z1), (a, z1)]     # where the carver stopped
        p.face('relief', [(x, -.113, z) for x, z in q], uv=[((px + (x - a) / s) / 2048, v(z)) for x, z in q], tint=(.93, .88, .80))
        p.relief('relief', 'panel-' + panel, a + .02, b - .02, z0 + .10, z1 - .02, u0=px - a / s, v0=py + z1 / s, lift=.03, s=s, y=-.113, wrap=0, tall=1024, tint=(.93, .88, .80))
        for x in (a, b):                                # the border, set out to the foot with a scratched line
            p.face('timber', [(x - .003, -.1035, .10), (x + .003, -.1035, .10), (x + .003, -.1035, z0 - .06), (x - .003, -.1035, z0 - .06)], uv=[(.1, .3)] * 4, tint=(.30, .25, .20))
        for k in range(16):                             # tool strokes below, the way the point was driven
            x, zz = r.uniform(a + .03, b - .10), r.uniform(.12, z0 - .10)
            p.face('slab', [(x, -.1032, zz), (x + .010, -.1032, zz - .003), (x + .075, -.1032, zz + .045), (x + .068, -.1032, zz + .050)], tint=(.70, .66, .60))
    S.crooked(p, (.05, -.02, 0), (.02, -.115, h * .74), .036, .030, 7, .010)
    for i in range(16):
        c = r.uniform(.012, .05) if i > 3 else r.uniform(.05, .075)
        with p.at(r.uniform(-w / 2, w / 2), r.uniform(-.80, -.46), c * .28, a=r.random() * 6, rx=r.uniform(-.25, .25), ry=r.uniform(-.25, .25)):
            k = r.uniform(.55, .9)                      # a flake: thin, and thick on one side
            q = [(-c, -c * k * .6), (c * .5, -c * k), (c, c * .1), (c * .2, c * k)]
            top = [(x * .72, y_ * .72, c * (.30 if j < 2 else .46)) for j, (x, y_) in enumerate(q)]
            tone = r.choice(((1, .98, .94), (.90, .87, .82)))
            p.face('slab', top, tint=tone)
            for j in range(4):
                n_ = (j + 1) % 4
                p.face('slab', [(*q[j], -c * .28), (*q[n_], -c * .28), top[n_], top[j]], tint=tuple(v * .85 for v in tone))
    p.solid(-w / 2 - .02, -.52, 0, w / 2 + .02, 0, h + .1)
    return p


def trays(w=1.25, d=.58, rows=4, h=1.72):
    """A drying rack: two ladders of squared posts and pegged rungs, and slatted shelves with a raised lip that the air goes through."""
    p = Piece(f'Trays-{int(w * 100)}-{int(d * 100)}-{rows}')
    r, t = p.rng, .026
    for x in (-w / 2, w / 2):
        for y in (-d, -.05):
            p.box('timber', x - t, y - t, 0, x + t, y + t, h + (.05 if y < -.1 else 0), .008, 'z', taper=.003)
        for z in (.12, h - .06):
            p.box('timber', x - .016, -d - .055, z - .024, x + .016, .0, z + .024, .006)
    for i in range(rows):
        z = .34 + i * (h - .55) / (rows - 1)
        for y, s in ((-d, -1), (-.05, 1)):
            yy = y - s * .0
            p.box('timber', -w / 2 - .060, yy - .017, z - .058, w / 2 + .060, yy + .017, z - .008, .006)
            for x in (-w / 2 - .038, w / 2 + .038):    # the peg through each end
                p.box('timber', x - .007, yy - .013, z - .085, x + .007, yy + .013, z + .012, .002)
        n = max(5, int(d / .085))
        for k in range(n):                              # split slats, none quite straight
            y = -d + .035 + (d - .12) * k / (n - 1)
            a, b, wide = r.uniform(-.006, .006), r.uniform(-.006, .006), r.uniform(.020, .026)
            p.face('timber', [(-w / 2 + .03, y + a - wide, z), (w / 2 - .03, y + b - wide, z), (w / 2 - .03, y + b + wide, z), (-w / 2 + .03, y + a + wide, z)], tint=(1, .97, .9), turn=0)
            p.face('timber', [(-w / 2 + .03, y + a - wide, z - .010), (w / 2 - .03, y + b - wide, z - .010), (w / 2 - .03, y + b - wide, z), (-w / 2 + .03, y + a - wide, z)], tint=(.8, .76, .7))
            p.face('timber', [(-w / 2 + .03, y + a + wide, z - .010), (w / 2 - .03, y + b + wide, z - .010), (w / 2 - .03, y + b - wide, z - .010), (-w / 2 + .03, y + a - wide, z - .010)], tint=(.5, .48, .44))
        for y in (-d + .008, -.058):
            p.box('timber', -w / 2 + .026, y - .008, z - .004, w / 2 - .026, y + .008, z + .032, .004, 'xX')
        for x in (-w / 2 + .034, w / 2 - .034):
            p.box('timber', x - .008, -d + .02, z - .002, x + .008, -.07, z + .030, .004, 'yY')
        p.solid(-w / 2, -d, z - .03, w / 2, -.04, z)
        p.socket('shelf', 0, -d / 2 - .02, z, 0, w=w - .12, d=d - .12, h=(h - .55) / (rows - 1))
    p.solid(-w / 2 - .03, -d - .03, 0, w / 2 + .03, 0, .10)
    return p


def poles(n=6, L=2.7, w=.8):
    """Raft poles stood in a notched rail on the wall, their feet behind a kerb: each as crooked as it grew, shod with bronze where it meets the river bed."""
    p = Piece(f'Poles-{n}-{int(L * 100)}-{int(w * 100)}')
    r = p.rng
    p.box('timber', -w / 2, -.055, 1.40, w / 2, 0, 1.52, .010, 'Y')
    p.box('timber', -w / 2, -.36, 0, w / 2, -.28, .09, .014, 'z', jit=.004)
    for i in range(n + 1):                              # fingers of the rail between the poles
        x = -w / 2 + .02 + (w - .04) * i / n
        S.bent(p, [(x, -.05, 1.455), (x, -.13, 1.46), (x, -.18, 1.485)], .017, .012, 6)
    for i in range(n):
        x = -w / 2 + .02 + (w - .04) * (i + .5) / n
        k, stout = L * r.uniform(.70, 1), r.uniform(.80, 1.22)
        foot, slope = np.array([x + r.uniform(-.02, .02), -.225, .02]), (.225 - .095) / 1.46
        pts = [foot + (r.uniform(-.024, .024) * (1 if 0 < q < 1 else 1.6 * (q > 0)), slope * k * q * (1 if q < .6 else .92) + (r.uniform(-.004, .004) if 0 < q < 1 else 0), k * q) for q in (0, .28, .54, .78, 1)]
        pts[-1][1] = min(pts[-1][1], -.045)
        S.bent(p, pts, .026 * stout, .019 * stout, 7, tint=np.array((1, .97, .92)) * r.uniform(.62, 1))
        if i % 3 == 1:                                  # one grew with a fork, and is kept for lifting lines
            top = np.array(pts[-1])
            for s in (-1, 1):
                S.bent(p, [top - (0, 0, .03), top + (s * .035, -.004, .05), top + (s * .050, -.006, .15)], .015 * stout, .010, 5)
        if i % 2 == 0:
            with p.at(*pts[0] - (0, 0, .02), rx=-slope):
                p.lathe('bits', [(.012, 0), (.030 * stout, .035), (.033 * stout, .20), (.028 * stout, .215)], n=8, **BRONZE)
        else:                                           # a grip of cord where the hands go
            q = pts[2]
            S.bent(p, [q - (0, slope * .11, .11), q, q + (0, slope * .11, .11)], .027, .026, 7, 'bits', (1, .95, .84), lambda s, k: (.55 + .3 * k, .06 + s), False)
    p.solid(-w / 2, -.36, 0, w / 2, 0, L * .9)
    return p


def vat(r=.40, h=.92, lid=1):
    """A clay vat as wide as a person's arms, coil built: shoulders, a rolled lip, cord round its neck, bedded in a ring of split stones, with a battened plank
    lid or open to the brew."""
    p = Piece(f'Vat-{int(r * 100)}-{int(h * 100)}-{lid}')
    g, k, n = p.rng, 9, 20
    for i in range(k):
        with p.at((r - .055) * cos(2 * pi * i / k), (r - .055) * sin(2 * pi * i / k), 0, a=2 * pi * i / k + g.uniform(-.12, .12)):
            p.box('slab', -.075, -r * .32, 0, .070 + g.uniform(0, .015), r * .30, .11 + g.uniform(0, .06), .024, 'z', jit=.014, taper=.012, tint=(g.uniform(.76, .92),) * 3)
    prof = [(.66, .02), (.80, .12), (.93, .30), (1., .52), (.985, .68), (.90, .81), (.79, .88), (.765, .905), (.80, .925), (.875, .945), (.905, .965), (.89, .99), (.85, 1.0), (.80, .985), (.775, .95), (.76, .86)]
    t = 2 * pi * np.arange(n + 1) / n
    wob = lambda a, z: 1 + .010 * sin(2 * a + 3 * z) + .006 * sin(5 * a + 1)
    q = np.array([[(r * a * wob(x, b) * cos(x), r * a * wob(x, b) * sin(x), h * b + .004 * sin(3 * x) * (b > .9)) for x in t] for a, b in prof])
    run = np.r_[0, np.cumsum([hypot((b[0] - a[0]) * r, (b[1] - a[1]) * h) for a, b in zip(prof, prof[1:])])]
    soot = np.array([[[(.74, .66, .58)[c] * (.72 + .28 * min(1, b / .35)) * (1 - .10 * max(0, sin(3 * x + 1)) * (b < .8)) * (.42 if i > 13 else 1) for c in range(3)] for x in t] for i, (a, b) in enumerate(prof)])
    for a, b in ((0, 13), (12, 15)):                    # outside to the lip, then in: each its own half metre of the clay
        m = q[a:b + 1]
        if a:                                           # looks to the middle
            flip = m[:, ::-1]
            nn = [[np.array([-cos(t[n - j]), -sin(t[n - j]), .3]) / 1.044 for j in range(n + 1)] for _ in m]
            for i in range(len(m) - 1):
                for j in range(n):
                    at = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                    v = [flip[c] for c in at]
                    ok = np.cross(v[1] - v[0], v[2] - v[0]) @ nn[i][j] > 0
                    at = at if ok else at[::-1]
                    p.face('bits', [flip[c] for c in at], uv=[(.03 + .42 * c[1] / n, .04 + (run[a + c[0]] - run[a]) / 2) for c in at], normals=[nn[c[0]][c[1]] for c in at], tint=np.array([soot[a + c[0]][n - c[1]] for c in at]))
        else:
            S.grid(p, 'bits', m, lambda i, j: (.03 + .42 * j / n, .04 + .42 * run[i] / run[13]), soot[a:b + 1], shut=True)
    for d in (-.022, 0, .022):
        S.ring(p, (0, 0, h * .888 + d * .7), (1, 0, 0), (0, 1, 0), r * .795, .024, .012, 16)
    for a in (.4, .4 + pi):                              # two ears, pulled out of the clay
        u, v = np.array([cos(a), sin(a), 0]), np.array([-sin(a), cos(a), 0])
        S.bent(p, [u * r * .95 - v * r * .20 + (0, 0, h * .70), u * r * 1.10 - v * r * .13 + (0, 0, h * .72), u * r * 1.15 + (0, 0, h * .725), u * r * 1.10 + v * r * .13 + (0, 0, h * .72), u * r * .95 + v * r * .20 + (0, 0, h * .70)], .026, .026, 7, 'bits',
               (.74, .66, .58), lambda s, k: (.06 + .1 * k, .1 + .3 * s), False)
    if lid:
        m = 24
        edge = [(r * .90 * cos(2 * pi * i / m), r * .90 * sin(2 * pi * i / m)) for i in range(m)]
        cuts = [-r, -r * .52, -r * .02, r * .44, r]
        for c, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            q = _slice(edge, lo + .004, hi - .004)
            z = h + .036 + .003 * (c % 2)
            tone = (.86 + .05 * c % .14,) * 3
            p.face('timber', [(x, y, z) for x, y in q], turn=1, tint=tone)
            for (xa, ya), (xb, yb) in zip(q, q[1:] + q[:1]):
                L = hypot(xb - xa, yb - ya)
                if L > .003:
                    p.face('timber', [(xa, ya, h + .004), (xb, yb, h + .004), (xb, yb, z), (xa, ya, z)], uv=[(.1, .19), (.1 + L / 2, .19), (.1 + L / 2, .205), (.1, .205)], tint=(.72, .68, .62))
        for y in (-r * .42, r * .42):
            p.box('timber', -r * .74, y - .032, h + .034, r * .74, y + .032, h + .066, .008, 'z')
        S.bent(p, [(-.075, 0, h + .036), (-.055, 0, h + .085), (.055, 0, h + .085), (.075, 0, h + .036)], .015, .015, 7, 'bits', (1, .95, .84), lambda s, k: (.55 + s, .06 + .04 * k), False)
    else:
        n = 18
        p.face('bits', [(r * .765 * cos(2 * pi * i / n), r * .765 * sin(2 * pi * i / n), h * .865) for i in range(n)], uv=[(.25 + .15 * cos(2 * pi * i / n), .75 + .15 * sin(2 * pi * i / n)) for i in range(n)], tint=(.55, .42, .22))
    for a in (0, pi / 4):
        p.hull(0, 0, h / 2, r * 1.75, r * 1.75, h, a=a)
    return p


def quern(w=.72):
    """A saddle stone: one long boulder, flat above and round below, set sloping on two rough blocks. Years of the roller have worn its back to a hollow, high
    at the end where the grinder kneels and open at the foot, where the meal runs out over the lip."""
    p = Piece(f'Quern-{int(w * 100)}')
    r, a, b = p.rng, w / 2, w / 2 + .10
    for y, h in ((-b * .56, .27), (b * .52, .36)):       # what it rests on: two stones picked for their height, not squared
        with p.at(r.uniform(-.01, .01), y, 0, a=r.uniform(-.07, .07)):
            p.box('slab', -a * .74, -.105, 0, a * .74, .105, h, .034, 'zZ', jit=.020, taper=.030, tint=(.74, .70, .65))
    m, n = 12, 16
    q, c = np.zeros((m + 1, n + 1, 3)), np.ones((m + 1, n + 1, 3))
    for i in range(m + 1):
        t = 2 * i / m - 1                               # -1 the foot, 1 the head
        y = b * sin(t * pi / 2) ** 1 if abs(t) < 1 else b * t
        full = max(0, 1 - abs(y / (b * 1.02)) ** 3.2) ** .5
        hx = a * (.30 + .70 * full) * (1 + .03 * sin(5 * y + 1))
        top, deep = .47 + .10 * y / b - .035 * (1 - full), .165 * (.35 + .65 * full)
        for j in range(n + 1):
            k = j / n
            if k <= .5:                                 # over the back, from one rim to the other
                u = 1 - 4 * k
                dip = .062 * max(0, 1 - abs(u / .80) ** 2.4) * (min(1, (b - y) / (.45 * b)) if y > 0 else 1) * (full ** .5)
                q[i, j] = (hx * u, y, top - dip + .010 * (abs(u) > .8) * sin(7 * y + 2 * u))
                worn = dip > .012
                c[i, j] = (.99, .96, .90) if worn else (.84, .80, .74)
                if worn and y < -.25 * b and abs(u) < .6:
                    c[i, j] = (1.0, .93, .76)           # meal
            else:                                       # and round its belly
                e = pi * (k - .5) * 2
                q[i, j] = (-hx * cos(e) * (1 + .06 * sin(e)), y, top - deep * sin(e) ** .8 + .006 * sin(9 * y + 4 * e))
                c[i, j] = np.array((.80, .76, .70)) * (1 - .35 * sin(e))
    S.grid(p, 'slab', q, lambda i, j: ((q[i, j][1] + .6) / 3.657, .1 + (j / n) * (3.2 * a) / 3.657), c, shut=True)
    for i, s in ((0, -1), (m, 1)):
        o = q[i, :-1]
        f = np.cross(o[4] - o[0], o[10] - o[0])[1] * s > 0
        p.face('slab', o if f else o[::-1], tint=(.70, .66, .60))
    t = 2 * pi * np.arange(11) / 10
    L, y, z = a * 1.12, .10, .47 + .10 * .10 / b - .060   # the roller, longer than the stone is wide, so that a hand holds each end
    xs, rr = [-L, -L * .97, -L * .62, 0, L * .62, L * .97, L], [.020, .036, .044, .052, .044, .036, .020]
    tilt = lambda x: .05 * x
    S.grid(p, 'slab', np.array([[(x, y + tilt(x) + e * cos(v), z + .058 + e * sin(v)) for v in t] for x, e in zip(xs, rr)]), lambda i, j: (.2 + (xs[i] + L) / 3.657, .3 + .28 * j / 10 / 3.657), (.56, .53, .50), shut=True)
    for x, e, s in ((xs[0], rr[0], -1), (xs[-1], rr[-1], 1)):
        o = [(x, y + tilt(x) + e * cos(v), z + .058 + e * sin(v)) for v in t[:-1]]
        p.face('slab', o if s > 0 else o[::-1], tint=(.50, .47, .44))
    p.solid(-a, -b, 0, a, b, .55)
    return p


def hides(L=3.0, n=3, drop=.8, seed=1):
    """Skins thrown over a pole to smoke, no two of a size: each hangs doubled over it, its longer half to the front. The pole runs along x at z 0."""
    p = Piece(f'Hides-{int(L * 100)}-{n}-{int(drop * 100)}-{seed}')
    r = p.rng
    for i in range(n):
        c = -L / 2 + L * (i + .5) / n + r.uniform(-.05, .05)
        half = min(L / n * .47, .52)
        long = half * 2 * 1.5
        front = min(drop, long * r.uniform(.52, .60))
        back = min(drop * .9, long - front)
        tone, s = ((1., .92, .80), (.62, .72, .66), (1., .98, .90), (.44, .38, .36))[(i + seed + 0 * r.choice(range(4))) % 4], r.choice((-1, 1))      # raw, green, scraped and smoked black, turn about; the draw keeps every hide's shape as it was
        m, k, ph = 11, 8, r.uniform(0, 6.28)
        at = np.r_[np.linspace(-front, -.05, 5), 0, np.linspace(.05, back, 5)]
        q = np.zeros((m, k + 1, 3))
        dark = np.ones((m, k + 1, 3)) * tone
        for a, d in enumerate(at):
            low = max(0, abs(d) - .05)
            for j in range(k + 1):
                x = 2 * j / k - 1
                fold = sin(3.4 * x + ph) + .5 * sin(6.1 * x + ph * 2)
                y = (-1 if d < 0 else 1) * (.045 + .02 * min(1, low * 3)) if d else 0
                q[a, j] = (c + x * half * (1 - .05 * min(1, low * 2)), s * (y + .020 * fold * min(1, low * 2.2)), (.045 if d == 0 else .012) - low)
                dark[a, j] *= 1 - .16 * (1 - (fold + 1.5) / 3) * min(1, low * 3)
        S.sheet(p, 'soft', q, lambda a, j: S.cell('skin', j / k, (at[a] + front) / (front + back)), dark)
        for e in (-.62, .60):                           # tied, so that no draught takes it off the pole
            x = c + e * half + r.uniform(-.03, .03)
            S.ring(p, (x, 0, 0), (0, 1, 0), (0, 0, 1), .066, .014, .008, 8)
            p.tube('bits', (x, -.070, -.02), (x + r.uniform(-.02, .02), -.078, -r.uniform(.14, .22)), .006, n=3, caps=False, uvw=lambda u, v: (.75 + .02 * v, .1 + .3 * u))
    return p


def drape(w=.9, cloth='blanket-a', seed=0):
    """A woven cloth that keeps a place on the council's stone seats: from the floor's edge down the back, over the seat and a hand below it. y 0 is the edge."""
    p = Piece(f'Drape-{int(w * 100)}-{seed}')
    r, tone = np.random.default_rng(seed), ((.86, .50, .40), (1., .94, .84), (.56, .74, .68), (.90, .68, .42))[seed % 4]
    prof = [(.30, .014), (.10, .020), (-.045, .018), (-.066, -.03), (-.066, -.24), (-.075, -.42), (-.12, -.446), (-.28, -.440), (-.500, -.442), (-.528, -.48), (-.535, -.60), (-.530, -.74 - .05 * r.random())]
    d = np.r_[0, np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])]
    n, skew = 9, r.uniform(-.05, .05)
    q, c = np.zeros((len(prof), n + 1, 3)), np.ones((len(prof), n + 1, 3))
    for i, (y, z) in enumerate(prof):
        for j in range(n + 1):
            t = j / n - .5
            f = .5 + .3 * sin(13 * t + .5 * i + seed) + .2 * sin(29 * t - .4 * i + 2 * seed)      # it falls in folds of two sizes
            hang = i > 8
            q[i, j] = (t * w * (1 - .012 * max(0, i - 8)) + skew * d[i] + .012 * sin(2.1 * i + seed), y - (.018 + .016 * max(0, i - 8)) * f * (hang or i in (3, 4)) + .02 * sin(4 * t + seed) * (i in (0, 11)), z + (.020 * f if not hang else -.05 * (2 * t) ** 2 * (i == 11) + .02 * sin(7 * t + seed) * (i == 11)))
            c[i, j] *= 1 - .22 * (1 - f) * (1 if hang else .5)
    S.grid_part(p, q, 0, len(prof) - 1, lambda i, j: S.cell(cloth, j / n, 1 - d[i] / d[-1] * .97), c * np.array(tone), lambda i: i > 8)
    return p


def pad(r=.23, seed=0):
    """A round seat of plaited straw, coiled from the middle out and pressed by use."""
    p = Piece(f'Pad-{int(r * 100)}-{seed}')
    g = .055 + .012 * (seed % 2)
    n = 18
    rings = [(r * .97, 0), (r, g * .5), (r * .93, g), (r * .78, g * .90), (r * .62, g * .98), (r * .45, g * .84), (r * .26, g * .88), (.01, g * .74)]
    q = np.array([[(x * cos(2 * pi * j / n), x * sin(2 * pi * j / n), z + .003 * sin(3 * j + i)) for j in range(n + 1)] for i, (x, z) in enumerate(rings)])
    tone = np.array(((1, .97, .90), (.86, .80, .70), (1, .84, .66))[seed % 3])
    c = np.array([[tone * (.62 if i in (0, 3, 5) else 1) for j in range(n + 1)] for i in range(len(rings))])
    S.grid(p, 'soft', q, lambda i, j: S.cell('plait', (j % 6) / 6 if j < n else 1., .5 + .0625 * i), c, about=(0, 0, -.3))
    return p


def standard(kind=0):
    """The staff of one of the city's quarters, set in a cut stone: three carved blocks, one over another, that say who its people are, and a crest of plumes."""
    p = Piece(f'Standard-{kind}')
    r = p.rng
    red, jade, gold, blue, bone = (.44, .15, .11), (.15, .32, .27), (.58, .41, .19), (.18, .24, .32), (.84, .78, .66)
    tones = ((red, jade, gold), (jade, gold, red), (gold, red, blue), (blue, jade, red))[kind % 4]
    p.box('slab', -.21, -.21, 0, .21, .21, .16, .030, 'z', jit=.008)
    p.box('slab', -.14, -.14, .155, .14, .14, .30, .028, 'z', jit=.006, tint=(.90, .87, .82))
    S.crooked(p, (0, 0, .28), (0, 0, 2.62), .036, .030, 9, .008)
    for z in (.52, 1.46, 1.60):
        for k in range(3):
            S.ring(p, (0, 0, z + .022 * k), (1, 0, 0), (0, 1, 0), .036, .021, .009, 8, RED if k == 1 else (1, .95, .84))
    z = 1.68
    for b, (w, h) in enumerate(((.30, .22), (.36, .28), (.26, .20))):       # each block: a stepped frame round one sign, on both faces
        t = tones[b]
        p.box('timber', -w / 2, -.075, z, w / 2, .075, z + h, .016)
        for s in (-1, 1):
            y = s * .0765
            for k, (m, hh, tone) in enumerate(((.88, .84, bone), (.76, .70, t))):
                yy = y + s * .010 * k
                with p.at(0, yy, z + h / 2):
                    p.box('plaster', -w * m / 2, -.012, -h * hh / 2, w * m / 2, .012, h * hh / 2, .005, tint=tone)
            with p.at(0, y + s * .020, z + h / 2, rx=-s * pi / 2):
                sign = (kind + b) % 4
                dark, t = gold if t != gold else red, bone
                if sign == 0:                           # the sun: a boss and its rays
                    p.lathe('plaster', [(h * .16, 0), (h * .13, .014), (0, .022)], n=9, tint=t)
                    for a in range(8):
                        u = 2 * pi * a / 8
                        p.box('plaster', h * .21 * cos(u) - .010, h * .21 * sin(u) - .010, 0, h * .21 * cos(u) + .010, h * .21 * sin(u) + .010, .010, .002, 'z', tint=dark)
                elif sign == 1:                         # water: three steps going down
                    for a in range(3):
                        p.box('plaster', -w * .26 + a * w * .17, -h * .20, 0, -w * .26 + (a + 1) * w * .17, h * (.18 - .12 * a), .012, .003, 'z', tint=t if a != 1 else dark)
                elif sign == 2:                         # the eye
                    for x in (-1, 1):
                        with p.at(x * w * .15, 0, 0):
                            p.lathe('plaster', [(h * .15, 0), (h * .15, .008), (h * .09, .009), (h * .08, .018), (0, .022)], n=9, tint=t if x < 0 else dark)
                else:                                   # the tree: a stem and two arms
                    p.box('plaster', -.012, -h * .24, 0, .012, h * .24, .012, .003, 'z', tint=dark)
                    for x in (-1, 1):
                        for e, l in ((-.06, .28), (.06, .22), (.18, .14)):
                            p.box('plaster', min(x * .012, x * w * l), h * e, 0, max(x * .012, x * w * l), h * e + .020, .012, .003, 'z', tint=t)
        z += h + .012
    p.lathe('bits', [(.05, z - .01), (.075, z + .02), (.06, z + .06), (.03, z + .08), (0, z + .08)], n=9, uv0=(.55, .55), w=.3, tint=(.9, .8, .6))
    m = 11
    for i in range(m):                                  # plumes, spread in the plane of the blocks, the outer ones bowing over
        a = pi * (.10 + .80 * i / (m - 1))
        L = .52 * (.72 + .28 * sin(a)) * r.uniform(.94, 1.05)
        dx, dz = cos(a), sin(a)
        mid = np.array((dx * L * .5, r.uniform(-.02, .02), z + .05 + dz * L * .52))
        tip = np.array((dx * L * 1.05, r.uniform(-.04, .04), z + .05 + dz * L - .10 * dx * dx))
        base = np.array((dx * .035, 0, z + .04))
        out = np.array((-dz, 0, dx))
        tone = tones[i % 3]
        for y in (1, -1):
            v = [base - out * .006, mid - out * .026, tip - out * .012, tip + (tip - mid) * .10, tip + out * .012, mid + out * .026, base + out * .006]
            shade = [np.array(tone) * k for k in (.5, .85, 1.1, 1.2, 1.1, .85, .5)]
            p.face('plaster', v if y > 0 else v[::-1], tint=np.array(shade if y > 0 else shade[::-1]), normals=[(0, -.8 * y, .6)] * 7)
    for s in (-1, 1):                                   # and two streamers of the quarter's cloth
        q = np.array([[(s * (.15 + .03 * k) + (e - .5) * .085, .03 * sin(2.2 * k + s) - .02, 1.70 - .16 * k) for e in (0, .5, 1)] for k in range(6)])
        S.sheet(p, 'soft', q, lambda i, j: S.cell('blanket-a' if kind % 2 else 'blanket-b', .1 + .2 * j / 2, .55 + .089 * i), np.array(tones[0]) * .8 + .2)
    p.solid(-.21, -.21, 0, .21, .21, 2.6)
    return p


def cradle(seed=0):
    """A child's bed on rockers: a deep basket plaited on a frame of bent rods, a hood over its head, a small blanket."""
    p = Piece(f'Cradle-{seed}')
    L, W, z0, h = .84, .46, .20, .30
    for s in (-1, 1):                                   # the rockers, across it, with a post up each side
        y = s * L * .30
        S.bent(p, [(-.33, y, .085), (-.17, y, .032), (0, y, .020), (.17, y, .032), (.33, y, .085)], .020, .020, 6)
        for x in (-1, 1):
            S.bent(p, [(x * .15, y, .035), (x * .19, y, z0 + .06), (x * (W / 2 + .018), y, z0 + h + .05)], .016, .013, 6)
            S.ring(p, (x * (W / 2 + .010), y, z0 + h - .012), (1, 0, 0), (0, 0, 1), .024, .020, .008, 6)
    S.crooked(p, (0, -L * .30, .10), (0, L * .30, .10), .014, .014, 5, .003)
    n, oval = 18, lambda k, a, z: np.array((k * W / 2 * np.sign(cos(a)) * abs(cos(a)) ** .75, k * L / 2 * np.sign(sin(a)) * abs(sin(a)) ** .75, z))
    ang = [2 * pi * j / n for j in range(n + 1)]
    for inside in (0, 1):
        g = .014 * inside
        rows = [(.80 - g, z0 + g), (.92 - g, z0 + h * .45), (1 - g * 1.5, z0 + h)]
        q = np.array([[oval(k, a, z) for a in ang] for k, z in rows])
        f = lambda i, j: (j * (W + L) * 1.5 / n / 3.657 * 2.2, .1 + i * .10)
        dark = np.array([[(.62 if inside else (.80, .92, 1.)[i],) * 3 for j in range(n + 1)] for i in range(3)])
        if inside:
            q = q[::-1]
            S.grid(p, 'mat', q, f, dark[::-1], shut=True, about=(0, 0, 9.))
        else:
            S.grid(p, 'mat', q, f, dark, shut=True)
    e = [tuple(oval(1.0, a, z0 + h + .004)) for a in ang]
    S.bent(p, e[:n // 2 + 1], .016, .016, 5)
    S.bent(p, e[n // 2:], .016, .016, 5)
    hood = np.array([[(W / 2 * 1.0 * cos(pi * j / 8), L / 2 * k, z0 + h + .30 * s * sin(pi * j / 8)) for j in range(9)] for k, s in ((.30, 1.), (.62, .96), (.88, .70), (1.0, .06))])
    S.grid_part(p, hood, 0, 3, lambda i, j: (.1 + .055 * j, .55 + .08 * i), np.full(3, .95), None, 'mat')
    S.bent(p, [tuple(v) for v in hood[0]], .014, .014, 5)
    q = np.array([[(x * W * .43, L * (-.42 + .62 * i / 5), z0 + h * .62 + .055 * (1 - (abs(x)) ** 2.5) + .012 * sin(5 * i + 4 * x + seed) - .05 * (i == 0)) for x in np.linspace(-1, 1, 7)] for i in range(6)])
    S.grid(p, 'soft', q, lambda i, j: S.cell('blanket-a' if seed % 2 else 'blanket-b', j / 6, 1 - .55 * i / 5), (1, .97, .92), about=(0, 0, -5))
    S.cushion(p, .30, .17, .07, (0, L * .31, z0 + h * .60), .05, 'blanket-b', (1, .98, .95))
    p.solid(-.30, -L / 2, 0, .30, L / 2, z0 + h)
    return p


def hangboards(w=1.05, n=2, seed=0):
    """Two boards hung on cords from pegs in the wall, with the household's folded weaving on them, which is what it sells or sleeps in."""
    p = Piece(f'Hangboards-{int(w * 100)}-{n}-{seed}')
    r = p.rng
    d, zs = .30, [1.18 + .44 * i for i in range(n)]
    top = zs[-1] + .56
    for s in (-1, 1):
        x = s * (w / 2 - .07)
        S.bent(p, [(x, .0, top - .02), (x, -.09, top), (x, -.13, top + .03)], .018, .013, 6)
        for y in (-.02, -d + .02):
            S.bent(p, [(x, -.075, top + .012), (x, y * .8 - .01, zs[-1] + .03), (x, y, zs[0] - .05)], .008, .008, 4, 'bits', (1, .95, .84), lambda a, k: (.55 + a * .3, .06 + .03 * k), False)
            for z in zs:
                with p.at(x, y, z - .040):              # the knot that holds the board up
                    p.lathe('bits', [(0, -.022), (.020, 0), (0, .022)], n=5, uv0=(.75, .1), w=.06)
    for i, z in enumerate(zs):
        p.box('timber', -w / 2, -d, z - .024, w / 2, 0, z, .006, jit=.003)
        x = -w / 2 + .12
        while x + .30 < w / 2 - .06:
            ww = r.uniform(.28, .36)
            k = r.randint(2, 4)
            S.folded(p, ww, .23, .034, k, (x + ww / 2, -d / 2, z), r.uniform(-.06, .06), r.choice(('blanket-a', 'blanket-b')), r.choice(((1, 1, 1), (.80, .56, .46), (.50, .72, .68), (.94, .70, .40), (.52, .56, .68))))
            x += ww + r.uniform(.03, .10)
    return p


def gourds(w=1.4, n=9, seed=0):
    """Sap as it is sold: gourds dried whole, filled, stopped with a plug of wax and hung in cord from a pole till they are wanted. The colour of the binding says which tree."""
    p = Piece(f'Gourds-{int(w * 100)}-{n}-{seed}')
    r, z = p.rng, 1.98
    S.crooked(p, (-w / 2, -.15, z), (w / 2, -.15, z + r.uniform(-.012, .012)), .026, .021, 7, .008)
    for x in (-w / 2 + .10, w / 2 - .10):
        S.bent(p, [(x, 0, z - .06), (x, -.13, z - .045), (x, -.19, z - .02), (x, -.21, z + .025)], .019, .014, 6)
        S.ring(p, (x, -.15, z - .010), (0, 1, 0), (0, 0, 1), .034, .022, .009, 7, squash=1.2)
    for i in range(n):
        x = -w / 2 + .17 + (w - .34) * i / (n - 1) + r.uniform(-.015, .015)
        k, long = r.uniform(.80, 1.15), r.uniform(.10, .46) if i % 2 else r.uniform(.08, .20)
        low = z - long - .34 * k
        tone = r.choice(((.80, .58, .34), (.66, .44, .24), (.88, .70, .44), (.56, .36, .20)))
        bind = r.choice((RED, JADE, (1, .95, .84)))
        with p.at(x, -.15, low, a=r.random() * 6, rx=r.uniform(-.06, .06)):
            q = [(0, 0), (.050, .010), (.086, .062), (.082, .110), (.036, .178), (.031, .198), (.045, .236), (.030, .280), (.016, .312)]
            p.lathe('bits', [(a * k, b * k) for a, b in q], n=8, uv0=(.03, .04), w=.42, tint=tone)
            p.lathe('plaster', [(.020 * k, .305 * k), (.023 * k, .318 * k), (.019 * k, .336 * k), (0, .340 * k)], n=5, tint=(.40, .13, .08))
            S.ring(p, (0, 0, .186 * k), (1, 0, 0), (0, 1, 0), .031 * k, .026, .007, 6, bind)
        for s in (-1, 1):
            S.bent(p, [(x + s * .030 * k, -.15, low + .190 * k), (x + s * .020, -.15, low + .30 * k), (x + s * .003, -.15, z + .012)], .0055, .0055, 3, 'bits', bind, lambda a, k: (.55 + a, .06 + .03 * k), False)
    return p


def net(w=1.7, h=1.35, seed=0):
    """A landing net spread on pegs to dry, weighted with clay rings and mended in a lighter cord."""
    p = Piece(f'Net-{int(w * 100)}-{int(h * 100)}-{seed}')
    r, z, m, n = p.rng, 2.02, 13, 7
    pegs = [-w / 2 + .06, -w * .17, w * .19, w / 2 - .06]
    for x in pegs:
        S.bent(p, [(x, 0, z - .03), (x, -.10, z - .01), (x, -.13, z + .03)], .017, .012, 6)

    def at(u, v):                                       # it sags between the pegs and gathers as it falls
        x = -w / 2 + .06 + (w - .12) * u
        near = min(abs(x - q) for q in pegs)
        sag = .16 * min(1, near / (w * .17)) ** 1.5
        g = 1 - .18 * v - .06 * sin(pi * v)
        return np.array((x * g + .012 * sin(9 * v + 5 * u), -.045 - .030 * v - .028 * sin(11 * u + 2 * v) * (.3 + v), z - .01 - sag * (1 - .55 * v) - (h - .10 * sin(5 * u + seed)) * v))
    cord = lambda a, k: (.55 + a, .06 + .03 * k)
    for d in (-1, 1):                                   # the meshes: two sets of cords leaning opposite ways
        for i in range(-n, m + 1):
            q = [(i + (j if d > 0 else n - j), j) for j in range(n + 1)]
            q = [at(a / m, b / n) for a, b in q if 0 <= a <= m]
            if len(q) > 1:
                S.bent(p, q, .0042, .0042, 3, 'bits', (1, .93, .78) if r.random() > .15 else (1.0, .99, .95), cord, False)
    for v, th in ((0, .009), (1, .010)):
        S.bent(p, [at(i / 12, v) for i in range(13)], th, th, 5, 'bits', (.94, .84, .66), cord, False)
    for i in range(9):
        a = at((i + .5) / 9, 1)
        with p.at(*(a - (0, 0, .036)), a=r.random() * 3, rx=pi / 2 + r.uniform(-.3, .3)):
            p.lathe('bits', [(.013, -.014), (.032, -.012), (.036, 0), (.032, .012), (.013, .014)], n=9, uv0=(.03, .04), w=.2, tint=(.74, .56, .44))
    return p


def merge(p, q, at=(0, 0, 0), a=0., scale=1.):
    """Another piece's faces, turned about z and set down in this one."""
    R = np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]])
    for m, faces in q.tri.items():
        p.tri.setdefault(m, []).extend(((v * scale) @ R + at, uv, n @ R, k) for v, uv, n, k in faces)


def still(w=1.75):
    """The sap still. A round-bellied boiler sits in a stone fire stand with its mouth to the room; a domed head luted on with clay carries the steam down a long
    beak to a jar standing in a tub, with a cloth round the joint."""
    p = Piece(f'Still-{int(w * 100)}')
    r, X, Y = p.rng, -w / 2 + .42, -.44
    for i in range(9):                                  # the stand: rough stones in a ring, open at the front
        t = -pi / 2 + .42 + (2 * pi - .84) * i / 8
        with p.at(X + .31 * cos(t), Y + .31 * sin(t), 0, a=t + pi / 2):
            p.box('slab', -.115, -.085, 0, .115, .085, .30 + r.uniform(-.015, .015), .022, 'z', jit=.014)
    for s in (-1, 1):
        with p.at(X + s * .06, Y - .29, .27, a=s * .1):
            p.box('slab', -.17 if s < 0 else -.02, -.09, 0, .02 if s < 0 else .17, .09, .10, .016, '', jit=.010)
    p.lathe('bits', [(0, .02), (.24, .02)], n=10, uv0=(.03, .04), w=.4, tint=(.10, .08, .07))
    with p.at(X, Y, 0):
        p.lathe('bits', [(.20, .26), (.325, .40), (.37, .56), (.345, .72), (.25, .86), (.205, .92), (.235, .955), (.21, .97)], n=18, **dict(CLAY, tint=(.62, .44, .34)))
        p.lathe('bits', [(.225, .925), (.245, .955), (.225, .985)], n=16, uv0=(.03, .04), w=.4, tint=(.92, .88, .80))
        p.lathe('bits', [(.200, .97), (.225, 1.06), (.205, 1.19), (.130, 1.29), (.045, 1.33), (.050, 1.37), (0, 1.39)], n=16, **BRONZE)
        for s in (-1, 1):
            S.bent(p, [(s * .345, 0, .72), (s * .42, 0, .75), (s * .43, 0, .66), (s * .36, 0, .61)], .020, .018, 6, 'bits', (.62, .44, .34), lambda s, k: (.03 + s * .4, .04 + .03 * k))
    jar = w / 2 - .27
    S.bent(p, [(X + .12, Y, 1.23), (X + .32, Y, 1.27), (X + .58, Y, 1.13), (jar - .14, Y, .80), (jar - .01, Y, .60), (jar, Y, .50)], .055, .024, 9, 'bits', (1, 1, 1), lambda s, k: (.03 + s * .5, .55 + .02 * k))
    S.bent(p, [(X + .62, Y, 0), (X + .61, Y, .55), (X + .605, Y, 1.05)], .028, .022, 7)      # a forked prop takes the beak's weight
    for s in (-1, 1):
        S.bent(p, [(X + .605, Y, 1.02), (X + .605, Y + s * .06, 1.08), (X + .60, Y + s * .075, 1.17)], .018, .011, 5)
    with p.at(jar, Y, 0):
        p.lathe('timber', [(.235, 0), (.250, .24), (.232, .24), (.222, .16), (0, .16)], n=14)
        for z in (.05, .19):
            S.ring(p, (0, 0, z), (1, 0, 0), (0, 1, 0), .243, .024, .008, 14)
        p.lathe('bits', [(.10, .12), (.165, .24), (.170, .33), (.115, .44), (.070, .48), (.088, .52), (.070, .53)], n=14, **CLAY)
        p.lathe('bits', [(.092, .455), (.080, .50), (.052, .56), (.034, .60)], n=10, uv0=(.75, .1), w=.2, tint=(.92, .84, .70))
    for i in range(6):                                  # small wood ready by its mouth
        a = r.uniform(-.25, .25)
        S.bent(p, [(X + .42 + .035 * i - .02, Y - .30 + .02 * (i % 2), .03 + .045 * (i % 3)), (X + .46 + .035 * i + a * .3, Y + .16, .035 + .045 * (i % 3))], .021, .017, 5)
    p.solid(-w / 2, -.84, 0, w / 2, -.06, 1.0)
    return p


def cart(L=2.3, load=1):
    """A small two-wheeled road cart run in under cover, its shafts down on the floor: plank bed, stake sides, lashed axle, a rolled cover and cord inside."""
    p = Piece(f'Cart-{int(L * 100)}-{load}')
    r, R, Y = p.rng, .44, -.62
    cx, tilt = L * .20, .13
    z = lambda x: .50 + (x - cx) * tilt                 # the bed slopes down to its shafts
    for s in (-1, 1):
        merge(p, wheel(R, 0., 0.), (cx, Y + s * .50, 0))
        S.crooked(p, (-L / 2, Y + s * .27, .04), (L / 2 - .06, Y + s * .33, z(L / 2 - .06) - .03), .036, .044, 7, .008)      # one pole is shaft and side beam both
        S.lash(p, (cx, Y + s * .315, z(cx) - .05), (1, 0, 0), (0, 1, 0), .046, .040)
    S.bent(p, [(cx, Y - .56, R + .008), (cx, Y, R + .008), (cx, Y + .56, R + .008)], .036, .036, 8)
    a, b, n = -L * .16, L / 2, 6
    for i in range(n):                                  # planks across
        x0, x1 = a + (b - a) * i / n + .006, a + (b - a) * (i + 1) / n - .006
        with p.at((x0 + x1) / 2, Y, z((x0 + x1) / 2) + .012, ry=-tilt):
            p.box('timber', -(x1 - x0) / 2, -.41, 0, (x1 - x0) / 2, .41, .030, .006, '', jit=.004)
    for s in (-1, 1):
        for i in range(4):
            x = a + .06 + (b - a - .12) * i / 3
            S.bent(p, [(x, Y + s * .385, z(x)), (x + .01, Y + s * .41, z(x) + .42 + r.uniform(-.03, .05))], .019, .014, 6)
        for h in (.16, .33):
            S.crooked(p, (a - .02, Y + s * (.375 + h * .05), z(a) + h), (b + .02, Y + s * (.375 + h * .05), z(b) + h), .017, .015, 6, .010)
    S.crooked(p, (b - .04, Y - .42, z(b) + .33), (b - .04, Y + .42, z(b) + .33), .017, .016, 6, .008)
    S.crooked(p, (-L / 2 + .16, Y - .36, .075), (-L / 2 + .16, Y + .36, .075), .024, .022, 7, .008)           # the yoke bar
    for s in (-1, 1):
        S.lash(p, (-L / 2 + .16, Y + s * .275, .065), (1, 0, 0), (0, 1, 0), .038, .028, tail=.0)
    if load:
        for i, (x, rad, tone) in enumerate(((a + .30, .115, (.80, .62, .42)), (a + .52, .095, (.66, .56, .42)))):
            q = [(x + .02, Y - .36, z(x) + .05 + rad), (x, Y, z(x) + .042 + rad), (x + .03, Y + .36, z(x) + .05 + rad)]
            S.bent(p, q, rad, rad * .96, 10, 'soft', tone, lambda s, k: S.cell('blanket-b', .1 + s, .06 * k))
            for t in (-.2, .2):
                S.ring(p, (x + .01, Y + t, z(x) + .045 + rad), (1, 0, 0), (0, 0, 1), rad + .004, .018, .008, 10)
    p.solid(-L * .20, -1.2, 0, L / 2, -.04, .95)
    p.solid(-L / 2, -1.0, 0, -L * .20, -.25, .35)
    return p


def spoking(r0=.50):
    """A wheel in the making: the hub pegged down on a sawn stump, twelve spokes driven in, the first three felloes tried on; chips and split billets below."""
    p = Piece(f'Spoking-{int(r0 * 100)}')
    r, Y = p.rng, -r0 - .10
    with p.at(0, Y, 0):
        S.bent(p, [(0, 0, 0), (.006, 0, .10), (0, .004, .30), (0, 0, .485)], .262, .215, 13, tint=(.80, .72, .64))
        p.lathe('timber', [(.070, .485), (.080, .56), (.100, .61), (.100, .66), (.080, .71), (.070, .77), (.030, .775), (.028, .72)], n=12, tint=(1, .94, .84))
        for i in range(12):
            t = 2 * pi * i / 12
            c, s = cos(t), sin(t)
            S.bent(p, [(.085 * c, .085 * s, .635), (.26 * c, .26 * s, .635), ((r0 - .05) * c, (r0 - .05) * s, .635 + r.uniform(-.004, .004))], .022, .015, 6, tint=(1, .94, .84))
        for f in range(3):
            t0, t1 = 2 * pi * f / 6 + .03, 2 * pi * (f + 1) / 6 - .03
            m = 5
            A = [t0 + (t1 - t0) * i / m for i in range(m + 1)]
            q = lambda t, R, zz: (R * cos(t), R * sin(t), zz)
            for i in range(m):
                u, v, ri, ro = A[i], A[i + 1], r0 - .075, r0
                for a, b, c, d in ((q(u, ri, .67), q(u, ro, .67), q(v, ro, .67), q(v, ri, .67)), (q(u, ro, .60), q(v, ro, .60), q(v, ro, .67), q(u, ro, .67)),
                                   (q(v, ri, .60), q(u, ri, .60), q(u, ri, .67), q(v, ri, .67)), (q(v, ri, .60), q(v, ro, .60), q(u, ro, .60), q(u, ri, .60))):
                    p.face('timber', [a, b, c, d], tint=(1, .93, .82))
            for t, fl in ((t0, 1), (t1, -1)):
                e = [q(t, r0 - .075, .60), q(t, r0, .60), q(t, r0, .67), q(t, r0 - .075, .67)]
                p.face('timber', e[::fl], tint=(.8, .72, .6))
    for i in range(16):                                 # chips where the adze has been
        t, d = r.random() * 2 * pi, r.uniform(.27, .52)
        with p.at(d * cos(t), Y + d * sin(t), .004, a=r.random() * 6, rx=r.uniform(-.2, .2)):
            k = r.uniform(.018, .04)
            p.face('timber', [(-k, -k * .5, .004), (k, -k * .4, .008), (k * .7, k * .5, .012), (-k * .8, k * .4, .006)], tint=(1, .92, .78), two=True)
    p.solid(-r0, Y - r0, .55, r0, Y + r0, .72)
    p.solid(-.25, Y - .25, 0, .25, Y + .25, .55)
    return p


def flakes(w=2.2, d=1.6, n=46, seed=0):
    """Stone chips where a mason has stood: thickest near the middle, thin flakes with one thick side, a few lumps."""
    p = Piece(f'Flakes-{int(w * 100)}-{int(d * 100)}-{n}-{seed}')
    r = p.rng
    for i in range(n):
        t, k = r.uniform(0, 2 * pi), .50 + .5 * r.random() ** 1.7
        c = r.uniform(.08, .125) if i < n // 8 else r.uniform(.028, .065)
        with p.at(k * w / 2 * cos(t), k * d / 2 * sin(t), c * .14, a=r.uniform(0, 6.28), rx=r.uniform(-.10, .10), ry=r.uniform(-.10, .10)):
            e = r.uniform(.55, .95)
            q = [(-c, -c * e * .6), (c * .5, -c * e), (c, c * .1), (c * .2, c * e)]
            top = [(x * .7, y * .7, c * (.28 if j < 2 else .5)) for j, (x, y) in enumerate(q)]
            tone = ((1, .97, .90), (.84, .80, .72), (.94, .86, .74))[i % 3]
            p.face('plaster', top, tint=tone)
            for j in range(4):
                m = (j + 1) % 4
                p.face('plaster', [(*q[j], -c * .26), (*q[m], -c * .26), top[m], top[j]], tint=tuple(v * .84 for v in tone))
    return p


def planks(w=1.2, h=2.2, n=7, seed=0):
    """Sawn boards and split billets stood up to season against the wall, each its own width and length, a rail across to keep them from walking."""
    p = Piece(f'Planks-{int(w * 100)}-{int(h * 100)}-{n}-{seed}')
    r, x = p.rng, -w / 2
    for i in range(n):
        q = w / n * r.uniform(.78, 1.05)
        k, lean = h * r.uniform(.66, 1), r.uniform(.10, .17)
        with p.at(x + q / 2, -.045 - lean * k - .05 * (i % 2), 0, rx=-lean, a=r.uniform(-.03, .03)):
            if i % 3 == 2:                              # split, with the bark left on one side
                S.bent(p, [(0, 0, .0), (r.uniform(-.02, .02), .005, k * .5), (r.uniform(-.02, .02), 0, k)], q * .34, q * .27, 7, tint=(.62, .54, .46))
            else:
                p.box('timber', -q / 2 + .006, -.018, 0, q / 2 - .006, .018, k, .005, '', jit=.006, tint=(r.uniform(.80, 1), r.uniform(.78, .92), r.uniform(.66, .80)))
        x += w / n
    for s in (-1, 1):                                   # two brackets pegged to the wall, each with a stay, and the rail lashed on their ends
        q = s * (w / 2 + .055)
        p.box('timber', q - .05, -.035, .74, q + .05, 0, 1.12, .008, '', jit=.004)
        S.bent(p, [(q, -.02, 1.03), (q, -.40, 1.05)], .030, .026, 7)
        S.bent(p, [(q, -.03, .78), (q, -.29, 1.02)], .022, .020, 6)
        S.lash(p, (q, -.36, 1.055), (0, 1, 0), (0, 0, 1), .030, .028, tail=.08 if s > 0 else 0)
    S.crooked(p, (-w / 2 - .13, -.36, 1.10), (w / 2 + .13, -.36, 1.105), .026, .023, 7, .010)
    p.solid(-w / 2, -.42, 0, w / 2, 0, h * .8)
    return p


def fruitbin(w=1.1, kind=0):
    """A slatted bin heaped with one kind of fruit, too many to count and none to take: what may be taken lies on the slab."""
    p = Piece(f'Fruitbin-{int(w * 100)}-{kind}')
    r, d, h = p.rng, .62, .52
    for sx in (-1, 1):
        for y in (-d + .03, -.05):
            S.bent(p, [(sx * (w / 2 - .035), y, 0), (sx * (w / 2 - .03), y, h + .06)], .028, .023, 7)
    for i in range(4):
        z = .05 + i * .125
        p.box('timber', -w / 2, -d - .012, z, w / 2, -d + .012, z + .098, .006, '', jit=.005)
        for sx in (-1, 1):
            p.box('timber', sx * w / 2 - .011, -d + .02, z, sx * w / 2 + .011, -.02, z + .098, .006, '', jit=.005)
    p.face('timber', [(-w / 2, -d, h * .72), (w / 2, -d, h * .72), (w / 2, -.02, h * .80), (-w / 2, -.02, h * .80)], tint=(.16, .11, .08))
    size, tones, tall = ((.062, ((.86, .42, .16), (.92, .56, .20), (.74, .30, .14)), .95), (.050, ((.46, .60, .24), (.58, .66, .28), (.38, .48, .22)), 1.45), (.080, ((.62, .24, .22), (.50, .18, .22), (.72, .34, .24)), .85))[kind % 3]
    nx, ny = int((w - .10) / (size * 1.75)), int((d - .10) / (size * 1.75))
    for lay in range(2):
        for i in range(nx - lay * 2):
            for j in range(ny - lay * 2):
                x = -w / 2 + .05 + size + (i + lay + .5 * (j % 2) * .8) * (w - .12 - 2 * size) / max(nx - 1, 1)
                y = -d + .06 + size + (j + lay) * (d - .12 - 2 * size) / max(ny - 1, 1)
                if abs(x) > w / 2 - size - .02:
                    continue
                heap = .10 * (1 - (2 * x / w) ** 2) + .05 * (y + d) / d
                k = size * r.uniform(.70, 1.16)
                with p.at(x + r.uniform(-.018, .018), y + r.uniform(-.018, .018), h * .74 + heap + lay * size * 1.25 + r.uniform(-.014, .014), a=r.random() * 6, rx=r.uniform(-.7, .7)):
                    p.lathe('plaster', [(k * .72, -k * .60 * tall), (k * .98, -k * .10), (k * .90, k * .42 * tall), (k * .50, k * .78 * tall), (.004, k * .80 * tall)], n=8, tint=tuple(v * r.uniform(.72, 1.08) for v in r.choice(tones)))
                    if r.random() < .30:                # its stalk, and a leaf left on
                        p.tube('timber', (0, 0, k * .74 * tall), (.006, .004, k * .74 * tall + .026), .004, n=3, caps=False, tint=(.5, .42, .28))
                        a, l = r.uniform(0, 6.28), r.uniform(.05, .08)
                        u, v, z = np.array((cos(a), sin(a), 0)), np.array((-sin(a), cos(a), 0)) * l * .30, np.array((0, 0, k * .74 * tall + .020))
                        p.face('plaster', [z, z + u * l * .5 - v + (0, 0, .012), z + u * l, z + u * l * .5 + v + (0, 0, .012)], tint=(.24, .34, .14), two=True)
    p.solid(-w / 2, -d, 0, w / 2, 0, h + .12)
    return p


def banker(w=1.25):
    """A block on the mason's banker: one half dressed to the line, the other as it left the quarry, up on timbers with a finished stone and the waste below."""
    p = Piece(f'Banker-{int(w * 100)}')
    r, Y = p.rng, -.42
    for x in (-w / 2 + .10, w / 2 - .30):
        p.box('timber', x, Y - .33, 0, x + .20, Y + .33, .20, .014, 'z', jit=.008)
        p.box('timber', x + .01, Y - .31, .20, x + .19, Y + .31, .38, .014, '', jit=.010)
    p.box('slab', -w / 2, Y - .28, .38, .06, Y + .28, .86, .010, '>')                       # the half that is done
    m, X = 5, np.linspace(.06, w / 2, 6)
    ring = [(-.30, .38), (-.33, .55), (-.31, .74), (-.24, .90), (0, .93), (.24, .90), (.32, .72), (.32, .52), (.30, .38)]
    g = [[np.array((x + (r.uniform(-.02, .02) if 0 < i < m else 0), Y + a * (1 + (r.uniform(-.05, .07) if i else -.06)), b + (r.uniform(-.02, .03) if .4 < b else 0))) for a, b in ring] for i, x in enumerate(X)]
    for i in range(m):
        for j in range(len(ring) - 1):
            q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):                          # broken faces, each its own plane
                p.face('slab', list(t), tint=(r.uniform(.74, .92),) * 3)
    for e, o in ((g[-1], 1), (g[0], -1)):
        c = np.mean(e, 0)
        for j in range(len(ring) - 1):
            t = [c, e[j], e[j + 1]]
            p.face('slab', t if o > 0 else t[::-1], tint=(.8, .8, .8))
    for i in range(3):                                  # the waste
        with p.at(r.uniform(-.3, .4), Y - .28 - r.uniform(.0, .10), 0, a=r.random() * 3):
            k = r.uniform(.05, .09)
            p.box('slab', -k, -k * .7, 0, k, k * .7, k * .8, .012, 'z', jit=.018)
    for i in range(14):
        with p.at(r.uniform(-w / 2, w / 2), Y - .33 + r.uniform(-.09, .05), .004, a=r.random() * 6):
            k = r.uniform(.012, .03)
            p.face('slab', [(-k, -k, .002), (k, -k * .7, .004), (k * .8, k, .010), (-k * .7, k * .6, .004)], two=True)
    p.solid(-w / 2, Y - .32, 0, w / 2, Y + .32, .92)
    return p


def bales(n=5, seed=0):
    """Trade goods as they come off a cart: bales sewn in blanket or skin, corded both ways and sagging into each other, stacked two high on two bearers."""
    p = Piece(f'Bales-{n}-{seed}')
    r = p.rng
    low = (n + 1) // 2
    W = low * .56
    for y in (-.50, -.16):
        S.crooked(p, (-W / 2, y, .035), (W / 2, y, .035), .034, .030, 7, .006)
    for i in range(n):
        up = i >= low
        k = i - low if up else i
        x = -W / 2 + .28 + .56 * k + (.27 if up else 0) + r.uniform(-.02, .02)
        z, w, d, h = (.07 + (.40 if up else 0)), r.uniform(.50, .56), r.uniform(.56, .66), r.uniform(.36, .42)
        c = r.choice(('blanket-a', 'blanket-b', 'blanket-b', 'plait'))
        tone = r.choice(((.92, .86, .76), (.78, .66, .52), (.70, .74, .66), (.86, .68, .56)))
        with p.at(x, -.34, z, a=r.uniform(-.08, .08)):
            U, V = 12, 6

            def q(u, v):                                # a cushion shape: full in the middle, pinched where the cords run
                t = 2 * pi * u
                b = max(sin(pi * v), 0)
                sq = lambda a: np.sign(a) * abs(a) ** .45
                fat = 1 - .07 * (abs(cos(t)) < .2) - .05 * (abs(sin(t)) < .2)
                return np.array((w / 2 * sq(cos(t)) * b ** .30 * fat, d / 2 * sq(sin(t)) * b ** .30 * fat, h * (.5 - .5 * np.sign(cos(pi * v)) * abs(cos(pi * v)) ** .55)))
            S.grid(p, 'soft', [[q(a / U, b / V) for a in range(U + 1)] for b in range(V + 1)], lambda a, b: S.cell(c, a / U * .98, b / V), tint=tone)
            e = .008
            for ax in (0, 1):                           # cords both ways round
                L, M = (w / 2, d / 2) if ax else (d / 2, w / 2)
                pts = [(-L * .93 - e, .02), (-L - e, h * .30), (-L * .97 - e, h * .78), (-L * .60, h + e), (L * .60, h + e), (L * .97 + e, h * .78), (L + e, h * .30), (L * .93 + e, .02)]
                off = r.uniform(-.03, .03)
                S.bent(p, [((a, off, b) if ax else (off, a, b)) for a, b in pts], .010, .010, 4, 'bits', (1, .93, .80), lambda s, k: (.55 + s, .06 + .03 * k), False)
            with p.at(off, 0, h + .012):
                p.lathe('bits', [(0, -.012), (.026, .004), (0, .024)], n=6, uv0=(.75, .1), w=.06)
    p.solid(-W / 2, -.68, 0, W / 2, -.02, .88 if n > low else .5)
    return p


def sledge(L=1.5):
    """The quarry's sledge: two runners turned up in front, cross bars lashed down, a dressed block roped on and the hauling line coiled on top."""
    p = Piece(f'Sledge-{int(L * 100)}')
    r, Y = p.rng, -.46
    for s in (-1, 1):
        S.bent(p, [(-L / 2, Y + s * .34, .05), (-L * .1, Y + s * .34, .045), (L * .30, Y + s * .34, .05), (L * .43, Y + s * .33, .12), (L / 2, Y + s * .32, .25)], .050, .038, 8)
        for x in (-L * .38, -L * .02, L * .27):
            S.lash(p, (x, Y + s * .34, .075), (1, 0, 0), (0, 1, 0), .050, .034)
    for x in (-L * .38, -L * .02, L * .27):
        S.crooked(p, (x, Y - .43, .125), (x, Y + .43, .125), .035, .032, 7, .006)
    S.crooked(p, (L * .47, Y - .40, .235), (L * .47, Y + .40, .235), .024, .022, 7, .006)
    a, b, h, d = -L * .44, L * .24, .46, .28
    with p.at(0, Y, .155, a=.03):
        p.box('slab', a, -d, 0, b, d, h, .018, 'z', jit=.012)
        for x in (a + .20, b - .20):
            S.bent(p, [(x, -d - .06, -.03), (x, -d - .012, .06), (x, -d - .010, h - .03), (x, -d + .03, h + .010), (x + .01, d - .03, h + .010), (x, d + .010, h - .03), (x, d + .012, .06), (x, d + .06, -.03)], .015, .015, 5, 'bits', (1, .93, .80), lambda s, k: (.55 + s * 1.3, .06 + .03 * k), False)
        for i, rad in enumerate((.17, .155, .165)):
            q = [((a + b) / 2 + rad * cos(t), rad * .9 * sin(t), h + .016 + .026 * i) for t in np.linspace(0, 2 * pi, 13)]
            S.bent(p, q, .014, .014, 5, 'bits', (1, .93, .80), lambda s, k: (.55 + s * 1.4, .06 + .03 * k), False)
    p.solid(-L / 2, Y - .43, 0, L / 2, Y + .43, .16)
    p.solid(a, Y - d - .02, .155, b, Y + d + .02, .155 + h)
    return p


def butt(r0=.46, seed=0):
    """The hunters' target: a coil of plaited reed as thick as a hand, painted with a wading bird's eye and shot to rags in the middle, propped on two legs."""
    p = Piece(f'Butt-{int(r0 * 100)}-{seed}')
    r = p.rng
    top = 1.62
    for s in (-1, 1):
        S.crooked(p, (s * .44, -.52, 0), (s * .12, -.20, top), .030, .024, 7, .010)
    S.crooked(p, (0, -.06, 0), (0, -.19, top - .06), .028, .022, 6, .010)
    S.crooked(p, (-.40, -.46, .42), (.40, -.46, .44), .024, .022, 6, .008)
    S.lash(p, (0, -.20, top - .10), (1, 0, 0), (0, .1, 1), .040, .05, tail=.18)
    n, k = 20, 9
    tones = [(.46, .16, .11), (.50, .19, .13), (.92, .86, .70), (.90, .83, .66), (.18, .32, .29), (.20, .35, .31), (.92, .86, .70), (.86, .78, .60), (.80, .71, .54)]
    with p.at(0, -.40, 1.02, rx=pi / 2 + .20):          # its face to the room, leaning back on the legs
        rows, c, at = [], [], []
        for i in range(k):                              # each round of the coil stands up from the next
            for x, z, dark in ((r0 * i / k + .001, .058, .55), (r0 * (i + .5) / k, .085, 1.)):
                rows.append([(x * cos(2 * pi * j / n), x * sin(2 * pi * j / n), z + .004 * sin(5 * j + i)) for j in range(n + 1)])
                c.append([np.array(tones[i]) * dark * (.86 + .14 * sin(3 * j + 2 * i)) for j in range(n + 1)])
                at.append(i + (dark == 1) * .5)
        for x, z, dark in ((r0 * 1.02, .055, .7), (r0 * 1.02, -.030, .6), (r0 * .94, -.060, .5), (.001, -.060, .4)):
            rows.append([(x * cos(2 * pi * j / n), x * sin(2 * pi * j / n), z) for j in range(n + 1)])
            c.append([np.array(tones[-1]) * dark for j in range(n + 1)])
            at.append(at[-1] + .5)
        S.grid(p, 'soft', np.array(rows[::-1]), lambda i, j: S.cell('plait', (j % 5) / 5 if j < n else 1., (.06 * at[::-1][i]) % 1), np.array(c[::-1]), about=(0, 0, 0))
        for i in range(9):                              # ends of reed standing out where the arrows went in
            a, x = r.uniform(0, 2 * pi), r0 * .30 * r.random() ** .5
            q = np.array((x * cos(a), x * sin(a), .07))
            S.bent(p, [q, q + np.array((r.uniform(-.03, .03), r.uniform(-.03, .03), .045))], .006, .002, 3, 'bits', (1, .92, .70), lambda s, k: (.55 + s, .06 + .03 * k), False)
    p.solid(-.48, -.62, 0, .48, -.04, 1.5)
    return p


def sparpost(h=1.72):
    """The watch's practice post: a trunk set in a cut stone with three arms to be struck, bound in cord and hide where the blows fall, the wood chewed between."""
    p = Piece(f'Sparpost-{int(h * 100)}')
    r = p.rng
    y = -.50
    p.box('slab', -.30, y - .30, 0, .30, y + .30, .15, .035, 'z', jit=.012)
    p.box('slab', -.20, y - .20, .145, .20, y + .20, .24, .025, 'z', jit=.008, tint=(.88, .85, .80))
    S.crooked(p, (0, y, .20), (.012, y, h), .092, .080, 11, .012)
    for z, a, L in ((1.36, .35, .44), (1.10, 2.45, .40), (.78, -1.75, .36)):      # arms at the height of a head, a shield and a knee
        d = np.array((cos(a), sin(a), .06))
        q = np.array((0, y, z))
        S.crooked(p, tuple(q - d * .13), tuple(q + d * L), .034, .026, 7, .008)
        S.lash(p, tuple(q + d * .09), tuple(d), (0, 0, 1), .036, .080, tail=.10)
        for m in range(3):
            S.ring(p, tuple(q + d * (L - .05 - .026 * m)), (-sin(a), cos(a), 0), (0, 0, 1), .027, .016, .009, 7, HIDE)
    for z0, m, tone in ((.92, 5, (1, .95, .84)), (1.20, 4, RED), (1.48, 5, (1, .95, .84))):
        for i in range(m):
            S.ring(p, (0, y, z0 + .024 * i), (1, 0, 0), (0, 1, 0), .088, .024, .013, 10, tone)
    p.solid(-.30, y - .30, 0, .30, y + .30, .24)
    p.solid(-.11, y - .11, 0, .11, y + .11, h)
    return p


def paddles(n=4, seed=0):
    """The raft's paddles, hung by their grips: broad leaf blades, each painted with its owner's marks and worn pale at the edge, a string of gourd floats beside them."""
    p = Piece(f'Paddles-{n}-{seed}')
    r = p.rng
    paint = [(.62, .20, .13), (.16, .40, .35), (.80, .62, .30), (.90, .84, .70), (.20, .26, .36)]
    W, z = .34 * n, 2.02
    p.box('timber', -W / 2 - .06, -.05, z, W / 2 + .34, 0, z + .10, .012, 'Y')
    for i in range(n):
        x, L = -W / 2 + .17 + .34 * i, r.uniform(1.56, 1.76)
        S.bent(p, [(x, -.03, z + .03), (x, -.12, z + .04), (x, -.14, z + .09)], .016, .011, 6)
        with p.at(x, -.10, z + .06, ry=r.uniform(-.05, .05)):
            S.crooked(p, (0, 0, .05), (0, 0, -L * .60), .019, .022, 7, .004)
            S.crooked(p, (-.075, 0, .045), (.075, 0, .050), .020, .018, 7, .003)             # the grip across its head
            zz = np.linspace(-L * .50, -L, 7)
            half = np.array([.030, .080, .118, .128, .122, .092, .034])
            t, a, b = np.array([.018, .017, .014, .012, .010, .009, .007]), paint[(i + seed) % 5], paint[(i + seed + 2) % 5]
            tone = [np.array(q) for q in ((.80, .66, .50), a, a, b, a, a, (.95, .86, .70))]
            for s in (-1, 1):                           # a blade ridged down the middle, both faces and no thickness to its edge
                for j in (-1, 1):
                    q = [[(j * half[k] * u, s * t[k] * (1 - u), zz[k]) for u in (0, 1)] for k in range(7)]
                    for k in range(6):
                        f = [q[k][0], q[k][1], q[k + 1][1], q[k + 1][0]]
                        c = [tone[k], tone[k] * .75, tone[k + 1] * .75, tone[k + 1]]
                        uv = [(.1 + .3 * e, .2 + .09 * v) for v, e in ((k, 0), (k, .3), (k + 1, .3), (k + 1, 0))]
                        o = 1 if s * j > 0 else -1
                        p.face('plaster', f[::o], uv=uv[::o], tint=np.array(c[::o]))
            for k in range(3):
                S.ring(p, (0, 0, -L * .46 - .022 * k), (1, 0, 0), (0, 1, 0), .023, .013, .008, 7, RED if k == 1 else (1, .95, .84))
    S.bent(p, [(W / 2 + .20, -.03, z + .045), (W / 2 + .20, -.12, z + .055), (W / 2 + .20, -.14, z + .10)], .016, .011, 6)
    S.bent(p, [(W / 2 + .20, -.11, z + .075), (W / 2 + .20, -.11, z - .92)], .010, .010, 5, 'bits', (1, .93, .80), lambda s, k: (.55 + s, .06 + .03 * k), False)
    for i in range(4):                                  # floats: gourds on a cord from its own peg, the lowest the largest
        x, zz, g = W / 2 + .20 + .02 * (-1) ** i, z - .16 - .235 * i, .070 + .010 * i
        with p.at(x, -.11, zz):
            p.lathe('bits', [(0, -g), (g * .8, -g * .72), (g, -g * .1), (g * .74, g * .62), (g * .32, g * 1.0), (g * .26, g * 1.35), (0, g * 1.4)], n=9, uv0=(.03, .04), w=.2, tint=((.86, .62, .34), (.78, .70, .46))[i % 2])
    p.solid(-W / 2 - .06, -.16, .35, W / 2 + .34, 0, z + .1)
    return p


def bellows():
    """A pair of forge bellows brought home to be mended: two leaf boards with the hide gathered between them, one seam laced afresh, the clay nose off and lying by."""
    p = Piece('Bellows-1')
    r = p.rng
    n, H = 14, 1.18
    leaf = np.array([(.17 * sin(2 * pi * i / n) * (1.0 + .45 * cos(2 * pi * i / n + pi) + .12), H * (.5 - .5 * cos(2 * pi * i / n + pi))) for i in range(n)])      # broad at the foot, narrow at the nose
    leaf[:, 0] *= 1.5
    with p.at(0, -.36, .03, rx=-.21):
        for y, s in ((-.16, 1), (.10, -1)):              # the boards, a handle to the front one
            f = [(x, y, z) for x, z in leaf]
            b = [(x, y + s * .028, z) for x, z in leaf]
            p.face('timber', (f if s > 0 else f[::-1]), uv=[(x, z) for x, z in (leaf if s > 0 else leaf[::-1])], tint=(.86, .68, .52))
            for i in range(n):
                q = [f[i], b[i], b[(i + 1) % n], f[(i + 1) % n]]
                p.face('timber', q if s > 0 else q[::-1], uv=[(0, 0), (.03, 0), (.03, .1), (0, .1)], tint=(.60, .46, .36))
        ys = (-.132, -.09, -.045, 0., .045, .072)
        w = (1., .90, 1.03, .88, 1.02, 1.)               # hide in folds between them
        rows = [[(leaf[j % n][0] * w[i], y, H / 2 + (leaf[j % n][1] - H / 2) * w[i]) for j in range(n + 1)] for i, y in enumerate(ys)]
        c = [[np.array((.62, .36, .22)) * (1.05 if i % 2 == 0 else .55) * (.9 + .1 * sin(3 * j)) for j in range(n + 1)] for i in range(len(ys))]
        S.grid(p, 'soft', np.array(rows), lambda i, j: S.cell('skin', .32 + .36 * (j % 7) / 6, .32 + .07 * i), np.array(c), about=(0, 0, H / 2))
        for i in range(0, n, 1):                        # nails round the edge
            x, z = leaf[i] * (.90, 1) + (0, (H / 2 - leaf[i][1]) * .08)
            with p.at(x, -.160, z, rx=pi / 2):
                p.lathe('bits', [(.013, 0), (.010, .008), (0, .010)], n=5, **BRONZE)
        S.crooked(p, (0, -.17, .16), (0, -.24, -.02), .024, .020, 6, .004)
        S.crooked(p, (-.012, -.19, .60), (.010, -.19, .22), .020, .018, 6, .004)
        S.lash(p, (0, -.172, .56), (0, 0, 1), (1, 0, 0), .024, .03, tail=.14)
        for k in range(4):
            S.ring(p, (0, -.03, H + .012 + .02 * k), (1, 0, 0), (0, 1, 0), .050 - .003 * k, .050 - .003 * k, .011, 8, (1, .93, .80))
        S.bent(p, [(0, -.03, H - .05), (0, -.03, H + .19)], .036, .026, 7)
    with p.at(.42, -.34, .055, ry=pi / 2, a=.5):
        p.lathe('bits', [(.030, -.13), (.055, -.12), (.050, .02), (.030, .14), (.018, .14), (.016, .05)], n=9, **CLAY)
    p.solid(-.30, -.52, 0, .30, -.02, 1.2)
    return p


def drum(r0=.36):
    """The watch's drum: a hollowed log with skin over its mouth, laced down in zigzag and slung in a frame at the height of a person's chest, two beaters by it."""
    p = Piece(f'Drum-{int(r0 * 100)}')
    r, Y, Z = p.rng, -.44, .92
    X = r0 + .16
    for s in (-1, 1):
        S.bent(p, [(s * (X + .05), Y - .30, 0), (s * X, Y - .02, 1.30)], .040, .032, 8)
        S.bent(p, [(s * (X + .05), Y + .32, 0), (s * (X + .012), Y + .04, 1.36)], .036, .030, 8)
        S.lash(p, (s * X, Y + .01, 1.22), (0, .25, 1), (0, -.25, 1), .040, .034)
        S.crooked(p, (s * (X + .03), Y - .24, .26), (s * (X + .03), Y + .25, .26), .026, .024, 6, .006)
    S.crooked(p, (-X - .16, Y + .01, 1.33), (X + .16, Y + .01, 1.33), .040, .035, 8, .010)
    S.crooked(p, (-X - .10, Y - .22, .26), (X + .10, Y - .22, .26), .024, .022, 6, .008)
    L = .56
    with p.at(0, Y - .04, Z, rx=pi / 2 + .16):           # its axis lies toward the room, the mouth tipped up a little
        side = [(r0 * .80, -L / 2), (r0 * .95, -L * .30), (r0, 0), (r0 * .97, L * .30), (r0 * .92, L / 2)]
        n = 16
        S.grid(p, 'timber', [[np.array((a * cos(2 * pi * i / n), a * sin(2 * pi * i / n), z)) for i in range(n + 1)] for a, z in side], lambda i, j: (j / 4 * .7, i / n * 2), tint=(.66, .46, .34))
        for sg in (-1, 1):
            a, z = (r0 * .80, -L / 2) if sg < 0 else (r0 * .92, L / 2)
            S.ring(p, (0, 0, z - sg * .035), (1, 0, 0), (0, 1, 0), a + .012, .026, .013, n, RED if sg > 0 else (1, .93, .80))
            for i in range(n):
                q = [(0, 0, z + sg * .006)] + [(a * 1.01 * cos(2 * pi * (i + k) / n), a * 1.01 * sin(2 * pi * (i + k) / n), z + sg * .003) for k in (0, 1)]
                uv = [S.cell('skin', .5 + .20 * u, .5 + .20 * v) for u, v in ((0, 0), (cos(2 * pi * i / n), sin(2 * pi * i / n)), (cos(2 * pi * (i + 1) / n), sin(2 * pi * (i + 1) / n)))]
                p.face('soft', q[::sg], uv=uv[::sg], tint=(1, .92, .78))
        m = 12
        for i in range(m):
            t0, t1, t2 = (2 * pi * (i + k) / m for k in (0, .5, 1))
            A = lambda t, a, z: (a * cos(t), a * sin(t), z)
            S.bent(p, [A(t0, r0 * .94, L / 2 - .05), A((t0 + t1) / 2, r0 * 1.02, 0), A(t1, r0 * .84, -L / 2 + .05)], .006, .006, 3, 'bits', (1, .93, .80), lambda s, k: (.55 + s, .06 + .03 * k), False)
            S.bent(p, [A(t1, r0 * .84, -L / 2 + .05), A((t1 + t2) / 2, r0 * 1.02, 0), A(t2, r0 * .94, L / 2 - .05)], .006, .006, 3, 'bits', (1, .93, .80), lambda s, k: (.55 + s, .06 + .03 * k), False)
    for s in (-1, 1):                                   # slung by two loops from the beam
        for y in (-.15, .13):
            S.bent(p, [(s * .10, Y + .01, 1.36), (s * r0 * .62, Y + y * .7, Z + r0 * .84), (s * r0 * 1.0, Y + y, Z + .04)], .013, .013, 5, 'bits', (1, .93, .80), lambda s, k: (.55 + s, .06 + .03 * k), False)
    for s, lean in ((1, .10), (-1, .05)):
        with p.at(X + .02 + .05 * s, Y - .30 - lean, .0, rx=-.18, a=.1 * s):
            S.bent(p, [(0, 0, 0), (0, 0, .30), (.006, 0, .54)], .012, .015, 5)
            p.lathe('soft', [(0, .52), (.036, .55), (.040, .59), (0, .63)], n=7, tint=(.9, .6, .4))
    p.solid(-X - .06, Y - .34, 0, X + .06, Y + .36, 1.36)
    return p


def herbrack(w=1.5, seed=0):
    """A drying frame of three poles across two leaning posts, leaf, root and bark tied to it in bunches, no two the same length, and a cloth below for what falls."""
    p = Piece(f'Herbrack-{int(w * 100)}-{seed}')
    r = p.rng
    for s in (-1, 1):
        S.bent(p, [(s * w / 2, -.52, 0), (s * (w / 2 - .02), -.30, 1.0), (s * (w / 2 - .03), -.09, 1.98)], .034, .026, 7)
        S.crooked(p, (s * (w / 2 + .01), -.05, 0), (s * (w / 2 - .02), -.09, 1.84), .028, .024, 6, .010)
        S.lash(p, (s * (w / 2 - .025), -.10, 1.80), (0, .1, 1), (0, .04, 1), .032, .030)
    kinds = (((.44, .56, .28), .030, 1.0), ((.60, .62, .34), .038, .8), ((.62, .42, .26), .022, 1.2), ((.52, .34, .40), .034, .7), ((.76, .66, .40), .026, .9))
    for z, y in ((1.88, -.115), (1.36, -.215), (.86, -.325)):
        S.crooked(p, (-w / 2 - .09, y, z), (w / 2 + .09, y, z + r.uniform(-.015, .015)), .021, .018, 6, .010)
        x = -w / 2 + .13
        while x < w / 2 - .11:
            tone, fat, long = r.choice(kinds)
            fat, k = fat * 1.75, .40 * long * r.uniform(.8, 1.1)
            S.ring(p, (x, y, z), (0, 1, 0), (0, 0, 1), .022, .026, .008, 6, r.choice((RED, JADE, (1, .95, .84))))
            for j in range(7):                          # stalks above, leaf spreading below
                a = 2 * pi * j / 7 + r.random()
                q = r.uniform(.6, 1.15)
                c = np.array(tone) * r.uniform(.72, 1.1)
                tip = np.array((x + fat * 1.9 * cos(a) * q, y - .012 + fat * 1.5 * sin(a) * q, z - k * r.uniform(.85, 1.1)))
                mid = np.array((x + fat * 1.5 * cos(a), y - .012 + fat * 1.2 * sin(a), z - k * .55))
                side = np.array((-sin(a), cos(a), 0)) * fat * .75
                top = np.array((x + .006 * cos(a), y - .006, z - .015))
                fl = np.dot(np.cross(mid - side - top, mid + side - top), (cos(a), sin(a), 0)) < 0
                t = [top, mid - side, mid + side]
                p.face('soft', t[::-1] if fl else t, uv=[S.cell('plait', .5, 0), S.cell('plait', .4, .5), S.cell('plait', .6, .5)], tint=tuple(c), two=True)
                t = [mid - side, tip, mid + side]
                p.face('soft', t[::-1] if fl else t, uv=[S.cell('plait', .4, .5), S.cell('plait', .5, 1), S.cell('plait', .6, .5)], tint=tuple(c * .85), two=True)
            x += r.uniform(.13, .19)
    p.solid(-w / 2 - .04, -.55, 0, w / 2 + .04, -.02, 1.95)
    return p



def potframe(r=.80, high=1.92, low=.46):
    """Three poles lashed over a floor fire, and an iron cradle hung from them on cords: a pot sits in it over the flames, off the ash."""
    p = Piece(f'Potframe-{int(r * 100)}-{int(high * 100)}')
    iron = lambda a, b: (.05 + .30 * a, .56 + .30 * b)
    cord = lambda a, b: (.75 + .03 * b, .1 + .3 * a)
    top = np.array((0, 0, high))
    for i in range(3):
        a = 2 * pi * i / 3
        o, t = np.array((cos(a), sin(a), 0)), np.array((-sin(a), cos(a), 0))
        up = top + t * .035
        d = (up - o * r) / np.linalg.norm(up - o * r)
        S.crooked(p, o * r, up + d * p.rng.uniform(.14, .26), .034, .024, 8, .018)
        with p.at(*(o * (r + .01)), a=a):
            p.solid(-.05, -.05, 0, .05, .05, 1.0)
        n = o * .36 + (0, 0, low)                       # a cord down to each third of the ring
        p.tube('bits', (0, 0, high - .26), n, .007, n=5, caps=False, uvw=cord)
        p.box('bits', *(n - .016), *(n + .016), .005, tint=(.40, .38, .36))
        p.tube('bits', o * .355 + (0, 0, low), (0, 0, low), .010, n=6, caps=False, uvw=iron, tint=(.40, .38, .36))
    for i in range(18):
        a, b = 2 * pi * i / 18, 2 * pi * (i + 1) / 18
        p.tube('bits', (.36 * cos(a), .36 * sin(a), low), (.36 * cos(b), .36 * sin(b), low), .012, n=6, caps=False, uvw=iron, tint=(.40, .38, .36))
    S.lash(p, top, (1, 0, .5), (-.4, .9, .5), .046, .046, .16)
    p.tube('bits', top - (0, 0, .02), (0, 0, high - .27), .012, n=6, caps=False, uvw=cord)
    return p



MAKERS = {f.__name__: f for f in (potframe, knots, loom, hideframe, wheel, templates, carving, hides, trays, poles, vat, quern, drape, pad, standard, cradle, hangboards, gourds, net, still, cart, spoking, planks, fruitbin, flakes, banker, bales, sledge, drum, butt, paddles, bellows, sparpost, herbrack)}
