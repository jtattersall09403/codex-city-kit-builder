"""Rooms and dungeons from a plan. Say which bays are floor and how high they stand; the walls, piers, ledges, ceilings and doors follow.

    h = Halls('Tomb')
    h.room(0, 0, 3, 5, z=0, high=7.5)               # three bays by five, its lowest corner bay at (0, 0)
    h.hall(1, 5, 1, 2)                               # a passage, one storey high
    h.stair(1, 7, 'n', z=0)                          # rises 1.5 m to the north
    h.open((1, 4), (1, 5), 'door')                   # what stands between two bays: door, wide, or nothing
    h.wall((0, 2), 'w', 'niche')                     # one bay of wall said by hand; the rest are chosen from h.mix
    refs = h.finish()

Heights are steps of 1.5 m, bays 3 m. Bay (i, j) has its middle at (3i, 3j). `floor` is the storey: bays of another storey may lie over one another.
"""
import json
import math
from itertools import product
from pathlib import Path

import numpy as np

import bays
from bays import B, H, UP

SIDES = dict(n=(0, 1), e=(1, 0), s=(0, -1), w=(-1, 0))
TURN = dict(n=math.pi, s=0., w=-math.pi/2, e=math.pi/2)     # a wall on that side of a bay: its room face looks back into the bay
OTHER = dict(n="s", s="n", e="w", w="e")
MIX = dict(plain=5, arch=4, niche=1, broken=1)


class Place:
    """Pieces set down: {key: Mesh}, rows (key, x, y, z, turn), and what burns, glows, grows and floods."""
    PIECES = {}

    def __init__(self, name):
        self.name, self.refs, self.lights, self.fires, self.plants, self.water, self.spots, self.big = name, [], [], [], [], [], [], set()
        self.things, self.loose, self.furn, self.zones, self.doors, self.free, self.bays, self.ways = [], [], [], [], [], [], [], []

    def put(self, key, make, x, y, z=0., turn=0.):
        """make: a function that gives the piece, called once however often the piece stands."""
        if key not in Place.PIECES:
            m = make()
            Place.PIECES[key] = m[0] if isinstance(m, tuple) else m
        self.refs.append((key, float(x), float(y), float(z), float(turn)))
        return self

    def light(self, at, colour=(.80, .93, 1.), watts=60., radius=6., why="welkynd", shadow=False, beam=None, id=None):
        self.lights.append(dict(id=id or f"{why.split()[0]}-{len(self.lights)}", at=[round(float(v), 3) for v in at], colour=list(colour), watts=watts, radius=radius, shadow=shadow, fixture=why, **({"beam": beam} if beam else {})))

    def thing(self, id, key, make, x, y, z=0., turn=0., role="table", top=None, size=(1., 1., 1.), why="", tried="", owner="free", lock=0):
        """A piece of furniture the kit makes: set down, and told to the room's record. top: (wide, deep, height) of what goods can lie on. size: its outline and height."""
        self.put(key, make, x, y, z, turn)
        self.things.append(dict(id=id, key=key, at=[x, y, z], turn=turn, role=role, top=top, size=list(size), why=why, tried=tried, owner=owner, lock=lock))
        return self

    def goods(self, on, items, why, kind="household", amount="some", owner="free", **k):
        """Loose things of the game's on a thing of ours, by their ids: on = a thing's id, or a `put` of kits/core/furnish."""
        self.loose.append(dict(id=f"{on if isinstance(on, str) else 'floor'}-goods-{len(self.loose)}", role="goods", put={"on": on} if isinstance(on, str) else on, goods=kind, owner=owner, amount=amount, items=list(items), why=why, **k))
        return self

    def held(self, id, piece, role, put, why, **k):
        """A piece of furniture the game or a mod holds, by its word in kits/core/furnish/table.json."""
        self.furn.append(dict(id=id, piece=piece, role=role, put=put, why=why, **k))
        return self

    def add(self, other, at=(0, 0, 0), turn=0.):
        c, s = math.cos(turn), math.sin(turn)
        q = lambda x, y, z: (x*c-y*s+at[0], x*s+y*c+at[1], z+at[2])
        self.refs += [(k, *q(x, y, z), a+turn) for k, x, y, z, a in other.refs]
        self.things += [dict(t, at=list(q(*t["at"])), turn=t["turn"]+turn) for t in other.things]
        self.loose, self.furn, self.free = self.loose+other.loose, self.furn+other.furn, self.free+other.free
        for r in other.zones:
            # Diagonal corners alone collapse a square at 45 degrees.
            corners = np.array([q(x,y,z) for x,y,z in product(*zip(r["lo"], r["hi"]))])
            self.zones.append(dict(r, lo=corners.min(0).tolist(), hi=corners.max(0).tolist()))
        self.doors += [dict(d, at=list(q(*d["at"])), turn=d["turn"]+turn) for d in other.doors]
        for a, b in ((self.lights, other.lights), (self.fires, other.fires), (self.plants, other.plants)):
            a += [dict(r, at=[round(v, 3) for v in q(*r["at"])]) for r in b]
        self.water += [dict(w, at=list(q(*w["at"]))) for w in other.water]
        return self

    def world(self, solid=False):
        """Every drawn triangle (or every solid as (middle, size, matrix)) where it stands."""
        out = []
        for k, x, y, z, a in self.refs:
            m = Place.PIECES[k]
            c, s = math.cos(a), math.sin(a)
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
            if solid:
                for b in m.boxes:
                    d, e = math.cos(b[6]), math.sin(b[6])
                    out.append((R @ np.array(b[:3])+(x, y, z), np.array(b[3:6]), R @ np.array([[d, -e, 0], [e, d, 0], [0, 0, 1.]])))
                for h in m.hulls:
                    h = np.asarray(h)
                    lo, hi = h.min(0), h.max(0)
                    out.append((R @ ((lo+hi)/2)+(x, y, z), hi-lo, R))
            else:
                out += [r[0].reshape(-1, 3, 3) @ R.T+(x, y, z) for q, rows in m.parts.items() for r in rows]
        return out if solid else np.concatenate(out).astype("f4")


