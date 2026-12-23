"""python kits/core/furnish/check.py ROOM_FOLDER [--plan OUT.png]   Read room.json, furnish.json and solids.json, work out every pose, say every fault.

Takes one to three seconds a room. It writes the poses it worked out back into furnish.json. `check(record, furnish, solids)` is the same for a
caller that has the room in hand; `write_solids` makes solids.json from rows of (middle, size, turn matrix), which is what roomcell.prove.boxes gives.

It proves with outlines, which are drawn one to four centimetres outside the pieces. The real shapes are proved once more in skyrim-argonia.
"""
import json, sys, time
from math import cos, pi, sin
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import shapely
from shapely.geometry import LineString, Point, Polygon
if __package__:
    from .put import HEADWAY, RELATIONS, Boxes, lay, table
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from furnish.put import HEADWAY, RELATIONS, Boxes, lay, table

S = .10                                                # the walk's grid
BODY, HEAD, STEP = .30, 1.85, .30                      # a walker's half width, height and the step he takes
STAND = .25                                            # half the width kept free for someone standing at a thing
SKIN = .025                                            # outlines are drawn outside: this deep a crossing is a touch
MOST = 6                                               # lights reaching one spot, the room's own and the furnishing's
REACH = 3.7                                            # how far a hung or standing lantern lights
ROLES = ('bed', 'seat', 'table', 'station', 'container', 'store', 'light', 'dressing', 'goods')


def write_solids(path, boxes):
    Path(path).write_text(json.dumps([[*np.round(c, 4).tolist(), *np.round(s, 4).tolist(), *np.round(np.asarray(R), 5).ravel().tolist()] for c, s, R in boxes], separators=(',', ':')))


def read_solids(path):
    return [(r[:3], r[3:6], np.reshape(r[6:], (3, 3))) for r in json.loads(Path(path).read_text())]


def cells(poly, step=.05):
    x0, y0, x1, y1 = poly.bounds
    x, y = np.meshgrid(np.arange(x0 + step / 2, x1 + step / 2, step), np.arange(y0 + step / 2, y1 + step / 2, step))
    q = np.column_stack((x.ravel(), y.ravel()))
    q = q[shapely.contains_xy(poly, q[:, 0], q[:, 1])]
    return q if len(q) else np.array([poly.representative_point().coords[0]])


class Laid:
    """A thing's shape in the room, ready to be tested."""

    def __init__(self, t):
        self.t = t
        self.layers = [(a, b, shapely.unary_union([Polygon(o).buffer(0) for o in outs])) for a, b, outs in t.layers()]
        self.lo, self.hi = min(l[0] for l in self.layers), max(l[1] for l in self.layers)
        self.plan = shapely.unary_union([l[2] for l in self.layers])
        self.flat = t.piece['kind'] == 'rug'

    def crosses(self, o):
        """How deep in plan the two go into each other at one height."""
        if self.lo > o.hi or o.lo > self.hi or not self.plan.intersects(o.plan):
            return 0.
        deep = 0.
        for a, b, p in self.layers:
            for c, d, q in o.layers:
                if min(b, d) - max(a, c) > .012 and p.intersects(q):
                    g = p.intersection(q)
                    if not g.is_empty and g.area > 1e-4:
                        deep = max(deep, 2 * g.area / max(g.length, 1e-6))
        return deep

    def holds(self, xy, r, lo, hi):
        """Whether any of it stands in a round space."""
        c = Point(xy).buffer(r, 8)
        return any(min(b, hi) - max(a, lo) > .02 and p.intersects(c) for a, b, p in self.layers)


def volume(boxes):
    lo = np.min([np.asarray(c) - np.abs(r) @ np.asarray(s) / 2 for c, s, r in boxes], 0) - .3
    hi = np.max([np.asarray(c) + np.abs(r) @ np.asarray(s) / 2 for c, s, r in boxes], 0) + .3
    V = np.zeros(np.ceil((hi - lo) / S).astype(int) + 1, bool)
    n = np.array(V.shape)
    for c, s, r in boxes:
        c, s = np.asarray(c, float), np.asarray(s, float)
        h = np.abs(r) @ s / 2
        a, b = np.maximum(np.floor((c - h - lo) / S).astype(int), 0), np.minimum(np.ceil((c + h - lo) / S).astype(int) + 1, n)
        g = np.stack(np.meshgrid(*(np.arange(p, q) for p, q in zip(a, b)), indexing='ij'), -1) * S + lo + S / 2
        V[tuple(slice(p, k) for p, k in zip(a, b))] |= (np.abs((g - c) @ r) <= s / 2 + (.02, .02, 1e-6)).all(-1)
    return V, lo


