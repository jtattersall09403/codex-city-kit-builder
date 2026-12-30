"""What grows from earth in Tsonac: a row for each plant, never a model (docs/plant-kit.md). Pots, roof troughs and beds.

rows(city) gives them in metres about the Hist. A bed is filled as a gardener would: its few tall plants first, in the middle of
their ground, then lower ones about them, and what is lowest along the edge. Nothing stands in a wall, on paving or in a way."""
import random
from math import hypot
import numpy as np
from shapely import Point
import ts_dress
from ts_plan import U

SPREAD = dict(fern=2.1, leafy=1.3, shrub=.9, flowering=1.42, palm=.9, banana=.5, slim=.47, tree=.65)
VIEW = 21.          # metres about the Hist where no garden tree stands: the square looks at the Xanmeer over these beds
POTS = (('palm', 1.45, 1.9), ('flowering', .75, 1.0), ('leafy', .85, 1.15), ('fern', .55, .72), ('palm', 1.2, 1.6), ('leafy', .75, 1.0))
TROUGHS = (('leafy', .70, .95), ('fern', .46, .60), ('flowering', .66, .85), ('shrub', .80, 1.15), ('leafy', .75, 1.05))
LOW = (('fern', .50, .75), ('leafy', .70, 1.05), ('flowering', .70, 1.0), ('fern', .55, .85))
MID = (('leafy', 1.2, 1.8), ('palm', 1.5, 2.4), ('shrub', 1.2, 1.9), ('flowering', 1.7, 2.2))


def rows(city):
    boxes = [(np.asarray(c, float), np.asarray(s, float), np.asarray(A, float)) for m in city.mesh.values() for c, s, A in (b[:3] for b in m.boxes)]
    mid = np.array([b[0] for b in boxes]); far = np.array([np.linalg.norm(b[1]) / 2 for b in boxes])
    stood = [np.asarray(p, float) for *_, p, _ in ts_dress.placed()] + [np.asarray(p, float) for *_, p, _ in ts_dress.placed(False)] + [np.asarray(q[1], float) for q in city.rocks]

    def free(x, y, z, room):
        """Whether nothing solid stands within `room` metres of a stem, from the soil to a metre over it."""
        for i in np.nonzero(np.hypot(mid[:, 0] - x, mid[:, 1] - y) < far + room)[0]:
            c, s, A = boxes[i]; v = np.abs(A.T @ (np.array((x, y, z + .6)) - c)) - s / 2
            if v[2] < .45 and np.linalg.norm(np.maximum(v[:2], 0)) < room:
                return False
        return not any(hypot(p[0] - x, p[1] - y) < room + .45 and abs(p[2] - z) < 1. for p in stood)

    out = []
    def put(r, what, x, y, z, kind, tall, wide, held=True):
        if any(hypot(p['at'][0] - x, p['at'][1] - y) < .6 and abs(p['at'][2] - z) < .7 for p in out):
            return                          # two troughs that meet at a corner share one plant
        q = dict(what=f'{what}/{round(x, 1)},{round(y, 1)},{round(z, 1)}', kind=kind, at=[round(float(v), 3) for v in (x, y, z)], tall=round(tall, 2), wide=round(min(wide, SPREAD[kind] * tall * 1.15), 2), turn=round(r.uniform(0, 6.28), 2))
        out.append({**q, 'fixture': 'built in'} if held else q)

    for n, q in enumerate(k for k in city.reserve if k['kind'] == 'planter'):
        x, y, z = q['pos']; w, d = q['size']; r = random.Random(round(x * 91 + y * 57 + z * 13))
        if abs(w - d) < .05:                                    # a stone pot on its own, seen from every side
            kind, a, b = POTS[r.randrange(len(POTS))]; put(r, 'pot', x, y, z, kind, r.uniform(a, b), 1.5)
            continue
        X = np.array(q['along']); k = 2 if w > 1.9 else 1; i = r.randrange(len(TROUGHS))
        for j in range(k):
            kind, a, b = TROUGHS[(i + j) % len(TROUGHS)]; t = ((j + .5) / k - .5) * w * .92
            put(r, 'trough', x + X[0] * t, y + X[1] * t, z, kind, r.uniform(a, b), max(1.0, w / k * 1.1))
    for q in (k for k in city.reserve if k['kind'] == 'planting'):
        g, z = q['poly'], q['pos'][2]; r = random.Random(round(g.centroid.x * 91 + g.centroid.y * 57)); x0, y0, x1, y1 = g.bounds; got = []
        def fill(kinds, inset, gap, tries, most):
            n = 0; i = r.randrange(len(kinds))
            for _ in range(tries):
                if n >= most:
                    break
                x, y = r.uniform(x0, x1), r.uniform(y0, y1); p = Point(x, y)
                edge = g.exterior.distance(p) if g.contains(p) else -1
                if edge < inset or any(hypot(x - a, y - b) < (gap + c) / 2 for a, b, c in got):
                    continue
                kind, a, b = kinds[(i + n) % len(kinds)]
                if kind in ('tree', 'slim', 'banana') and (hypot(x, y) < VIEW or not free(x, y, z, 1.0)) or not free(x, y, z, .45):
                    continue
                tall = r.uniform(a, b); room = 2 * edge + (.5 if tall < 2.5 else 2.4)
                if room < SPREAD[kind] * tall * .8:
                    continue
                put(r, 'bed', x, y, z, kind, tall, room, False); got.append((x, y, gap)); n += 1
        if g.area > 22:
            fill((('slim', 4.4, 6.), ('banana', 4.3, 5.2), ('tree', 4.2, 5.6)), 1.0, 4.2, 200, max(1, int(g.area / 45)))
        fill(MID, .75, 2.1, 300, max(1, int(g.area / 7)))
        fill(LOW, .40, 1.25, 600, max(2, int(g.area / 2.6)))
    for q in (k for k in city.reserve if k['kind'] == 'tree'):
        put(random.Random(3), 'root tree', *q['pos'], 'tree', 12.5, 8.4, False)
    import ts_green
    ts_green.rows(put)
    return out
