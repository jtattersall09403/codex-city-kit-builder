"""python cities/show-water/build.py     The spring quarry as game files and records in draft/. NIFLY names nifly's folder. The way of doing it is cities/show-xanmeer/build.py's."""
import json
import math
import shutil
import sys

import numpy as np

import kits
import furnishing
import paint
import rootkit as rk
import scene
from place import look, outside, piece
from lite import dds, nif, shade, water, water_own
from furnish_check import C

G = 70.; D = kits.HERE/'draft'; PRE = 'ARGWat'; world = lambda p: [round(float(v)*G, 2) for v in p]
PAIR = {'hall': 'SpringHall/hall-in', 'hall-in': 'SpringQuarry/hall'}


def main():
    P = {'out': scene.outdoors(), 'SpringHall': scene.hall()}; made = {k: m for q in P.values() for k, m in q.pieces.items()}; D.mkdir(exist_ok=True); bad = check(P)
    bad += room(P['SpringHall'])
    for n, q in P.items(): d = kits.WORK/'shade'; d.mkdir(exist_ok=True); shade.place(q.pieces, q.refs, low=.42, skip=('XanGlow', 'XanLeaf', 'XanMoss', rk.LEAF, rk.MOSS), reach=2.2, store=d/f'{n}.pkl')
    shutil.rmtree(D/'Data', ignore_errors=True); (D/'cost.json').unlink(missing_ok=True); paint.main(sorted({m for q in made.values() for m in q.parts})); mine = lambda m: any(k.startswith('Roo') for k in m.parts); N, B = {}, {}
    for folder, looks, some in (('Argonia\\Xanmeer', look.LOOKS, [k for k in made if not mine(made[k])]), ('Argonia\\RootCanopy', rk.LOOKS, [k for k in made if mine(made[k])])):
        at = D/'Data/meshes'/folder.replace('\\', '/'); N.update(nif.write([dict(path=at/f'{PRE}{k}.nif', parts=made[k].merged(), boxes=made[k].boxes, hulls=made[k].hulls, big=True) for k in sorted(some)], folder, looks))
        for k in some: lo, hi = made[k].bounds(); B[PRE+k] = dict(model=f'{folder}\\{PRE}{k}.nif', sig='DOOR' if made[k].said.startswith('leaf') else 'STAT', obnd=[*(math.floor(v*G) for v in lo), *(math.ceil(v*G) for v in hi)], piece=made[k].said.split('[')[0])
        used = sorted({m for k in some for m in made[k].parts}); maps = paint.MAPS if not folder.endswith('Canopy') else rk.MAPS; dds.pack(maps, D/'Data/textures'/folder.replace('\\', '/'), used, {k: 2048 if k in look.STONE or k in ('XanTrim', 'XanSlab', *rk.SIZES) else 1024 for k in used}, 4)
    W = water_own.write([r for q in P.values() for r in q.rows], D/'Data/meshes/Argonia/Water'); B.update({k: dict(model=f'Argonia\\Water\\{k}.nif', sig=v['record'], **{x: v[x] for x in ('water', 'heading') if x in v}) for k, v in W.items()})
    dump = lambda f, v: (D/f).write_text(json.dumps(v, indent=0)+'\n'); dump('bases.json', B); o = P['out']; refs, doors = [], []
    for i, (k, at, a, sc, tag) in enumerate(o.refs): door = tag.startswith('door:'); refs.append(dict(id=f'water/{i}', key=PRE+k, mesh=PRE+k, pos=world(at), position=world(at), turn=round(-a, 5), yaw=round(-a, 5), scale=sc, type='DOOR' if door else 'STAT', slot=f'SpringQuarry/{tag[5:]}' if door else None, section='SpringQuarry'))
    (D/'refs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in refs)); leaf = PRE+piece(outside.leaf, {})[0]
    dump('interactions.json', [dict(slot=f'SpringQuarry/{d["slot"]}', building='SpringQuarry', role='entry', kind=d['kind'], partner=PAIR[d['slot']], says=d['says'], position=world(d['at']), yaw=round(-(d['yaw']+math.pi), 5), arrival=world(d['arrival']), leaf=leaf) for d in o.doors])
    dump('fires.json', []); dump('lights.json', []); dump('plants.json', [dict(p, at=world(p['at'])) for p in o.plants]); dump('counts.json', dict(anchor=[0, 0], placements=len(refs), models=len(N), rooms=1))
    # the land reaches past 5,000 units: by that the explorer knows the game's units from metres
    x = np.arange(-80, 80.1, 1.); y = np.arange(-80, 80.1, 1.); X, Y = np.meshgrid(x, y); Z = scene.land(X, Y); np.savez_compressed(D/'land.npz', x=x*G, y=y*G, height=(Z*G).astype('f4'), z=(Z*G).astype('f4'))
    water.write(D, o.rows, [0, 0]); river = dict(outline=[[-70, -37], [70, -37], [70, -15.9], [-70, -15.9]], level=0., deep=2.8, kind='marsh', type='river', how='cell', marked=True)
    dump('water.json', [dict(s, outline=[[a*G, b*G] for a, b in s['outline']], level=s['level']*G, **({'enters': [v*G for v in s['enters']]} if 'enters' in s else {}), **({'low': s['low']*G, 'high': s['high']*G} if 'low' in s else {})) for s in [river, *o.still]])
    print(len(N), 'models and', len(W), 'of moving water,', sum(v['triangles'] for v in N.values()), 'triangles;', len(refs), 'placed outside;', len(o.rows), 'rows of water outside,', len(P['SpringHall'].rows), 'inside'); [print('WRONG', b) for b in bad]; return bool(bad)


def room(q):
    Y = lambda a: round((a+math.pi) % math.tau, 4); T = q.triangles().reshape(-1, 3); I = q.info; f = D/'rooms/SpringHall'; f.mkdir(parents=True, exist_ok=True)
    doors = [dict(slot=f'SpringHall/{d["slot"]}', base=PRE+piece(outside.leaf, {})[0], kind=d['kind'], leaves=1, partner=PAIR[d['slot']], position=[*[round(v, 3) for v in d['at']], Y(d['yaw'])], arrival=[*d['arrival'], Y(d['yaw'])], clear=d['clear'], says=d['says']) for d in q.doors]
    r = dict(shell='SpringHall', slot='SpringHall', title=I['title'], turn=0, about=I['about'], gives=dict(who=I['who'], use=I['kind'], open='always', gives=I['gives']), arrival=doors[0]['arrival'], doors=doors, bounds=dict(lo=T.min(0).round(3).tolist(), hi=T.max(0).round(3).tolist()), plants=q.plants, zones=q.zones, checks={'door-1': doors[0]['arrival'][:3]}, routes={}, views={}, mostLightsAtOneSpot=4, dark='', uses=q.uses, serves=[], reserves=q.reserves, spots=[], windows=[], fires=q.fires, lights=[{k: v for k, v in l.items() if k != 'watts'} for l in q.lights], water=q.water, water_says="one level, the room's own", moving_water=q.rows, still_water=q.still, faults=[])
    r['refs'] = [dict(id=f'water/hall/{i}', mesh=PRE+k, type='DOOR' if t.startswith('door:') else 'STAT', slot=f'SpringHall/{t[5:]}' if t.startswith('door:') else None, position=[round(float(v), 4) for v in at], yaw=round(a, 5), scale=1.) for i, (k, at, a, _, t) in enumerate(q.refs)]; C.write_solids(f/'solids.json', q.solids()); np.save(f/'shell.npy', q.triangles(('XanLeaf',)).astype('f4')); F = dict(room='SpringHall', **json.loads(json.dumps(furnishing.HALL))); F['table'] = C.table()['digest']; got, _ = C.check(r, F, C.read_solids(f/'solids.json'), drawn=np.load(f/'shell.npy')); (f/'furnish.json').write_text(json.dumps(F, indent=1)+'\n'); (f/'room.json').write_text(json.dumps(r)+'\n'); return [f'SpringHall {i}: {w}' for i, w in got]


def check(P):
    """Stone in the water, and the rows themselves."""
    bad = []
    for n, q in P.items():
        bad += water.faults(q.rows, q.still, n+' '); T = q.triangles(('XanLeaf', 'XanMoss', 'XanFibre', rk.LEAF, rk.MOSS))
        for s in dict.fromkeys(r['spot'] for r in q.rows):
            if s.startswith('sap'): continue                          # sap lies between the root's strands, which stand up through it
            R = [r for r in q.rows if r['spot'] == s]; hit = water.stone_in(R, T)
            if hit: bad.append(f'{n} {s}: stone stands in the water at {len(hit)} places, as at {hit[:3]}')
    return bad


if __name__ == '__main__': sys.exit(main())
