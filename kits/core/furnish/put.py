"""Where a piece of furniture stands, worked out from how it is related to the room: `put` in, pose out.

The same code runs in two places. Here it reads the room's solid boxes and the pieces' outlines (table.json), in seconds. In skyrim-argonia it
reads the room's drawn triangles, and the pieces' real shapes are then proved. So a pose is never typed: it is what `put` gives.

Metres; a pose is [x, y, z, turn], the turn in radians, counter-clockwise seen from above, of the piece's own frame. Every word is explained in
docs/furnish-while-building.md.
"""
import json
from math import atan2, cos, pi, sin
from pathlib import Path
import numpy as np

SIDE = dict(n=(0., 1.), e=(1., 0.), s=(0., -1.), w=(-1., 0.))
OWN = {'+x': (1., 0.), '-x': (-1., 0.), '+y': (0., 1.), '-y': (0., -1.)}
AIR = .012                                             # what is left between a back and the wall it stands at
HEADWAY = 1.95
RELATIONS = ('against', 'corner', 'fills', 'at', 'on', 'hung', 'over', 'middle')
STANDS = .36                                           # from an edge to the middle of whoever stands at it


def once(f):
    """The building stands still while things are tried in it: what was measured of it once is remembered with it, refusals too."""
    def g(self, *a):
        memo = self.world.memo
        key = (f.__name__, *(v.tobytes() if isinstance(v, np.ndarray) else np.asarray(v, float).tobytes() for v in a))
        if key not in memo:
            try:
                memo[key] = f(self, *a), None
            except Unput as e:
                memo[key] = None, str(e)
        got, no = memo[key]
        if no is not None:
            raise Unput(no)
        return got
    g.__doc__ = f.__doc__
    return g


ROWS = dict(against=(.5, 1.1), corner=(.5, 1.1), hung=(.16, .7))      # how deep and how tall a run of goods is taken to be


def edge_of(d, half):
    """How far a part's middle is from its edge along d. The spot before a kept wall stands an arm's length off it, however long the wall is: a long
    wall that runs aslant would else be looked for behind itself."""
    e = float(np.abs(d) @ half)
    return 0. if isinstance(half, Kept) and e > 1.49 else e


class Kept(np.ndarray):
    """The reach of a kept wall, told from the reach of a part of the room."""


class Unput(ValueError):
    """A thing whose `put` gives no place, with the reason in words."""


def table(path=None):
    T = json.loads(Path(path or Path(__file__).with_name('table.json')).read_text())
    if path is None:                                   # and what each city's kit has made for itself, measured off its models
        for p in sorted(Path(__file__).with_name('made').glob('*.json')): T['pieces'].update(json.loads(p.read_text())['pieces'])
    return T


def goods_run(row):
    """The room a run of goods is given along a wall, as a piece of its own: jars and baskets on the floor, or things on pegs. What it is made of
    is laid out later. None for goods that lie on something."""
    w = row.get('put') or {}
    how = next((k for k in ROWS if k in w), None)
    if row.get('role') != 'goods' or how is None:
        return None
    wide = row.get('wide')
    if not isinstance(wide, (int, float)) or not .3 <= wide <= 6:
        raise Unput('goods along a wall want `wide`: how many metres of it they take, 0.3 to 6')
    d, h = ROWS[how]
    x, y = wide / 2, d / 2
    return dict(kind='hung' if how == 'hung' else 'store', size=[wide, d, h], middle=[0., 0.], front='-y', tops=[], run=True,
                layers=[dict(z=[0., h], outlines=[[[-x, -y], [x, -y], [x, y], [-x, y]]])])


