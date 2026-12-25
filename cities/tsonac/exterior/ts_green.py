"""The planted borders of Tsonac's streets: low stone-edged beds at the foot of its great walls, and what climbs from them.

Each is a row of BORDERS, written by hand from the plan: where it lies, which side its wall is on, how tall it grows, where a creeper goes up, and
why somebody planted it there. Between the temple's piers a bed takes nothing from the street; elsewhere it leaves the way its 1.2 m at least.
The plants are the game's own (ts_plants.py writes their rows); the creepers are ours, rooted in the same soil and shaped to the wall as built."""
import random
from math import pi, cos, sin
import numpy as np
from lite import climber
from lite.mesh import Mesh as Piece
from ts_plan import RASTER

KERB, SOIL = .32, .25                                      # metres the kerb and the soil stand over the paving
TALL = (('shrub', 1.35, 1.75), ('leafy', 1.2, 1.7), ('fern', .8, 1.1), ('flowering', 1.05, 1.45), ('leafy', 1.0, 1.4), ('fern', .75, 1.0), ('palm', 1.5, 2.0))
LOW = (('fern', .55, .75), ('leafy', .70, .95), ('flowering', .70, .90), ('fern', .6, .8), ('shrub', .75, 1.0))
THICK = (('shrub', 1.6, 2.0), ('palm', 1.8, 2.2), ('leafy', 1.5, 1.8))
PIERS = 'rain off the terraces runs down between the piers, and the temple keeps it in these beds'
PORCH = 'whoever keeps the house behind the porch grows it up the pier'
VIEW = 'the edge over the drop, planted low so that the view stays'
#   space, (x0, y0, x1, y1) metres about the Hist, wall side, mix, creepers [(metres from the bed's middle, height, breadth)], why
BORDERS = [
    *[('temple-back', (-50.15, a, -49.35, b), 'E', TALL, [(0, h, 2.6)], PIERS) for a, b, h in ((-24.35, -20.85, 3.6), (-19.4, -15.5, 2.9), (-13.95, -9.95, 4.2), (-8.45, -4.5, 3.3), (-2.9, .95, 3.9), (2.4, 5.95, 3.0))],
    *[('temple-back', (-52.75, a, -52.1, b), 'W', LOW, [], VIEW) for a, b in ((-21.5, -17.8), (-14.6, -10.9), (-7.4, -3.7), (-.3, 3.4))],
    *[('temple-back', (a, -26.35, b, -25.65), 'N', TALL, [(0, h, 2.6)], PIERS) for a, b, h in ((-47.95, -44.35, 3.4), (-37.05, -32.75, 3.0), (-25.5, -21.75, 3.2))],
    *[('council-walk', (a, 7.4, b, 8.1), 'S', TALL, [(0, h, 2.6)], PIERS) for a, b, h in ((-47.95, -44.35, 3.1), (-42.85, -38.55, 3.9), (-31.3, -26.95, 4.2), (-25.5, -21.75, 3.0))],
    ('hist-square', (-20.3, -3.9, -18.3, -1.5), 'W', TALL, [(0, 3.8, 2.1)], PIERS), ('hist-square', (-20.3, -16.7, -18.3, -14.5), 'W', TALL, [(0, 3.4, 2.)], PIERS),
    ('water-stair', (19.6, 9.55, 22.3, 10.05), 'N', TALL, [(0, 3.2, 2.5)], 'the wall drips all day from the square above'),
    ('water-stair', (19.6, 6.45, 24.9, 6.95), 'S', TALL, [(-1.25, 3., 2.5), (1.25, 2.5, 2.4)], 'the wall drips all day from the square above'),
    ('water-stair', (25.85, 9.55, 27.35, 10.05), 'N', TALL, [(0, 2.8, 1.5)], 'the wall drips all day from the square above'), *[('water-stair', (32.1, a, 33.75, a + .5), w, THICK, [], 'where the flights meet, to rest the eye on the way up') for a, w in ((9.55, 'N'), (6.42, 'S'))],
    ('quay-terrace', (30.6, -2.6, 31.05, 5.6), 'E', TALL, [], VIEW),
    ('west-way', (-21.7, 17.2, -21.1, 22.4), 'E', TALL, [(0, 3., 2.8)], "the elders' household planted it, up the side of their own street"), ('west-way', (-21.7, 30.8, -21.1, 34.0), 'E', TALL, [], 'the edge over the drop'),
    ('roof-walk', (-19.3, 33.35, -12.4, 33.95), 'S', LOW, [], VIEW), ('roof-walk', (-11., 33.35, -4.6, 33.95), 'S', LOW, [], VIEW),
    ('west-way', (-25.55, 17.2, -24.95, 22.6), 'W', TALL, [], "the elders' household planted it, up the side of their own street"), ('west-way', (-27.35, 37.15, -26.8, 38.4), 'W', TALL, [(0, 3., 1.8)], "the watch's own, fed from the cistern"),
    ('cargo', (31.15, 10.1, 31.65, 11.85), 'W', TALL, [(0, 3., 1.5)], 'beside the foot of the stair, where its water runs out'),
    ('cargo', (50.7, 6.7, 51.12, 10.2), 'E', LOW, [], 'the edge over the water, where nothing is landed'),
    *[('quay-stair-north', (a, 21.05, a + .55, 22.1), w, TALL, [], 'one each side of the stair head, to be seen from the water') for a, w in ((31.15, 'W'), (34.1, 'E'))],
    ('quay-stair-north', (34.1, 16.02, 34.62, 16.88), 'E', THICK, [(.2, 3.6, 2.6)], 'the stair drips here'), ('quay-stair-north', (31.13, 16.02, 31.62, 16.88), 'W', THICK, [(-.2, 3.3, 2.6)], 'the stair drips here'),
    *[('hist-square', (x - .5, 11.15, x + .5, 11.68), 'N', LOW, [(0, h, .95)], PORCH) for x, h in ((-11.45, 3.2), (-8.35, 2.6), (-5.05, 3.1), (2.35, 3.2), (5.55, 2.7), (8.75, 3.3), (11.95, 2.9))],
    *[('hist-square', (x - .5, -18.25, x + .5, -17.72), 'S', LOW, [(0, h, .95)], PORCH) for x, h in ((-12.3, 3.1), (-9.4, 2.6), (-6.45, 3.3), (-3.4, 2.8), (-.45, 3.2))],
    *[('hist-square', (x - .5, -20.05, x + .5, -19.52), 'S', LOW, [(0, h, .95)], PORCH) for x, h in ((6.45, 3.2), (10.8, 3.))],
]
AWNINGS = [('CarversYard', 'S', 1.45, 3.85, .82), ('CarversYard', 'S', 4.55, 6.85, .82), ('CarversYard', 'E', 2.2, 4.5, 1.1)]          # building, side, from, to along it, how far out: shade for the cutters, and for whoever stands watching them; none in the bay by the trade sign, which hangs past the corner and is read from the west
RIM = (4.75, 34)                                           # the Hist's own bed: ferns just inside its kerb, metres from the middle and how many
OUT = dict(N=(0, -1), S=(0, 1), E=(-1, 0), W=(1, 0))      # from the wall into the street


