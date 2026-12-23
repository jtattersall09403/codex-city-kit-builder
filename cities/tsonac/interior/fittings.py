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
                    p.lathe('bits', [(.004, -.024 * big), (.021, -.009 * big), (.021, .009 * big), (.004, .024 * big)], n=5, uv0=(.75, .1), w=.06, tint=c)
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
            # one board: a straight back edge, the other cut to the moulding, its corners worn round
            q = [(-.15, -L), *((-.15 + a, z_ - L) for z_, a in s), (-.15, 0)]
            f, b = .011, 2 * r.random()
            tone = r.choice(((1, .96, .90), (.86, .80, .72), (.94, .90, .86)))
            for y, k in ((-f, 1), (f, -1)):
                for (za, a), (zb, c) in zip(s, s[1:]):
                    m = [(-.15, y, t0 + za - L), (-.15 + a, y, t0 + za - L), (-.15 + c, y, t0 + zb - L), (-.15, y, t0 + zb - L)]
                    uv = [(b + v[2] / 2, .34 - .13 * (v[0] + .15) / .33) for v in m]
                    p.face('timber', m[::k], uv=uv[::k], tint=tone if k > 0 else (.6, .6, .6))
            for (xa, za), (xb, zb) in zip(q, q[1:] + q[:1]):
                if hypot(xb - xa, zb - za) > .001:
                    p.face('timber', [(xa, f, t0 + za), (xa, -f, t0 + za), (xb, -f, t0 + zb), (xb, f, t0 + zb)][::-1], uv=[(b, .19), (b, .20), (b + hypot(xb - xa, zb - za) / 2, .20), (b + hypot(xb - xa, zb - za) / 2, .19)][::-1], tint=(.72, .66, .58))
            for g in range(1 + i % 3):                  # the family's strokes
                zz = t0 - L * .5 - g * .026
                p.face('plaster', [(-.142, -f - .0012, zz), (-.075, -f - .0012, zz + .006), (-.074, -f - .0012, zz + .015), (-.142, -f - .0012, zz + .010)], tint=(.62, .20, .14))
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
        k = L * r.uniform(.88, 1)
        foot, slope = np.array([x + r.uniform(-.02, .02), -.225, .02]), (.225 - .095) / 1.46
        pts = [foot + (r.uniform(-.014, .014) if 0 < q < 1 else 0, slope * k * q * (1 if q < .6 else .92) + (r.uniform(-.004, .004) if 0 < q < 1 else 0), k * q) for q in (0, .28, .54, .78, 1)]
        pts[-1][1] = min(pts[-1][1], -.045)
        S.bent(p, pts, .026, .019, 7, tint=(r.uniform(.78, 1),) * 3)
        if i % 2 == 0:
            with p.at(*pts[0] - (0, 0, .02), rx=-slope):
                p.lathe('bits', [(.012, 0), (.030, .035), (.032, .20), (.028, .215)], n=8, **BRONZE)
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
    """A grinding slab: a block with its top worn to a hollow by years of the roller that lies across it, a lip cut for the meal to run over."""
    p = Piece(f'Quern-{int(w * 100)}')
    h, a, b = .50, w / 2, w / 2 + .06
    p.box('slab', -a, -b, h - .24, a, b, h - .06, .035, 'Z', jit=.010, tint=(.90, .86, .80))
    for y in (-b + .13, b - .13):                        # it stands on two feet cut from the same block
        p.box('slab', -a + .05, y - .10, 0, a - .05, y + .10, h - .225, .030, 'zZ', jit=.012, taper=-.018, tint=(.80, .76, .70))
    n, m = 8, 10
    q, c = np.zeros((m + 1, n + 1, 3)), np.ones((m + 1, n + 1, 3))
    for i in range(m + 1):
        for j in range(n + 1):
            x, y = 2 * j / n - 1, 2 * i / m - 1
            rim = max(abs(x), abs(y)) ** 7
            dip = .060 * max(0, 1 - abs(x / .84) ** 2.6) * (1 - ((y - .05) / 1.0) ** 4 if y > .05 else 1 - .45 * ((.05 - y) / 1.05) ** 2)     # it runs out over the front
            q[i, j] = (x * (a - .022), y * (b - .022), h + .004 * sin(5 * x + 4 * y) - dip - .016 * rim * (dip < .012))
            c[i, j] = np.array((.96, .93, .88)) * (1 - .16 * (dip > .02)) if dip < .05 else np.array((.90, .85, .74))
    S.grid(p, 'slab', q + (0, 0, 0), lambda i, j: ((q[i, j][0] + .5) / 3.657, (q[i, j][1] + .5) / 3.657), c, about=(0, 0, 0))
    ring = [q[0, j] for j in range(n + 1)] + [q[i, n] for i in range(1, m + 1)] + [q[m, j] for j in range(n - 1, -1, -1)] + [q[i, 0] for i in range(m - 1, 0, -1)]
    for u, v in zip(ring, ring[1:] + ring[:1]):         # from its edge down to the block
        k = 1.02
        lo = lambda e: np.array([np.clip(e[0] * k, -a + .022, a - .022) if abs(e[0]) < a - .03 else np.sign(e[0]) * (a - .024), np.clip(e[1] * k, -b + .022, b - .022) if abs(e[1]) < b - .03 else np.sign(e[1]) * (b - .024), h - .075])
        f = [lo(u), lo(v), v, u]
        f = f if np.cross(f[1] - f[0], f[2] - f[0]) @ (np.mean(f, 0) * (1, 1, 0)) > 0 else f[::-1]
        p.face('slab', f, tint=(.88, .84, .78))
    t = 2 * pi * np.arange(11) / 10
    xs, rr = [-a * .80, -a * .77, -a * .4, 0, a * .4, a * .77, a * .80], [.024, .040, .050, .053, .050, .040, .024]
    S.grid(p, 'slab', np.array([[(x, -.02 + e * cos(v), h - .012 + e * sin(v)) for v in t] for x, e in zip(xs, rr)]), lambda i, j: (.2 + (xs[i] + a) / 3.657, .3 + .28 * j / 10 / 3.657), (.50, .47, .44), shut=True)
    for x, e, s in ((xs[0], rr[0], -1), (xs[-1], rr[-1], 1)):
        o = [(x, -.02 + e * cos(v), h - .012 + e * sin(v)) for v in t[:-1]]
        p.face('slab', o if s > 0 else o[::-1], tint=(.46, .43, .40))
    p.solid(-a, -b, 0, a, b, h + .05)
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
        tone, s = r.choice(((1., .92, .80), (.80, .74, .68), (1., .98, .90), (.66, .58, .52))), r.choice((-1, 1))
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
    return p


