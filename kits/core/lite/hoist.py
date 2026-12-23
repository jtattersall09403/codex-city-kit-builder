"""Working gear: wheels, drums, sheaves, blocks, hooks, slings, and a rope that truly runs over them.

A crane, a well, a drawbridge, a mill, a ship's boom. The parts are shared; the machine is each city's own. See the three
cranes in docs/images/materials/cranes.jpg and tools/cranes_proof.py for how one set of parts gives three machines.

A machine convinces when a man could work it. So decide in this order:
1. The load: what is lifted, how heavy, how high. It hangs straight down from the last sheave.
2. The rope's whole way, from the hook to the drum, as one line (`reeve`). Every turn has a wheel, every wheel a pin, every
   pin two cheeks, every cheek a timber or an iron to carry it.
3. The drum, and what turns it: a crank and gears, a tread wheel, bars. The worker needs a place to stand.
4. The frame that carries the pull back to the ground: post or legs, jib, brace or stay, and a weight behind.
5. How each joint is fastened, in this city's way: iron straps and pins, bronze collars and chain, or rope and wedges.
"""
import math
import numpy as np
from . import craft
from .craft import frame, unit


def reeve(way, axis, step=.35):
    """The line of a rope round wheels. way: points (3) for its ends and (centre, radius, +1 or -1) for each wheel it passes;
    the sign is the side it goes by. Leaves and meets each wheel at a tangent, and follows it round between."""
    axis = unit(axis)
    x, y = [frame((0, 0, 0), axis)[i] for i in (1, 2)]
    C, S = [], []
    for w in way:
        if len(w) == 3 and np.ndim(w[0]) == 0:
            C.append(np.asarray(w, float)); S.append(0.)
        else:
            C.append(np.asarray(w[0], float)); S.append(w[1] * w[2])
    ends = []
    for a, b, s, t in zip(C, C[1:], S, S[1:]):
        d = np.array([(b - a) @ x, (b - a) @ y])
        L = np.linalg.norm(d)
        q = (s - t) / L
        n = d / L * q + np.array([-d[1], d[0]]) / L * math.sqrt(max(0, 1 - q * q))
        ends.append((n, a + (x * n[0] + y * n[1]) * s, b + (x * n[0] + y * n[1]) * t))
    out = []
    for i, (n, p, q) in enumerate(ends):
        if i:
            m = ends[i - 1][0]
            a0, a1 = math.atan2(m[1], m[0]), math.atan2(n[1], n[0])
            turn = (a1 - a0 + math.pi) % math.tau - math.pi
            if turn * S[i] > 0 and abs(turn) > .02:
                turn -= math.copysign(math.tau, turn)       # the rope bends round its wheel, never away from it
            k = max(1, math.ceil(abs(turn) / .55))
            out += [C[i] + (x * math.cos(a0 + turn * j / k) + y * math.sin(a0 + turn * j / k)) * S[i] for j in range(1, k)]
        out += craft.smooth_path([p, q], step)
    keep = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p - keep[-1]) > 1e-3:
            keep.append(p)
    return keep


def ring(m, at, axis, R, deep, wide, stock, row, n=16, col=1.):
    """A wheel's rim: n lengths with the grain round it. 8 triangles a length. R is the outside, deep towards the hub."""
    at = np.asarray(at, float)
    f, x, y = frame(at, at + np.asarray(axis, float))
    k = stock.metres
    seg = math.tau / n
    p = lambda a, r, s: at + (x * math.cos(a) + y * math.sin(a)) * r + f * s * wide / 2
    va, vb = stock.v(row, .04), stock.v(row, min(.96, .04 + deep / stock.tall(row)))
    vc = stock.v(row, min(.96, .04 + wide / stock.tall(row)))
    for i in range(n):
        a, b = i * seg, (i + 1) * seg
        u = i * .37 % 1
        L = seg * R / k
        o0, o1 = [x * math.cos(t) + y * math.sin(t) for t in (a, b)]
        for s in (-1, 1):
            craft._quad(m, stock.mat, [p(a, R, s), p(b, R, s), p(b, R - deep, s), p(a, R - deep, s)], [(u, va), (u + L, va), (u + L, vb), (u, vb)], col * (1 - .05 * (i % 2)), [f * s] * 4)
        for r, sg in ((R, 1), (R - deep, -1)):
            craft._quad(m, stock.mat, [p(a, r, -1), p(b, r, -1), p(b, r, 1), p(a, r, 1)], [(u, va), (u + L, va), (u + L, vc), (u, vc)], col * (1. if sg > 0 else .8), [o0 * sg, o1 * sg, o1 * sg, o0 * sg])


