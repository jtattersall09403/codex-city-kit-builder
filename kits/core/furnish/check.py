"""python kits/core/furnish/check.py ROOM_FOLDER [--plan OUT.png]   Read room.json, furnish.json and solids.json, work out every pose, say every fault.

Takes one to three seconds a room. It writes the poses it worked out back into furnish.json. `check(record, furnish, solids)` is the same for a
caller that has the room in hand; `write_solids` makes solids.json from rows of (middle, size, turn matrix), which is what roomcell.prove.boxes gives.

It proves with outlines, which are drawn one to four centimetres outside the pieces. The real shapes are proved once more in skyrim-argonia.
"""
import json
import math, re, sys, time
from math import cos, sin
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import shapely
from shapely.geometry import LineString, Point, Polygon
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lite import fire
if __package__:
    from .put import BARE, HEADWAY, ROWS, SIDE, Boxes, Drawn, backed, lay, table, turned
else:
    from furnish.put import BARE, HEADWAY, ROWS, SIDE, Boxes, Drawn, backed, lay, table, turned

KINDS = fire.KINDS
CELL = .05                                             # the floor is read this fine
WIDE, WALK, SLIM = .507, .46, .30                      # half the width kept open to walk; what the game's own walker needs, where a door or an arch gives no more; the least where the bare room has less still
WORK = .457                                            # half the room of someone working at a thing: 0.91 across, as docs/rooms-for-furnishing.md has it
TALL = 1.83                                            # how tall a walker is
RISE = .30                                             # a person steps up this much and no more: more is a climb, and nobody climbs to bed
STAND, STAND_DEEP = .215, .172                          # and of someone getting onto a seat or a bed: half as wide, half as deep
STEP, CLEAR = .857, .61                               # a door's walk-through point is this far in from it, and the game's rooms are judged with this much clear all round it
LEAF = 1.48                                            # how wide a door's leaf is with its frame: nobody gets onto a thing or opens one where it would swing
SKIN = .025                                            # outlines are drawn outside: this deep a crossing is a touch
MOST = 6                                               # lights reaching one spot, the room's own and the furnishing's
HIDES = .06                                             # the most of a hung thing's face that another may hang before
REACH = 3.7                                            # how far a hung or standing lantern lights
BLANK = 2.4                                            # a wall longer than this with nothing on it at eye height is what a stranger calls blank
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


def read_record(folder):
    """room.json, with the windows of windows.json beside it where the room itself does not say where its glass is."""
    r = json.loads((Path(folder) / 'room.json').read_text(encoding='utf-8'))
    w = Path(folder) / 'windows.json'
    return dict(r, windows=json.loads(w.read_text(encoding='utf-8'))) if 'windows' not in r and w.is_file() else r


def before(a, b):
    """The share of the smaller one's face that two hung things on one wall hide of each other."""
    d, e = a.t.way(a.t.piece['front']), b.t.way(b.t.piece['front'])
    if a.lo > b.hi or b.lo > a.hi or float(d @ e) < .97:
        return 0.
    s, q = np.array([-d[1], d[0]]), []
    for l in (a, b):
        p = np.concatenate([o for _, _, outs in l.t.layers() for o in outs])
        q.append(((p @ s).min(), (p @ s).max(), (p @ d).min(), (p @ d).max(), l.lo, l.hi))
    f, g = q
    if abs(f[2] - g[2]) > .25:                             # another wall behind it
        return 0.
    wide, high = min(f[1], g[1]) - max(f[0], g[0]), min(f[5], g[5]) - max(f[4], g[4])
    return 0. if min(wide, high) < .04 else wide * high / min((x[1] - x[0]) * (x[5] - x[4]) for x in q)


def cells(poly, step=.05):
    x0, y0, x1, y1 = poly.bounds
    x, y = np.meshgrid(np.arange(x0 + step / 2, x1 + step / 2, step), np.arange(y0 + step / 2, y1 + step / 2, step))
    q = np.column_stack((x.ravel(), y.ravel()))
    q = q[shapely.contains_xy(poly, q[:, 0], q[:, 1])]
    return q if len(q) else np.array([poly.representative_point().coords[0]])


