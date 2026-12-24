"""python cities/tsonac/interior/export.py [OUT]   Every room as Skyrim SE files, with the records the intake reads.

OUT (default ../work/tsonac/draft) gets Data/meshes, Data/textures and, for each room, the folder kit_intake.py takes:
room.json and survey/placements.json. The json is also written to cities/tsonac/draft/rooms, which is committed.
Placements are game units and turn clockwise, as the game does. room.json is metres; its turns run counter-clockwise seen
from above, and a turned thing looks along its own +y.
"""
import hashlib, json, os, shutil, sys, time
from collections import Counter
from math import atan2, cos, pi, radians, sin
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE.parents[1])]
WORK = ROOT.parent / 'work/tsonac'
os.environ.setdefault('NIFLY', str(ROOT.parent / 'work/nifly'))
(ROOT / 'work/scratch').mkdir(parents=True, exist_ok=True)            # the model writer is compiled there
from furnish import check as C
from interior import beds, furnish, gives, needs
from interior.rooms import B, ROOMS
from lite import dds, nif
from roomcell.mesh import U
from sheets import metal
from roomcell.prove import lit, prove, standards

G = 70.
FOLDER = 'Argonia\\Tsonac'
DRAFT = ROOT / 'cities/tsonac/draft/rooms'
# Strength of the shine and its tightness. The sheets carry where it shines in their normal's alpha.
LOOKS = {k: dict(sheet=f'TsoIn_{k}', **v) for k, v in dict(
    ashlar=dict(gloss=40, spec=.5), slab=dict(gloss=55, spec=.7), trim=dict(gloss=40, spec=.5),
    flags=dict(gloss=80, spec=1.), rubble=dict(gloss=30, spec=.4), paving=dict(gloss=70, spec=.8), plaster=dict(gloss=20, spec=.25), bits=dict(**metal.LOOK, solid='metal'),
    timber=dict(gloss=30, spec=.4, solid='wood'), reed=dict(gloss=30, spec=.4, cutout=True, solid='wood'),
    soft=dict(gloss=12, spec=.12, cutout=True),
    basalt=dict(gloss=60, spec=.7), rock=dict(gloss=30, spec=.4), ivory=dict(gloss=60, spec=.8), velothi=dict(gloss=35, spec=.4),
    glass=dict(gloss=40, spec=.4, glow=1.), sky=dict(gloss=10, spec=0., glow=1.), water=dict(gloss=120, spec=1.4)).items()}
FLAT = dict(sky=((170, 186, 200), (.80, .90, 1.)), water=((14, 22, 19), None))
SIZE = dict(ashlar=2048, trim=2048, flags=2048, reed=2048, soft=2048, glass=512)   # every other sheet is 1024


def name_of(key):
    return 'ARGTsoIn' + ''.join(w[:1].upper() + w[1:] for w in ''.join(c if c.isalnum() else ' ' for c in key).split())


def model(p, path):
    parts = {m: tuple(np.concatenate([[t[i]] for t in q]) for i in (0, 1, 3, 2)) for m, q in p.tri.items()}
    boxes, hulls = [], []
    for at, (w, d, h), r in p.boxes:
        if abs(r[2, 2]) > .9999:
            boxes.append([*map(float, at), w, d, h, atan2(r[1, 0], r[0, 0])])
        else:
            c = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * (w, d, h)
            hulls.append(c @ np.asarray(r).T + at)
    return dict(path=path, parts=parts, boxes=boxes, hulls=hulls)


def bounds(p):
    q = np.concatenate([np.reshape([t[0] for t in v], (-1, 3)) for v in p.tri.values()]) * G
    return [*np.floor(q.min(0)).astype(int).tolist(), *np.ceil(q.max(0)).astype(int).tolist()]


def digest(p):
    return hashlib.sha1(b''.join(np.round(np.array([t[i] for t in v]), 4).tobytes() for _, v in sorted(p.tri.items()) for i in range(4))).hexdigest()


