"""Tsonac's outdoor spaces furnished: what stands in each, whose it is and why.

    python cities/tsonac/exterior/ts_dress.py [SPACE ...] [--plan FOLDER]      check, and draw a plan of each

The list is `cities/tsonac/exterior/dress/<space>.json`, written by hand by relation (docs/furnish-while-building.md), never by
position. This file makes the space's record from the built city, works out every place with kits/core/furnish, and adds the
rules a street has that a room does not: ways, doors, stair ends, buyers' ground and the carter's pitch stay clear.
`lay_out(city)` gives what the export and the pictures place. The export writes draft/outdoors/<space>/.
"""
import json, sys, time
from math import atan2, cos, hypot, pi, sin
from pathlib import Path
import numpy as np
from shapely import LineString, Point, Polygon, box, unary_union
import ts_build as B
import ts_plan as T
import ts_yard as Y
from ts_plan import U
from ts_street import lights
from ts_spaces import INFO
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'kits/core'))
from furnish.check import check, plan, write_solids, Laid
from furnish.put import table, turned

HERE = Path(__file__).resolve().parent
LISTS, DRAFT = HERE / 'dress', HERE.parent / 'draft'
ANCHOR = np.array((127017., 145408., 0.))
CARTS = {'thorn-causeway': 1.3, 'west-way': 1.3, 'cart-pass': 1.3}         # half the way kept for carts; elsewhere for people
HALF, TOUCH = .6, .15          # a way is 1.2 m wide; a corner this many square metres over its edge is a touch, since the line is the middle of wider ground
LOOK = dict(n=(0, 1), e=(1, 0), s=(0, -1), w=(-1, 0))
ident = lambda n: ''.join('-' + q.lower() if q.isupper() else q for q in n).strip('-')
NAME = {ident(n): n for n in INFO}
#   open bays and porches dressed with the space they open on
BAYS = {'hist-square': ('Forge',), 'cart-pass': ('CartStore', 'SmokeHouse', 'RaftStore'), 'market': ('LowerMarket',), 'cargo': ('CarversYard',), 'roof-walk': ('HuntersHouse', 'CookRow', 'QuarryBunks')}


def pieces(built=None):
    """The held pieces' table with this city's own beside them."""
    t = table()
    return dict(t, pieces={**t['pieces'], **Y.table_rows(built)})


class City:
    """What every space's record reads of the built city, gathered once."""

    def __init__(self, c, spaces=None, points=None):
        self.c = c
        self.spaces = {q['id']: q for q in (spaces or json.loads((DRAFT / 'spaces.json').read_text()))['spaces']}
        self.points = points or json.loads((DRAFT / 'points.json').read_text())
        ms = [m for k, m in c.mesh.items() if k[:4] != 'Leaf']
        flat = lambda k, a: a[np.ptp(a[..., 2], axis=1) > .02] if k == 'vine' else a          # leaves fallen on the paving are walked and stood on
        self.tri = np.concatenate([flat(k, a)[..., :3] for m in ms for k, a in m.arrays().items()])
        self.lo, self.hi = self.tri.min(1), self.tri.max(1)
        self.boxes = [b for m in ms for b in m.boxes]
        self.at = np.array([b[0] for b in self.boxes]); self.reach = np.array([np.linalg.norm(b[1]) / 2 for b in self.boxes])
        self.lamps = lights(c.lamps)[0]
        self.reserve = c.reserve

    def metres(self, p):
        return (np.asarray(p, float) - ANCHOR[:len(p)]) / 70


