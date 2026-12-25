"""The rooms' hand-over: models and sheets to work/Thornmoth/Data beside the outside's, records to ../draft/rooms/<shell>/. Run `python make.py export`.

A room keeps its own metres (floor 0, turned as it lies in the fort); room.json's refs are ours, furnish.json's rows are the furniture, ours and held."""
import hashlib, json, math, shutil, time
from collections import Counter
import numpy as np
import make, rooms as R, joinery, roomshell
import records as O
from kit import WORK, SITE, NOTSHEETS
import skins
from lite import cost, dds, faces, nif
from lite.mesh import Mesh
P = O.PRE+'Room'; MOST, SHEETS = 6000, 9; r3 = make.r3
rid = lambda *a: 'thornmoth-room-'+hashlib.sha256('|'.join(map(str, a)).encode()).hexdigest()[:14]


def eyes(L):
    """Where a head can be: over every spot of the floors, standing and stooping."""
    g = np.random.default_rng(5); E = []
    for q in L.record['zones']:
        lo, hi = q['lo'], q['hi']
        for x in np.arange(lo[0]+.3, hi[0]-.2, .75):
            for y in np.arange(lo[1]+.3, hi[1]-.2, .75): E += [(x+g.uniform(-.1, .1), y+g.uniform(-.1, .1), lo[2]+h) for h in (.7, 1.65)]
    for v in L.record['routes'].values(): E += [(*p[:2], p[2]+1.6) for p in v]
    return E