def solidify(V, lo, things):
    """The volume with the things in it."""
    V = V.copy()
    for t in things:
        for a, b, p in t.layers:
            if a > t.lo + 2 or t.flat:
                continue
            q = cells(p.buffer(.01))
            i = np.unique(((q - lo[:2]) / S).astype(int), axis=0)
            k0, k1 = int((a - lo[2] + .02) / S), int(np.ceil((b - lo[2]) / S))
            ok = ((i >= 0) & (i < V.shape[:2])).all(1)
            V[i[ok, 0], i[ok, 1], max(k0, 0):k1] = True
    return V


def walk(V):
    """Where a body stands, and the island each such place belongs to (the walk of roomcell/prove.py)."""
    k, n, lift = int(round(BODY / S)), int(round(HEAD / S)), int(round(STEP / S))
    y, x = np.mgrid[-k:k + 1, -k:k + 1]
    fat = ndi.binary_dilation(V, (x * x + y * y <= k * k)[:, :, None])
    top = np.zeros_like(V)
    top[:, :, 1:] = V[:, :, :-1] & ~V[:, :, 1:]
    clear = np.ones_like(V)
    for i in range(k + 2, n):
        q = np.ones_like(V)
        q[:, :, :-i] = ~fat[:, :, i:]
        clear &= q
    ok = top & clear
    ident = np.full(V.shape, -1)
    ident[ok] = np.arange(ok.sum())
    I, J = [], []
    for ax in (0, 1):
        for dz in range(-lift, lift + 1):
            a, b = [slice(None)] * 3, [slice(None)] * 3
            a[ax], b[ax] = slice(0, -1), slice(1, None)
            if dz > 0:
                a[2], b[2] = slice(0, -dz), slice(dz, None)
            elif dz < 0:
                a[2], b[2] = slice(-dz, None), slice(0, dz)
            p, q = ident[tuple(a)], ident[tuple(b)]
            m = (p >= 0) & (q >= 0)
            I.append(p[m])
            J.append(q[m])
    N = int(ok.sum())
    I, J = np.concatenate(I), np.concatenate(J)
    _, lab = connected_components(coo_matrix((np.ones(len(I)), (I, J)), shape=(N, N)), directed=False)
    out = np.full(V.shape, -1)
    out[ok] = lab
    return out


