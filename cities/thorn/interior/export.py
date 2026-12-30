"""Every interior of Thorn as the game and the furnishing read it.

    python export.py            all cells: models, textures, room records, the measured table (about a minute)
    python export.py Canal02    one cell, for a quick look (the table is not rewritten)

Written to work/Thorn/Interiors (not committed): Data/meshes/Argonia/Thorn/*.nif, Data/textures/Argonia/Thorn/*.dds and
one folder a cell with room.json, survey/placements.json and Review/, as tools.places.kit_intake reads them.
Committed: rooms/<cell>.json (the room's record), interior/budgets.json and BUDGETS.md (counts against docs/skyrim-asset-methods.md).
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')      # four workers, one thread each
import hashlib, json, math, sys, time
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]/'kits/core')]
import numpy as np
import build, furnishing, furniture, goods, own, palette, people, programme, room_solids, uses as uses_
from lite import nif, dds

ROOT = HERE.parents[2]; OUT = ROOT/'work/Thorn/Interiors'; ROOMS = HERE.parent/'rooms'; SPACE = 'Thorn'; PRE = 'ARGThoIn'
WOOD = {'joiner', 'boards', 'deck', 'beam', 'weave', 'reeds', 'thatch'}
LOOKS = {k: dict(gloss=float(v[2]), spec=float(v[3]), glow=1.2 if k in ('glass', 'lampglass') else 0., solid='wood' if k in WOOD else 'metal' if k == 'bronze' else 'stone', **(dict(tint=(1., .75, .45)) if k == 'bronze' else {})) for k, v in palette.SKINS.items()}
SIZE = {k: 256 if k == 'lampglass' else 2048 if k in ('lime', 'dressed', 'block', 'flag', 'trim', 'rubble') else 1024 for k in palette.SKINS}
TOP = dict(piece=6000, shapes=8, cell_triangles=1351043, cell_draws=3612, cell_things=1486, sheets=130, lights=44, reach=6)


def name(p): return PRE+p.replace('.', '')
def turn(a): return round(-math.atan2(math.sin(a), math.cos(a)), 5)
def left(a): return round(math.atan2(math.sin(a), math.cos(a)), 5)          # room.json turns run anticlockwise, as kits/core/furnish reads them; placements and arrivals run clockwise, as the game does
def r3(v): return [round(float(x), 3) for x in v]


def record(c):
    """room.json, as docs/rooms-for-furnishing.md words it."""
    Q = programme.house(c); B = c.rooms[0].building; o = c.origin; pos = lambda p: [*r3(p[:3]), left(p[3])]; d = c.doors[0] if c.doors else None; uses = []; seen = {}; N = {}; ids = []
    for q in c.reserves: N[q['role']] = N.get(q['role'], 0)+1; ids.append(f"{q['role'].replace(' ', '-')}-{N[q['role']]}")
    for q, qid in zip(c.reserves, ids):
        if not q.get('use') or not q.get('area') or q['use'] in ('look',): continue
        k = q['use']; seen[k] = seen.get(k, 0)+1; x, y, w, h = q['area']; uses.append(dict(use=k if seen[k] == 1 else f'{k} {seen[k]}', at=[x, y, q['position'][2]], size=[w, h], room=q['room'], role=q['role'], reserve=qid, turn=left(q['position'][3]), **({'wall': q['wall']} if q['wall'] is not None else {}), **({'note': q['note']} if q['note'] else {}), **({'who': q['who']} if q.get('who') else {})))
    checks = {}; routes = {}
    for r in c.rooms:
        P = [p-o[:2] for p in r.F.keys]
        for i, p in enumerate(P): checks[f'{programme.key(r)} {i+1}'] = [*r3(p), round(r.z-o[2], 3)]
        for i, s in enumerate(r.stairs): routes[f'{programme.key(r)} stair {i+1}'] = [[*r3(s.foot-o[:2]), round(s.z0-o[2], 3)], *[[*r3(np.mean(t[0], 0)-o[:2]), round(t[1]-o[2], 3)] for t in s.treads[::4]], [*r3(s.head-o[:2]), round(s.z1-o[2], 3)]]
    views = {k: [r3(e), r3(t), l] for k, (e, t, l) in build.eyes(c).items()}
    return dict(shell=c.id, building=Q and c.rooms[0].building, slot=d and d['slot'], arrival=d and [*d['arrival'][:3], turn(d['arrival'][3])], doors=[dict(slot=x['slot'], room=x['room'], position=[*x['at'], left(x['yaw'])], arrival=[*x['arrival'][:3], turn(x['arrival'][3])], width=x['width'], height=x['height']) for x in c.doors],
        origin=r3(o), built=dict(**{'for': Q['use'], 'by': Q['by'], 'lives': people.lives(B, Q['by']), 'holder': people.SAID.get(B, Q['holder']), 'sleeps': sum(q['role'] in ('berth', 'watch bunk')*1 and (2 if q['role'] == 'watch bunk' else 1) for q in c.reserves)}), serves=[n for n in people.serves(B) if any(n in people.serves(B, programme.key(r)) for r in c.rooms)], rooms=[dict(id=r.id, serves=people.serves(B, programme.key(r)), floor=round(r.z-o[2], 3), headroom=round(r.info.get('spring', r.h), 2), height=round(r.h, 2), outline=[r3(p-o[:2]) for p in r.ring], area=round(r.poly.area, 1), left_out=r.missed) for r in c.rooms],
        uses=uses, zones=[dict(zone=programme.key(r), lo=[*r3(r.ring.min(0)-o[:2]), round(r.z-o[2], 3)], hi=[*r3(r.ring.max(0)-o[:2]), round(r.z+r.h-o[2], 3)]) for r in c.rooms], reserves=[dict(id=ids[i], role=q['role'], position=pos(q['position']), extent=q['extent'], room=q['room'], **({'built': name(q['fitting'])} if q['fitting'] else {}), **({'lie': [dict(at=[*r3(q['position'][:2]), round(q['position'][2]+h, 3)], head=left(q['position'][3]+math.pi)) for h in (.52, 1.57)]} if q['role'] == 'watch bunk' else {}), **({'note': q['note']} if q['note'] else {}), **({'sleeper' if q['role'] in ('berth', 'watch bunk') else 'who': q['who']} if q.get('who') else {})) for i, q in enumerate(c.reserves) if q['role'] != 'own wall'],
        walls=[dict(use=ids[i], room=q['room'], position=pos([*q['position'][:3], q['position'][3]+math.pi]), extent=q['extent'], **({'piece': name(q['fitting'])} if q['fitting'] else {})) for i, q in enumerate(c.reserves) if q['role'] == 'own wall']+[dict(use=ids[i]+'-wall', room=q['room'], position=pos([*q['position'][:3], q['position'][3]+math.pi]), extent=[round(q['extent'][0]+(.16 if q['role'] in ('pegs', 'wall shelf') else 0), 3), .1, 2.]) for i, q in enumerate(c.reserves) if q.get('wall') is not None and not q['fitting'] and q['role'] not in ('own wall', 'light')]+[dict(use=f'wall-{programme.key(r)}-{i+1}', room=r.id, position=[*r3((r.ring[i]+r.ring[(i+1) % r.n])/2-o[:2]), round(r.z-o[2], 3), left(math.atan2(*(r.ring[(i+1) % r.n]-r.ring[i])[::-1])+math.pi)], extent=[round(float(np.linalg.norm(r.ring[(i+1) % r.n]-r.ring[i])), 3), .1, 2.]) for r in c.rooms for i in range(r.n) if np.linalg.norm(r.ring[(i+1) % r.n]-r.ring[i]) > .7], checks=checks, routes=routes, views=views, lights=[dict({k: v for k, v in l.items() if k != 'reach'}, colour=r3(l['colour']), kind='daylight', size=l.get('radius', .12), radius=l['reach']) for l in c.lights if l['kind'] == 'day'], fires=[dict(f, fixture=name(f['fixture'])) for f in c.fires], bounds=dict(lo=r3(np.min([p.min(0) for p in [np.c_[r.ring-o[:2], np.full(r.n, r.z-o[2])] for r in c.rooms]], 0)), hi=r3(np.max([np.c_[r.ring-o[:2], np.full(r.n, r.z+r.h-o[2])].max(0) for r in c.rooms], 0))), notes=c.notes+c.fault)


def shell(c):
    """The drawn triangles, for the furnishing check: it then meets jambs, skirtings and carving. Never committed."""
    out = []
    for q in c.refs:
        a = q['yaw']; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        out += [np.asarray(v[0]).reshape(-1, 3)@R.T*q['scale']+q['at'] for v in c.pieces[q['piece']].merged().values()]
    return np.concatenate(out).reshape(-1, 3, 3).astype('f4')


COUNTS = {}          # of each piece of Thorn's own furniture, filled by main before the rooms' workers start, so that none of them builds the furniture again


def furniture_model(n):
    """A piece of Thorn's own furniture as a game model. The rooms name it in furnish.json; its place is worked out there."""
    m = build.merge_sheets(furniture.build(n)); m.hulls = furniture.solids(n); q = dict(path=str(OUT/f'Data/meshes/Argonia/{SPACE}/{furniture.model(n)}.nif'), name=furniture.model(n), parts=m.merged(), boxes=[], hulls=m.hulls, **({'goods': False} if n in furniture.HELD else {})); Path(q['path']).parent.mkdir(parents=True, exist_ok=True)
    f = nif.pack(q, f'Argonia\\{SPACE}', LOOKS); return (furniture.model(n), ('own', f[0], f[1], sorted(m.parts))), (n, dict(triangles=int(m.count), shapes=len(m.parts), sheets=sorted(m.parts)))


