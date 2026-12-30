"""The bench the five scenes are written on: an outside (`Site`) and its insides (`Room`), both in metres, and everything our side reads of them.

A piece is a name and a maker; the same name is the same model wherever it stands. Turns are radians, counter-clockwise from above; a kit piece looks to -y."""
import contextlib
import hashlib
import importlib
import io
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT/"kits"/"velothi-stone"
sys.path[:0] = [str(p) for p in (HERE, ROOT/"kits"/"core", KIT) if str(p) not in sys.path]
import vs_stock as S  # noqa: E402
import vs_made as M  # noqa: E402
import vs_tower as T  # noqa: E402
from vs_stock import Mesh  # noqa: E402
from lite import fire  # noqa: E402
import land  # noqa: E402

DRAFT, U, PRE, NAME = HERE/"draft", 70., "ARGVs", "Velothi"
FOLDER = f"Argonia\\{NAME}"
PIECES, BIG, SITES, ROOMS = {}, set(), [], []
HELD = json.loads((ROOT/"kits/core/furnish/held.json").read_text())["things"]
MEASURED = {q["id"]: q for q in map(json.loads, (ROOT/"kits/core/furnish/measures.jsonl").read_text().splitlines())}
TABLE = json.loads((ROOT/"kits/core/furnish/table.json").read_text())["pieces"]
r3 = lambda q: [round(float(v), 3) for v in q]
wrap = lambda a: round(float((a+math.pi) % math.tau-math.pi), 4)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def turned(refs, x=0., y=0., a=0., z=0.):
    """Placements carried to (x, y, z) and turned by a about it."""
    R = spin(a)
    return [(k, *(R @ np.array([px, py, 0.]))[:2]+np.array([x, y]), t+a, pz+z) for k, px, py, t, pz in refs]


def flat(rows):
    return [(k, float(x), float(y), float(a), float(z)) for k, x, y, a, z in rows]


def held(name):
    if ":" in name:
        return name
    q = [k for k, v in HELD.items() if v["name"] == name]
    if not q:
        raise KeyError(f"no held thing is called {name}")
    return min(q, key=lambda k: (not k.startswith("Skyrim.esm"), k))


class Bench:
    def __init__(self):
        self.refs, self.fires, self.lights, self.whats = [], [], [], {}

    def put(self, key, make, x=0., y=0., a=0., z=0., big=False):
        if make is not None:
            PIECES.setdefault(key, make)
        if big:
            BIG.add(key)
        self.refs.append((key, float(x), float(y), float(a), float(z)))

    def many(self, P, R, x=0., y=0., a=0., z=0.):
        for k, v in P.items():
            PIECES.setdefault(k, v)
        self.refs += [(k, float(px), float(py), float(t), float(pz)) for k, px, py, t, pz in turned(R, x, y, a, z)]

    def day(self, id, x, y, z, reach=4., strength=1., colour=(.80, .90, 1.)):
        """Day through glass or a shaft, just inside its opening. Reach is in metres."""
        self.lights.append(dict(id=id, kind="daylight", at=r3((x, y, z)), reach=reach,
                                strength=strength, colour=r3(colour), shadow=False))

    def lamp(self, i, kind, x, y, z, a=0., drop=1.2, light=True, why="its neighbour lights the spot", colour=(1., .53, .38), upright=False):
        """A lamp of the kit where it stands or hangs, and the row for its flame."""
        k = f"Lamp{kind.title()}{round(drop*10) if kind in ('cage', 'star') else ''}"
        if upright:
            k += "Upright"
        self.put(k, lambda: M.lamp(kind, drop, upright), x, y, a, z)
        p = spin(a) @ np.array(M.LIGHT[kind](drop), float)+[x, y, z]
        self.fire(i, "lantern", p, None, k, light, colour=r3(colour), **({} if light else {"why": why}))

    def fire(self, i, kind, at, width, fixture, light=True, **k):
        spec = fire.KINDS[kind]
        if width is not None:
            k["width"] = width
        if "reach" in spec:
            outside = isinstance(self, Site)
            k.setdefault("reach", fire.OUTDOORS.get(kind, spec["reach"]) if outside else spec["reach"])
            k.setdefault("colour", r3(spec["colour"]))
            k.setdefault("strength", 1. if light else 0.)
            if outside:
                k["shadow"] = False
        self.fires.append(dict(id=i, kind=kind, at=r3(at), light=light, fixture=PRE+fixture if fixture != "built in" else fixture, **k))