def sheets(out, used):
    """The painter's sheets under the names the packer reads, at the size each is used at."""
    src = WORK / 'sheets'
    src.mkdir(parents=True, exist_ok=True)
    for m in sorted(used):
        n = f'TsoIn_{m}'
        if m in FLAT:
            col, glow = FLAT[m]
            Image.new('RGB', (64, 64), col).save(src / f'{n}.png')
            Image.new('RGBA', (64, 64), (128, 128, 255, 200)).save(src / f'{n}_n.png')
            if glow:
                Image.new('RGB', (64, 64), tuple(int(255 * v) for v in glow)).save(src / f'{n}_g.png')
            continue
        for a, b in (('_d', ''), ('_n', '_n'), *([('_g', '_g')] if m == 'glass' else [])):
            f, t = WORK / 'tex' / f'{m}{a}.png', src / f'{n}{b}.png'
            if t.exists() and t.stat().st_mtime > max(f.stat().st_mtime, HERE.stat().st_mtime):
                continue
            im = Image.open(f)
            if a == '_d' and not LOOKS[m].get('cutout'):
                im = im.convert('RGB')
            px = min(im.width, SIZE.get(m, 1024))
            im.resize((px, px * im.height // im.width), Image.BOX if px < im.width else Image.NEAREST).save(t, compress_level=1)
    return dds.pack(src, out / 'Data/textures/Argonia/Tsonac', [f'TsoIn_{m}' for m in sorted(used)])


LEAF = 1.20                                             # the town's single leaf, hinge to edge


def turn(a):
    """From a thing whose front is its -y to one whose front is its +y."""
    return round((a + pi) % (2 * pi), 4)


def record(name, r, placed, cost, where=None):
    b = B[name]
    fires, other, most = lit(r)
    for f in fires:
        f['fixture'] = where[name, f['fixture']] if where else f['fixture']
    doors = []
    for k, d in zip([k for k in r.sockets() if k['role'] == 'door'], order(r)):
        x, y, z = k['at']
        s, c = sin(k['yaw']), -cos(k['yaw'])              # into the room
        doors.append(dict(slot=d['id'], base='ARGTsoLeafGreat' if d['leaves'] == 2 else 'ARGTsoLeaf', kind='entry', leaves=d['leaves'],
                          position=[round(v, 3) for v in (x, y, z, turn(k['yaw']))], hinge='right seen from inside' if d['leaves'] == 1 else 'both sides',
                          arrival=[round(x + 1.0 * s, 3), round(y + 1.0 * c, 3), round(z, 3), turn(k['yaw'])]))
    parts = [(r, 0, 0, 0), *r.above]
    zones = []
    for q, dx, dy, z in parts:
        for c in sorted(set(q.cell.values())):
            ij = [k for k, v in q.cell.items() if v == c]
            i, j = [p[0] for p in ij], [p[1] for p in ij]
            zc = q.zones[c]
            f = z + zc.get('z', 0)
            top = z + (zc['ceil'][1] if zc.get('ceil') else 3.05)
            zones.append(dict(zone=c, lo=[round((min(i) + dx) * U, 3), round((min(j) + dy) * U, 3), round(f, 3)],
                              hi=[round((max(i) + 1 + dx) * U, 3), round((max(j) + 1 + dy) * U, 3), round(top, 3)], headroom=round(top - f, 2)))
    lo, hi = np.min([q['lo'] for q in zones], 0) - .3, np.max([q['hi'] for q in zones], 0) + .5
    checks = {u['id']: [round(float(v), 3) for v in u.get('wake', front(u))] for u in r.uses}
    for i, d in enumerate(doors):
        checks[f'door-{i + 1}'] = d['arrival'][:3]
    reserves = [dict(id=u['id'], role=u['role'], position=[*u['position'][:3], turn(u['position'][3])], extent=u['extent'], built=bool(u.get('wake'))) for u in r.uses]
    reserves += [dict(id=u['id'] + '-wake', role='wake', position=[*checks[u['id']], turn(u['position'][3])], extent=[.6, .6, 1.86], built=False) for u in r.uses if u['role'] == 'berth']
    lamps = [k for k in r.sockets() if k['role'] in ('lamp', 'fire')]
    reserves += [dict(id=f'light-{i + 1}', role='light', position=[*(round(v, 3) for v in k['at']), turn(k['yaw'])], extent=[.4, .4, .4], built=True) for i, k in enumerate(lamps)]
    for q, dx, dy, z in parts:                           # where skyrim-argonia stands a held Hist model; nothing of ours is drawn there
        for u in getattr(q, 'hist', []):
            p = u['position']
            reserves.append(dict(id=u['id'], role='hist', position=[round(p[0] + dx * U, 3), round(p[1] + dy * U, 3), round(p[2] + z, 3), 0], extent=u['extent'], built=False))
    reserves += furnish.tops(r)                          # built counters, ledges and shelves, named so that goods can be put on them
    f, _ = standards(r)
    return dict(
        shell=name, slot=doors[0]['slot'], title=b['title'], about=r.about,
        turns='counter-clockwise seen from above, radians; a turned thing looks along its own +y',
        built={'for': f"{b['title']}: {b['use']}", 'by': 'Saxhleel', 'holder': b['who'], 'sleeps': sum(u['role'] == 'berth' for u in r.uses)},
        gives=gives.ROWS[name],
        lives=[dict(who=u['who'], use=u['role'], at=u['id']) for u in r.uses if u['who']],
        arrival=doors[0]['arrival'], doors=doors, bounds=dict(lo=np.round(lo, 3).tolist(), hi=np.round(hi, 3).tolist()), zones=zones,
        checks=checks, routes=r.routes, views={k: [np.round(e, 3).tolist(), np.round(t, 3).tolist(), l] for k, (e, t, l) in r.meta['views'].items()},
        uses=[dict(use=a['use'], at=[round(float(v), 3) for v in a['at']], size=a['size']) for a in r.areas], reserves=reserves,
        walls=r.walls, windows=[dict(at=np.round(k['at'], 3).tolist(), yaw=turn(k['yaw']), size=[round(k['w'] + .36, 3), round(k['h'] + .3, 3)]) for k in r.sockets() if k['role'] == 'daylight' and not k.get('down')], lights=[dict(kind=l['kind'], at=l['at'], radius=l['radius'], strength=l['power'], colour=l['colour'], shadow=l['shadow']) for l in other], fires=fires, mostLightsAtOneSpot=most,
        cost=cost, gates=getattr(r, 'gates', []), **(dict(states=[dict(id=r.other['id'])]) if hasattr(r, 'other') else {}), faults=[*prove(r), *f], refs=placed)


def front(u):
    x, y, z, a = u['position']
    o = u['extent'][1] / 2 + .35 if u['fill'] else 0
    return x + sin(a) * o, y - cos(a) * o, z


def order(r):
    """The record's doors in the order the room lays them."""
    U_ = lambda k: (k['at'][0], k['at'][1])
    from roomcell.plan import RUN, START
    out = []
    for k in [k for k in r.sockets() if k['role'] == 'door']:
        def far(d):
            i, j, s = d['at']
            return (i + START[s][0] + RUN[s][0] - k['at'][0] / U) ** 2 + (j + START[s][1] + RUN[s][1] - k['at'][1] / U) ** 2
        out.append(min(r.doors, key=far))
    assert len({d['id'] for d in out}) == len(out) == len(r.doors), r.name
    return out


def main(out=WORK / 'draft'):
    t0 = time.time()
    out = Path(out)
    laid = {n: f() for n, f in ROOMS.items()}
    pieces, seen, where = {}, {}, {}
    for n, r in laid.items():
        for key, *_ in [*r.items, *getattr(r, 'other', {}).get('put', [])]:
            p = r.pieces[key]
            k = name_of(key)
            h = digest(p)
            if seen.setdefault(k, h) != h:                 # one name, two shapes: the later one is named by its own hash
                k = f'{k}{h[:4]}'
                seen[k] = h
            where[n, key] = k
            pieces[k] = p
    made = {q['model']: beds.bed(w) for w, q in C.table()['pieces'].items() if q.get('form', '').startswith('made:tsonac:')}      # furniture of our own, placed by furnish.json
    pieces.update(made)
    print(len(laid), 'rooms', len(pieces), 'models', round(time.time() - t0, 1), 's', flush=True)
    mesh = out / 'Data/meshes/Argonia/Tsonac'
    shutil.rmtree(mesh, ignore_errors=True)
    got = nif.write([model(p, mesh / f'{k}.nif') for k, p in pieces.items()], FOLDER, LOOKS)
    print('models written', round(time.time() - t0, 1), 's', flush=True)
    used = {n: sorted({m for key, *_ in r.items for m in r.pieces[key].tri}) for n, r in laid.items()}
    tex = sheets(out, set().union(*used.values(), *(p.tri for p in made.values())))
    size = Counter()
    for f, (_, _, b) in tex.items():
        size[f.split('.')[0].removeprefix('TsoIn_').removesuffix('_n').removesuffix('_g')] += b
    print('sheets', len(tex), round(sum(size.values()) / 2 ** 20, 1), 'MB', round(time.time() - t0, 1), 's', flush=True)
    bases = {k: dict(edid=k, sig='FURN' if k in made else 'STAT', model=f'{FOLDER}\\{k}.nif', obnd=bounds(p)) for k, p in sorted(pieces.items())}
    gate = []
    counts = dict(rooms=len(laid), models=len(pieces), sheets={m: round(b / 2 ** 20, 2) for m, b in sorted(size.items())}, perRoom={},
                  pieces={k: got[k] for k in sorted(got)})
    shutil.rmtree(DRAFT, ignore_errors=True)
    for n, r in laid.items():
        rows = []
        for i, (key, x, y, z, a) in enumerate(r.items):
            k = where[n, key]
            rows.append(dict(mesh=k, type='STAT', slot=None, position=[round(v * G, 3) for v in (x, y, z)], yaw=round(-a, 5), scale=1, section=f'Tsonac/{n}'))
        c = Counter()
        for q in rows:
            g = got[q['mesh']]
            c.update(triangles=g['triangles'], draws=g['shapes'], solids=g['solids'])
        cost = dict(**c, placed=len(rows), models=len({q['mesh'] for q in rows}), sheets=len(used[n]), textureMB=round(sum(size[m] for m in used[n]) / 2 ** 20, 1))
        rec = record(n, r, [], cost, where)
        for d in rec['doors']:                             # the leaf is the exterior's own model
            x, y, z, a = d['position']
            half = (LEAF if d['leaves'] == 1 else next(q['clear_width'] for q in B[n]['doors'] if q['id'] == d['slot'])) / 2
            for side in (-1, 1)[:d['leaves']]:             # modelled from its hinge, so it is hung at the jamb, its outer face outward as in the street
                at = x + side * half * cos(a), y + side * half * sin(a), z
                rows.append(dict(mesh=d['base'], type='DOOR', slot=d['slot'], position=[round(v * G, 3) for v in at], yaw=round(-(a if side < 0 else a + pi) % (2 * pi), 5), scale=1, section=f'Tsonac/{n}'))
        for q in rec['gates']:                             # a slab inside the room is a door that locks: shut in its frame, `open` the way it stands swung back
            for row in rows:
                if row['mesh'] == where[n, q['model']]:
                    row.update(type='DOOR', slot=f"Tsonac/{n}.{q['id']}", yaw=round(row['yaw'] - (pi / 2 + radians(6)), 5), open=row['yaw'])
                    gate.append(dict(slot=row['slot'], sig='DOOR', base=row['mesh'], building=n, role='inner', kind='swing', partner=None, locks=True, starts='shut', hinge='the pin', room=f'rooms/{n}', position=row['position'], yaw=row['yaw'], open=row['open']))
        rec['refs'] = [dict(id=f"tsonac/{hashlib.sha1(f'{n}/{i}/{q['mesh']}'.encode()).hexdigest()[:16]}", **q) for i, q in enumerate(rows)]
        if hasattr(r, 'other'):                            # what goes and what comes when the room changes state
            o = r.other
            rec['states'] = [dict(id=o['id'], now=o['now'], takes=[f['id'] for f, (key, *_) in zip(rec['refs'], r.items) if key.split('-')[0] in o['gone']],
                                  puts=[dict(mesh=where[n, key], position=[round(v * G, 3) for v in (x, y, z)], yaw=round(-a, 5), scale=1) for key, x, y, z, a in o['put']])]
        needs.mark(n, rec)
        cost['lights'] = len(rec['lights']) + sum(f['light'] for f in rec['fires'])
        counts['perRoom'][n] = dict(cost, mostLightsAtOneSpot=rec['mostLightsAtOneSpot'], faults=len(rec['faults']))
        (DRAFT / n).mkdir(parents=True, exist_ok=True)
        text = json.dumps(rec, separators=(',', ':')).replace('},{', '},\n{').replace('],"', '],\n"')
        (DRAFT / n / 'room.json').write_text(text + '\n')
        if n in furnish.ROOMS:
            f, faults, _, _ = furnish.furnish(n, r, rec)
            furnish.write(DRAFT / n, f, r)
            rec['faults'] += [f'{i}: {w}' for i, w in faults] + gives.prove(n, rec, f['things'])
        for sub, body in (('room.json', text), ('survey/placements.json', json.dumps(rows))):
            f = out / 'rooms' / n / sub
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(body)
        if rec['faults']:
            print('  ', n, rec['faults'])
    (DRAFT / 'interactions.json').write_text(json.dumps(gate, indent=1) + '\n')
    (DRAFT / 'bases.json').write_text(json.dumps(bases, separators=(',', ':')).replace('},"', '},\n"') + '\n')
    (DRAFT / 'counts.json').write_text(json.dumps(counts, indent=1) + '\n')
    v = counts['perRoom'].values()
    print('\n'.join(f"{n:18}" + ' '.join(f'{k} {q[k]}' for k in ('triangles', 'draws', 'placed', 'models', 'solids', 'sheets', 'textureMB', 'lights')) for n, q in counts['perRoom'].items()))
    print('done', round(time.time() - t0, 1), 's')


if __name__ == '__main__':
    main(*sys.argv[1:])
