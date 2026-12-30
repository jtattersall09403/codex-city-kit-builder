"""What the pictures show where the game's own furniture and loose things will stand. Never exported.

Pieces of our own make (beds.py) are drawn as they are. The held pieces cannot be drawn here, so the common ones are drawn at their measured size as such a thing is made, the rest as their measured outline, and each `goods` row is a few plain bowls,
jars, bundles and scrolls. skyrim-argonia lays the real ones.
"""
import re
from math import cos, pi, sin

import numpy as np

from roomcell.mesh import Piece

CLAY, PALE, STRAW, DARK = (.74, .60, .50), (.95, .88, .78), (.80, .66, .42), (.62, .50, .40)
OF = {'sleeping pallet': ('mat', (.95, .88, .72)), 'rush rug': ('mat', (.9, .84, .7)), 'tall jar': ('clay', CLAY), 'wide jar': ('clay', (.60, .50, .44)), 'lidded basket': ('mat', STRAW), 'wide basket': ('mat', (.72, .56, .36)),
      'hanging basket': ('mat', STRAW), 'flat basket': ('mat', STRAW), 'woven panel': ('mat', (1, 1, 1)), 'woven star': ('mat', (.95, .72, .5)), 'feather hanging': ('mat', (.45, .85, .75)), 'drying elves ear': ('plaster', (.34, .42, .20)),
      'rope coil': ('bits', (.8, .8, .8)), 'tied sack': ('plaster', (.66, .54, .38)), 'sack': ('plaster', (.66, .54, .38)), 'murk jar': ('bits', DARK), 'deep basket': ('mat', STRAW), 'net basket': ('mat', STRAW), 'fish basket': ('mat', STRAW), 'hide frame': ('plaster', (.80, .60, .42)),
      'drying frost mirriam': ('plaster', (.40, .46, .28)), 'wind chimes': ('mat', STRAW), 'cooking pot': ('iron', (.5, .5, .5)), 'alchemy set': ('iron', (.8, .8, .8)), 'still': ('iron', (.9, .8, .6)), 'cloak pegs': ('plaster', (.44, .34, .24)),
      'store barrel': ('timber', (.85, .78, .7)), 'firewood': ('timber', (.7, .6, .5))}


def _prism(p, mat, q, a, b, tint):
    n = len(q)
    q = np.asarray(q, float)
    q = q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-4]
    n = len(q)
    if n < 3:
        return
    if sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)) < 0:
        q = q[::-1]
    o = {'clay': (.03, .04), 'iron': (.03, .54)}.get(mat)
    m = 'bits' if o else mat
    c = q.mean(0)
    for i in range(n):
        u, v = q[i], q[(i + 1) % n]
        uv = [(o[0] + .42 * i / n, o[1]), (o[0] + .42 * (i + 1) / n, o[1]), (o[0] + .42 * (i + 1) / n, o[1] + min((b - a) * .6, .42)), (o[0] + .42 * i / n, o[1] + min((b - a) * .6, .42))] if o else None
        nn = [(*(k - c) / max(np.linalg.norm(k - c), 1e-6), 0) for k in (u, v, v, u)] if n > 6 else None
        p.face(m, [(*u, a), (*v, a), (*v, b), (*u, b)], uv=uv, normals=nn, tint=tint, **({'turn': 1} if mat == 'timber' and b - a > .5 else {}))
    for z, s in ((b, 1), (a, -1)):
        k = [(*v, z) for v in (q if s > 0 else q[::-1])]
        p.face(m, k, uv=[(o[0] + .2 + .3 * (v[0] - c[0]), o[1] + .2 + .3 * (v[1] - c[1])) for v in k] if o else None, tint=tint)


# Outlines (share of the half width, share of the height) of the round things, so that a jar is seen as a jar.
_JAR = [(.52, 0), (.62, .02), (.84, .16), (.98, .38), (1., .56), (.90, .74), (.62, .86), (.46, .90), (.44, .94), (.56, .98), (.56, 1.), (.46, 1.), (.40, .93), (0, .92)]
_POT = [(.66, 0), (.76, .02), (.94, .20), (1., .46), (.94, .70), (.74, .86), (.66, .89), (.66, .93), (.72, .95), (.70, .97), (.30, .98), (.12, 1.), (0, 1.)]
_TUB = [(.70, 0), (.80, .03), (.94, .35), (1., .70), (1., .80), (1.04, .82), (1.04, .88), (.99, .90), (.80, .96), (.40, 1.), (0, 1.)]
_OPEN = [(.66, 0), (.76, .04), (.92, .45), (1., .92), (1.03, .95), (1.02, 1.), (.94, 1.), (.88, .7), (.78, .3), (0, .25)]
_SACK = [(.60, 0), (.86, .03), (1., .16), (1.02, .34), (.95, .56), (.78, .74), (.44, .84), (.24, .87), (.22, .90), (.40, .96), (.46, 1.), (.30, .97), (0, .93)]
ROUND = {'sack': _SACK, 'tied sack': _SACK, 'tall jar': _JAR, 'wide jar': _POT, 'murk jar': _JAR, 'lidded basket': _TUB, 'deep basket': _TUB, 'wide basket': _OPEN, 'net basket': _OPEN, 'fish basket': _OPEN, 'cooking pot': _OPEN}


