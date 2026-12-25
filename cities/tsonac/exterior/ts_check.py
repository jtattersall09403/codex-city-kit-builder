"""Fast checks on the built city. `python ts_check.py` prints faults; nothing printed under a heading means it passed."""
import sys
from collections import defaultdict
import numpy as np
import ts_build as B
import ts_plan as T

LOTS = dict(Street_Fixed=34, Planters=29, Frames=4, Street_Signs=6)       # parts that hold several separate things: how many


def winding(c):
    """Every triangle must face the way its normals say."""
    bad = {}
    for k, m in (*c.mesh.items(), *B.ts_rocks.shapes().items()):
        for mat, a in m.arrays().items():
            n = np.cross(a[:, 1, :3] - a[:, 0, :3], a[:, 2, :3] - a[:, 0, :3])
            wrong = (n * a[..., 3:6].mean(1)).sum(1) < -1e-7
            if wrong.any():
                bad[k, mat] = (int(wrong.sum()), a[wrong][0, 0, :3].round(1).tolist())
    return bad


def smeared(c):
    """Square metres of stone or timber whose picture is squeezed into almost nothing, so it shows as streaks."""
    out = {}
    for k, m in c.mesh.items():
        for mat, v in m.arrays().items():
            s = dict(trim=4, wall=4, wallwet=4, flags=4, roof=4, wood=2, soil=3).get(mat)
            if s:
                p, t = v[..., :3], v[..., 6:8] * s
                a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
                d, e = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
                bad = a[(a > .02) & (abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) / 2 < .08 * a)].sum()
                if bad > 2:
                    out[k, mat] = round(float(bad), 1)
    return out


def shut(c):
    """Faces laid back to back on the very same corners, {(building, sheet): number}. A simplifier takes the two for one closed thing and shrinks it for nothing, and the game shows a hole there: `lean.back_up` stands them apart."""
    out = {}
    for k, m in c.mesh.items():
        for q, a in m.arrays().items():
            if q in ('vine', 'hide', 'leaf', 'cloth'):
                continue
            t = np.round(a[..., :3], 4); o = np.sort(t.reshape(len(t), 3, 3) @ (1., 1013., 1000003.), 1); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); s = np.take_along_axis(n, np.abs(n).argmax(1)[:, None], 1)[:, 0] > 0
            _, i = np.unique(o, axis=0, return_inverse=True); i = i.ravel(); two = (np.bincount(i, s) > 0) & (np.bincount(i, ~s) > 0)
            if two.any():
                out[k, q] = int(two.sum())
    return out


