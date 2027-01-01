"""A furnished room: the shell and what is built into it, the held furniture and goods by what they stand by, written as the three files the furnishing check and the intake read.

    r = Room('WeirHouse', 'weir/house', 'The weir-keepers', 'the weir-keepers', kind='home', people=[...], gives=[...])
    r.shell('RoomWeir', lambda: inside(WEIR)); r.door('weir/house', at, yaw); r.zone('A', lo, hi)
    r.built('hearth', 'hearth', 'Hearth', lambda: gear.hearth(), at, yaw, (w, d, h))        # our own made things stand where they are put, and are reserves the rest is placed by
    r.held('chest', 'household chest', 'container', dict(against='n', **{'in': 'zone:A'}), 'clothes and money', owner='the weir-keepers', contents='household')
    r.goods('table-top', dict(on='table'), 'kitchen', ['bowl', 'cup', 'loaf'], 'supper')
    r.write(folder)                                                                          # writes, runs the check, returns its faults
"""
import functools
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from assemble import Site
from stock import ROOT
from furnish import check  # noqa: E402

PRE = {k: f"{k}." for k in ()}


@functools.lru_cache(1)
def _held():
    return json.loads((ROOT/"kits/core/furnish/held.json").read_text())["things"]


def item(word):
    """The id of a held loose thing: its name in held.json, `name#2` for the second of that name, or an id as it is."""
    if ":" in word:
        return word
    name, _, n = word.partition("#")
    H = _held()
    got = [k for k, v in H.items() if v["name"] == name] or [k for k, v in H.items() if name in v["name"].split()] or [k for k, v in H.items() if name in v["words"]]
    if not got:
        raise ValueError(f"nothing held is called {word!r}")
    return got[(int(n or 1)-1) % len(got)]


def solids(site):
    """Every built solid of a site as (middle, size, turn), hulls as the tightest upright block round them."""
    import shapely
    out = []
    for r in site.refs:
        m = site.made[r["key"]]
        c, s = math.cos(r["yaw"]), math.sin(r["yaw"])
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        for x, y, z, w, d, h, a in m.boxes:
            ca, sa = math.cos(a), math.sin(a)
            out.append((R @ np.array([x, y, z])*r["scale"]+r["at"], np.array([w, d, h])*r["scale"], R @ np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.]])))
        for hull in m.hulls:
            P = np.asarray(hull, float) @ R.T*r["scale"]+r["at"]
            q = shapely.MultiPoint(P[:, :2]).minimum_rotated_rectangle
            z0, z1 = P[:, 2].min(), P[:, 2].max()
            if q.geom_type != "Polygon":
                continue
            k = np.array(q.exterior.coords)
            u, v = k[1]-k[0], k[2]-k[1]
            a, b = np.hypot(*u), np.hypot(*v)
            if min(a, b) < 1e-3:
                continue
            u = u/a
            out.append((np.array([*q.centroid.coords[0], (z0+z1)/2]), np.array([a, b, max(z1-z0, .01)]), np.array([[u[0], -u[1], 0], [u[1], u[0], 0], [0, 0, 1.]])))
    return out