def _shaped(p, t, mat, tint):
    """The commonest held things as they are made, inside their measured size: turned, coopered or joined. False for the rest."""
    word, (w, d, h) = t.row['piece'], t.piece['size']
    x, y, r = w / 2, d / 2, p.rng
    wood = lambda *a, k=1.: p.box('timber', *a, .010, jit=.003, tint=tuple(k * q * r.uniform(.92, 1.05) for q in (.92, .84, .74)))
    with p.at(*t.pose[:3], a=t.pose[3]):
        if word in ROUND:
            o = {'clay': (.03, .04), 'iron': (.03, .54)}.get(mat)
            p.lathe('bits' if o else mat, [(a * min(x, y), b * h) for a, b in ROUND[word]], n=22, uv0=o or (0, 0), w=.42 if o else 1., tint=tint)
        elif word == 'store barrel':                   # staves, bellied, under two hoops
            q = min(x, y)
            p.lathe('timber', [(q * .84, 0), (q * .95, h * .22), (q, h * .5), (q * .95, h * .78), (q * .85, h), (q * .78, h), (q * .77, h - .05), (0, h - .05)], n=22, uv0=(0, 0), w=1., tint=tint)
            for z in (.12, .30, .70, .88):
                k = q * (1 - .60 * (z - .5) ** 2) + .004
                p.lathe('bits', [(k, h * z - .022), (k + .008, h * z - .018), (k + .008, h * z + .018), (k, h * z + .022)], n=22, uv0=(.55, .05), w=.4, tint=(.7, .62, .5))
        elif word in ('household chest', 'crate', 'scroll chest'):     # boards between corner posts, a lid with battens
            top = h - .05
            for sx in (-1, 1):
                for sy in (-1, 1):
                    wood(min(sx * x, sx * (x - .07)), min(sy * y, sy * (y - .07)), 0, max(sx * x, sx * (x - .07)), max(sy * y, sy * (y - .07)), top, k=.85)
            n = max(2, round(top / .17))
            for i in range(n):
                a, b = .035 + (top - .035) * i / n + .003, .035 + (top - .035) * (i + 1) / n - .003
                wood(-x + .06, -y + .018, a, x - .06, y - .018, b)
                wood(-x + .018, -y + .06, a, x - .018, y - .06, b)
            m = 3
            for i in range(m):
                wood(-x - .01, -y - .01 + (d + .02) * i / m + .002, top, x + .01, -y - .01 + (d + .02) * (i + 1) / m - .002, top + .03)
            for sx in (-1, 1):
                wood(sx * x * .62 - .04, -y - .014, top + .026, sx * x * .62 + .04, y + .014, h, k=.85)
            if word != 'crate':
                p.box('bits', -.05, -y - .012, top - .13, .05, -y + .012, top + .012, .006, 'z', tint=(.8, .7, .5))
        elif word in ('small table', 'work table', 'bench', 'long table', 'saxhleel square table'):
            th = .055
            m = max(2, round(d / .24))
            for i in range(m):                         # a top of boards, on rails and four legs
                wood(-x, -y + d * i / m + .002, h - th, x, -y + d * (i + 1) / m - .002, h)
            lx, ly, g = x - .14, y - .10, .045 if word == 'bench' else .055
            for sx in (-1, 1):
                for sy in (-1, 1):
                    wood(sx * lx - g, sy * ly - g, 0, sx * lx + g, sy * ly + g, h - th)
                wood(sx * lx - .03, -ly, h - th - .11, sx * lx + .03, ly, h - th, k=.85)
            for sy in (-1, 1):
                wood(-lx, sy * ly - .022, h - th - .10, lx, sy * ly + .022, h - th - .004, k=.85)
            if word != 'bench':
                for sx in (-1, 1):                      # a rail between the feet at each end, and one tenoned through both
                    wood(sx * lx - .024, -ly + g, .13, sx * lx + .024, ly - g, .21, k=.85)
                wood(-lx - .05, -.026, .15, lx + .05, .026, .195, k=.85)
        elif word == 'stool':
            p.lathe('timber', [(0, h - .055), (x * .92, h - .055), (x, h - .045), (x, h - .012), (x * .94, h), (0, h)], n=18, uv0=(0, 0), w=.6, tint=tint)
            for i in range(3):
                a = 2 * pi * i / 3 + .5
                p.tube('timber', (x * .86 * cos(a), x * .86 * sin(a), 0), (x * .55 * cos(a), x * .55 * sin(a), h - .05), .022, .028, n=7, tint=tint)
        elif word == 'wall shelf':                      # a board on two brackets, pegged to the wall
            wood(-x, -y, h - .038, x, y, h)
            for sx in (-1, 1):
                c = sx * x * .68
                wood(c - .028, y - .045, .02, c + .028, y, h - .038, k=.8)
                wood(c - .024, -y + .05, h - .085, c + .024, y - .045, h - .038, k=.8)
                p.tube('timber', (c, y - .04, .06), (c, -y + .08, h - .075), .018, n=6, tint=tint)
        elif word == 'alchemy set':                     # mortar, burner with its flask, bottles and a dish on a low board
            wood(-x * .80, -y * .55, 0, x * .80, y * .55, .030)
            glass = ((.40, .66, .58), (.72, .42, .28), (.50, .44, .66), (.80, .72, .46))
            jar = lambda u, v, prof, m='bits', c=(.6, .6, .6), z=.030: [p.lathe(m, [(a, b) for a, b in prof], n=14, uv0=(.03, .04), w=.4, tint=c) for _ in (0,)]
            def put(u, v, prof, m='bits', c=(.6, .6, .6), z=.030):
                with p.at(u, v, z):
                    jar(u, v, prof, m, c)
            put(-.22, -.06, [(.05, 0), (.06, .02), (.045, .03), (.085, .10), (.088, .11), (.075, .11), (0, .05)], 'slab', (.8, .78, .72))
            p.tube('slab', (-.22, -.06, .10), (-.15, -.02, .23), .015, .020, n=7, tint=(.7, .68, .62))
            for a in (0, 2.1, 4.2):
                p.tube('bits', (.06 + .075 * cos(a), .02 + .075 * sin(a), .030), (.06 + .05 * cos(a), .02 + .05 * sin(a), .15), .006, n=4, tint=(.4, .4, .4))
            put(.06, .02, [(.05, .13), (.075, .16), (.080, .20), (.055, .245), (.020, .27), (.018, .315), (.026, .316), (0, .31)], c=glass[0])
            put(.06, .02, [(.028, 0), (.034, .02), (.012, .05), (0, .05)], c=(.8, .6, .3))
            p.tube('bits', (.06, .02, .335), (.25, .05, .25), .008, .006, n=5, tint=(.7, .5, .3))
            put(.26, .06, [(.03, 0), (.048, .05), (.045, .12), (.018, .16), (.022, .21), (0, .20)], c=glass[1])
            for i, (u, v) in enumerate(((-.05, .13), (.02, .15), (-.13, .12), (.17, -.12))):
                put(u, v, [(.024, 0), (.030, .01), (.030, .07), (.012, .095), (.016, .125), (0, .12)], c=glass[i])
            put(.02, -.13, [(.03, 0), (.065, .025), (.07, .035), (0, .014)], c=(.76, .60, .48))
        elif word == 'weapon rack':                     # spears, a sword and a round shield, held between two rails
            for sx in (-1, 1):
                wood(sx * (x - .035) - .035, y - .08, 0, sx * (x - .035) + .035, y - .01, h * .86, k=.8)
            wood(-x, y - .17, .10, x, y - .02, .15), wood(-x, y - .15, 1.38, x, y - .08, 1.45)
            for i, u in enumerate((-.31, -.17, -.04)):
                k = r.uniform(-.02, .03)
                p.tube('timber', (u, y - .19, .15), (u + k, y - .13, 1.98 - .06 * i), .015, .013, n=7, tint=(.72, .6, .46))
                b, z = np.array((u + k, y - .13, 1.96 - .06 * i)), .30
                for sd in (-1, 1):                       # a leaf blade, ridged
                    p.face('bits', [b + (0, -.012, 0), b + (sd * .045, 0, .09), b + (0, 0, z), b + (0, -.012, .09)][::sd], tint=(.72, .74, .74), two=True)
                p.tube('bits', b - (0, 0, .07), b + (0, 0, .02), .019, .014, n=7, tint=(.55, .5, .42))
                p.tube('plaster', b - (0, 0, .16), b - (0, 0, .07), .024, .017, n=6, tint=((.60, .24, .18), (.24, .46, .42), (.74, .60, .30))[i])
            for i in range(20):                          # the shield: hide over a wicker round, with a boss
                a, b = 2 * pi * i / 20, 2 * pi * (i + 1) / 20
                c = np.array((.24, y - .20, .98))
                q = lambda t, k, d: c + (k * cos(t), d, k * sin(t))
                p.face('mat', [q(a, .06, -.05), q(a, .20, -.025), q(b, .20, -.025), q(b, .06, -.05)], tint=(.80, .44, .28), two=True)
                p.face('timber', [q(a, .20, -.025), q(a, .235, .01), q(b, .235, .01), q(b, .20, -.025)], tint=(.55, .45, .36), two=True)
                p.face('bits', [q(a, 0, -.085), q(a, .06, -.05), q(b, .06, -.05)], tint=(.75, .62, .40), two=True)
        elif word == 'woven star':                      # split leaf plaited into a pointed star about a ring
            c, R = np.array((0, 0, h * .46)), min(x, h * .46)
            for i in range(8):
                a, k = 2 * pi * i / 8 + pi / 8, 1. if i % 2 else .74
                u, v = np.array((cos(a), 0, sin(a))), np.array((-sin(a), 0, cos(a)))
                col = ((.95, .80, .52), (.78, .38, .24))[i % 2]
                for sd in (-1, 1):
                    p.face('mat', [c + (0, -.05, 0), c + u * R * .42 + v * sd * R * .20 + (0, -.030, 0), c + u * R * k + (0, -.014, 0), c + u * R * .42 + (0, -.052, 0)][::sd], tint=tuple(q * (1 if sd > 0 else .82) for q in col), two=True)
            for i in range(16):
                a, b = 2 * pi * i / 16, 2 * pi * (i + 1) / 16
                p.tube('bits', c + (R * .26 * cos(a), -.055, R * .26 * sin(a)), c + (R * .26 * cos(b), -.055, R * .26 * sin(b)), .014, n=5, caps=False, uvw=lambda e, f: (.75 + .05 * f, .1 + .1 * e))
            p.tube('bits', c + (0, -.01, R * .7), c + (0, y - .01, h * .62), .006, n=4, caps=False, uvw=lambda e, f: (.75 + .02 * f, .1 + .3 * e))
        elif word == 'rope coil':
            for i in range(4):
                q, z = min(x, y) - .03 - .012 * (i % 2), .028 + .032 * i
                for j in range(18):
                    a, b = 2 * pi * j / 18, 2 * pi * (j + 1) / 18
                    p.tube('bits', (q * cos(a), q * sin(a), z), (q * cos(b), q * sin(b), z), .022, n=6, caps=False, uvw=lambda e, f: (.75 + .05 * f, .1 + .1 * e))
        elif word == 'hanging fish':                    # three on a cord, heads up
            p.tube('bits', (0, 0, h * .3), (0, 0, h), .006, n=4, caps=False, uvw=lambda e, f: (.75 + .02 * f, .1 + .3 * e))
            for i in range(3):
                a, L = 2 * pi * i / 3 + .4, h * r.uniform(.62, .76)
                q, u, top = np.array((.055 * cos(a), .055 * sin(a), 0)), np.array((cos(a), sin(a), 0)), L + .03
                c = r.choice(((.60, .44, .28), (.50, .36, .24), (.66, .50, .32)))
                w = [[q + u * b * .45 * cos(e) + np.array((-u[1], u[0], 0)) * b * sin(e) + (0, 0, top - L * f) for e in (2 * pi * j / 8 for j in range(8))] for f, b in ((0, .010), (.14, .040), (.38, .056), (.64, .036), (.84, .012))]
                for A, B in zip(w, w[1:]):
                    for j in range(8):
                        p.face('plaster', [A[j], B[j], B[(j + 1) % 8], A[(j + 1) % 8]], tint=tuple(v * (1 if j % 4 else .7) for v in c))
                e, z = np.array((-u[1], u[0], 0)), top - L * .82
                p.face('plaster', [q + (0, 0, z), q + e * .055 + (0, 0, z - L * .18), q + (0, 0, z - L * .10), q - e * .055 + (0, 0, z - L * .18)], tint=tuple(.7 * v for v in c), two=True)
        elif word in ('firewood', 'short firewood'):    # split and round lengths as they were thrown up
            z0, rows_ = 0., max(2, round(h / .125))
            for row in range(rows_):
                q = h / (2 * rows_ - .3 * (rows_ - 1)) * 1.02
                n = max(1, round((d - 1.1 * row * q) / (2.05 * q)))
                for k in range(n):
                    e, v = q * r.uniform(.72, 1.04), -y + q + .55 * q * row + k * (d - 2 * q - 1.1 * q * row) / max(1, n - 1)
                    a, b = -x + r.uniform(0, .10), x - r.uniform(0, .10)
                    zz, m = q + 1.72 * q * row - (q - e), r.choice((5, 6, 8))
                    lie = r.uniform(-.015, .015)
                    c = r.choice(((.62, .52, .42), (.48, .40, .34), (.70, .58, .44), (.55, .50, .46)))
                    p.tube('timber', (a, v + lie, zz), (b, v - lie, zz + r.uniform(-.006, .006)), e, e * r.uniform(.80, .98), n=m, caps=False, a0=r.random() * 3, tint=c)
                    for X, sg in ((a, -1), (b, 1)):      # pale cut ends
                        p.tube('timber', (X - .004 * sg, v + (lie if sg < 0 else -lie), zz), (X, v + (lie if sg < 0 else -lie), zz), e * .80, n=m, tint=(1., .86, .66))
        else:
            return False
    return True