class Boxes:
    """The room's solids as oriented boxes: rows of (middle, size, turn matrix whose columns are the box's own axes)."""

    def __init__(self, rows):
        rows, self.memo = list(rows), {}
        self.c = np.array([r[0] for r in rows], float).reshape(-1, 3)
        self.h = np.array([r[1] for r in rows], float).reshape(-1, 3) / 2
        self.R = np.array([r[2] for r in rows], float).reshape(-1, 3, 3)
        self.reach = np.einsum('nij,nj->ni', np.abs(self.R), self.h) + 1e-6

    def cast(self, o, d, most=30.):
        """How far from each point to the first solid along d; `most` where there is none. A point inside a box reads 0."""
        o, d = np.asarray(o, float).reshape(-1, 3), np.asarray(d, float)
        out = np.full(len(o), most)
        if not len(o):
            return out
        r = self.reach
        lo, hi = o.min(0) + np.minimum(d * most, 0), o.max(0) + np.maximum(d * most, 0)      # only what the whole sheaf of rays could meet
        flat = [a for a in range(3) if abs(d[a]) < 1e-9]      # the ways the rays do not go: a box is met only by those that start over its own strip
        order = np.argsort(o[:, flat[0]], kind='stable') if flat else None
        ends = o[order, flat[0]] if flat else None
        for n in np.flatnonzero(((self.c - r <= hi) & (self.c + r >= lo)).all(1)):
            c, h, R = self.c[n], self.h[n], self.R[n]
            k = slice(None)
            if flat:
                k = order[np.searchsorted(ends, c[flat[0]] - r[n, flat[0]]):np.searchsorted(ends, c[flat[0]] + r[n, flat[0]], 'right')]
                for a in flat[1:]:
                    k = k[np.abs(o[k, a] - c[a]) <= r[n, a]]
                if not len(k):
                    continue
            p, v = (o[k] - c) @ R, d @ R
            with np.errstate(divide='ignore', invalid='ignore'):
                a, b = (-h - p) / v, (h - p) / v
            still = np.abs(v) < 1e-9
            lo, hi = np.where(still, np.where(np.abs(p) <= h, -np.inf, np.inf), np.minimum(a, b)).max(1), np.where(still, np.where(np.abs(p) <= h, np.inf, -np.inf), np.maximum(a, b)).min(1)
            hit = (hi >= lo) & (hi > 1e-6)
            out[k] = np.where(hit, np.minimum(out[k], np.maximum(lo, 0)), out[k])
        return out

    def inside(self, p, skin=0.):
        """Which points are in a solid, `skin` in from its faces."""
        p = np.asarray(p, float).reshape(-1, 3)
        out = np.zeros(len(p), bool)
        lo, hi = (p.min(0), p.max(0)) if len(p) else (np.zeros(3), np.zeros(3))
        order = np.argsort(p[:, 0], kind='stable')
        ends = p[order, 0]
        reach = self.reach
        for n in np.flatnonzero(((self.c - reach <= hi) & (self.c + reach >= lo)).all(1)):      # only what could hold one of them
            c, h, R, r = self.c[n], self.h[n], self.R[n], reach[n]
            k = order[np.searchsorted(ends, c[0] - r[0]):np.searchsorted(ends, c[0] + r[0], 'right')]      # only the points in its own strip
            k = k[np.abs(p[k, 1] - c[1]) <= r[1]]
            out[k] |= (np.abs((p[k] - c) @ R) <= h - skin).all(1)
        return out


class Drawn(Boxes):
    """The room's drawn triangles to cast at (N x 3 x 3), with its solids to say what is inside something. What stands proud of a wall and is
    not in the solids (a jamb, a skirting, a carved band) is then met as it is in the game."""

    def __init__(self, tris, rows):
        super().__init__(rows)
        from embreex import rtcore_scene as rtcs
        from embreex.mesh_construction import TriangleMesh
        self.scene = rtcs.EmbreeScene()
        TriangleMesh(self.scene, np.ascontiguousarray(tris, 'f'))

    def cast(self, o, d, most=30.):
        o = np.ascontiguousarray(np.asarray(o, float).reshape(-1, 3), 'f')
        h = self.scene.run(o, np.ascontiguousarray(np.tile(np.asarray(d, 'f'), (len(o), 1)), 'f'), output=1)
        return np.where((h['geomID'] >= 0) & (h['tfar'] < most), h['tfar'], most).astype(float)


def rungs(a, b):
    """The heights rays are cast at: close enough together to meet a rail or a carved band."""
    return np.linspace(a, b, max(3, int(np.ceil((b - a) / .03)) + 1))


def turned(xy, a):
    xy = np.asarray(xy, float)
    return np.stack([xy[..., 0] * cos(a) - xy[..., 1] * sin(a), xy[..., 0] * sin(a) + xy[..., 1] * cos(a)], -1)


def facing(own, way):
    """The turn that points a piece's own side along a way in the room."""
    o = OWN[own]
    return (atan2(way[1], way[0]) - atan2(o[1], o[0])) % (2 * pi)


class Thing:
    """A piece where it stands."""

    def __init__(self, row, piece, pose, on=None):
        self.id, self.row, self.piece, self.pose, self.on = row['id'], row, piece, [float(v) for v in pose], on

    def world(self, xy):
        return turned(xy, self.pose[3]) + self.pose[:2]

    def way(self, own):
        return turned(OWN[own], self.pose[3])

    def layers(self):
        """[(low, high, [outline in the room])]"""
        return [(l['z'][0] + self.pose[2], l['z'][1] + self.pose[2], [self.world(o) for o in l['outlines']]) for l in self.piece['layers']]

    def half(self, d):
        """How far it reaches from its middle along a way in the room."""
        d = np.asarray(d, float)
        q = np.concatenate([self.world(o) for l in self.piece['layers'] for o in l['outlines']]) - self.middle()
        return float((q @ d).max())

    def middle(self):
        return self.world(self.piece['middle'])


BARE = .15                                             # the most of a wall thing's back that may have no wall behind it


def backed(world, t, deep=.2):
    """The share of a wall thing's back with no wall behind it: an arch, a doorway, a window's bay or the end of the wall. Asked over the
    thing's own outline at each height, so what is narrow at its top may hang between two arches; a wall within `deep` is behind it."""
    d = -t.way(t.piece['front'])
    s, layers = np.array([d[1], -d[0]]), t.layers()
    back = max(float((o @ d).max()) for _, _, outs in layers for o in outs)
    q = []
    for a, b, outs in layers:
        for z in np.linspace(a + min(.03, (b - a) / 2), b - min(.03, (b - a) / 2), max(1, int((b - a) / .08))):
            for o in outs:
                lo, hi = float((o @ s).min()), float((o @ s).max())
                in_ = min(.03, (hi - lo) / 2)
                q += [[*(s * u + d * (back - .02)), z] for u in np.linspace(lo + in_, hi - in_, max(1, int((hi - lo) / .06)))]
    return float((world.cast(q, [*d, 0.]) > deep + .02).mean())