def sights(c, folder):
    """What no tall thing may stand before: the windows, the ways through and the edges of the stairwells, for furnishing.py."""
    signs_ = []          # and the wall a house is remembered by: nothing is hung across it
    for q in c.reserves:
        if q['role'] != 'own wall' or not q['fitting'] or q['fitting'].split('_')[1] in ('lining', 'frame', 'board', 'backrest', 'oilpans', 'ledge', 'cradle'): continue
        lo, hi = c.pieces[q['fitting']].bounds(); x, y, z, a = q['position'][:4]; u = np.array([math.cos(a), math.sin(a)])*(hi[0]-lo[0])/2; signs_.append([round(float(v), 3) for v in (x-u[0], y-u[1], x+u[0], y+u[1], z+lo[2], z+hi[2])])
    (folder/'windows.json').write_text(json.dumps([[*[round(float(v), 3) for p in (r.spot(i, h.s-h.w/2-.14, 0.), r.spot(i, h.s+h.w/2+.14, 0.)) for v in p-c.origin[:2]], round(float(r.z+h.h0-.12-c.origin[2]), 3), round(float(r.z+h.h0+h.t+.20-c.origin[2]), 3)] for r in c.rooms for i in range(r.n) for h in r.holes[i] if h.kind in ('window', 'shop')]+signs_))          # so nothing is hung across one
    at = lambda p: [round(float(v), 3) for v in np.asarray(p)[:2]-c.origin[:2]]; S = []
    for r in c.rooms:
        z = round(float(r.z-c.origin[2]), 3)
        S += [['way', *at(r.spot(i, h.s-h.w/2-.32, 0.)), *at(r.spot(i, h.s+h.w/2+.32, 0.)), round(z+float(h.h0), 3)] for i in range(r.n) for h in r.holes[i] if h.kind in ('link', 'door')]
        S += [['well', *at(a), *at(b), z] for a, b in r.info.get('guards', [])]
    (folder/'ways.json').write_text(json.dumps(S))