def _run(p, t):
    """Goods along a wall: things on a peg rail, or jars and baskets on the floor."""
    w, r = t.piece['size'][0], p.rng
    with p.at(*t.pose[:3], a=t.pose[3]):
        if t.piece['kind'] == 'hung':
            p.box('timber', -w / 2, .02, .60, w / 2, .06, .68, .008, 'Y')
            n = max(2, round(w / .26))
            for i in range(n):
                x, k = -w / 2 + w * (i + .5) / n, r.random()
                h = r.uniform(.28, .52)
                p.tube('timber', (x, .05, .62), (x, -.04, .65), .010, n=4)
                if t.row['goods'] == 'clothes':
                    for q in (-1, 0, 1):
                        p.tube('plaster', (x + q * .05, -.01, .60 - h), (x + q * .012, -.01, .62), .036, .014, n=5, tint=r.choice(((.42, .34, .24), (.34, .40, .30), (.55, .30, .22))))
                elif k < .45:                          # a tool: its haft and its head
                    p.tube('timber', (x, -.01, .62 - h), (x, -.01, .62), .012, n=5)
                    p.box('bits', x - .06, -.03, .60 - h, x + .06, .01, .65 - h, .006, tint=(.5, .5, .5))
                else:
                    with p.at(x, -.02, .62 - h):
                        p.lathe('mat' if k < .75 else 'bits', [(.02, 0), (.085, .05), (.09, .14), (.05, .19), (0, .19)], n=8, uv0=(.03, .04), w=.4, tint=STRAW if k < .75 else CLAY)
                    p.tube('bits', (x, -.02, .80 - h), (x, -.02, .64), .006, n=3, caps=False, uvw=lambda a, b: (.75 + .02 * b, .1 + .3 * a))
            return
        x = -w / 2 + .16
        while x < w / 2 - .1:
            k, q = r.random(), r.uniform(.13, .19)
            with p.at(x, .22 - q - r.uniform(0, .05), 0):
                if k < .4:
                    p.lathe('bits', [(q * .6, 0), (q, q * 1.2), (q * .8, q * 2.2), (q * .5, q * 2.6), (q * .6, q * 2.8), (0, q * 2.8)], n=11, uv0=(.03, .04), w=.4, tint=r.choice((CLAY, DARK)))
                elif k < .75:
                    p.lathe('mat', [(q * .8, 0), (q, q * 1.1), (q * .9, q * 1.7), (0, q * 1.75)], n=11, uv0=(0, 0), w=1., tint=STRAW)
                else:
                    p.lathe('plaster', [(q, 0), (q * 1.1, q * .7), (q * .7, q * 1.7), (q * .25, q * 2.), (q * .4, q * 2.3), (0, q * 2.2)], n=9, uv0=(0, 0), w=.5, tint=(.66, .54, .38))
            x += q * 2 + r.uniform(.03, .10)