class Halls(Place):
    def __init__(self, name, mix=None, seed=0, ceilings=None):
        super().__init__(name)
        self.cells, self.edges, self.walls, self.stairs = {}, {}, {}, {}
        self.mix, self.g = dict(mix or MIX), bays.rng(f"{name}{seed}")
        self.ceilings = ceilings or dict(coffer=10, broken=.6)

    def room(self, i0, j0, nx, ny, z=0., high=H, floor=0, ceil=None, slab=None, name=None):
        if name:
            self.zones.append(dict(zone=name, lo=[(i0-.5)*B, (j0-.5)*B, z], hi=[(i0+nx-.5)*B, (j0+ny-.5)*B, z+min(high, H)]))
        for i in range(i0, i0+nx):
            for j in range(j0, j0+ny):
                self.cells[i, j, floor] = dict(z=float(z), high=float(high), ceil=ceil, slab=slab)
        return self

    hall = room

    def cut(self, *cells, floor=0):
        for c in cells:
            self.cells.pop((*c, floor), None)

    def stair(self, i, j, way, z=0., high=H, floor=0, ceil="plain"):
        self.cells[i, j, floor] = dict(z=float(z), high=high+UP, ceil=ceil, slab="none")
        self.stairs[i, j, floor] = way
        return self

    def set(self, i, j, floor=0, **k):
        self.cells[i, j, floor].update(k)

    def open(self, a, b, kind="door", floor=0):
        self.edges[frozenset(((*a, floor), (*b, floor)))] = (kind, (*a, floor))

    def wall(self, cell, side, kind, floor=0):
        """kind: a word of bays.wall, or None for no wall at all (something else stands there), or (key, maker)."""
        self.walls[(*cell, floor), side] = kind

    def lamp(self, cell, side, along=0., z=2.35, floor=0, watts=110.):
        """A welkynd lamp on a wall."""
        import works_ay
        c = self.cells[(*cell, floor)]
        dx, dy = SIDES[side]
        t = TURN[side]
        x, y = cell[0]*B+dx*B/2+math.cos(t)*along, cell[1]*B+dy*B/2+math.sin(t)*along
        self.put("AyWelkWall", works_ay.lamp_wall, x, y, c["z"]+z, t)
        self.light((x-dx*.42, y-dy*.42, c["z"]+z+.25), watts=watts, radius=6.5, why="welkynd lamp")

    def top(self, z0, z1, x, y, t, kind, both=False):
        """Strips of wall from a storey's head up to a ceiling."""
        n = round((z1-z0)/UP)
        for k in range(n):
            q = "top" if k == n-1 else "mid"
            self.put(f"AyStrip{q.title()}{'Two' if both else ''}", lambda q=q: bays.strip(q, both), x, y, z0+k*UP, t)

    def finish(self):
        C, g = self.cells, self.g
        names, w = list(self.mix), np.array(list(self.mix.values()), float)
        w = w/w.sum()
        cn, cw = list(self.ceilings), np.array(list(self.ceilings.values()), float)
        cw = cw/cw.sum()
        done, last = set(), {}
        for key, c in sorted(C.items()):
            i, j, f = key
            x, y, z, top = i*B, j*B, c["z"], c["z"]+c["high"]
            if key in self.stairs:
                self.put("AyStair", bays.stair, x, y, z, dict(n=0., w=math.pi/2, s=math.pi, e=-math.pi/2)[self.stairs[key]])
            elif c["slab"] != "none":
                k = c["slab"] or ("crack" if g.random() < .10 else "slab")
                n = int(g.integers(3))
                self.put(f"AyFloor{k.title()}{n}", lambda k=k, n=n: bays.floor(k, n), x, y, z, math.pi/2*int(g.integers(4)))
            k = c["ceil"] or cn[g.choice(len(cn), p=cw)]
            if k != "none":
                n = int(g.integers(3)) if k in ("broken", "raw") else 0
                quarter = int(g.integers(4))
                turn = math.pi/2*quarter
                if k == "raw":
                    # Only the texture is continuous across the uncut rock.
                    # Reuse pieces a whole number of sheet repeats apart.
                    tile = round(bays.TILE[bays.DARK]*1000)
                    u, v = round(x*1000) % tile, round(y*1000) % tile
                    frame = (u/1000, v/1000, turn)
                    self.put(f"AyCeilRaw{n}Q{quarter}U{u}V{v}",
                             lambda n=n, frame=frame: bays.ceiling("raw", n, frame=frame), x, y, top, turn)
                else:
                    self.put(f"AyCeil{k.title()}{n}", lambda k=k, n=n: bays.ceiling(k, n), x, y, top, turn)
            for s, (dx, dy) in SIDES.items():
                o = (i+dx, j+dy, f)
                ex, ey, t = x+dx*B/2, y+dy*B/2, TURN[s]
                e = C.get(o)
                if e is None:
                    k = self.walls.get((key, s), "?")
                    if k is None:
                        continue
                    if k == "?":
                        k = names[g.choice(len(names), p=w)]
                        if k in ("niche", "broken", "grate") and last.get(key[:1]+(s,)) == k:
                            k = "plain"
                        if key in self.stairs:
                            k = "plain"
                        last[key[:1]+(s,)] = k
                    if isinstance(k, tuple):
                        self.put(k[0], k[1], ex, ey, z, t)
                    else:
                        n = int(g.integers(3)) if k in ("plain", "broken", "raw", "begun") else 0
                        self.put(f"AyWall{k.title()}{n}", lambda k=k, n=n: bays.wall(k, n), ex, ey, z, t)
                    self.bays.append((ex, ey, z, t, k if isinstance(k, str) else k[0]))
                    self.top(z+H, top, ex, ey, t, k)
                    continue
                pair = frozenset((key, o))
                if pair in done:
                    continue
                done.add(pair)
                kind, own = self.edges.get(pair, (None, None))
                lo, hi = (key, o) if c["z"] <= e["z"] else (o, key)
                up = max(top, e["z"]+e["high"])
                if kind:
                    self.ways.append((ex, ey))
                    zz = max(c["z"], e["z"])
                    side = s if own == key else OTHER[s]     # the finished face and its half metre of stone: the stone stands in the bay named second
                    self.put(f"AyWall{kind.title()}", lambda k=kind: bays.wall(k), ex, ey, zz, TURN[side])
                    self.top(zz+H, up, ex, ey, TURN[side], kind, True)
                else:
                    st = self.stairs.get(lo)
                    d = C[hi]["z"]-C[lo]["z"]
                    joined = st and SIDES[st] == (hi[0]-lo[0], hi[1]-lo[1])
                    side = next(q for q, v in SIDES.items() if v == (hi[0]-lo[0], hi[1]-lo[1]))
                    if d > .1 and not joined:
                        for n in range(round(d/UP)):
                            self.put("AyLedge", bays.ledge, ex, ey, C[lo]["z"]+n*UP, TURN[side])
                    a, b = top, e["z"]+e["high"]
                    if abs(a-b) > .1:                         # the higher room sees the wall over the lower one's ceiling
                        tall = key if a > b else o
                        other = o if a > b else key
                        side = next(q for q, v in SIDES.items() if v == (other[0]-tall[0], other[1]-tall[1]))
                        self.top(min(a, b), max(a, b), ex, ey, TURN[side], "top")
        self._piers()
        self._seat_lamps()
        return self

    def _seat_lamps(self):
        """Only recessed bays need a long stem behind the lamp socket."""
        import works_ay
        depths = {"arch":.228, "niche":.445, "broken":.405}
        for i,(key,x,y,z,a) in enumerate(self.refs):
            if key != "AyWelkWall":
                continue
            for bx,by,bz,t,kind in self.bays:
                if (x,y)!=(bx,by) or not bz<z<bz+H or math.cos(t-a)<.999 or kind not in depths:
                    continue
                name = key+kind.title()
                if name not in Place.PIECES:
                    Place.PIECES[name] = works_ay.lamp_wall(depths[kind])
                self.refs[i] = (name,x,y,z,a)
                break

    def bearing(self, *cells):
        """Swap only fractured slabs under specified furniture bays after layout."""
        for i,(key,x,y,z,a) in enumerate(self.refs):
            if key.startswith("AyFloorCrack") and (round(x/B),round(y/B)) in cells:
                seed = int(key[-1])
                name = f"AyFloorSlab{seed}"
                if name not in Place.PIECES:
                    Place.PIECES[name] = bays.floor("slab", seed)
                self.refs[i] = (name,x,y,z,a)

    def _piers(self):
        """A pier on every line where walls meet: half between two bays, a quarter in a corner, three quarters round one."""
        C = self.cells
        nodes = {(i+a, j+b, f) for i, j, f in C for a in (0, 1) for b in (0, 1)}
        for i, j, f in sorted(nodes):                        # the node at the lower left of bay (i, j)
            q = [((i, j, f), 0.), ((i-1, j, f), math.pi/2), ((i-1, j-1, f), math.pi), ((i, j-1, f), -math.pi/2)]
            on = [k for k, _ in q if k in C]
            n = len(on)
            if n in (0, 4):
                continue
            x, y = i*B-B/2, j*B-B/2
            z0, z1 = min(C[k]["z"] for k in on), max(C[k]["z"]+C[k]["high"] for k in on)
            has = [k in C for k, _ in q]
            rows = []
            if n == 1:
                rows = [("in", q[has.index(True)][1])]
            elif n == 3:
                rows = [("out", {0: math.pi/2, 1: math.pi, 2: -math.pi/2, 3: 0.}[has.index(False)]+0.)]
            elif has[0] == has[2]:
                rows = [("in", a) for (k, a), v in zip(q, has) if v]
            else:
                a = next(k for k in range(4) if has[k] and has[(k+1) % 4])
                rows = [("half", {0: 0., 1: math.pi/2, 2: math.pi, 3: -math.pi/2}[a])]
            for arc, a in rows:
                self.put(f"AyPier{arc.title()}", lambda arc=arc: bays.pier(arc), x, y, z0, a)
                for k in range(round((z1-z0-H)/UP)):
                    self.put(f"AyPierUp{arc.title()}", lambda arc=arc: bays.pier_up(arc), x, y, z0+H+k*UP, a)