class Site(Bench):
    """One scene's outside, about its own middle."""
    def __init__(self, sid, centre):
        super().__init__()
        self.id, self.c, self.doors, self.spaces, self.waters = sid, np.array(centre, float), [], [], []
        SITES.append(self)

    def g(self, x, y):
        return float(land.ground(x+self.c[0], y+self.c[1]))

    def on(self, key, make, x, y, a=0., down=0., big=False):
        self.put(key, make, x, y, a, self.g(x, y)-down, big)

    def door(self, slot, room, x, y, z, a, kind="entry", says="", out=1.3, key="Leaf"):
        """The leaf in an opening of the kit; a: the turn of the wall it is in, whose outer side is -y. slot names both ends: slot and slot/in."""
        self.put(key, T.leaf if key == "Leaf" else None, x, y, a, z)
        arr = spin(a) @ np.array([0, -out, 0.])+[x, y, z]
        self.doors.append(dict(slot=slot, room=room, kind=kind, at=[x, y, z], a=a, arrival=[*arr], facing=a+math.pi, key=key, says=says))


class Room(Bench):
    """One inside, about its own origin."""
    def __init__(self, name, title, site, kind, whose, about, gives, lives=(), haze=0., ambient=(.16, .15, .16), hour="any"):
        super().__init__()
        self.name, self.title, self.site, self.kind, self.whose, self.about, self.gives = name, title, site, kind, whose, about, gives
        self.lives, self.haze, self.ambient = list(lives), haze, ambient
        self.doors, self.zones, self.res, self.things, self.left, self.water, self.narrow, self.views, self.held = [], [], [], [], [], None, [], {}, []
        ROOMS.append(self)

    def door(self, slot, x, y, z, a, says, partner=None, kind="entry", inn=1.25, key="Leaf"):
        """a: the turn of the wall the door is in, whose room side is -y, as with a kit piece that looks into the room."""
        self.put(key, T.leaf if key == "Leaf" else None, x, y, a, z)
        arr = spin(a) @ np.array([0, -inn, 0.])+[x, y, z]
        self.doors.append(dict(slot=slot, kind=kind, at=[x, y, z], a=a, arrival=[*arr], facing=a+math.pi, says=says, partner=partner, key=key))

    def zone(self, z, lo, hi):
        self.zones.append(dict(zone=z, lo=r3(lo), hi=r3(hi), floor=round((hi[0]-lo[0])*(hi[1]-lo[1]), 1), headroom=round(min(hi[2]-lo[2], 3.), 2)))

    def top(self, i, x, y, z, a, size, items=None, kind="household", why="", owner=None, amount="some"):
        """A built top, and what lies on it. a: a thing on it looks to its own +y turned by a."""
        # The support is the board itself. Clearance belongs above it.
        width, depth, head = size
        thickness = .02 if z <= .02 else min(.12, z)
        self.res.append(dict(id=i, role="top", position=[*r3((x, y, z-thickness)), wrap(a)],
                             extent=r3((width, depth, thickness)), head=round(head, 3), built=True))
        if items:
            self.goods(i+"-goods", kind, why, items, owner, amount, on=i)

    def stand(self, i, piece, x, y, a=0., role="store", why="", z=0., user=None, size=None, must=False, head=None, **k):
        """A held piece of table.json on its spot. a = 0: it looks to +y."""
        s = size or TABLE[piece]["size"]
        self.res.append(dict(id=i+".spot", role={"bed": "berth", "container": "chest"}.get(role, role), position=[*r3((x, y, z)), wrap(a)], extent=[round(s[0]+.06, 3), round(s[1]+.06, 3), round(s[2], 3)], built=False))
        self.things.append(dict(id=i, piece=piece, role=role, put={"fills": i+".spot", **({"head": head} if head else {})}, **({"owner": user or self.whose} if role == "container" else {"user": user or self.whose}), **({"must": True} if must else {}), why=why, **k))

    def rank(self, x, y, way, look, pieces, z=0., gap=.10, user=None):
        """Held pieces side by side along a wall: from (x, y) going along `way` (radians), each looking to `look`. pieces: (id, piece, why) or (id, piece, why, {more}); a number is a gap. x, y is the wall's own line."""
        e, f = np.array([math.cos(way), math.sin(way)]), np.array([-math.sin(look), math.cos(look)])
        t = 0.
        for q in pieces:
            if isinstance(q, (int, float)):
                t += q
                continue
            i, p, why, more = (*q, {})[:4]
            w, d = TABLE[p]["size"][:2]
            c = np.array([x, y])+e*(t+w/2)+f*(d/2+.09)
            role = more.pop("role", None) or {"bed": "bed", "seat": "seat", "table": "table", "shelf": "store", "container": "container"}.get(TABLE[p]["kind"], "store")
            self.stand(i, p, float(c[0]), float(c[1]), look, role, why, z, user=more.pop("user", user), **more)
            t += w+gap

    def goods(self, i, kind, why, items, owner=None, amount="some", wide=None, **put):
        q = dict(id=i, role="goods", put=put, goods=kind, owner=owner or self.whose, amount=amount, items=[held(n) for n in items.split("|")], why=why)
        if wide:
            q["wide"] = wide
        self.things.append(q)

    def hold(self, i, item, x, y, z, a=0., why=""):
        """Single goods with an exact pose, or a standing urn. The explorer reads item directly in room.held."""
        measure = MEASURED[item]
        role = "container" if measure["kind"] == "container" else "goods"
        self.held.append(dict(id=i, want=measure["name"], role=role, items=[item], item=item, at=r3((x, y, z)), turn=wrap(a), why=why))

    def thing(self, i, piece, role, why, user=None, **put):
        self.things.append(dict(id=i, piece=piece, role=role, put=put, user=user or self.whose, why=why))

    def free(self, i, why, at="zone:A", **k):
        self.left.append(dict(id=i, at=at, why=why, **k))

    def hall(self, name, bays, w, first, last, x=0., y=0., a=0., z=0., seed=0, zone=None):
        """A hall of the kit with its shelves as tops: {shelf id: ...} in self.res, named <name>-<bay><w|e>-<low|high>."""
        import vs_hall as H
        P, R = H.hall(name, bays, w, first, last, seed)
        self.many(P, R, x, y, a, z)
        Q = spin(a)
        for i, s in enumerate(bays.split()):
            for side, k in zip((-1, 1), s):
                for n, h, width, depth, tall in H.shelf_tops(k, H.bay_variant(i, seed), side):
                    p = Q @ np.array([side*(w/2+.46), (i+.5)*H.BAY, 0.])+[x, y, z+h]
                    self.top(f"{name}-{i}{'w' if side < 0 else 'e'}-{n}", *p,
                             a+(-math.pi/2 if side < 0 else math.pi/2), (width, depth, tall))
        n = len(bays.split())*H.BAY
        C = np.array([Q @ np.array([sx*w/2, v, 0.]) for sx in (-1, 1) for v in (0, n)])+[x, y, z]
        self.zone(zone or name, C.min(0), [*C.max(0)[:2], z+3.])


