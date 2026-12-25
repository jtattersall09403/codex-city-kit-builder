"""Build, shade and store the scene the renderer reads. `python ts_scene.py [--land]` (land and jungle are cached)."""
import os, sys, time, json, pickle
from pathlib import Path
import numpy as np
import ts_build as B
from lean import Mesh, shade, warm
from ts_street import lights, fires
import ts_preview as V
import ts_dress, ts_yard

OUT = B.HERE.parents[2] / 'work/ts'


def place_doors(c):
    from lean import axes
    m = Mesh('doors')
    leaf = c.mesh['Leaf']
    for d in c.doors:
        if d.get('double'):
            w, h = d['size']
            m.add(leaf, d['pos'], d['yaw'], (w / 2 / 1.2, 1.4, h / 2.32))
            m.add(leaf, np.array(d['pos']) + axes(d['yaw']) @ (w / 2, 0, 0), d['yaw'], (w / 2 / 1.2, 1.4, h / 2.32))
        else:
            m.add(leaf, d['pos'], d['yaw'])
    return m


TONE = dict(jar=(.62, .40, .28), basket=(.74, .60, .38), barrel=(.42, .30, .20), crate=(.50, .38, .26), chest=(.40, .27, .18), rug=(.66, .58, .36), firewood=(.46, .34, .22), pallet=(.70, .62, .42))
GOODS = [(.80, .30, .16), (.86, .62, .20), (.40, .50, .22), (.70, .56, .38), (.32, .50, .58), (.60, .40, .28)]


def furniture():
    """[our yard furniture, plain stand-ins for the held pieces and the goods]. The stand-ins are outlines pulled up and round lumps: they
    show where a thing is and how big, never what it will look like."""
    import random, json
    from math import cos, sin, pi
    ours, plain = Mesh('yard'), Mesh('standins')
    made = {}
    for sp, r, p, yaw in ts_dress.placed():
        n = r['piece']; made.setdefault(n, None) or made.update({n: ts_yard.build(n)})
        ours.add(made[n], p, yaw)
    T = ts_dress.pieces()['pieces']; tri, rgb = [], []
    def ring(P, z0, z1, c):
        P = np.asarray(P); Q = np.roll(P, -1, 0); m = P.mean(0)
        if np.sum(P[:, 0] * Q[:, 1] - Q[:, 0] * P[:, 1]) < 0:
            P = P[::-1]; Q = np.roll(P, -1, 0)
        for a, b in zip(P, Q):
            tri.extend((((*a, z0), (*b, z0), (*b, z1)), ((*a, z0), (*b, z1), (*a, z1)), ((*a, z1), (*b, z1), (*m, z1)))); rgb.extend([c] * 3)
    for sp, r, p, yaw in ts_dress.placed(False):
        c = next((v for k, v in TONE.items() if k in r['piece']), (.55, .45, .33)); R = np.array(((cos(yaw), -sin(yaw)), (sin(yaw), cos(yaw))))
        for l in T[r['piece']]['layers']:
            for o in l['outlines']:
                ring(np.array(o) @ R.T + p[:2], p[2] + l['z'][0], p[2] + l['z'][1], c)
    rnd = random.Random(4)
    for d in sorted(ts_dress.OUTDOORS.glob('*/')):
        rec, f = (json.loads((d / n).read_text()) for n in ('room.json', 'furnish.json')); O = (np.array(rec['world']) - ts_dress.ANCHOR) / 70
        by = {r['id']: r for r in f['things']}; res = {q['id']: q for q in rec['reserves']}
        for g in f['things']:
            if g.get('role') != 'goods':
                continue
            on = g['put'].get('on')
            if on in by and by[on].get('pose'):
                t = by[on]; x, y, z, a = t['pose'][:4]; tops = [(q['z'], q['outline']) for q in T[t['piece']]['tops']]
            elif on in res:
                q = res[on]; x, y, z, a = q['position']; w, e, h = q['extent']; w, e = w / 2 - .1, e / 2 - .08; tops = [(h, [[-w, -e], [w, -e], [w, e], [-w, e]])]
            else:
                continue
            R = np.array(((cos(a), -sin(a)), (sin(a), cos(a))))
            for h, o in tops:
                o = np.array(o); lo, hi = o.min(0) + .1, o.max(0) - .1
                if (hi <= lo).any():
                    continue
                n = max(1, int((hi[0] - lo[0]) / dict(few=.6, some=.3, full=.19)[g['amount']])); m = max(1, int((hi[1] - lo[1]) / .22)) if g['amount'] == 'full' else 1
                for i in range(n):
                    c = GOODS[int(rnd.random() * 1.6 + i * len(GOODS) / n) % len(GOODS)]
                    for j in range(m):
                        s = rnd.uniform(.075, .125); v = np.array((lo[0] + (i + .5) * (hi[0] - lo[0]) / n + rnd.uniform(-.03, .03), lo[1] + (j + .5) * (hi[1] - lo[1]) / m)) @ R.T + (x, y) + O[:2]
                        for z0, z1, k in ((0, .5, .8), (.5, 1., 1.), (1., 1.4, .6)):
                            ring([v + s * k * np.array((cos(q), sin(q))) for q in np.arange(6) * pi / 3 + i], O[2] + z + h + s * z0, O[2] + z + h + s * z1, tuple(w * rnd.uniform(.85, 1.1) for w in c))
    t = np.array(tri, float); N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    a = np.zeros((len(t), 3, 11)); a[..., :3] = t; a[..., 3:6] = N[:, None]; a[..., 6:8] = t[..., :2] * .3; a[..., 8:11] = np.array(rgb)[:, None] ** 2.2 * 1.6
    plain.tri['plain'] = [a]
    return [ours] + [plain] * (os.environ.get('MARKERS') == '1')       # marker shapes are for the builder's own eye: no picture anyone is shown carries them


