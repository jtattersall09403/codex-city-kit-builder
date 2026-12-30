"""The show's records: pieces that stand outside, rooms, outdoor spaces, and the files the game's side reads. Every form comes from kits/lilmothiit-den; this only says where it stands.

A turn here is counter-clockwise from above. A thing that stands looks along its own +y, so what stands at a chamber's wall at the turn t and faces its middle has the turn t + 90 degrees.
"""
import contextlib
import hashlib
import importlib
import io
import json
import math
import os
from pathlib import Path

import numpy as np

import land
from land import HERE, U, world
from lite import collide, mesh  # noqa: F401

check = importlib.import_module("furnish.check")
DRAFT = Path(os.environ.get("LM_DRAFT") or HERE/"draft")      # one.py builds a scene alone, elsewhere
PRE, CITY = "ARGLm", "show-lilmothiit"
H = math.pi/2
r3 = lambda q: [round(float(v), 3) for v in q]
HELD = json.loads((HERE.parents[1]/"kits"/"core"/"furnish"/"held.json").read_text(encoding="utf-8"))["things"]


PIECES = json.loads((HERE.parents[1]/"kits"/"core"/"furnish"/"table.json").read_text(encoding="utf-8"))["pieces"]


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


BOOKS = {r["title"].lower(): r["id"] for r in map(json.loads, (HERE.parents[1]/"kits"/"core"/"furnish"/"books.jsonl").read_text(encoding="utf-8").splitlines())}


def held_id(name):
    """The id of a held thing by its name, or of a real book as `book: its title`."""
    if name.startswith("book: "):
        return BOOKS[name[6:].lower()]
    got = [k for k, v in HELD.items() if v["name"].lower() == name.lower()]
    if not got:
        raise SystemExit(f"no held thing is called {name}")
    return min(got, key=lambda k: (not k.startswith("Skyrim.esm"), k))


def item_of(k):
    """The row of the kit's items.json that a piece is, for what a player takes from where it hangs."""
    return {"item": "lilmothiit-den:"+{"HungBunchA": "hung-fern", "HungBunchB": "hung-weed", "HungBunchC": "hung-tuft", "HungEel": "hung-eel", "HungGourd": "hung-gourd", "SoftCushionOrange": "cushion-orange", "SoftCushionBrown": "cushion-brown", "SoftCushionPlain": "cushion-plain", "MouldShelf0": "mould-shelf-0", "MouldShelf1": "mould-shelf-1", "FoxMask0": "fox-mask-0", "FoxMask1": "fox-mask-1"}[k]} if k.startswith(("Hung", "FoxMask", "MouldShelf", "SoftCushion")) else {}


def moved(m, at):
    o = mesh.Mesh()
    o.add(m, tuple(-np.asarray(at, float)))
    if hasattr(m, "hang"):
        o.hang = [(k, tuple(np.asarray(p)-at), a) for k, p, a in m.hang]
    if hasattr(m, "more"):
        o.more = {k: moved(x, at) for k, x in m.more.items()}
    return o


def boxed(m, at=(0, 0, 0), a=0.):
    """A mesh's collision as boxes: a slanted hull becomes a row of upright slices. From Coldbrine."""
    R, at, out = spin(a), np.asarray(at, float), []
    for b in m.boxes:
        out.append((tuple(R @ np.array(b[:3])+at), tuple(b[3:6]), spin(b[6]+a)))
    for h in m.hulls:
        h = np.asarray(h, float)
        size = np.ptp(h, 0)
        climb = [abs(np.dot(h[:, i]-h[:, i].mean(), h[:, 2]-h[:, 2].mean()))/max(size[i], 1e-6) for i in (0, 1)]
        k = int(climb[1] > climb[0] if max(climb) > .01 else size[1] > size[0])
        n = max(6, math.ceil(max(size[k]/.35, size[2]/.2)))
        E = np.linspace(h[:, k].min(), h[:, k].max(), n+1)
        for lo, hi in zip(E, E[1:]):
            c = (lo+hi)/2
            q = [p+(r-p)*(c-p[k])/(r[k]-p[k]) for i, p in enumerate(h) for r in h[i+1:] if (p[k]-c)*(r[k]-c) < 0]
            if not q:
                continue
            q0, q1 = np.min(q, 0), np.max(q, 0)
            q0[k], q1[k] = lo, hi
            if min(q1-q0) > .005:
                out.append((tuple(R @ ((q0+q1)/2)+at), tuple(q1-q0), R))
    return out