# ---- models: made once and remembered ---------------------------------------------------------------------------------------------------
def signature():
    h = hashlib.sha1()
    for f in sorted([*KIT.glob("vs_*.py"), ROOT/"kits/core/lite/mesh.py", ROOT/"kits/core/lite/craft.py", ROOT/"kits/core/lite/parts.py"]):
        if f.name != "vs_sheets.py":
            h.update(f.read_bytes())
    # A kit maker may close over a width, trim or lip set by a scene.
    # Such a change can leave both its triangle count and its key intact.
    for name in ("place", "land", "founders", "farm_work", "farm_home", "feeding", *land.SCENES):
        src = HERE/(name+".py")
        if src.is_file():
            h.update(src.read_bytes())
    return h.hexdigest()


def models(keys=None):
    """{key: Mesh} as made. A kit piece is kept while the kit's code stands; a scene's own masses are kept while the scene's does."""
    f = DRAFT/"work"/"made.pkl"
    f.parent.mkdir(parents=True, exist_ok=True)
    old = pickle.loads(f.read_bytes()) if f.exists() else {}
    s, out, new = signature(), {}, False
    for k in keys or PIECES:
        q = old.get(k)
        if not q or q[0] != s:
            m = PIECES[k]()
            q = old[k] = (s, m.parts, m.boxes, m.hulls)
            new = True
        m = Mesh()
        m.parts, m.boxes, m.hulls = {a: list(b) for a, b in q[1].items()}, q[2], q[3]
        out[k] = m
    if new:
        f.write_bytes(pickle.dumps(old))
    return out


def load(*names):
    """The scenes named, or all of them."""
    for n in names or land.SCENES:
        importlib.import_module(n)


