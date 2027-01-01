"""How made things are put together: timber, iron, rope and stone, each joined the way a workman would have to.

These are the methods behind Gideon's dock cranes, gates and roofs (kits/blackwood/cranelift.py, kits/core/worked.py,
metalstock.py, polish.py), brought to the light kit's cost. They are methods, not pieces: a city sets its own sections,
bindings, heads and spacing, and must not copy Gideon's crane.

    S = craft.Stock('wood', wood.rows(), 2.)            # which sheet, its rows, metres it covers
    craft.member(m, a, b, .20, .24, S, 'beam0')         # hewn timber: grain along it, worn arrises, cut ends
    craft.hoop(m, at, axis, .20, .24, .09, IRON, 0)     # an iron band round it
    craft.pin(m, p, q, .016, IRON, 1)                   # a pin right through, with a head at each end
    craft.rope(m, path, .02, FIBRE, 'rope')

What makes a made thing look made
1. Real sizes. A crane post is 0.44 m thick, its arm 0.35 by 0.42, the brace a little less, the straps 0.18 wide. Things
   that carry weight are thick. Things that only close a gap are thin: 25 to 40 mm.
2. No sharp corner. Every arris is worn: 3 mm on wood, 6 mm on stone, 1.5 mm on iron, never more than a fifth of the
   thickness. The narrow face catches the light. `member` keeps the wide faces flat and rolls only the arris, by its
   normals, so it costs 16 triangles more than a box and no texture.
3. Every joint is explained. Where two timbers meet there is a band, a strap or a lashing, and a pin THROUGH both, whose
   head shows on both sides. A pin's head overlaps its plate and is seated 1 to 5 mm into it, so no gap can show.
4. Iron stands proud of the wood it holds: 6 % of the timber's width, at least 8 mm.
5. Timber never stands straight on wet stone. It sits in an iron shoe, or on a pad of harder stone, with the pad wider
   than the post by a hand (Gideon: 1.64 m plate under a 1.84 m plinth, posts inset 40 mm).
6. Rope goes where the load goes, touches every wheel at a tangent, and its laid strands follow it round. The end is
   whipped, tied off or buried. It is never a cylinder that stops in the air.
7. Things that repeat are not identical: turn a beam end for end, slide the grain, lean a band 1 degree. `seed` does it.
8. Spend triangles on the outline and at eye height. A pin above 4 m is two triangles of picture or nothing.
"""
from dataclasses import dataclass
import math
import numpy as np

ARRIS = dict(wood=.0031, stone=.0061, iron=.0014, bronze=.0014, glass=.0008)


@dataclass
class Stock:
    """Where a material's picture is. rows: {name: (v0, v1)} from the sheet's TOP; metres: what the sheet covers."""
    mat: str
    rows: dict
    metres: float = 2.
    kind: str = 'wood'
    whole: tuple = ()           # rows that carry their own two edges: laid across a piece from edge to edge
    hewn: float = 0.            # timber alone: 0 planed bars; 1 hewn by hand, with worn arrises, bowed faces and split boards (lite/joinery.py). .5 is good house work, 1.5 a wreck
    coat: bool = False          # straw alone: True and cover.thatch lays round bundles that wander, lite/reed.py, in place of ruled steps
    pole: tuple = ()            # timber alone: the rows a ROUND pole wears (works.pole), where a beam's rows show flat axe cuts. Empty: the beam's

    def v(self, row, t):
        a, b = self.rows[row]
        return 1 - (a + (b - a) * np.asarray(t, float))     # the light kit's v runs up

    def tall(self, row):
        a, b = self.rows[row]
        return (b - a) * self.metres


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def frame(a, b, up=(0, 0, 1)):
    """Along, across and up for a bar from a to b."""
    f = unit(np.subtract(b, a))
    up = np.asarray(up, float)
    if abs(f @ up) > .95:
        up = np.array([1., 0, 0]) if abs(f[0]) < .95 else np.array([0, 1., 0])
    r = unit(np.cross(f, up))
    return f, r, np.cross(r, f)


def _chance(seed, p):
    q = np.floor(np.asarray(p, float) * 50).astype(int)
    return np.random.default_rng([abs(int(seed)), *(int(v) & 0xffffffff for v in q)])


