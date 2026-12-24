"""Tsonac as Skyrim SE files and draft records, in the form skyrim-argonia's kit intake reads.

    python cities/tsonac/exterior/ts_export.py [OUT]      OUT defaults to work/Tsonac/ProjectDraft

Writes Data/ (models, textures), LOD/, bases.json, refs/, interactions.json, reservations.json, fires.json, LAND.npz,
registration.json, integration.json, counts.json; and copies every record (no model, no texture) to cities/tsonac/draft/.
Needs nifly built (NIFLY names its folder). About a minute and a half.
"""
import hashlib, json, math, shutil, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from shapely import Polygon, box, unary_union
from shapely.geometry.polygon import orient
import ts_build as B
import ts_plan as T
import ts_ground
import ts_spaces
import ts_points
from ts_walk import walk
from lean import Mesh, shade, warm, axes
from ts_street import lights, fires
import ts_dress, ts_yard, ts_plants
from ts_scene import place_doors
ROOT = B.HERE.parents[2]
sys.path.insert(0, str(ROOT / 'kits/core'))
from lite import nif, dds, strip
from scipy.spatial import ConvexHull

ANCHOR = np.array((127017., 145408., 0.))       # place `tsonac` in skyrim-argonia's records; the sea stands at 0
CELL, UNIT, NS = 4096, 70., 'tsonac'
FOLDER = 'Argonia\\Tsonac'
GROUND = ('Street_', 'Beds', 'Planters', 'Frames', 'QuayWorks')
LOOKS = dict(rock=dict(gloss=34, spec=.5), wall=dict(gloss=38, spec=.55), wallwet=dict(gloss=60, spec=.8), trim=dict(gloss=38, spec=.55), carve=dict(gloss=38, spec=.5), months=dict(gloss=38, spec=.5), flags=dict(gloss=78, spec=1.),
             roof=dict(gloss=64, spec=.8), wood=dict(gloss=30, spec=.4, solid='wood'), metal=dict(gloss=70, spec=.9, solid='metal'), vine=dict(gloss=20, spec=.3, cutout=True), small=dict(gloss=20, spec=.3, solid='cloth', glow=1.1), hide=dict(gloss=18, spec=.2, cutout=True, solid='cloth'),
             soil=dict(gloss=18, spec=.2, solid='dirt'))

SMALL = strip.Strip('small', 2048, dict(cloth=(1024, .5), glow=(256, 1.), lantern=(128, 1., 1.18)))       # lattice, lantern panes and awning cloth are one draw


def tile(p):
    """A quarter of a cell, on the world's own cell lines."""
    return tuple(np.floor((np.asarray(p[:2]) * UNIT + ANCHOR[:2]) / (CELL / 4)).astype(int))


def merge_flat(slabs):
    """Floor triangles as few convex plates (outline, height)."""
    by = defaultdict(list)
    for s in slabs:
        for t in np.asarray(s).reshape(-1, 3, 3):
            if np.ptp(t[:, 2]) > .01:
                by[None].append(t)
            else:
                by[round(float(t[0, 2]), 2)].append(Polygon(t[:, :2]))
    out = [(t, None) for t in by.pop(None, [])]
    for z, ps in by.items():
        ps = [p for p in ps if p.area > .02]
        while ps:
            p = ps.pop(0)
            grown = True
            while grown:
                grown = False
                for i, q in enumerate(ps):
                    u = p.union(q)
                    if u.geom_type == 'Polygon' and u.convex_hull.area - u.area < .004 * u.area + 1e-4:
                        p = u.convex_hull; ps.pop(i); grown = True
                        break
            out.append((np.array(p.simplify(.01).exterior.coords)[:-1], z))
    return out


def solids(boxes, plates, o):
    """Boxes that only turn about the upright stay boxes; the rest are hulls. Floors are plates 0.4 m thick."""
    bs, hs = [], []
    for c, s, A in boxes:
        if min(s) < .02:
            continue
        if abs(A[2, 2]) > .9999:
            bs.append([*(np.asarray(c) - o), *s, math.atan2(A[1, 0], A[0, 0])])
        else:
            v = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * s
            hs.append(v @ np.asarray(A).T + c - o)
    for p, z in plates:
        if z is None:
            hs.append(np.concatenate((p, p - (0, 0, .4))) - o)
        else:
            hs.append(np.concatenate((np.column_stack((p, np.full(len(p), z))), np.column_stack((p, np.full(len(p), z - .4))))) - o)
    return bs, hs