def record(C, sid):
    """(room.json, solids, shell, lanes) of one space, in metres about its own zero point; +y is north."""
    s, name = C.spaces[sid], NAME[sid]
    flats = [T.m2(q) for q in T.FLATS[name]]
    ground = s['ground'] / 70
    poly = unary_union([box(*q) for q in flats])
    x0, y0, x1, y1 = poly.bounds
    O = np.array((round((x0 + x1) / 2, 2), round((y0 + y1) / 2, 2), round(ground, 3)))
    L = lambda p: np.round(np.asarray(p, float) - O[:len(p)], 3).tolist()
    M = lambda p: L(C.metres(p))
    rise = [float(T.RASTER.at((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)[1]) for q in flats]
    zones = [dict(zone='ABCDEFGH'[i], lo=L((q[0], q[1], h)), hi=L((q[2], q[3], h + 3))) for i, (q, h) in enumerate(zip(flats, rise))]
    levels = [(box(*q), h) for q, h in zip(flats, rise)]
    bays = []
    for k in BAYS.get(sid, ()):
        v = T.BUILD[k]; r = T.m2(v['rect'])
        for sd, e in v['sides'].items():
            if e['k'] in B.OPEN:
                d = e['d'] * U
                q = dict(S=(r[0], r[1], r[2], r[1] + d), N=(r[0], r[3] - d, r[2], r[3]), W=(r[0], r[1], r[0] + d, r[3]), E=(r[2] - d, r[1], r[2], r[3]))[sd]
                bays.append((k, q, v['floor'])); levels.append((box(*q), v['floor']))
                zones.append(dict(zone=k if not any(z['zone'] == k for z in zones) else k + ' ' + sd, lo=L((q[0] + .3, q[1] + .3, v['floor'])), hi=L((q[2] - .3, q[3] - .3, v['floor'] + 2.8))))
    foot = lambda p: round(min(levels, key=lambda q: q[0].distance(Point(*(np.asarray(p[:2]) + O[:2]))))[1] - O[2], 3)       # the floor at a spot in the space's own metres
    whole = unary_union([poly, *[box(*q).buffer(.01) for _, q, _ in bays]])
    doors = []
    for w in s['ways_in']:
        p = np.array(M(w['at'])); m = np.array(L((*poly.representative_point().coords[0], ground)))
        q = poly.buffer(-.9); q = q if not q.is_empty else poly
        from shapely.ops import nearest_points
        a = np.array(L((*nearest_points(q, Point(*(p[:2] + O[:2])))[0].coords[0], ground)))
        v = a[:2] - p[:2]; v = v / max(np.linalg.norm(v), 1e-6) if np.linalg.norm(v) > .1 else (m - p)[:2] / np.linalg.norm((m - p)[:2])
        doors.append(dict(id='from ' + w['from'], position=[*p[:2].tolist(), foot(p), round(atan2(-v[0], v[1]), 4)], arrival=[*np.round(p[:2] + v * .8, 3).tolist(), foot(p[:2] + v * .8), round(atan2(-v[0], v[1]), 4)]))
    slots = {w['door'] for w in s['ways'] if 'door' in w}
    walls = []
    count = {}
    for d in C.c.doors:
        count[d['name']] = count.get(d['name'], 0) + 1
        slot = f"Tsonac/{d['name']}.{count[d['name']]}"
        a = d['yaw']; leaf = d['size'][0] * 1. if d.get('double') else B.K.LEAF[0]
        t, o = np.array((cos(a), sin(a))), np.array((sin(a), -cos(a)))
        p = np.array(d['pos'][:2]) + t * leaf / 2
        if slot in slots or whole.buffer(.6).contains(Point(p + o * 1.2)):
            z = float(d.get('sill', d['pos'][2]))
            doors.append(dict(id=slot, position=[*L(p), round(z - O[2], 3), round(atan2(-o[0], o[1]), 4)], arrival=[*L(p + o * 1.3), foot(L(p + o * 1.3)), round(atan2(-o[0], o[1]), 4)]))
    for w in s['walls']:
        a, b = C.metres(w['a']), C.metres(w['b'])
        m, t = (a + b) / 2, (b - a) / np.linalg.norm(b - a)
        n = np.array((-t[1], t[0]))                    # from the street to the wall
        if poly.buffer(1.5).contains(Point(m + n * 1.2)) and not poly.buffer(1.5).contains(Point(m - n * 1.2)):
            n = -n
        k = w['door'].split('/')[1].split('.')[0]
        k = f"{k} {sum(q['use'].startswith(k) for q in walls) + 1}"
        walls.append(dict(use=k, position=[*L(m), round(w['ground'] / 70 - O[2], 3), round(atan2(-n[0], n[1]), 4)], extent=[round(float(np.linalg.norm(b - a)), 2), .1, 2.6], belongs=w['belongs']))
    area = whole.buffer(.7)
    uses, reserves, checks = [], [], {}
    stall = 0
    for q in C.points:
        p = np.array(M(q['at']))
        if not area.contains(Point(*(p[:2] + O[:2]))) or abs(p[2] - foot(p)) > .8:
            continue
        if q['id'].startswith('stall-'):
            uses.append(dict(use=q['id'], at=p.tolist(), size=[1.3, .9]))
            checks['buyer ' + q['id'][6:]] = M(q['customer'])
        elif q['id'] != 'root-ring':
            uses.append(dict(use=q['id'], at=[*p[:2].tolist(), foot(p)], size=q.get('size') or [1.2, 1.2]))
    for r in C.reserve:
        p = np.array(r['pos'])
        if not area.contains(Point(p[:2])) or not -.5 < p[2] - ground - foot(L(p)) < 3:
            continue
        a = r.get('yaw', 0.)
        if r['kind'] == 'stall goods':
            k = [q for q in C.points if q['id'].startswith('stall-')]
            q = min(k, key=lambda q: hypot(*(C.metres(q['at'])[:2] - p[:2])))
            f = C.metres(q['customer'])[:2] - C.metres(q['at'])[:2]        # a reserve looks along its own +y
            reserves.append(dict(id='counter-' + q['id'][6:], role='top', position=[*L(p)[:2], 0., round(atan2(-f[0], f[1]), 4)], extent=[2.5, .6, .87], built=True))
        elif r['kind'] == 'bedroll':
            reserves.append(dict(id='bedroll', role='berth', position=[*L(p)[:2], 0., round(a, 4)], extent=[2.1, .92, 1.6]))
        elif r['kind'] == 'seat':
            n = sum(q['id'].startswith('built bench') for q in reserves) + 1
            reserves.append(dict(id=f'built bench {n}', role='top', position=[*L(p)[:2], 0., round(a + pi, 4)], extent=[2.4, .5, .48], built=True))
    for q in read(sid).get('spots', []):               # ground this space sets aside for one thing, in the open where no wall says where
        a = atan2(*[(-v) if i == 0 else v for i, v in enumerate(LOOK[q['looks']])]) if isinstance(q['looks'], str) else q['looks']
        reserves.append(dict(id=q['id'], role='spot', position=[*L(q['at']), foot(L(q['at'])), round(a, 4)], extent=[*q['size'], 2.]))
    lit = [dict(kind=l['kind'], at=L(l['pos']), radius=7.3) for l in C.lamps if l['light'] and area.buffer(6).contains(Point(l['pos'][:2])) and abs(l['pos'][2] - ground) < 6]
    lanes = []
    for w in s['ways']:
        P = [M(p)[:2] for p in w['line']]
        if len(P) > 1:
            lanes.append((w.get('door', 'the way through'), LineString(P)))
    rec = dict(shell='Tsonac outdoors, ' + sid, world=(ANCHOR + O * 70).round(2).tolist(), turn=0, arrival=doors[0]['arrival'], doors=doors, zones=zones, bounds=dict(lo=L((x0 - 3, y0 - 3, ground)), hi=L((x1 + 3, y1 + 3, ground + 4))),
               uses=uses, reserves=reserves, walls=walls, checks=checks, lights=lit, serves=s['serves'], views={f'{i + 1}': [M(v['eye']), M(v['target']), 24] for i, v in enumerate(s['views'])}, built={'for': s['for'], 'by': 'Saxhleel', 'holder': s['holder'], 'sleeps': 0})
    # the solids and the drawn faces about it
    b0, b1 = np.array((x0 - 5, y0 - 5, min(rise) - 1.)), np.array((x1 + 5, y1 + 5, max(rise) + 9.))
    near = ((C.hi > b0) & (C.lo < b1)).all(1)
    shell = C.tri[near] - O
    pick = ((C.at + C.reach[:, None] > b0) & (C.at - C.reach[:, None] < b1)).all(1)
    solid = [(np.asarray(C.boxes[i][0]) - O, np.asarray(C.boxes[i][1]), np.asarray(C.boxes[i][2])) for i in np.nonzero(pick)[0]]
    for x_0, y_0, x_1, y_1, z in [(*q, h) for q, h in zip(flats, rise)] + [(*q, f) for _, q, f in bays]:
        solid.append((np.array(((x_0 + x_1) / 2, (y_0 + y_1) / 2, z - .21)) - O, np.array((x_1 - x_0, y_1 - y_0, .4)), np.eye(3)))
    return rec, solid, shell, (lanes, O)


def street_rules(sid, rec, room, lanes):
    """What a street asks beyond a room: [(id, words)]."""
    out = []
    half = CARTS.get(sid, HALF)
    keep = [(n, l.buffer(half if n == 'the way through' else min(half, HALF))) for n, l in lanes]
    for q in rec['reserves']:
        if q['id'].startswith('counter-'):             # the buyer's ground before a counter
            x, y, _, a = q['position']
            g = turned(np.array(((-1.2, .3), (1.2, .3), (1.2, 1.5), (-1.2, 1.5))), a) + (x, y)
            keep.append(('the buyers at ' + q['id'], Polygon(g)))
    for u in rec['uses']:
        if u['use'] == 'quay-cart':
            x, y = u['at'][:2]; w, d = u['size']
            keep.append(("the carter's pitch, which starts empty", box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)))
    for i, t in room.things.items():
        L = Laid(t)
        if L.flat or L.lo > 1.95:
            continue
        low = unary_union([p for a, b, p in L.layers if a < 1.95])
        for n, k in keep:
            g = low.intersection(k)
            if g.area > TOUCH:
                out.append((i, f'it stands on {n if n[:4] == "the " else "the way to " + n} ({g.area:.2f} m2 of it)'))
                break
    return out