class Pieces:
    """Models and where each stands."""
    def __init__(self):
        self.pieces, self.placed, self.big, self.doors = {}, [], {}, []

    def put(self, key, m, at=(0, 0, 0), a=0., big=None):
        """A model drawn round its own origin."""
        if key not in self.pieces:
            self.pieces[key] = m
            if big:
                self.big[key] = big
        self.placed.append((key, *map(float, at[:2]), float(a), float(at[2])))
        import den_room
        for kind, p, turn in getattr(m, "hang", ()):       # what a player takes hangs as a piece of its own
            q = np.asarray(at, float)+spin(a) @ np.asarray(p)
            self.put(kind, self.pieces.get(kind) or den_room.taken(kind), q, a+turn)
        for part, x in getattr(m, "more", {}).items():      # what grows into a wall is a model by itself: each stays small, and one of roots can go when it is far
            self.put(key+part, x, at, a)
        return m

    def here(self, key, m, at, big=None):
        """A model drawn where it stands: its origin is moved to `at`."""
        return self.put(key, moved(m, at), at, 0., big)


# ---------------------------------------------------------------- rows of furnish.json
def it(i, piece, role, why, user, **put):
    return dict(id=i, piece=piece, role=role, put=put, user=user, why=why)


def goods(i, on, kind, why, owner, items, amount="few", **put):
    wide = {"wide": put.pop("wide")} if "wide" in put else {}
    return dict(id=i, role="goods", put={"on": on} if on else put, **wide, goods=kind, owner=owner, amount=amount, items=[held_id(n) for n in items.split("|")], why=why)


def box(i, piece, contents, lock, why, owner, **put):
    return dict(id=i, piece=piece, role="container", put=put, owner=owner, contents=contents, lock=lock, why=why)