def main(models=True):
    t0 = time.time(); joinery.table(); made = json.loads((O.ROOT/'kits/core/furnish/made/fort-thornmoth.json').read_text())['pieces']; key = {w: O.PRE+r['form'].split(':')[1] for w, r in made.items()}; D = SITE/'draft/rooms'; D.mkdir(exist_ok=True)
    pieces, bases, table, sums, inter = {}, {}, {}, {}, []; leaf, gate = make.R.leaf(), R.gateleaf(); gate.solid((R.GATE[0]/2, 0, R.GATE[1]/2), (R.GATE[0], .06, R.GATE[1])); leaf.solid((0, -.02, 1.08), (1.2, .08, 2.16)); [joinery.oursheet_(m) for m in (leaf, gate)]
    pieces[P+'Leaf'], pieces[P+'CellGate'] = leaf, gate
    for id in make.ALL:
        L = make.Laid(id); bad = L.check(); C = L.C; yaw = C.turn; refs = []; own = {}
        for k, m in C.pieces.items(): own[f'{P}{id[4:]}{k}'] = m; refs.append((f'{P}{id[4:]}{k}', (0, 0, 0), yaw, 1., 'shell'))
        host = max(own, key=lambda k: own[k].count)
        for c, z, m in C.solids:                                      # what a body meets goes with the room's largest piece; a ramp is a block of its own shape
            if abs(m[2, 0]) < 1e-6: own[host].solid(tuple(c), tuple(z), math.atan2(m[1, 0], m[0, 0]))
            else: own[host].hulls.append([(np.asarray(c)+m@(np.array(s)*z/2)).tolist() for s in ((a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1))])
        for slot, at, y in C.leaves: refs.append((P+'Leaf', tuple(L.t(at)), y+yaw, 1., slot))
        for i, (at, y) in enumerate(getattr(C, 'gates', ())): refs.append((P+'CellGate', tuple(L.t(at)), y+yaw, 1., f'{id}.gate-{i}'))
        pieces.update(own); room = []
        for i, th in L.room.things.items():
            w = th.row.get('piece')
            if w in key:
                k = key[w]
                if k not in pieces: pieces[k] = make.furniture(w)
                room.append((k, tuple(map(float, th.pose[:3])), float(th.pose[3]), 1., i))
        here = {r[0]: pieces[r[0]] for r in refs+room}; T = faces.world(here, refs+room, O.NO)[0]; E = faces.outside(T, eyes(L)); a = faces.repair(here, refs+room, E, O.NO); b = faces.mend(here, refs+room, E, O.NO); pieces.update(here); print(id, len(E), 'eyes; faces', a, b, flush=True)
        rows = []
        for k, at, y, _, what in sorted(refs+room, key=lambda r: (r[4] or '', r[0], r[1])):
            door = k in (P+'Leaf', P+'CellGate'); rows.append(dict(id=rid(id, what, k), mesh=k, type='DOOR' if door else 'STAT', slot=what if door else None, position=r3(at), yaw=make.wrap(y), scale=1., section=id, **({'thing': what} if (k, at, y, 1., what) in room else {})))
            if door: d = next((d for d in L.record['doors'] if d['slot'] == what), None); inter.append(dict(slot=what, id=rows[-1]['id'], room=id, kind='entry' if d else 'swing', key=k, position=r3(at), yaw=make.wrap(y), **({'arrival': d['arrival'], 'out': 'draft/interactions.json, the same slot'} if d else {'stands': 'shut', 'why': 'a cell or the cage: opened with the gaoler\'s key'})))
        n = Counter(r['mesh'] for r in rows); tri = sum(pieces[k].count*v for k, v in n.items()); draws = sum(len(pieces[k].merged())*v for k, v in n.items()); sheets = sorted({skins.GLASS.get(s, s) for k in n for s in pieces[k].merged()})
        L.record.update(turns='counter-clockwise seen from above, radians, metres; a turned thing looks along its own +y as furnish.json says', refs=rows, faults=bad, show={i: [dict(thing=q[0], at=[*q[1:3]], turn=q[3], shelf=(*q, 0)[4]) for q in s] for i, s in L.show.items()}, cost=dict(triangles=tri, draws=draws, placed=len(rows), models=len(n), sheets=sheets, solids=len(L.solids), lamps=len(L.record['fires'])))
        d = D/id; d.mkdir(exist_ok=True); (d/'room.json').write_text(json.dumps(L.record, indent=1)+'\n'); [shutil.copy(make.OUT/id/f, d/f) for f in ('furnish.json', 'solids.json')]; sums[id] = L.record['cost']; print(id, L.record['cost'], flush=True)
    import yard                                                       # what stands in the yards of our own joinery is a model of ours too
    for w in sorted({h[1] for h in yard.HELD} & set(key)):
        if key[w] not in pieces: pieces[key[w]] = make.furniture(w)
    for k, m in sorted(pieces.items()):
        lo, hi = m.bounds(); bases[k] = dict(edid=k, sig='DOOR' if k in (P+'Leaf', P+'CellGate') else 'STAT', model=f'{O.FOLDER}\\{k}.nif', obnd=[*(math.floor(v*O.U) for v in lo), *(math.ceil(v*O.U) for v in hi)])
        if m.count > MOST or len(m.merged()) > SHEETS: print('OVER', k, m.count, len(m.merged()))
    (D/'bases.json').write_text(json.dumps(bases, indent=1)+'\n'); (D/'interactions.json').write_text(json.dumps(inter, indent=1)+'\n'); S = sorted({skins.GLASS.get(s, s) for m in pieces.values() for s in m.merged()}); kept = json.loads((SITE/'draft/counts.json').read_text()).get('sheets', [])
    if models:
        M = O.DATA/'meshes/Argonia/Thornmoth/rooms'; X = O.DATA/'textures/Argonia/Thornmoth'; [p.mkdir(parents=True, exist_ok=True) for p in (M, X)]
        for r in bases.values(): r['model'] = f"{O.FOLDER}\\rooms\\{r['edid']}.nif"
        (D/'bases.json').write_text(json.dumps(bases, indent=1)+'\n'); keep = (WORK/'cost.json').read_text() if (WORK/'cost.json').exists() else None
        nif.write([dict(path=M/f'{k}.nif', name=k, parts={a: b for a, b in m.merged().items() if a not in NOTSHEETS}, boxes=m.boxes, hulls=m.hulls) for k, m in sorted(pieces.items())], O.FOLDER, O.LOOKS); [f.unlink() for f in M.glob('*.nif') if f.stem not in bases]
        new = [s for s in S if not (X/f'{s}.dds').exists()]; dds.pack(WORK/'maps', X, new) if new else None
    n = dict(rooms=len(sums), models=len(bases), triangles=sum(m.count for m in pieces.values()), doors=len(inter), sheets=S, sheets_not_outside=[s for s in S if s not in kept], by_room=sums); (D/'counts.json').write_text(json.dumps(n, indent=1)+'\n'); print({k: v for k, v in n.items() if k != 'by_room'}, round(time.time()-t0, 1), 's')