def bedstead(w=.90, l=2.0, h=.40):
    """The frame itself: four squared posts, rails tenoned through them and pegged, a plank at the head, cord wound round the rails to carry the mattress."""
    p = Piece(f'Bedstead-{int(w * 100)}-{int(l * 100)}-{int(h * 100)}')
    x, y, t = w / 2 - .045, l / 2 - .045, .045
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = h + (.42 if sy > 0 else .20)
            p.box('timber', sx * x - t, sy * y - t, 0, sx * x + t, sy * y + t, top, .012, 'z', taper=.004)
            p.box('timber', sx * (x + t) - .012, sy * y - .018, h - .085, sx * (x + t) + .012, sy * y + .018, h - .035, .004)      # the tenon's end, and its peg
            p.box('timber', sx * x - .018, sy * (y + t) - .012, h - .105, sx * x + .018, sy * (y + t) + .012, h - .055, .004)
        p.box('timber', sx * (x - .012) - .024, -y + t, h - .12, sx * (x - .012) + .024, y - t, h - .01, .010, 'yY')
        for yy in np.linspace(-y + .25, y - .25, 4):
            for d in (-.016, .016):
                S.ring(p, (sx * (x - .012), yy + d, h - .065), (1, 0, 0), (0, 0, 1), .036, .020, .009, 8, squash=1.75)
    for sy in (-1, 1):
        p.box('timber', -x + t, sy * (y - .012) - .024, h - .12, x - t, sy * (y - .012) + .024, h - .01, .010, 'xX')
    p.box('timber', -x + t, y - .020, h + .12, x - t, y + .014, h + .34, .010, 'xX')
    for i in range(7):
        yy = -y + .16 + (2 * y - .32) * i / 6
        p.box('timber', -x, yy - .045, h - .045, x, yy + .045, h - .022, .005, 'xXz')
    p.solid(-w / 2, -l / 2, 0, w / 2, l / 2, h)
    return p


def bedding(w=.80, l=1.90, style='thrown', seed=0, hang=.30):
    """What lies on a bed, laid on its slats: a plaited straw mattress, a pillow, and blankets off the loom. Its head is at +y and its lowest cloth `hang`
    under the slats, so a held bed stays the bed that is slept in and this is only what is on it.

    thrown: got up from in a hurry. made: spread, turned back, a second blanket folded at the foot. lent: a rolled mat and one folded blanket, for whoever
    comes. skin: a hunter's, a skin over the feet."""
    p = Piece(f'Bedding-{int(w * 100)}-{int(l * 100)}-{style}-{seed}-{int(hang * 100)}')
    a, b = ('blanket-a', 'blanket-b')[::1 if seed % 2 == 0 else -1]
    h = .085 if style == 'lent' else .105
    straw = ((1, .98, .94), (.92, .88, .80), (.98, .92, .78))[seed % 3]
    S.mattress(p, w, l, h, seed, straw)
    top, head = h * .97, l / 2
    if style in ('thrown', 'lent'):
        S.roll(p, w * .82, .078, (0, head - .15, top - .012), straw)
    else:
        S.cushion(p, w * .80, .36, .15, (.01, head - .22, top - .015), .05, b)
    least = -hang
    if style == 'thrown':
        S.throw(p, w, top, least, 1.9, .92, y=-.06, slew=.30, down=(hang + h - .02, .20), cloth=a, seed=seed)
        S.folded(p, .44, .32, .030, 3, (.05, -head + .24, top), .10, b)
    elif style == 'made':
        S.throw(p, w, top, least, 1.9, l * .60, y=-.12, slew=.03, down=(.30, .26), cloth=a, seed=seed, gather=.05, soft=.012)
        S.folded(p, w * .84, .30, .032, 2, (0, -head + .23, top + .012), -.03, b)
    elif style == 'lent':
        S.folded(p, .50, .36, .034, 4, (-.02, -head + .30, top), -.08, a)
    else:
        S.throw(p, w, top, least, 1.9, .86, y=.12, slew=.10, down=(.26, .30), cloth=a, seed=seed)
        S.pelt(p, w, top + .012, -head + .52, a=.08, seed=seed)
    return p


MAKERS = {f.__name__: f for f in (knots, loom, hideframe, wheel, templates, carving, hides, trays, poles, vat, quern, bedding, bedstead)}
