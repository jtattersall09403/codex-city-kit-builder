"""Tsonac's rocks: ten shapes of the hill the city is cut from, and where each stands.

River-worn boulders for the water's edge, ledged crags for the hill, and the masons' own workings: faces sawn in steps, as a quarry leaves them.
`python ts_rocks.py` lays all ten out in a row for `SCENE=rocks` to draw.
"""
from math import pi
import hashlib, pickle
from pathlib import Path
import numpy as np
import lean, rock
from lite import collide
from lean import Mesh
from rock import carve

RIVER = dict(worn=.38, rough=.08, moss=.75, sides=13)
HILL = dict(worn=.24, rough=.15, moss=.85, sides=14)
SHAPES = dict(
    CobbleA=lambda: carve(101, [((0, 0, .18), (.62, .5, .42)), ((.75, .35, .05), (.42, .36, .30)), ((.3, -.62, .0), (.34, .38, .26))], 260, depth=.3, **RIVER),
    BoulderA=lambda: carve(112, [((0, 0, .45), (1.35, 1.05, .95))], 380, joints=[((1, .3, .1), .25, .05, .10)], depth=.6, **RIVER),
    BoulderB=lambda: carve(127, [((0, 0, .55), (1.1, 1.3, 1.15)), ((1.05, -.5, .1), (.8, .75, .6))], 480, depth=.7, **RIVER),
    BoulderC=lambda: carve(133, [((0, 0, .3), (1.9, 1.2, .72)), ((-1.2, .7, .1), (.9, .8, .6))], 480, joints=[((.2, 1, .2), -.1, .06, .12)], depth=.6, **RIVER),
    SplitA=lambda: carve(141, [((-.55, 0, .7), (.95, 1.2, 1.35)), ((.75, .1, .45), (.8, 1.1, 1.0))], 560, joints=[((1, .12, -.12), .2, .09, .5)], depth=.8, **HILL),
    LedgeA=lambda: carve(152, [((0, 0, .8), (2.6, 1.5, 1.5)), ((1.9, -.6, .3), (1.5, 1.2, .95))], 900, beds=(.8, .16, (.12, -.08)), joints=[((1, .2, 0), .6, .07, .3)], depth=1.1, grid=90, **HILL),
    CragA=lambda: carve(163, [((0, 0, 1.7), (2.2, 1.9, 3.0)), ((1.9, -.5, .7), (1.7, 1.5, 1.7)), ((-1.8, -.3, .5), (1.5, 1.3, 1.5))], 1300, beds=(1.25, .20, (-.10, .14)), joints=[((1, .3, .06), .75, .10, .45), ((.9, -.4, .1), -1.1, .09, .4)], depth=1.6, grid=100, **HILL),
    CragB=lambda: carve(174, [((-1.2, 0, 1.3), (2.4, 1.7, 2.4)), ((1.7, .2, 1.0), (2.2, 1.7, 1.9)), ((.2, -1.3, .3), (1.6, 1.0, 1.0))], 1300, beds=(1.1, .20, (.16, .05)), joints=[((1, -.15, .05), .3, .11, .5)], depth=1.6, grid=100, **HILL),
    FaceA=lambda: carve(185, [((-2.2, .4, 1.4), (2.6, 1.7, 2.3)), ((1.5, .6, 2.0), (2.7, 1.9, 3.2)), ((3.6, -.2, .8), (1.7, 1.4, 1.8)), ((-.4, -.9, .3), (1.9, 1.0, 1.1))], 1500, beds=(1.45, .24, (.06, .10)), joints=[((1, .1, .05), -.2, .12, .5), ((1, -.25, 0), 2.6, .10, .45)], depth=1.8, grid=110, **HILL),
    QuarryA=lambda: carve(196, [((0, .4, 1.5), (2.9, 2.0, 2.6)), ((2.2, .2, .9), (1.8, 1.6, 1.9))], 1400, beds=(1.1, .16, (.05, .05)), depth=1.6, grid=100,
                          cuts=[((-3.2, -3, .55), (.9, -.55, 5)), ((-3.2, -3, 1.55), (-.35, .35, 5)), ((.9, -3, 1.2), (2.3, -.2, 5))], **HILL),
)


HERE = Path(__file__).resolve().parent
_kept = {}


