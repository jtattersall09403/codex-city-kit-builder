"""python cities/show-red-clay/build.py [check]     Everything the export holds: models, placings, doors, fires, waters, far models, sheets. NIFLY names nifly's folder.

record.py and outdoors.py have written the spaces first."""
import hashlib
import importlib
import json
import math
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

from base import DEG, HERE, np
import clay
import houses
import insides
import takes
import stock
from lite import cliff, cost, dds, nif
from lite.mesh import TILE, Mesh

U = 70
D = HERE/'draft'
SCENES = 'hill', 'wallow', 'lakewall', 'border_foot'
SKIP = {'RcDark'}


def outside(n):
    sc = importlib.import_module(n).make(); return n, sc.at, sc.pieces, sc.refs, sc.fires, sc.doors, sc.waters, sc.lights, sc.plants, heights(sc)


def heights(sc):
    """The scene's own ground as a plain table, so that one process can lay all four."""
    X = np.arange(-70, 70.1, .5); x, y = np.meshgrid(X, X, indexing='ij'); return Table(X, sc.ground(x, y).astype('f4'))


class Table:
    def __init__(self, X, Z): self.X, self.Z = X, Z
    def __call__(self, x, y):
        from scipy.ndimage import map_coordinates as mc
        f = lambda v: np.clip((v-self.X[0])/(self.X[1]-self.X[0]), 0, len(self.X)-1); return mc(self.Z, [f(x), f(y)], order=1)


def inside(n):
    s = insides.ALL[n](); s, P = insides.lifted(s, s.finish(s.tris)); return n, P