def furniture(room, record):
    """A Piece to draw for everything the furnishing puts in a room, already where it stands."""
    p = Piece('Standins')
    for d in record['doors']:                          # the exterior's own leaf, shut
        x, y, z, a = d['position']
        w = .62 * d['leaves']
        with p.at(x, y, z, a=a):
            top = 2.25 if d['leaves'] == 1 else 3.0
            for i in range(m := round(w / .13)):        # standing boards
                p.box('timber', -w + 2 * w * i / m + .003, -.10, 0, -w + 2 * w * (i + 1) / m - .003, -.03 + .008 * (i % 2), top, .012, 'z', tint=(.80 - .05 * (i % 3), .70 - .05 * (i % 3), .60 - .04 * (i % 3)), turn=1)
            for u in range(16):                         # its ring
                a, b = 2 * pi * u / 16, 2 * pi * (u + 1) / 16
                p.tube('bits', (w * .62 + .07 * cos(a), .012, 1.12 + .07 * sin(a)), (w * .62 + .07 * cos(b), .012, 1.12 + .07 * sin(b)), .010, n=5, caps=False, tint=(.6, .55, .5))
            for h in (.35, 1.05, 1.8):
                p.box('timber', -w, -.03, h, w, .005, h + .14, .012, 'Y', tint=(.7, .6, .5))
    for t in room.things.values():
        if t.piece.get('run'):
            _run(p, t)
            continue
        if t.piece.get('form', '').startswith('made:tsonac:'):       # our own: the very model that is exported
            from interior import beds
            c, s = cos(t.pose[3]), sin(t.pose[3])
            R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
            for m, faces in beds.bed(t.row['piece']).tri.items():
                p.tri.setdefault(m, []).extend((q @ R + t.pose[:3], uv, n @ R, k) for q, uv, n, k in faces)
            continue
        mat, tint = OF.get(t.row['piece'], ('timber', (.92, .84, .74)))
        if t.row['piece'] in ('hide frame', 'loom'):    # the held ones are of the same kind as ours
            from interior import fittings
            q = fittings.hideframe(1.30, 1.95) if t.row['piece'] == 'hide frame' else fittings.loom(1.40, 1.95)
            back = t.piece['size'][1] / 2
            c, s = cos(t.pose[3]), sin(t.pose[3])
            R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
            for m, faces in q.tri.items():
                p.tri.setdefault(m, []).extend(((v + (0, back, 0)) @ R + t.pose[:3], uv, n @ R, k) for v, uv, n, k in faces)
            continue
        if _shaped(p, t, mat, tint):
            continue
        ls = t.layers()
        if t.piece['kind'] in ('shelf', 'hung') and (t.piece['tops'] or t.row['piece'] == 'cloak pegs'):     # its boards and posts, not the box round them
            q = np.concatenate([np.array(o) for l in t.piece['layers'] for o in l['outlines']])
            (x0, y0), (x1, y1), h = q.min(0), q.max(0), t.piece['layers'][-1]['z'][1]
            f = t.piece['front']
            back = {'+x': (x0, y0, x0 + .03, y1), '-x': (x1 - .03, y0, x1, y1), '+y': (x0, y0, x1, y0 + .03), '-y': (x0, y1 - .03, x1, y1)}[f]
            with p.at(*t.pose[:3], a=t.pose[3]):
                if t.row['piece'] == 'cloak pegs':
                    p.box('timber', *back[:2], h - .16, *back[2:], h - .04, .01, 'Y')
                    side = f[1] == 'x'
                    n = 3
                    if 'bow' in t.row.get('why', ''):   # bows on their strings, and a quiver of arrows
                        g = ((back[0] + back[2]) if side else (back[1] + back[3])) / 2 + .05 * (1 if f[0] == '+' else -1)
                        at = (lambda e, z: (g, e, z)) if side else (lambda e, z: (e, g, z))
                        a0, a1 = (y0, y1) if side else (x0, x1)
                        for e, L in ((.18, 1.12), (.52, 1.0)):
                            c, z1 = a0 + (a1 - a0) * e, h - .04
                            q = [at(c + .17 * (1 - (2 * k / 10 - 1) ** 2) + .03 * abs(2 * k / 10 - 1) ** 6, z1 - L * k / 10) for k in range(11)]
                            for k in range(10):
                                p.tube('timber', q[k], q[k + 1], .017 - .0018 * abs(k - 4.5), .017 - .0018 * abs(k - 3.5), n=7, tint=(.70, .50, .34))
                            p.tube('bits', q[0], q[-1], .004, n=4, caps=False, uvw=lambda u, v: (.75 + .02 * v, .1 + .3 * u))
                        c = a0 + (a1 - a0) * .86
                        p.tube('plaster', at(c, h - .78), at(c + .05, h - .22), .045, .060, n=10, tint=(.42, .28, .18))
                        for k in range(6):
                            p.tube('timber', at(c + .02 + .012 * k, h - .3), at(c + .012 * k + .035, h - .04 - .02 * (k % 3)), .006, n=4, tint=(.8, .7, .5))
                            p.tube('plaster', at(c + .012 * k + .028, h - .12 - .02 * (k % 3)), at(c + .012 * k + .035, h - .04 - .02 * (k % 3)), .014, .010, n=4, tint=(.30, .52, .44))
                        n = 0
                    for i in range(n):                  # cloaks, gathered at the peg
                        c = (y0 if side else x0) + ((y1 - y0) if side else (x1 - x0)) * (i + .5) / n
                        hw, tone, foot = p.rng.uniform(.07, .16), p.rng.choice(((.42, .34, .24), (.34, .40, .30), (.55, .30, .22), (.52, .46, .36), (.26, .30, .34), (.60, .48, .26))), p.rng.uniform(0, .42) * min(1, h - .3)
                        g = (back[0] + back[2]) / 2 if side else (back[1] + back[3]) / 2
                        g += .04 * (1 if f[0] == '+' else -1)
                        for k in range(5):              # folds
                            u = c + (k - 2) * hw * .42
                            v, q = c + (k - 2) * hw * .34, h - .26      # gathered at the peg, out over the shoulder of the cloth, then straight down
                            at = (lambda e, z: (g, e, z)) if side else (lambda e, z: (e, g, z))
                            p.tube('plaster', at(v, q), at(c + (k - 2) * .012, h - .08), .034, .012, n=6, tint=tone)
                            p.tube('plaster', at(u, foot + .05 + .04 * (k % 2)), at(v, q), .036, .034, n=6, tint=tone)
                    continue
                for z in [o['z'] for o in t.piece['tops']]:
                    p.box('timber', x0, y0, z - .035, x1, y1, z, .006, 'z')
                if h > .6:
                    for u, v in ((x0, y0), (x1 - .06, y0), (x0, y1 - .06), (x1 - .06, y1 - .06)):
                        p.box('timber', u, v, 0, u + .06, v + .06, h, .008, 'z')
                side = f[1] == 'x'
                lo, hi = (y0, y1) if side else (x0, x1)
                m = max(1, round((hi - lo) / .16))
                for i in range(m):                      # a back of standing boards
                    a, b = lo + (hi - lo) * i / m + .002, lo + (hi - lo) * (i + 1) / m - .002
                    q = (back[0], a, back[2], b) if side else (a, back[1], b, back[3])
                    k = p.rng.uniform(.50, .66)
                    p.box('timber', q[0], q[1], .1 if h > .6 else 0, q[2], q[3], h - .02, .004, 'z', turn=int(h > .6), tint=(k, k * .92, k * .82))
            continue
        size, (mx, my) = t.piece['size'], t.piece['middle']
        if t.row['piece'].startswith('drying') or t.row['piece'] == 'feather hanging':      # leaves tied at the top; plumes from one boss
            r = p.rng
            with p.at(*t.pose[:3], a=t.pose[3]):
                if t.row['piece'].startswith('drying'):
                    p.tube('bits', (mx, my, size[2] * .8), (mx, my, size[2]), .006, n=4, uvw=lambda a, b: (.75 + .02 * b, .1 + .3 * a))
                    for i in range(26):
                        a, k = r.random() * 6.28, r.uniform(.3, 1.)
                        x, y, z = mx + size[0] * .42 * k * cos(a), my + size[1] * .42 * k * sin(a), size[2] * r.uniform(.0, .3)
                        p.tube('plaster', (x, y, z), (mx + (x - mx) * .15, my + (y - my) * .15, size[2] * .85), .020, .006, n=4, tint=r.choice(((.36, .44, .22), (.46, .50, .28), (.50, .44, .26))))
                else:
                    side = t.piece['front'][1] == 'x'
                    W, H = size[1 if side else 0] * .49, size[2]
                    out = -.5 * size[0 if side else 1] * (1 if t.piece['front'][0] == '-' else -1)
                    at = (lambda e, o, z: (mx + out * o, my + e, z)) if side else (lambda e, o, z: (mx + e, my + out * o, z))
                    for ring, (m, k, o) in enumerate(((15, 1., .2), (11, .70, .5))):       # two ranks of plumes, the short ones before the long
                        for i in range(m):
                            a = pi * (i + .5) / m + r.uniform(-.03, .03)
                            u, v = np.array((cos(a), sin(a))), np.array((-sin(a), cos(a)))
                            L = k * r.uniform(.90, 1.) * min(W / max(abs(u[0]), .01), H * .86 / max(u[1], .01), max(W, H * .86))
                            c = (((.22, .60, .52), (.78, .24, .18), (.88, .74, .36)), ((.86, .80, .66), (.20, .42, .44), (.62, .20, .16)))[ring][i % 3]
                            pt = lambda f, w: at(*(lambda q: (q[0], o + .35 * f, H * .12 + q[1]))(u * L * f + v * w))
                            for sd in (-1, 1):
                                w = [(.18, .004), (.45, .026), (.74, .040), (.92, .030), (1., .004)]
                                for (f0, w0), (f1, w1) in zip(w, w[1:]):
                                    dark = .62 if f1 > .92 else 1 if sd > 0 else .84
                                    p.face('plaster', [pt(f0, 0), pt(f0, sd * w0), pt(f1, sd * w1), pt(f1, 0)], tint=tuple(q * dark for q in c), two=True)
                            p.tube('bits', pt(.05, 0), pt(.95, 0), .004, .0015, n=3, caps=False, tint=(.9, .84, .7))
                    for f in range(6):                  # bound with cord to a half round of cane
                        p.tube('bits', at(-.12 + .015 * abs(f - 2.5), .75, H * .03 + .022 * f), at(.12 - .015 * abs(f - 2.5), .75, H * .03 + .022 * f), .012, n=5, uvw=lambda a, b: (.75 + .05 * b, .1 + .3 * a))
            continue
        for a, b, outs in ls:
            for q in outs:
                _prism(p, mat, q, a, max(b, a + .008), tint)
        if t.row['piece'] == 'woven panel':             # the rod it hangs by, and its two cords
            f = t.piece['front']
            with p.at(*t.pose[:3], a=t.pose[3]):
                g = (.5 * size[0 if f[1] == 'x' else 1] + .012) * (1 if f[0] == '+' else -1)
                at = (lambda e, z: (mx + g, my + e, z)) if f[1] == 'x' else (lambda e, z: (mx + e, my + g, z))
                e = size[1 if f[1] == 'x' else 0] / 2
                p.tube('timber', at(-e - .08, size[2] - .03), at(e + .08, size[2] - .03), .024, n=8, tint=(.62, .48, .36))
                for k in range(7):                      # its loops over the rod
                    q = e * (k / 3 - 1) * .92
                    p.box('mat', *np.minimum(at(q - .02, size[2] - .075), at(q + .02, size[2])) - .008, *np.maximum(at(q - .02, size[2] - .075), at(q + .02, size[2])) + .008, .004, tint=(.80, .40, .26))
                for s in (-1, 1):
                    p.tube('bits', at(s * e * .8, size[2]), at(0, size[2] + .16), .006, n=4, caps=False, uvw=lambda a, b: (.75 + .02 * b, .1 + .3 * a))
    return p