def solids_of(m, at=(0, 0, 0), a=0.):
    """A mesh's collision as boxes: a slanted hull becomes a row of upright slices."""
    R, at, out = spin(a), np.asarray(at, float), []
    for b in m.boxes:
        out.append((tuple(R @ np.array(b[:3])+at), tuple(b[3:6]), spin(b[6]+a)))
    for h in m.hulls:
        h = np.asarray(h, float)
        size = np.ptp(h, 0)
        climb = [abs(np.dot(h[:, i]-h[:, i].mean(), h[:, 2]-h[:, 2].mean()))/max(size[i], 1e-6) for i in (0, 1)]
        k = int(climb[1] > climb[0] if max(climb) > .01 else size[1] > size[0])
        n = max(4, math.ceil(size[2]/.2)) if size[2] > .62 or max(climb) > .5 else 1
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


# ---- what our side reads ------------------------------------------------------------------------------------------------------------------
def ident(*a):
    return "velothi/"+hashlib.md5("|".join(map(str, a)).encode()).hexdigest()[:16]


def write_room(r, P):
    d = DRAFT/"rooms"/r.name
    d.mkdir(parents=True, exist_ok=True)
    solids, tri = [], []
    for k, x, y, a, z in r.refs:
        if k == "Leaf" or k == "Hatch":
            continue
        solids += solids_of(P[k], (x, y, z), a)
        R = spin(a)
        for rows in P[k].parts.values():
            for q in rows:
                tri.append(np.asarray(q[0], float) @ R.T+[x, y, z])
    lo, hi = np.min([z["lo"] for z in r.zones], 0), np.max([z["hi"] for z in r.zones], 0)
    doors = [dict(slot=q["slot"]+"/in" if r.site and q["partner"] is None else q["slot"], base=PRE+q["key"], kind=q["kind"], leaves=1, partner=q["partner"] or q["slot"], position=[*r3(q["at"]), wrap(q["a"])], arrival=[*r3(q["arrival"]), wrap(q["facing"])],
                  clear=[1.2, 2.5], says=q["says"]) for q in r.doors]
    day = [q for q in r.lights]
    room = dict(shell=r.name, ref_frame="metres-ccw", slot="velothi/"+r.name, title=r.title, turn=0, about=r.about, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y",
                ambient=dict(up=[v*1.1 for v in r.ambient], down=[v*.8 for v in r.ambient], sides=list(r.ambient)), haze=r.haze, built=dict(by="Dunmer", holder=r.whose, **{"for": r.whose}), gives=r.gives,
                lives=r.lives, operator=r.whose, arrival=doors[0]["arrival"], doors=doors, bounds=dict(lo=r3(lo), hi=r3(hi)), zones=r.zones, checks={}, routes={}, views={}, uses=[], serves=[], reserves=r.res, spots=[], walls=[], windows=[], plants=[],
                fires=r.fires, lights=day, **({} if r.water is None else {"water": r.water}), people=[], held=r.held,
                refs=[dict(id=ident(r.name, k, r3((x, y, z)), round(a, 3)), mesh=PRE+k, type="DOOR" if k in ("Leaf", "Hatch") else "STAT", slot=None, position=r3((x, y, z)), yaw=round(math.remainder(a, math.tau), 5), scale=1., section="velothi/"+r.name) for k, x, y, a, z in r.refs])
    for q in room["refs"]:                                  # a leaf carries its door's slot
        if q["type"] == "DOOR":
            q["slot"] = min(doors, key=lambda e: math.dist(e["position"][:3], q["position"]))["slot"]
    furnish = dict(room=r.name, kind=r.kind, whose=r.whose, about=r.about, narrow=r.narrow, things=r.things, left_free=r.left)
    if getattr(r, "no_loose", None):
        furnish["no_loose"] = r.no_loose
    return prove(d, room, furnish, solids, np.concatenate(tri).reshape(-1, 3, 3))