def wheel(m, at, axis, R, stock, row='edge', deep=.1, wide=.07, spokes=6, spoke=.07, hub=(.12, .3), n=16, iron=None, turn=.1, col=1.):
    """A spoked wheel. iron: (Stock, row) gives it bound hub ends and a pin at each spoke's foot."""
    at = np.asarray(at, float)
    f, x, y = frame(at, at + np.asarray(axis, float))
    ring(m, at, f, R, deep, wide, stock, row, n, col)
    r, L = hub
    craft.turned(m, at - f * L / 2, f, [(0, r * .8), (.02, r * .95), (L / 2, r * 1.06), (L - .02, r * .95), (L, r * .8)], stock, row, 10, col)
    for i in range(spokes):
        a = turn + i * math.tau / spokes
        d = x * math.cos(a) + y * math.sin(a)
        craft.member(m, at + d * r * .7, at + d * (R - deep * .6), spoke * .75, spoke, stock, row, up=f, seed=i, ends=(False, False), arris=.006)
        if iron:
            craft.pin(m, at + d * (R - deep * .5) - f * wide / 2, at + d * (R - deep * .5) + f * wide / 2, .012, *iron, sides=5)
    if iron:
        for s in (-1, 1):
            craft.turned(m, at + f * s * (L / 2 - .045) - f * .02, f, [(0, r * .98), (.004, r * 1.06), (.036, r * 1.06), (.04, r * .98)], *iron, 10, cap=False)