def read(sid):
    p = LISTS / f'{sid}.json'
    return json.loads(p.read_text()) if p.exists() else dict(things=[])


INDOORS = ('it is bare:', 'at eye height', 'it is dark at night')      # the check's three rules about a room's walls, lamps and fullness: a street has the sky, and Skyrim's have 1.7 things a house front at most


def lay_space(C, sid, T_=None):
    """(room record, furnish record, solids, shell, faults, Room)"""
    T_ = T_ or pieces()
    rec, solid, shell, (lanes, O) = record(C, sid)
    f = read(sid)
    wait = [r for r in f['things'] if 'piece' in r and r['piece'] not in T_['pieces']]           # held pieces not yet measured into the table
    f['things'] = [r for r in f['things'] if r not in wait]
    gone = {r['id'] for r in wait}
    late = [r for r in f['things'] if gone & {v for v in (r.get('put') or {}).values() if isinstance(v, str)}]
    f['things'] = [r for r in f['things'] if r not in late]
    met = {n for q in f.get('left_free', []) + f.get('people', []) for n in q.get('serves', [])}
    faults, room = check(dict(rec, serves=[n for n in rec['serves'] if n not in met]), f, solid, T_, shell)
    faults = [q for q in faults if not any(w in q[1] for w in INDOORS)]
    faults += street_rules(sid, rec, room, lanes)
    f['awaiting'] = wait + late
    f['table'] = T_['digest']
    return rec, f, solid, shell, faults, room, O


