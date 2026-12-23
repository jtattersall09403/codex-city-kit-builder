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
    """An old leaning Hist: twisted trunk, long level limbs, a broad flat crown."""
    g = np.random.default_rng(4)
    b = np.array(base, float)
    spine = [b + v for v in ((-.9, .3, -.4), (-.6, .3, 1.2), (.1, .1, 2.7), (1.0, -.1, 3.9), (1.5, -.2, 5.0))]
    for i in range(4):
        a = i * pi / 2
        off = lambda t: np.array((cos(a + t * 2.4), sin(a + t * 2.4), 0)) * (.62 - .25 * t)
        limb(m, [p + off(j / 4) for j, p in enumerate(spine)], [.95, .75, .6, .5, .4], 9)
    for i in range(13):
        a = i * 2 * pi / 13 + g.uniform(-.15, .15)
        L = g.uniform(2.2, 3.1)
        d = np.array((cos(a), sin(a), 0)); s = np.array((-sin(a), cos(a), 0)) * g.uniform(-.7, .7)
        limb(m, [spine[1] + d * .5, spine[0] + d * 1.3 + Z * .75, b + d * 2.1 + s * .5 + Z * .22, b + d * L + s - Z * .25], [.42, .33, .22, .10], 7)
    for i in range(11):
        a = i * 2 * pi / 11 + g.uniform(-.2, .2)
        L = g.uniform(4.2, 6.6)
        d = np.array((cos(a), sin(a), 0))
        s = np.array((-sin(a), cos(a), 0)) * g.uniform(-1, 1)
        top = spine[4] - Z * g.uniform(0, 1.3)
        q = [top, top + d * L * .35 + Z * g.uniform(.3, 1.2), top + d * L * .7 + s + Z * g.uniform(.6, 1.9), top + d * L + s * 1.4 + Z * g.uniform(1., 2.4)]
        limb(m, q, [.40, .28, .17, .06], 7)
        for t, r in ((q[3], 1.9), (q[2] + Z * .8, 1.7), ((q[1] + q[2]) / 2 + Z * 1.4, 1.5)):
            crown(m, t, r, 85, i * 9 + int(r * 10), .48, tone=(1.25, 1.2, .8), size=.42)
    crown(m, spine[4] + Z * 2.6, 3.4, 220, 99, .5, tone=(1.25, 1.2, .8), size=.45)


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
    """A broad-leaved ground plant."""
    g = np.random.default_rng(seed)
    b = np.array(base, float)
    for i in range(13):
        a = i * 2.4 + g.uniform(-.2, .2)
        d = np.array((cos(a), sin(a), 0)); s = np.array((-sin(a), cos(a), 0)) * r * g.uniform(.10, .15)
        up, out = g.uniform(.45, 1.15) * r, g.uniform(.55, 1.05) * r
        P = [b + d * out * t + Z * up * (1.9 * t - 1.25 * t * t) for t in (0, .3, .6, .85, 1)]
        W = (.25, .9, 1., .6, .05)
        c = np.array((1.7, .34, .36) if red and i % 3 else (.8, 1.05, .6)) * g.uniform(.7, 1.25)
        for p, q, w0, w1, v0, v1 in zip(P, P[1:], W, W[1:], (1, .7, .4, .15), (.7, .4, .15, 0)):
            Q = [p - s * w0, p + s * w0, q + s * w1, q - s * w1]
            n = np.cross(Q[1] - Q[0], Q[2] - Q[0]); n /= np.linalg.norm(n)
            uv = [(0, v0), (1, v0), (1, v1), (0, v1)]
            if n[2] < 0:
                Q, uv, n = Q[::-1], uv[::-1], -n
            m.poly('blade', Q, uv, n * .7 + Z * .4, c)


def rock(m, c, r, seed):
    g = np.random.default_rng(seed)
    n, k = 18, 11
    ph = g.uniform(0, 6, (5, 3)); fr = g.uniform(1.2, 4.2, (5, 3))
    P = np.zeros((k + 1, n + 1, 3))
    for i in range(k + 1):
        for j in range(n + 1):
            t, a = pi * i / k, 2 * pi * (j % n) / n
            d = np.array((sin(t) * cos(a), sin(t) * sin(a), cos(t)))
            f = 1 + sum(.16 / (q + 1) ** .5 * abs(np.sin(fr[q] @ d + ph[q].sum())) * (1 if q % 2 else -1) for q in range(5))
            P[i, j] = np.array(c) + d * (1, .85, .72) * r * f
    N = P - np.array(c); N = N / np.linalg.norm(N, axis=-1, keepdims=True)
    for i in range(k):
        for j in range(n):
            q = [(i + 1, j), (i + 1, j + 1), (i, j + 1), (i, j)]
            m.poly('rock', [P[v] for v in q], [(0, 0)] * 4, [N[v] for v in q], (.75, .85, .6) if N[i, j][2] > .55 else (1, 1, 1))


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