def pieces(c):
    """{key: (origin, parts, boxes, plates)} in city metres: one a building; streets by tile; the pyramid in quarters."""
    stood = {r['what']: np.array(r['pos'], float) - ANCHOR for f in sorted((B.HERE.parent / 'draft/refs').glob('*.jsonl')) for r in map(json.loads, f.read_text().splitlines())}
    acc = {}

    def put(key, arrays=None, boxes=(), plates=()):
        q = acc.setdefault(key, [defaultdict(list), [], []])
        for m, a in (arrays or {}).items():
            q[0][m].append(a)
        q[1] += boxes; q[2] += plates
    for name, m in c.mesh.items():
        if name.startswith('Leaf'):
            continue
        ground = name.startswith(GROUND)
        if ground or name == 'Xanmeer':
            f = (lambda p: 'Ground_%d_%d' % tuple(np.array(tile(p)) - tile((0, 0)) + 6)) if ground else (lambda p: 'Xanmeer' + 'SN'[int(p[1] > T.PYR['y'])] + 'WE'[int(p[0] > -34)])
            for mat, a in m.arrays().items():
                k = np.array([f(p) for p in a[..., :3].mean(1)])
                for u in np.unique(k):
                    put(str(u), {mat: a[k == u]})
            for b in m.boxes:
                put(f(b[0]), boxes=[b])
            if ground:          # cut floors on the tile lines too
                for p, z in merge_flat(m.slabs):
                    if z is None:
                        put(f(p.mean(0)), plates=[(p, z)]); continue
                    g = Polygon(p)
                    x0, y0, x1, y1 = g.bounds
                    for i in range(tile((x0, y0))[0], tile((x1, y1))[0] + 1):
                        for j in range(tile((x0, y0))[1], tile((x1, y1))[1] + 1):
                            t = CELL / 4 / UNIT
                            w = g.intersection(box(i * t - ANCHOR[0] / UNIT, j * t - ANCHOR[1] / UNIT, (i + 1) * t - ANCHOR[0] / UNIT, (j + 1) * t - ANCHOR[1] / UNIT))
                            if w.geom_type == 'Polygon' and w.area > .02:
                                q = np.array(w.exterior.coords)[:-1]
                                put(f((*w.centroid.coords[0], z)), plates=[(q, z)])
            else:
                for p, z in merge_flat(m.slabs):
                    put(f((*np.mean(p[:, :2], 0), 0)), plates=[(p, z)])
        else:
            put(name, m.arrays(), m.boxes, merge_flat(m.slabs))
    out = {}
    for k, (a, b, p) in acc.items():
        a = {m: np.concatenate(v) for m, v in a.items()}
        if not a:       # collision whose picture fell in another tile
            out[k] = (None, {}, b, p); continue
        q = np.concatenate([v[..., :3].reshape(-1, 3) for v in a.values()])
        o = np.array((*((q.min(0) + q.max(0)) / 2)[:2], q[:, 2].min()))
        if k in T.BUILD:
            r = T.m2(T.BUILD[k]['rect']); o = np.array(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, T.BUILD[k]['floor']))
        o = np.round(o * UNIT); was = stood.get(k)
        out[k] = ((was if was is not None and abs(was - o).max() <= 500 else o) / UNIT, a, b, p)      # a model keeps the origin it was taken in with, or every small change would move its reference
    return out


def merged(a, o):
    return {m: (v[..., :3] - o, np.dstack((v[..., 6], 1 - v[..., 7])), v[..., 8:11].clip(0, 1), v[..., 3:6]) for m, v in SMALL.put(a).items()}


def bounds(parts):
    p = np.concatenate([v[0].reshape(-1, 3) for v in parts.values()]) * UNIT
    return [*np.floor(p.min(0)).astype(int).tolist(), *np.ceil(p.max(0)).astype(int).tolist()]


def ident(*k):
    return NS + '/' + hashlib.sha256('/'.join(map(str, k)).encode()).hexdigest()[:16]


SECTION = {**{k: v['district'] for k, v in T.BUILD.items()}, 'Xanmeer': 'council', 'HistRing': 'council', 'SisterRing': 'dream', 'MudRing': 'quay', 'Raft': 'quay', 'Crane': 'quay',
           'CarversStone': 'quay', 'GateTselan': 'hill', 'GateThorn': 'market', 'Link_MasonsLane': 'masons', 'Link_WaterStair': 'quay'}