# What the words of a goods row call for: each word brings its own things, so that a table of arrows does not look like a table of supper.
WORDS = {'bottle essence draught jar potion crock sap filled': 'bottle bottle jar', 'bread loaf': 'loaf', 'meal supper dishes pot bowls bowl stew': 'bowl bowl cup spoon loaf jar', 'cups mugs': 'cup cup', 'jug': 'jar', 'fruit honey': 'fruits fruits',
         'fish meat leaf': 'fish fish fish', 'pelt tunic coat robe folded cloth washing': 'cloth', 'knife knives scraper chisel file blade tongs points auger tools': 'knife bar knife', 'mallet hammer': 'mallet', 'chisel rasp file auger tool': 'toolpot', 'practice cut carving carved piece figure figures argued': 'figure figure', 'cards': 'open', 'boots gloves': 'cloth', 'lamp horn whistle flute': 'lamp', 'mortar': 'mortar', 'arrow feather quiver': 'arrows arrows',
         'cord rope strap snare': 'coil', 'stone slab pattern template sample wedge': 'stone stone', 'root flour egg dough': 'root root bowl', 'scroll letter roll drawing claims register judgement dream teaching receipt price tally figures': 'scroll scroll open', 'book': 'book',
         'herb': 'herbs herbs', 'spoon ladle scoop': 'spoon', 'carved toy animals serpent': 'stone jar', 'hide skin': 'cloth', 'soap': 'box'}