class Room:
    """room.json's named parts, the solids to cast at, and what stands so far."""

    def __init__(self, record, world, pieces):
        self.record, self.world, self.pieces, self.things = record, world, pieces, {}
        self.parts = {}
        for q in record.get('zones') or []:
            lo, hi = np.array(q['lo']), np.array(q['hi'])
            name = f"zone:{q['zone']}"
            while name in self.parts:                  # the same letter on the next floor up: `zone:A 2`
                name = f"zone:{q['zone']} {int(name.rpartition(' ')[2]) + 1 if ' ' in name else 2}"
            self.parts[name] = dict(at=[*((lo + hi) / 2)[:2], lo[2]], size=(hi - lo)[:2].tolist())
        for u in record.get('uses') or []:
            self.parts[u['use']] = dict(at=u['at'], size=u['size'])
        for q in record.get('reserves') or []:
            x, y, z, a = q['position']
            w, d = q['extent'][:2]
            size = [abs(w * cos(a)) + abs(d * sin(a)), abs(w * sin(a)) + abs(d * cos(a))]
            self.parts[q.get('id') or q['role']] = dict(at=[x, y, z], size=size, turn=a, extent=q['extent'], role=q['role'])
        for i, d in enumerate(record.get('doors') or [dict(position=record['arrival'], arrival=record['arrival'])]):
            p, q = np.array(d['position'][:3], float), np.array(d['arrival'][:3], float)
            v = (q - p)[:2] if np.linalg.norm((q - p)[:2]) > .05 else np.array([-sin(d['position'][3]), cos(d['position'][3])])
            boxes = [np.clip(p[:2], z['lo'][:2], z['hi'][:2]) for z in record.get('zones') or []]
            face = min(boxes, key=lambda c: np.linalg.norm(c - p[:2]), default=p[:2])      # the wall's inner face, not the leaf
            self.parts[f'door-{i + 1}'] = dict(at=[*face, q[2]], size=[1.1, .1], look=v / np.linalg.norm(v), door=True)

    def part(self, name):
        if name in self.parts:
            return self.parts[name]
        raise Unput(f"the room has no part called '{name}': it has {', '.join(sorted(self.parts))}")

    def spot(self, name):
        """The middle of a part or of a thing, on its floor, and its half size along x and y."""
        if name in self.things:
            t = self.things[name]
            return np.array([*t.middle(), t.pose[2]]), np.array([t.half((1, 0)), t.half((0, 1))])
        p = self.part(name)
        return np.array(p['at'], float), np.array(p['size'], float) / 2

    @once
    def wall(self, d, spot, width, heights, starts=(0.,)):
        """The wall seen along d from a line `width` wide about a spot: its distance from the spot's middle, and the way it truly looks."""
        d = np.asarray(d, float)
        t = np.array([d[1], -d[0]])                    # along the wall, left to right for someone looking at it
        us = np.linspace(-width / 2 + .01, width / 2 - .01, max(3, int(width / .08) + 1))       # a centimetre in: one that ends where the next bay begins is not before it
        proud = None
        for start in starts:                           # from before the wall, and nearer where something stands before it
            o = np.array([[*(spot[:2] + t * u + d * start), spot[2] + h] for u in us for h in heights])
            if self.world.inside(o).any():
                continue
            near = self.world.cast(o, [*d, 0.]).reshape(len(us), -1).min(1) + start
            if (near < near.min() + .12).mean() >= .3:
                break
            u = float(us[int(near.argmin())])          # one post, one lamp before a wall further back
            proud = f'something stands {np.median(near) - near.min():.2f} m proud of the wall there, {abs(u):.2f} m to the {"right" if u > 0 else "left"} of its middle'
        else:
            raise Unput(proud or 'something is built where it would stand')
        if near.min() > 25:
            raise Unput('there is no wall that way')
        k = np.polyfit(us, near, 1)
        off = near - np.polyval(k, us)
        if .03 < abs(k[0]) < .6 and np.abs(off).max() < .02:     # a wall that runs aslant: the piece stands square to it
            n = d + -k[0] * t
            n = n / np.linalg.norm(n)
            return None, n
        return float(near.min()), d

    @once
    def true(self, d, spot, half):
        """The way the wall itself looks, where it runs aslant behind the part's middle (a round lodge, a splayed bay): the nearest side says
        which wall is meant and the wall says how it stands. A wall square to the room gives d back."""
        c, edge, hs = np.array(spot[:2], float), edge_of(d, half), np.linspace(.5, 1.7, 7)
        L = float(np.abs((d[1], d[0])) @ half)
        us = np.arange(-L + .05, L, .1)
        q = self.stands(d, spot, half, np.linspace(.5, 1.7, 5), us)
        us, q = us[q > -1], q[q > -1]
        share = lambda k: max(((np.abs(q - k * us - v) < .02).mean() for v in q - k * us), default=0)
        if share(0) > max(.3, *(share(k) for k in np.tan(np.radians([*range(-40, -3, 4), *range(4, 41, 4)])))):      # square to the room for a third of its length: a door or a window in its middle says nothing else
            return d
        fan = [turned(d, q) for q in np.radians(np.arange(-40, 41, 2.))]
        for start in np.linspace(max(edge - .9, -min(.3, edge)), max(edge - .1, 0), 6):
            o = np.array([[*(c + d * start), spot[2] + h] for h in hs])
            if self.world.inside(o).any():
                continue
            far = np.array([np.median(self.world.cast(o, [*n, 0.])) for n in fan])
            n = fan[int(far.argmin())]                 # a flat wall is nearest square to it
            if n @ d > .995 or far.min() > 3:
                return d
            t, us = np.array([n[1], -n[0]]), np.linspace(-.2, .2, 9)
            o = np.array([[*(c + d * start + t * u), spot[2] + h] for u in us for h in hs])
            near = np.median(self.world.cast(o, [*n, 0.]).reshape(len(us), -1), 1)
            k = np.polyfit(us, near, 1)
            if np.abs(near - np.polyval(k, us)).max() < .03 and abs(k[0]) < .1:
                n = n - k[0] * t
                return n / np.linalg.norm(n)
        return d

    # ---- the relations
    def put(self, row):
        """The Thing a row gives. Raises Unput with the reason where the relation gives no place."""
        piece = goods_run(row) or self.pieces.get(row.get('piece'))
        if piece is None:
            raise Unput(f"no piece is called '{row.get('piece')}'")
        w = row.get('put') or {}
        kind = [k for k in RELATIONS if k in w]
        if len(kind) != 1:
            raise Unput(f"`put` gives one of {', '.join(RELATIONS)}: a pose with no relation is not taken")
        how = getattr(self, '_' + kind[0])
        if kind[0] in ('against', 'hung', 'corner', 'fills') and not any(n in self.things for n in needs(row)):      # placed by the building alone
            pose, on = self._fixed(kind[0], json.dumps([w, piece['size'], piece['middle'], piece['front'], piece['kind']], sort_keys=True), how, piece, w)
        else:
            pose, on = how(piece, w)
        t = Thing(row, piece, [round(float(pose[0]), 3), round(float(pose[1]), 3), round(float(pose[2]), 3), round(float(pose[3]) % (2 * pi), 4)], on)
        self.things[t.id] = t
        return t

    def _fixed(self, kind, key, how, piece, w):
        memo = self.world.memo
        if (kind, key) not in memo:
            try:
                memo[kind, key] = how(piece, w), None
            except Unput as e:
                memo[kind, key] = None, str(e)
        got, no = memo[kind, key]
        if no is not None:
            raise Unput(no)
        return got

    def _extent(self, piece, a, d):
        """How far the piece turned by a reaches both ways along d from its own origin."""
        q = turned(np.concatenate([np.array(o) for l in piece['layers'] for o in l['outlines']]), a) @ np.asarray(d, float)
        return float(-q.min()), float(q.max())

    def _side(self, w, key):
        """The way to the wall, and the part it is seen from."""
        s = w[key]
        if s in SIDE:
            if 'in' not in w:
                raise Unput(f"`{key}: {s}` wants `in`: the part of the room whose {s} wall it is")
            return np.array(SIDE[s]), *self.spot(w['in'])
        rows = [q for q in self.record.get('walls') or [] if q['use'] == s]
        if not rows:
            raise Unput(f"'{s}' is no side (n, e, s, w) and no wall kept bare in room.json: {[q['use'] for q in self.record.get('walls') or []]}")
        x, y, z, a = rows[0]['position']
        d = np.array([-sin(a), cos(a)])                # a bare wall's turn is that of someone facing it
        L = rows[0]['extent'][0]
        c = np.array([x, y]) - d * .6
        z0 = [p['at'][2] for p in self.parts.values() if not p.get('door') and p['at'][2] < z + .01]
        return d, np.array([*c, max(z0, default=0.)]), (np.abs(np.array([d[1], -d[0]])) * L / 2).view(Kept)

    @once
    def run(self, d, spot, half, hs):
        """How far the part's wall goes from its middle to its left and to its right: to what is built across it from top to foot."""
        t = np.array([d[1], -d[0]])
        L, edge = float(np.abs(t) @ half), edge_of(d, half)
        out = [0., 0.]
        for back in (.15, .3, .5, .8):
            o = np.array([[*(spot[:2] + d * (edge - back)), spot[2] + h] for h in hs])
            o = o[~self.world.inside(o)]
            if len(o):
                out = [max(x, min(L, float(self.world.cast(o, [*v, 0.]).max()))) for x, v in zip(out, (-t, t))]
        return out if sum(out) else [L, L]

    @once
    def stands(self, d, spot, half, hs, us):
        """How far the wall is at each place along it. What is built before the wall is nearer; where nothing can stand it is none."""
        t = np.array([d[1], -d[0]])
        edge = edge_of(d, half)
        near = np.full(len(us), -9.)
        for start in np.linspace(max(edge - .9, -min(.3, edge)), max(edge - .1, 0), 6):
            o = np.empty((len(us), len(hs), 3))
            o[..., :2] = (spot[:2] + d * start + np.outer(us, t))[:, None]
            o[..., 2] = spot[2] + np.asarray(hs)
            o = o.reshape(-1, 3)
            r = np.where(self.world.inside(o), -9., self.world.cast(o, [*d, 0.]) + start).reshape(len(us), -1).min(1)
            near = np.where(near < -1, r, near)
        return near

    @once
    def face(self, d, spot, half, us, near):
        """How far the wall itself is, seen along d: a ledge or an oven stands before it, a window's bay and the next room behind it. Where the
        zone the spot is in has its edge there, that is the wall; else it is what most of the part has at eye height. Behind a wall that
        runs aslant to the room its neighbours run off at an angle, so it is the one depth the most of the part shares."""
        if max(np.abs(d)) < .995:
            q = near[near > -1]
            return float(np.median(q[np.abs(q - max(q, key=lambda v: (np.abs(q - v) < .06).sum())) < .06])) if len(q) else -9.
        for q in self.record.get('zones') or []:
            lo, hi = np.array(q['lo'][:2], float), np.array(q['hi'][:2], float)
            if (spot[:2] > lo - .05).all() and (spot[:2] < hi + .05).all():
                edge = float(max((lo - spot[:2]) @ d, (hi - spot[:2]) @ d))
                if (np.abs(near - edge) < .14).mean() > .1:
                    return float(np.median(near[np.abs(near - edge) < .14]))
        own = self.stands(d, spot, half, rungs(1.2, 2.), us)
        own = own[(own > -1) & (own < edge_of(d, half) + .6)]
        return float(np.median(own if len(own) else near))

    def clear(self, p, piece, a, z, tall=None):
        """A spot moved off the walls it would reach into, no further than it must be."""
        p = np.array(p, float)
        m = turned(piece['middle'], a)
        hs = z + rungs(.06, max((tall or piece['size'][2]) - .06, .1))
        for d in (np.array(q, float) for q in ((1, 0), (0, 1))):
            far = [self._extent(piece, a, v)[1] - m @ v for v in (d, -d)]
            o = np.array([[*p, h] for h in hs])
            o = o[~self.world.inside(o)]
            if not len(o):
                continue
            over = [f + .02 - float(self.world.cast(o, [*v, 0.]).min()) for f, v in zip(far, (d, -d))]
            if max(over) > 0 and sum(over) <= .02:
                p += d * (-over[0] if over[0] > 0 else over[1])
        return p

    def _along(self, w, d, spot, half, lo, hi, hs, piece):
        """Where along the wall the piece's origin comes. lo, hi: how far it reaches to its left and right."""
        t = np.array([d[1], -d[0]])
        if 'beside' in w:
            c, h = self.spot(w['beside'])
            gap = float(w.get('gap', .05))
            u = float((c - spot)[:2] @ t)
            r = float(np.abs(t) @ h) if w['beside'] not in self.things else None
            to = w.get('to')
            if to not in ('left', 'right'):
                raise Unput('`beside` wants `to`: left or right of it, as you look at the wall')
            if r is None:
                r = self.things[w['beside']].half(t if to == 'right' else -t)
            return u + r + gap + lo if to == 'right' else u - r - gap - hi
        v = w.get('along', 'middle')
        v = dict(left=0., middle=.5, right=1.).get(v, v)
        if not isinstance(v, (int, float)) or not 0 <= v <= 1:
            raise Unput('`along` is left, middle, right or a share from 0 to 1 of the part, as you look at the wall')
        x0, x1 = self.run(d, spot, half, hs)
        width = lo + hi
        free = x0 + x1 - width - .02
        if free < -.02:
            raise Unput(f'the wall is {x0 + x1:.2f} m long there and it is {width:.2f} wide')
        us, edge = np.arange(-x0 + .01, x1, .03), edge_of(d, half)
        near = self.stands(d, spot, half, hs, us)
        level = self.face(d, spot, half, us, near)
        want = -x0 + .01 + max(free, 0) * v
        shut = []                                      # a window is no wall to hang a thing on
        for q in (self.record.get('windows') or []) if 'hung' in w else []:
            c = np.array(q['at'], float)
            if abs((c - spot)[:2] @ d - level) < .5 and abs(c[2] - spot[2] - (hs[0] + hs[-1]) / 2) < (q['size'][1] + hs[-1] - hs[0]) / 2:
                u = float((c - spot)[:2] @ t)
                shut.append((u - q['size'][0] / 2 - .03, u + q['size'][0] / 2 + .03))
        hull, bare = None, False
        for left in sorted([want, *us[us + width < x1]], key=lambda q: abs(q - want)):      # the nearest free length of it
            if any(left < b and left + width > a for a, b in shut):
                continue
            q = near[(us > left - .02) & (us < left + width + .02)]
            if len(q) and abs(q.min() - level) < .14 and (q < q.min() + .12).mean() >= .3 and (q > level + .5).mean() < .1:
                if 'hung' in w and self._open(piece, d, spot, left + lo, q.min(), hs[0] - .02) > BARE:      # an arch, a window's bay or a corner behind part of it
                    bare = True
                    continue
                return left + lo
            if len(q) and q.min() > -1 and np.ptp(q) < .25:       # or a hull, whose foot is nearer than what the eye takes for the wall
                hull = self.leans(d, spot, half, us) if hull is None else hull
                if hull[np.abs(us - left - width / 2) < .2].any():
                    return left + lo
        for left in sorted(us[us + width < x1], key=lambda q: abs(q - want)):      # else a wall that runs aslant past what is built here; it is turned to below
            i = (us > left - .02) & (us < left + width + .02)
            if i.sum() > 3 and near[i].min() > -1 and near[i].max() < edge + 1.1:
                k = np.polyfit(us[i], near[i], 1)
                if .1 < abs(k[0]) < .8 and np.abs(near[i] - np.polyval(k, us[i])).max() < .03:
                    return left + lo
        if bare:
            raise Unput(f'no {width:.2f} m of that wall is whole behind it: an arch, an opening or a corner is behind part of every place')
        raise Unput(f'no {width:.2f} m of that wall is free: something is built before every part of it')

    @once
    def leans(self, d, spot, half, us):
        """At which places along it the wall leans out evenly from its foot to the height of an eye, as the side of a ship does, its stringers
        and frames no more than a hand proud."""
        far = np.array([self.stands(d, spot, half, np.array([h]), us) for h in np.arange(.1, 1.45, .15)])
        step, out = np.diff(far, axis=0), far[-1] - far[0]
        return (far.min(0) > -1) & (step.min(0) > -.2) & (step.max(0) < .25) & (out > .08) & (out < .9)

    def _against(self, piece, w, key='against', heights=None, d0=None):
        d, spot, half = self._side(w, key)
        d = self.true(d, spot, half)
        for _ in range(3):
            a = facing(piece['front'], -d)
            t = np.array([d[1], -d[0]])
            lo, hi = self._extent(piece, a, t)
            back = self._extent(piece, a, d)[1]
            hs = heights if heights is not None else rungs(.06, max(piece['size'][2] - .02, .1))
            u = self._along(w, d, spot, half, lo, hi, hs, piece)
            q = spot.copy()
            q[:2] += t * (u + (hi - lo) / 2)
            edge = edge_of(d, half)
            r, n = self.wall(d, q, lo + hi, hs, np.linspace(max(edge - .9, -min(.3, edge)), max(edge - .1, 0), 6))
            if r is not None:
                break
            d = n
        else:
            raise Unput('the wall there is not one straight face')
        if r < back and not isinstance(half, Kept):    # a kept wall is seen from an arm's length off it: a bed reaches past that spot into the room
            raise Unput(f'there is {r:.2f} m before the wall there and it is deeper')
        p = spot[:2] + t * u + d * (r - back - AIR - float(w.get('off', 0)))
        return [*p, spot[2], a], None

    def _corner(self, piece, w):
        c = w['corner']
        b = w.get('back') or c[0]
        if len(c) != 2 or b not in c or c[0] not in 'ns' or c[1] not in 'ew':
            raise Unput('`corner` is ne, nw, se or sw, and `back` the one of its two walls the piece has its back to')
        s = c.replace(b, '')
        (x, y, z, a), _ = self._against(piece, dict(w, against=b, along='right' if np.dot(SIDE[s], (SIDE[b][1], -SIDE[b][0])) > 0 else 'left'))
        d = np.array(SIDE[s])
        out = self._extent(piece, a, d)[1]
        e = np.array(SIDE[b])
        lo, hi = self._extent(piece, a, e)
        m = np.array([x, y]) + e * (hi - lo) / 2
        r, _ = self.wall(d, np.array([*m, z]), lo + hi - .04, rungs(.06, max(piece['size'][2] - .02, .1)))
        if r is None:
            raise Unput('that corner is not square')
        p = np.array([x, y]) + d * (r - out - AIR - float(w.get('gap', 0)))
        return [*p, z, a], None

    def _fills(self, piece, w):
        p = self.part(w['fills'])
        if 'turn' not in p:
            raise Unput(f"'{w['fills']}' is no reserved spot: `fills` takes a reserve's id")
        look, e = np.array([-sin(p['turn']), cos(p['turn'])]), p['extent']      # a reserve looks along its own +y, into the room
        if piece['kind'] == 'bed' and e[1] > e[0] + .3:        # a berth drawn end on: it is got onto from its long side, the one with more room before it
            e = [e[1], e[0]]
            side = np.array([look[1], -look[0]])
            o = np.array([[*(p['at'][:2] + look * u), p['at'][2] + h] for u in (-.5, 0, .5) for h in (.5, .9, 1.3)])
            look = max((side, -side), key=lambda v: float(np.median(self.world.cast(o, [*v, 0.]))))
        ways = [q['side'] for q in piece.get('enter', [])] if piece['kind'] == 'bed' else [piece['front']]
        a = facing(ways[-1 if w.get('head') == 'left' else 0], look)
        t = np.array([look[1], -look[0]])
        W, D = sum(self._extent(piece, a, t)), sum(self._extent(piece, a, look))
        if W > e[0] + .12 or D > e[1] + .12:
            raise Unput(f"it is {W:.2f} by {D:.2f} m and the spot is {e[0]:.2f} by {e[1]:.2f}")
        m = turned(piece['middle'], a)
        o = np.array([[*(p['at'][:2] + t * u * W / 2 + look * v * D / 2), p['at'][2] + .25] for u in (-.8, -.4, 0, .4, .8) for v in (-.8, 0, .8)])
        off = float(np.median(self.world.cast(o, [0, 0, -1]))) - .25      # a spot drawn a mat's thickness over its floor: the piece stands on the floor
        back = float(w.get('back') or 0)                       # nearer the wall behind it, for the way past its front
        slide = float(w.get('slide') or 0)                     # along the wall, off a post or a pier that stands into the spot
        if not (-.3 <= back <= .3 and -.3 <= slide <= .3):
            raise Unput('`back` and `slide` are no more than 0.3 m')
        return [p['at'][0] - m[0] - look[0] * back + t[0] * slide, p['at'][1] - m[1] - look[1] * back + t[1] * slide, p['at'][2] - (off if 0 < off < .08 else 0), a], None

    def _at(self, piece, w):
        n = w['at']
        side = w.get('side', 'front')
        if side not in ('front', 'back', 'left', 'right'):
            raise Unput('`side` is front, back, left or right of it, left and right as you look at its front')
        if n in self.things:
            o = self.things[n]
            f, mid, z = o.way(o.piece['front']), o.middle(), o.pose[2]
            reach = o.half
        else:
            p = self.part(n)
            f = np.asarray(p['look']) if 'look' in p else np.array([-sin(p['turn']), cos(p['turn'])]) if 'turn' in p else None
            if f is None:
                raise Unput(f"'{n}' has no front: `at` takes a thing, a reserve or a door")
            mid, z = np.array(p['at'][:2], float), p['at'][2]
            h = (.55, .0) if p.get('door') else np.array(p['extent'][:2]) / 2
            reach = lambda d: abs(float(np.dot(d, f))) * h[1] + abs(float(np.dot(d, (f[1], -f[0])))) * h[0]
        left = np.array([f[1], -f[0]])                 # whoever looks at its front has this on the left
        v = dict(front=f, back=-f, left=left, right=-left)[side]
        look = dict(it=-v, away=v, same=f).get(w.get('faces', 'it' if piece['kind'] == 'seat' else 'same'))
        if look is None:
            raise Unput('`faces` is it, away or same')
        # whoever sits looks where the seat's own place to sit looks: a stool may be got onto from behind
        a = facing((piece.get('sit') or {}).get('faces') or piece['front'], look) if piece['kind'] == 'seat' and 'faces' not in w else facing(piece['front'], look)
        slide = float(w.get('slide', 0))               # a share, -1 to 1, of its half width to one end
        if abs(slide) > 1:
            raise Unput('`slide` is a share from -1 to 1 towards one end of it')
        t = np.array([v[1], -v[0]])
        lo, hi = self._extent(piece, a, -v)
        m = turned(piece['middle'], a)
        gap = float(w.get('gap', -.02 if piece['kind'] == 'seat' and side == 'front' else .05))
        across = max(reach(t) - (self._extent(piece, a, t)[1] - m @ t), 0) * slide
        p = mid + v * (reach(v) + gap + hi + m @ v) + t * across - m
        return [*p, z, a], None

    def _on(self, piece, w):
        n = w['on']
        u, v = w.get('where', [.5, .5])
        if not (0 <= u <= 1 and 0 <= v <= 1):
            raise Unput('`where` is two shares from 0 to 1: from its left to its right, and from its front to its back')
        turn = float(w.get('turn', 0)) * pi / 180
        if n in self.things:
            o = self.things[n]
            tops = o.piece['tops']
            if not tops:
                raise Unput(f"'{n}' has no top a thing stands on")
            top = tops[int(w.get('board', -1))]
            f, z = o.way(o.piece['front']), o.pose[2] + top['z']
            q = o.world(top['outline'])
        else:
            p = self.part(n)
            c, h = self.spot(n)
            f = np.array([-sin(p['turn']), cos(p['turn'])]) if 'turn' in p else np.array(SIDE[w.get('front', 's')])
            q = np.array([c[:2] + (sx * h[0], sy * h[1]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            z = None
        a = facing(piece['front'], turned(f, turn))
        left = np.array([f[1], -f[0]])
        m = turned(piece['middle'], a)
        lo = [-self._extent(piece, a, d)[0] - m @ d for d in (-left, -f)]
        hi = [self._extent(piece, a, d)[1] - m @ d for d in (-left, -f)]
        at = []
        for d, s, l, h_ in zip((-left, -f), (u, v), lo, hi):
            g = q @ d
            x0, x1 = g.min() - l, g.max() - h_
            at.append((x0 + x1) / 2 if x1 < x0 else x0 + (x1 - x0) * s)
        p = -left * at[0] + -f * at[1]
        if z is None and 'extent' in self.part(n) and self.part(n).get('role') != 'light':
            e, D = self.part(n)['extent'], [sum(self._extent(piece, a, d)) for d in (left, f)]
            if D[0] > e[0] + .06 or D[1] > e[1] + .06:
                raise Unput(f"it is {D[0]:.2f} by {D[1]:.2f} m and that top is {e[0]:.2f} by {e[1]:.2f}")
        if z is None:
            p = self.clear(p, piece, a, self.part(n)['at'][2] + self.part(n).get('extent', (0, 0, .9))[2] + .05)
            down = self.world.cast([[*p, self.part(n)['at'][2] + 1.6]], [0, 0, -1])[0]
            z = self.part(n)['at'][2] + 1.6 - down
            if z < self.part(n)['at'][2] + .25 and self.part(n).get('role') != 'light':      # a floor fire is low, a table is not
                raise Unput(f"'{n}' has no built top there")
        return [*(p - m), z, a], n

    def _hung(self, piece, w):
        tall = piece['size'][2]
        low = float(w.get('height', 1.5)) - tall / 2
        if low < .3:
            raise Unput(f'its foot would be {low:.2f} m over the floor')
        (x, y, z, a), _ = self._against(piece, w, 'hung', rungs(low + .02, low + tall - .02))
        return [x, y, z + low, a], None

    def _open(self, piece, d, spot, u, near, low):
        """How much of the piece's back, its origin u along the wall and `near` off it, has no wall behind it."""
        a = facing(piece['front'], -d)
        back = self._extent(piece, a, d)[1]
        return backed(self.world, Thing(dict(id=''), piece, [*(spot[:2] + np.array([d[1], -d[0]]) * u + d * (near - back - AIR)), spot[2] + low, a]))

    def _over(self, piece, w):
        c, h = self.spot(w['over'])
        u, v = w.get('where', [.5, .5])
        if not (0 <= u <= 1 and 0 <= v <= 1):
            raise Unput('`where` is two shares from 0 to 1: from the west to the east of it, and from its south to its north')
        p = c[:2] + (np.array([u, v]) * 2 - 1) * h
        top = 0.
        if w['over'] in self.things:
            top = max((l[1] for l in self.things[w['over']].layers()), default=0.) - c[2]
        a = float(w.get('turn', 0)) * pi / 180
        m = turned(piece['middle'], a)
        tall, low = piece['size'][2], c[2] + max(top + .1, 1.5)

        p = self.clear(p, piece, a, low, .5)
        ex = [self._extent(piece, a, v)[1] - m @ np.array(v) for v in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        g = np.array([[x, y] for x in np.linspace(-ex[0], ex[1], 9) * .9 for y in np.linspace(-ex[2], ex[3], 9) * .9])

        def under_beam(p):
            """The lowest thing over it, and the spot moved under that: a pole is hung from, not hung beside."""
            up = self.world.cast(np.column_stack((g + p, np.full(len(g), low))), [0, 0, 1]) + low - c[2]
            if up.min() > 12:
                raise Unput('there is no beam or ceiling over it')
            tie = g[up < up.min() + .03]
            if len(tie) < .6 * len(g):
                first = tie[np.linalg.norm(tie, axis=1).argmin()]
                p = p + tie[np.linalg.norm(tie - first, axis=1) < .15].mean(0)
            return float(up.min()) - tall - .004, p
        foot, p = under_beam(p)
        p = self.clear(p, piece, a, c[2] + min(float(w.get('foot', 9)), foot), tall - .3)
        want = float(w.get('foot', foot))              # let down on a cord to where its foot is wanted
        if want > foot + .005:
            raise Unput(f'its foot can be {foot:.2f} m over the floor at most')
        if w['over'] not in self.things and min(want, foot) < HEADWAY:
            q = np.array([[*(turned(o, a) + p - m), c[2] + 1.3] for l in piece['layers'] for g in l['outlines'] for o in g])
            under = 1.3 - self.world.cast(q[~self.world.inside(q)], [0, 0, -1])
            if len(under) and (under < .3).mean() > .3:
                raise Unput(f'its foot would be {min(want, foot):.2f} m over a floor people walk')
        return [*(p - m), c[2] + min(want, foot), a], None

    def _middle(self, piece, w):
        n = w['middle']
        q = [self.spot(k)[0] for k in (n if isinstance(n, list) else [n])]
        c = np.mean(q, 0)
        s = w.get('faces', 's')
        if s not in SIDE:
            raise Unput('`faces` is n, e, s or w')
        a = facing(piece['front'], SIDE[s])
        m = turned(piece['middle'], a)
        return [*(c[:2] - m), q[0][2], a], None


def needs(row):
    """The things a row's place rests on."""
    w = row.get('put') or {}
    out = [w.get(k) for k in ('at', 'on', 'over', 'beside', 'in')]
    m = w.get('middle')
    return [n for n in [*out, *(m if isinstance(m, list) else [m])] if n]


def lay(record, rows, world, pieces, standing=None):
    """Every thing put in the order its relations want: (Room, {id: why not}). `standing`: {id: pose} of what is built where it stands
    already: its own relation is not asked again, since its triangles are in the room and it would be put clear of itself."""
    room, left, why = Room(record, world, pieces), [r for r in rows if r.get('role') != 'goods' or set(ROWS) & set(r.get('put') or {})], {}
    for r in [r for r in left if r['id'] in (standing or {}) and r.get('piece') in pieces]:
        room.things[r['id']] = Thing(r, pieces[r['piece']], standing[r['id']])
        left.remove(r)
    ids = {r['id'] for r in left}
    while left:
        ready = [r for r in left if not (set(needs(r)) & ids) - set(room.things)]
        if not ready:
            why.update({r['id']: 'it is placed by a thing that has no place, or two things wait on each other' for r in left})
            break
        for r in ready:
            try:
                room.put(r)
            except Unput as e:
                why[r['id']] = str(e)
                ids.discard(r['id'])
                for q in left:                         # what was to stand by it is told so
                    if r['id'] in needs(q):
                        why.setdefault(q['id'], f"'{r['id']}', which it is placed by, has no place")
            left.remove(r)
        left = [r for r in left if r['id'] not in why]
    return room, why