def lamps(record):
    """What lights the room before it is furnished, as `kind`, `at` and `radius`: its `lights`, and its `fires` that give light. A room built for
    the renderer gives a light's `position`, and a `direction` where it is daylight, and no reach: it counts as reaching as far as a lantern. A small
    cool light behind a pane is daylight too, and a glow of a few watts reaches as much less far as it is weaker."""
    out = []
    for l in record.get('lights') or []:
        if 'at' not in l:
            red, _, blue = l.get('color', [1, 1, 0])
            l = dict(kind='daylight' if 'direction' in l or blue > red else 'lamp', at=l['position'], radius=REACH * min(1, (l.get('watts', 56) / 56) ** .5))
        out.append(l)
    return out + [dict(kind=f['kind'], at=f.get('light_at') or f['at'], radius=KINDS[f['kind']].get('reach', REACH)) for f in record.get('fires') or [] if f.get('light') and f['kind'] in KINDS]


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


def storeys(room):
    """The height of each floor: the zones say it. Parts alone do not: a lamp half way up a wall would join two floors into one."""
    zones = room.record.get('zones') or []
    z = sorted({round(float(q['lo'][2]), 1) for q in zones} if zones else {round(p['at'][2], 1) for p in room.parts.values() if p.get('role') != 'light'})
    out = []
    for q in z:                                        # a step within a floor is the same floor
        if not out or q - out[-1] > 2:
            out.append(q)
    return out