def prove(d, room, furnish, solids, tri=None):
    """The three files, and what the shared check says of them, one line a fault."""
    check = importlib.import_module("furnish.check")
    d.mkdir(parents=True, exist_ok=True)
    (d/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(d/"solids.json", solids)
    if tri is not None:
        np.save(d/"shell.npy", tri.astype("f4"))
    (d/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
    say = io.StringIO()
    with contextlib.redirect_stdout(say):
        try:
            check.main([str(d), "--plan", str(DRAFT/"work"/f"plan-{d.name}.png")])
        except SystemExit as e:
            print(e if e.code not in (0, None) else "")
    return say.getvalue().strip()


def outdoor(site, sp, P):
    """One outdoor space in the room's form, written about the world's axes with `world` for its middle."""
    x0, y0, x1, y1 = sp["zone"]
    cx, cy = (x0+x1)/2, (y0+y1)/2
    z0 = sp.get("z", site.g(cx, cy))
    o = np.array([cx, cy, z0])
    solids = []
    for k, x, y, a, z in site.refs:
        if math.hypot(x-cx, y-cy) > 40 or k == "Leaf":
            continue
        for c, s, Q in solids_of(P[k], (x, y, z), a):
            p, m = np.array(c)-o, max(s[:2])/2+1.6
            if x0-cx-m < p[0] < x1-cx+m and y0-cy-m < p[1] < y1-cy+m and p[2]-s[2]/2 < 3.6 and p[2]+s[2]/2 > -1.5:
                solids.append((tuple(p), s, Q))
    if sp.get("ground", True):
        for u in np.arange(x0-1.5, x1+1.6, .3):
            for v in np.arange(y0-1.5, y1+1.6, .3):
                solids.append(((u-cx, v-cy, site.g(u, v)-z0-.10), (.3, .3, .2), np.eye(3)))
    way = sp["way"]
    arr = [round(way[0]-cx, 3), round(way[1]-cy, 3), round((way[3] if len(way) > 3 else site.g(way[0], way[1]))-z0, 3), wrap(way[2])]
    q = sp["bench"]
    res = [{**e, "position": [round(e["position"][0]-cx, 3), round(e["position"][1]-cy, 3), round(e["position"][2]-z0, 3), e["position"][3]]} for e in q.res]
    fires = [{**f, "at": r3(np.array(f["at"])-o)} for f in site.fires if x0-2 < f["at"][0] < x1+2 and y0-2 < f["at"][1] < y1+2 and f["at"][2] < z0+4]
    for fire_row in fires:
        if "light_at" in fire_row:
            fire_row["light_at"]=r3(np.array(fire_row["light_at"])-o)
    room = dict(shell=sp["id"], title=sp["title"], outdoors=True, about=sp["about"], world=[round(v*U, 1) for v in (*(site.c+[cx, cy]), z0)], turn=0, operator=sp["whose"], arrival=arr, doors=[dict(slot="the way in", kind="way in", position=arr, arrival=arr)], checks={}, views={}, lights=[], fires=fires,
                reserves=res, zones=[dict(zone="A", lo=r3((x0-cx, y0-cy, 0)), hi=r3((x1-cx, y1-cy, 3.6)), floor=round((x1-x0)*(y1-y0), 1), headroom=3.)], uses=[], serves=[], walls=[], people=[], built=dict(by="Dunmer"), held=[{**h, "at": r3(np.array(h["at"])-o)} for h in q.held])
    furnish = dict(room=sp["id"], kind=sp["kind"], whose=sp["whose"], about=sp["about"], things=q.things, left_free=[dict(id="open", at="zone:A", why=sp["free"]), *q.left])
    return prove(DRAFT/"outdoors"/sp["id"], room, furnish, solids)


class Yard(Room):
    """The furniture of an outdoor space, written as a room's is, in the scene's own metres."""
    def __init__(self, site, sid, title, whose, about, zone, way, free, kind="works", use="yard", z=None, ground=True):
        n = len(ROOMS)
        super().__init__(sid, title, site, kind, whose, about, {})
        del ROOMS[n:]
        self.outdoor = dict(id=sid, title=title, whose=whose, about=about, zone=zone, way=way, free=free, kind=kind, use=use, bench=self, ground=ground, **({} if z is None else {"z": z}))
        site.spaces.append(self.outdoor)


def space_row(site, sp):
    x0, y0, x1, y1 = sp["zone"]
    w = lambda x, y: [round((x+site.c[0])*U, 1), round((y+site.c[1])*U, 1)]
    g = sp.get("z", site.g((x0+x1)/2, (y0+y1)/2))
    a = [*w(*sp["way"][:2]), round(g*U, 1)]
    c = [*w((x0+x1)/2, (y0+y1)/2), round(g*U, 1)]
    return dict(id=sp["id"], name=sp["title"], use=sp["use"], holder=sp["whose"], ground=round(g*U, 1), outline=[w(x0, y0), w(x1, y0), w(x1, y1), w(x0, y1)], ways_in=[{"at": a, "from": "the way", "main": True}], ways=[dict(line=[a, c], wide=1.2, **{"for": "people"})], pitches=[], walls=[], edges=[], cover=[],
                seams=[], outside=True, serves=[], views=[dict(eye=[a[0], a[1], a[2]+115], target=c)], **{"for": sp["about"]})


def site_refs():
    """Every placement of every outside, in the ground plan's metres."""
    return [(s, k, x+s.c[0], y+s.c[1], a, z) for s in SITES for k, x, y, a, z in s.refs]
