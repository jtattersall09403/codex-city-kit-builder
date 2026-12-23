"""Every interior of Thorn as the game and the furnishing read it.

    python export.py            all cells: models, textures, room records, the measured table (about a minute)
    python export.py Canal02    one cell, for a quick look (the table is not rewritten)

Written to work/Thorn/Interiors (not committed): Data/meshes/Argonia/Thorn/*.nif, Data/textures/Argonia/Thorn/*.dds and
one folder a cell with room.json, survey/placements.json and Review/, as tools.places.kit_intake reads them.
Committed: rooms/<cell>.json (the room's record), interior/budgets.json and BUDGETS.md (counts against docs/skyrim-asset-methods.md).
"""
import hashlib, json, math, sys, time
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]/'kits/core')]
import numpy as np
import build, palette, people, programme, room_solids
from lite import nif, dds

ROOT = HERE.parents[2]; OUT = ROOT/'work/Thorn/Interiors'; ROOMS = HERE.parent/'rooms'; SPACE = 'Thorn'; PRE = 'ARGThoIn'
WOOD = {'boards', 'deck', 'beam', 'weave', 'reeds', 'thatch'}
LOOKS = {k: dict(gloss=float(v[2]), spec=float(v[3]), glow=1.2 if k == 'glass' else 0., solid='wood' if k in WOOD else 'metal' if k == 'bronze' else 'stone', **(dict(tint=(1., .75, .45)) if k == 'bronze' else {})) for k, v in palette.SKINS.items()}
SIZE = {k: 2048 if k in ('lime', 'dressed', 'block', 'flag', 'trim', 'rubble') else 1024 for k in palette.SKINS}
TOP = dict(piece=6000, shapes=8, cell_triangles=1351043, cell_draws=3612, cell_things=1486, sheets=130, lights=44, reach=6)


def name(p): return PRE+p.replace('.', '')
def turn(a): return round(-math.atan2(math.sin(a), math.cos(a)), 5)
def left(a): return round(math.atan2(math.sin(a), math.cos(a)), 5)          # room.json turns run anticlockwise, as kits/core/furnish reads them; placements and arrivals run clockwise, as the game does
def r3(v): return [round(float(x), 3) for x in v]


def record(c):
    """room.json, as docs/rooms-for-furnishing.md words it."""
    Q = programme.house(c); B = c.rooms[0].building; o = c.origin; pos = lambda p: [*r3(p[:3]), left(p[3])]; d = c.doors[0] if c.doors else None; uses = []; seen = {}
    for q in c.reserves:
        if not q.get('use') or not q.get('area') or q['use'] in ('look',): continue
        k = q['use']; seen[k] = seen.get(k, 0)+1; x, y, w, h = q['area']; uses.append(dict(use=k if seen[k] == 1 else f'{k} {seen[k]}', at=[x, y, q['position'][2]], size=[w, h], room=q['room'], role=q['role'], turn=left(q['position'][3]), **({'wall': q['wall']} if q['wall'] is not None else {}), **({'note': q['note']} if q['note'] else {}), **({'who': q['who']} if q.get('who') else {})))
    checks = {}; routes = {}; N = {}; ids = []
    for q in c.reserves: N[q['role']] = N.get(q['role'], 0)+1; ids.append(f"{q['role'].replace(' ', '-')}-{N[q['role']]}")
    for r in c.rooms:
        P = [p-o[:2] for p in r.F.keys]
        for i, p in enumerate(P): checks[f'{programme.key(r)} {i+1}'] = [*r3(p), round(r.z-o[2], 3)]
        for i, s in enumerate(r.stairs): routes[f'{programme.key(r)} stair {i+1}'] = [[*r3(s.foot-o[:2]), round(s.z0-o[2], 3)], *[[*r3(np.mean(t[0], 0)-o[:2]), round(t[1]-o[2], 3)] for t in s.treads[::4]], [*r3(s.head-o[:2]), round(s.z1-o[2], 3)]]
    views = {k: [r3(e), r3(t), l] for k, (e, t, l) in build.eyes(c).items()}
    return dict(shell=c.id, building=Q and c.rooms[0].building, slot=d and d['slot'], arrival=d and [*d['arrival'][:3], turn(d['arrival'][3])], doors=[dict(slot=x['slot'], room=x['room'], position=[*x['at'], left(x['yaw'])], arrival=[*x['arrival'][:3], turn(x['arrival'][3])], width=x['width'], height=x['height']) for x in c.doors],
        origin=r3(o), built=dict(**{'for': Q['use'], 'by': Q['by'], 'lives': people.lives(B, Q['by']), 'holder': people.SAID.get(B, Q['holder']), 'sleeps': sum(q['role'] in ('berth', 'watch bunk')*1 and (2 if q['role'] == 'watch bunk' else 1) for q in c.reserves)}), serves=people.serves(B), rooms=[dict(id=r.id, serves=people.serves(B, programme.key(r)), floor=round(r.z-o[2], 3), headroom=round(r.info.get('spring', r.h), 2), height=round(r.h, 2), outline=[r3(p-o[:2]) for p in r.ring], area=round(r.poly.area, 1), left_out=r.missed) for r in c.rooms],
        uses=uses, zones=[dict(zone=programme.key(r), lo=[*r3(r.ring.min(0)-o[:2]), round(r.z-o[2], 3)], hi=[*r3(r.ring.max(0)-o[:2]), round(r.z+r.h-o[2], 3)]) for r in c.rooms], reserves=[dict(id=ids[i], role=q['role'], position=pos(q['position']), extent=q['extent'], room=q['room'], **({'built': name(q['fitting'])} if q['fitting'] else {}), **({'note': q['note']} if q['note'] else {}), **({'sleeper' if q['role'] in ('berth', 'watch bunk') else 'who': q['who']} if q.get('who') else {})) for i, q in enumerate(c.reserves) if q['role'] != 'own wall'],
        walls=[dict(use=ids[i], room=q['room'], position=pos([*q['position'][:3], q['position'][3]+math.pi]), extent=q['extent'], **({'piece': name(q['fitting'])} if q['fitting'] else {})) for i, q in enumerate(c.reserves) if q['role'] == 'own wall'], checks=checks, routes=routes, views=views, lights=[dict(l, colour=r3(l['colour']), kind='daylight' if l['kind'] == 'day' else l['kind'], size=l.get('radius', .12), radius=REACH[l['kind']]) for l in c.lights], bounds=dict(low=r3(np.min([p.min(0) for p in [np.c_[r.ring-o[:2], np.full(r.n, r.z-o[2])] for r in c.rooms]], 0)), high=r3(np.max([np.c_[r.ring-o[:2], np.full(r.n, r.z+r.h-o[2])].max(0) for r in c.rooms], 0))), notes=c.notes+c.fault)