def shapes():
    """The ten, shaded by their own hollows; kept in work/ts until this file or the sculptor changes."""
    if not _kept:
        key = hashlib.sha1(b''.join(Path(p).read_bytes() for p in (__file__, rock.__file__, lean.__file__, collide.__file__))).hexdigest()[:12]
        f = HERE.parents[2] / f'work/ts/rocks-{key}.pkl'
        if f.exists():
            _kept.update(pickle.loads(f.read_bytes()))
        else:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(4) as pool:
                _kept.update(zip(SHAPES, pool.map(_one, SHAPES)))
            f.parent.mkdir(parents=True, exist_ok=True)
            for old in f.parent.glob('rocks-*.pkl'):
                old.unlink()
            f.write_bytes(pickle.dumps(dict(_kept)))
    return _kept


# hand-set: shape, metres east and north, turn (its worked side faces -y at 0), size
SET = [('CragA', -31, 47, .6, 1.15), ('FaceA', -13.5, 51.5, -.5, 1.1), ('LedgeA', -18, 59.5, 2.2, 1.), ('QuarryA', -46.5, 42, -2.36, 1.2)]

# heaps at the quay's two corners and along its banks, as the arrival picture has them: metres east and north, how many, how far they spill
HEAP = [(50.5, 16.8, 9, 3.2), (57, 19.5, 9, 4.), (47, 21.5, 5, 2.5), (52.5, -23.5, 9, 3.4), (57.5, -28.5, 10, 4.2), (50, -31, 6, 3.), (54.5, 27, 7, 4.)]


# How far each shape is taken to reach when rocks are scattered, in metres: fixed here, so that a shape cut to fewer triangles moves no rock.
REACH = dict(CobbleA=1.1370, BoulderA=1.4692, BoulderB=1.6651, BoulderC=2.3837, SplitA=1.8831, LedgeA=3.3212, CragA=3.5967, CragB=3.8036, FaceA=4.9945, QuarryA=3.8629)


def place(outline, roads, land, edge):
    """[(shape, (x, y, z), yaw, scale)]. Big rock goes where the ground is steep, river rock to the waterline, small rock to the feet of big rock.
    Nothing stands within a body's width of a street, a wall or a road."""
    from shapely import Point
    g = np.random.default_rng(21); S = shapes(); out = []; H = {}

    def ground(x, y):
        k = (round(x, 1), round(y, 1))
        if k not in H:
            H[k] = float(land(*k))
        return H[k]

    def try_(k, x, y, scale, yaw=None, apart=.8, hand=False):
        m = S[k]; r = REACH[k] * scale; q = Point(x, y)
        if outline.distance(q) < r * .92 + .35 or any(d.distance(q) < r + 1.7 for d in roads):
            assert not hand, (k, x, y, 'stands on a street')
            return False
        if any(np.hypot(x - o[1][0], y - o[1][1]) < apart * (r + REACH[o[0]] * o[3]) for o in out):
            return False
        ring = [ground(x + r * .7 * np.cos(a), y + r * .7 * np.sin(a)) for a in np.arange(0, 2 * pi, pi / 3)]; z = ground(x, y)
        low = min(ring); z = min(z, low + m.depth * scale * .42)        # the open underside stays buried on the downhill side
        if k[:6] == 'Cobble':                                            # small stones lie on steep ground too: bed them by their full reach
            z = min(z, min(ground(x + r * np.cos(a), y + r * np.sin(a)) for a in np.arange(0, 2 * pi, pi / 4)) + .12 * scale)
        gx, gy = ground(x + 1, y) - ground(x - 1, y), ground(x, y + 1) - ground(x, y - 1)
        down = np.arctan2(-gy, -gx) + pi / 2
        out.append((k, (round(x, 2), round(y, 2), round(z - .06 * scale, 2)), round(float(down + g.uniform(-.5, .5) if yaw is None else yaw), 3), round(float(scale), 2)))
        return True
    for k, x, y, a, s in SET:
        try_(k, x, y, s, a, hand=True)
    for x, y, n, spill in HEAP:
        for i in range(n * 12):
            if n and try_(('LedgeA', 'BoulderB', 'BoulderC', 'SplitA', 'BoulderA')[g.integers(5)], *(g.normal(0, spill * .6, 2) + (x, y)), g.uniform(.7, 1.3), apart=.52):
                n -= 1
    rim = outline.exterior; L = rim.length
    spots = []
    for i in range(2600):
        t = rim.interpolate(g.random() * L); a = g.uniform(0, 2 * pi); d = 1.2 + 26 * g.random() ** 1.3
        x, y = t.x + np.cos(a) * d, t.y + np.sin(a) * d
        if outline.contains(Point(x, y)) or x > edge - 1.5 and -21 < y < 13:        # the quay's own water stays open for rafts
            continue
        z = ground(x, y); slope = np.hypot(ground(x + 1, y) - z, ground(x, y + 1) - z); spots.append((x, y, z, slope))
    def pick(names, want, ok, size, apart):
        n = 0
        for x, y, z, s in spots:
            if n < want and ok(z, s) and try_(names[g.integers(len(names))], x, y, g.uniform(*size), apart=apart):
                n += 1
    pick(('CragA', 'CragB', 'FaceA'), 11, lambda z, s: z > 1.5 and s > .5, (.8, 1.2), 1.15)
    pick(('LedgeA', 'SplitA', 'CragB'), 16, lambda z, s: z > .6 and s > .38, (.8, 1.15), .95)
    pick(('BoulderA', 'BoulderB', 'BoulderC', 'SplitA', 'LedgeA'), 34, lambda z, s: -.9 < z < .9, (.75, 1.35), .72)
    pick(('BoulderA', 'BoulderB', 'BoulderC'), 26, lambda z, s: z > .9 and s > .25, (.6, 1.1), .75)
    big = list(out)
    for i in range(400):                            # broken pieces at the foot of what broke
        if len(out) - len(big) >= 42:
            break
        k, p, yaw, sc = big[g.integers(len(big))]; a = g.uniform(0, 2 * pi); r = REACH[k] * sc * g.uniform(.95, 1.3)
        if ground(p[0] + r * np.cos(a), p[1] + r * np.sin(a)) > -.6:
            try_('CobbleA', p[0] + r * np.cos(a), p[1] + r * np.sin(a), g.uniform(.6, 1.25), apart=.62)
    return out