def land_patch(out):
    """The ground on the world's own samples, row zero north, in eight-unit steps, with a blend weight."""
    lo = np.floor((ANCHOR[:2] + (-110 * UNIT, -100 * UNIT)) / 128).astype(int); hi = np.ceil((ANCHOR[:2] + (110 * UNIT, 110 * UNIT)) / 128).astype(int)
    xx, yy = np.arange(lo[0], hi[0] + 1) * 128, np.arange(hi[1], lo[1] - 1, -1) * 128
    X, Y = np.meshgrid((xx - ANCHOR[0]) / UNIT, (yy - ANCHOR[1]) / UNIT)
    z = np.array([[B.land(x, y) for x, y in zip(a, b)] for a, b in zip(X, Y)])
    n = B.natural(X, Y)
    from scipy.ndimage import distance_transform_edt
    moved = np.abs(z - n) * UNIT >= 8
    w = np.clip(1 - (distance_transform_edt(~moved) - 1) / 6, 0, 1)
    h = np.round(z * UNIT / 8) * 8
    assert max(abs(np.diff(h, axis=a)).max() for a in (0, 1)) <= 127 * 8
    np.savez_compressed(out / 'LAND.npz', z=h.astype('f4'), weight=w.astype('f4'), x=xx, y=yy)
    return dict(samples=int(moved.sum()), highest_fill=round(float((z - n).max()), 2), deepest_cut=round(float((z - n).min()), 2), size=list(h.shape))