REACH = dict(lamp=4.5, fire=6., day=4.)


def reach(c):
    """The most lights that reach any one floor spot: a lamp's reach is 4.5 m, a fire's 6 m, a window's 4 m, on its own storey and in its own room."""
    n = 0; R = REACH
    for r in c.rooms:
        L = [l for l in c.lights if l['room'] == r.id]; x0, y0, x1, y1 = r.poly.bounds
        for x in np.arange(x0, x1, .8):
            for y in np.arange(y0, y1, .8): n = max(n, sum(math.dist((x-c.origin[0], y-c.origin[1]), l['at'][:2]) < R[l['kind']] for l in L))
    return n


def job(k):
    c = build.make(build.layout.cells()[k]); models = []; prints = {}; used = {q['piece'] for q in c.refs}
    for p in sorted(used):
        m = c.pieces[p]; g = m.merged(); sig = hashlib.sha1(b''.join(np.round(g[a][0], 3).tobytes()+np.round(g[a][2], 2).tobytes() for a in sorted(g))).hexdigest()[:12]; prints[p] = sig; models.append(dict(path=str(OUT/f'Data/meshes/Argonia/{SPACE}/{name(p)}.nif'), name=name(p), parts=g, boxes=m.boxes, hulls=getattr(m, 'hulls', [])))
    rec = record(c); folder = OUT/k; (folder/'survey').mkdir(parents=True, exist_ok=True); (folder/'Review').mkdir(exist_ok=True)
    for q in models: Path(q['path']).parent.mkdir(parents=True, exist_ok=True)
    F = {q['name']: nif.pack(q, f'Argonia\\{SPACE}', LOOKS) for q in models}
    P = [dict(mesh=name(q['piece']), type=q['kind'], slot=q.get('slot'), position=[round(v*70, 3) for v in q['at']], yaw=turn(q['yaw']), scale=q['scale'], section=k) for q in c.refs]
    (folder/'room.json').write_text(json.dumps(rec, indent=1)); (folder/'survey/placements.json').write_text(json.dumps(P, indent=1))
    (ROOMS/'solids').mkdir(parents=True, exist_ok=True); room_solids.write(ROOMS/f'solids/{k}.json', c); (folder/'solids.json').write_text((ROOMS/f'solids/{k}.json').read_text()); (ROOMS/f'{k}.json').write_text(json.dumps(rec, separators=(',', ':'))+'\n')
    n = {p: F[name(p)][1] for p in used}; S = {s for p in used for s in c.pieces[p].parts}; R = [q['piece'] for q in c.refs]
    row = dict(cell=k, rooms=len(c.rooms), area=round(sum(r.poly.area for r in c.rooms)), triangles=sum(n[p]['triangles'] for p in R), draws=sum(n[p]['shapes'] for p in R), things=len(R), models=len(used), sheets=len(S), lights=len(c.lights), reach=reach(c), solids=sum(n[p]['solids'] for p in R), doors=len(c.doors), heaviest=max((n[p]['triangles'], p) for p in used), left_out=sum(len(r.missed) for r in c.rooms))
    link = folder/'Data'
    if not link.is_symlink(): link.symlink_to('../Data')          # the intake looks for models inside each room's folder
    return k, row, P, {name(p): (prints[p], F[name(p)][0], n[p], sorted(c.pieces[p].parts)) for p in used}


