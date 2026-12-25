"""Closed is closed: where a walker looking down at the streets sees through them. python holes.py [--kept]

From head height over every open space, rays go down and outward. A hole is a ray that ends on the back of a thing, on bare
land inside the paved city, or on nothing, within 14 m of the eye."""
import sys
import numpy as np, shapely as sh
from collections import defaultdict
from shapely.geometry import shape
import plan, scene, skins
from lite import faces


def find(p, rays=900, seed=5):
    d = scene.district(); U = sh.union_all([shape(v['footprint']) for v in (*d['spaces'].values(), *d['plots'].values()) if 'footprint' in v]).buffer(1.2, join_style=2).buffer(-1.6)
    T, who = faces.world(p.pieces, p.refs, skins.CUTOUT); L = np.asarray(scene.landmesh().merged()['land'][0]); n = len(T); T = np.concatenate([T, L]); S = faces._scene(T); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    key = np.sort((np.round(T, 3)*[1, 7, 49]).sum(2), 1); _, inv, twin = np.unique(np.round(key, 2), axis=0, return_inverse=True, return_counts=True); twin = twin[inv.ravel()] > 1          # drawn from both sides already
    E = np.array([e for e in scene.eyes(seed)]); E = E[np.array([e[2]-float(plan.street_level(*e[:2])) < 2 for e in E])]; H = sh.union_all([sh.Polygon(l['poly']) for b in plan.buildings().values() for l in b['lots']]); E = E[~sh.contains_xy(H, *E[:, :2].T)]; E = faces.clear(S, T, E);          # nobody stands inside a closed house
    g = np.random.default_rng(seed); out = defaultdict(list)
    for e in E:
        a = g.uniform(0, 2*np.pi, rays); q = np.radians(g.uniform(6, 80, rays)); D = np.stack([np.cos(a)*np.cos(q), np.sin(a)*np.cos(q), -np.sin(q)], 1).astype('f4'); O = np.repeat(e[None], rays, 0).astype('f4'); h = S.run(O, D); t = np.where(h >= 0, S.run(O.copy(), D.copy(), query='DISTANCE'), 1e9)
        P = e+D*np.minimum(t, 14)[:, None]; near = t < 14; back = near & (h < n) & (h >= 0) & ~twin[np.maximum(h, 0)] & ((N[np.maximum(h, 0)]*D).sum(1) > 1e-9); bare = near & (h >= n) & sh.contains_xy(U, *P[:, :2].T)
        for why, k in (('back', back), ('land', bare)):
            for i in np.nonzero(k)[0]: out[tuple(np.floor(P[i, :2]/2).astype(int))].append((why, (p.refs[who[h[i]][0]][0], who[h[i]][1]) if why == 'back' else 'land', P[i], e))
    return len(E), len(E)*rays, out


def where(q): return min(scene.district()['spaces'].items(), key=lambda kv: shape(kv[1]['footprint']).distance(sh.Point(*q[:2])))[0]


if __name__ == '__main__':
    p = scene.one_sided(scene.kept() if '--kept' in sys.argv else scene.assemble(shaded=False)); n, k, H = find(p); print(n, 'eyes', k, 'rays', sum(map(len, H.values())), 'through', len(H), 'patches of 2 m')
    for c, r in sorted(H.items(), key=lambda kv: -len(kv[1]))[:70]:
        m = np.median([x[2] for x in r], 0); print(f'{len(r):5d}', where(m), m.round(1).tolist(), 'from', r[0][3].round(1).tolist(), sorted({str(x[1]) for x in r})[:3])