def near(lab, lo, p, r=.5, up=.45):
    c = (np.asarray(p, float) - lo) / S
    k, h = int(np.ceil(r / S)), int(np.ceil(up / S))
    a, b = np.maximum(np.round(c - (k, k, h)).astype(int), 0), np.round(c + (k, k, h)).astype(int) + 1
    w = lab[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
    return set(np.unique(w[w >= 0]).tolist())


def check(record, furnish, solids, pieces=None):
    """(faults [(id, words)], Room). Every fault is one line for whoever furnishes the room."""
    T = pieces or table()
    P = T['pieces']
    rows = furnish['things']
    faults = []
    say = lambda i, w: faults.append((i, w))
    if furnish.get('table') and furnish['table'] != T['digest']:
        say('table', f"written against table {furnish['table']}, and the table is now {T['digest']}: check again and look again")
    ids = [r.get('id') for r in rows]
    for i in {i for i in ids if ids.count(i) > 1}:
        say(i, 'two things have this id')
    for r in rows:
        if r.get('role') not in ROLES:
            say(r['id'], f"`role` is one of {', '.join(ROLES)}")
        if not r.get('put'):
            say(r['id'], 'it has no `put`: a pose with no relation is not taken')
        if not r.get('why') and r.get('role') != 'goods':
            say(r['id'], 'it has no `why`')
        if r.get('role') == 'container' and not (r.get('owner') and r.get('contents')):
            say(r['id'], 'a container wants `owner` and `contents`')
        if r.get('role') == 'goods' and not (r.get('goods') and r.get('owner')):
            say(r['id'], 'goods want `goods` (what kind) and `owner`')
    world = Boxes(solids)
    room, why = lay(record, [r for r in rows if r.get('put')], world, P)
    for i, w in why.items():
        say(i, w)
    for r in rows:
        if r['id'] in room.things:
            r['pose'], r['form'] = room.things[r['id']].pose, room.things[r['id']].piece['form']
        elif r.get('role') == 'goods' and r.get('put'):
            on = r['put'].get('on') or r['put'].get('in')
            if on not in room.things and on not in room.parts:
                say(r['id'], f"its goods are `on` or `in` '{on}', which is no thing and no part")
            elif 'on' in r['put'] and on in room.things and not room.things[on].piece['tops']:
                say(r['id'], f"'{on}' has no top goods lie on")
        else:
            r.pop('pose', None)
    L = {i: Laid(t) for i, t in room.things.items()}
    every = list(L)
    kin = lambda a, b: L[a].t.on == b or L[b].t.on == a
    for n, a in enumerate(every):                      # nothing goes into another thing
        for b in every[n + 1:]:
            if L[a].flat != L[b].flat or kin(a, b):
                continue
            d = L[a].crosses(L[b])
            if d > SKIN:
                say(a, f'it goes {d * 100:.0f} cm into {b}')
    for i, t in L.items():                             # nor into the building
        for a, b, p in t.layers:
            q = p.buffer(-SKIN)
            if q.is_empty:
                continue
            xy = cells(q)
            if t.flat:
                share = world.inside(np.column_stack((xy, np.full(len(xy), b + .04)))).mean()
                if share > .02:
                    say(i, f'{share:.0%} of it is under the building')
                continue
            zs = np.arange(a + .03, max(b - .02, a + .04), .1)
            hit = world.inside(np.array([[x, y, z] for x, y in xy for z in zs]), .005)
            if hit.any():
                say(i, f'the building is in it, {a - t.lo:.1f} to {b - t.lo:.1f} m over its foot')
                break
        if t.t.on is None and t.t.piece['kind'] not in ('hung', 'over'):
            xy = cells(t.layers[0][2])
            down = world.cast(np.column_stack((xy, np.full(len(xy), t.lo + .2))), [0, 0, -1])
            off = np.abs(down - .2)
            if (off > .03).mean() > .1:
                say(i, f'its foot has no level floor under it ({off.max():.2f} m off)')
        elif t.t.on in L:
            top = max(L[t.t.on].t.piece['tops'], key=lambda q: q['z']) if L[t.t.on].t.piece['tops'] else None
            if top is not None:
                over = t.layers[0][2].buffer(-.03).difference(Polygon(L[t.t.on].t.world(top['outline'])).buffer(.01)).area / t.layers[0][2].area
                if over > .12:
                    say(i, f'{over:.0%} of its foot is past the edge of {t.t.on}')
    lids = {i: (t.hi, t.hi + t.t.piece['lid'], t.plan.buffer(-.05)) for i, t in L.items() if t.t.piece.get('lid')}
    for i, (a, b, p) in lids.items():                  # a lid swings clear
        for j, o in L.items():
            if j != i and any(min(d, b) - max(c, a + .02) > .02 and q.intersects(p) for c, d, q in o.layers):
                say(i, f'its lid cannot open: {j} is over it')
        xy = cells(p)
        if world.inside(np.array([[x, y, z] for x, y in xy for z in np.arange(a + .05, b, .1)]), .005).any():
            say(i, 'its lid cannot open: the building is over it')
    # the ways: from the door to every use of the room and to whoever stands at a thing
    V, lo = volume(solids)
    lab = walk(solidify(V, lo, L.values()))
    bare = walk(V)
    doors = [p for k, p in room.parts.items() if k.startswith('door-')]
    arrive = [d['arrival'][:3] for d in record.get('doors') or [dict(arrival=record['arrival'])]]
    for d, a in zip(doors, arrive):                    # the door and the step in from it
        way = LineString([d['at'][:2], a[:2]]).buffer(.45, cap_style='flat')
        for i, t in L.items():
            if not t.flat and t.lo < a[2] + HEADWAY - .05 and t.hi > a[2] + .02 and t.plan.intersects(way):
                say(i, 'it stands in the way in from a door')
    home = set.intersection(*(near(lab, lo, p, .4) for p in arrive)) if arrive else set()
    first = set.intersection(*(near(bare, lo, p, .4) for p in arrive)) if arrive else set()
    if not home:
        say('room', 'someone who comes in cannot go further, or its doors no longer join')
    else:
        filled = {r['put'].get('fills') for r in rows if r.get('put')}
        for k, p in (record.get('checks') or {}).items():
            if near(bare, lo, p, .45) & first and not near(lab, lo, p, .55 if k in filled else .45) & home:
                say(k, 'it can no longer be walked to')
        for u in record.get('uses') or []:
            r = max(min(u['size']) / 2, .6)
            if near(bare, lo, u['at'], r) & first and not near(lab, lo, u['at'], r) & home:
                say(u['use'], 'no way to this part of the room is left')
    for i, t in L.items():
        k = t.t.piece
        spots = [t.t] if 'use' in k or 'enter' in k else []
        for o in spots:
            z = o.pose[2]
            base = L[o.on] if o.on in L else None      # what stands on a table is used from the table's front
            if base is not None:
                z = base.t.pose[2]
            ok, words = [], []
            for e in k.get('enter') or k.get('use'):
                xy = o.world(e['stand'])
                if base is not None or o.on:
                    v = o.way(e['side'])
                    ref = base.plan if base is not None else t.plan
                    g = np.array(ref.exterior.coords if ref.geom_type == 'Polygon' else shapely.convex_hull(ref).exterior.coords)
                    c = o.middle()
                    xy = c + v * (float((g @ v).max()) - float(c @ v) + .36)
                    z = room.part(o.on)['at'][2] if base is None else z
                by = next((j for j, q in L.items() if j != i and not q.flat and q.holds(xy, STAND if k['kind'] != 'seat' else .2, z + .3, z + 1.7) and q.t.piece['kind'] != 'seat'), None)
                if by is None and world.inside([[xy[0] + dx, xy[1] + dy, z + h] for dx in (-.2, 0, .2) for dy in (-.2, 0, .2) for h in (.4, .9, 1.4)]).any():
                    by = 'the building'
                if by is None and home and not near(lab, lo, [*xy, z], .45) & home:
                    by = 'no way'
                (words if by else ok).append(f"{e['side']}: {by}")
            if k['kind'] == 'table' and any(L[j].t.piece['kind'] == 'seat' and (L[j].t.row.get('put') or {}).get('at') == i for j in L):
                continue                               # people sit at it
            if 'enter' in k and not ok or 'use' in k and words:
                what = {'bed': 'nobody can lie down in it', 'seat': 'nobody can sit on it'}.get(k['kind'], 'nobody can stand at it')
                say(i, f"{what} ({'; '.join(words)})")
    # what hangs, and the light
    for i, t in L.items():
        if t.t.piece['kind'] in ('hung', 'over'):
            for l in record.get('lights') or []:
                if l['kind'] == 'daylight' and t.lo < l['at'][2] + .3 and t.hi > l['at'][2] - .3 and t.plan.distance(Point(l['at'][:2])) < .25:
                    say(i, 'it covers a window')
    lit = [np.array([*t.t.middle(), t.lo + .3]) for t in L.values() if t.t.piece.get('light')]
    for u in record.get('uses') or []:
        p = np.array(u['at'], float) + (0, 0, 1.)
        n = sum(np.linalg.norm(p - l['at']) < l['radius'] for l in record.get('lights') or []) + sum(np.linalg.norm(p - q) < REACH for q in lit)
        if n > MOST:
            say(u['use'], f'{n} lights reach it and the game shows {MOST}')
    # what the room is for
    served = {n for r in rows for n in r.get('serves') or []}
    for n in record.get('serves') or []:
        if n not in served:
            say(n, 'no thing serves this need of the programme')
    beds = {r['put'].get('fills'): r for r in rows if r.get('put') and r.get('role') == 'bed'}
    for q in record.get('reserves') or []:
        if q['role'] in ('berth', 'watch bunk') and not q.get('built') and q['id'] not in beds:
            say(q['id'], f"no bed fills it{', and ' + str(q['sleeper']) + ' sleeps there' if q.get('sleeper') else ''}")
    for r in furnish.get('left_free') or []:
        at = r.get('at')
        if at not in room.parts and at not in room.things:
            say(r['id'], f"it is left free at '{at}', which is no part and no thing")
    return faults, room


def plan(room, record, path, px=90):
    """A drawing of each floor from above: the building, the things by name, where people stand."""
    from PIL import Image, ImageDraw
    W = room.world
    L = {i: Laid(t) for i, t in room.things.items()}
    x0, y0 = np.array(record['bounds']['lo'][:2]) if 'bounds' in record else (W.c - W.h).min(0)[:2]
    x1, y1 = np.array(record['bounds']['hi'][:2]) if 'bounds' in record else (W.c + W.h).max(0)[:2]
    floors = sorted({round(p['at'][2], 1) for p in room.parts.values()})
    floors = [z for i, z in enumerate(floors) if not i or z - floors[i - 1] > 2]
    w, h = int((x1 - x0) * px), int((y1 - y0) * px)
    im = Image.new('RGB', (w * len(floors) + 12 * (len(floors) - 1), h), (24, 24, 26))
    dr = ImageDraw.Draw(im)
    tone = dict(bed=(120, 150, 200), seat=(196, 160, 96), table=(170, 122, 72), station=(200, 90, 70), container=(150, 96, 150), shelf=(130, 100, 70), store=(140, 130, 90), hearth=(210, 90, 40), rug=(96, 110, 84), hung=(90, 160, 140), over=(200, 200, 110), small=(180, 140, 120))
    for f, z in enumerate(floors):
        gx, gy = np.meshgrid(np.linspace(x0, x1, w // 3), np.linspace(y1, y0, h // 3))
        q = np.column_stack((gx.ravel(), gy.ravel()))
        wall = W.inside(np.column_stack((q, np.full(len(q), z + 1.1)))).reshape(gx.shape)
        low = W.inside(np.column_stack((q, np.full(len(q), z + .35)))).reshape(gx.shape)
        a = np.full((*gx.shape, 3), 236, np.uint8)
        a[low] = (190, 180, 165)
        a[wall] = (92, 86, 82)
        o = f * (w + 12)
        im.paste(Image.fromarray(a).resize((w, h), Image.NEAREST), (o, 0))
        at = lambda p: (o + (p[0] - x0) * px, (y1 - p[1]) * px)
        for i, t in sorted(L.items(), key=lambda k: (not k[1].flat, k[1].lo)):
            if not z - .3 < t.t.pose[2] < z + 2.6:
                continue
            for g in getattr(t.plan, 'geoms', [t.plan]):
                dr.polygon([at(p) for p in g.exterior.coords], fill=None if t.t.piece['kind'] == 'over' else tone[t.t.piece['kind']], outline=(20, 20, 20))
            m = t.t.middle()
            v = t.t.way(t.t.piece['front']) * .22
            dr.line([at(m), at(m + v)], fill=(20, 20, 20), width=2)
            for e in t.t.piece.get('enter') or t.t.piece.get('use') or []:
                c = at(t.t.world(e['stand']))
                dr.ellipse([c[0] - 4, c[1] - 4, c[0] + 4, c[1] + 4], outline=(200, 40, 40))
        for i, t in L.items():
            if z - .3 < t.t.pose[2] < z + 2.6:
                x, y = at(t.t.middle())
                b = dr.textbbox((x, y), i, anchor='mm')
                dr.rectangle([b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1], fill=(250, 250, 240))
                dr.text((x, y), i, fill=(10, 10, 10), anchor='mm')
    im.save(path)


def shapes(room):
    """Every thing as plain upright blocks, for a renderer: [(id, kind, outline in the room, low, high)]."""
    return [(i, t.piece['kind'], o, a, b) for i, t in room.things.items() for a, b, outs in t.layers() for o in outs]


def main(argv):
    t0 = time.time()
    d = Path(argv[0])
    record, furnish = json.loads((d / 'room.json').read_text()), json.loads((d / 'furnish.json').read_text())
    faults, room = check(record, furnish, read_solids(d / 'solids.json'))
    furnish['table'] = table()['digest']
    head = {k: v for k, v in furnish.items() if k not in ('things', 'left_free')}
    (d / 'furnish.json').write_text('{' + json.dumps(head)[1:-1] + ',\n "things": [\n' + ',\n'.join('  ' + json.dumps(r) for r in furnish['things']) + '\n ],\n "left_free": ' + json.dumps(furnish.get('left_free') or []) + '}\n')
    if '--plan' in argv:
        plan(room, record, argv[argv.index('--plan') + 1])
    for i, w in faults:
        print(f'{i}: {w}')
    print(f"{record.get('shell') or d.name}: {len(room.things)} things stand, {len(faults)} faults, {time.time() - t0:.1f} s")
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