class Room:
    def __init__(self, id, slot, title, whose, kind="home", about="", people=(), gives=(), air=(.50, .46, .40), ambient=.42, water=None, narrow=()):
        self.id, self.slot, self.whose = id, slot, whose
        self.site = Site(id)
        self.rec = dict(shell=id, slot=slot, title=title, turn=0, about=about, units="metres, the refs too", turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", built=dict(by=whose), operator=whose,
                        doors=[], zones=[], uses=[], reserves=[], windows=[], walls=[], lights=[], fires=[], plants=[], checks={}, views={}, serves=[], people=list(people), gives=list(gives), spots=[], held=[], ambient=dict(up=[ambient*c for c in air], down=[ambient*.5*c for c in air], sides=[ambient*.75*c for c in air]))
        if water is not None:
            self.rec["water"] = water
        self.fur = dict(room=id, kind=kind, about=about, whose=whose, narrow=list(narrow), fixed={}, things=[], left_free=[])
        self.look = dict(air=air, ambient=ambient)

    def shell(self, key, make, at=(0, 0, 0), yaw=0., **k):
        self.site.put(key, make, at, yaw, f"{self.id}: {key}", kind="room", **k)

    def door(self, slot, at, yaw, key=None, make=None, kind="entry", out=1.25, says="out", partner=None):
        """at, yaw: as the leaf stands. From within one arrives `out` before it, looking into the room (+y of the leaf)."""
        d = np.array([-math.sin(yaw), math.cos(yaw)])
        if key:
            self.site.put(key, make, at, yaw, f"{self.id}: the leaf of {slot}", slot=slot)
        p = [*map(float, at), float(yaw)]
        self.rec["doors"].append(dict(slot=f"{self.id}/{len(self.rec['doors'])+1}", base=key, kind=kind, partner=partner or slot, position=p, arrival=[at[0]+d[0]*out, at[1]+d[1]*out, float(at[2]), float(yaw)], clear=[1.1, 2.05], says=says))
        if "arrival" not in self.rec:
            self.rec["arrival"] = self.rec["doors"][0]["arrival"]

    def zone(self, name, lo, hi, use=None):
        self.rec["zones"].append(dict(zone=name, lo=list(map(float, lo)), hi=list(map(float, hi)), floor=(hi[0]-lo[0])*(hi[1]-lo[1]), headroom=hi[2]-lo[2]))

    def use(self, use, at, size):
        self.rec["uses"].append(dict(use=use, at=list(map(float, at)), size=list(size)))
        return self

    def windows(self, h, z=0., light=(1., .90, .72), strength=1.):
        """The daylight of a house's windows, from the same openings the outside shows."""
        for i, (o, (x, y, zz, a)) in enumerate(h.windows()):
            n = (-math.sin(a), math.cos(a))
            self.rec["windows"].append(dict(at=[x, y, zz+z+o.high/2], yaw=a, turn=a, half=[o.wide/2, o.high/2], size=[o.wide, o.high]))
            self.rec["lights"].append(dict(kind="daylight", id=f"window-{i+1}", at=[x+n[0]*.35, y+n[1]*.35, zz+z+o.high/2], radius=4.2, strength=.7*strength, colour=list(light), shadow=False, fixture="the window"))

    def built(self, id, role, key, make, at, yaw=0., size=(1, 1, 1), use=None, lie=None, **more):
        """One of our own made things, or a part of the building that something lies on. size: across, deep, high.
        lie: the height of a berth's boards, where the held pallet goes on them."""
        n = len(self.site.fires)
        self.site.put(key, make, at, yaw, f"{self.id}: {id}")
        for k, f in enumerate(self.site.fires[n:]):
            row = {q: v for q, v in f.items() if q != "of"}
            if "light_at" in row:
                row["light_at"] = self.site.to(at, yaw, row["light_at"])
            self.rec["fires"].append(dict(id=f"{id}-{k+1}", **row))
        self.rec["reserves"].append(dict(id=id, role=role, position=[float(at[0]), float(at[1]), float(at[2])+(lie or 0.), float(yaw)+math.pi], extent=list(map(float, size)), built=True, **more))          # it is modelled looking to -y, a row looks along +y
        if use:
            self.use(use, at, (max(size[0], .9), max(size[1], .9)))

    def reserve(self, id, role, at, yaw, size):
        self.rec["reserves"].append(dict(id=id, role=role, position=[*map(float, at), float(yaw)], extent=list(map(float, size)), built=False))

    def held(self, id, piece, role, put, why, **more):
        self.fur["things"].append(dict(id=id, piece=piece, role=role, put=put, why=why, **({"owner": self.whose} if role == "container" and "owner" not in more else {}), **more))

    def goods(self, id, put, kind, items, why, amount="some", owner=None, **more):
        self.fur["things"].append(dict(id=id, role="goods", put=put, goods=kind, owner=owner or self.whose, amount=amount, items=[item(i) for i in items], why=why, **more))

    def free(self, id, at, why, **more):
        self.fur["left_free"].append(dict(id=id, at=at, why=why, **more))

    def lamp(self, id, at, kind="lantern", fixture="held: the hanging lantern"):
        self.site.fire(kind, at)
        self.rec["fires"].append(dict(id=id, kind=kind, at=list(map(float, at)), light=True, fixture=fixture))

    def glow(self, id, at, colour, radius, strength, fixture):
        self.site.light(id, at, colour, radius, strength, fixture)
        self.rec["lights"].append(dict(kind="glow", id=id, at=list(map(float, at)), radius=radius, strength=strength, colour=list(colour), shadow=False, fixture=fixture))

    def view(self, name, eye, look, lens=17):
        self.rec["views"][name] = [list(eye), list(look), lens]

    def write(self, folder, prefix):
        d = Path(folder)/self.id
        d.mkdir(parents=True, exist_ok=True)
        lo = np.min([np.add(self.to_world(r)[0], 0) for r in self.site.refs], 0)
        hi = np.max([self.to_world(r)[1] for r in self.site.refs], 0)
        self.rec["bounds"] = dict(lo=np.round(lo, 3).tolist(), hi=np.round(hi, 3).tolist())
        self.rec["refs"] = [dict(id=f"stilt-reed/{hashlib.sha1((self.id+r['what']+str(i)).encode()).hexdigest()[:16]}", mesh=prefix+r["key"], type="DOOR" if r.get("slot") else "STAT", slot=r.get("slot"), position=[round(v, 4) for v in r["at"]], yaw=round(r["yaw"], 6), scale=r["scale"], section=f"show-stilt-reed/{self.id}", what=r["what"]) for i, r in enumerate(self.site.refs)]
        self.fur["fixed"] = {prefix+r["key"]: "hung in its doorway from the lintel, on cords that go through the frame" for r in self.site.refs if r["key"].startswith("LeafHide") or r["key"] == "LeafSkull"}
        self.fur["fixed"].update({prefix+r["key"]: f"dressing, part of the building: {r['what'].split(': ')[-1]}, tied, sewn or pegged where it is" for r in self.site.refs if r.get("dressing")})
        S = solids(self.site)
        check.write_solids(d/"solids.json", S)
        T = []
        for r in self.site.refs:
            if r.get("dressing") == "lies":          # a blanket or a mat lies over what is held: it is no floor and no wall to it
                continue
            c, s = math.cos(r["yaw"]), math.sin(r["yaw"])
            R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
            T += [(np.asarray(v[0], float).reshape(-1, 3) @ R*r["scale"]+r["at"]) for v in self.site.made[r["key"]].merged().values()]
        T = np.concatenate(T).reshape(-1, 3, 3).astype("f4")
        np.save(d/"shell.npy", T)
        dump = lambda o: json.dumps(o, indent=1, default=float)+"\n"
        faults, room = check.check(self.rec, self.fur, S, drawn=T) if "drawn" in check.check.__code__.co_varnames else check.check(self.rec, self.fur, S)
        for row in self.fur["things"]:
            t = room.things.get(row["id"])
            if t is not None and row.get("piece"):
                row["pose"], row["form"] = [round(float(v), 3) for v in t.pose], t.piece["form"]
        (d/"room.json").write_text(dump(self.rec))
        (d/"furnish.json").write_text(dump(self.fur))
        self.room = room
        return faults, check.fullness(room, self.fur["kind"])

    def to_world(self, r):
        lo, hi = self.site.made[r["key"]].bounds()
        q = np.array([self.site.to(r["at"], r["yaw"], (x, y, z), r["scale"]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        return q.min(0), q.max(0)

    def shot(self, path, maps):
        """For look.py: the shell with every held thing as a plain block of its true size."""
        from stock import mesh
        B = mesh.Mesh()
        for _, kind, o, a, b in check.shapes(self.room):
            o = np.asarray(o, float)
            o = o[:-1] if np.allclose(o[0], o[-1]) else o
            if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) < 0:
                o = o[::-1]
            lo, hi = np.column_stack((o, np.full(len(o), a))), np.column_stack((o, np.full(len(o), b)))
            B.poly("_block", hi)
            for k in range(len(o)):
                B.quad("_block", lo[k], lo[(k+1) % len(o)], hi[(k+1) % len(o)], hi[k])
        for l in self.rec["lights"]:
            if l["kind"] == "daylight":
                self.site.light(l["id"], l["at"], l["colour"], l["radius"], l["strength"], "window")
        for r in self.fur["things"]:
            if r.get("role") == "light" and r.get("pose"):
                x, y, z = r["pose"][:3]
                self.site.fire("lantern" if "lantern" in r["piece"] else "candle", (x, y, z+(.35 if "candle" not in r["piece"] else .3)))
        w = None if self.rec.get("water") is None else ((*self.rec["bounds"]["lo"][:2], *self.rec["bounds"]["hi"][:2]), self.rec["water"])
        self.site.shot(path, {k: tuple(v) for k, v in self.rec["views"].items()}, maps, room=self.id, water=w, blocks=B, **self.look)