def model(n):
    """The model a row of BORDERS is part of: beds near each other, four at the most and 20 m from end to end, so that none is heavy or wide."""
    space = BORDERS[n][0]; k = m = 0; b = None
    for q in (q for q in BORDERS[:n + 1] if q[0] == space):
        x0, y0, x1, y1 = q[1]; w = b and (min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1))
        if w and m < 4 and max(w[2] - w[0], w[3] - w[1]) < 20:
            b, m = w, m + 1
        else:
            b, m, k = q[1], 1, k + 1
    return 'GreenBed_' + ''.join(q.title() for q in space.split('-')) + str(k)


def beds(city):
    if city.lod:                 # too low to be seen from far off
        return
    from ts_build import K, STONE2, axes, Z
    for n, (space, (x0, y0, x1, y1), side, mix, up, why) in enumerate(BORDERS):
        name = model(n); m = city.mesh.get(name) or city.new(name)
        keep, m.r = m.r, random.Random(n * 71 + 5); z = float(RASTER.at((x0 + x1) / 2, (y0 + y1) / 2)[1]); w = .2 if min(x1 - x0, y1 - y0) > .5 else .13
        ox, oy = OUT[side]
        for sd, (a, b, c, d) in dict(S=(x0, y0, x1, y0 + w), N=(x0, y1 - w, x1, y1), W=(x0, y0, x0 + w, y1), E=(x1 - w, y0, x1, y1)).items():
            if sd == side:
                continue
            along = c - a > d - b; L = max(c - a, d - b) - (0 if along == (side in 'NS') else w)          # the ends stop at the back of the long kerb
            k = max(1, round(L / 1.05)); cut = np.r_[0, np.cumsum([m.r.uniform(.8, 1.2) for _ in range(k)])]; cut *= L / cut[-1]
            s0 = (a if along else b) + (w if (not along and side == 'N') or (along and side == 'E') else 0)
            for s, t in zip(cut, cut[1:]):
                q = s0 + (s + t) / 2; o = np.array((q, (b + d) / 2, z - .03) if along else ((a + c) / 2, q, z - .03)); v = m.r.uniform(.82, 1.06)
                m.block('trim', o, axes(0. if along else pi / 2), (t - s - .012, w, KERB + .03 + m.r.uniform(-.012, .012)), STONE2, .03, .012, 'd', rgb=np.full(3, v))
        m.poly('soil', [(x0, y0, z + SOIL), (x1, y0, z + SOIL), (x1, y1, z + SOIL), (x0, y1, z + SOIL)], [(x / 3, y / 3) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], (0, 0, 1))
        m.hit(((x0 + x1) / 2, (y0 + y1) / 2, z + KERB / 2), (x1 - x0, y1 - y0, KERB)); m.r = keep
        city.reserve.append(dict(kind='border', pos=[round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2), round(z + SOIL, 3)], size=[round(x1 - x0, 2), round(y1 - y0, 2)], note=why, row=n))


