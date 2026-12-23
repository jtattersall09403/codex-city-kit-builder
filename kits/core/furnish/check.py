"""python kits/core/furnish/check.py ROOM_FOLDER [--plan OUT.png]   Read room.json, furnish.json and solids.json, work out every pose, say every fault.

Takes one to three seconds a room. It writes the poses it worked out back into furnish.json. `check(record, furnish, solids)` is the same for a
caller that has the room in hand; `write_solids` makes solids.json from rows of (middle, size, turn matrix), which is what roomcell.prove.boxes gives.

It proves with outlines, which are drawn one to four centimetres outside the pieces. The real shapes are proved once more in skyrim-argonia.
"""
import json, sys, time
from math import cos, sin
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import shapely
from shapely.geometry import LineString, Point, Polygon
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lite import fire as Fire                          # noqa: E402
if __package__:
    from .put import HEADWAY, Boxes, Drawn, lay, table, turned
else:
    from furnish.put import HEADWAY, Boxes, Drawn, lay, table, turned

CELL = .05                                             # the floor is read this fine
WIDE, SLIM = .507, .30                                 # half the width kept open to walk, and the least where the bare room itself has no more
WORK = .457                                            # half the room of someone working at a thing: 0.91 across, as docs/rooms-for-furnishing.md has it
STAND, STAND_DEEP = .215, .172                          # and of someone getting onto a seat or a bed: half as wide, half as deep
SKIN = .025                                            # outlines are drawn outside: this deep a crossing is a touch
MOST = 6                                               # lights reaching one spot, the room's own and the furnishing's
REACH = 3.7                                            # how far a hung or standing lantern lights
ROLES = ('bed', 'seat', 'table', 'station', 'container', 'store', 'light', 'dressing', 'goods')


def write_solids(path, boxes):
    Path(path).write_text(json.dumps([[*np.round(c, 4).tolist(), *np.round(s, 4).tolist(), *np.round(np.asarray(R), 5).ravel().tolist()] for c, s, R in boxes], separators=(',', ':')))


def write_room(folder, room):
    """What the check reads of a roomcell room beside room.json: its solids, and its drawn triangles (shell.npy, never committed)."""
    from roomcell.prove import boxes
    folder, out = Path(folder), []
    write_solids(folder / 'solids.json', boxes(room))
    for key, x, y, z, a in room.items:
        c, s = cos(a), sin(a)
        for faces in room.pieces[key].tri.values():
            out.append(np.array([t[0] for t in faces], float).reshape(-1, 3) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + (x, y, z))
    np.save(folder / 'shell.npy', np.concatenate(out).reshape(-1, 3, 3).astype('f4'))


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


def storeys(heights):
    """The floors among the heights of a room's parts. A shelf between two floors is neither, and hides neither."""
    out = []
    for z in heights:
        if not out or z - out[-1] > 2:
            out.append(z)
    return out


