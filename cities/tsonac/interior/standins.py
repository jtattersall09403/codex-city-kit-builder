"""What the pictures show where the game's own furniture and loose things will stand. Never exported.

Pieces of our own make (beds.py) are drawn as they are. The held pieces cannot be drawn here, so the common ones are drawn at their measured size as such a thing is made, the rest as their measured outline, and each `goods` row is a few plain bowls,
jars, bundles and scrolls. skyrim-argonia lays the real ones.
"""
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
ROUND = {'tall jar': _JAR, 'wide jar': _POT, 'murk jar': _JAR, 'lidded basket': _TUB, 'deep basket': _TUB, 'wide basket': _OPEN, 'net basket': _OPEN, 'fish basket': _OPEN, 'cooking pot': _OPEN}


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
        elif word in ('small table', 'work table', 'bench'):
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
                wood(-lx, -.03, .14, lx, .03, .21, k=.85)
        elif word == 'stool':
            p.lathe('timber', [(0, h - .055), (x * .92, h - .055), (x, h - .045), (x, h - .012), (x * .94, h), (0, h)], n=18, uv0=(0, 0), w=.6, tint=tint)
            for i in range(3):
                a = 2 * pi * i / 3 + .5
                p.tube('timber', (x * .86 * cos(a), x * .86 * sin(a), 0), (x * .55 * cos(a), x * .55 * sin(a), h - .05), .022, .028, n=7, tint=tint)
        elif word == 'rope coil':
            for i in range(4):
                q, z = min(x, y) - .03 - .012 * (i % 2), .028 + .032 * i
                for j in range(18):
                    a, b = 2 * pi * j / 18, 2 * pi * (j + 1) / 18
                    p.tube('bits', (q * cos(a), q * sin(a), z), (q * cos(b), q * sin(b), z), .022, n=6, caps=False, uvw=lambda e, f: (.75 + .05 * f, .1 + .1 * e))
        elif word == 'firewood':
            for i in range(17):
                row = 0 if i < 6 else 1 if i < 11 else 2 if i < 15 else 3
                k = i - (0, 6, 11, 15)[row]
                q = h / 8.2
                p.tube('timber', (-x + r.uniform(0, .06), -y + q + q * row + k * (d - 2 * q - 2 * q * row) / max(1, (5, 4, 3, 1)[row]), q + 1.75 * q * row), (x - r.uniform(0, .06), -y + q + q * row + k * (d - 2 * q - 2 * q * row) / max(1, (5, 4, 3, 1)[row]), q + 1.75 * q * row), q * r.uniform(.8, .98), n=7, tint=tint)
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
            p.box('timber', -w, -.10, 0, w, -.03, 2.25 if d['leaves'] == 1 else 3.0, .01, 'z', tint=(.8, .7, .6))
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
                    for i in range(n):                  # cloaks, gathered at the peg
                        c = (y0 if side else x0) + ((y1 - y0) if side else (x1 - x0)) * (i + .5) / n
                        hw, tone, foot = .10 + .02 * (i % 2), ((.42, .34, .24), (.34, .40, .30), (.55, .30, .22))[(i + len(t.id)) % 3], .02 + .16 * (i % 3)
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
                p.box('timber', *back[:2], .1 if h > .6 else 0, *back[2:], h - .02, .004, 'z')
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
                    for i in range(13):
                        a = pi * (i + .5) / 13
                        u, v = size[1 if side else 0] * .48 * cos(a), size[2] * (.12 + .86 * sin(a))
                        end = (mx, my + u, v) if side else (mx + u, my, v)
                        p.tube('plaster', (mx, my, size[2] * .10), end, .016, .034, n=5, tint=((.22, .60, .52), (.78, .24, .18), (.88, .74, .36))[i % 3])
                    p.box('bits', mx - .07, my - .03, 0, mx + .07, my + .03, .15, .01, 'z', tint=(.9, .8, .6))
            continue
        for a, b, outs in ls:
            for q in outs:
                _prism(p, mat, q, a, max(b, a + .008), tint)
    return p


def loose(p, rows, room, record):
    """A handful of plain things on every top that has goods."""
    r = p.rng
    for g in (g for g in rows if g.get('role') == 'goods'):
        on = g['put'].get('on')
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
            n = max(1, round({'few': 2, 'some': 5, 'full': 9}.get(g['amount'], 4) * min(1.6, max(size.max(), .3) / 1.2)))
            had = []
            for _ in range(n * 6):
                x, y = (lo[0] + size[0] * r.random(), lo[1] + size[1] * r.random())
                k = r.choice(dict(papers=('scroll', 'scroll', 'book', 'cup'), kitchen=('bowl', 'jar', 'cup', 'loaf', 'bowl'), tools=('bar', 'bar', 'box', 'jar')).get(g['goods'], ('jar', 'bowl', 'box', 'cup', 'bundle')))
                rad = dict(scroll=.13, book=.13, cup=.05, bowl=.10, jar=.075, loaf=.10, bar=.14, box=.10, bundle=.10)[k]
                if any(np.hypot(x - a, y - b) < rad + c for a, b, c in had):
                    continue
                had.append((x, y, rad))
                tone = r.choice((CLAY, PALE, STRAW, DARK, (.55, .72, .62), (.80, .48, .36)))
                with p.at(x, y, z, a=r.random() * 2 * pi):
                    if k in ('bowl', 'cup', 'jar', 'loaf', 'bundle'):
                        prof = dict(bowl=[(.045, 0), (.09, .035), (.10, .06), (.085, .055), (0, .02)], cup=[(.03, 0), (.042, .03), (.04, .085), (.032, .08), (0, .02)], jar=[(.045, 0), (.072, .06), (.06, .13), (.035, .15), (.045, .18), (0, .18)],
                                    loaf=[(.09, 0), (.10, .03), (.06, .07), (0, .08)], bundle=[(.05, 0), (.09, .05), (.03, .11), (.05, .15), (0, .14)])[k]
                        p.lathe('bits', prof, n=9, uv0=(.03, .04), w=.4, tint=tone)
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