def cog(m, at, axis, R, wide, teeth, stock, row, tooth=.05, spokes=4, col=1.):
    """A cast gear: rim, spokes, boss and square teeth. 8 triangles a tooth."""
    at = np.asarray(at, float)
    f, x, y = frame(at, at + np.asarray(axis, float))
    ring(m, at, f, R, max(.03, .14 * R), wide, stock, row, max(10, teeth // 2 * 1), col)
    craft.turned(m, at - f * wide * .9, f, [(0, .2 * R), (.2 * wide, .24 * R), (1.6 * wide, .24 * R), (1.8 * wide, .2 * R)], stock, row, 8, col)
    for i in range(spokes):
        a = i * math.tau / spokes + .3
        d = x * math.cos(a) + y * math.sin(a)
        craft.member(m, at + d * R * .15, at + d * R * .9, wide * .5, .12 * R + .012, stock, row, up=f, ends=(False, False), arris=.004)
    w = math.pi * R / teeth
    v0, v1 = stock.v(row, .3), stock.v(row, .3 + min(.6, wide / stock.tall(row)))
    for i in range(teeth):
        a = i * math.tau / teeth
        d, t = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        lo = [at + d * (R - .004) + t * s * w * .5 + f * z * wide / 2 for s, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [at + d * (R + tooth) + t * s * w * .34 + f * z * wide / 2 for s, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        N = [-f, t, f, -t]
        uv = [(i * .13 % 1, v0), (i * .13 % 1 + w / stock.metres, v0), (i * .13 % 1 + w / stock.metres, v1), (i * .13 % 1, v1)]
        for j in range(4):
            if j != 1 or teeth < 30:
                k = (j + 1) % 4
                craft._quad(m, stock.mat, [lo[j], lo[k], hi[k], hi[j]], uv, col * .85, [N[j]] * 4)
        craft._quad(m, stock.mat, hi, uv, col * 1.1, [d] * 4)


def drum(m, a, b, r, stock, row, fibre, turns, rr, cheek=None, sides=12, start=.5):
    """A barrel from a to b with turns of rope laid side by side. cheek: radius of the plates at its ends. Gives the
    wheel to `reeve` for a rope that leaves the last turn: (centre, radius)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = frame(a, b)
    L = np.linalg.norm(b - a)
    craft.turned(m, a, f, [(0, r), (L, r)], stock, row, sides, cap=not cheek)
    if cheek:
        for s in (0, L - .035):
            craft.turned(m, a + f * s, f, [(0, cheek * .96), (.006, cheek), (.029, cheek), (.035, cheek * .96)], stock, row, sides)
    A = np.linspace(0, math.tau, sides + 1)
    first = L * start - (turns - 1) * rr
    for i in range(turns):
        c = a + f * (first + i * rr * 2)
        rows, uv, N = [], [], []
        for s, h, t in ((-1, .15, .02), (-.45, .88, .3), (.45, .88, .7), (1, .15, .98)):
            rows.append([c + f * (s * rr + (j / sides) * rr * .0) + (x * math.cos(q) + y * math.sin(q)) * (r + rr * (h + .8)) for j, q in enumerate(A)])
            uv.append([(q * (r + rr) / fibre[0].metres + .21 * i, fibre[0].v(fibre[1], t)) for q in A])
        m.grid(fibre[0].mat, rows, uv, .92 + .08 * (i % 2), True, flip=True)
    return a + f * (first + (turns - 1) * rr * 2), r + rr * 1.3


def sheave(m, at, axis, R, wide, stock, row, sides=12, col=1.):
    """A grooved wheel for a rope. The rope runs at 0.86 of R."""
    w = wide
    f = unit(axis)
    craft.turned(m, np.asarray(at, float) - f * w / 2, f, [(0, .3 * R), (0, .97 * R), (.12 * w, R), (.3 * w, .84 * R), (.7 * w, .84 * R), (.88 * w, R), (w, .97 * R), (w, .3 * R)], stock, row, sides, col)


def plate(m, at, normal, outline, thick, stock, row, up=(0, 0, 1), col=1.):
    """A flat piece cut to an outline (points across, up), its rim shown: cheeks of a block, brackets, gussets. Convex."""
    at = np.asarray(at, float)
    n = unit(normal)
    y = unit(np.asarray(up, float) - n * (n @ np.asarray(up, float)))
    x = np.cross(y, n)
    O = np.array(outline, float)
    mid = O.mean(0)
    k, tall = stock.metres, stock.tall(row)
    low = O[:, 1].min()
    fit = min(1., tall * .96 / np.ptp(O[:, 1]))
    uv = lambda q: (q[0] / k, stock.v(row, .02 + (O[:, 1].max() - q[1]) * fit / tall))
    p = lambda q, s: at + x * q[0] + y * q[1] + n * s * thick / 2
    e = min(.2 * thick, .004)
    for s in (-1, 1):
        for i in range(1, len(O) - 1):
            P, U = [p(O[0], s), p(O[i], s), p(O[i + 1], s)], [uv(O[0]), uv(O[i]), uv(O[i + 1])]
            if np.cross(P[1] - P[0], P[2] - P[0]) @ (n * s) < 0:
                P, U = P[::-1], U[::-1]
            m.tris(stock.mat, P, U, col, [n * s] * 3)
    for i in range(len(O)):
        a, b = O[i], O[(i + 1) % len(O)]
        t = unit(np.array([b[1] - a[1], a[0] - b[0]]))
        t = t if t @ ((a + b) / 2 - mid) > 0 else -t
        N = x * t[0] + y * t[1]
        L = np.linalg.norm(b - a) / k
        rim = 'worn' if 'worn' in stock.rows else row        # hands and weather polish an edge first
        v = [stock.v(rim, .1), stock.v(rim, min(.9, .1 + thick / stock.tall(rim)))]
        craft._quad(m, stock.mat, [p(a, -1), p(b, -1), p(b, 1), p(a, 1)], [(0, v[0]), (L, v[0]), (L, v[1]), (0, v[1])], np.asarray(col) * 1.08, [N] * 4)


def oval(w, h, n=10, point=0.):
    """An outline for `plate`. point pulls its foot down, as a block's cheek has."""
    A = np.linspace(0, math.tau, n, endpoint=False) + math.pi / n
    return [(w / 2 * math.cos(a), h / 2 * math.sin(a) - point * h * max(0, -math.sin(a)) ** 3) for a in A]


def hook(m, at, r, bar, stock, row, axis=(0, 1, 0), sides=6):
    """A forged hook hanging from `at`: thick at the bottom of the bend where it carries, drawn to a tip. Its bowl is r."""
    at = np.asarray(at, float)
    n = unit(axis)
    z = np.array([0, 0, 1.])
    x = np.cross(n, z)
    c = at - z * (r * 1.9)
    A = np.linspace(math.radians(95), math.radians(-150), 11)
    P = [at, at - z * r * .45] + [c + (x * math.cos(a) + z * math.sin(a)) * r for a in A]
    T = [.75, .8] + list(np.interp(np.linspace(0, 1, 11), [0, .45, .8, 1], [.85, 1.25, .9, .3]))
    d = np.diff(np.array(P), axis=0)
    rows, uv = [], []
    s = 0.
    Q = np.linspace(0, math.tau, sides + 1)
    for i, (p, t) in enumerate(zip(P, T)):
        f = unit(unit(d[max(i - 1, 0)]) + unit(d[min(i, len(d) - 1)]))
        o = np.cross(n, f)
        rows.append([p + (n * math.cos(q) + o * math.sin(q)) * bar * t for q in Q])
        uv.append([(s / stock.metres, stock.v(row, .1 + .1 * j)) for j in range(sides + 1)])
        s += .06
    m.grid(stock.mat, rows, uv, 1., True, flip=True)
    return c - z * r * .8


def block(m, at, R, wide, cheek, wheel_, iron, axis=(0, 1, 0), hang=True, bowl=None):
    """A pulley block hanging with its sheave at `at`. cheek, wheel_, iron: (Stock, row). Gives where a sling sits in the hook."""
    at = np.asarray(at, float)
    n = unit(axis)
    z = np.array([0, 0, 1.])
    sheave(m, at, n, R, wide, *wheel_)
    t = max(.018, .16 * R)
    for s in (-1, 1):
        plate(m, at + n * s * (wide / 2 + t / 2 + .004), n, oval(2.15 * R, 2.7 * R, 10, .22), t, *cheek)
        plate(m, at + n * s * (wide / 2 + t + .008) - z * .15 * R, n, [(-.16 * R, -1.5 * R), (.16 * R, -1.5 * R), (.16 * R, 1.2 * R), (-.16 * R, 1.2 * R)], .010, *iron)
    craft.pin(m, at - n * (wide / 2 + t + .012), at + n * (wide / 2 + t + .012), .13 * R, *iron, sides=8)
    if hang:
        foot = at - z * 1.58 * R
        craft.turned(m, foot + z * .06, -z, [(0, wide * .55), (.02, wide * .7), (.06, wide * .7), (.09, wide * .35), (.13, wide * .3)], *iron, 8)
        return hook(m, foot - z * .05, bowl or R * .75, .17 * R + .006, *iron, axis=np.cross(n, z))


def sling(m, top, centre, size, r, stock, row, yaw=0.):
    """A squared stone hung by two loops of rope: each runs under the stone and up to the hook."""
    top, c = np.asarray(top, float), np.asarray(centre, float)
    w, d, h = np.asarray(size, float) / 2 + r * .6
    X, Y = np.array([math.cos(yaw), math.sin(yaw), 0]), np.array([-math.sin(yaw), math.cos(yaw), 0])
    Z = np.array([0, 0, 1.])
    for s in (-.55, .55):
        p = [top, c + X * s * w + Y * d + Z * h, c + X * s * w + Y * d - Z * h, c + X * s * w - Y * d - Z * h, c + X * s * w - Y * d + Z * h, top]
        craft.rope(m, [q for a, b in zip(p, p[1:]) for q in craft.smooth_path([a, b], .5)[:-1]] + [top], r, stock, row, 5, tail=False)
