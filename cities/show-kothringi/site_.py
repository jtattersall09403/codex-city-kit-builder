"""The ground, the pieces, the rooms and the records of the Kothringi review scenes. A scene file places the kit's pieces and says what stands in each room;
everything written to draft/ is written here. Metres; angles in degrees unless a name says turn (radians). Each scene has its own middle on one ground."""
import contextlib
import hashlib
import importlib
import io
import json
import math
import types
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]/"kits/kothringi-stone")]
from ko_base import LOOKS, Mesh, turn  # noqa: E402,F401
from lite import fire  # noqa: E402

check = importlib.import_module("furnish.check")
U, PRE, CITY = 70., "ARGKo", "show-kothringi"
DRAFT = HERE/"draft"
D = math.pi/180
HELD = json.loads((HERE.parents[1]/"kits/core/furnish/held.json").read_text(encoding="utf-8"))["things"]
MEASURES = [json.loads(v) for v in (HERE.parents[1]/"kits/core/furnish/measures.jsonl").read_text(encoding="utf-8").splitlines()]
_T = json.loads((HERE.parents[1]/"kits/core/furnish/table.json").read_text(encoding="utf-8"))["pieces"]
def _size(p):
    v = p[0] if isinstance(p, list) else p
    return v["size"] if "size" in v else next(q["size"] for q in v["variants"])
SIZES = {k: [max(_size(q)[i] for q in (v if isinstance(v, list) else [v])) for i in range(3)] for k, v in _T.items()}
from ko_base import TILES as LOOK_TILE  # noqa: E402


def held(name):
    """The id of a held loose thing by its name, the game's own first. "book: TITLE" is that book."""
    if name.startswith("book: "):
        return next(r["id"] for r in map(json.loads, (HERE.parents[1]/"kits/core/furnish/books.jsonl").open(encoding="utf-8")) if r["title"].lower() == name[6:].lower())
    got = [k for k, v in HELD.items() if v["name"].lower() == name.lower()] or [r["id"] for r in MEASURES if r["name"].lower() == name.lower() and r["kind"] not in ("fixed", "container", "furniture")]
    if not got:
        raise KeyError(f"nothing held is called {name}")
    return min(got, key=lambda k: (not k.startswith("Skyrim.esm"), k))


class Made(dict):
    """The kit's models by name, each made when it is first asked for: a picture of one room makes that room's and no other."""
    def __init__(self):
        super().__init__()
        self.todo = {}

    def __contains__(self, k): return super().__contains__(k) or k in self.todo

    def __missing__(self, k):
        make = self.todo.pop(k)
        m = make() if callable(make) else make
        n, built = m.count, sum(len(P[0]) for q in ("KoField", "KoStone", "KoRock", "KoReed", "KoFibre", "KoGuard", "KoFigures", "KoCaptain") for P in m.parts.get(q, ()))
        if n > 6000 and built > .25*n or k.startswith("Line") and n > 6000:          # a wall, a tower, a roof or a cave's side: stones and straw in relief are what it is made of
            META[k]["big"] = True
        if n > 40000:                                        # a whole house with its roof, or a hall
            META[k]["kind"] = "hall"
        self[k] = m
        return m

    def then(self, k, f):
        """f(mesh) done to a model once it is made."""
        make = self.todo.get(k)
        if make is None:
            f(self[k])
            return
        def both():
            m = make() if callable(make) else make
            f(m)
            return m
        self.todo[k] = both

    def all(self):
        for k in list(self.todo): self[k]
        return self

    def items(self): return dict.items(self.all())
    def values(self): return dict.values(self.all())
    def keys(self): return dict.keys(self.all())
    def __iter__(self): return dict.__iter__(self.all())
    def __len__(self): return dict.__len__(self)+len(self.todo)


PIECES, META, SCENES = Made(), {}, {}


def piece(key, make, **meta):
    """One model of the kit, made once however often it is placed. make: a Mesh, or a function that gives one."""
    if key not in PIECES:
        META[key] = meta
        if callable(make) and getattr(make, "__closure__", None):      # made later, with what its names mean now: a loop has moved on by then
            def now(c):
                try: return types.CellType(c.cell_contents)
                except ValueError: return c
            make = types.FunctionType(make.__code__, make.__globals__, make.__name__, make.__defaults__, tuple(now(c) for c in make.__closure__))
        PIECES.todo[key] = make
    return key