def laid(rocks):
    """Every rock where it stands, as one mesh to look at or to walk on."""
    m = Mesh('rocks'); S = shapes()
    for k, p, yaw, s in rocks:
        m.add(S[k], p, yaw, s)
    return m


def solids(rocks):
    """Corner sets of the solids to collide with, where they stand."""
    S = shapes(); out = []
    for k, p, yaw, s in rocks:
        c, q = np.cos(yaw), np.sin(yaw); R = np.array(((c, -q, 0), (q, c, 0), (0, 0, 1)))
        out += [h * s @ R.T + p for h in S[k].hulls]
    return out


def _one(k):
    m = SHAPES[k](); m.name = k; lean.shade([m])
    return m


if __name__ == '__main__':
    import time
    t = time.time(); S = shapes(); print(round(time.time() - t, 1), 's')
    row = Mesh('row'); x = 0
    for i, (k, m) in enumerate(S.items()):
        r = max(1.1, m.reach); x += r; row.add(m, (x, 0, 0)); x += r + .4
        a = m.arrays()['rock']; area = np.linalg.norm(np.cross(a[:, 1, :3] - a[:, 0, :3], a[:, 2, :3] - a[:, 0, :3]), axis=1).sum() / 2
        print(f'{k:9} {m.count():5} tris {area:6.1f} m2 {m.count() / area:5.1f} a m2, reach {m.reach:.1f} top {m.top:.1f}, solids {len(m.hulls)}')
    g = np.array([[(x0, y0, 0, 0, 0, 1, x0 / 3, y0 / 3, .8, .8, .7) for x0, y0 in q] for q in (((-5, -30), (x + 5, -30), (x + 5, 30)), ((-5, -30), (x + 5, 30), (-5, 30)))])
    np.savez(Path(__file__).resolve().parents[3] / 'work/ts/rocks.npz', **{'city:rock': row.arrays()['rock'].astype('f4'), 'city:soil': g.astype('f4'), 'trees': np.zeros((0, 7))})
    print('row', round(x, 1))
