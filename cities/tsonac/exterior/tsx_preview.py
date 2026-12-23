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
            m.poly('blade', [p - s * w0, p + s * w0, q + s * w1, q - s * w1], [(0, v0), (1, v0), (1, v1), (0, v1)], (d * .3 + Z), np.array(c) * g.uniform(.7, 1.1))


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


def scene(city, land, near_only=False):
    from tsx_build import CITY, ROADS, L
    m = Mesh('preview')
    hist(m, (0, 0, L.SQUARE + 1.15))
    g = np.random.default_rng(12)
    trees, taken = Mesh('trees'), []
    k = 0
    while len(taken) < 210 and k < 9000:
        k += 1
        a, r = g.uniform(0, 2 * pi), 48 + 170 * g.random() ** .8
        x, y = r * cos(a) - 4, r * sin(a)
        q = Point(x, y)
        d = CITY.distance(q)
        z = land(x, y) if r < 150 else float(city_nat(x, y))
        if d < 4.5 or z < .6 or any(rd.distance(q) < 5 for rd in ROADS) or any(hypot(x - t[0], y - t[1]) < 6.5 for t in taken):
            continue
        # keep the concept cameras' own sight lines open
        if x > 30 and abs(y) < 30 or (abs(y) < 34 and x > 0 and x < 220) or (y < -44 and abs(x - 6) < 30 and y > -100) or (y > 48 and abs(x - 0) < 40 and y < 165):
            if d < 60:
                continue
        taken.append((x, y))
        h = g.uniform(12, 21) if d > 9 else g.uniform(8, 12)
        tree(trees, (x, y, z), h, h * .42, k, 34)
    rocks = Mesh('rocks')
    for i in range(420):
        t = CITY.exterior.interpolate(g.random(), normalized=True)
        a = g.uniform(0, 2 * pi)
        x, y = t.x + cos(a) * g.uniform(1.5, 7), t.y + sin(a) * g.uniform(1.5, 7)
        q = Point(x, y)
        if CITY.distance(q) < 1.0 or any(rd.distance(q) < 3.2 for rd in ROADS) or (x > 49 and -15 < y < 21):
            continue
        z = land(x, y)
        if i % 3 == 0:
            rock(rocks, (x, y, max(z, -.3) - .1), g.uniform(.6, 1.8), i)
        elif z > .2:
            fern(rocks, (x, y, z), g.uniform(.8, 1.7), i, i % 5 == 0)
    # planting in the kit's own planting reserves and on some roofs
    for r in city.reserve:
        if r['kind'] == 'planting':
            for j in range(3):
                fern(rocks, np.array(r['pos']) + (g.uniform(-.4, .4) * r['size'][0], g.uniform(-.3, .3) * r['size'][1], 0), g.uniform(.6, 1.1), j, j == 1)
    return [m, trees, rocks]


def city_nat(x, y):
    from tsx_build import G
    return G.natural(np.array([x]), np.array([y]))[0]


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
    from tsx_build import G
    X, Y = np.meshgrid(far, far)
    nat = G.natural(np.clip(X, -154, 153), np.clip(Y, -154, 153)) + np.maximum(0, np.hypot(X, Y) - 150) * .22 * (X < 60)
    sheet(far, far, nat, 109)
    m.poly('water', [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [(0, 0), (120, 0), (120, 120), (0, 120)], (0, 0, 1))
    return m