def _one(k):
    C, P, out = _one.held
    got = lay_space(C, k, P)
    if out:
        draw(got, record(C, k)[3][0], CARTS.get(k, HALF), out / f'{k}.png')
    got[5].world = None          # a ray scene cannot be handed between processes
    return k, got


def lay_out(C, only=None, out=None):
    """{space: lay_space}, four at a time."""
    import multiprocessing as mp
    _one.held = (C, pieces(), out)
    names = sorted(only or C.spaces, key=lambda k: -C.spaces[k]['ground'])
    if len(names) < 2:
        return dict(map(_one, names))
    with mp.get_context('fork').Pool(4) as pool:
        return dict(pool.imap(_one, names, chunksize=1))


def draw(got, lanes, half, path, px=45):
    """The plan of a space with its ways, walls, counters and named spots written on it."""
    from PIL import Image, ImageDraw
    rec, f, solid, shell, faults, room, O = got
    plan(room, rec, path, px)
    im = Image.open(path).convert('RGB'); d = ImageDraw.Draw(im, 'RGBA')
    x0, y1 = rec['bounds']['lo'][0], rec['bounds']['hi'][1]
    at = lambda p: ((p[0] - x0) * px, (y1 - p[1]) * px)
    say = lambda p, w, c: d.text(at(p), w, fill=c, anchor='mm')
    for n, l in lanes:
        d.polygon([at(p) for p in l.buffer(half).exterior.coords], fill=(70, 130, 220, 40))
    for z in rec['zones']:
        d.rectangle([*at((z['lo'][0], z['hi'][1])), *at((z['hi'][0], z['lo'][1]))], outline=(0, 90, 200, 255)); say(((z['lo'][0] + z['hi'][0]) / 2, z['hi'][1] - .3), 'zone:' + z['zone'], (0, 60, 200))
    for w in rec['walls']:
        x, y, _, a = w['position']; h = w['extent'][0] / 2
        d.line([at((x - cos(a) * h, y - sin(a) * h)), at((x + cos(a) * h, y + sin(a) * h))], fill=(220, 30, 30, 255), width=4); say((x, y), w['use'], (200, 0, 0))
    for q in rec['reserves']:
        x, y, _, a = q['position']; w, e = np.array(q['extent'][:2]) / 2
        d.polygon([at(p) for p in turned(np.array(((-w, -e), (w, -e), (w, e), (-w, e))), a) + (x, y)], outline=(140, 0, 160, 255)); say((x, y), q['id'], (120, 0, 140))
    for u in rec['uses']:
        x, y = u['at'][:2]; d.ellipse([at((x, y))[0] - 5, at((x, y))[1] - 5, at((x, y))[0] + 5, at((x, y))[1] + 5], fill=(0, 150, 60, 255)); say((x, y - .25), u['use'], (0, 110, 40))
    for i, q in enumerate(rec['doors']):
        x, y = q['position'][:2]; X, Y_ = q['arrival'][:2]
        d.line([at((x, y)), at((X, Y_))], fill=(255, 120, 0, 255), width=3); say((x, y), f"door-{i + 1} {q['id'].replace('Tsonac/', '')}", (190, 80, 0))
    im.save(path)