def member(m, a, b, w, h, stock, row, end='end', arris=None, up=(0, 0, 1), col=1., seed=0, taper=1., ends=(True, True)):
    """A squared timber or a dressed stone bar. w across, h along `up`. arris=0 for what is never seen close: 12 triangles.
    A stock that says `hewn` has its timbers of 7 cm and more by half a metre hewn: joinery.beam."""
    if stock.hewn and arris != 0 and min(w, h) >= .07 and math.dist(a, b) >= .5 and row not in stock.whole:
        from . import joinery
        return joinery.beam(m, a, b, w, h, stock, row, end, up, col, seed, taper, ends, stock.hewn)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, r, q = frame(a, b, up)
    L = np.linalg.norm(b - a)
    e = min(ARRIS.get(stock.kind, .003) * 2 if arris is None else arris, .22 * min(w, h))
    g = _chance(seed, a)
    u0 = g.random()
    k = stock.metres
    cut = lambda W, H: [(-W, -H), (W, -H), (W, H), (-W, H)]
    N = [-q, r, q, -r]
    P = []
    for c, s in ((a, 1.), (b, taper)):
        W, H = w * s / 2, h * s / 2
        P.append([(c + r * x + q * y) for x, y in cut(W, H)])
    for i in range(4):
        j = (i + 1) % 4
        t = r if i % 2 == 0 else q
        s = 1 if i in (0, 1) else -1
        d = t * s * e
        wide = w if i % 2 == 0 else h
        lay = 1. if row in stock.whole else min(1., wide / stock.tall(row))               # a face wider than its row is squeezed into it
        v0 = g.random() * (1 - lay)
        va, vb = stock.v(row, v0), stock.v(row, v0 + lay)
        u1 = u0 + .37 * i
        uv = [(u1, va), (u1 + L / k, va), (u1 + L / k, vb), (u1, vb)]
        A, B, C, D = P[0][i], P[1][i], P[1][j], P[0][j]
        _quad(m, stock.mat, [D - d, C - d, B + d, A + d], [uv[3], uv[2], uv[1], uv[0]], col, [N[i]] * 4)
        if e:                                               # the rolled arris takes the two faces' own normals
            n = N[j]
            t2 = q if i % 2 == 0 else r
            d2 = t2 * (1 if j in (0, 1) else -1) * e
            v2 = vb - (vb - va) * min(1., 1.3 * e / wide)       # its own strip of the same row, slid along: a mirrored knot shows
            u2 = u1 + .43
            _quad(m, stock.mat, [D + d2, C + d2, C - d, D - d], [(u2, v2), (u2 + L / k, v2), (u2 + L / k, vb), (u2, vb)], np.asarray(col) * 1.06 if np.ndim(col) == 0 else col, [n, n, N[i], N[i]])
    if end not in stock.rows and row in stock.whole:        # a metal bar is cut square and dressed: no end grain to show
        end = 'worn' if 'worn' in stock.rows else row
    if end in stock.rows:
        size = stock.tall(end) / k
        for on, (c, s, n) in zip(ends, ((a, 1., -f), (b, taper, f))):
            if not on:
                continue
            i = P[0] if n is not f else P[1]
            uu = math.floor(g.random() / size) * size       # one whole cut end out of the row
            fit = .98
            ring = [(uu + size * (.5 + fit * x), stock.v(end, .5 + fit * y)) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
            if e:                                           # eight corners, so the end meets the arrises
                pts, uvs = [], []
                for z in range(4):
                    y, x = i[z - 1], i[(z + 1) % 4]
                    for o, z2 in ((y, z - 1), (x, (z + 1) % 4)):
                        t = e / max(np.linalg.norm(o - i[z]), 1e-9)
                        pts.append(i[z] + (o - i[z]) * t)
                        uvs.append(np.asarray(ring[z]) * (1 - t) + np.asarray(ring[z2]) * t)
            else:
                pts, uvs = list(i), ring
            P2 = np.array(pts)
            fwd = np.cross(P2[1] - P2[0], P2[2] - P2[1]) @ n
            if fwd < 0:
                pts, uvs = pts[::-1], uvs[::-1]
            for z in range(1, len(pts) - 1):
                m.tris(stock.mat, [pts[0], pts[z], pts[z + 1]], [uvs[0], uvs[z], uvs[z + 1]], np.asarray(col) * .92 if np.ndim(col) == 0 else col)
    return f, r, q


def _quad(m, mat, P, uv, col, N):
    """A quad wound to face the way its normals point."""
    if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])) @ np.sum(N, 0) < 0:
        P, uv, N = P[::-1], uv[::-1], N[::-1]
    m.quad(mat, *P, uv, col, N)


def hoop(m, at, axis, w, h, tall, stock, row, up=(0, 0, 1), gauge=None, seed=0, col=1.):
    """An iron band round a squared timber: four faces and a rolled lip each side. 24 triangles. Stands proud by the rule."""
    at = np.asarray(at, float)
    f, r, q = frame(at, at + np.asarray(axis, float), up)
    gauge = gauge or max(.008, .058 * min(w, h))
    g = _chance(seed, at)
    lean = g.normal(0, .012, 2)
    f = unit(f + r * lean[0] + q * lean[1])
    lip = min(.35 * gauge, .2 * tall)
    u0 = g.random()
    k = stock.metres
    lay = 1. if row in stock.whole else min(1., (tall + 2 * gauge) / stock.tall(row))
    v0 = g.random() * (1 - lay)
    W, H = w / 2 + gauge, h / 2 + gauge
    C = [(-W, -H), (W, -H), (W, H), (-W, H)]
    N = [-q, r, q, -r]
    for i in range(4):
        j = (i + 1) % 4
        L = w if i % 2 == 0 else h
        p, o = [at + r * x + q * y for x, y in (C[i], C[j])]
        back = -N[i] * (gauge + .002)
        for s0, d0, s1, d1, n0, n1 in ((-tall / 2, back, -tall / 2 + lip, 0 * back, -f, N[i]), (-tall / 2 + lip, 0 * back, tall / 2 - lip, 0 * back, N[i], N[i]), (tall / 2 - lip, 0 * back, tall / 2, back, N[i], f)):
            va, vb = [stock.v(row, v0 + lay * (s / tall + .5)) for s in (s0, s1)]
            _quad(m, stock.mat, [o + f * s0 + d0, p + f * s0 + d0, p + f * s1 + d1, o + f * s1 + d1], [(u0 + L / k, va), (u0, va), (u0, vb), (u0 + L / k, vb)], col, [n0 * .5 + N[i] * .5, n0 * .5 + N[i] * .5, n1 * .5 + N[i] * .5, n1 * .5 + N[i] * .5])


