"""Lay a room from a drawn floor map. One character is one cell of 64 units, north at the top.

Letters are zones. A zone has a wall style, a floor, a level and a ceiling. Walls, corner stones, level changes, floors and ceilings follow
from the map; what is special (doors, light slots, niches, ways through) is named by cell and side; fittings are placed against a wall or free.
"""
from math import cos, pi, radians, sin
import numpy as np
from .mesh import U

STEP = dict(n=(0, 1), e=(1, 0), s=(0, -1), w=(-1, 0))
TURN = dict(n=0., e=-pi / 2, s=pi, w=pi / 2)
RUN = dict(n=(1, 0), e=(0, -1), s=(-1, 0), w=(0, 1))   # along the wall, left to right seen from inside
START = dict(n=(0, 1), e=(1, 1), s=(1, 0), w=(0, 0))


class Room:
    def __init__(self, name, makers, text, zones, *, open=(), origin=(0, 0)):
        self.name, self.makers = name, makers
        rows = [r for r in text.strip('\n').split('\n')]
        w = max(map(len, rows))
        rows = [r.ljust(w) for r in rows][::-1]
        self.cell = {(i, j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c not in ' #.'}
        self.size = (w, len(rows))
        self.zones = zones
        for z in set(self.cell.values()):
            if z not in zones:
                raise ValueError(f'{name}: zone {z} has no entry')
        for s in zones.values():                       # a wall always reaches its ceiling
            c = s.get('ceil')
            up = c and c[0] != 'vault' and c[1] - s.get('z', 0) + makers.get('_bed', {}).get(c[0], 0)      # and the boards laid over its joists
            if up and '_style' in makers and up > makers['_style'](s['wall'])['h'] + .005:
                s['wall'] = f"{s['wall'].split(':')[0]}:{round(up, 2)}"
        self.open = {frozenset(o) for o in open}
        self.pieces, self.items, self.feat, self.holes, self.skip = {}, [], {}, [], set()
        self.meta = dict(views={})
        self.areas, self.uses, self.walls, self.above, self.routes = [], [], [], [], {}
        self.pits, self.stairs = [], {}

    # ---- placing
    def put(self, kind, args, x, y, z=0., a=0., /, **kw):
        """x, y in cells, z in metres, a in radians."""
        p = self.makers[kind](*args, **kw)
        self.pieces.setdefault(p.key, p)
        self.items.append((p.key, round(x * U, 4), round(y * U, 4), round(z, 4), round(a % (2 * pi), 5)))
        return p

    def make(self, kind, args, x, y, z=0., a=0., /, **kw):
        """A piece of the room's other state: made and kept, with where it would stand, but not standing now."""
        p = self.makers[kind](*args, **kw)
        self.pieces.setdefault(p.key, p)
        return p.key, round(x * U, 4), round(y * U, 4), round(z, 4), a

    def level(self, i, j):
        return self.zones[self.cell[int(i), int(j)]].get('z', 0.)

    def free(self, kind, args, x, y, deg=0, /, z=None, **kw):
        z = self.level(x, y) if z is None else z
        return self.put(kind, args, x, y, z, radians(deg), **kw)

    def fit(self, kind, args, i, j, d, /, dx=0., out=0., up=0., **kw):
        """Against the side d of cell i, j. dx cells along the wall from the cell's left, out metres into the room."""
        rx, ry = RUN[d]
        sx, sy = STEP[d]
        x, y = i + START[d][0] + rx * dx - sx * out / U, j + START[d][1] + ry * dx - sy * out / U
        return self.put(kind, args, x, y, self.level(i, j) + up, TURN[d], **kw)

    def mark(self, i, j, d, what, /, *args, n=1, **kw):
        """A door, light, niche or opening beginning at the cell's left, n cells long."""
        self.feat[i, j, d] = (what, args, n, kw)

    # ---- who uses what
    def use(self, role, x0, y0, x1, y1, face='s', *, h=2., fill=1, who='', id=None, z=None):
        """Floor kept for one use, corners in cells. face is the side people come at it from. fill 0 is room to stand and work."""
        z = self.level((x0 + x1) / 2, (y0 + y1) / 2) if z is None else z
        w, d = abs(x1 - x0) * U, abs(y1 - y0) * U
        yaw = TURN[{'s': 'n', 'w': 'e', 'n': 's', 'e': 'w'}[face]]
        if face in 'ew':
            w, d = d, w
        n = sum(u['role'] == role for u in self.uses) + 1
        self.area(role, x0, y0, x1, y1, face, z=z)
        if role == 'sleep':
            role = 'berth'
        elif fill:
            return
        else:
            role = f'{role} station'
        self.uses.append(dict(id=id or f'{role}-{n}', role=role, who=who, position=[round((x0 + x1) / 2 * U, 3), round((y0 + y1) / 2 * U, 3), z, round(yaw, 4)],
                              extent=[round(w, 3), round(d, 3), h], fill=bool(fill)))

    def area(self, use, x0, y0, x1, y1, face='', *, z=None):
        """A part of the room by what is done there, corners in cells; face adds the standing room on that side."""
        z = self.level((x0 + x1) / 2, (y0 + y1) / 2) if z is None else z
        g = .95 / U
        x0, x1, y0, y1 = min(x0, x1) - g * ('w' in face), max(x0, x1) + g * ('e' in face), min(y0, y1) - g * ('s' in face), max(y0, y1) + g * ('n' in face)
        n = sum(a['use'].split()[0] == use for a in self.areas) + 1
        self.areas.append(dict(use=use if n == 1 else f'{use} {n}', at=[round((x0 + x1) / 2 * U, 3), round((y0 + y1) / 2 * U, 3), z], size=[round((x1 - x0) * U, 3), round((y1 - y0) * U, 3)]))

    def berth(self, i, j, d, dx=0., who='', *, foot=0, out=.0):
        """Room for one bed against the side d, its long side to the wall, or with foot its head."""
        w, h = (2.1, .95) if not foot else (.95, 2.1)
        rx, ry = RUN[d]
        sx, sy = STEP[d]
        inner = self.edges.get((i, j, d), self.edges.get((i + sx, j + sy, dict(n='s', s='n', e='w', w='e')[d]), ('out',)))[0] == 'in'
        out += .06 + .16 * inner
        at = lambda a, b: (i + START[d][0] + rx * (dx + a / U) - sx * b / U, j + START[d][1] + ry * (dx + a / U) - sy * b / U)
        (x0, y0), (x1, y1) = at(0, out), at(w, out + h)
        z = self.level(i, j)
        self.uses.append(dict(id=f'berth-{len(self.uses) + 1}', role='berth', who=who, position=[round((x0 + x1) / 2 * U, 3), round((y0 + y1) / 2 * U, 3), z, round(TURN[d], 4)], extent=[w, h, 1.3], fill=True))
        back = dict(n='s', s='n', e='w', w='e')[d]
        self.area('sleep', x0, y0, x1, y1, back if not foot else ('e' if d in 'ns' else 'n'), z=z)

    def bare(self, i, j, d, n, use, z0=.9, z1=2.4):
        """Wall left plain for hangings, shelves or tools."""
        x, y = i + START[d][0] + RUN[d][0] * n / 2, j + START[d][1] + RUN[d][1] * n / 2
        self.walls.append(dict(use=use, position=[round(x * U, 3), round(y * U, 3), self.level(i, j) + z0, round(TURN[d], 4)], extent=[round(n * U, 3), round(z1 - z0, 3)]))

    def flight(self, up, i, j, nx, ny, asc, *, dx=0, dy=0, rise=3.66, open='r', guard=True, tread=.27, w=1.36, foot=True, cut=''):
        """Stairs from this room to the one above through a hole of nx by ny cells. asc is the way they climb; open is their free side; cut is what the wall beside them holds.

        up has its own map; dx, dy is where its corner sits in this one.
        """
        self.holes.append((i, j, nx, ny))
        self.stairs[i, j, nx, ny] = rise
        up.pits.append((i - dx, j - dy, nx, ny))
        o = dict(n=(i, j + ny), e=(i + nx, j + ny), s=(i + nx, j), w=(i, j))[asc]
        L = (ny if asc in 'ns' else nx)
        z = self.level(i, j) + rise
        W = (nx if asc in 'ns' else ny) * U
        a = TURN[asc]
        e = 0. if open == 'r' else W - w
        at = lambda x, y=0.: (o[0] + (cos(a) * x - sin(a) * y) / U, o[1] + (sin(a) * x + cos(a) * y) / U)
        s = self.put('steps', (round(rise, 3), w), *at(e), z, a, tread=tread, rise=.2286)
        m = e + w / 2
        self.route('stair', [(*at(m, -s.run - .6), z - rise), (*at(m, -s.run), z - rise), (*at(m), z), (*at(m, .6), z)])
        self.put('stairwall', (round(s.run, 3), round(rise, 3)), *at(w if open == 'r' else e - .32), z, a, foot=.7, cut=cut)
        if guard:
            g = -.17                                   # it stands over the stair wall, inside the hole
            if open == 'r':
                self.put('parapet', (L,), *at(W + g, -L * U), z, a + pi / 2)
            else:
                self.put('parapet', (L,), *at(-g, -L * U), z, a + pi / 2)
            if foot:
                self.put('parapet', (round(W / U),), *at(0, -L * U + .17), z, a)
        return s

    def route(self, name, pts):
        self.routes[name] = [[round(x * U, 3), round(y * U, 3), round(z, 3)] for x, y, z in pts]

    def stack(self, r, dx=0, dy=0, z=3.66):
        """Set another laid room above or below this one, as one room."""
        self.pieces.update({k: p for k, p in r.pieces.items() if k not in self.pieces})
        self.items += [(k, round(x + dx * U, 4), round(y + dy * U, 4), round(q + z, 4), a) for k, x, y, q, a in r.items]
        for u in r.areas:
            w = u['use'].split()[0]
            k = sum(a['use'].split()[0] == w for a in self.areas) + 1
            p = u['at']
            self.areas.append(dict(u, use=w if k == 1 else f'{w} {k}', at=[round(p[0] + dx * U, 3), round(p[1] + dy * U, 3), round(p[2] + z, 3)]))
        for a, b in ((self.uses, r.uses), (self.walls, r.walls)):
            for u in b:
                p = u['position']
                a.append(dict(u, position=[round(p[0] + dx * U, 3), round(p[1] + dy * U, 3), round(p[2] + z, 3), p[3]]))
        self.above.append((r, dx, dy, z))
        for k, (e, t, l) in r.meta['views'].items():
            self.meta['views'][k] = ([e[0] + dx * U, e[1] + dy * U, e[2] + z], [t[0] + dx * U, t[1] + dy * U, t[2] + z], l)

    def spots(self):
        """Points across every floor and its walls' mid height, for counting lights."""
        p = [((i + .5) * U, (j + .5) * U, self.level(i, j) + h) for i, j in self.cell for h in (.1, 1.5)]
        p = np.array(p)
        return np.concatenate([p, *(r.spots() + (dx * U, dy * U, z) for r, dx, dy, z in self.above)])

    # ---- the shell
    def shell(self):
        edges = {}
        for (i, j), a in self.cell.items():
            for d, (dx, dy) in STEP.items():
                b = self.cell.get((i + dx, j + dy))
                if b == a or (i, j, d) in self.skip:
                    continue
                za, zb = self.zones[a], self.zones.get(b, {})
                if b is None:
                    k = ('out', a, None)
                elif frozenset((a, b)) in self.open:
                    if za.get('z', 0) < zb.get('z', 0) - .01:
                        k = ('rise', a, b)
                    else:
                        continue
                elif d in 'ne':
                    k = ('in', a, b)
                else:
                    continue
                edges[i, j, d] = k
        done = set()
        used = set()
        for e in sorted(edges, key=lambda e: (e[2], e[0] * RUN[e[2]][0] + e[1] * RUN[e[2]][1], e)):
            if e in done:
                continue
            i, j, d = e
            rx, ry = RUN[d]
            k = edges[e]
            while edges.get((i - rx, j - ry, d)) == k:
                i, j = i - rx, j - ry
            run = []
            while edges.get((i, j, d)) == k and (i, j, d) not in done:
                run.append((i, j, d))
                done.add((i, j, d))
                i, j = i + rx, j + ry
            q = 0
            while q < len(run):
                f = self.feat.get(run[q])
                if f:
                    kind, args, n, kw = f
                    used.add(run[q])
                    if q + n > len(run):
                        raise ValueError(f'{self.name}: {kind} at {run[q]} runs past the wall')
                    self._edge(k, run[q], q, n, kind, args, kw)
                    q += n
                    continue
                n = 1
                while q + n < len(run) and run[q + n] not in self.feat:
                    n += 1
                while n:
                    m = 4 if n >= 4 else 2 if n >= 2 else 1
                    self._edge(k, run[q], q, m, None, (), {})
                    q += m
                    n -= m
        lost = set(self.feat) - used
        if lost:
            raise ValueError(f'{self.name}: no wall at {sorted(lost)}')
        self.edges = edges
        self._posts(edges)
        self._floors()
        self._ceilings()

    def _edge(self, k, e, q, n, kind, args, kw):
        i, j, d = e
        what, a, b = k
        za, zb = self.zones[a], self.zones.get(b)
        ph = q % 4
        sa = za['wall']
        if what == 'out':
            if kind is None:
                self.fit('wall', (sa, n, ph), i, j, d)
            else:
                self.fit(kind, (sa, ph, *args), i, j, d, n=n, **kw)
        elif what == 'in':
            # Centre the thickness on the grid line.
            if kind is None:
                self.fit('partition', (sa, n, ph), i, j, d, out=.16, st2=zb['wall'])
            else:
                self.fit(kind, (sa, n, ph, *args), i, j, d, out=.16, st2=zb['wall'], **kw)
        else:
            dz = zb.get('z', 0) - za.get('z', 0)
            if kind == 'none':
                return
            self.fit('riser', (round(dz, 3), n, ph), i, j, d, up=dz, bench=za.get('bench', 0) if kind is None else 0, **kw)

    def _posts(self, edges):
        W, H = self.size
        lines = {}
        for (i, j, d), k in edges.items():
            if k[0] == 'rise':
                continue
            a = (i + START[d][0], j + START[d][1])
            b = (a[0] + RUN[d][0], a[1] + RUN[d][1])
            lines.setdefault(a, []).append((RUN[d], k, d))
            lines.setdefault(b, []).append(((-RUN[d][0], -RUN[d][1]), k, d))
        for v, w in sorted(lines.items()):
            around = [self.cell.get((v[0] + dx, v[1] + dy)) for dx, dy in ((-1, -1), (0, -1), (0, 0), (-1, 0))]
            void = sum(c is None for c in around)
            dirs = {x[0] for x in w}
            inner = any(x[1][0] == 'in' for x in w)
            bend = len(dirs) == 1 or (len(dirs) == 2 and abs(sum(a for a, _ in dirs)) + abs(sum(b for _, b in dirs)) > 0)
            if bend and (inner and void < 2 or void == 1):
                k = w[0][1]
                near = {self.zones[c]['wall']: self.zones[c].get('z', 0) for c in around if c}
                st = max(near, key=lambda s: (self.makers['_style'](s)['body'] != 'timber', self.makers['_style'](s)['h'] + near[s])) if '_style' in self.makers else self.zones[k[1]]['wall']
                z = min(self.zones[c].get('z', 0) for c in around if c)
                low = self.makers.get('_low')           # a post that starts below its neighbours' floor still has to reach their ceiling
                self.put('post', (low(st, -z) if low and z < 0 else st,), v[0], v[1], z)

    def _tiles(self, cells):
        left = set(cells)
        while left:
            i, j = min(left, key=lambda c: (c[1], c[0]))
            best = (1, 1)
            for nx in (4, 3, 2, 1):
                for ny in (4, 3, 2, 1):
                    if nx * ny > best[0] * best[1] and all((i + a, j + b) in left for a in range(nx) for b in range(ny)):
                        best = (nx, ny)
            for a in range(best[0]):
                for b in range(best[1]):
                    left.discard((i + a, j + b))
            yield i, j, *best

    def _floors(self):
        cut = {(i + a, j + b) for (i, j, nx, ny) in self.pits for a in range(nx) for b in range(ny)}
        for z, s in self.zones.items():
            cells = [c for c, k in self.cell.items() if k == z and c not in cut]
            if s.get('floor'):
                for i, j, nx, ny in self._tiles(cells):
                    self.put('floor', (s['floor'], nx, ny, i % 4, j % 4), i, j, s.get('z', 0))

    def _ceilings(self):
        cut = {(i + a, j + b) for (i, j, nx, ny) in self.holes for a in range(nx) for b in range(ny)}
        groups = {}
        for z, s in self.zones.items():
            c = s.get('ceil')
            if c and c[0] != 'vault':
                groups.setdefault((c[0], c[1]), []).extend(c2 for c2, k in self.cell.items() if k == z and c2 not in cut)
            elif c:
                cs = [c2 for c2, k in self.cell.items() if k == z]
                x0, x1 = min(q[0] for q in cs), max(q[0] for q in cs) + 1
                y0, y1 = min(q[1] for q in cs), max(q[1] for q in cs) + 1
                spring, axis = c[1], c[2] if len(c) > 2 else 'y'
                span, L = (x1 - x0, y1 - y0) if axis == 'y' else (y1 - y0, x1 - x0)
                zf = s.get('z', 0)
                k = 0
                while k < L:
                    m = min(4, L - k)
                    if axis == 'y':
                        self.put('vault', (span, m, spring), x0, y0 + k, zf, 0)
                    else:
                        self.put('vault', (span, m, spring), x0 + k, y1, zf, -pi / 2)
                    k += m
                st = s['wall'].split(':')[0]
                ends = c[3] if len(c) > 3 else (1, 1)
                o = .11 / U
                if axis == 'y':
                    self.put('gable', (span, spring, st, ends[1]), x0, y1 - o, zf, 0)
                    self.put('gable', (span, spring, st, ends[0]), x1, y0 + o, zf, pi)
                else:
                    self.put('gable', (span, spring, st, ends[1]), x1 - o, y1, zf, -pi / 2)
                    self.put('gable', (span, spring, st, ends[0]), x0 + o, y0, zf, pi / 2)
        for (kind, h), cells in groups.items():
            for i, j, nx, ny in self._tiles(cells):
                self.put('deck', (kind, nx, ny, i % 4, j % 4), i, j, h)
        for i, j, nx, ny in self.holes:
            z = self.zones[self.cell[i, j]]
            if (i, j, nx, ny) in self.stairs:
                self.put('hatch', (nx, ny, round(z['ceil'][1] - z.get('z', 0), 3), self.stairs[i, j, nx, ny]), i, j, z.get('z', 0))
            else:
                self.put('well', (nx, ny), i, j, z['ceil'][1])

    def beams(self, kind, h, spec, *args):
        """spec rows: x, y, cells, 'x' or 'y'."""
        for x, y, n, ax in spec:
            self.put('beam', (kind, n, *args), x, y, h, 0 if ax == 'x' else pi / 2)

    # ---- reading
    def sockets(self):
        for key, x, y, z, a in self.items:
            c, s = cos(a), sin(a)
            for k in self.pieces[key].sockets:
                px, py, pz = k['at']
                yield dict(k, at=[x + c * px - s * py, y + s * px + c * py, z + pz], yaw=k['yaw'] + a, piece=key)

    def cost(self):
        t = d = 0
        for key, *_ in self.items:
            r = self.arrays(key)
            t += sum(len(v['F']) for v in r.values())
            d += len(r)
        return dict(triangles=t, draws=d, placed=len(self.items), models=len(self.pieces))

    def arrays(self, key):
        p = self.pieces[key]
        if not hasattr(p, '_a'):
            p._a = p.arrays()
        return p._a