def boxed(m, at=(0, 0, 0), a=0.):
    """A mesh's solids as boxes, for the furnishing check: a slanting hull becomes a row of upright slices."""
    R, at, out = turn(a), np.asarray(at, float), []
    for b in m.boxes:
        out.append((tuple(R @ np.array(b[:3])+at), tuple(b[3:6]), turn(b[6]+a)))
    for h in m.hulls:
        h = np.asarray(h, float)
        c = h-h.mean(0)
        w, v = np.linalg.eigh(np.cov(c[:, :2].T))
        b = math.atan2(v[1, 1], v[0, 1])
        q = h @ turn(b)
        lo, hi = q.min(0), q.max(0)
        n = max(1, math.ceil((hi[0]-lo[0])/.7)) if (hi[2]-lo[2]) > .5 or np.ptp(q[:, 2]) > .3 else 1
        E = np.linspace(lo[0], hi[0], n+1)
        from scipy.spatial import ConvexHull
        try:
            S = q[ConvexHull(q).simplices]
        except Exception:
            S = q[None, :3]
        for a0, a1 in zip(E, E[1:]):
            P = [q[(q[:, 0] >= a0-1e-6) & (q[:, 0] <= a1+1e-6)]]
            for x in (a0, a1):
                for i, j in ((0, 1), (1, 2), (2, 0)):
                    p, r = S[:, i], S[:, j]
                    k = (p[:, 0]-x)*(r[:, 0]-x) < 0
                    if k.any():
                        t = ((x-p[k, 0])/(r[k, 0]-p[k, 0]))[:, None]
                        P.append(p[k]+(r[k]-p[k])*t)
            P = np.concatenate(P)
            if len(P) < 3:
                continue
            l2, h2 = P.min(0), P.max(0)
            size = np.maximum(h2-l2, .01)
            out.append((tuple(R @ (turn(b) @ ((l2+h2)/2))+at), tuple(size), turn(a+b)))
    return out


TREES = (("tree", 10., 13.), ("tree", 9., 13.), ("tree", 11., 13.), ("tallpalm", 9., 14.), ("banana", 4.5, 7.))
LOW = (("fern", .7, 1.3), ("fern", .6, 1.1), ("leafy", .9, 1.9), ("shrub", 1., 2.), ("palm", 1.2, 2.4), ("fern", .8, 1.3))
FOOT = (("fern", .5, 1.1), ("fern", .6, 1.0), ("leafy", .7, 1.3), ("fern", .45, .8), ("flowering", .7, 1.1))


class Placed:
    """What stands in a scene or a room. Reading `refs` asks each model that stands there what hangs on its hooks: the bunches of herbs, each a thing of its own, harvested where it hangs."""
    @property
    def refs(self):
        ask, self._ask = getattr(self, "_ask", []), []
        for r in ask:
            for (hx, hy, hz), a, k in getattr(PIECES[r["key"]], "hooks", ()):
                c, s = math.cos(r["yaw"]), math.sin(r["yaw"])
                self._refs.append(dict(key=piece(f"HerbBunch{k}", lambda k=k: __import__("ko_dress").herb(k)), at=(r["at"][0]+c*hx-s*hy, r["at"][1]+s*hx+c*hy, r["at"][2]+hz), yaw=r["yaw"]+a, scale=1., what="a bunch of herbs to harvest", door=None))
        return self._refs

    @refs.setter
    def refs(self, v): self._refs, self._ask = v, []

    def lay(self, r):
        self._refs.append(r)
        self._ask.append(r)
        return r