def through(c, rays=3000, least=5e-4):
    """Where a walker looks through the back of a face, which the game does not draw: [(share of the whole view all round, building, sheet, where, eye)], the worst first."""
    from lite import faces
    P, who = [], []
    for k, m in c.mesh.items():
        for mat, a in m.arrays().items():
            if k != 'Leaf':
                P.append(a[..., :3]); who += [(k, mat)] * len(a)
    P = np.concatenate(P); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); S = faces._scene(np.concatenate((P, c.ground))); D = faces._dirs(rays).astype('f4'); last = len(P) - 1; worst = {}; sees = 0
    twin = {}                          # a sheet drawn twice, back to back, has no back
    for i, q in enumerate(np.round(P.mean(1) * 500).astype(int).tolist()):
        twin.setdefault(tuple(q), []).append(i)
    both = np.zeros(len(P), bool)
    for v in twin.values():
        if len(v) > 1:
            both[v] = True
    soft = both | np.array([w[1] in ('vine', 'hide') for w in who]); E = c.eyes
    for part in np.array_split(np.arange(len(E)), max(1, len(E) * rays // 1500000)):
        d = np.tile(D, (len(part), 1)); h = S.run(np.repeat(E[part], rays, 0).astype('f4'), d); q = np.clip(h, 0, last); b = ((h >= 0) & (h <= last) & ((N[q] * d).sum(1) > 0) & ~soft[q]).reshape(-1, rays)
        h = h.reshape(-1, rays); part = np.array(part)
        for i in np.flatnonzero(b.mean(1) > least):
            sees += 1
            for t in set(h[i][b[i]].tolist()):
                v = (h[i] == t).mean(); k = (*who[t], *np.round(P[t].mean(0)).tolist())
                if v > worst.get(k, (0,))[0]:
                    worst[k] = (v, E[part[i]].round(1).tolist())
    return sees, sorted(((round(v[0] * 1e3, 2), *k, v[1]) for k, v in worst.items() if v[0] > least), reverse=True)


def rocks(c):
    """Rock on a street or in a wall, or with its open underside showing."""
    from shapely import MultiPoint
    out = []
    for k, p, yaw, s in c.rocks:
        m = B.ts_rocks.shapes()[k]; one = B.ts_rocks.laid([(k, p, yaw, s)]).arrays()['rock'][..., :3].reshape(-1, 3)
        foot = MultiPoint(one[:, :2]).convex_hull; into = foot.intersection(B._o).area
        low = one[one[:, 2] < one[:, 2].min() + .1 * s]; bare = max(float(z - B.land(x, y)) for x, y, z in low[::3])
        if into > .4 or bare > .1:
            out.append((k, p, round(into, 2), round(bare, 2)))
    return out


def doors(c):
    """A level landing at each threshold."""
    out = []
    for d in c.doors:
        a = d['yaw']
        w = np.array((np.sin(a), -np.cos(a)))
        leaf = d['size'][0] if d.get('double') else B.K.LEAF[0]
        mid = np.array(d['pos'][:2]) + np.array((np.cos(a), np.sin(a))) * leaf / 2
        for r in (.9, 1.4):
            k, z, who = T.RASTER.at(*(mid + w * r))
            if who == d['name'] and who in T.BUILD:
                z, k = T.BUILD[who]['floor'], 1
            if d['name'] == 'Xanmeer':
                continue
            if k not in (1, 2) or abs(z - d['sill']) > .3:
                out.append((d['name'], r, k, z, round(d['sill'], 2)))
                break
    return out


def cost(c):
    """[(name, triangles, limit, what the limit is)] for every part of the city, by the table in docs/cost.md. Climbing plants are counted apart: the table gives them no limit."""
    out = []; steps = defaultdict(float)
    for n, x0, y0, x1, y1, *_ in T.STAIRS:
        r = T.m2((x0, y0, x1, y1)); steps['Street_' + n] += (r[2] - r[0]) * (r[3] - r[1])
    for k, m in c.mesh.items():
        a = m.arrays(); green = len(a.pop('vine', ())) + (len(a.pop('wood', ())) if k == 'Beds' or k.startswith('GreenBed_') else 0)          # in a bed, wood is stems
        n = sum(map(len, a.values())); area = lambda v, top=False: (lambda w: (np.linalg.norm(w, axis=1) / 2 * ((w[:, 2] > .7 * np.linalg.norm(w, axis=1)) if top else 1)).sum())(np.cross(v[:, 1, :3] - v[:, 0, :3], v[:, 2, :3] - v[:, 0, :3]))
        whole = sum(area(v) for v in a.values()); paved = area(a['flags'], True) if 'flags' in a else 0
        if k in T.BUILD: lim, why = 15000, 'a building'
        elif k == 'Xanmeer': lim, why = 40000, 'a landmark'
        elif k == 'Crane': lim, why = 5000, 'a machine 8 m high that stands alone: the least a building is given'
        elif k in ('QuayWorks', 'Raft'): lim, why = 9 * whole, 'docks, 9 a square metre'
        elif k in LOTS: lim, why = 1500 * LOTS[k], f'{LOTS[k]} pieces of 1,500'
        elif k.startswith('Street_') or k == 'Beds': lim, why = 4 * paved + 8 * steps[k] + 2.6 * max(0, whole - paved - steps[k]), 'paving 4, steps 8, walls and kerbs 2.6'
        else: lim, why = 1500, 'a piece'
        out.append((k, n, round(lim), why, green))
    return out


def tiles(c):
    """The same for each street model as it is exported, a square of ground at a time: {tile: (triangles, limit)}. Only what is priced by the metre; single things are judged by `cost`."""
    from ts_export import tile
    n, lim = defaultdict(int), defaultdict(float); flight = [T.m2(s[1:5]) for s in T.STAIRS]
    for k, m in c.mesh.items():
        if not (k == 'QuayWorks' or k == 'Beds' or k.startswith('Street_')) or k in LOTS: continue
        for q, v in m.arrays().items():
            if q == 'vine' or (k == 'Beds' and q == 'wood'): continue
            w = np.cross(v[:, 1, :3] - v[:, 0, :3], v[:, 2, :3] - v[:, 0, :3]); a = np.linalg.norm(w, axis=1) / 2; up = w[:, 2] > 1.4 * a; M = v[..., :3].mean(1)
            for i in range(len(v)):
                step = up[i] and any(r[0] <= M[i, 0] <= r[2] and r[1] <= M[i, 1] <= r[3] for r in flight)
                t = tuple(tile(M[i])); n[t] += 1; lim[t] += a[i] * (9 if k == 'QuayWorks' else 8 if step else 4 if up[i] and q == 'flags' else 2.6)
    return {t: (n[t], round(lim[t])) for t in n}


if __name__ == '__main__':
    c = B.city()
    print('triangles', sum(m.count() for m in c.mesh.values()))
    print('winding', winding(c))
    print('smeared', smeared(c))
    print('rocks', len(c.rocks), rocks(c))
    print('doors', len(c.doors), doors(c))
    print('over the cost limits', [q[:4] for q in cost(c) if q[1] > q[2]], 'of', sum(q[1] for q in cost(c)), 'and', sum(q[4] for q in cost(c)), 'in climbing plants')
    print('street models over', {k: v for k, v in tiles(c).items() if v[0] > max(v[1], 100)})
    print('materials over 11', {k: len(m.arrays()) for k, m in c.mesh.items() if len(m.arrays()) > 11})
