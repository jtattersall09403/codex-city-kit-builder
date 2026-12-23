"""Stand-ins for what the game supplies: the Hist, jungle, rocks, water, land. Never exported."""
from math import pi, cos, sin, hypot
import numpy as np
from shapely import Point
from lean import Mesh, axes, Z


def limb(m, pts, radii, sides=7, mat='bark'):
    pts = [np.asarray(p, float) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d /= np.linalg.norm(d) + 1e-9
        s = np.cross(d, (1, .1, .2)); s /= np.linalg.norm(s)
        t = np.cross(d, s)
        rings.append([(p + radii[i] * (cos(a) * s + sin(a) * t), cos(a) * s + sin(a) * t) for a in np.linspace(0, 2 * pi, sides + 1)])
    v = 0
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        L = np.linalg.norm(pts[i + 1] - pts[i]) / 2
        for j in range(sides):
            q = [A[j], A[j + 1], B[j + 1], B[j]]
            m.poly(mat, [x[0] for x in q], [(j / sides * 2, v), ((j + 1) / sides * 2, v), ((j + 1) / sides * 2, v + L), (j / sides * 2, v + L)], [x[1] for x in q])
        v += L


def crown(m, c, r, n, seed, flat=.6, tone=(1, 1, 1), size=1.0):
    g = np.random.default_rng(seed)
    c = np.asarray(c, float)
    for i in range(n):
        d = g.normal(size=3); d /= np.linalg.norm(d)
        d[2] = abs(d[2]) * .9 - .15
        p = c + d * r * np.array((1, 1, flat)) * g.uniform(.72, 1.05)
        s = size * g.uniform(.7, 1.3)
        a, b = g.normal(size=3), g.normal(size=3)
        a /= np.linalg.norm(a); b = np.cross(a, b); b /= np.linalg.norm(b)
        nrm = d * .8 + Z * .5; nrm /= np.linalg.norm(nrm)
        t = np.array(tone) * g.uniform(.65, 1.2) * (.75 + .4 * max(0, d[2]))
        m.poly('leaf', [p - a * s - b * s, p + a * s - b * s, p + a * s + b * s, p - a * s + b * s], [(0, 1), (1, 1), (1, 0), (0, 0)], nrm, t)


def hist(m, base, h=9.):
    g = np.random.default_rng(4)
    b = np.array(base, float)
    trunk = [b + (0, 0, -.4), b + (.1, .1, .8), b + (-.35, .1, 2.0), b + (-.1, -.2, 3.2), b + (.6, 0, 4.2)]
    limb(m, trunk, [1.7, 1.15, .85, .75, .6], 10)
    for i in range(11):
        a = i * 2 * pi / 11 + g.uniform(-.2, .2)
        r = g.uniform(2.4, 3.4)
        limb(m, [b + (0, 0, 1.3), b + (cos(a) * 1.2, sin(a) * 1.2, .75), b + (cos(a + .2) * r * .7, sin(a + .2) * r * .7, .22), b + (cos(a + .1) * r, sin(a + .1) * r, -.15)], [.5, .38, .24, .1], 6)
    for i in range(9):
        a = i * 2 * pi / 9 + g.uniform(-.2, .2)
        r = g.uniform(3.6, 6.2)
        s = trunk[3 if i % 2 else 4]
        q = [s, s + (cos(a) * r * .35, sin(a) * r * .35, .9), s + (cos(a + .2) * r * .7, sin(a + .2) * r * .7, 1.7 + g.uniform(-.3, .8)), s + (cos(a) * r, sin(a) * r, 2.1 + g.uniform(-.4, 1.3))]
        limb(m, q, [.42, .30, .19, .07], 6)
        crown(m, q[3], 2.0, 70, i, .55, size=.62)
        crown(m, q[2] + Z * .7, 1.7, 45, i + 40, .55, size=.6)


def tree(m, base, h, r, seed, n=60):
    g = np.random.default_rng(seed)
    b = np.array(base, float)
    lean = g.normal(0, .06 * h, 2)
    top = b + (*lean, h * .62)
    limb(m, [b - Z, b + (*(lean * .3), h * .3), top], [h * .055, h * .034, h * .022], 7)
    for i in range(5):
        a = i * 2 * pi / 5 + g.uniform(-.4, .4)
        q = top + (cos(a) * r * .62, sin(a) * r * .62, h * g.uniform(.1, .26))
        limb(m, [top - Z * h * .08, (top + q) / 2 + Z * .5, q], [h * .017, h * .011, h * .005], 5)
        crown(m, q, r * .55, n, seed * 7 + i, .6, tone=(.8, .95, .8), size=r * .17)
    crown(m, top + Z * h * .24, r * .6, n, seed * 7 + 9, .55, tone=(.85, 1, .8), size=r * .17)


def fern(m, base, r, seed, red=False):
    g = np.random.default_rng(seed)
    b = np.array(base, float)
    for i in range(9):
        a = i * 2 * pi / 9 + g.uniform(-.2, .2)
        d = np.array((cos(a), sin(a), 0)); s = np.array((-sin(a), cos(a), 0)) * r * .16
        rise = g.uniform(.5, .95) * r
        p0, p1, p2 = b, b + d * r * .5 + Z * rise, b + d * r + Z * rise * .55
        c = (1.5, .32, .30) if red else (.8, 1.05, .6)
        for (p, q, v0, v1, w0, w1) in ((p0, p1, 1, .5, .3, 1), (p1, p2, .5, 0, 1, .15)):
            Q = [p - s * w0, p + s * w0, q + s * w1, q - s * w1]
            uv = [(0, v0), (1, v0), (1, v1), (0, v1)]
            n = np.cross(Q[1] - Q[0], Q[2] - Q[0]); n /= np.linalg.norm(n)
            if n[2] < 0:
                Q, uv, n = Q[::-1], uv[::-1], -n
            m.poly('blade', Q, uv, n * .6 + Z * .5, np.array(c) * g.uniform(.8, 1.2))


def rock(m, c, r, seed):
    g = np.random.default_rng(seed)
    n, k = 9, 6
    f = g.uniform(.72, 1.15, (k + 1, n)); f[:, 0] = f[:, 0]
    P = np.zeros((k + 1, n + 1, 3))
    for i in range(k + 1):
        t = pi * i / k
        for j in range(n + 1):
            a = 2 * pi * j / n
            q = r * f[i if 0 < i < k else (0 if i == 0 else k), j % n if 0 < i < k else 0]
            P[i, j] = np.array(c) + np.array((sin(t) * cos(a), sin(t) * sin(a), cos(t) * .8)) * q
    for i in range(k):
        for j in range(n):
            a, b, c_, d = P[i + 1, j], P[i + 1, j + 1], P[i, j + 1], P[i, j]
            m.poly('rock', [a, b, c_, d], [(j / n * 2, i / k), ((j + 1) / n * 2, i / k), ((j + 1) / n * 2, (i + 1) / k), (j / n * 2, (i + 1) / k)][::-1])


def leaf_maps(out):
    """Cut-outs for the stand-in jungle."""
    from PIL import Image, ImageDraw
    g = np.random.default_rng(3)
    N = 512
    c, a = Image.new('RGB', (N, N), (60, 80, 26)), Image.new('L', (N, N), 0)
    dc, da = ImageDraw.Draw(c), ImageDraw.Draw(a)
    for i in range(190):
        x, y = g.normal(N / 2, N * .2, 2); q = g.uniform(16, 30); t = g.uniform(0, 6.28); k = g.uniform(.55, 1.25)
        u, v = np.array((cos(t), sin(t))), np.array((-sin(t), cos(t)))
        p = [tuple(np.array((x, y)) + q * (u * s + v * w)) for s, w in ((0, 0), (.6, .42), (1.3, .3), (1.9, 0), (1.3, -.3), (.6, -.42))]
        dc.polygon(p, fill=(int(96 * k + 12 * g.random()), int(122 * k), int(36 * k))); da.polygon(p, fill=255)
    Image.merge('RGBA', (*c.split(), a)).save(out / 'leaf.png')
    c, a = Image.new('RGB', (128, 512), (70, 96, 34)), Image.new('L', (128, 512), 0)
    dc, da = ImageDraw.Draw(c), ImageDraw.Draw(a)
    da.polygon([(64, 0), (100, 120), (118, 300), (90, 512), (38, 512), (10, 300), (28, 120)], fill=255)
    for i in range(24):
        y = 20 + i * 21
        dc.line([(64, y + 26), (0, y - 14)], fill=(48, 70, 22), width=4); dc.line([(64, y + 26), (128, y - 14)], fill=(48, 70, 22), width=4)
    dc.line([(64, 0), (64, 512)], fill=(120, 140, 70), width=7)
    Image.merge('RGBA', (*c.split(), a)).save(out / 'blade.png')


def scene(city, land):
    import ts_plan as T
    from ts_build import ROADS, natural, _o as CITY, S
    from shapely import prepare
    prepare(CITY)
    g = np.random.default_rng(12)
    m = Mesh('preview')
    hist(m, (0, 0, S + 1.4))
    # a few jungle trees, used many times
    kinds = []
    for i in range(6):
        t = Mesh('t%d' % i)
        tree(t, (0, 0, 0), 16 + i, 6.2 + .5 * i, i + 3, 46)
        kinds.append(t)
    big = Mesh('big')
    tree(big, (0, 0, 0), 21, 11, 77, 90)
    trees, taken, k = Mesh('trees'), [], 0
    for r in city.reserve:
        if r['kind'] == 'tree':
            trees.add(big, r['pos'], 1.)
    view = [((0, -4), (200, -3), 34, 64), ((6, 0), (6, -100), 17, 50), ((6, 0), (6, 160), 30, 62), ((0, 0), (-205, 0), 34, 62)]
    while len(taken) < 520 and k < 24000:
        k += 1
        a, r = g.uniform(0, 2 * pi), 40 + 185 * g.random() ** .8
        x, y = r * cos(a), r * sin(a)
        q = Point(x, y)
        d = CITY.distance(q)
        if d < 5 or any(hypot(x - t[0], y - t[1]) < 5.6 for t in taken):
            continue
        z = land(x, y) if r < 150 else float(natural(np.array([x]), np.array([y]))[0]) + max(0, r - 150) * .22 * (x < 60)
        if z < .5 or any(rd.distance(q) < 5 for rd in ROADS):
            continue
        # the concept cameras look down cleared lines
        cut = False
        for (ax, ay), (bx, by), w0, far in view:
            D = np.array((bx - ax, by - ay)); L = np.hypot(*D); D = D / L
            u, v = (x - ax) * D[0] + (y - ay) * D[1], abs(-(x - ax) * D[1] + (y - ay) * D[0])
            if u > 0 and v < w0 * max(.25, 1 - u / L) + 12 and u > far - 40:
                cut = True
        if cut:
            continue
        taken.append((x, y))
        s = g.uniform(.75, 1.25) if d > 10 else g.uniform(.5, .8)
        trees.add(kinds[k % 6], (x, y, z), g.uniform(0, 6.28), s, g.uniform(.8, 1.15))
    rocks = Mesh('rocks')
    boulders = []
    for i in range(5):
        t = Mesh('b'); rock(t, (0, 0, 0), 1., i + 50); boulders.append(t)
    plants = []
    for i in range(8):
        t = Mesh('p'); fern(t, (0, 0, 0), 1., i, i % 4 == 0); plants.append(t)
    n = 0
    for i in range(9000):
        t = CITY.exterior.interpolate(g.random(), normalized=True)
        a = g.uniform(0, 2 * pi); d = 1.2 + 24 * g.random() ** 1.6
        x, y = t.x + cos(a) * d, t.y + sin(a) * d
        q = Point(x, y)
        if CITY.distance(q) < .9 or any(rd.distance(q) < 2.9 for rd in ROADS):
            continue
        z = land(x, y)
        if z < -.6 or (x > T.QUAY_EDGE and -20 < y < 12):
            continue
        slope = max(abs(land(x + 1, y) - z), abs(land(x, y + 1) - z))
        if (slope > .55 or z < .4) and g.random() < .5:
            rocks.add(boulders[i % 5], (x, y, z - .2), g.uniform(0, 6), g.uniform(.6, 2.3))
        elif z > .2:
            rocks.add(plants[i % 8], (x, y, z), g.uniform(0, 6), g.uniform(.7, 1.9))
        n += 1
        if n > 3400:
            break
    # plants in the kit's own beds and planters
    for r in city.reserve:
        if r['kind'] == 'planter':
            for j in range(2):
                rocks.add(plants[g.integers(8)], np.array(r['pos']) + (g.uniform(-.3, .3), g.uniform(-.3, .3), 0), g.uniform(0, 6), g.uniform(.6, 1.05))
        if r['kind'] == 'planting':
            x0, y0, x1, y1 = r['bounds']
            for j in range(int((x1 - x0) * (y1 - y0) / 1.7)):
                x, y = g.uniform(x0 + .4, x1 - .4), g.uniform(y0 + .4, y1 - .4)
                kk, zz, who = T.RASTER.at(x, y)
                if kk == T.RASTER.BED and hypot(x - 9.8 * -T.U, y + 18.8 * T.U) > 2.6:
                    rocks.add(plants[g.integers(8)], (x, y, r['pos'][2]), g.uniform(0, 6), g.uniform(.6, 1.6))
    return [m, trees, rocks]


def terrain(land):
    m = Mesh('land')
    s = 2.0
    xs = np.arange(-110, 111, s)
    H = np.array([[land(x, y) for x in xs] for y in xs])
    m.grid = (xs, H)
    far = np.arange(-230, 231, 10.)

    def sheet(X, Y, Hh, hole=None):
        gy, gx = np.gradient(Hh, Y[1] - Y[0])
        N = np.dstack((-gx, -gy, np.ones_like(gx)))
        P = np.dstack((*np.meshgrid(X, Y), Hh))
        a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
        na, nb, nc, nd = N[:-1, :-1], N[:-1, 1:], N[1:, 1:], N[1:, :-1]
        def pack(p, n):
            q = np.dstack((p, n / np.linalg.norm(n, axis=-1, keepdims=True), p[..., :2] / 5., np.ones_like(p)))
            return q.reshape(-1, 11)
        T = np.concatenate([np.stack([pack(a, na), pack(b, nb), pack(c, nc)], 1), np.stack([pack(a, na), pack(c, nc), pack(d, nd)], 1)])
        if hole:
            k = T[:, :, :2].mean(1)
            T = T[~((np.abs(k) < hole).all(1))]
        m.tri['land'].append(T)
    sheet(xs, xs, H)
    from ts_build import natural
    X, Y = np.meshgrid(far, far)
    nat = natural(np.clip(X, -154, 153), np.clip(Y, -154, 153)) + np.maximum(0, np.hypot(X, Y) - 150) * .22 * (X < 60)
    sheet(far, far, nat, 109)
    m.poly('water', [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [(0, 0), (120, 0), (120, 120), (0, 120)], (0, 0, 1))
    return m