class Scene(Placed):
    """One scene of the show: its middle, its own ground, and what stands on it."""
    def __init__(self, name, middle, ground, **said):
        self.name, self.o, self._g, self.said = name, np.array(middle, float), ground, said
        self.refs, self.fires, self.plants, self.doors, self.rooms, self.spaces, self.water = [], [], [], [], {}, {}, None
        SCENES[name] = self

    def g(self, x, y):
        return float(self._g(np.array([x], float), np.array([y], float))[0])

    def put(self, key, x, y, z=None, yaw=0., what="", scale=1., door=None):
        """A piece at a place of the scene; z None stands it on the ground."""
        return self.lay(dict(key=key, at=(float(x), float(y), self.g(x, y) if z is None else float(z)), yaw=float(yaw), scale=scale, what=what, door=door))

    def fire(self, i, kind, at, width=None, fixture="", outside=True, **k):
        self.fires.append(dict(id=f"{self.name}/{i}", kind=kind, at=list(map(float, at)), fixture=PRE+fixture if fixture else "built in", **({"width": width} if width else {}), **k))


    def grow(self, kinds, spots, seed=0, clear=()):
        """Plants of the ground at spots (x, y), each a kind of `kinds` ((kind, least, most), ...) in its turn; none where `clear` ((x, y, r), ...) says people walk or something stands."""
        g = np.random.default_rng(seed)
        clear = [*clear, *((e[0]+(l[0]-e[0])*t/max(math.hypot(l[0]-e[0], l[1]-e[1]), 1), e[1]+(l[1]-e[1])*t/max(math.hypot(l[0]-e[0], l[1]-e[1]), 1), 1.9+.12*t) for e, l, _ in getattr(self, "views", {}).values() for t in (0, 2.5, 5, 7.5))]      # nor before an eye that looks at the scene
        for x, y in spots:
            k, lo, hi = kinds[int(g.integers(len(kinds)))]
            if any(math.hypot(x-a, y-b) < r for a, b, r in clear) or (hi > 8 and self.seen(x, y, 2.6)) or (self.water is not None and self.g(x, y) < self.water+.12):
                continue
            self.plants.append(dict(id=f"{self.name}/g{len(self.plants)}", kind=k, at=[float(x), float(y), self.g(x, y)-.03], tall=round(float(g.uniform(lo, hi)), 2), turn=round(float(g.uniform(0, 6.28)), 2)))

    def seen(self, x, y, wide=3.6):
        """Whether a tree at (x, y) would stand between one of the scene's eyes and what it looks at."""
        for e, l, _ in getattr(self, "views", {}).values():
            a, b, p = np.array(e[:2], float), np.array(l[:2], float), np.array([x, y], float)
            L = np.linalg.norm(b-a)
            t = np.clip((p-a) @ (b-a)/L**2, 0, .92)
            if np.linalg.norm(p-a-(b-a)*t) < wide+.10*L*t+(3 if e[2] > 9 else 0):
                return True
        return False

    def forest(self, r0, r1, n, seed=0, gaps=(), clear=(), kinds=TREES):
        """Swamp trees crowding a scene, r0 to r1 from its middle, with their young and ferns between. gaps: (from, to) degrees left open to a view or the water."""
        g, got = np.random.default_rng(seed), []
        for _ in range(n*30):
            a, r = g.uniform(0, 360), r0+(r1-r0)*g.random()**1.4
            if len(got) == n:
                break
            if any((a-p) % 360 < (q-p) % 360 for p, q in gaps) or any(math.hypot(r*math.cos(a*D)-x, r*math.sin(a*D)-y) < 4.2 for x, y in got) or self.seen(r*math.cos(a*D), r*math.sin(a*D)):
                continue
            got.append((r*math.cos(a*D), r*math.sin(a*D)))
        self.grow(kinds, got, seed+1, clear)
        low = [(x+g.uniform(-3, 3), y+g.uniform(-3, 3)) for x, y in got for _ in range(3)]
        self.grow(LOW, low, seed+2, clear)


