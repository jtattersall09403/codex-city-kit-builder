"""Tsonac's climbers: a few walls in full leaf, each for a reason, never a tuft on every one (docs/plant-kit.md).

lay(city, asked) runs once the city stands. Every edge that asked for growth is judged on what is really there: a trough on the
roof behind it, clear wall below it, how far it can fall, and above all who sees it: each is chosen for the places in the streets that
have least green in view so far. They are laid with lite/climber.py in their wall's own model, and a wall that rises from a bed is climbed from its foot. The far city wears one bent sheet for each."""
from collections import Counter
from math import hypot
import numpy as np
from lite import climber
from lite.mesh import Mesh as Piece, Face
from sleeper_maps import LEAF, VINE

LOOK = climber.Look(cells=VINE, leaf='vine', stem='wood', stem_col=(.80, .72, .58), flower=.30)
MOST, CLIMBS, APART = 92, 14, 4.8
SKIP = ('vine', 'soil', 'water')
LAID = []            # what the near city chose, for the far one: (model's name, face, s0, s1, top, foot)


def lay(city, asked, eyes, bare=()):
    if city.lod:
        return far(city)
    LAID.clear()
    A = [(k, a) for n, m in city.mesh.items() if n != 'Leaf' for k, a in m.arrays().items() if k not in SKIP]
    T = np.concatenate([a[..., :3] for _, a in A]); dark = np.concatenate([np.full(len(a), k in ('dark', 'glow')) for k, a in A]); lo, hi = T.min(1), T.max(1)
    pots = [np.array(q['pos']) for q in city.reserve if q['kind'] == 'planter']
    name = {id(m): n for n, m in city.mesh.items()}

    def read(p, out, wide, high):
        q = np.array(p); near = ((hi[:, :2] > q[:2] - wide / 2 - 1.6) & (lo[:, :2] < q[:2] + wide / 2 + 1.6)).all(1)
        try:
            return climber.wall(T[near], q, out, wide, high, dark[near])
        except ValueError:
            return None

    import embreex.rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    scene = rtcs.EmbreeScene(); TriangleMesh(scene, T.astype('f4')); eyes = np.asarray(eyes, float); seen = np.zeros(len(eyes))

    def sight(p, out, drop):
        """How large it stands in the view from each place in the streets: 0 where it is hidden or edge on."""
        t = p + out * .5 - (0, 0, drop * .4); v = eyes - t; d = np.linalg.norm(v, axis=1); front = v @ out / d
        ok = (d < 30) & (front > .12); g = np.zeros(len(eyes))
        if ok.any():
            hit = np.asarray(scene.run(np.repeat(t[None], ok.sum(), 0).astype('f4'), (v[ok] / d[ok, None]).astype('f4'), dists=d[ok].astype('f4'), query='DISTANCE')); g[ok] = np.where(hit > d[ok] - .3, np.sqrt(front[ok]) * np.clip(9 / d[ok], .2, 1.2), 0)
        return g

    def cast(o, v, most):
        o = np.asarray(o, 'f4'); d = np.asarray(scene.run(o, np.broadcast_to(np.asarray(v, 'f4'), o.shape).copy(), query='DISTANCE')); return np.where(d < most, d, np.nan)

    def ledge(p, out, wide, drop):
        """The outermost stone at a wall's head, which is what growth lies on and falls from: (its face, holes a shoot stops over, how far each part can fall)."""
        a = np.array((-out[1], out[0], 0)); S = np.arange(-wide / 2 + .1, wide / 2, .2); z = -np.arange(-.1, drop + 1.3, .12)
        D = 1.6 - cast((p + out * 1.6 + a * S[:, None, None] + np.array((0, 0, 1.)) * z[None, :, None]).reshape(-1, 3), -out, 4.).reshape(len(S), len(z)); head = np.nanmax(np.where(z > -1.15, D, np.nan), 1)
        if np.isnan(head).mean() > .3:
            return None
        d = float(np.nanmedian(head)); top = p[2] + .9 - cast(p + out * (d - .10) + a * S[:, None] + (0, 0, .9), (0, 0, -1.), 2.3)
        if np.isnan(top).mean() > .5:
            return None
        top = float(np.nanmedian(top)); q = p + out * d; at = lambda s, h: np.array((*(q + a * s)[:2], h)); f = Face(at(-wide / 2, top - drop - .5), at(wide / 2, top - drop - .5), at(-wide / 2, top), at(wide / 2, top)); holes, room = [], []
        for s, row in zip(S, D):
            h = p[2] + z; far = np.nan_to_num(row, nan=-9.); below = h < top - .3
            stop = below & ((far > d + .16) | ((far < d - 1.) & (h < top - 1.45)))            # something stands out, or it would hang in the middle of an open bay
            r = float(top - h[stop].max()) if stop.any() else drop + .3; room.append(r)
            if stop.any():
                holes.append((s + wide / 2 - .1, 0, s + wide / 2 + .1, float(h[stop].max() - f.bl[2])))
        return f, holes, np.array(room)

    free = lambda p, more=0: not any(hypot(p[0] - x, p[1] - y) < r + more for x, y, r in bare)
    can = []
    for m, E, x, z, w, L in asked:
        wide = min(max(3.0, w * 1.45), 4.4, E.len - .3); drop = float(np.clip(L * 1.12, 1.5, 3.6))
        if wide < 1.6:
            continue
        x = min(max(x, wide / 2 + .1), E.len - wide / 2 - .1); p = E.at(x, 0, z); out = E.A @ (0, -1., 0)
        root = any(np.linalg.norm((q - p)[:2]) < 2.2 and -1.4 < q[2] - z < .8 for q in pots); g = sight(p, out, drop)
        if free(p) and g.max() > .25:
            can.append((g * (1.35 if root else 1.) * (drop * wide / 9) ** .4, m, p, out, wide, drop))
    got, on = [], Counter()
    while can and len(got) < MOST:
        worth = [float((q[0] / (1 + 1.6 * seen)).sum()) for q in can]; i = int(np.argmax(worth)); g, m, p, out, wide, drop = can.pop(i)
        if worth[i] < .15:
            break
        if name[id(m)] != 'Xanmeer' and m.count() > 12600 or on[id(m)] >= (5 if name[id(m)] == 'Xanmeer' else 4) or any(np.linalg.norm((p - q) * (1, 1, 1.4)) < APART for q in got):       # a building's triangles are for its stone first
            continue
        r = ledge(p, out, wide, drop)
        if r is None or np.minimum(r[2], drop).mean() < .9:
            continue
        f, holes, room = r; over = 0.; d = min(drop, room.max() + .2)
        got.append(p); on[id(m)] += 1; seen += g; s = Piece()
        climber.spill(s, f, .12, f.L - .12, LOOK, drop=d, holes=holes, over=over, seed=len(got))
        m.take(s); LAID.append((name[id(m)], f, .12, f.L - .12, f.H + .12, f.H - d * .72, over))
    n = 0
    for b in (q for q in city.reserve if q['kind'] == 'planting'):          # and up the walls that stand in a bed
        x0, y0, x1, y1 = b['bounds']; z = b['pos'][2]
        for px, py, ox, oy, run in ((x0, (y0 + y1) / 2, 1, 0, y1 - y0), (x1, (y0 + y1) / 2, -1, 0, y1 - y0), ((x0 + x1) / 2, y0, 0, 1, x1 - x0), ((x0 + x1) / 2, y1, 0, -1, x1 - x0)):
            wide = min(run - .3, 3.4)
            if n >= CLIMBS or wide < 1.7 or not free((px, py)):
                continue
            r = read((px + ox * .3, py + oy * .3, z), (ox, oy, 0), wide, 4.4)
            if r is None or sum((c - a) * (d - e) for a, e, c, d in r[1]) > .22 * wide * 4.4:
                continue
            f, holes, _ = r
            if sight(f.at(f.L / 2, 2.2), f.out, 0.).sum() < 1.5:          # nobody would see it
                continue
            high = min(4.2, 3.0 + (n % 3) * .55); g = Piece(); n += 1
            climber.climb(g, f, f.L * (.36, .62, .5)[n % 3], LOOK, high=high, wide=wide * .9, holes=holes, seed=200 + n)
            g.parts['wood'] = [tuple(v[(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1) > 0] for v in (P, UV, C, N)) for P, UV, C, N in g.parts.get('wood', ())]       # a sliver turned over in a sharp bend
            city.mesh['Beds'].take(g); LAID.append(('Beds', f, .1, f.L - .1, high * .92, .5, 0.))
    city.green = dict(spills=len(got), climbs=n)


def far(city):
    u0, v0, u1, v1 = VINE['curtain']
    for n, f, a, b, top, foot, over in LAID:
        mid = (a + b) / 2; m = city.mesh[n]
        for s, t, ua, ub in ((a, mid, u0, (u0 + u1) / 2), (mid, b, (u0 + u1) / 2, u1)):         # bent along its middle
            d = lambda q: over + (.26 if q == mid else .08)
            m.poly('vine', [f.at(s, foot, d(s)), f.at(t, foot, d(t)), f.at(t, top, d(t)), f.at(s, top, d(s))], [(ua, v1 - .02), (ub, v1 - .02), (ub, v0 + .01), (ua, v0 + .01)], f.out * .8 + (0, 0, .6))