def digest(*paths):
    import hashlib
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()[:16]


CORE = HERE.parents[2] / 'kits/core/furnish'


def city_state():
    """The code and records the bare city comes from."""
    skip = ('ts_dress.py', 'ts_yard.py', 'ts_export.py', 'ts_render.py', 'ts_scene.py', 'ts_check.py', 'ts_walk.py', 'ts_table.py', 'ts_dressed.py')
    src = [p for d in (HERE, HERE.parents[2] / 'kits/arnesian', HERE.parents[2] / 'kits/core') for p in sorted(d.glob('*.py')) if p.name not in skip]
    return digest(*src, DRAFT / 'spaces.json', DRAFT / 'points.json')


def state(sid, city=None):
    """All that one space's dressing was worked out from: a space is laid again only when this changes."""
    return (city or city_state()) + digest(HERE / 'ts_dress.py', HERE / 'ts_yard.py', HERE / f'dress/{sid}.json', CORE / 'table.json', CORE / 'check.py', CORE / 'put.py')


def stale(names):
    city = city_state(); f = lambda k: OUTDOORS / k / 'furnish.json'
    return [k for k in names if not f(k).exists() or (lambda q: q.get('from') != state(k, city) or q['faults'])(json.loads(f(k).read_text()))]


def held_city():
    """The gathered city, kept in work/ between runs and built again when any code or record it comes from has changed."""
    import pickle
    h, keep = city_state(), HERE.parents[2] / 'work/ts/dress_city.pkl'
    if keep.exists():
        k, C = pickle.loads(keep.read_bytes())
        if k == h:
            return C
    C = City(B.city()); C.c = Held(C.c.doors)
    keep.write_bytes(pickle.dumps((h, C)))
    return C