def shades(city):
    if city.lod:
        return
    from ts_build import K, edge
    import ts_plan as T
    for i, (k, side, a, b, out) in enumerate(AWNINGS):
        v = T.BUILD[k]; m = city.mesh[k]; keep, m.r, m.thrift = (m.r, m.thrift), random.Random(i * 13 + 3), True
        K.awning(m, edge(T.m2(v['rect']), side), a, b, v['floor'] + 3.0, out, .45, bool(i % 2)); m.r, m.thrift = keep


def climb(city):
    """The creepers, once every wall stands."""
    from sleeper_green import LOOK, SKIP
    A = [(k, a) for n, m in city.mesh.items() if n != 'Leaf' for k, a in m.arrays().items() if k not in SKIP]
    T = np.concatenate([a[..., :3] for _, a in A]); dark = np.concatenate([np.full(len(a), k in ('dark', 'glow')) for k, a in A]); lo, hi = T.min(1), T.max(1); n = 0
    if city.lod:
        return
    shades(city)                 # after the walls are read, so that no creeper before them moves
    for i, (space, (x0, y0, x1, y1), side, mix, up, why) in enumerate(BORDERS):
        ox, oy = OUT[side]; z = float(RASTER.at((x0 + x1) / 2, (y0 + y1) / 2)[1]) + SOIL; c = np.array(((x0 + x1) / 2, (y0 + y1) / 2))
        wall = c - np.array((ox, oy)) * ((x1 - x0) / 2 if side in 'EW' else (y1 - y0) / 2)
        for s, high, wide in up:
            p = wall + np.array((-oy, ox)) * s + np.array((ox, oy)) * .15; near = ((hi[:, :2] > p - wide / 2 - 1.6) & (lo[:, :2] < p + wide / 2 + 1.6)).all(1)
            try:
                f, holes, _ = climber.wall(T[near], (*p, z), (ox, oy, 0), wide, high + .4, dark[near])
            except ValueError as e:
                print('no wall for the creeper of', space, i, e); continue
            g = Piece(); n += 1
            climber.climb(g, f, f.L * (.36, .62, .5)[n % 3], LOOK, high=high, wide=wide * .96, holes=holes, seed=400 + n)
            g.parts['wood'] = [tuple(v[(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1) > 0] for v in (P, UV, C, N)) for P, UV, C, N in g.parts.get('wood', ())]
            city.mesh[model(i)].take(g)


def rows(put):
    """The plants of every border and of the Hist's rim; put is ts_plants' own."""
    from ts_build import S, RISE
    from ts_plants import SPREAD
    for n, (space, (x0, y0, x1, y1), side, mix, up, why) in enumerate(BORDERS):
        r = random.Random(n * 37 + 11); z = float(RASTER.at((x0 + x1) / 2, (y0 + y1) / 2)[1]) + SOIL; ns = side in 'NS'; L, d = (x1 - x0, y1 - y0) if ns else (y1 - y0, x1 - x0)
        ranks = [.5] if d < 1.3 else [.27, .73]
        for t in ranks:
            i = r.randrange(len(mix)); s = .38
            while s < L - .3:
                kind, a, b = mix[i % len(mix)]; i += 1; room = min(d, .9) + .75; tall = min(r.uniform(a, b), room / (.62 * SPREAD[kind]))          # no taller than its breadth has room for
                e = (d - .2) * t + r.uniform(-.05, .05); u = x0 + s if ns else y0 + s; v = dict(N=y1 - e, S=y0 + e, E=x1 - e, W=x0 + e)[side]
                put(r, 'border', *((u, v) if ns else (v, u)), z, kind, tall, room)
                s += dict(fern=.95, leafy=.8, shrub=.85, flowering=.95, palm=1.0)[kind] * (.82 if mix is LOW else 1.) * r.uniform(.9, 1.1)
    R, k = RIM; r = random.Random(9)
    for i in range(k):
        a = 2 * pi * (i + r.uniform(-.2, .2) + .55 * (1 - i % 4 * 2 / 3)) / k; kind, lo, hi = LOW[(0, 1, 0, 3, 2)[r.randrange(5)]]          # in fours, drawn together, with a gap between: nobody planted them in a ring
        put(r, 'rim', (R + r.uniform(-.1, .1)) * cos(a), (R + r.uniform(-.1, .1)) * sin(a), S + 6 * RISE + .1, kind, min(max(r.uniform(.72 * lo, 1.2 * hi), .66), 1.5 / (.62 * SPREAD[kind])), 1.5)