def pin(m, a, b, r, stock, row, sides=6, heads=(True, True), head=1.6, col=1.):
    """A pin through the work from a to b. Only its heads are made: the shank is out of sight. 18 triangles a head."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = frame(a, b)
    for on, c, n in zip(heads, (a, b), (-f, f)):
        if not on:
            continue
        A = np.linspace(0, math.tau, sides, endpoint=False) * (-1 if n is f else 1)
        ring = lambda R, z: [c + (x * math.cos(t) + y * math.sin(t)) * R + n * z for t in A]
        g = _chance(3, c)
        u, v = g.random(), stock.v(row, .5)
        s = r * head / stock.metres
        low, top = ring(r * head, -.003), ring(r * head * .72, r * .55)
        tip = c + n * r * .75
        flat = [(u + s * math.cos(t), v + s * math.sin(t)) for t in A]
        for i in range(sides):
            j = (i + 1) % sides
            o = [unit(low[i] - c), unit(low[j] - c)]
            _quad(m, stock.mat, [low[i], low[j], top[j], top[i]], [flat[i], flat[j], (flat[j][0] * .7 + u * .3, flat[j][1] * .7 + v * .3), (flat[i][0] * .7 + u * .3, flat[i][1] * .7 + v * .3)], col, [o[0], o[1], unit(o[1] + n), unit(o[0] + n)])
            m.tris(stock.mat, [top[i], top[j], tip], [flat[i], flat[j], (u, v)], col, [unit(o[0] + n), unit(o[1] + n), n])


def turned(m, at, axis, profile, stock, row, sides=10, col=1., cap=True):
    """A turned or cast piece: profile is (distance along the axis, radius), in order. Bosses, wheels, drums, collars, and round poles.

    A wooden piece longer than two widths was cut along its grain: the grain runs up it, at its own size, and its ends show their
    rings. A shorter one is a slice or a rim, and the picture runs round it."""
    at = np.asarray(at, float)
    f, x, y = frame(at, at + np.asarray(axis, float))
    A = np.linspace(0, math.tau, sides, endpoint=False)
    P = np.array(profile, float)
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    big = P[:, 1].max()
    rings = [[at + f * z + (x * math.cos(t) + y * math.sin(t)) * r for t in A] for z, r in P]
    if stock.kind == 'wood' and np.ptp(P[:, 0]) > 4 * big:
        g = _chance(5, at)
        lay = min(1., math.pi * big / stock.tall(row))       # out to the far side and back within the row, so that it meets itself
        half = sides // 2
        t = g.random() * (1 - lay) + lay * np.r_[np.linspace(0, 1, half + 1), np.linspace(1, 0, sides - half + 1)[1:]]
        u0 = g.random()
        R = np.array(rings)
        R = np.concatenate([R, R[:, :1]], 1)
        m.grid(stock.mat, R, np.stack(np.broadcast_arrays((u0 + run / stock.metres)[:, None], stock.v(row, t)[None]), -1), col, True, flip=True)
        end = 'end' if 'end' in stock.rows else row
        size = stock.tall(end) / stock.metres
        for i, n in ((0, -f), (-1, f)) if cap else ():
            ring = rings[i][::-1] if n is f else rings[i]
            c = math.floor(g.random() / size) * size + size / 2
            uv = [(c + size * .48 * math.cos(q), float(stock.v(end, .5 + .48 * math.sin(q)))) for q in A]
            for j in range(1, sides - 1):
                m.tris(stock.mat, [ring[0], ring[j], ring[j + 1]], [uv[0], uv[j], uv[j + 1]], col)
        return
    # The picture runs round the piece along U, and across it in V within the row.
    us = np.linspace(0, max(1, round(math.tau * big / stock.metres * 4)) / 4, sides + 1)
    vs = stock.v(row, (run / max(run[-1], 0 if row in stock.whole else stock.tall(row))).clip(0, 1))
    R = np.array(rings)
    R = np.concatenate([R, R[:, :1]], 1)
    m.grid(stock.mat, R, np.stack(np.broadcast_arrays(us[None], vs[:, None]), -1), col, True, flip=True)
    if cap:
        for i, n in ((0, -f), (-1, f)):
            c = at + f * P[i, 0]
            ring = rings[i][::-1] if n is f else rings[i]
            s = P[i, 1] / stock.metres
            v = stock.v(row, .5)
            uv = [(.5 + s * math.cos(t), v + min(s, stock.tall(row) / stock.metres * .48) * math.sin(t)) for t in A]
            for j in range(1, sides - 1):
                m.tris(stock.mat, [ring[0], ring[j], ring[j + 1]], [uv[0], uv[j], uv[j + 1]], col)


def bent(m, path, w, h, stock, row, up=(0, 0, 1), arris=.012, taper=1., col=1., seed=0, edge=1.1, fine=False):
    """A steamed or grown timber: a squared section carried along a curve, the grain following it. 16 triangles a step, 12 for the
    ends. w across, h in the plane of the bend. taper: how much of the section is left at the far end.
    fine: the chamfer keeps the grain at its own width instead of drawing a hair of it across."""
    P = np.asarray(path, float)
    d = np.diff(P, axis=0)
    s = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
    T = np.array([unit(unit(d[max(i - 1, 0)]) + unit(d[min(i, len(d) - 1)])) for i in range(len(P))])
    g = _chance(seed, P[0])
    side = unit(np.cross(T[0], up)) if abs(unit(up) @ T[0]) < .99 else np.array([0, 1., 0])
    R = []
    for t in T:
        side = unit(side - t * (side @ t))
        R.append(np.stack([side, np.cross(side, t)]))
    e = min(arris, .22 * min(w, h))
    k = stock.metres
    u = g.random() + s / k
    size = 1 - (1 - taper) * s / s[-1]
    face = [((-1, -1), (1, -1), (0, -1)), ((1, -1), (1, 1), (1, 0)), ((1, 1), (-1, 1), (0, 1)), ((-1, 1), (-1, -1), (-1, 0))]
    at = lambda i, x, y: P[i] + R[i][0] * x * size[i] + R[i][1] * y * size[i]
    nn = lambda i, n: R[i][0] * n[0] + R[i][1] * n[1]
    for z, (a, b, n) in enumerate(face):
        a, b, n = np.array(a) * (w / 2, h / 2), np.array(b) * (w / 2, h / 2), np.array(n, float)
        t = unit(b - a)
        n2 = np.array(face[(z + 1) % 4][2], float)
        lay = min(1., np.linalg.norm(b - a) / stock.tall(row))
        v0 = g.random() * (1 - lay)
        va, vb = stock.v(row, v0), stock.v(row, v0 + lay)
        for i in range(len(P) - 1):
            j = i + 1
            _quad(m, stock.mat, [at(i, *(a + t * e)), at(j, *(a + t * e)), at(j, *(b - t * e)), at(i, *(b - t * e))], [(u[i] + .37 * z, va), (u[j] + .37 * z, va), (u[j] + .37 * z, vb), (u[i] + .37 * z, vb)], col, [nn(i, n), nn(j, n), nn(j, n), nn(i, n)])
            q = b - n * e
            vc = vb - math.copysign(1.4 * e / k, vb - va) if fine else vb + .003
            _quad(m, stock.mat, [at(i, *(b - t * e)), at(j, *(b - t * e)), at(j, *q), at(i, *q)], [(u[i] + .37 * z, vb), (u[j] + .37 * z, vb), (u[j] + .37 * z, vc), (u[i] + .37 * z, vc)], np.asarray(col) * edge, [nn(i, n), nn(j, n), nn(j, n2), nn(i, n2)])
    if 'end' in stock.rows:
        big = stock.tall('end') / k
        for i, sg in ((0, -1), (len(P) - 1, 1)):
            uu = math.floor(g.random() / big) * big
            c = [(x * (w / 2 - e * a), y * (h / 2 - e * b)) for x, y, a, b in ((-1, -1, 1, 0), (1, -1, 1, 0), (1, -1, 0, 1), (1, 1, 0, 1), (1, 1, 1, 0), (-1, 1, 1, 0), (-1, 1, 0, 1), (-1, -1, 0, 1))]
            pts, uv = [at(i, *q) for q in c], [(uu + big * (.5 + .94 * x / w), stock.v('end', .5 - .94 * y / h)) for x, y in c]
            if np.cross(pts[1] - pts[0], pts[3] - pts[1]) @ (T[i] * sg) < 0:
                pts, uv = pts[::-1], uv[::-1]
            for z in range(1, 7):
                m.tris(stock.mat, [pts[0], pts[z], pts[z + 1]], [uv[0], uv[z], uv[z + 1]], np.asarray(col) * .9)
    return P, T


def smooth_path(points, step=.16):
    """Points closer than `step` metres along a line, so a rope bends and its strands read. Corners given are kept."""
    out = [np.asarray(points[0], float)]
    for p, q in zip(points, points[1:]):
        p, q = np.asarray(p, float), np.asarray(q, float)
        n = max(1, math.ceil(np.linalg.norm(q - p) / step))
        out += [p + (q - p) * i / n for i in range(1, n + 1)]
    return out


def sag(a, b, drop, n=8):
    """A slack line between two points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n + 1)[:, None]
    return list(a + (b - a) * t - np.array([0, 0, 1.]) * 4 * drop * t * (1 - t))