def main():
    t0 = time.time()
    c = B.city()
    built = [m for k, m in c.mesh.items() if k != 'Leaf'] + [place_doors(c)] + (furniture() if ts_dress.OUTDOORS.exists() else [])
    stone = V.R.laid(c.rocks)
    cache = OUT / 'nature.pkl'
    if '--land' in sys.argv or not cache.exists():
        V.leaf_maps(OUT / 'maps')
        land = V.terrain(B.land)
        near, kinds, where = V.scene(c, B.land)
        cache.write_bytes(pickle.dumps(([land, *near], kinds, where)))
    basins = []
    nature, kinds, where = pickle.loads(cache.read_bytes())
    for q in c.reserve:          # the water asked for in a trough, as the river's is drawn
        if q['kind'] == 'water':
            (x, y, z), (w, h) = q['pos'], [v / 2 for v in q['size']]
            a = nature[0].arrays()['water'][:2].copy()
            t = q.get('yaw', 0.)
            P = [(x + u * np.cos(t) - v * np.sin(t), y + u * np.sin(t) + v * np.cos(t), z) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))]
            a[:, :, :3] = [[P[0], P[1], P[2]], [P[0], P[2], P[3]]]
            a[:, :, 3:6] = (0, 0, 1)
            basins.append(a)
    print('built', round(time.time() - t0, 1))
    shade(built, np.concatenate((nature[0].arrays()['land'][..., :3], stone.arrays()['rock'][..., :3])))
    lamp, _ = lights(c.lamps)
    warm(built, [l['pos'] for l in lamp])
    out = {}
    for group, ms in (('city', built + [stone]), ('nature', nature)):
        acc = {}
        for m in ms:
            for k, a in m.arrays().items():
                acc.setdefault(k, []).append(a)
        if group == 'nature' and basins:
            acc.setdefault('water', []).extend(basins)
        for k, v in acc.items():
            out[group + ':' + k] = np.concatenate(v).astype('f4')
    for i, k in enumerate(kinds):
        for n, a in k.arrays().items():
            out[f'tree{i}:{n}'] = a.astype('f4')
    out['trees'] = where
    np.savez(OUT / 'scene.npz', **out)
    (OUT / 'fires.json').write_text(json.dumps(fires(lamp)))
    (OUT / 'lamps.json').write_text(json.dumps([l['pos'] for l in lamp if l['light']]))          # only what will cast light in the game
    print('scene', round(time.time() - t0, 1), 's; city', sum(len(v) for k, v in out.items() if k[:4] == 'city'), 'tris')


if __name__ == '__main__':
    main()