def lantern(m, p):
    """Where the game's own lantern will hang."""
    A = axes(0)
    uv = lambda f, x, y, w, h, k: (x, y)
    m.block('flame', p - Z * .15, A, (.17, .17, .26), uv)
    m.block('bark', p + Z * .11, A, (.26, .26, .06), uv)
    m.block('bark', p - Z * .20, A, (.24, .24, .05), uv)
    m.block('bark', p + Z * .17, A, (.03, .03, .5), uv)


def scene(city, land):
    import ts_plan as T
    from ts_build import ROADS, natural, _o as CITY, S
    from shapely import prepare
    prepare(CITY)
    g = np.random.default_rng(12)
    m = Mesh('preview')
    h = Mesh('hist')
    hist(h, (0, 0, 0))
    m.add(h, (0, 0, S + 1.45), .6, (1.28, 1.28, 1.35))
    # a few jungle trees, used many times
    kinds = []
    for i in range(6):
        t = Mesh('t%d' % i)
        tree(t, (0, 0, 0), 16 + i, 6.2 + .5 * i, i + 3, 46)
        kinds.append(t)
    big = Mesh('big')
    tree(big, (0, 0, 0), 21, 11, 77, 90)
    where, taken, k = [], [], 0
    for r in city.reserve:
        if r['kind'] == 'tree':
            where.append((6, *r['pos'], 1., 1., 0))
    while len(taken) < 900 and k < 40000:
        k += 1
        a, r = g.uniform(0, 2 * pi), 40 + 205 * g.random() ** .75
        x, y = r * cos(a), r * sin(a)
        q = Point(x, y)
        d = CITY.distance(q)
        if d < 5 or any(hypot(x - t[0], y - t[1]) < 5.6 for t in taken):
            continue
        z = land(x, y) if r < 150 else float(natural(np.array([max(-154, min(153, x))]), np.array([max(-154, min(153, y))]))[0]) + max(0, r - 150) * .22 * (x < 60)
        if z < .5 or any(rd.distance(q) < 5 for rd in ROADS):
            continue
        taken.append((x, y))
        s = g.uniform(.75, 1.25) if d > 10 else g.uniform(.5, .8)
        where.append((k % 6, x, y, z, g.uniform(0, 6.28), s * (1.5 if d > 60 and k % 5 == 0 else 1), 1))
    # undergrowth, so no bare floor shows between the trunks
    for i in range(2):
        t = Mesh('u%d' % i)
        crown(t, (0, 0, .5), 1.5, 60, 300 + i, .55, tone=(.75, .95, .7), size=.55)
        kinds.append(t)
    for i in range(5200):
        a, r = g.uniform(0, 2 * pi), 40 + 190 * g.random() ** .6
        x, y = r * cos(a), r * sin(a)
        if CITY.distance(Point(x, y)) < 5 or any(rd.distance(Point(x, y)) < 3.4 for rd in ROADS):
            continue
        z = land(x, y) if r < 109 else float(natural(np.array([max(-154, min(153, x))]), np.array([max(-154, min(153, y))]))[0]) + max(0, r - 150) * .22 * (x < 60)
        if z > .3:
            where.append((7 + i % 2, x, y, z, g.uniform(0, 6.28), g.uniform(.7, 1.9) * (1 + r / 220), 1))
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
        if (slope > .55 or z < .4) and g.random() < .42:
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
                rocks.add(plants[g.integers(8)], np.array(r['pos']) + (g.uniform(-.3, .3), g.uniform(-.3, .3), 0), g.uniform(0, 6), g.uniform(.75, 1.35))
        if r['kind'] == 'planting':
            x0, y0, x1, y1 = r['bounds']
            for j in range(int((x1 - x0) * (y1 - y0) / 1.7)):
                x, y = g.uniform(x0 + .4, x1 - .4), g.uniform(y0 + .4, y1 - .4)
                kk, zz, who = T.RASTER.at(x, y)
                if kk == T.RASTER.BED and hypot(x - 9.8 * -T.U, y + 18.8 * T.U) > 2.6:
                    rocks.add(plants[g.integers(8)], (x, y, r['pos'][2]), g.uniform(0, 6), g.uniform(.8, 2.1))
    lamps = Mesh('lanterns')
    for l in city.lamps:
        if l['kind'] == 'lantern':
            lantern(lamps, np.array(l['pos']))
        if l['kind'] == 'fire':
            for j in range(9):
                a = np.array(l['at']) + (g.uniform(-.45, .45), g.uniform(-.2, .2), 0)
                lamps.poly('flame', [a - (.1, 0, 0), a + (.1, 0, 0), a + (g.uniform(-.1, .1), 0, g.uniform(.25, .6))], [(0, 0), (1, 0), (.5, 1)], (0, -1, 0))
    return [m, rocks, lamps], kinds[:6] + [big] + kinds[6:], np.array(where)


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