CURED = ('Niche_timber', 'Niche_tile', 'Altar_')          # their shelves are cured like any other; what the check still finds is a face shut in the head, or a round step nobody lays a thing on
def carried(p, g, m):
    """A fitting's solids for nif.pack, its shelves solid board by board."""
    hulls = getattr(m, 'hulls', [])
    if not p.startswith(CURED): return dict(boxes=m.boxes, hulls=hulls)
    from lite import shelved
    b, h = shelved.shelved(np.concatenate([np.asarray(P, float).reshape(-1, 3, 3) for P, *_ in g.values()]), m.boxes, hulls); return dict(boxes=b, hulls=h, goods=False)


def job(k):
    c = build.make(build.layout.cells()[k]); models = []; prints = {}; used = {q['piece'] for q in c.refs}
    for p in sorted(used):
        m = c.pieces[p]; g = m.merged(); sig = hashlib.sha1(b''.join(np.round(g[a][0], 3).tobytes()+np.round(g[a][2], 2).tobytes() for a in sorted(g))).hexdigest()[:12]; prints[p] = sig; models.append(dict(path=str(OUT/f'Data/meshes/Argonia/{SPACE}/{name(p)}.nif'), name=name(p), parts=g, **carried(p, g, m)))
    rec = uses_.put(record(c), k); folder = OUT/k; (folder/'survey').mkdir(parents=True, exist_ok=True); (folder/'Review').mkdir(exist_ok=True)
    for q in models: Path(q['path']).parent.mkdir(parents=True, exist_ok=True)
    F = {q['name']: nif.pack(q, f'Argonia\\{SPACE}', LOOKS) for q in models}
    P = [dict(mesh=name(q['piece']), type=q['kind'], slot=q.get('slot'), position=[round(v*70, 3) for v in q['at']], yaw=turn(q['yaw']), scale=q['scale'], section=k) for q in c.refs]
    (folder/'room.json').write_text(json.dumps(rec, indent=1)); (folder/'room.plan.json').write_text(json.dumps(rec)); (folder/'survey/placements.json').write_text(json.dumps(P, indent=1))
    (ROOMS/'solids').mkdir(parents=True, exist_ok=True); room_solids.write(ROOMS/f'solids/{k}.json', c); (folder/'solids.json').write_text((ROOMS/f'solids/{k}.json').read_text()); (ROOMS/f'{k}.json').write_text(json.dumps(rec, separators=(',', ':'))+'\n')
    np.save(folder/'shell.npy', shell(c))
    n = {p: F[name(p)][1] for p in used}; S = {s for p in used for s in c.pieces[p].parts}; R = [q['piece'] for q in c.refs]
    link = folder/'Data'
    if not link.is_symlink(): link.symlink_to('../Data')          # the intake looks for models inside each room's folder
    sights(c, folder)
    furnishing.job((k, False)); goods.job((k, False))
    C = COUNTS; held = [r['piece'] for r in json.loads((ROOMS/f'furnish/{k}.json').read_text())['things'] if 'piece' in r]; mine = [C[p] for p in held if p in C]; loose = len(json.loads((ROOMS/f'loose/{k}.json').read_text())['loose'])
    row = dict(cell=k, rooms=len(c.rooms), area=round(sum(r.poly.area for r in c.rooms)), triangles=sum(n[p]['triangles'] for p in R), draws=sum(n[p]['shapes'] for p in R), things=len(R), models=len(used), sheets=len(S), lights=len(c.lights), reach=int(build.crowd(c)), solids=sum(n[p]['solids'] for p in R), doors=len(c.doors), heaviest=max((n[p]['triangles'], p) for p in used), left_out=sum(len(r.missed) for r in c.rooms), furniture=dict(made=len(mine), held=len(held)-len(mine), loose=loose, triangles=sum(c['triangles'] for c in mine), draws=sum(c['shapes'] for c in mine)))
    for a, b in (('triangles', 'triangles'), ('draws', 'draws')): row[a] += row['furniture'][b]
    row['things'] += len(held)+loose; row['sheets'] = len(S | {s for c in mine for s in c['sheets']})
    return k, row, P, {name(p): (prints[p], F[name(p)][0], n[p], sorted(c.pieces[p].parts)) for p in used}