def rope(m, path, r, stock, row='rope', sides=6, col=1., tail=True):
    """A laid rope along a path. The strands are in the picture: 12 triangles a step at six sides. Steps of 0.1 to 0.4 m."""
    P = np.asarray(path, float)
    d = np.diff(P, axis=0)
    L = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
    T = [unit(d[max(i - 1, 0)] / max(np.linalg.norm(d[max(i - 1, 0)]), 1e-9) + d[min(i, len(d) - 1)] / max(np.linalg.norm(d[min(i, len(d) - 1)]), 1e-9)) for i in range(len(P))]
    up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0])
    R = []
    A = np.linspace(0, math.tau, sides + 1)
    for p, t in zip(P, T):                                  # the section is carried along, so it never twists at a bend
        up = unit(up - t * (up @ t))
        x = np.cross(t, up)
        R.append([p + (up * math.cos(a) + x * math.sin(a)) * r for a in A])
    around = max(1, round(math.tau * r / stock.tall(row)))  # a thick rope shows more strands, each the same size
    vs = [stock.v(row, (j / sides * around) % 1 if j < sides or around > 1 else 1.) for j in range(sides + 1)]
    m.grid(stock.mat, np.array(R), np.stack(np.broadcast_arrays((L / stock.metres)[:, None], np.array(vs)[None]), -1), col, True)
    if tail:
        v = stock.v(row, .5)
        for i, flip in ((0, True), (-1, False)):
            ring = R[i][:-1][::-1] if flip else R[i][:-1]
            for j in range(1, sides - 1):
                m.tris(stock.mat, [ring[0], ring[j], ring[j + 1]], [(.1, v), (.1 + r / stock.metres, v), (.1, v + r / stock.metres)], .7 * np.asarray(col))