def main(want):
    t = time.time(); ks = want or list(build.layout.cells()); rows = {}; bank = {}; clash = []; placed = {}
    with Pool(4) as p:
        for k, row, P, F in p.imap_unordered(job, ks):
            rows[k] = row; placed[k] = P
            for n, (sig, blob, cnt, mats) in F.items():
                if n in bank and bank[n][0] != sig: clash.append((n, k))
                bank.setdefault(n, (sig, blob, cnt, mats))
    if clash: raise SystemExit(f'one name for two models: {clash[:8]}')
    print(len(bank), 'models packed', round(time.time()-t, 1), 's'); nif.send([b[1] for b in bank.values()])
    T = dds.sheets(SIZE, palette.MAPS, OUT/f'Data/textures/Argonia/{SPACE}', palette.CUTOUT, {'glass'}); print('files written', round(time.time()-t, 1), 's')
    bad = []
    for n, (_, _, c, _) in bank.items():
        if c['triangles'] > TOP['piece'] or c['shapes'] > TOP['shapes']: bad.append(f"{n}: {c['triangles']} triangles, {c['shapes']} shapes")
    for k, r in rows.items():
        for a, b in (('triangles', 'cell_triangles'), ('draws', 'cell_draws'), ('things', 'cell_things'), ('sheets', 'sheets'), ('lights', 'lights'), ('reach', 'reach')):
            if r[a] > TOP[b]: bad.append(f'{k}: {a} {r[a]} over {TOP[b]}')
        if not r['doors']: bad.append(f'{k}: no door')
    if not want:
        for f in (OUT/f'Data/meshes/Argonia/{SPACE}').glob('*.nif'):          # a model no room uses any more
            if f.stem not in bank: f.unlink()
        D = HERE.parent/'draft/rooms'; D.mkdir(parents=True, exist_ok=True); (D/'placements.jsonl').write_text(''.join(json.dumps(q, separators=(',', ':'))+'\n' for k in sorted(placed) for q in placed[k]))
        E = [dict(outside=d['slot'], room=k, at=d['position'][:3], turn=turn(d['position'][3]), arrival=d['arrival']) for k in sorted(placed) for d in json.loads((ROOMS/f'{k}.json').read_text())['doors']]; (D/'doors.json').write_text('[\n'+',\n'.join(json.dumps(e) for e in E)+'\n]\n')
        rows = dict(sorted(rows.items())); tot = dict(cells=len(rows), rooms=sum(r['rooms'] for r in rows.values()), models=len(bank), textures=len(T), texture_mb=round(sum(T.values())/1e6, 1), placements=sum(r['things'] for r in rows.values()), doors=sum(r['doors'] for r in rows.values()), solids=sum(b[2]['solids'] for b in bank.values()), over=bad)
        (HERE/'budgets.json').write_text(json.dumps(dict(totals=tot, cells=rows, pieces={n: dict(triangles=b[2]['triangles'], shapes=b[2]['shapes'], solids=b[2]['solids'], sheets=b[3]) for n, b in sorted(bank.items())}), indent=0)+'\n')
        L = ['# Thorn interiors: measured cost', '', 'Written by `export.py` from the files it made. Skyrim\'s middle interior, furniture included: 266,763 triangles, 916 draws, 418 things, 13 lights. Nine in ten are under 1,351,043, 3,612, 1,486 and 44. These rooms are empty of furniture.', '', ' '.join(f'{a} {b}.' for a, b in ((tot['cells'], 'interiors'), (tot['rooms'], 'rooms'), (tot['models'], 'models'), (tot['placements'], 'placements'), (tot['doors'], 'door pairs'), (tot['textures'], f"textures, {tot['texture_mb']} MB"))), '', f'Over budget: {"; ".join(bad) if bad else "nothing"}.', '', '| Interior | Rooms | Floor m² | Triangles | Draws | Things | Models | Sheets | Lights | Most lights on one spot | Collision solids | Heaviest piece |', '| --- |'+' --- |'*11]
        L += [f"| {k} | {r['rooms']} | {r['area']} | {r['triangles']:,} | {r['draws']} | {r['things']} | {r['models']} | {r['sheets']} | {r['lights']} | {r['reach']} | {r['solids']} | {r['heaviest'][0]:,} |" for k, r in rows.items()]
        (HERE/'BUDGETS.md').write_text('\n'.join(L)+'\n'); print(json.dumps({k: v for k, v in tot.items() if k != 'over'}))
    print('OVER' if bad else 'inside every budget', *bad[:20], sep='\n  '); print(round(time.time()-t, 1), 's'); return bad


if __name__ == '__main__': sys.exit(bool(main(sys.argv[1:])))