class Space(Placed):
    """A room, or an outdoor space, in its own metres: what is built in it, its reserved spots, its furniture by relation, its loose things."""
    def __init__(self, scene, name, title, about, kind, whose, by="Kothringi", outdoors=None, ambient=.10, tone=(1., .92, .82), tall=3.2, zone=None, exposure=.6):
        self.s, self.name, self.title, self.about, self.kind, self.whose, self.by = scene, name, title, about, kind, whose, by
        self.out = None if outdoors is None else np.array(outdoors, float)       # an outdoor space: its middle in the scene, x y z
        self.refs, self.res, self.things, self.fires, self.lights, self.doors, self.left, self.people, self.views, self.gives, self.plants = [], [], [], [], [], [], [], [], {}, [], []
        self.ambient, self.tone, self.tall, self.zone, self.exposure, self.water, self.arrival = ambient, tone, tall, zone, exposure, None, None
        (scene.rooms if outdoors is None else scene.spaces)[name] = self

    def put(self, key, x=0., y=0., z=0., yaw=0., what="", door=None):
        self.lay(dict(key=key, at=(float(x), float(y), float(z)), yaw=float(yaw), scale=1., what=what, door=door))

    def round(self, key, r, a, z=0., what=""):
        """A piece made to stand against a straight wall, set against a round one of radius r at a degrees, facing the middle."""
        self.put(key, r*math.cos(a*D), r*math.sin(a*D), z, a*D-math.pi/2, what)

    def spot(self, i, role, x, y, z, turn_, size, built=False):
        self.res.append(dict(role=role, id=i, position=[round(float(v), 3) for v in (x, y, z)]+[round(float((turn_+math.pi) % math.tau-math.pi), 4)], extent=[float(v) for v in size], built=built, **({"top": 0.} if role == "top" else {})))

    def arc(self, i, role, r, a, size, z=0., built=False, gap=.03):
        """A spot with its back to a round wall. A straight back stands off a curve by its own sagitta."""
        w, d = size[:2]
        k = r-(r-math.sqrt(max(r*r-(w/2)**2, 0)))-d/2-gap
        self.spot(i, role, k*math.cos(a*D), k*math.sin(a*D), z, a*D+math.pi/2, size, built)

    def door(self, slot, x, y, z, a, w, h, to, says, kind="entry", leaf=None, partner=None):
        """A way out whose threshold is at (x, y, z). a: degrees, the way one walks in through it."""
        t = a*D-math.pi/2
        far = 1.35 if kind == "trap" else 1.05              # clear of a hatch's rim
        arr = [x+far*math.cos(a*D), y+far*math.sin(a*D), z, t]
        self.doors.append(dict(slot=f"{self.s.name}/{slot}", base=PRE+(leaf or "Dark"), kind=kind, leaves=1, partner=partner or f"{self.s.name}/{slot}/out", to=to, position=[x, y, z, t], arrival=arr, clear=[w, h], says=says))
        if self.arrival is None:
            self.arrival = arr
        if leaf:
            c, s = math.cos(t), math.sin(t)
            self.put(leaf, x-c*w/2, y-s*w/2, z, t, "a door", door=f"{self.s.name}/{slot}")

    # ---- furniture and goods
    def stand(self, i, p, role, x, y, a, why, z=0., grow=.05, **k):
        """A held piece on a reserved spot of its own true size. a: degrees, the way its front looks."""
        w, d, h = SIZES[p]
        self.spot(i, "berth" if role == "bed" else role, x, y, z, a*D-math.pi/2, (w+grow, d+grow, h))
        self.it(i, p, role, why, fills=i, **k)

    def by_wall(self, i, p, role, r, a, why, z=0., **k):
        """The same with its back to a round wall of radius r, at a degrees, looking to the middle."""
        w, d, h = SIZES[p]
        q = r-(r-math.sqrt(max(r*r-(w/2+.03)**2, 0)))-d/2-.06
        self.stand(i, p, role, q*math.cos(a*D), q*math.sin(a*D), a+180, why, z, **k)

    def it(self, i, p, role, why, user=None, must=False, **put):
        extra = {k: put.pop(k) for k in ("owner", "contents", "lock", "made", "fixed") if k in put}
        self.things.append({"id": i, **({"piece": p} if p else {}), "role": role, "put": put, **({"user": user} if user else {}), **({"must": True} if must else {}), **extra, "why": why})

    def goods(self, i, on, kind, why, items, amount="some", owner=None, **put):
        w = {"wide": put.pop("wide")} if "wide" in put else {}
        self.things.append({"id": i, "role": "goods", "put": {"on": on} if on else put, **w, "goods": kind, "owner": owner or self.whose, "amount": amount, "items": [held(n) for n in items.split("|")], "why": why})

    def burning(self):
        """The fires as records: a torch that does not say it stands out toward the middle of the room."""
        for f in self.fires:
            if f["kind"] == "torch" and "out" not in f:
                v = -np.array(f["at"][:2], float)
                f["out"] = [round(float(x), 3) for x in v/max(np.linalg.norm(v), 1e-6)]
        return self.fires

    def flames(self, at, n=6, seed=0, spread=.22, lit=False, few=99):
        """Flames on the stubs that ko_dress.wax lays with the same numbers; lit: the first of them lights the room, the rest only burn."""
        import ko_dress
        for i, p in enumerate(ko_dress.wax(Mesh(), at, n, seed, spread)[:few]):
            self.fires.append(dict(id=f"wax{len(self.fires)}", kind="candle", fixture="built in", at=[round(float(v), 3) for v in p], light=bool(lit and i == 0), width=.035, high=.085, why="somebody still brings a light"))

    def view(self, name, eye, look, lens=20):
        self.views[name] = [list(map(float, eye)), list(map(float, look)), lens]

    # ---- records
    def solids(self):
        out = []
        for r in self.refs:
            if not r["door"]:
                out += boxed(PIECES[r["key"]], r["at"], r["yaw"])
        if self.out is not None:
            x0, y0, x1, y1 = self.zone
            for r in self.s.refs:
                p = np.array(r["at"])-self.out
                if math.hypot(p[0]-(x0+x1)/2, p[1]-(y0+y1)/2) < max(x1-x0, y1-y0)+14 and not r["door"]:
                    out += [b for b in boxed(PIECES[r["key"]], p, r["yaw"]) if x0-2 < b[0][0] < x1+2 and y0-2 < b[0][1] < y1+2 and -1.5 < b[0][2] < self.tall+1]
            k = .5
            for x in np.arange(x0-1.5, x1+1.6, k):
                for y in np.arange(y0-1.5, y1+1.6, k):
                    out.append(((x, y, self.s.g(x+self.out[0], y+self.out[1])-self.out[2]-.10), (k, k, .2), np.eye(3)))
        return out

    def world(self, p):
        q = np.asarray(p[:3], float)+(self.out if self.out is not None else 0)
        return [round(float(v), 1) for v in (q+[*self.s.o, 0.])*U]

    def settle(self, room, solids):
        """Free space for what stands badly: each held piece that a fault names is tried at the nearest spots round its own, and takes the first where the
        room has fewer faults. What it finds is kept in nudges/ by the piece's own first place, so a room that has not changed asks nothing again."""
        f = HERE/"nudges"/f"{self.name}.json"
        f.parent.mkdir(exist_ok=True)
        N = json.loads(f.read_text()) if f.exists() else {}
        spots = {r["id"]: r for r in self.res if not r["built"]}
        first = {i: list(r["position"]) for i, r in spots.items()}
        key = lambda i: f"{self.name}/{i}/"+",".join(f"{v:.2f}" for v in first[i])
        for i, r in spots.items():
            if key(i) in N:
                r["position"] = N[key(i)]
        def faults():
            import copy
            got = check.check(copy.deepcopy(room), dict(room=self.name, kind=self.kind, things=copy.deepcopy(self.things), left_free=self.left), solids)[0]
            return [(i, w) for i, w in got if "(no fault)" not in w and i != "room"]
        now = faults()
        budget = 60
        for turn_ in range(2):
            for i in list(dict.fromkeys(i for i, _ in now if i in spots)):
                r, best = spots[i], None
                p0 = list(r["position"])
                for d in (.15, .3, .5, .75, 1.05):
                    for a in range(8):
                        if budget <= 0:
                            break
                        q = [p0[0]+d*math.cos(a*math.pi/4), p0[1]+d*math.sin(a*math.pi/4), p0[2], p0[3]+(0 if (a+int(d*20)) % 3 else math.pi/2)]
                        r["position"] = [round(v, 4) for v in q]
                        budget -= 1
                        got = faults()
                        if len(got) < len(now) and not any(k == i for k, _ in got):
                            best = got
                            break
                    if best is not None or budget <= 0:
                        break
                if best is None:
                    r["position"] = p0
                else:
                    now = best
                    N[key(i)] = r["position"]
        f.write_text(json.dumps(N, indent=0, sort_keys=True)+"\n")

    def write(self, quiet=False):
        f = DRAFT/("rooms" if self.out is None else "outdoors")/self.name
        f.mkdir(parents=True, exist_ok=True)
        solids = self.solids()
        B = np.array([[*(np.array(c)-np.array(s)/2), *(np.array(c)+np.array(s)/2)] for c, s, _ in solids])
        lo, hi = B[:, :3].min(0), B[:, 3:].max(0)
        zone = self.zone or (lo[0]+.7, lo[1]+.7, hi[0]-.7, hi[1]-.7)
        r3 = lambda v: [round(float(x), 3) for x in v]
        arr = r3(self.arrival or (0, 0, 0, 0))
        rows = [dict(id=f"{CITY}/{self.name}/{i}-{r['key']}", mesh=PRE+r["key"], type="DOOR" if r["door"] else "STAT", slot=r["door"] and f"{CITY}/{r['door']}", position=r3(r["at"]), yaw=round(r["yaw"], 4), scale=1., section=f"{CITY}/{self.name}") for i, r in enumerate(self.refs)]
        for q in self.lights:                                    # what comes in at a window lights the floor and the far wall: a lamp close to the wall burns a white ring round the opening
            if q["kind"] == "daylight" and "window" in q.get("fixture", "") and not q.get("set"):
                q.update(at=[q["at"][0]*.62, q["at"][1] if self.name == "Barracks" else q["at"][1]*.62, q["at"][2]+.25], strength=round(q["strength"]*.8, 2), set=True)
        room = dict(shell=self.name, slot=f"{CITY}/{self.name}", scene=self.s.name, title=self.title, about=self.about, turn=0, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", operator=self.whose, built=dict(by=self.by, holder=self.whose),
                    gives=self.gives, arrival=arr, doors=[{**d, "slot": f"{CITY}/{d['slot']}", "partner": f"{CITY}/{d['partner']}", "position": r3(d["position"]), "arrival": r3(d["arrival"])} for d in self.doors], bounds=dict(lo=r3(lo), hi=r3(hi)),
                    zones=[dict(zone="A", lo=[*r3(zone[:2]), 0.], hi=[*r3(zone[2:]), self.tall], floor=round((zone[2]-zone[0])*(zone[3]-zone[1])*(.78 if self.out is None else 1), 1), headroom=min(self.tall, 3.))],
                    uses=[], serves=[], checks={}, routes={}, walls=[], views={k: v for k, v in self.views.items()}, reserves=self.res, fires=self.burning(), lights=self.lights, plants=self.plants, people=self.people, held=[],
                    ambient={k: [round(min(.5, self.ambient*q*c+.02), 3) for c in self.tone] for k, q in (("up", 1.15), ("down", .8), ("sides", 1.))}, mostLightsAtOneSpot=6, refs=rows)
        if self.out is not None:
            room.update(outdoors=True, world=self.world((0, 0, 0)), doors=[dict(slot="the way in", kind="way in", position=arr, arrival=arr)])
        if self.water is not None:
            room["water"] = self.water[4]
        self.settle(room, solids)
        furnish = dict(room=self.name, kind=self.kind, whose=self.whose, about=self.about, things=self.things, left_free=self.left)
        (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
        check.write_solids(f/"solids.json", solids)
        (f/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
        say = io.StringIO()
        with contextlib.redirect_stdout(say):
            try:
                check.main([str(f)])
            except SystemExit as e:
                print(e)
        if not quiet:
            print("==", self.name)
            print("\n".join(v[:260] for v in say.getvalue().strip().splitlines()[:26]))


def stable(*k):
    return hashlib.sha1("/".join(map(str, k)).encode()).hexdigest()[:16]