def lashing(m, at, axis, w, h, turns, r, stock, row='rope', up=(0, 0, 1), col=1.):
    """Turns of rope round a squared timber, or round several together. Each turn is a half round strip: 48 triangles a turn."""
    at = np.asarray(at, float)
    f, x, y = frame(at, at + np.asarray(axis, float), up)
    k = stock.metres
    for i in range(turns):
        c = at + f * (i - (turns - 1) / 2) * r * 1.92
        ring = []
        W, H, e = w / 2, h / 2, .16 * min(w, h)
        base = [(-W + e, -H), (W - e, -H), (W, -H + e), (W, H - e), (W - e, H), (-W + e, H), (-W, H - e), (-W, -H + e)]
        out = [unit(np.array(p) / (W, H)) for p in base]
        run = 0.
        for (px, py), o, nxt in zip(base + base[:1], out + out[:1], base[1:] + base[:2]):
            ring.append((px, py, o, run))
            run += math.dist((px, py), nxt)
        rows, uv = [], []
        for s, d, t in ((-1, .45, .02), (-.52, 1.5, .27), (.52, 1.5, .73), (1, .45, .98)):
            rows.append([c + x * (px + o[0] * r * d) + y * (py + o[1] * r * d) + f * s * r for px, py, o, _ in ring])
            uv.append([(u / k + .13 * i, stock.v(row, t)) for *_, u in ring])
        m.grid(stock.mat, rows[::-1], uv[::-1], np.repeat(np.array([.55, 1., 1., .55])[:, None], len(ring), 1) * (.94 + .06 * (i % 2)) * col, True)