def write(f, room, furnish, solids, name):
    f.mkdir(parents=True, exist_ok=True)
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(f/"solids.json", solids)
    (f/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
    say = io.StringIO()
    with contextlib.redirect_stdout(say):
        try:
            check.main([str(f), "--plan", str(DRAFT/"maps"/f"plan-{name}.png")])
        except SystemExit as e:
            print(e)
    print("==", name)
    print(say.getvalue().rstrip())


class Room(Pieces):
    def __init__(self, name, title, about, kind, whose, ambient, free):
        super().__init__()
        self.name, self.title, self.about, self.kind, self.whose, self.ambient, self.free = name, title, about, kind, whose, ambient, free
        self.res, self.things, self.fires, self.lights, self.ways, self.views, self.zones, self.left, self.water, self.plants, self.people, self.gives = [], [], [], [], [], {}, [], [], [], [], [], {}

    # ---- where things stand
    def reserve(self, i, role, x, y, a, size, z=0., built=False):
        self.res.append(dict(id=i, role=role, position=[*r3((x, y, z)), round(math.remainder(a, math.tau), 4)], extent=list(size), built=built))
        return i

    def wall(self, i, c, t, size, role="store", gap=.10, z=0., built=False):
        """A spot for a thing `size` (wide, deep, high) with its back to a chamber's wall at the turn t. A wide thing stands out from the round wall as far as its corners need."""
        r = min(c.rz(.1), c.rz(min(size[2], c.H*.8)))-c.look.rough-gap
        d = math.sqrt(max(.01, r*r-(size[0]/2)**2))-size[1]/2
        p = c.at+c.dir(t)*d
        return self.reserve(i, role, p[0], p[1], t+H, size, c.at[2]+z, built)

    def by(self, c, t, r, a, piece, why, user, i=None, role="store", z=0.):
        """A held piece out in a chamber's floor, r from its middle at the turn t, looking along the turn a."""
        i = i or f"{piece.split()[-1]}-{len(self.things)}"
        w, d, h = PIECES[piece]["size"]
        self.spot(i, c, t, r, a, (round(w+.03, 2), round(d+.03, 2), round(h+.02, 2)), "chest" if role == "container" else role, z)
        self.things.append(it(i, piece, role, why, user, fills=i))
        return i

    def stand(self, c, t, piece, why, user, i=None, role="store", z=0., gap=.08):
        """A held piece with its back to a chamber's wall at the turn t: its spot is as large as itself."""
        i = i or f"{piece.split()[-1]}-{len(self.things)}"
        w, d, h = PIECES[piece]["size"]
        self.wall(i, c, t, (round(w+.03, 2), round(d+.03, 2), round(h+.02, 2)), "chest" if role == "container" else role, gap, z)
        self.things.append(it(i, piece, role, why, user, fills=i))
        return i

    def spot(self, i, c, t, r, a, size, role="store", z=0., built=False):
        p = c.at+c.dir(t)*r
        return self.reserve(i, role, p[0], p[1], a, size, c.at[2]+z, built)

    def top(self, i, p, a, size):
        """A built shelf: its top's middle, the turn from the chamber's middle to it, (wide, deep, room over it)."""
        self.reserve(i, "top", p[0], p[1], a+H, (size[0], size[1], size[2]), p[2], True)
        self.res[-1]["top"] = 0.                            # things lie at its foot: its height is the room over them
        return i

    def fill(self, name, tops, rows, who, z=0.):
        """Goods in a row of niches or along a bench: tops from den_room.niches or bench; rows of (why, items, amount), over and over."""
        for i, (p, a, *size) in enumerate(tops):
            why, items, *n = rows[i % len(rows)]
            self.top(f"{name}-{i}", p, a, size[0] if size else (.8, .42, .5))
            self.things.append(goods(f"{name}-g{i}", f"{name}-{i}", "household", why, who, items, n[0] if n else "few"))

    def zone(self, name, c, tall=None, k=.70):
        r = c.R*k
        self.zones.append(dict(zone=name, lo=r3(c.at-[r, r, 0]), hi=r3(c.at+[r, r, min(3., tall or c.H*.8)]), floor=round(math.pi*c.R**2, 1), headroom=round(min(3., c.H*.75), 2)))
        for s in "nesw":
            self.left.append(dict(id=f"wall-{name}-{s}", at=f"zone:{name}", wall=s, why="a round wall: what hangs and is cut in it follows the round"))

    def day(self, i, at, look, watts, colour=(.80, .90, 1.), radius=8., wide=.8, soft=.3, fixture="", shadow=True):
        self.lights.append(dict(id=i, kind="daylight", at=at, look=look, watts=watts, colour=colour, radius=radius, beam=wide, soft=soft, fixture=fixture, shadow=shadow))

    def glow(self, i, at, watts, colour, radius=6., soft=.6, fixture="", shadow=False):
        self.lights.append(dict(id=i, kind="glow", at=at, watts=watts, colour=colour, radius=radius, soft=soft, fixture=fixture, shadow=shadow))

    def lamp(self, i, at, kind="lantern", fixture="built in", **k):
        self.fires.append(dict(id=i, kind=kind, at=r3(at), light=True, fixture=fixture, **k))

    def door(self, slot, key, partner, at, a, w, h, says, kind="entry", back=1.15, leaf=True):
        """A way in. at: the foot of its leaf; a: the turn it is walked in by."""
        d = np.array([math.cos(a), math.sin(a), 0])
        arr = np.asarray(at, float)+d*back
        self.ways.append(dict(slot=f"{CITY}/{slot}/in", base=PRE+key, kind=kind, leaves=1, partner=f"{CITY}/{slot}", position=[*r3(at), round(math.remainder(a-H, math.tau), 4)], arrival=[*r3(arr), round(math.remainder(a-H, math.tau), 4)], clear=[w, h], says=says))
        if leaf:
            self.doors.append((key, partner))

    def view(self, name, eye, look, lens=22, exposure=0.):
        self.views[name] = (tuple(map(float, eye)), tuple(map(float, look)), lens, exposure)

    # ---- written
    def refs(self):
        out = []
        slot = {tuple(r3(w["position"][:3])): w["slot"] for w in self.ways}
        for k, x, y, a, z in self.placed:
            i = hashlib.sha1(f"{self.name} {k} {x:.2f} {y:.2f} {z:.2f} {a:.2f}".encode()).hexdigest()[:16]
            s = slot.get(tuple(r3((x, y, z)))) if "Door" in k else None
            out.append(dict(id=f"{CITY}/{i}", mesh=PRE+k, type="DOOR" if s else "STAT", slot=s, position=r3((x, y, z)), yaw=round(math.remainder(a, math.tau), 5), scale=1., section=f"{CITY}/{self.name}", **item_of(k)))
        return out

    def solids(self):
        return [q for k, x, y, a, z in self.placed for q in boxed(self.pieces[k], (x, y, z), a)]

    def triangles(self, firm=False):
        """firm: without what is called Soft (mats, cushions, dead leaves), on which things may stand."""
        return np.concatenate([np.concatenate([r[0] for rows in self.pieces[k].parts.values() for r in rows]).reshape(-1, 3) @ spin(a).T+(x, y, z) for k, x, y, a, z in self.placed if not (firm and k.startswith("Soft"))]).reshape(-1, 3, 3)

    def write(self):
        T, S = self.triangles(), self.solids()
        amb = {k: list(v) for k, v in zip(("up", "down", "sides"), self.ambient)}
        room = dict(shell=self.name, slot=f"{CITY}/{self.name}", title=self.title, turn=0, about=self.about, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", ambient=amb,
                    built={"for": self.whose, "by": "Lilmothiit", "holder": self.whose}, gives=self.gives, operator=self.whose, ref_frame="metres-ccw", arrival=self.ways[0]["arrival"], doors=self.ways, bounds=dict(lo=r3(T.min((0, 1))), hi=r3(T.max((0, 1)))),
                    zones=self.zones, checks={}, routes={}, views={k: [list(v[0]), list(v[1]), v[2]] for k, v in self.views.items()}, uses=[], serves=[], reserves=self.res, held=[], walls=[], windows=[], plants=self.plants, fires=self.fires, water=self.water[0]['level'] if self.water else None, waters=self.water,
                    lights=[dict(kind=q["kind"], id=q["id"], at=r3(q["at"]), radius=q["radius"], strength=round(q["watts"]/300, 2), colour=list(q["colour"]), shadow=bool(q["shadow"]), fixture=q["fixture"], **({"look": r3(q["look"])} if "look" in q else {})) for q in self.lights],
                    people=self.people, faults=[], refs=self.refs(), cost=dict(triangles=sum(self.pieces[k].count for k, *_ in self.placed), draws=sum(len(self.pieces[k].merged()) for k, *_ in self.placed), placed=len(self.placed), models=len(self.pieces), solids=len(S)))
        d = DRAFT/"rooms"/self.name
        d.mkdir(parents=True, exist_ok=True)
        np.save(d/"shell.npy", self.triangles(True).astype("f4"))
        write(d, room, dict(room=self.name, kind=self.kind, whose="household", about=self.about, things=self.things, left_free=[dict(id="open", at=f"zone:{self.zones[0]['zone']}", why=self.free), *self.left]), S, self.name)


class Site(Pieces):
    """All that stands outside, in the show's own ground."""
    def __init__(self):
        super().__init__()
        self.sections, self.fires, self.plants, self.water, self.slots, self.spaces, self.hist = {}, [], [], [], [], [], []
        self.section = ""

    def put(self, key, m, at=(0, 0, 0), a=0., big=None):
        self.sections[len(self.placed)] = self.section
        return super().put(key, m, at, a, big)

    def slot(self, slot, building, key, at, a, h, what, step=1.4):
        """The outside of a door: at its foot, a the turn it looks out by."""
        d = np.array([math.cos(a), math.sin(a), 0])
        arr = np.asarray(at, float)+d*step
        arr[2] = max(float(land.ground(*arr[:2])), arr[2]-.3)
        s = f"{CITY}/{slot}"
        self.slots.append(dict(id=s, slot=s, building=building, kind="entry", key=PRE+key, pos=world(*at), turn=round(-math.remainder(a-H, math.tau), 4), middle=world(at[0], at[1], at[2]+h/2), arrival=world(*arr), facing=round(-math.remainder(a-H, math.tau), 4), what=what, partner=s+"/in"))

    def smoke(self, i, at, fixture):
        self.fires.append(dict(id=f"{CITY}/{i}", kind="smoke", at=world(*at), fixture=PRE+fixture))

    def lamp(self, i, at, kind="lantern", fixture="built in", **k):
        self.fires.append(dict(id=f"{CITY}/{i}", kind=kind, at=world(*at), light=True, fixture=fixture, **k))

    def plant(self, kind, x, y, tall, turn=0., wide=None):
        self.plants.append(dict(id=f"{CITY}/plant-{len(self.plants)+1}", kind=kind, at=world(x, y, float(land.ground(x, y))), tall=round(float(tall), 2), turn=round(float(turn), 2)))

    def refs(self):
        out = []
        for n, (k, x, y, a, z) in enumerate(self.placed):
            i = hashlib.sha1(f"{k} {x:.2f} {y:.2f} {z:.2f} {a:.2f}".encode()).hexdigest()[:16]
            out.append(dict(id=f"{CITY}/{i}", key=PRE+k, section=f"{CITY}/{self.sections.get(n, '')}", pos=world(x, y, z), turn=round(-math.remainder(a, math.tau), 6), scale=1., what=k, **item_of(k)))
        ids = [r["id"] for r in out]
        assert len(set(ids)) == len(ids), "two pieces share one id"
        return out


class Space:
    """An outdoor space, furnished as a room: written about the world's axes, its metres from (x, y) and its own floor."""
    def __init__(self, site, name, title, about, x, y, half, use="yard", whose="whoever passes", z=None, kind="works", tall=3., ground=True):
        self.site, self.name, self.title, self.about, self.o, self.use, self.whose, self.kind, self.tall = site, name, title, about, np.array([x, y], float), use, whose, kind, tall
        self.z = float(land.ground(x, y)) if z is None else z
        self.half = (half, half) if np.isscalar(half) else half
        self.res, self.things, self.left, self.solids, self.fires = [], [], [], [], []
        hx, hy = self.half
        for k, px, py, a, pz in site.placed:
            m = site.pieces[k]
            if not (m.boxes or m.hulls) or math.hypot(px-x, py-y) > 60:
                continue
            for c, s, Q in boxed(m, (px, py, pz), a):
                p = np.array(c)-[x, y, self.z]
                q = max(s[:2])/2+1.6
                if abs(p[0]) < hx+q and abs(p[1]) < hy+q and p[2]-s[2]/2 < tall and p[2]+s[2]/2 > -1.5:
                    self.solids.append((tuple(p), s, Q))
        if ground:
            st = .25
            for u in np.arange(-hx-1.4, hx+1.45, st):
                for v in np.arange(-hy-1.4, hy+1.45, st):
                    self.solids.append(((u, v, float(land.ground(x+u, y+v))-self.z-.1), (st, st, .2), np.eye(3)))

    def under(self, u, v, most=.8):
        t = [c[2]+s[2]/2 for c, s, Q in self.solids if (abs(Q.T @ (np.array([u, v, 0])-[c[0], c[1], 0]))[:2] <= np.array(s[:2])/2+1e-6).all() and c[2]+s[2]/2 < most]
        return float(max(t)) if t else 0.

    def reserve(self, i, role, u, v, a, size, reach=.8, built=False, z=None):
        """A spot on the most level ground within reach."""
        def rough(p):
            h = [self.under(p[0]+x, p[1]+y) for x in (-.4, 0, .4) for y in (-.4, 0, .4)]
            return max(h)-min(h)+.03*math.hypot(p[0]-u, p[1]-v)
        if reach and not built:
            u, v = min(((u+x, v+y) for x in np.arange(-reach, reach+.01, .2) for y in np.arange(-reach, reach+.01, .2)), key=rough)
        self.res.append(dict(id=i, role=role, position=[*r3((u, v, self.under(u, v) if z is None else z)), round(math.remainder(a, math.tau), 4)], extent=list(size), built=built))
        return i

    def write(self, way, free, left=()):
        """way: (u, v, turn) of whoever comes in."""
        hx, hy = self.half
        w = [*r3((way[0], way[1], self.under(way[0], way[1]))), round(way[2], 4)]
        room = dict(shell=self.name, title=self.title, outdoors=True, about=self.about, world=world(*self.o, self.z), turn=0, operator=self.whose, arrival=w, doors=[dict(slot="the way in", kind="way in", position=w, arrival=w)], checks={}, views={}, lights=[], fires=self.fires,
                    reserves=self.res, zones=[dict(zone="A", lo=[-hx, -hy, 0.], hi=[hx, hy, self.tall], floor=round(4*hx*hy, 1), headroom=3.)], uses=[], serves=[], walls=[], people=[], held=[], built=dict(by="Lilmothiit"))
        write(DRAFT/"outdoors"/self.name, room, dict(room=self.name, kind=self.kind, whose="household", about=self.about, **({"no_loose": self.no_loose} if getattr(self, "no_loose", None) else {}), things=self.things, left_free=[dict(id="open", at="zone:A", why=free), *[dict(id=f"wall-{s}", at="zone:A", wall=s, why="open ground") for s in "nesw"], *left]), self.solids, self.name)
        c = [world(self.o[0]+u, self.o[1]+v)[:2] for u, v in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
        a, b = world(self.o[0]+way[0], self.o[1]+way[1], self.z+w[2]), world(*self.o, self.z)
        self.site.spaces.append(dict(id=self.name, name=self.title, use=self.use, **{"for": self.about}, holder=self.whose, ground=round(self.z*U, 1), outline=c, ways_in=[dict(at=a, **{"from": "the way", "main": True})], ways=[dict(line=[a, b], wide=1.2, **{"for": "people"})],
                                     pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=[*a[:2], round(a[2]+1.65*U, 1)], target=[*b[:2], round(b[2]+U, 1)])]))