WIDE = dict(scroll=.13, open=.17, book=.13, cup=.05, bowl=.10, jar=.075, loaf=.10, bar=.14, box=.10, bundle=.10, fruits=.19, toolpot=.09, figure=.07, lamp=.10, mortar=.10, bottle=.05, spoon=.12, fruit=.05, fish=.17, cloth=.17, knife=.13, mallet=.15, arrows=.34, coil=.12, stone=.10, root=.10, herbs=.15)


def _kinds(g):
    """The kinds of thing a goods row speaks of; its own class of goods where its words call for nothing here."""
    said = re.findall(r'[a-z]+', str(g.get('why', '')).lower())
    out = [k for ws, ks in WORDS.items() if any(a.startswith(w.rstrip('s')) for w in ws.split() for a in said) for k in ks.split()]
    return (out * 2 if out else []) + dict(papers=['scroll', 'open', 'book', 'scroll', 'box'], kitchen=['bowl', 'jar', 'cup', 'loaf', 'spoon'], tools=['bar', 'knife', 'mallet', 'box', 'coil']).get(g['goods'], ['jar', 'bowl', 'box', 'cup', 'bundle', 'cloth'])[:0 if len(out) > 1 else 3 if out else 9]


def _thing(p, k, r, tone):
    """One loose thing on the board under it, lying as such a thing lies."""
    tip = lambda a, b, r0, r1, m='timber', n=5, c=(.8, .7, .6): p.tube(m, a, b, r0, r1, n=n, tint=c)
    iron = lambda *a: p.box('bits', *a, .003, 'z', tint=(.55, .55, .55))
    if k == 'bottle':
        h = r.uniform(.8, 1.3)
        p.lathe('bits', [(.030, 0), (.040, .012), (.042, .075 * h), (.016, .105 * h), (.014, .140 * h), (.020, .146 * h), (0, .146 * h)], n=9, uv0=(.03, .04), w=.4, tint=r.choice(((.40, .66, .58), (.72, .42, .28), (.50, .44, .66), (.80, .72, .46))))
    elif k == 'spoon':
        tip((-.11, 0, .012), (.05, 0, .012), .007, .006)
        p.lathe('timber', [(.02, 0), (.034, .012), (.036, .022), (0, .012)], n=8, uv0=(0, 0), w=.2, tint=(.8, .7, .6))
    elif k == 'fruit':
        q = r.uniform(.034, .048)
        p.lathe('plaster', [(q * .45, 0), (q * .92, q * .45), (q, q * .95), (q * .7, q * 1.55), (q * .15, q * 1.75), (0, q * 1.65)], n=9, uv0=(0, 0), w=.2, tint=r.choice(((.80, .46, .18), (.66, .24, .14), (.62, .60, .22), (.84, .66, .28))))
    elif k == 'fruits':                                 # a shallow basket, heaped
        p.lathe('mat', [(.09, 0), (.13, .02), (.155, .06), (.162, .066), (.15, .066), (.12, .03), (0, .02)], n=14, uv0=(0, 0), w=1., tint=STRAW)
        c = r.choice(((.80, .46, .18), (.66, .24, .14), (.62, .60, .22), (.84, .66, .28)))
        for i in range(11):
            a, d, q = 2.4 * i, .038 * i ** .5 if i else 0, r.uniform(.030, .038)
            with p.at(d * cos(a), d * sin(a), .066 - .28 * d, a=a):
                p.lathe('plaster', [(q * .45, -q * .5), (q * .95, 0), (q, q * .5), (q * .65, q * 1.1), (0, q * 1.2)], n=8, uv0=(0, 0), w=.2, tint=tuple(v * r.uniform(.8, 1.1) for v in c))
    elif k == 'toolpot':                                # a crock of handles and points
        p.lathe('bits', [(.045, 0), (.058, .02), (.056, .10), (.062, .11), (.050, .11), (0, .03)], n=11, uv0=(.03, .04), w=.4, tint=CLAY)
        for i in range(6):
            a, q = i * 1.05, r.uniform(.16, .25)
            u = np.array((cos(a) * .065, sin(a) * .065, q))
            tip((cos(a) * .02, sin(a) * .02, .03), u, .008, .012, c=r.choice(((.8, .66, .5), (.6, .46, .34))))
            if i % 2:
                p.tube('bits', u, u * 1.22, .010, .013, n=4, tint=(.62, .62, .62))
    elif k == 'figure':                                 # a small carved beast sitting on its tail
        c = r.choice(((1, .95, .84), (.56, .72, .64), (.70, .52, .40)))
        m = 'timber' if c[0] == .70 else 'slab'
        h = r.uniform(.8, 1.3)
        p.box(m, -.045, -.040, 0, .045, .040, .020 * h, .006, 'z', tint=c)
        with p.at(0, 0, .020 * h):
            p.lathe(m, [(.034, 0), (.040, .03 * h), (.028, .075 * h), (.016, .09 * h), (0, .09 * h)], n=8, uv0=(0, 0), w=.3, tint=c)
        tip((0, .006, .10 * h), (0, -.052, .118 * h), .024, .011, m, 6, c)
        for t in (-1, 1):
            tip((t * .020, 0, .07 * h), (t * .028, -.034, .022 * h), .010, .008, m, 5, c)
            tip((t * .010, .012, .125 * h), (t * .016, .034, .15 * h), .008, .002, m, 4, c)
    elif k == 'lamp':
        p.lathe('bits', [(.035, 0), (.06, .02), (.075, .04), (.07, .055), (.02, .06), (0, .05)], n=12, uv0=(.03, .04), w=.4, tint=(.70, .56, .36))
        tip((.05, 0, .045), (.105, 0, .058), .018, .012, 'bits', 6, (.70, .56, .36))
    elif k == 'mortar':
        p.lathe('slab', [(.05, 0), (.06, .02), (.045, .035), (.080, .10), (.083, .11), (.07, .11), (0, .05)], n=12, uv0=(0, 0), w=.4, tint=(.85, .82, .75))
        tip((0, 0, .08), (.07, .03, .20), .012, .018, 'slab', 6, (.75, .72, .65))
    elif k == 'loaf':                                   # scored across, floured
        for i in range(6):
            w0, w1 = (sin(pi * (i + .15) / 6.3), sin(pi * (i + 1.15) / 6.3))
            for j in range(6):
                a, b = pi * j / 6, pi * (j + 1) / 6
                q = lambda x, w, t: (x, .055 * w * cos(t), .062 * w * sin(t) * (1 - .10 * (i % 2)))
                p.face('plaster', [q(-.10 + .033 * i, w0, a), q(-.10 + .033 * (i + 1), w1, a), q(-.10 + .033 * (i + 1), w1, b), q(-.10 + .033 * i, w0, b)], tint=((.70, .46, .24), (.84, .64, .40))[j in (2, 3) and i % 2])
    elif k == 'fish':                                   # on its side, tail to one end
        c, w = r.choice(((.60, .48, .34), (.50, .42, .34), (.68, .56, .38))), []
        for x, b, z in ((-.17, .006, .010), (-.10, .034, .030), (.0, .046, .036), (.09, .034, .030), (.15, .010, .014)):
            w.append([(x, b * cos(a), z * .5 + z * .5 * sin(a) + .002) for a in (2 * pi * i / 8 for i in range(8))])
        for a, b in zip(w, w[1:]):
            for i in range(8):
                p.face('plaster', [a[i], b[i], b[(i + 1) % 8], a[(i + 1) % 8]][::-1], tint=tuple(v * (.75 if i in (0, 7) else 1) for v in c))
        p.face('plaster', [(-.165, 0, .010), (-.235, -.040, .006), (-.215, 0, .008), (-.235, .040, .006)][::-1], tint=tuple(.7 * v for v in c), two=True)
    elif k == 'cloth':                                  # folded twice
        c = r.choice(((.60, .34, .24), (.38, .46, .36), (.74, .64, .46), (.44, .40, .52)))
        for i in range(3):
            d = .004 * r.uniform(-1, 1)
            p.box('plaster', -.15 + d, -.11 - d, .022 * i, .15 + d, .11 - d, .022 * i + .021, .009, tint=tuple(v * (1 - .06 * (i % 2)) for v in c))
    elif k == 'knife':
        tip((-.12, 0, .012), (-.01, 0, .012), .012, .010)
        iron(-.01, -.012, .006, .10, .010, .010)
        p.face('bits', [(.10, -.012, .010), (.135, .004, .010), (.10, .010, .010)], tint=(.55, .55, .55))
    elif k == 'mallet':
        tip((-.14, 0, .034), (.09, 0, .034), .012, .013)
        tip((.09, -.065, .036), (.09, .065, .036), .036, .036, n=9, c=(.72, .6, .48))
    elif k == 'arrows':                                 # a sheaf, tied
        for i in range(7):
            y, z = .016 * (i % 4 - 1.5), .008 + .013 * (i // 4)
            tip((-.32, y, z), (.30, y, z), .0045, .0045, n=4, c=(.86, .74, .56))
            for t in (-1, 1):
                p.face('plaster', [(-.31, y, z), (-.22, y, z), (-.24, y + t * .010, z + .012), (-.30, y + t * .012, z + .014)], tint=(.80, .76, .66) if i % 3 else (.62, .26, .18), two=True)
            iron(.30, y - .007, z - .003, .335, y + .007, z + .003)
        p.box('bits', -.01, -.036, 0, .012, .036, .036, .006, tint=(.7, .6, .4))
    elif k == 'coil':
        for i in range(3):
            q = .095 - .012 * (i % 2)
            for j in range(14):
                a, b = 2 * pi * j / 14, 2 * pi * (j + 1) / 14
                p.tube('bits', (q * cos(a), q * sin(a), .011 + .017 * i), (q * cos(b), q * sin(b), .011 + .017 * i), .011, n=5, caps=False, uvw=lambda e, f: (.75 + .05 * f, .1 + .1 * e))
    elif k == 'stone':
        w, d, h = r.uniform(.05, .09), r.uniform(.04, .07), r.uniform(.02, .06)
        p.box('slab', -w, -d, 0, w, d, h, .008, 'z', jit=.006, tint=r.choice(((1, .96, .88), (.78, .86, .80), (.86, .72, .62))))
    elif k == 'root':
        c = r.choice(((.72, .46, .28), (.82, .76, .60), (.56, .34, .38)))
        tip((-.09, 0, .020), (.02, .004, .026), .005, .024, 'plaster', 7, c)
        tip((.02, .004, .026), (.05, .004, .026), .024, .012, 'plaster', 7, c)
        tip((.05, .004, .026), (.13, r.uniform(-.03, .03), .014), .010, .016, 'plaster', 4, (.34, .44, .20))
    elif k == 'herbs':
        for i in range(8):
            b = (i - 3.5) * .012
            tip((-.10, b * .3, .010), (.12, b * 2.2, .012 + .004 * (i % 3)), .004, .012, 'plaster', 4, r.choice(((.36, .44, .22), (.46, .50, .28), (.52, .46, .30))))
        p.box('bits', -.07, -.016, 0, -.052, .016, .026, .004, tint=(.7, .6, .4))
    elif k == 'open':                                   # a sheet held flat at both ends
        p.face('plaster', [(-.15, -.10, .004), (.15, -.10, .004), (.15, .10, .004), (-.15, .10, .004)], tint=(.95, .86, .66))
        for i in range(6):
            p.face('plaster', [(-.11, .070 - .024 * i, .0055), (.05 + .02 * (i * 3 % 4), .070 - .024 * i, .0055), (.05 + .02 * (i * 3 % 4), .076 - .024 * i, .0055), (-.11, .076 - .024 * i, .0055)], tint=(.30, .22, .16))
        for e in (-.15, .15):
            tip((e, -.105, .014), (e, .105, .014), .014, .014, 'plaster', 7, (.92, .82, .62))
    else:
        return False
    return True


def loose(p, rows, room, record):
    """A handful of plain things on every top that has goods."""
    r = p.rng
    for g in (g for g in rows if g.get('role') == 'goods'):
        on, kinds = g['put'].get('on'), _kinds(g)
        if on in room.things:
            t = room.things[on]
            tops = [(t.world(o['outline']), t.pose[2] + o['z']) for o in t.piece['tops']]
        elif on in room.parts:
            q = room.parts[on]
            w, d = q['extent'][0] / 2, q['extent'][1] / 2
            c, s = cos(q['turn']), sin(q['turn'])
            tops = [(np.array([(q['at'][0] + c * u - s * v, q['at'][1] + s * u + c * v) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]), q['at'][2] + q['extent'][2])]
            if g.get('height') is None and on.startswith('shelf'):
                tops += [(tops[0][0], tops[0][1] - .5)]
        else:
            continue
        for q, z in tops:
            lo, hi = q.min(0) + .10, q.max(0) - .10
            size = np.maximum(hi - lo, 0)
            n = max(1, round({'few': 3, 'some': 9, 'full': 16}.get(g['amount'], 4) * min(1.6, max(size.max(), .3) / 1.2)))
            had = []
            for _ in range(n * 6):
                x, y = (lo[0] + size[0] * r.random(), lo[1] + size[1] * r.random())
                k = r.choice(kinds)
                rad = WIDE[k]
                if any(np.hypot(x - a, y - b) < rad + c for a, b, c in had):
                    continue
                had.append((x, y, rad))
                tone = r.choice((CLAY, PALE, STRAW, DARK, (.55, .72, .62), (.80, .48, .36)))
                with p.at(x, y, z, a=r.random() * 2 * pi):
                    if _thing(p, k, r, tone):
                        pass
                    elif k in ('bowl', 'cup', 'jar', 'loaf', 'bundle'):
                        prof = dict(bowl=[(.045, 0), (.09, .035), (.10, .06), (.085, .055), (0, .02)], cup=[(.03, 0), (.042, .03), (.04, .085), (.032, .08), (0, .02)], jar=[(.045, 0), (.072, .06), (.06, .13), (.035, .15), (.045, .18), (0, .18)],
                                    loaf=[(.09, 0), (.10, .03), (.06, .07), (0, .08)], bundle=[(.05, 0), (.09, .05), (.03, .11), (.05, .15), (0, .14)])[k]
                        p.lathe('bits', prof, n=11, uv0=(.03, .04), w=.4, tint=tone)
                        if k == 'bowl' and g['goods'] == 'kitchen':       # there is food in it
                            with p.at(0, 0, .040):
                                p.lathe('plaster', [(.088, 0), (.05, .008), (0, .010)], n=9, uv0=(0, 0), w=.2, tint=r.choice(((.50, .30, .14), (.62, .52, .26), (.36, .40, .18))))
                    elif k == 'scroll':
                        p.tube('plaster', (-.13, 0, .025), (.13, 0, .025), .022, n=6, tint=(.95, .86, .66))
                    elif k == 'bar':
                        p.box('timber', -.14, -.012, 0, .02, .012, .024, .004, 'z')
                        p.box('bits', .02, -.018, 0, .14, .018, .02, .004, 'z', tint=(.5, .5, .5))
                    else:
                        w = (.11, .08, .045) if k == 'book' else (.09, .06, .07)
                        p.box('timber' if k == 'box' else 'plaster', -w[0], -w[1], 0, w[0], w[1], w[2], .006, 'z', tint=tone if k == 'book' else (.9, .8, .7))
                if len(had) >= n:
                    break
    return p