class Floors:
    """The open floor of each storey as a walker's width passes through it, bare and with things on it. A way up or down is not
    walked here: each storey is entered where the bare room has its own spots joined."""

    def __init__(self, room, spots, meant=()):
        """`meant`: what stands on the spots the builder reserved for it. The width such a thing leaves is the width the room was built with."""
        W, self.lo = room.world, None
        self.world, self.rises = W, {}
        z = sorted({round(p['at'][2], 1) for p in room.parts.values() if p.get('role') != 'light'})
        self.z = []
        for q in z:                                    # a landing, a dais and a sunk ring are floors of their own; a rug's or a step's height is not
            if not self.z or q - self.z[-1] > .35:
                self.z.append(q)
        lo = np.min([p['at'][:2] - np.array(p['size']) / 2 for p in room.parts.values()], 0) - .3
        hi = np.max([p['at'][:2] + np.array(p['size']) / 2 for p in room.parts.values()], 0) + .3
        self.lo = lo
        n = np.ceil((hi - lo) / CELL).astype(int)
        g = np.stack(np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij'), -1).reshape(-1, 2) * CELL + lo + CELL / 2
        self.bare = []
        for q in self.z:
            up = np.array([W.cast(np.column_stack((g, np.full(len(g), q + .3))), [0, 0, -1])])[0]
            ok = np.abs(up - .3) < .12
            ok &= W.cast(np.column_stack((g, np.full(len(g), q + .3))), [0, 0, 1]) > TALL - .3       # under the steps of an arch he does not pass
            for h in (.35, .6, .9, 1.2, 1.5, 1.8):
                ok[ok] = ~W.inside(np.column_stack((g[ok], np.full(ok.sum(), q + h))))
            self.bare.append(ok.reshape(n))
        self.spots, self.seen = spots, {}
        self.first = [w[:1] + b[1:] for w, b in zip(self.maps(meant), self.maps(()))]
        self.home = [self.start(i, self.first[i]) for i in range(len(self.z))]
        self.narrow = sorted(set().union(*(g for i, m in enumerate(self.maps(())) for g in self.start(i, m)[0])) - set().union(*(g for h in self.home for g in h[0])))

    def stepped(self, p):
        """Whether whoever stands here came by steps he can take: a dais or a plinth is a floor of its own, and one with no step up to it is walked
        by nobody. Read from the building's own heights, each cell to the next by no more than RISE. A storey is left to its stair."""
        i, W = self.floor(p), self.world
        near = [j for j in range(len(self.z)) if RISE < self.z[i] - self.z[j] < 1.3 and self.bare[j].sum() * CELL ** 2 > 1]
        if not near or i == self.floor(self.spots['the room'][0]):
            return True
        if i not in self.rises:
            n = self.bare[i].shape
            top = self.z[i]
            g = np.stack(np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij'), -1).reshape(-1, 2) * CELL + self.lo + CELL / 2
            h = top + 1. - W.cast(np.column_stack((g, np.full(len(g), top + 1.))), [0, 0, -1])
            ok = h > min(self.z[j] for j in near) - .2
            for up in (.35, .9, 1.5):
                ok[ok] = ~W.inside(np.column_stack((g[ok], h[ok] + up)))
            h, ok, k = h.reshape(n), ok.reshape(n), np.arange(len(g)).reshape(n)
            pairs = [(k[:-1][m], k[1:][m]) for m in [ok[:-1] & ok[1:] & (abs(np.diff(h, axis=0)) <= RISE)]]
            pairs += [(k[:, :-1][m], k[:, 1:][m]) for m in [ok[:, :-1] & ok[:, 1:] & (abs(np.diff(h, axis=1)) <= RISE)]]
            u, v = (np.concatenate(q) for q in zip(*pairs))
            _, part = connected_components(coo_matrix((np.ones(len(u)), (u, v)), shape=(len(g),) * 2), directed=False)
            part = np.where(ok, part.reshape(n), -1)
            low = [q for j in near for q, c in zip(*np.unique(part[ok & (abs(h - self.z[j]) < .1)], return_counts=True)) if c * CELL ** 2 > .5]
            self.rises[i] = np.where(np.isin(part, low) & (abs(h - self.z[i]) < .12), 1, 0)
        return bool(self.at(self.rises[i], p, .3))

    def under(self, t, q, shape):
        """The cells of a storey a thing stands on or hangs low over, read once."""
        key = (id(t), q)
        if key not in self.seen:
            got = [np.zeros((0, 2), int)]
            for a, b, p in t.layers if not t.flat else ():
                if b > q + .08 and a < q + 1.8:
                    got.append(((cells(p, CELL / 2) - self.lo) / CELL).astype(int))
            i = np.unique(np.concatenate(got), axis=0)
            self.seen[key] = i[((i >= 0) & (i < shape)).all(1)]
        return self.seen[key]

    def maps(self, things):
        out = []
        for q, m in zip(self.z, self.bare):
            m = m.copy()
            for t in things:
                i = self.under(t, q, m.shape)
                m[i[:, 0], i[:, 1]] = False
            far = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * CELL
            out.append([ndi.label(far >= w)[0] for w in (WIDE, WALK, SLIM)])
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
        """The spots of a storey that the bare room joins, for a wide walker and for a slim one: a set for each part of the storey that is
        joined in itself. Two homes on one storey with a wall between them are two parts, and each is judged by its own ways."""
        out = []
        for lab in labs:
            by = {}
            for k, (p, r) in self.spots.items():
                if self.floor(p) == i and (q := self.at(lab, p, r)):
                    by.setdefault(q, set()).add(k)
            out.append([g for g in by.values() if len(g) > 1 or any(k == 'the room' or k.startswith('door ') for k in g)])
        return out

    @staticmethod
    def main(got):
        """The part most of these spots are in now, the way in's first."""
        return next((q for k, q in got.items() if q and (k == 'the room' or k.startswith('door '))), None) or max((q for q in got.values() if q), key=list(got.values()).count, default=0)

    def lost(self, things):
        """({spot: its storey} that the things shut off, the maps with them)."""
        now, out = self.maps(things), []
        for i, labs in enumerate(now):
            before = set()                             # each spot by the widest way the bare room gives it
            for wide in range(len(labs)):
                for g in self.home[i][wide]:
                    keep = g - before
                    if not keep:
                        continue
                    got = {k: self.at(labs[wide], *self.spots[k]) for k in self.spots if k in g}
                    v = self.main(got)
                    out += [k for k in self.spots if k in keep and (not got[k] or got[k] != v)]
                before |= set().union(*self.home[i][wide])
        return out, now

    def reaches(self, now, p, r):
        """Whether whoever stands at a spot can come to it, with the width that part of the storey has."""
        i = self.floor(p)
        for wide in range(len(self.first[i])):
            b = self.at(self.first[i][wide], p, r)
            g = next((g for g in self.home[i][wide] if any(self.at(self.first[i][wide], *self.spots[k]) == b for k in g)), None) if b else None
            if g is None:
                continue                               # the bare room itself gives no way that wide
            v = self.at(now[i][wide], p, r)
            return bool(v) and v == self.main({k: self.at(now[i][wide], *self.spots[k]) for k in self.spots if k in g})
        return True


# What a player expects to pick up, eat, wear, read or carry off. These are the game's own items, laid as `goods`, never a model of ours.
LOOSE = set(('bottle book bread broom bucket candlestick cheese cleaver coin coins cup dagger dish fish flagon food fruit goblet hammer hide hides ingot jug knife ladle loaf mallet meat mortar mug '
             'needle pail pan pelt pestle plate platter pouch purse quill saw scroll scrolls shears spoon sword tankard tongs tool tools tray vase axe bowl').split())
LAMPS = 'ARGTsoInBowl', 'ARGTsoInFireBowl'               # bronze oil lamps, burning, on a ledge or a stand: nobody takes one for a dish


def loose(record, furnish):
    """Models of ours that read as a thing to pick up: [(id, words)]. `fixed` on a `made` row says what holds it to the building."""
    out = []
    for r in furnish['things']:
        got = LOOSE & set(re.findall(r'[a-z]+', f"{r['id']} {r.get('made')}".lower().split(', tried')[0])) if r.get('made') and not r.get('fixed') else ()
        if got:
            out.append((r['id'], f"a made {sorted(got)[0]} looks like a thing to take and nobody could take it: lay the game's own as `goods`, or say in `fixed` what holds it to the building"))
    for k in sorted({q['mesh'].split('-')[0] for q in record.get('refs') or [] if q.get('mesh')}):
        got = LOOSE & {w.lower() for w in re.findall(r'[A-Z][a-z]+', k)}
        if got and not k.startswith(LAMPS) and k not in (furnish.get('fixed') or {}):
            out.append((k, f"this model of the room is a {sorted(got)[0]} that looks like a thing to take and nobody could take it: lay the game's own as `goods`, or say in the file's `fixed`, under its name, what holds it to the building"))
    return out


def unheld(furnish, words=None):
    """What goods rows speak of that no loose piece shows: [(id, [words])]. Not a fault: nobody will see that word in the room."""
    words = words or json.loads((Path(__file__).parent / 'words.json').read_text())
    none = set(words['none'].split())
    out = []
    for r in furnish['things']:
        if r.get('role') == 'goods':
            said = re.findall('[a-z]+', (r.get('why') or '').lower())
            got = [next((k for k in (w, w[:-1] if w.endswith('s') else w, w[:-2] if w.endswith('es') else w) if k in none), None) for w in said]
            if got := list(dict.fromkeys(k for k in got if k)):
                out.append((r['id'], got))
    return out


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
        if r.get('role') == 'goods':
            if not (r.get('goods') and r.get('owner')):
                say(r['id'], 'goods want `goods` (what kind) and `owner`')
            w, lies = r.get('put') or {}, T.get('goods', {}).get(r.get('goods'))
            how = 'wall' if 'hung' in w else 'floor' if set(ROWS) & set(w) else 'top'
            if 'goods' in T and r.get('goods') and (lies is None or how not in lies):
                say(r['id'], f"no goods of that kind lie there: {dict(top='on a top', floor='on the floor along a wall', wall='on a wall')[how]} go {', '.join(k for k, v in T['goods'].items() if how in v)}")
    faults += loose(record, furnish)
    world = Boxes(solids) if drawn is None else Drawn(drawn, solids)
    room, why = lay(record, [r for r in rows if r.get('put')], world, P)
    for i, w in why.items():
        say(i, w)
    for r in rows:
        if r['id'] in room.things:
            r['pose'] = room.things[r['id']].pose
            if r.get('role') != 'goods':
                r['form'] = room.things[r['id']].piece['form']
        elif r.get('role') == 'goods' and r.get('put') and r['id'] not in why:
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
            zs = zs[(zs > t.lo + .07) | (not t.t.piece.get('run'))]            # goods along a wall are laid one by one, over a hold's battens too
            if not len(zs):
                continue
            hit = world.inside(np.array([[x, y, z] for x, y in xy for z in zs]), .005)
            if hit.any():
                say(i, f'the building is in it, {a - t.lo:.1f} to {b - t.lo:.1f} m over its foot')
                break
        if t.t.on is None and t.t.piece['kind'] not in ('hung', 'over'):
            xy = cells(t.layers[0][2])
            down = world.cast(np.column_stack((xy, np.full(len(xy), t.lo + .2))), [0, 0, -1])
            for q in ((.03, 0), (-.03, 0), (0, .03), (0, -.03)):      # a gap between two boards is no hole
                gap = down > .23
                if gap.any():
                    down[gap] = np.minimum(down[gap], world.cast(np.column_stack((xy[gap] + q, np.full(gap.sum(), t.lo + .2))), [0, 0, -1]))
            off = np.abs(down - .2)
            if (off > (.07 if t.t.piece.get('run') else .03)).mean() > .1:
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
            if t.t.piece['kind'] in ('station', 'hearth') or t.t.piece.get('in_fire') or (t.t.on or '').startswith('light'):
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
        o, v = np.array(d['at'][:2], float), np.array(d['look'], float)
        way = LineString([o, a[:2]]).buffer(.45, cap_style='flat').union(Point(o + v * STEP).buffer(CLEAR))
        for i, t in L.items():
            if not t.flat and t.lo < a[2] + HEADWAY - .05 and t.hi > a[2] + .02 and t.plan.intersects(way):
                say(i, 'it stands in the way in from a door')
    filled = {r['put'].get('fills') or r['put'].get('berth') for r in rows if r.get('put')}
    spots = {'the room': (arrive[0], .45), **{f'door {n + 2}': (a, .45) for n, a in enumerate(arrive[1:])},
             **{k: (p, .55 if k in filled else .45) for k, p in (record.get('checks') or {}).items()},
             **{q.get('id') or q['role']: (q['position'], .45) for q in record.get('reserves') or [] if q['role'] == 'wake'},
             **{u['use']: (u['at'], max(min(u['size']) / 2, .9 if any(math.dist(u['at'][:2], f['at'][:2]) < .3 for f in record.get('fires') or []) else .6))      # a fire is stood before, not in
                for u in record.get('uses') or []}}
    sat = [t for t in L.values() if t.t.piece['kind'] == 'seat']                 # where a seat stands is come to as a seat, below
    held = [np.array(q['position'][:2]) for q in record.get('reserves') or []]       # a check that is itself a reserve's spot, with the seat now on it
    stations = {q.get('id') for q in record.get('reserves') or [] if q['role'].endswith('station')}
    spots = {k: v for k, v in spots.items() if k == 'the room' or k.startswith('door ')
             or k not in stations and not any(np.linalg.norm(q - v[0][:2]) < .1 for q in held)
             or not any(t.plan.distance(Point(v[0][:2])) < .3 for t in sat)}
    solid = [t for t in L.values() if t.lo < t.t.pose[2] + 1.9]
    floors = Floors(room, spots, [t for t in solid if 'fills' in (t.t.row.get('put') or {})])
    room.walked = float(sum((labs[-1] > 0).sum() for labs in floors.first) * CELL ** 2)      # the bare room's floor, less what is hard by a wall
    furnish['narrow'] = floors.narrow                  # come to past a bed on its own built spot, by less than 1.0 m: skyrim-argonia's walk is told
    lost, now = floors.lost(solid)
    if lost:                                           # said of the thing in the way, where one is
        found = False
        for i, t in L.items():
            if t.flat or t.t.on in L:
                continue
            freed = [k for k in lost if k not in floors.lost([q for q in solid if q is not t and q.t.on != i])[0]]
            if freed:
                found = True
                say(i, f"with it there the way is too narrow to {', '.join(freed)}")
        if not found:
            say('room', f"furniture leaves no way 1.0 m wide to {', '.join(lost)}")
    leaves = [(Point(d['at'][:2]).buffer(LEAF), d['at'][2]) for d in doors]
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
            if o.on and not base:                      # in a hearth or on a ledge: used from its edge, not from the pot's
                c0, h0 = room.spot(o.on)
                ref = shapely.unary_union([ref, shapely.box(*(c0[:2] - h0), *(c0[:2] + h0))])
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
                if by is None and any(abs(z - foot) < 1.5 and leaf.intersects(body) for leaf, foot in leaves):      # a loft over a door is not in its swing
                    by = "the door's leaf"
                if by is None:
                    xs = cells(body.buffer(-.02), .1)
                    if world.inside(np.array([[x, y, z + h] for x, y in xs for h in (.1, .4, .7, 1., 1.3, 1.6, 1.78)])).any():
                        by = 'the building'
                if by is None:                         # he stands on the floor the thing stands on
                    low = z + .3 - np.median(world.cast(np.column_stack((xs, np.full(len(xs), z + .3))), [0, 0, -1]))
                    if o.on and not base and z - 1. < low < z:      # a pot in a hearth, a thing on a ledge: used from the floor before it
                        pass
                    elif k['kind'] == 'bed' and 'fills' in (o.row.get('put') or {}) and z - .5 < low < z:      # a berth built up off the floor: he climbs in from below it
                        pass
                    elif abs(low - z) > .15:
                        by = f'the floor there is {abs(z - low):.2f} m {"lower" if low < z else "higher"}'
                    elif not floors.stepped([*xy, z]):
                        by = f'it is up a rise nobody steps, over {RISE:.2f} m'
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
    # what hangs, the light, and the walls
    free = {q.get('at') if not q.get('wall') else (q.get('at'), q['wall']) for q in furnish.get('left_free') or []}
    for i, t in L.items():
        if 'hung' in t.t.row['put']:
            off = backed(world, t.t)
            if off > BARE:
                say(i, f'no wall is behind {off:.0%} of it: an arch, an opening or a corner is there')
        if t.t.piece['kind'] in ('hung', 'over'):
            for l in lamps(record):
                if l['kind'] == 'daylight' and t.lo < l['at'][2] + .3 and t.hi > l['at'][2] - .3 and t.plan.distance(Point(l['at'][:2])) < .25:
                    say(i, 'it covers a window')
            for w in (record.get('windows') or []) if t.t.piece['kind'] == 'hung' else []:      # the whole opening, where the room says how big it is
                c, h = np.array(w['at']), np.array(w['size']) / 2
                u = np.array([np.cos(w['yaw']), np.sin(w['yaw'])]) * (h[0] - .04)
                if t.lo < c[2] + h[1] - .04 and t.hi > c[2] - h[1] + .04 and t.plan.intersects(LineString([c[:2] - u, c[:2] + u]).buffer(w.get('deep', .25), cap_style='flat')) and (i, 'it covers a window') not in faults:
                    say(i, 'it covers a window')
    up = [(i, t) for i, t in L.items() if 'hung' in t.t.row['put']]
    for n, (i, t) in enumerate(up):
        for j, o in up[:n]:
            if before(t, o) > HIDES:
                say(i, f'it hangs before {j}')
    lit = [np.array([*t.t.middle(), t.lo + .3]) for t in L.values() if t.t.piece.get('light')]
    for u in record.get('uses') or []:
        p = np.array(u['at'], float) + (0, 0, 1.)
        n = sum(np.linalg.norm(p - l['at']) < l['radius'] for l in lamps(record)) + sum(np.linalg.norm(p - q) < REACH for q in lit)
        if n > MOST:
            say(u['use'], f'{n} lights reach it and the game shows {MOST}')
        if not any(np.linalg.norm(p - l['at']) < l['radius'] for l in lamps(record) if l['kind'] != 'daylight') and not any(
                np.linalg.norm(p - q) < REACH for q in lit) and u['use'] not in free:
            say(u['use'], 'it is dark at night: no lamp or fire reaches it')
    for part, side, long, height in blank(record, room):
        if (part, side) not in free and part not in free:
            say(part, f'its {side} wall is blank for {long:.1f} m at eye height: hang something, stand something tall there, or say in `left_free` why it is bare')
    # what the room is for
    served = {n for r in rows for n in r.get('serves') or []}
    for n in record.get('serves') or []:
        if n not in served:
            say(n, 'no thing serves this need of the programme')
    beds = {r['put'].get('fills') or r['put'].get('berth'): r for r in rows if r.get('put') and r.get('role') == 'bed'}
    for q in record.get('reserves') or []:
        if q['role'] in ('berth', 'watch bunk') and not q.get('built') and q['id'] not in beds:
            say(q['id'], f"no bed fills it{', and ' + str(q['sleeper']) + ' sleeps there' if q.get('sleeper') else ''}")
        elif q['id'] in beds and 'berth' in beds[q['id']]['put'] and beds[q['id']]['id'] in room.things:
            t = room.things[beds[q['id']]['id']]           # it stands by another wall of the same bay than the drawn spot
            if abs(t.pose[2] - q['position'][2]) > .3 or np.linalg.norm(t.middle() - np.array(q['position'][:2])) > 1.6:
                say(t.row['id'], f"it is not where '{q['id']}' was meant: within 1.6 m of it on the same floor")
    bare = [i for i, t in room.things.items() if t.piece['tops'] and t.piece['kind'] in ('table', 'shelf') and not any(
        (r.get('put') or {}).get('on') == i for r in rows) and i not in {q.get('at') for q in furnish.get('left_free') or []}]
    for i in bare:
        say(i, 'nothing lies on it: give it a `goods` row, or say in `left_free` why it is empty')
    kind = furnish.get('kind', 'home')
    if kind not in FULL:
        say('room', f"`kind` is one of {', '.join(FULL)}")
    n, least, most = fullness(room, kind if kind in FULL else 'home')
    if n < least:
        say('room', f"it is bare: {n:.0f} pieces stand or hang here, and Skyrim has {least:.0f} to {most:.0f} in a {kind} this big: more of what these people own, "
                    'goods along a wall, things hung up')
    for r in furnish.get('left_free') or []:
        at = r.get('at')
        if at not in room.parts and at not in room.things:
            say(r['id'], f"it is left free at '{at}', which is no part and no thing")
    return faults, room


def blank(record, room):
    """(zone, side, length, height) of each stretch of wall longer than BLANK with nothing on it or before it at eye height: no window or door,
    nothing hung, nothing that stands up to the eye."""
    out = []
    windows = [np.array(l['at'][:2]) for l in lamps(record) if l['kind'] == 'daylight']
    for name, p in room.parts.items():
        if not name.startswith('zone:'):
            continue
        spot, half = np.array(p['at'], float), np.array(p['size'], float) / 2
        for side, d in SIDE.items():
            d = np.array(d, float)
            t, L = np.array([d[1], -d[0]]), float(np.abs((d[1], d[0])) @ half)
            us = np.arange(-L + .05, L, .1)
            near = room.stands(d, spot, half, np.array([1.3, 1.6, 1.9]), us)
            ok = near > -1
            if not ok.any():
                continue
            face = room.face(d, spot, half, us, near)
            if face > np.abs(d) @ half + .6:               # it opens into the next part
                continue
            wall = ok & (np.abs(near - face) < .12)
            for w in windows:
                if abs((w - spot[:2]) @ d - face) < .6:
                    wall &= np.abs(us - (w - spot[:2]) @ t) > .5
            for o in room.things.values():
                lo, hi = min(q[0] for q in o.layers()) - spot[2], max(q[1] for q in o.layers()) - spot[2]
                c = o.middle() - spot[:2]
                if hi > 1.2 and lo < 2.2 and face - c @ d < o.half(d) + .5:
                    wall &= np.abs(us - c @ t) > o.half(t) + .15
            n = best = 0
            for w in wall:
                n = n + 1 if w else 0
                best = max(best, n)
            if best * .1 > BLANK:
                out.append((name, side, best * .1, 1.6))
    return out


# Pieces of furniture, stores, rugs and hangings to a square metre of the floor people walk, the fewest and the most, by kind of room: measured in
# Skyrim's own rooms (docs/furnish-while-building.md has the counts). A big home is thinner than a small one.
FULL = dict(home=(.5, .75), shop=(.45, .85), inn=(.3, .45), hall=(.25, .45), office=(.2, .55), guard=(.2, .4), temple=(.1, .3), store=(.2, .6), works=(.15, .55), hold=(.6, 1.), ring=(.05, .15))
HOUSE = (150, .35, .45), (80, .45, .65)
BIG = dict(home=HOUSE, shop=HOUSE, hall=((600, .13, .26),))       # a room of more floor than this


def fullness(room, kind='home'):
    """(the pieces standing and hanging here, the fewest and the most Skyrim has on as much floor in such a room). A run of goods counts as
    what it is made of, a piece each half metre."""
    n = sum(max(1, round(t.piece['size'][0] / .5)) if t.piece.get('run') else 1 for t in room.things.values())
    least, most = next(((a, b) for m2, a, b in BIG.get(kind, ()) if room.walked > m2), FULL[kind])
    return n, least * room.walked, most * room.walked


def plan(room, record, path, px=90):
    """A drawing of each floor from above: the building, the things by name, where people stand."""
    from PIL import Image, ImageDraw
    W = room.world
    L = {i: Laid(t) for i, t in room.things.items()}
    x0, y0 = np.array(record['bounds']['lo'][:2]) if 'bounds' in record else (W.c - W.h).min(0)[:2]
    x1, y1 = np.array(record['bounds']['hi'][:2]) if 'bounds' in record else (W.c + W.h).max(0)[:2]
    floors = storeys(room)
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
    record, furnish = read_record(d), json.loads((d / 'furnish.json').read_text())
    shell = d / 'shell.npy'
    faults, room = check(record, furnish, read_solids(d / 'solids.json'), drawn=np.load(shell) if shell.exists() else None)
    furnish['table'] = table()['digest']
    head = {k: v for k, v in furnish.items() if k not in ('things', 'left_free')}
    (d / 'furnish.json').write_text('{' + json.dumps(head)[1:-1] + ',\n "things": [\n' + ',\n'.join('  ' + json.dumps(r) for r in furnish['things']) + '\n ],\n "left_free": ' + json.dumps(furnish.get('left_free') or []) + '}\n')
    if '--plan' in argv:
        plan(room, record, argv[argv.index('--plan') + 1])
    for i, w in faults:
        print(f'{i}: {w}')
    for i, w in unheld(furnish):
        print(f"{i}: (no fault) nobody will see {', '.join(w)}: no loose piece shows it. Make it as a fixed thing, or say a thing from words.json")
    n, least, most = fullness(room, furnish.get('kind') if furnish.get('kind') in FULL else 'home')
    print(f"{record.get('shell') or d.name}: {n:.0f} pieces stand and hang (Skyrim has {least:.0f} to {most:.0f} on this much floor), {len(faults)} faults, {time.time() - t0:.1f} s")
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