def ring_room(name, n=8, storeys=1, doors=(), kinds=("arch", "plain", "niche"), domed=2.8, mark=True, z=0., seed=0):
    """A round room or a shaft: n bays (8 or 12) about the origin. doors: {(storey, bay): 'door' or None}; bay i looks towards angle i/n of a turn from east."""
    import works_ay as W
    P, doors = Place(name), dict(doors)
    ap = W.SIDES_OF[n]
    for f in range(storeys):
        for i in range(n):
            a = i*math.tau/n
            k = doors.get((f, i), kinds[(i+f+seed) % len(kinds)])
            if k:
                P.put(f"AyWall{k.title()}0", lambda k=k: bays.wall(k, 0), ap*math.cos(a), ap*math.sin(a), z+f*H, a+math.pi/2)
            b, r = a+math.pi/n, ap/math.cos(math.pi/n)
            P.put("AyPierHalf", bays.pier, r*math.cos(b), r*math.sin(b), z+f*H, b+math.pi/2)
    P.put(f"AyRoundFloor{n}{int(mark)}", lambda: W.round_floor(n, mark=mark), 0, 0, z)
    if domed:
        P.put(f"AyDome{n}", lambda: W.dome(n, domed), 0, 0, z+storeys*H)
    P.zones.append(dict(zone=name, lo=[-ap*.8, -ap*.8, z], hi=[ap*.8, ap*.8, z+H]))
    return P


def write(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=1)+"\n")