class Floors:
    """The open floor of each storey as a walker's width passes through it, bare and with things on it. A way up or down is not
    walked here: each storey is entered where the bare room has its own spots joined."""

    def __init__(self, room, spots):
        W, self.lo = room.world, None
        z = sorted({round(p['at'][2], 1) for p in room.parts.values()})
        self.z = storeys(z)
        lo = np.min([p['at'][:2] - np.array(p['size']) / 2 for p in room.parts.values()], 0) - .3
        hi = np.max([p['at'][:2] + np.array(p['size']) / 2 for p in room.parts.values()], 0) + .3
        self.lo = lo
        n = np.ceil((hi - lo) / CELL).astype(int)
        g = np.stack(np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij'), -1).reshape(-1, 2) * CELL + lo + CELL / 2
        self.bare = []
        for q in self.z:
            up = np.array([W.cast(np.column_stack((g, np.full(len(g), q + .3))), [0, 0, -1])])[0]
            ok = np.abs(up - .3) < .12
            for h in (.35, .6, .9, 1.2, 1.5, 1.8):
                ok[ok] = ~W.inside(np.column_stack((g[ok], np.full(ok.sum(), q + h))))
            self.bare.append(ok.reshape(n))
        self.spots = spots
        self.first = self.maps(())
        self.home = [self.start(i, self.first[i]) for i in range(len(self.z))]

    def maps(self, things):
        out = []
        for q, m in zip(self.z, self.bare):
            m = m.copy()
            for t in things:
                if t.flat:
                    continue
                for a, b, p in t.layers:
                    if b > q + .08 and a < q + 1.8:
                        i = ((cells(p, CELL / 2) - self.lo) / CELL).astype(int)
                        i = i[((i >= 0) & (i < m.shape)).all(1)]
                        m[i[:, 0], i[:, 1]] = False
            far = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * CELL
            out.append([ndi.label(far >= w)[0] for w in (WIDE, SLIM)])
        return out

    def floor(self, p):
        return int(np.argmin([abs(p[2] - q) for q in self.z]))

    def at(self, lab, p, r=.45):
        """The open floor's part nearest a spot, within a step or two of it; 0 where there is none."""
        c = (np.asarray(p[:2], float) - self.lo) / CELL
        k = int(np.ceil(r / CELL))
        a = np.maximum(np.floor(c - k).astype(int), 0)
        w = lab[a[0]:int(c[0]) + k + 1, a[1]:int(c[1]) + k + 1]
        i = np.argwhere(w > 0)
        if not len(i):
            return 0
        d = np.linalg.norm(i + a + .5 - c, axis=1)
        return int(w[tuple(i[d.argmin()])]) if d.min() <= k + 1 else 0

    def start(self, i, labs):
        """The spots of a storey that the bare room joins, for a wide walker and for a slim one: the way in's, or the most."""
        out = []
        for lab in labs:
            got = {k: self.at(lab, p, r) for k, (p, r) in self.spots.items() if self.floor(p) == i}
            v = got.get('the room') or max((q for q in got.values() if q), key=list(got.values()).count, default=0)
            out.append({k for k, q in got.items() if q and q == v})
        return out

    def lost(self, things):
        """({spot: its storey} that the things shut off, the maps with them)."""
        now, out = self.maps(things), []
        for i, labs in enumerate(now):
            for wide in (0, 1):
                keep = self.home[i][wide] - (self.home[i][0] if wide else set())
                if not keep:
                    continue
                got = {k: self.at(labs[wide], *self.spots[k]) for k in self.home[i][0] | keep}
                v = got.get('the room') or max((q for q in got.values() if q), key=list(got.values()).count, default=0)
                out += [k for k in self.spots if k in keep and (not got[k] or got[k] != v)]
        return out, now

    def reaches(self, now, p, r):
        """Whether whoever stands at a spot can come to it, with the width the storey has."""
        i = self.floor(p)
        for wide in (0, 1):
            k = 'the room' if 'the room' in self.home[i][wide] else next(iter(sorted(self.home[i][wide])), None)
            bare = 0 if k is None else self.at(self.first[i][wide], p, r)
            if not bare or bare != self.at(self.first[i][wide], *self.spots[k]):        # the bare room is not joined there at this width either
                continue
            v = self.at(now[i][wide], p, r)
            return bool(v) and v == self.at(now[i][wide], *self.spots[k])
        return True


def check(record, furnish, solids, pieces=None, drawn=None):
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
    world = Boxes(solids) if drawn is None else Drawn(drawn, solids)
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
                if share > .05:
                    say(i, f'{share:.0%} of it is under the building')
                continue
            zs = np.arange(a + .03, max(b - .02, a + .04), .1)
            zs = zs[(zs < t.hi - .35) | (t.t.piece['kind'] != 'over')]        # it is tied to a beam, and a fire's logs are round a pot's foot
            zs = zs[(zs > t.lo + .12) | (t.t.on not in room.parts)]
            if not len(zs):
                continue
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
            fit = L[t.t.on].t.piece.get('bears')
            if fit is not None and t.t.row['piece'] not in fit:
                other = [w for w, q in room.pieces.items() if t.t.row['piece'] in q.get('bears', ())]
                say(i, f"it does not stand level on a {L[t.t.on].t.row['piece']}{': it does on a ' + ' or a '.join(other) if other else ''}")
            top = max(L[t.t.on].t.piece['tops'], key=lambda q: q['z']) if L[t.t.on].t.piece['tops'] else None
            if top is not None:
                over = t.layers[0][2].buffer(-.03).difference(Polygon(L[t.t.on].t.world(top['outline'])).buffer(.01)).area / t.layers[0][2].area
                if over > .12:
                    say(i, f'{over:.0%} of its foot is past the edge of {t.t.on}')
    for f in record.get('fires') or []:                # nothing hangs or stands in a flame
        x, y, z = f['at']
        c = Point(x, y)
        r = .22 if f['kind'] == 'candle' else f.get('width', .6) / 2 + .15
        x, y = (f.get('light_at') or f['at'])[:2]      # a flame in a niche wants the air before it too
        way = LineString([c, (x, y)]).buffer(r) if c.distance(Point(x, y)) > .01 else c.buffer(r)
        for i, t in L.items():
            if t.t.piece['kind'] in ('station', 'hearth') or (t.t.on or '').startswith('light'):
                continue
            if any(b > z - .02 and a < z + (.55 if f['kind'] == 'candle' else 1.1) and p.intersects(way) for a, b, p in t.layers):
                say(i, f"it is in the flame of {f['id']}")
    for q in record.get('reserves') or []:             # nor before shelves built into a wall: they are looked at and reached into
        if q['role'] == 'top' and str(q.get('id')).startswith('shelf'):
            (x, y, z, a), (w, d) = q['position'], q['extent'][:2]
            front = Polygon(turned([(-w / 2 + .1, 0), (w / 2 - .1, 0), (w / 2 - .1, d / 2 + .45), (-w / 2 + .1, d / 2 + .45)], a) + [x, y])
            for i, t in L.items():
                if any(b > z + 1.1 and a < z + 1.8 and p.intersects(front) for a, b, p in t.layers):
                    say(i, f"it is before {q['id']}, which nobody could reach")
    lids = {i: (t.hi, t.hi + t.t.piece['lid'], t.plan.buffer(-.05)) for i, t in L.items() if t.t.piece.get('lid')}
    for i, (a, b, p) in lids.items():                  # a lid swings clear
        for j, o in L.items():
            if j != i and any(min(d, b) - max(c, a + .02) > .02 and q.intersects(p) for c, d, q in o.layers):
                say(i, f'its lid cannot open: {j} is over it')
        xy = cells(p)
        if world.inside(np.array([[x, y, z] for x, y in xy for z in np.arange(a + .05, b, .1)]), .005).any():
            say(i, 'its lid cannot open: the building is over it')
    # the ways: from the door to every use of the room and to whoever stands at a thing
    doors = [p for k, p in room.parts.items() if k.startswith('door-')]
    arrive = [d['arrival'][:3] for d in record.get('doors') or [dict(arrival=record['arrival'])]]
    for d, a in zip(doors, arrive):                    # the door and the step in from it
        way = LineString([d['at'][:2], a[:2]]).buffer(.45, cap_style='flat')
        for i, t in L.items():
            if not t.flat and t.lo < a[2] + HEADWAY - .05 and t.hi > a[2] + .02 and t.plan.intersects(way):
                say(i, 'it stands in the way in from a door')
    filled = {r['put'].get('fills') for r in rows if r.get('put')}
    spots = {'the room': (arrive[0], .45), **{f'door {n + 2}': (a, .45) for n, a in enumerate(arrive[1:])},
             **{k: (p, .55 if k in filled else .45) for k, p in (record.get('checks') or {}).items()},
             **{q.get('id') or q['role']: (q['position'], .45) for q in record.get('reserves') or [] if q['role'] == 'wake'},
             **{u['use']: (u['at'], max(min(u['size']) / 2, .6)) for u in record.get('uses') or []}}
    sat = [t for t in L.values() if t.t.piece['kind'] == 'seat']                 # where a seat stands is come to as a seat, below
    stations = {q.get('id') for q in record.get('reserves') or [] if q['role'].endswith('station')}
    spots = {k: v for k, v in spots.items() if k not in stations or not any(t.plan.distance(Point(v[0][:2])) < .3 for t in sat)}
    floors = Floors(room, spots)
    solid = [t for t in L.values() if t.lo < t.t.pose[2] + 1.9]
    lost, now = floors.lost(solid)
    if lost:                                           # said of the thing in the way, where one is
        found = False
        for i, t in L.items():
            if t.flat or t.t.on in L:
                continue
            freed = [k for k in lost if k not in floors.lost([q for q in solid if q is not t and q.t.on != i])[0]]
            if freed:
                found = True
                say(i, f"with it there no way 1.0 m wide is left to {', '.join(freed)}")
        if not found:
            say('room', f"furniture leaves no way 1.0 m wide to {', '.join(lost)}")
    for i, t in L.items():
        k, o = t.t.piece, t.t
        works = 'use' in k and not any(q.t.piece['kind'] == 'seat' and (q.t.row.get('put') or {}).get('at') == i for q in L.values())      # else people sit at it
        if not works and 'enter' not in k:
            continue
        base = L.get(o.on)                             # what stands on a table is used from the table's front
        z = base.t.pose[2] if base else room.part(o.on)['at'][2] if o.on else o.pose[2]
        r = WORK if works else STAND
        ok, words = [], []
        for e in k.get('enter') or k.get('use'):
            v, c = o.way(e['side']), o.middle()
            ref = (base or t).plan
            g = np.concatenate([np.array(q.exterior.coords) for q in getattr(ref, 'geoms', [ref])])
            xy = c + v * (float((g @ v).max() - c @ v) + (WORK + .05 if works else .36))
            a, first = np.arctan2(v[1], v[0]), None
            rx = r if works else STAND_DEEP
            if not works:                              # beside its own marker, where whoever uses it gets on
                xy = o.world(e['stand'])
            for off in (0, .12, -.12, .24, -.24) if k['kind'] in ('container', 'shelf') else (0,):       # a chest is opened from before it, not from its very middle
                body = Polygon(turned([(-rx, -r), (rx, -r), (rx, r), (-rx, r)], a) + xy + off * np.array([-v[1], v[0]]))
                by = next((j for j, q in L.items() if j not in (i, o.on) and not q.flat and q.t.piece['kind'] != ('seat' if works else 0)
                           and any(min(h, z + 1.8) - max(l, z + .1) > .02 and p.intersects(body) for l, h, p in q.layers)), None)
                if by is None:
                    xs = cells(body.buffer(-.02), .1)
                    if world.inside(np.array([[x, y, z + h] for x, y in xs for h in (.1, .4, .7, 1., 1.3, 1.6, 1.78)])).any():
                        by = 'the building'
                if by is None and not lost and not floors.reaches(now, [*xy, z], .45):
                    by = 'no way'
                first = first or by
                if by is None:
                    break
            by = by and first
            (words if by else ok).append(f"{e['side']}: {by}")
        if 'enter' in k and not ok or works and words:
            what = {'bed': 'nobody can lie down in it', 'seat': 'nobody can sit on it'}.get(k['kind'], 'nobody has the 0.91 m to stand at it')
            say(i, f"{what} ({'; '.join(words)})")
    # what hangs, and the light
    for i, t in L.items():
        if t.t.piece['kind'] in ('hung', 'over'):
            for l in record.get('lights') or []:
                if l['kind'] == 'daylight' and t.lo < l['at'][2] + .3 and t.hi > l['at'][2] - .3 and t.plan.distance(Point(l['at'][:2])) < .25:
                    say(i, 'it covers a window')
            for w in (record.get('windows') or []) if t.t.piece['kind'] == 'hung' else []:      # the whole opening, where the room says how big it is
                c, h = np.array(w['at']), np.array(w['size']) / 2
                u = np.array([np.cos(w['yaw']), np.sin(w['yaw'])]) * (h[0] - .04)
                if t.lo < c[2] + h[1] - .04 and t.hi > c[2] - h[1] + .04 and t.plan.intersects(LineString([c[:2] - u, c[:2] + u]).buffer(.25, cap_style='flat')) and (i, 'it covers a window') not in faults:
                    say(i, 'it covers a window')
    lit = [np.array([*t.t.middle(), t.lo + .3]) for t in L.values() if t.t.piece.get('light')]
    for u in record.get('uses') or []:
        p = np.array(u['at'], float) + (0, 0, 1.)
        n = sum(np.linalg.norm(p - l['at']) < l['radius'] for l in [*(record.get('lights') or []), *Fire.lights(record.get('fires') or [])]) + sum(np.linalg.norm(p - q) < REACH for q in lit)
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
    floors = storeys(floors)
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
    shell = d / 'shell.npy'
    faults, room = check(record, furnish, read_solids(d / 'solids.json'), drawn=np.load(shell) if shell.exists() else None)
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