def turns(m, at, axis, w, h, n, r, stock, row='rope', up=(0, 0, 1), col=1.):
    """A lashing at a third of `lashing`'s cost: one sleeve that rises over each turn and dips between. 16 a turn, 16 more
    for the whole. Use it above head height, on light frames and wherever there are many; `lashing` is for one seen close.
    From Tsonac's exterior (ts_build.turns)."""
    at = np.asarray(at, float)
    f, x, y = frame(at, at + np.asarray(axis, float), up)
    W, H = w / 2, h / 2
    ring = np.array([(-W, -H), (W, -H), (W, H), (-W, H), (-W, -H)])
    out = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * .8
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))] / stock.metres
    rows, uv = [], []
    for i in range(2 * n + 1):
        d = r * (1.35 if i % 2 else .35)
        rows.append([at + x * (px + ox * d) + y * (py + oy * d) + f * (i - n) * r for (px, py), (ox, oy) in zip(ring, out)])
        uv.append([(u + .13 * (i // 2), stock.v(row, .5 if i % 2 else .02)) for u in run])
    dark = np.array([1. if i % 2 else .5 for i in range(2 * n + 1)])[::-1, None]
    m.grid(stock.mat, rows[::-1], uv[::-1], np.repeat(dark, 5, 1)[..., None] * np.broadcast_to(np.asarray(col, float), 3), True)


def wrap(m, at, axis, w, h, n, fibre, rope=.013, up=(0, 0, 1), col=1., seed=0, shown=False):
    """n turns of rope round two round things that cross or lie side by side, w by h over all: `turns` with its corners rounded, so that it sits on poles and never stands out from
    them in points. The turns run a little askew, as they are pulled. 32 triangles a turn.
    shown: only what is seen from the side of `up`, where the back lies against a roof or a wall: 20 triangles a turn."""
    at = np.asarray(at, float); f, x, y = frame(at, at+np.asarray(axis, float), up); g = np.random.default_rng(abs(int(seed))+3)
    c = min(w, h)*.36; W, H = w/2, h/2
    ring = np.array([(-W+c, -H), (W-c, -H), (W, -H+c), (W, H-c), (W-c, H), (-W+c, H), (-W, H-c), (-W, -H+c), (-W+c, -H)]); out = ring/np.linalg.norm(ring, axis=1)[:, None]
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]/fibre.metres; k = 2*n+1; skew = g.uniform(-.10, .10, 2)
    d = np.array([-.002 if i in (0, k-1) else rope*(1.5 if i % 2 else .45) for i in range(k)])
    P = np.array([[at+x*(a+o*e)+y*(b+q*e)+f*((i-n)*rope+skew[0]*a+skew[1]*b) for (a, b), (o, q) in zip(ring, out)] for i, e in enumerate(d)])
    uv = np.array([[(u+.13*(i//2), float(fibre.v('rope', .5 if i % 2 else .02))) for u in run] for i in range(k)])
    dark = np.array([1. if i % 2 else .45 for i in range(k)])[:, None, None]*np.broadcast_to(np.asarray(col, float), 3)
    if shown: P, uv = P[:, 2:8], uv[:, 2:8]
    m.grid(fibre.mat, P, uv, np.broadcast_to(dark, (k, P.shape[1], 3)), True, flip=bool(np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ (P[0, 0]-at) < 0))


def crossing(m, at, a, b, see, ra, rb, fibre, turns=(2, 1), rope=.009, col=1., seed=0):
    """Two poles that cross, tied cornerwise both ways: each turn lies on the pole in front, is drawn in where the two meet and goes round the one behind, so that it is as small as the joint.
    at: where the two touch. a, b: how the front pole and the back one run; see: the side it is seen from; ra, rb: their radii; turns: how many each way. 32 triangles a turn. `wrap` is for
    two that lie side by side."""
    at = np.asarray(at, float); a, b, see = (unit(np.asarray(q, float)) for q in (a, b, see)); g = np.random.default_rng(abs(int(seed))+5); n_ = np.cross(a, b)
    if np.linalg.norm(n_) > .25: see = unit(n_)*(1 if n_ @ see > 0 else -1)          # square to both, whichever side was named
    for way, n in zip((1, -1), turns):
        if not n: continue
        d = unit(a+b*way*(1 if abs(a @ b) < .99 else 0)); d = unit(d-see*(d @ see)); f = np.cross(see, d); wa, wb = (min(r/max(np.linalg.norm(np.cross(d, x)), .5), 1.5*r) for r, x in ((ra, a), (rb, b))); waist = .74*min(wa, wb)
        ring = [(wa*math.cos(x), ra+ra*math.sin(x)) for x in np.radians((12, 62, 118, 168))]+[(-waist, 0.)]+[(-wb*.80, -rb*1.62), (wb*.80, -rb*1.62)]+[(waist, 0.)]; ring = np.array(ring+ring[:1]); out = ring.copy(); out[:4, 1] -= ra; out[8, 1] -= ra; out[5:7, 1] += rb; out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]/fibre.metres; k = 2*n+1; skew = g.uniform(-.16, .16); lift = rope*.5*(way < 0); e = [-.001 if i in (0, k-1) else rope*(1.45 if i % 2 else .45)+lift for i in range(k)]; squeeze = np.array([1, 1, 1, 1, .55, 1, 1, .55, 1])
        P = np.array([[at+d*(x+ox*h)+see*(y+oy*h)+f*((i-n)*rope*s+skew*x) for (x, y), (ox, oy), s in zip(ring, out, squeeze)] for i, h in enumerate(e)]); v = [float(fibre.v('rope', z)) for z in (.03, .5, .97)]
        dark = np.array([g.uniform(.82, 1.06) if i % 2 else .40 for i in range(k)])[:, None, None]*np.array([1, 1.05, 1.05, 1, .5, .7, .7, .5, 1])[None, :, None]*np.broadcast_to(np.asarray(col, float), 3); fl = bool(np.cross(P[0, 2]-P[0, 1], P[1, 1]-P[0, 1]) @ see < 0)
        for i in range(0, k-1, 2): m.grid(fibre.mat, P[i:i+3], [[(w+.13*i, z) for w in run] for z in v], dark[i:i+3], True, flip=fl)


def bind(m, at, axis, r, n, fibre, rope=.011, sides=6, col=1.):
    """n turns of rope round something round, a pole or a pile of radius r: `turns` with its two ends down on the wood, so nothing shows between. A fibre stock with `coat` ties it by hand: `tied`."""
    if stock_coat(fibre) and n > 1: return tied(m, at, axis, r, n, fibre, rope, sides, col)
    at = np.asarray(at); f, x, y = frame(at, at+np.asarray(axis)); A = np.linspace(0, math.tau, sides+1); k = 2*n+1; o = 1/math.cos(math.pi/sides); R = np.asarray([r-.003 if i in (0, k-1) else r*o+rope*(1.5 if i % 2 else .3) for i in range(k)]); s = (np.arange(k)-n)*rope
    P = at+f*s[:, None, None]+R[:, None, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y); u = A*r/fibre.metres; u = np.broadcast_to(u, (k, sides+1))+.13*(np.arange(k)//2)[:, None]; v = np.broadcast_to(np.asarray([float(fibre.v('rope', .5 if i % 2 else .02)) for i in range(k)])[:, None], u.shape)
    m.grid(fibre.mat, P, np.stack([u, v], -1), np.broadcast_to(np.asarray([1. if i % 2 else .5 for i in range(k)])[:, None, None]*np.broadcast_to(np.asarray(col, float), 3), (*u.shape, 3)), True, flip=True)


def crossing(m, at, a, b, see, ra, rb, fibre, turns=(2, 1), rope=.009, col=1., seed=0):
    """Two poles that cross, tied cornerwise both ways: each turn lies on the pole in front, is drawn in where the two meet and goes round the one behind, so that it is as small as the joint.
    at: where the two touch. a, b: how the front pole and the back one run; see: the side it is seen from; ra, rb: their radii; turns: how many each way. 32 triangles a turn. `wrap` is for
    two that lie side by side."""
    at = np.asarray(at, float); a, b, see = (unit(np.asarray(q, float)) for q in (a, b, see)); g = np.random.default_rng(abs(int(seed))+5); n_ = np.cross(a, b)
    if np.linalg.norm(n_) > .25: see = unit(n_)*(1 if n_ @ see > 0 else -1)          # square to both, whichever side was named
    for way, n in zip((1, -1), turns):
        if not n: continue
        d = unit(a+b*way*(1 if abs(a @ b) < .99 else 0)); d = unit(d-see*(d @ see)); f = np.cross(see, d); wa, wb = (min(r/max(np.linalg.norm(np.cross(d, x)), .5), 1.5*r) for r, x in ((ra, a), (rb, b))); waist = .74*min(wa, wb)
        ring = [(wa*math.cos(x), ra+ra*math.sin(x)) for x in np.radians((12, 62, 118, 168))]+[(-waist, 0.)]+[(-wb*.80, -rb*1.62), (wb*.80, -rb*1.62)]+[(waist, 0.)]; ring = np.array(ring+ring[:1]); out = ring.copy(); out[:4, 1] -= ra; out[8, 1] -= ra; out[5:7, 1] += rb; out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]/fibre.metres; k = 2*n+1; skew = g.uniform(-.16, .16); lift = rope*.5*(way < 0); e = [-.001 if i in (0, k-1) else rope*(1.45 if i % 2 else .45)+lift for i in range(k)]; squeeze = np.array([1, 1, 1, 1, .55, 1, 1, .55, 1])
        P = np.array([[at+d*(x+ox*h)+see*(y+oy*h)+f*((i-n)*rope*s+skew*x) for (x, y), (ox, oy), s in zip(ring, out, squeeze)] for i, h in enumerate(e)]); v = [float(fibre.v('rope', z)) for z in (.03, .5, .97)]
        dark = np.array([g.uniform(.82, 1.06) if i % 2 else .40 for i in range(k)])[:, None, None]*np.array([1, 1.05, 1.05, 1, .5, .7, .7, .5, 1])[None, :, None]*np.broadcast_to(np.asarray(col, float), 3); fl = bool(np.cross(P[0, 2]-P[0, 1], P[1, 1]-P[0, 1]) @ see < 0)
        for i in range(0, k-1, 2): m.grid(fibre.mat, P[i:i+3], [[(w+.13*i, z) for w in run] for z in v], dark[i:i+3], True, flip=fl)


def coils(m, at, r, n, fibre, rope=.02, sides=8, col=1., seed=0):
    """`bind` round an upright post that stands near the eye: each turn is flat on top, so its edge against the light is a row of rounds and no saw. Six triangles a side and turn."""
    g, at = np.random.default_rng(abs(int(seed))+5), np.asarray(at, float); A = np.linspace(0, math.tau, sides+1); o = 1/math.cos(math.pi/sides); G, v, c, u = [], [], [], []
    for i in range(n):
        out, tilt = rope*g.uniform(.86, 1.06), g.uniform(-.12, .12)*rope
        for dz, dr, y, k in ((0, .12, .02, .42), (.24, .96, .30, .92), (.76, .96, .72, 1.)):
            q = r*o+out*dr; G.append(at+np.stack([np.cos(A)*q, np.sin(A)*q, (i-n/2+dz)*rope+tilt*np.cos(A)], 1)); v.append(float(fibre.v('rope', y))); c.append(k); u.append(A*r*1.4/fibre.metres+.17*i)
    G.append(at+np.stack([np.cos(A)*r, np.sin(A)*r, np.full(len(A), n/2*rope)], 1)); v.append(float(fibre.v('rope', .02))); c.append(.42); u.append(u[-1]); G = np.array(G)
    m.grid(fibre.mat, G, np.stack([np.array(u), np.broadcast_to(np.array(v)[:, None], G.shape[:2])], -1), np.broadcast_to(np.array(c)[:, None, None]*np.broadcast_to(np.asarray(col, float), 3), G.shape), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-at) < 0))


def stock_coat(s): return getattr(s, 'coat', False)


def tied(m, at, axis, r, n, fibre, rope=.011, sides=6, col=1., knot=None):
    """`bind` as hands do it, for what `bind` costs: each turn slants against the last and bites or rides up, and one tie in five shows its knot, with two cut ends and a turn that crosses
    the rest. knot: True or False for a tie before the eye; 50 triangles more."""
    at = np.asarray(at, float); f, x, y = frame(at, at+np.asarray(axis, float)); g = _chance(7, at); A = np.linspace(0, math.tau, sides+1); k = 2*n+1; o = 1/math.cos(math.pi/sides); rows, dark = [], []; ph = g.uniform(0, math.tau); knot = r > .018 and rope > .007 and g.random() < .22 if knot is None else knot
    big = r > .09; slack = -rope*np.where(g.random(n) < .30, g.uniform(.5, 1.6, n), 0)*big; lean = g.uniform(-.5, .5)*rope*(2.2 if big else 1.); gaps = np.r_[0, np.cumsum(g.uniform(.86, 1.75, n) if big else np.ones(n))]; gaps = (gaps/gaps[-1]*2-1)*n*(1.15 if big else 1.)
    for i in range(k):
        top = i % 2; q = (r-.003 if i in (0, k-1) else r*o+rope*(g.uniform(1.05, 1.45) if top else .20))*np.ones(sides+1); s = (gaps[i//2]+(gaps[i//2+1]-gaps[i//2])*.5*top if i < k-1 else gaps[-1])*rope+rope*(.55*np.cos(A+ph)+g.uniform(-.25, .25)*np.cos(2*A+ph*2))+lean*np.cos(A+ph*1.7)*(.6+.8*i/k)+(slack[i//2] if i < k-1 else 0)*(.5-.5*np.cos(A-ph*.6)) ; rows.append(at+f*s[:, None]+q[:, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y)); dark.append(g.uniform(.66, 1.06) if top else .34)
    P = np.array(rows); P[:, -1] = P[:, 0]; u = A*max(1, round(math.tau*r/fibre.metres*2))/2/math.tau; c = np.broadcast_to(np.asarray(col, float), 3); dark = np.asarray(dark)[:, None, None]*c*np.ones((k, sides+1, 3)); v = [float(fibre.v('rope', z)) for z in (.03, .5, .97)]
    out_ = np.cos(A)[:, None]*x+np.sin(A)[:, None]*y; vb = [float(fibre.v('rope', z)) for z in (.03, .30, .70, .97)]
    for i in range(0, k-1, 2) if big else ():          # on a thick post the turn is round, or its edge against the sky is a saw: two ridges, 50 per cent more
        q = np.array([P[i], P[i]*.48+P[i+1]*.52+out_*rope*.50, P[i+2]*.48+P[i+1]*.52+out_*rope*.50, P[i+2]]); d = np.array([dark[i], dark[i+1]*.92, dark[i+1]*1.04, dark[i+2]]); m.grid(fibre.mat, q, np.stack(np.broadcast_arrays(u[None]+.13*(i//2), np.array(vb)[:, None]), -1), d, True, flip=True)
    for i in range(0, k-1, 2) if not big else (): m.grid(fibre.mat, P[i:i+3], np.stack(np.broadcast_arrays(u[None]+.13*(i//2), np.array(v)[:, None]), -1), dark[i:i+3], True, flip=True)          # a strip for each turn: one over all would mirror its twist at every dip, and a tie would read as matting
    if not knot: return
    a = ph+math.pi*.5; w = lambda t, e: at+(x*math.cos(a+t)+y*math.sin(a+t))*(r*o+rope*e); h = n*rope; _rope(m, [w(-.34, 1.2)-f*h, w(0, 2.5), w(.34, 1.2)+f*h], rope*.9, fibre, c*.98)
    for sg in (-1, 1): d = x*math.cos(a)+y*math.sin(a); t = -math.sin(a)*x+math.cos(a)*y; e = w(0, 2.5); L = rope*g.uniform(4., 7.); z = np.array([0, 0, -1.]); _rope(m, [e, e+(t*sg*.5+d*.25+f*g.uniform(-.2, .2))*L*.5+z*L*.15, e+(t*sg*.6+d*.15)*L*.8+z*L*.7], rope*.72, fibre, c*.92)


def _rope(m, P, r, fibre, col): rope(m, P, r*1.1, fibre, 'rope', sides=3, tail=True, col=col)


def chain(m, path, stock, row, link=.09, bar=.012, col=1.):
    """Links set square to each other along a path. Each is a ring of eight, three sided: 48 triangles. Beyond 6 m away use a card."""
    P = np.asarray(path, float)
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = np.r_[0, np.cumsum(d)]
    n = max(1, round(L[-1] / (link * .74)))
    at = lambda s: np.array([np.interp(s, L, P[:, i]) for i in range(3)])
    A = np.linspace(0, math.tau, 9)
    for i in range(n):
        c, t = at((i + .5) * L[-1] / n), at(min(L[-1], (i + .5) * L[-1] / n + .02)) - at(max(0, (i + .5) * L[-1] / n - .02))
        f, x, y = frame(c, c + t)
        if i % 2:
            x, y = y, -x
        rows, uv = [], []
        for z in range(4):
            a = z * math.tau / 3
            rows.append([c + f * math.cos(b) * (link / 2 + bar * math.cos(a) * .7 - bar / 2) + x * math.sin(b) * (link * .33 + bar * math.cos(a) * .7 - bar / 2) + y * bar * .7 * math.sin(a) for b in A])
            uv.append([(b * link * .4 / stock.metres + .1 * i, stock.v(row, .1 + .25 * z)) for b in A])
        m.grid(stock.mat, rows[::-1], uv[::-1], col, True)
    return n