def main(out=None):
    t0 = time.time()
    out = Path(out or ROOT / 'work/Tsonac/ProjectDraft')
    for d in ('Data/meshes', 'LOD', 'refs'):
        shutil.rmtree(out / d, ignore_errors=True)
    (out / 'refs').mkdir(parents=True)
    near, far = B.city(), B.city(1)
    X, Y = np.meshgrid(np.arange(-90, 91, 2.), np.arange(-80, 81, 2.))
    H = np.array([[B.land(x, y) for x, y in zip(a, b)] for a, b in zip(X, Y)])
    P = np.dstack((X, Y, H)); a, b, c_, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
    ground = np.concatenate((np.stack((a, b, c_), 2).reshape(-1, 3, 3), np.stack((a, c_, d), 2).reshape(-1, 3, 3)))
    lamp, light_count = lights(near.lamps)
    body = [m for k, m in near.mesh.items() if k[:4] != 'Leaf']
    shade(body + [place_doors(near)], ground)
    warm(body, [l['pos'] for l in lamp])
    for m in far.mesh.values():
        for k in list(m.tri):
            for q in m.tri[k]:
                q[..., 8:11] *= .82
    print('built and shaded', round(time.time() - t0, 1), 's', flush=True)
    models, bases, refs, table, doors = [], {}, [], {}, []
    N = pieces(near)
    stray = [b for o, a, bs, ps in N.values() if o is None for b in bs]
    for k, (o, a, bs, ps) in N.items():
        if o is None:
            continue
        key = 'ARGTso' + k.replace('_', '')
        near_boxes = bs + ([b for b in stray if min(N, key=lambda q: 1e9 if N[q][0] is None else math.dist(N[q][0][:2], b[0][:2])) == k] if stray else [])
        boxes, hulls = solids(near_boxes, ps, o)
        parts = merged(a, o)
        models.append(dict(path=out / 'Data/meshes/Argonia/Tsonac' / (key + '.nif'), name=key, parts=parts, boxes=boxes, hulls=hulls, big=k in T.BUILD or k.startswith('Xanmeer')))
        bases[key] = dict(edid=key, sig='STAT', model=f'{FOLDER}\\{key}.nif', obnd=bounds(parts))
        table[key] = dict(area=round(float(sum(np.linalg.norm(np.cross(v[0][:, 1] - v[0][:, 0], v[0][:, 2] - v[0][:, 0]), axis=1).sum() / 2 for v in parts.values())), 1), boxes=len(boxes), hulls=len(hulls))
        refs.append((k, key, o, 0., 'Tsonac/' + SECTION.get(k, 'streets')))
    # leaves: the city's own, and the pyramid's pair as models of their own size
    K = B.K
    leaf = near.mesh['Leaf']
    pair = next(d for d in near.doors if d.get('double'))
    great = Mesh('great'); great.add(leaf, scale=(pair['size'][0] / 2 / K.LEAF[0], 1.4, pair['size'][1] / K.LEAF[1]))
    for key, m in (('ARGTsoLeaf', leaf), ('ARGTsoLeafGreat', great)):
        o = np.zeros(3); parts = merged(m.arrays(), o); boxes, hulls = solids(m.boxes, (), o)
        models.append(dict(path=out / 'Data/meshes/Argonia/Tsonac' / (key + '.nif'), name=key, parts=parts, boxes=boxes, hulls=hulls))
        bases[key] = dict(edid=key, sig='DOOR', model=f'{FOLDER}\\{key}.nif', obnd=bounds(parts))
        table[key] = dict(area=0, boxes=len(boxes), hulls=0)
    count = Counter()
    for d in near.doors:
        count[d['name']] += 1
        slot = f"{d['name']}.{count[d['name']]}"
        A = axes(d['yaw'])
        leaves = [('ARGTsoLeaf', np.array(d['pos']), d['yaw'], '')] if not d.get('double') else [
            ('ARGTsoLeafGreat', np.array(d['pos']), d['yaw'], 'a'), ('ARGTsoLeafGreat', np.array(d['pos']) + A @ (d['size'][0], 0, 0), d['yaw'] + math.pi, 'b')]
        for key, p, yaw, s in leaves:
            refs.append((f'door/{slot}{s}', key, p, yaw, 'Tsonac/' + SECTION[d['name']]))
            if s != 'b':
                doors.append(dict(slot='Tsonac/' + slot, id=ident('door', slot + s), sig='DOOR', base=key, building=d['name'], role='entry', kind='pair' if s else 'entry', partner=ident('door', slot + 'b') if s else None,
                                  hinge='left seen from outside', pos=(ANCHOR + p * UNIT).round(3).tolist(), yaw=round(-yaw, 5), cell=np.floor((ANCHOR + p * UNIT)[:2] / CELL).astype(int).tolist(), project_ref_id=None, space_id=None))
    # rock: ten shapes, stood many times
    size, S = {}, B.ts_rocks.shapes()
    for i, (k, p, yaw, s) in enumerate(near.rocks):
        size[f'rock/{i}'] = s; refs.append((f'rock/{i}', 'ARGTsoRock' + k, np.array(p), yaw, 'Tsonac/ground'))
    for k in sorted({r[0] for r in near.rocks}):
        m, key = S[k], 'ARGTsoRock' + k; parts = merged(m.arrays(), np.zeros(3)); v = parts['rock'][0]
        models.append(dict(path=out / 'Data/meshes/Argonia/Tsonac' / (key + '.nif'), name=key, parts=parts, boxes=[], hulls=m.hulls)); bases[key] = dict(edid=key, sig='STAT', model=f'{FOLDER}\\{key}.nif', obnd=bounds(parts))
        table[key] = dict(area=round(float(np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1).sum() / 2), 1), boxes=0, hulls=len(m.hulls))
    # the yard furniture of draft/outdoors: one model a kind, stood where ts_dress.py worked it out
    stood = ts_dress.placed()
    for sp, r, p, yaw in stood:
        refs.append((f"yard/{sp}/{r['id']}", ts_yard.key(r['piece']), p, yaw, 'Tsonac/outdoors/' + sp))
        x = ts_yard.PIECES[r['piece']][3].get('fire')
        if x:
            q = dict(kind=x['kind'], width=x['width'], pos=(p + axes(yaw) @ np.array(x['at'])).tolist(), building=None, radius=5.)
            q['light'] = all(math.dist(q['pos'], l['pos']) > 9 for l in lamp if l['light']); lamp.append(q)
    under = np.array([[[-9, -9, 0], [9, -9, 0], [9, 9, 0]], [[-9, -9, 0], [9, 9, 0], [-9, 9, 0]]], float)
    for n in sorted({r['piece'] for _, r, *_ in stood}):
        m, key = ts_yard.build(n), ts_yard.key(n); shade([m], under); parts = merged(m.arrays(), np.zeros(3)); boxes, hulls = solids(m.boxes, (), np.zeros(3))
        models.append(dict(path=out / 'Data/meshes/Argonia/Tsonac' / (key + '.nif'), name=key, parts=parts, boxes=boxes, hulls=hulls))
        bases[key] = dict(edid=key, sig='STAT', model=f'{FOLDER}\\{key}.nif', obnd=bounds(parts))
        table[key] = dict(area=0, boxes=len(boxes), hulls=len(hulls))
    # far cuts, for whatever is over 512 units long
    lod, lodmodels = [], []
    F = pieces(far)
    for k, (o, *_r) in N.items():
        if o is None or k not in F or not F[k][1]:
            continue
        key = 'ARGTso' + k.replace('_', ''); bd = bases[key]['obnd']
        if max(bd[3] - bd[0], bd[4] - bd[1], bd[5] - bd[2]) <= 512:
            continue
        a = {m: v for m, v in F[k][1].items() if m not in ('vine', 'cloth', 'hide', 'glow', 'lantern', 'wood')} or F[k][1]
        if a:
            lodmodels.append(dict(path=out / 'LOD/meshes/Argonia/Tsonac' / f'{key}_lod_0.nif', name=key + '_lod_0', far=True, parts=merged(a, o)))
            lod.append(dict(model=bases[key]['model'], lod=f'{FOLDER}\\{key}_lod_0.nif', triangles=int(sum(map(len, a.values())))))
    for k in sorted({r[0] for r in near.rocks}):
        key = 'ARGTsoRock' + k; bd = bases[key]['obnd']; a = S[k].far.arrays()
        if max(bd[3] - bd[0], bd[4] - bd[1], bd[5] - bd[2]) > 512:
            lodmodels.append(dict(path=out / 'LOD/meshes/Argonia/Tsonac' / f'{key}_lod_0.nif', name=key + '_lod_0', far=True, parts=merged(a, np.zeros(3)))); lod.append(dict(model=bases[key]['model'], lod=f'{FOLDER}\\{key}_lod_0.nif', triangles=len(a['rock'])))
    got = nif.write(models, FOLDER, LOOKS)
    far_got = nif.write(lodmodels, FOLDER, LOOKS)
    print('models', len(models), 'lod', len(lodmodels), round(time.time() - t0, 1), 's', flush=True)
    SMALL.paint(ROOT / 'work/ts/maps')
    tex = dds.pack(ROOT / 'work/ts/maps', out / 'Data/textures/Argonia/Tsonac', sorted(LOOKS))
    print('textures', len(tex), round(sum(v[2] for v in tex.values()) / 2 ** 20, 1), 'MB', round(time.time() - t0, 1), 's', flush=True)
    for r in near.reserve:          # the Hist: a name, a spot and a height for the intake to stand the held tree on; no model
        if r['kind'] == 'hist':
            w = int(r['radius'] * UNIT); bases['ARGTsoHist'] = dict(edid='ARGTsoHist', sig='STAT', model=f'{FOLDER}\\ARGTsoHist.nif', obnd=[-w, -w, 0, w, w, int(r['height'] * UNIT)], standIn=True)
            refs.append(('Hist', 'ARGTsoHist', np.array(r['pos'], float), 0., 'Tsonac/council'))
    rows = defaultdict(list)
    for k, key, p, yaw, sec in refs:
        w = (ANCHOR + np.asarray(p) * UNIT).round(4).tolist(); cell = [math.floor(v / CELL) for v in w[:2]]; i = ident(*k.split('/'))
        rows[cell[1]].append(dict(id=i, base='ArgoniaOwn.esp:' + key, model=bases[key]['model'], cell=cell, x=w[0], y=w[1], z=w[2], pos=w, rx=0, ry=0, rz=round(-yaw, 6), rot=[0, 0, round(-yaw, 6)], scale=size.get(k, 1), section=sec, what=k))
    for cy, q in rows.items():
        (out / f'refs/cy{cy:+04d}.jsonl').write_text(''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in sorted(q, key=lambda r: (r['cell'], r['id']))))
    (out.parent / 'survey').mkdir(exist_ok=True)       # the form tools/sse_readback.py reads
    (out.parent / 'survey/placements.json').write_text(json.dumps([dict(mesh=key, type=bases[key]['sig'], slot=None, position=(np.asarray(p) * UNIT).round(3).tolist(), yaw=-yaw, scale=size.get(k, 1), section=sec) for k, key, p, yaw, sec in refs if k != 'Hist']))
    world = lambda p: (ANCHOR + np.asarray(p, float) * UNIT).round(1).tolist()
    (out / 'fires.json').write_text(json.dumps(fires(lamp, lambda i: ident('fire', i), world), indent=0))
    res = [dict(id=ident('spot', i, r['kind']), role=r['kind'], building=r.get('building'), pos=world(r['pos']), extent=r.get('size') or ([r['radius'] * 2] * 2 if 'radius' in r else None), height=r.get('height'), yaw=round(-r['yaw'], 5) if 'yaw' in r else None, bounds=[world((*r['bounds'][:2], 0))[:2], world((*r['bounds'][2:], 0))[:2]] if 'bounds' in r else None, note=r.get('note')) for i, r in enumerate(near.reserve)]
    (out / 'reservations.json').write_text(json.dumps(res, indent=0))
    grown = [{k: v for k, v in dict(q, id=ident('plant', q['what']), at=world(q['at'])).items() if k != 'what'} for q in ts_plants.rows(near)]
    (out / 'plants.json').write_text('[\n' + ',\n'.join(json.dumps(q) for q in grown) + '\n]\n')
    (out / 'interactions.json').write_text(json.dumps(doors, indent=0)); (out / 'bases.json').write_text(json.dumps(bases, indent=0))
    (out / 'LOD').mkdir(exist_ok=True); (out / 'LOD/lod.json').write_text(json.dumps(lod, indent=0))
    ground_ = land_patch(out)
    walked = walk(near)
    points, lost = ts_points.rows(near, walked, world)
    assert not lost, lost
    (out / 'points.json').write_text(json.dumps(points, indent=0))
    spaces, seen = ts_spaces.rows(near, world, {d['building']: d['slot'] for d in doors}, walked)
    (out / 'ground-intent.json').write_text(json.dumps(ts_ground.strokes(world), indent=0)); (out / 'occlusion.json').write_text(json.dumps(ts_ground.occlusion(near, world), indent=0))
    (out / 'spaces.json').write_text(json.dumps(spaces, separators=(',', ':')))
    for r in seen:
        print('  space', *r)
    (out / 'registration.json').write_text(json.dumps({'Tsonac': dict(id=NS, project=ANCHOR.tolist(), built=[0, 0], applied_m=[0, 0, 0])}, indent=1))
    # -- what it costs
    pieces_ = {k: dict(**got[k], **table[k], lod=far_got.get(k + '_lod_0', {}).get('triangles')) for k in table}
    cells = defaultdict(Counter)
    for q in rows.values():
        for r in q:
            g = got.get(r['base'].split(':')[1])
            if not g:
                continue
            cells[tuple(r['cell'])].update(refs=1, triangles=g['triangles'], draws=g['shapes'], solids=g['solids'])
    total = sum(cells.values(), Counter())
    counts = dict(models=len(models), lodModels=len(lodmodels), textures=len(tex), textureMB=round(sum(v[2] for v in tex.values()) / 2 ** 20, 1), references=len(refs) - 1, standIns=1, doors=len(doors), doorLeaves=sum(k.startswith('door/') for k, *_ in refs), reservations=len(res), points=len(points), lamps=light_count, land=ground_,
                  heaviestSquare=dict(total), lodTriangles=sum(q['triangles'] * sum(bases[r[1]]['model'] == q['model'] for r in refs) for q in lod), rocks=len(near.rocks), yard=len(stood), cells={f'{a},{b}': dict(v) for (a, b), v in sorted(cells.items())}, pieces=pieces_)
    (out / 'counts.json').write_text(json.dumps(counts, indent=1))
    (out / 'integration.json').write_text(json.dumps(dict(status='Draft records; allocate project ids, blend LAND by its weight, hang the lamps, plant the reserves.', references=len(refs), reservations=len(res), bases=len(bases), units=UNIT, water=0, grid=CELL), indent=1))
    keep = B.HERE.parent / 'draft'
    keep.mkdir(exist_ok=True); shutil.rmtree(keep / 'refs', ignore_errors=True); shutil.rmtree(keep / 'lod', ignore_errors=True)
    for f in ('bases.json', 'interactions.json', 'reservations.json', 'plants.json', 'fires.json', 'spaces.json', 'points.json', 'ground-intent.json', 'occlusion.json', 'registration.json', 'integration.json', 'counts.json', 'cost.json', 'LAND.npz'):
        shutil.copy(out / f, keep / f)
    shutil.copytree(out / 'refs', keep / 'refs'); (keep / 'lod').mkdir(); shutil.copy(out / 'LOD/lod.json', keep / 'lod/lod.json')
    print({k: v for k, v in counts.items() if k not in ('cells', 'pieces')}, round(time.time() - t0, 1), 's')


if __name__ == '__main__':
    main(*sys.argv[1:])