def far(m):
    """The same shape at about a tenth: what is seen from another cell."""
    out = Mesh()
    for k, (P, UV, C, N) in m.merged().items():
        if k in ('RcGoods', 'RcMetal', 'RcGlass', 'RcDark', 'RcCloth') and len(P) < 900: continue
        V, T = cliff.simplify(P.reshape(-1, 3), np.arange(3*len(P)).reshape(-1, 3), max(24, len(P)//(16 if k in ('RcReed', 'RcWood') else 9))); n = cliff.normals(V, T)[0]; q = V[T]; f = n.mean(1); out.tris(k, q, clay._sides(q, f, TILE.get(k, 1.)), 1., n)
    return out


TEX = {**stock.LOOKS, 'RcDye': 0}


def land():
    """One ground under the four scenes, a metre and a half to a step, finer where water is cut in it."""
    step = .75; X = np.arange(-60, 262, step); x, y = np.meshgrid(X, X, indexing='ij'); z = np.zeros_like(x); w = np.full_like(x, 1e-6); Z = np.zeros_like(x)
    for n in SCENES: at = GROUND[n][0]; g = GROUND[n][1]; d = np.hypot(x-at[0], y-at[1]); k = np.clip((62-d)/20, 0, 1)**2; Z += k*g(x-at[0], y-at[1]); w += k
    z = Z/np.maximum(w, .25); np.savez_compressed(D/'land.npz', height=(z*U).T.astype('f4'), z=(z*U).T.astype('f4'), weight=np.clip(w*4, 0, 1).T.astype('f4'), x=(X*U).astype('f4'), y=(X*U).astype('f4'))


GROUND = {}


def main():
    with ProcessPoolExecutor(4) as ex: O, I = ex.map(outside, SCENES), ex.map(inside, insides.ALL); O, I = list(O), list(I)
    P, R, F, X, W, G = {}, [], [], [], [], []; sha = lambda *q: hashlib.sha1(repr(q).encode()).hexdigest()[:16]; w = lambda at, p: [round(float(a+b)*U, 1) for a, b in zip((*at, 0.), p)]
    for k, a in (('Leaf', ('plank',)), ('LeafLow', ('plank', 1.3, 2.05)), ('LeafMat', ('mat',))): P[k] = houses.leaf(*a)
    P.update({k: takes.made(k) for k in takes.ITEMS}); room_door = {}
    for n, Q in I:
        P.update({k: m for k, m in Q.items()}); rec = json.loads((D/'rooms'/n/'room.json').read_text())
        for d in rec['doors']: room_door[d['slot']] = (n, d)
    for n, at, Q, refs, fires, doors, waters, lights, plants, ground in O:
        GROUND[n] = at, ground; G += [{**q, 'at': w(at, q['at']), 'scene': n, 'setting': q['kind'] in ('tree', 'slim')} for q in plants]
        new = {}          # two scenes may call two things by one name: the second takes its scene's initial
        for k, m in Q.items():
            same = k in P and P[k].count == m.count and np.allclose(P[k].bounds(), m.bounds(), atol=.01); new[k] = k if k not in P or same else k+n[0].upper(); P.setdefault(new[k], m)
        refs = [(new.get(k, k), *r) for k, *r in refs]; fires = [{**f, 'fixture': new.get(f['fixture'], f['fixture'])} for f in fires]
        for k, p, a, s in refs: R.append(dict(id=f'red-clay/{sha(n, k, np.round(p, 2).tolist())}', key='ARGRc'+k, section=n, pos=w(at, p), turn=round(-a, 5), scale=round(s, 3), **({'item': takes.item(k)} if k in takes.ITEMS else {})))
        for i, f in enumerate(fires): F.append({**f, 'id': f'red-clay/{n}/{f["id"]}-{i}', 'at': w(at, f['at']), **({'light_at': w(at, f['light_at'])} if 'light_at' in f else {}), 'fixture': ('ARGRc'+f['fixture']) if f['fixture'] in P else f['fixture']})
        for ring, z, *c in waters: W.append(dict(scene=n, kind=c[0][0] if c else 'marsh', colour=c[0][1] if c else None, level=round(z*U, 1), outline=[w(at, (*p, 0))[:2] for p in ring]))
        for d in doors:
            out = {'potter-door-0': 'red-clay/potter/out', 'shop-door-0': 'red-clay/shop/out', 'climber-door-0': 'red-clay/kiln/out', 'herbhut-door-0': 'red-clay/herbs/out'}.get(d['id'], d['id']); back = out.replace('/out', '/in'); room, r = room_door[back]; o = np.array(d['out'])-d['at']; a = math.atan2(o[1], o[0]); mid = np.array(d['at'])+[0, 0, 1.15]
            X.append(dict(id=out, slot=out, building=n, kind='entry', key='ARGRc'+d['key'], pos=w(at, d['at']), turn=round(-d['yaw'], 4), middle=w(at, mid), arrival=w(at, d['out']), facing=round(-(a-math.pi/2), 4), partner=back, what=f'into {room}'))
            p = r['position']; X.append(dict(id=back, slot=back, building=room, kind='entry', room=f'rooms/{room}', key=r['base'], pos=[round(v*U, 1) for v in p[:3]], turn=round(-p[3], 4), middle=[round(v*U, 1) for v in (*p[:2], p[2]+1.15)], arrival=[round(v*U, 1) for v in r['arrival'][:3]], facing=round(-r['arrival'][3], 4), partner=out, what=f'out of {room}'))
    print(len(P), 'models', len(R), 'placed', len(X), 'doors', {k: m.count for k, m in P.items() if m.count > 6000})
    room_keys = {k for _, Q in I for k in Q}; kind = lambda k, m: {'kind': 'hall' if k in ('Kiln', 'BuriedStreet', 'Burrow') else 'room'} if k in room_keys else {'big': True} if m.count > 6000 or len(m.parts) > 9 else {'kind': 'ware'} if k.startswith('Jar') or k in takes.ITEMS else {}
    models = [dict(path=D/f'Data/meshes/Argonia/RedClay/ARGRc{k}.nif', parts={q: v for q, v in m.merged().items()}, boxes=m.boxes, hulls=m.hulls, goods=False, **kind(k, m)) for k, m in P.items()]; looks = {**stock.LOOKS, 'dye': dict(sheet='RedClay\\RcDye', gloss=300, spec=.6)}
    n = nif.write(models, 'Argonia', looks); print(len(n), 'written', sum(v['triangles'] for v in n.values()), 'triangles')
    big = {k: far(m) for k, m in P.items() if k not in room_keys and np.ptp(m.bounds(), axis=0).max() > 7.}; f = nif.write([dict(path=D/f'Data/LOD/meshes/Argonia/RedClay/ARGRc{k}_lod_0.nif', name=f'ARGRc{k}_lod_0', far=True, parts=m.merged()) for k, m in big.items()], 'Argonia', looks); (D/'lod').mkdir(exist_ok=True)
    (D/'lod/lod.json').write_text(json.dumps([dict(model=rf'Argonia\\RedClay\\ARGRc{k}.nif'.replace('\\\\', '\\'), lod=rf'Argonia\\RedClay\\ARGRc{k}_lod_0.nif'.replace('\\\\', '\\'), triangles=m.count) for k, m in big.items()], indent=1)+'\n'); print(len(f), 'far models', sum(m.count for m in big.values()))
    B = {}
    for k, m in P.items(): lo, hi = m.bounds(); B['ARGRc'+k] = dict(model=f'Argonia\\RedClay\\ARGRc{k}.nif', sig='DOOR' if k.startswith('Leaf') else 'FLOR' if k.startswith(('Bunch', 'Hung')) else 'MISC' if k in takes.ITEMS else 'STAT', obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
    J = lambda name, v: (D/name).write_text(json.dumps(v, indent=1)+'\n')
    J('bases.json', B); (D/'refs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in R)); J('interactions.json', X); J('fires.json', F); J('water.json', W); J('counts.json', dict(anchor=[0, 0], placed=len(R), models=len(B), doors=len(X), rooms=len(I), textures=len(TEX))); J('lights.json', []); J('plants.json', G); J('reservations.json', [])
    land()
    t = D/'Data/textures/Argonia/RedClay'; want = [k for k in {**stock.LOOKS, 'RcDye': 0} if (D/f'maps/{k}_d.png').exists() and (not (t/f'{k}.dds').exists() or (t/f'{k}.dds').stat().st_mtime < (D/f'maps/{k}_d.png').stat().st_mtime)]
    if want: print(dds.pack(D/'maps', t, want, {}, 3))


if __name__ == '__main__': main()
