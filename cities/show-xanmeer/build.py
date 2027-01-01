"""python cities/show-xanmeer/build.py [records] [room ...]     Every scene as game files and records in draft/. `records`: rooms and furnishing only, no model written: seconds. Room names: those alone.

NIFLY names nifly's folder. Scenes lie OFFSET metres apart on one ground; one metre is 70 units.
"""
import hashlib
import json
import math
import multiprocessing as mp
import sys

import numpy as np

import furnishing as furnish
import scenes
from place import HERE, MADE, ROOT, look, outside, piece
from lite import dds, fire, nif
from furnish_check import C

G = 70.; D = HERE/'draft'; PRE = 'ARGXan'
OFFSET = {n: (i*220., 0.) for i, n in enumerate(scenes.OUT)}
world = lambda p, o: [round((p[0]+o[0])*G, 2), round((p[1]+o[1])*G, 2), round(p[2]*G, 2)]
rid = lambda *a: 'xanmeer/'+hashlib.sha1('/'.join(map(str, a)).encode()).hexdigest()[:16]


def far(m):
    """A far cut: the same masses with a seventh of the triangles, its sheets laid flat."""
    import fast_simplification as fs
    from lite.mesh import Mesh
    f = Mesh(); 
    for k, (P, UV, C, N) in m.merged().items():
        if k in ('XanMetal', 'XanGlow', 'XanFibre', 'XanWood') and len(P) < 200: continue
        V, i = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True); T = i.reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; V, T = fs.simplify(V.astype('f4'), T.astype('i4'), target_count=max(8, len(T)//8), agg=6) if len(T) > 12 else (V, T); q = V[T].astype(float); n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); a = np.abs(n).argmax(1); uv = np.where((a == 2)[:, None, None], q[..., :2], np.where((a == 0)[:, None, None], q[..., 1:], q[..., [0, 2]]))/4
        f.tris(k, q, uv, np.ones(3)*C.mean((0, 1)))
    return f


def record(P, name, o=None):
    """room.json of a room, or of an open space where o is its scene's place in the world."""
    I = P.info; Y = lambda a: round((a+math.pi) % math.tau, 4); T = P.triangles(); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    doors = [dict(slot=f'{P.name}/{q["slot"]}', base=PRE+piece(outside.leaf, {})[0], kind=q['kind'], leaves=1, partner=scenes.PAIR.get(q['slot']), position=[*[round(v, 3) for v in q['at']], Y(q['yaw'])], hinge='its left side, seen from inside', arrival=[*q['arrival'], Y(q['yaw'])], clear=q['clear'], says=q['says']) for q in P.doors]
    checks = {u['use']: u['at'] for u in P.uses}; checks.update({f'door-{i+1}': d['arrival'][:3] for i, d in enumerate(doors)})
    r = dict(shell=name, slot=name, title=I['title'], turn=0, about=I['about'], turns='counter-clockwise seen from above, radians; a turned thing looks along its own +y', built={'for': I['title'], 'by': I['by'], 'holder': I['holder'], 'sleeps': I.get('sleeps', 0)}, gives=dict(who=I['who'], use=I['kind'], open=I.get('open', 'always'), gives=I['gives']), lives=I.get('lives', []), people=I.get('people', []),
             arrival=doors[0]['arrival'] if doors else I['arrival'], doors=doors, bounds=dict(lo=np.round(lo, 3).tolist(), hi=np.round(hi, 3).tolist()), zones=P.zones, checks=checks, routes=I.get('routes', {}), views={k: [list(map(float, e)), list(map(float, t)), l] for k, (e, t, l) in P.views.items()} if o is None else {}, uses=P.uses, serves=[], reserves=P.reserves, spots=P.spots, walls=I.get('walls', []), windows=I.get('windows', []), plants=P.plants if o is None else [], fires=P.fires,
             lights=[{k: v for k, v in q.items() if k not in ('watts', 'size')} for q in P.lights], dark=I.get('dark', ''), mostLightsAtOneSpot=4, faults=[])
    if P.water is not None and o is None: r.update(water=P.water, water_says='one level water, the game\'s own')
    if o is not None: r['world'] = [round(v*G, 2) for v in (*o, 0.)]
    if o is None:
        r['refs'] = [dict(id=rid(name, i, k), mesh=PRE+k, type='DOOR' if tag.startswith('door:') else 'STAT', slot=f'{P.name}/{tag[5:]}' if tag.startswith('door:') else None, position=[round(float(v), 4) for v in at], yaw=round(a, 5), scale=1.0, section=f'show-xanmeer/{name}', **(dict(item=tag[5:]) if tag.startswith('item:') else {})) for i, (k, at, a, _, tag) in enumerate(P.refs)]
        r['refs_say'] = 'metres from the room\'s own zero, turned counter-clockwise'; c = [MADE[k].count for k, *_ in P.refs]; r['cost'] = dict(triangles=sum(c), draws=sum(len(MADE[k].parts) for k, *_ in P.refs), placed=len(c), models=len(P.pieces), lights=len(P.lights)+len(P.fires))
    return r


def lay(P, name, folder, o=None):
    """Writes the record, the solids and the furnishing, and checks them. Returns the faults."""
    folder.mkdir(parents=True, exist_ok=True); r = record(P, name, o); F = furnish.ROOMS.get(name); C.write_solids(folder/'solids.json', P.solids()); all_ = P.refs; P.refs = [q for q in all_ if not q[0].startswith('LampHook')]; np.save(folder/'shell.npy', P.triangles(('XanLeaf',)).astype('f4')); P.refs = all_; bad = []
    if F:
        f = dict(room=name, **json.loads(json.dumps(F))); f['table'] = C.table()['digest']; f['fixed'] = {PRE+k: 'it stands wedged in its cut in the stone, two men long' for k, *_ in P.refs if k.startswith('Saw')}; f['fixed'].update({PRE+k: 'the tools of the room hang in order, each tied to its own peg; what is for sale lies on the boards' for k, *_ in P.refs if k.startswith('HungTools')}); f['fixed'].update({PRE+k: ('a roof slab sliding across the well' if name=='WellStair' else 'a tilting stone tread hinged into the sides of the sluice channel') for k, *_ in P.refs if k.startswith('Plate')}); got, room = C.check(r, f, C.read_solids(folder/'solids.json'), drawn=np.load(folder/'shell.npy')); bad = [f'{i}: {w}' for i, w in got]; (folder/'furnish.json').write_text(json.dumps(f, indent=1)+'\n'); r['faults'] = bad; P.furnished = room
    r['ref_frame'] = 'metres-ccw'
    (folder/'room.json').write_text(json.dumps(r, separators=(',', ':')).replace('},{', '},\n{')+'\n'); return bad


def written(rows, kind):
    """nif.write for the models that have changed since the last build; the files of the others stand, and what no scene uses any more goes. Returns the counts of all."""
    f = ROOT/f'work/xanmeer/written-{kind}.json'; old = json.loads(f.read_text()) if f.exists() else {}; base = hashlib.sha1((ROOT/'kits/core/lite/nif.py').read_bytes()+(ROOT/'kits/core/lite/nif.cpp').read_bytes()+(ROOT/'kits/core/lite/shelved.py').read_bytes()+repr(look.LOOKS).encode()).hexdigest()
    def print_(q):
        h = hashlib.sha1((base+repr([(k, np.asarray(v).tolist()) for k in ('boxes', 'hulls') for v in (q.get(k) or ())])).encode())
        for m, a in sorted(q['parts'].items()): h.update(m.encode()); [h.update(np.ascontiguousarray(v, 'f4').tobytes()) for v in a]
        return h.hexdigest()
    cost = D/'cost.json'; C = json.loads(cost.read_text()) if cost.exists() else {}; want = {q['path'].stem: (q, print_(q)) for q in rows}; todo = [q for k, (q, h) in want.items() if not q['path'].exists() or old.get(k, {}).get('print') != h or kind == 'near' and k not in C]; N = nif.write(todo, look.FOLDER, look.LOOKS) if todo else {}
    for p in rows[0]['path'].parent.glob('*.nif'): p.stem in want or p.unlink()
    if kind == 'near' and cost.exists(): C = json.loads(cost.read_text()); cost.write_text(json.dumps({k: v for k, v in C.items() if k in want}, indent=0)+'\n')
    new = {k: dict(print=h, counts=N.get(k) or old[k]['counts']) for k, (_, h) in want.items()}; f.write_text(json.dumps(new)); print(f'{kind}: {len(todo)} of {len(rows)} models written'); return {k: v['counts'] for k, v in new.items()}


def _one(name):
    """A room or an open space laid and checked, by a worker of its own."""
    return name, lay(scenes.get(name)[0], name, D/'rooms'/name) if name in scenes.ROOM else lay(scenes.space(name), name, D/'outdoors'/name, OFFSET[scenes.SPACES[name][0]])


def main(argv):
    only = [a for a in argv if a != 'records']; n = 0; want = [k for k in (*scenes.ROOM, *scenes.SPACES) if not only or k in only]
    for s in {scenes.SPACES[k][0] for k in want if k in scenes.SPACES}: scenes.get(s)      # made here once, so that the workers below share them
    with mp.get_context('fork').Pool(4) as q:
        for name, bad in q.imap(_one, want, 1): n += len(bad); print(f'{name}: {len(bad)} faults', flush=True); [print('  ', b[:230]) for b in bad]
    if 'records' in argv or only: return n
    from see import shaded
    P = {s: scenes.get(s)[0] for s in [*scenes.OUT, *scenes.ROOM]}; [shaded(q) for q in P.values()]; used = {k for q in P.values() for k in q.pieces}; mesh = D/'Data/meshes/Argonia/Xanmeer'
    from alternates import stock
    spares = stock()
    used.update(spares.values())
    (D/"alternates.json").write_text(json.dumps({name: PRE+k for name,k in spares.items()},indent=1)+"\n")
    big = lambda k: MADE[k].said.startswith(('house', 'head', 'vault', 'idol', 'flight', 'crane', 'loggia', 'breach', 'serpent', 'roots')); rows = [dict(path=mesh/f'{PRE}{k}.nif', parts=MADE[k].merged(), boxes=MADE[k].boxes, hulls=MADE[k].hulls, **(dict(big=True) if big(k) else {})) for k in sorted(used)]; N = written(rows, 'near'); B, L = {}, []
    for k in sorted(used): lo, hi = MADE[k].bounds(); B[PRE+k] = dict(model=f'{look.FOLDER}\\{PRE}{k}.nif', sig='DOOR' if MADE[k].said.startswith(('leaf', 'slab_door')) else 'STAT', obnd=[*(math.floor(v*G) for v in lo), *(math.ceil(v*G) for v in hi)], piece=MADE[k].said.split('[')[0])
    out = {k for s in scenes.OUT for k in P[s].pieces if np.ptp(MADE[k].bounds(), 0).max() > 7.31}; F = {k: far(MADE[k]) for k in sorted(out)}; written([dict(path=D/'Data/LOD/meshes/Argonia/Xanmeer'/f'{PRE}{k}_lod_0.nif', name=f'{PRE}{k}_lod_0', far=True, parts=m.merged()) for k, m in F.items()], 'far')
    (D/'lod').mkdir(exist_ok=True); (D/'lod/lod.json').write_text(json.dumps([dict(model=B[PRE+k]['model'], lod=f'{look.FOLDER}\\{PRE}{k}_lod_0.nif', triangles=m.count) for k, m in F.items()], indent=1)+'\n'); (D/'bases.json').write_text(json.dumps(B, indent=1)+'\n')
    refs, doors, fires, lights, plants, spaces = [], [], [], [], [], []
    for s in scenes.OUT:
        q, o = P[s], OFFSET[s]
        for i, (k, at, a, sc, tag) in enumerate(q.refs): refs.append(dict(id=rid(s, i, k), key=PRE+k, pos=world(at, o), turn=round(-a, 5), mesh=PRE+k, type='DOOR' if tag.startswith('door:') else 'STAT', slot=f'{q.name}/{tag[5:]}' if tag.startswith('door:') else None, position=world(at, o), yaw=round(-a, 5), scale=sc, section=q.name))
        doors += [dict(slot=f'{q.name}/{d["slot"]}', building=q.name, role='entry', kind=d['kind'], partner=scenes.PAIR.get(d['slot']), says=d['says'], position=world(d['at'], o), yaw=round(-(d['yaw']+math.pi), 5), arrival=world(d['arrival'], o), leaf=PRE+piece(outside.leaf, {})[0]) for d in q.doors]
        fires += [dict(f, at=world(f['at'], o)) for f in q.fires]; lights += [{k: v for k, v in dict(l, at=world(l['at'], o)).items() if k not in ('watts', 'size')} for l in q.lights]; plants += [dict(p, at=world(p['at'], o), tall=p['tall']) for p in q.plants]
        for d in getattr(q, 'open', []): spaces.append({k: ([world((*v[:2], 0), o)[:2] for v in V] if k == 'outline' else [dict(w, at=world(w['at'], o)) for w in V] if k == 'ways_in' else [dict(w, line=[world(v, o) for v in w['line']]) for w in V] if k == 'ways' else [dict(eye=world(v['eye'], o), target=world(v['target'], o)) for v in V] if k == 'views' else V*G if k == 'ground' else V) for k, V in d.items()})
    n_ = 1.5; x = np.arange(-54, 220*(len(scenes.OUT)-1)+66.1, n_); y = np.arange(-54, 60.1, n_); X, Y = np.meshgrid(x, y); Z = np.full(X.shape, -4.); own = np.clip(np.rint(X/220.), 0, len(scenes.OUT)-1).astype(int)
    for i, s in enumerate(scenes.OUT): g = own == i; Z[g] = P[s].land(X[g]-OFFSET[s][0], Y[g]-OFFSET[s][1])
    np.savez_compressed(D/'land.npz', x=x*G, y=y*G, height=(Z*G).astype('f4'), z=(Z*G).astype('f4'), weight=np.ones(Z.shape, 'f4'))
    from lite import water
    water.write(D, [dict(r, at=[r['at'][0]+OFFSET[s][0], r['at'][1]+OFFSET[s][1], r['at'][2]]) for s in scenes.OUT for r in P[s].moving], (0, 0, 0))
    dump = lambda f, v: (D/f).write_text(json.dumps(v, indent=1)+'\n'); (D/'refs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in refs)); dump('interactions.json', doors); dump('fires.json', fires); dump('lights.json', lights); dump('plants.json', plants); dump('counts.json', dict(anchor=[0, 0], placements=len(refs), models=len(N), doors=len(doors), rooms=len(scenes.ROOM))); dump('spaces.json', dict(spaces=spaces))
    still = []                                                  # channels, basins and chutes: each a sheet at its own height, for whoever draws or lays the water
    for s in scenes.OUT:
        for q in P[s].waters:
            if q['kind'] not in ('channel', 'pool') or q['wide'] > 20: continue
            (x0, y0, z0), (x1, y1, _) = q['top'], q['foot']; w = q['wide']/2-(.035 if q['kind'] == 'channel' else .03); y0, y1 = (max(y0, y1), min(y0, y1)) if q['kind'] != 'pool' else (y0+w, y0-w); ox, oy = OFFSET[s]
            still.append(dict(outline=[[round((a+ox)*70, 2), round((b+oy)*70, 2)] for a, b in ((x0-w, y1), (x0+w, y1), (x0+w, y0), (x0-w, y0))], level=round((z0-(.03 if q['kind'] == 'chute' else 0))*70, 2), deep=q['deep'], kind='pool', type='still', what=q['why']))
    dump('water.json', still)
    maps = ROOT/'work/xanmeer/maps'; worn = sorted({m for k in used for m in MADE[k].parts}); print(dds.pack(maps, D/'Data/textures/Argonia/Xanmeer', worn, {k: 2048 if k in look.STONE or k in look.CARVED or k in ('XanTrim', 'XanPaint', 'XanSlab') else 1024 for k in worn}, 4) and len(worn), 'sheets;', len(N), 'models,', sum(v['triangles'] for v in N.values()), 'triangles;', len(refs), 'placed outside'); return n


if __name__ == '__main__': sys.exit(main(sys.argv[1:]) and 0)