OUTDOORS = DRAFT / 'outdoors'


def write(got):
    """draft/outdoors/<space>/room.json, furnish.json, solids.json, and pieces.json for the furniture of ours the table does not hold."""
    from furnish.check import write_solids
    plain = lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)
    city = city_state()
    for sid, (rec, f, solid, shell, faults, room, O) in got.items():
        d = OUTDOORS / sid; d.mkdir(parents=True, exist_ok=True)
        ours = [r['id'] for r in f['things'] if r.get('piece') in Y.PIECES]
        (d / 'room.json').write_text(json.dumps(dict(rec, people=f.get('people', [])), indent=1, default=plain))
        (d / 'furnish.json').write_text(json.dumps(dict([('from', state(sid, city))], space=sid, faults=len(faults), in_refs=ours, **{k: f[k] for k in ('things', 'left_free', 'awaiting', 'table')}), indent=1, default=plain))
        write_solids(d / 'solids.json', solid)
    (OUTDOORS / 'pieces.json').write_text(json.dumps(dict(pieces=Y.table_rows()), indent=0, default=plain))


def placed(ours=True):
    """[(space, row, spot in the city's metres, yaw)] of every thing that stands, read from draft/outdoors."""
    out = []
    for d in sorted(OUTDOORS.glob('*/')):
        rec = json.loads((d / 'room.json').read_text()); O = (np.array(rec['world']) - ANCHOR) / 70
        for r in json.loads((d / 'furnish.json').read_text())['things']:
            if r.get('role') != 'goods' and r.get('pose') and (r['piece'] in Y.PIECES) == ours:
                out.append((d.name, r, O + r['pose'][:3], r['pose'][3]))
    return out


class Held:
    def __init__(self, doors):
        self.doors = doors


def main(argv):
    out = Path(argv[argv.index('--plan') + 1]) if '--plan' in argv else None
    only = [a for a in argv if not a.startswith('--') and a != str(out)] or None
    t0 = time.time()
    C = held_city()
    if out:
        out.mkdir(exist_ok=True)
    bad = 0
    only = only or (sorted(C.spaces) if out else stale(sorted(C.spaces)))
    got = lay_out(C, only, out) if only else {}
    write(got)
    for sid, (rec, f, solid, shell, faults, room, O) in got.items():
        for i, w in faults:
            print(f'  {sid}/{i}: {w}')
        bad += len(faults)
        print(f"{sid}: {len(room.things)} stand, {sum(r.get('role') == 'goods' for r in f['things'])} lots of goods, {len(f['awaiting'])} wait for the table, {len(faults)} faults")
    print(bad, 'faults', round(time.time() - t0, 1), 's')
    return 1 if bad else 0


if __name__ == '__main__':
    import ts_dress                      # under its own name, so what is kept can be read back by anyone
    sys.exit(ts_dress.main(sys.argv[1:]))