def main(want):
    t = time.time(); palette.build(); ks = want or list(build.layout.cells()); rows = {}; bank = {}; clash = []; placed = {}
    for k in ks:          # a fresh checkout: the committed record is the room as it was furnished, so no room is fitted afresh
        f = OUT/k/'room.fit.json'
        if not f.exists() and (ROOMS/f'{k}.json').exists() and (ROOMS/f'furnish/{k}.json').exists(): f.parent.mkdir(parents=True, exist_ok=True); f.write_text((ROOMS/f'{k}.json').read_text())
    with Pool(4) as p:          # the furniture once a run: the rooms' workers start after it and find its counts made
        for model, count in p.map(furniture_model, furniture.MADE, chunksize=1): bank.update([model]); COUNTS.update([count])
    with Pool(4, maxtasksperchild=5) as p:
        for k, row, P, F in p.imap_unordered(job, ks):
            rows[k] = row; placed[k] = P
            for n, (sig, blob, cnt, mats) in F.items():
                if n in bank and bank[n][0] != sig: clash.append((n, k))
                bank.setdefault(n, (sig, blob, cnt, mats))
    if clash: raise SystemExit(f'one name for two models: {clash[:8]}')
    print(len(bank), 'models packed', round(time.time()-t, 1), 's'); nif.send([b[1] for b in bank.values()])
    T = dds.sheets(SIZE, palette.MAPS, OUT/f'Data/textures/Argonia/{SPACE}', palette.CUTOUT, {'glass', 'lampglass'}); print('files written', round(time.time()-t, 1), 's')
    bad = []
    for n, (_, _, c, _) in bank.items():
        if c['triangles'] > TOP['piece'] or c['shapes'] > TOP['shapes']: bad.append(f"{n}: {c['triangles']} triangles, {c['shapes']} shapes")
    for k, r in rows.items():
        for a, b in (('triangles', 'cell_triangles'), ('draws', 'cell_draws'), ('things', 'cell_things'), ('sheets', 'sheets'), ('lights', 'lights'), ('reach', 'reach')):
            if r[a] > TOP[b]: bad.append(f'{k}: {a} {r[a]} over {TOP[b]}')
        if not r['doors']: bad.append(f'{k}: no door')
    # Some rooms only: their rows are put in place of the old ones in every shared file, and every other row stays as it is.
    D = HERE.parent/'draft/rooms'; D.mkdir(parents=True, exist_ok=True); pieces = {n: dict(triangles=b[2]['triangles'], shapes=b[2]['shapes'], solids=b[2]['solids'], sheets=b[3]) for n, b in bank.items()}
    if want:
        old = json.loads((HERE/'budgets.json').read_text()); rows = {**old['cells'], **rows}; lines = [json.loads(l) for l in (D/'placements.jsonl').read_text().splitlines()]
        for q in lines:
            if q['section'] not in placed or q['section'] not in ks: placed.setdefault(q['section'], []).append(q)
        live = {q['mesh'] for v in placed.values() for q in v} | {n for n in old['pieces'] if n.startswith('Furniture')}; pieces = {n: p for n, p in {**old['pieces'], **pieces}.items() if n in live or n in bank}
    for f in (OUT/f'Data/meshes/Argonia/{SPACE}').glob('*.nif'):          # a model no room uses any more
        if f.stem not in pieces: f.unlink()
    (D/'placements.jsonl').write_text(''.join(json.dumps(q, separators=(',', ':'))+'\n' for k in sorted(placed) for q in placed[k]))
    E = [dict(outside=d['slot'], room=k, at=d['position'][:3], turn=turn(d['position'][3]), arrival=d['arrival']) for k in sorted(placed) for d in json.loads((ROOMS/f'{k}.json').read_text())['doors']]; (D/'doors.json').write_text('[\n'+',\n'.join(json.dumps(e) for e in E)+'\n]\n')
    rows = dict(sorted(rows.items())); tot = dict(cells=len(rows), rooms=sum(r['rooms'] for r in rows.values()), models=len(pieces), textures=len(T), texture_mb=round(sum(T.values())/1e6, 1), placements=sum(r['things'] for r in rows.values()), doors=sum(r['doors'] for r in rows.values()), solids=sum(b['solids'] for b in pieces.values()), over=bad)
    (HERE/'budgets.json').write_text(json.dumps(dict(totals=tot, cells=rows, pieces=dict(sorted(pieces.items()))), indent=0)+'\n')
    L = ['# Thorn interiors: measured cost', '', 'Written by `export.py` from the files it made. Skyrim\'s middle interior, furniture included: 266,763 triangles, 916 draws, 418 things, 13 lights. Nine in ten are under 1,351,043, 3,612, 1,486 and 44. Triangles, draws and things here count Thorn\'s own furniture; of pieces the game or a mod holds, only the number of things.', '', ' '.join(f'{a} {b}.' for a, b in ((tot['cells'], 'interiors'), (tot['rooms'], 'rooms'), (tot['models'], 'models'), (tot['placements'], 'placements'), (tot['doors'], 'door pairs'), (tot['textures'], f"textures, {tot['texture_mb']} MB"))), '', f'Over budget: {"; ".join(bad) if bad else "nothing"}.', '', '| Interior | Rooms | Floor m² | Triangles | Draws | Things | Models | Sheets | Lights | Most lights on one spot | Collision solids | Heaviest piece |', '| --- |'+' --- |'*11]
    L += [f"| {k} | {r['rooms']} | {r['area']} | {r['triangles']:,} | {r['draws']} | {r['things']} | {r['models']} | {r['sheets']} | {r['lights']} | {r['reach']} | {r['solids']} | {r['heaviest'][0]:,} |" for k, r in rows.items()]
    (HERE/'BUDGETS.md').write_text('\n'.join(L)+'\n'); print(json.dumps({k: v for k, v in tot.items() if k != 'over'}))
    print('OVER' if bad else 'inside every budget', *bad[:20], sep='\n  '); print(round(time.time()-t, 1), 's'); return bad


if __name__ == '__main__': sys.exit(bool(main(sys.argv[1:])))
