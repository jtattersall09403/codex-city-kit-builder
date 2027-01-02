"""The show's scenes as data: what stands where, its doors, fires, plants and rooms, in metres; and the files that hand them over.

    sc = Scene('reed-island', (0, 0))
    sc.put('Hall', mesh, (x, y, z), yaw, 'what it is')            # one name is one model; put it again with mesh=None to stand it twice
    sc.door('hall', room, at, looks, leaf)                         # a leaf outside, its partner in the room
    room = Room('MootHall', title, mesh, ...)

Yaw is counter-clockwise from above; the files say it the game's way. World units are 70 to a metre; the water is z = 0 everywhere.
"""
import hashlib
import importlib
import json
import math
import pickle
import tempfile
from pathlib import Path
import zlib

import numpy as np

from stock import CLOTH, CUT, EARTH, FIBRE, GOODS, HERE, LIT, LOOKS, METAL, PANE, ROOTS, SKIN, SOFT, TURF, WOOD, mesh
from lite import weather

U, D, PRE = 70., HERE/"draft", "ARGWf"
MAPS = D/"maps"
SCENES = dict([("reed-island", "reed_island"), ("book-bells", "book_bells"), ("leviathan-camp", "leviathan_camp"), ("lantern-inn", "lantern_inn"), ("tower-and-shell", "tower_shell")])
r3 = lambda q: [round(float(v), 3) for v in q]


_T = {}


def table():
    if not _T:
        _T.update(json.loads((HERE.parents[1]/"kits/core/furnish/table.json").read_text())["pieces"])
    return _T


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


class Free:
    """The free floor of a space, read off its solids before anything held is stood in it: where a piece of a given breadth and height has room, nearest to where it is wanted."""
    def __init__(self, solids, keep=()):
        from furnish.put import Boxes
        self.B, self.keep = Boxes(solids), [np.array(k, float) for k in keep]      # keep: (x, y, radius) nothing stands in

    def take(self, piece, spots, z=0., gap=.05, floor=True):
        """spots: (x, y, yaw) in the order they are liked. The first with level floor under it all and nothing in it, or None."""
        w, d, h = table()[piece]["size"]
        r = math.hypot(w, d)/2
        u, v = np.meshgrid(np.linspace(-w/2-gap, w/2+gap, 9), np.linspace(-d/2-gap, d/2+gap, 9))
        u, v = u.ravel(), v.ravel()
        for x, y, a in spots:
            if any(math.hypot(x-k[0], y-k[1]) < k[2]+min(w, d)/2 for k in self.keep):
                continue
            c, s = math.cos(a), math.sin(a)
            Q = np.column_stack((x+c*u-s*v, y+s*u+c*v))
            P = np.concatenate([np.column_stack((Q, np.full(len(Q), z+t))) for t in np.r_[.025, .08, .15, np.arange(.25, h+.05, .12)]])
            if self.B.inside(P).any() or floor and not self.B.inside(np.column_stack((Q, np.full(len(Q), z-.03)))).all():
                continue
            self.keep.append(np.array([x, y, r*.86]))
            return x, y, a
        return None


def islets(n, r0, r1, seed, keep=()):
    """Reedy humps out in the marsh with swamp trees on them, so that no scene stands before an empty horizon. keep: (angle, half width) left open."""
    g, out = np.random.default_rng(seed), []
    for i in range(n):
        a = math.tau*(i+g.uniform(.1, .9))/n
        if any(abs(math.remainder(a-b, math.tau)) < w for b, w in keep):
            continue
        r = g.uniform(r0, r1)
        out.append((r*math.cos(a), r*math.sin(a), g.uniform(5.5, 10.5)))
    return out


class Scene:
    def __init__(self, id, origin, bed=-5., shore=None):
        self.id, self.o = id, np.array([*origin, 0.], float)
        self.models, self.refs, self.what, self.big, self.sig = {}, [], {}, set(), {}
        self.doors, self.fires, self.plants, self.rooms, self.spaces, self.waters, self.held = [], [], [], [], [], [], []
        self.bed, self.shore = bed, shore                   # shore(x, y): the ground's height, local metres

    def ground(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = self.shore(x, y) if self.shore else np.full(np.shape(x), self.bed)
        for a, b, r in getattr(self, "isles", ()):
            z = z+(np.maximum(z, .55)-z)*np.exp(-(((x-a)**2+(y-b)**2)/r**2)**1.5)
        return z

    def far(self, isles, seed=0, trees=2.2, reeds=9):
        """Stand trees, shrubs and reed on the far islets."""
        self.isles, g = list(isles), np.random.default_rng(seed)
        k = 0
        for a, b, r in self.isles:
            for i in range(int(trees+g.random())+3+reeds):
                kind = ("tree", "slim")[i % 3 == 2] if i < int(trees+g.random()) else "shrub" if i < 5 else "reed"
                q, d = g.uniform(0, math.tau), r*(g.uniform(0, .5) if kind != "reed" else g.uniform(.75, 1.05))
                x, y = a+d*math.cos(q), b+d*math.sin(q)
                self.plants.append(dict(id=f"far{k}", kind=kind, at=[x, y, float(self.ground(x, y))], tall=round(float(g.uniform(*dict(tree=(11, 18), slim=(9, 14), shrub=(1.6, 3.2), reed=(2.2, 3.2))[kind])), 2), turn=round(float(g.uniform(0, 6)), 2)))
                k += 1

    def stand(self, spots, seed=0, key="stand", tall=(1.5, 2.8), clear=()):
        """Clumps of reed close to the eye: (x, y, spread, how many). They root in the bed or stand on it, however deep. clear: (x, y, r) kept open."""
        g = np.random.default_rng(seed)
        for j, (x, y, r, n) in enumerate(spots):
            for i in range(n):
                q = np.array([x, y])+g.normal(size=2)*r*.55
                if any(math.hypot(q[0]-a, q[1]-b) < c for a, b, c in clear):
                    continue
                self.plants.append(dict(id=f"{key}{j}-{i}", kind="reed", at=[*map(float, q), max(float(self.ground(*q)), -.7)], tall=round(float(g.uniform(*tall)), 2), turn=round(float(g.uniform(0, 6.2)), 2)))

    def frame(self, *views, n=14, seed=0):
        """Reed at both edges of what somebody sees from the water: (eye, look), each (x, y) in the scene's own metres."""
        for k, (e, l) in enumerate(views):
            a = math.atan2(l[1]-e[1], l[0]-e[0])
            spots = [(e[0]+d*math.cos(a+s*w), e[1]+d*math.sin(a+s*w), r, c) for s in (-1, 1) for w, d, r, c in ((.62, 4.2, .75, n), (.50, 7.5, 1.0, n*2//3), (.60, 12., 1.6, n*2//3))]
            self.stand(spots, seed+k, f"frame{k}", (.9, 1.6), clear=((*e, 1.6),))

    def drift(self, spots, P, seed=0):
        """Drifts of lily leaves: (x, y, turn). One model for all of a scene, turned."""
        import afloat
        for i, (x, y, a) in enumerate(spots):
            n = f"Lilies{i % 2}"
            self.put(n, afloat.pads(P, 2.3, 24, seed+i) if n not in self.models else None, (x, y, 0), a, "lily leaves and duckweed on still water")

    def dress(self, what, at, yaw=0.):
        """One of the heavy things of a house (kits/woven-reed/dress.py), out of doors."""
        from dress import DRESS
        from stock import THREE
        k = "Dress"+what
        self.put(k, DRESS[what](THREE) if k not in self.models else None, at, yaw, "a thing of the house, too heavy or too fast to take")

    def put(self, name, m=None, at=(0, 0, 0), yaw=0., what=None, big=False, sig="STAT"):
        if m is not None:
            self.models[name] = m
            self.what[name] = what or name
            self.sig[name] = sig
        if big:
            self.big.add(name)
        self.refs.append((name, np.asarray(at, float), float(yaw)))
        return name

    def door(self, slot, room, at, looks, leaf, building, what, lock=0):
        """A leaf that looks along the angle `looks` stands at `at`; the room's own door of the same slot answers it."""
        self.put(leaf, None, at, looks+math.pi/2)
        out = np.asarray(at, float)+[math.cos(looks)*1.5, math.sin(looks)*1.5, 0]
        self.doors.append(dict(slot=slot, room=room.id, key=leaf, at=np.asarray(at, float), yaw=looks+math.pi/2, arrival=out, building=building, what=what, lock=lock))

    def lamp(self, name, made, at, yaw=0., id=None, light=True, **k):
        """A lamp's mesh and its fire rows, set down together."""
        m, F = made
        self.put(name, m, at, yaw, k.get("what", "a lamp"))
        for i, f in enumerate(F):
            p = spin(yaw) @ np.array(f["at"])+at
            self.fires.append(dict(f, id=f"{id or name}-{i+1}", at=r3(p), fixture=PRE+name, **({} if light else dict(light=False, why="the next lamp lights this water"))))


class Room:
    """One room in its own metres, its floor on z = 0. A door in it: dict(slot, at, looks) with `looks` the way out of the room."""
    def __init__(self, id, title, m, half, high, whose, kind, about, scene, folk="Argonian"):
        self.id, self.title, self.mesh, self.half, self.high = id, title, m, half, high
        self.whose, self.kind, self.about, self.scene, self.folk = whose, kind, about, scene, folk
        self.doors, self.reserves, self.fires, self.lights, self.people, self.things, self.left, self.serves, self.waters, self.plants, self.spots, self.gives = ([] for _ in range(12))
        self.views, self.zones, self.keys, self.lift = {}, [], {}, 0.
        self.names, self.floors = {}, []

    def door(self, slot, at, looks, leaf, says="out", partner=None, kind="entry"):
        """slot: the outside door this one answers. For a way between two rooms give this side's own slot and `partner`, the other's."""
        self.doors.append(dict(slot=slot if partner else slot+"/in", partner=partner or slot, kind=kind, at=np.array([*at, 0.][:3], float), looks=looks, leaf=leaf, says=says))

    def add(self, made, at=(0, 0, 0), yaw=0., id=None, scale=1.):
        """A fitting and its spots: each spot becomes a reserve called id, or id.<its own>."""
        m, S = made if isinstance(made, tuple) else (made, [])
        self.mesh.add(m, at, yaw, scale)
        for p, d in m.__dict__.pop("ends", []):             # what it hangs by goes on to the roof (lived.tether)
            self.hold(spin(yaw) @ p*scale+np.asarray(at, float), way=spin(yaw) @ d)
        for s in S:
            p = spin(yaw) @ np.array([*s.get("at", (0, 0)), 0.])+at
            name = (f"{id}.{s['id']}" if s.get("id") else id)
            self.reserves.append(dict(role=s["role"], id=name, position=r3([*p[:2], p[2]+(s["z"] if s["role"] == "top" else 0), yaw+s.get("yaw", 0.)]), extent=r3(s["size"]), built=True, **({"top": 0.} if s["role"] == "top" else {})))
            if s["role"] == "berth":
                self.spots.append(dict(id=name, kind="bed", at=r3([*p[:2], p[2]+s["z"]]), turn=round(yaw+(math.pi/2 if s.get("head") == "left" else -math.pi/2), 4), **{"for": "somebody lies on the built bench; its mat is its bedding"}))
        return self

    def lamp(self, made, at, yaw=0., id="lamp", light=True, why=None):
        m, F = made
        self.mesh.add(m, at, yaw)
        self.hold((at[0], at[1], np.asarray(at, float)[2]+float(m.bounds()[1][2])))
        for i, f in enumerate(F):
            p = spin(yaw) @ np.array(f["at"])+at
            self.fires.append(dict(f, id=f"{id}-{i+1}" if len(F) > 1 else id, at=r3(p), light=light, fixture="built in", **({} if light else dict(why=why or "five lights reach the spot already"))))

    def stores(self, P, a, r, seed=0, n=4, z=0., **k):
        """Stores at the wall that is met along the angle a, their middle r out from the room's."""
        if z:
            import lived
            self.mesh.add(lived.cluster(P, seed, n, **k), (r*math.cos(a), r*math.sin(a), z), a-math.pi/2)
        else:
            self.fill(seed, n, (r*math.cos(a), r*math.sin(a), 0), a-math.pi/2)

    def fill(self, seed, n, at, turn):
        """Jars in rope, a netted crate, baskets, sacks along a wall: one, or two side by side when n is 5 or more. at: their middle; +y turned by `turn` is the wall."""
        import dress
        kinds, wide = list(dress.FLOOR), n >= 5
        for i in range(1+wide):
            x = 0. if not wide else (-.50, .52)[i]
            self.dress(kinds[(seed+i*(1+seed % 3)) % 4], np.asarray(at, float)+spin(turn) @ np.array([x, .40-.05*wide, 0]), turn)

    def dress(self, what, at, turn=0.):
        """One of the heavy or fixed things of a house (kits/woven-reed/dress.py), as a model of its own: its back looks along +y turned by `turn`."""
        import dress
        import things
        at = np.asarray(at, float)
        things.hang(self.mesh, "Dress"+what, at, turn)
        if what == "Baskets":
            # Separate the low bowl, fallen tub, tall creel and open pannier.
            for x,y,r,h in ((-.28,-.33,.24,.60),(.28,-.30,.24,.30),
                            (.24,-.68,.14,.17),(-.14,-.72,.13,.28)):
                self.mesh.hull(np.array([at+spin(turn) @ [x+d*math.cos(a), y+d*math.sin(a),z]
                              for a in np.arange(8)*math.pi/4
                              for z,d in ((0,r*.76),(.55*h,r),(h,.56*r if h>.5 else r))]))
        elif what == "Jars":
            for x,y,h,r in ((-.27,-.30,.74,.25),(.30,-.27,.60,.22),(.02,-.68,.44,.19)):
                self.mesh.hull(np.array([at+spin(turn) @ [x+d*math.cos(a), y+d*math.sin(a),z]
                              for a in np.arange(8)*math.pi/4 for z,d in ((0,.65*r),(.54*h,r),(.94*h,.54*r))]))
        elif what == "Crate":
            self.mesh.solid(at+spin(turn) @ [0,-.33,.25],(.81,.55,.50),turn)
        elif what in dress.FLOOR:
            w, d, h = dress.FLOOR[what]
            self.mesh.solid(at+spin(turn) @ np.array([0, -d/2, h/2]), (w, d*.92, h), turn)

    def hold(self, *points, way=(0, 0, 1)):
        """What hangs at these points is carried up (or along `way`) to whatever is over it, when the room is whole (lived.tether)."""
        import lived
        for p in points:
            lived.loose_end(self.mesh, p, way)

    def apart(self, name, made, at, turn=0.):
        """A thing of this one room as a model of its own, so that the room's shell stays light: made() gives its mesh. It stands at its exact turn, though models are turned by steps of ten degrees."""
        import dress
        import things
        key = "".join(c for c in f"{self.id}{name}".title() if c.isalnum())
        rest = turn-math.radians(round(math.degrees(turn)/10)*10)
        dress.DRESS[key] = lambda P_, rest=rest: mesh.Mesh().add(made(), (0, 0, 0), rest)
        things.hang(self.mesh, "Dress"+key, np.asarray(at, float), turn-rest)

    def litter(self, *a):
        """Loose reed underfoot (lived.litter), strewn when the room is whole, so that none lies under what stands there."""
        self.loose = getattr(self, "loose", [])+[a]

    def strew(self):
        import lived
        S = [(q["position"], max(q["extent"][:2])/2+.10) for q in self.reserves if not q["built"]]
        if getattr(self, "loose", ()):                         # where there is floor to lie on: a card never hangs over a pool or a hatch
            T = np.concatenate([q[0] for rows in self.mesh.parts.values() for q in rows]).reshape(-1, 3, 3)
            T = T[(np.abs(T[..., 2]) < .035).all(1)][..., :2]
            lo, hi = T.min(1), T.max(1)

        def held(x, y):
            for a, b, c in T[(lo[:, 0] <= x) & (hi[:, 0] >= x) & (lo[:, 1] <= y) & (hi[:, 1] >= y)]:
                s = [(q[0]-p[0])*(y-p[1])-(q[1]-p[1])*(x-p[0]) for p, q in ((a, b), (b, c), (c, a))]
                if min(s) >= -1e-9 or max(s) <= 1e-9:
                    return True
            return False
        for P, n, where, *a in getattr(self, "loose", ()):
            def clear(g, where=where):
                q = where(g)
                return None if q is None or any(math.hypot(q[0]-p[0], q[1]-p[1]) < d+.22 for p, d in S) else q
            straw = lived.litter(mesh.Mesh(), P, n, clear, *a, held=held)
            self.apart("Straw", lambda straw=straw: straw, (0, 0, 0))
        self.loose = []

    def glow(self, id, at, colour, radius=3.2, strength=.9, what="light off the water"):
        self.lights.append(dict(kind="glow", id=id, at=r3(at), radius=radius, strength=strength, colour=list(colour), shadow=False, fixture=what))

    def smoke(self, id, at): self.fires.append(dict(id=id, kind="smoke", at=r3(at), fixture="built in", what="thin and grey"))

    def bed(self, id, P, row, l=1.9, w=.84, h=.36, seed=0, z=0., **k):
        """A blanket over the berth that is called id."""
        import lived
        x, y, z_, a = next(q for q in self.reserves if q["id"] == id)["position"]
        self.apart("Bed"+id, lambda: lived.blanket(P, l, w, h, row, seed, **k), (x, y, z_ if z == 0 else z), a)

    def fur(self, id, P, tone=(.46, .30, .19), seed=0, w=.95, l=1.30, z=None, h=.36, along=.22, over=.62):
        """A pelt thrown over the berth that is called id: it lies in ridges where it was pushed, and hangs over the edge."""
        import lived
        x, y, z_, a = next(q for q in self.reserves if q["id"] == id)["position"]
        d = next(q for q in self.reserves if q["id"] == id)["extent"][1]/2
        R, c = spin(a), np.array([x, y, 0])
        top = (z_ if z is None else z)+h+.085
        long = next(q for q in self.reserves if q["id"] == id)["extent"][0]/2
        def lie(px, py):                                    # on the mat it lies in low ridges; past an edge it hangs straight down
            x_, y_ = along+py, px-.14
            dx, dy = max(0., x_-long+.02), max(0., -y_-d-.055)
            return c+R @ np.array([x_-dx*.9, max(y_, -d-.075-.015*math.sin(px*9+py*7)) if dy else y_, top+(.020*math.sin(px*7+seed)*math.sin(py*5+2*seed)+.012*math.sin(py*13+seed) if dx+dy == 0 else 0)-dx-dy])
        self.apart("Fur"+id, lambda: lived.pelt(mesh.Mesh(), P, lie, w*(.92+.05*(seed % 3)), l*(.90+.06*(seed % 2)), tone, seed, lambda px, py: R @ np.array([0, -1., .25]) if -(px-.14) > d+.055 else np.array([0, 0, 1.]), shaggy=True), (0, 0, 0))

    def day(self, id, at, radius=5.5, strength=.9, colour=(.86, .94, 1.), what="the day in the window"):
        self.lights.append(dict(kind="daylight", id=id, at=r3(at), radius=radius, strength=strength, colour=list(colour), shadow=False, fixture=what))

    def spot(self, id, x, y, yaw=0., size=(.85, .85, 1.3), role="store", z=0.):
        """A place on the floor kept for a held piece."""
        self.reserves.append(dict(role=role, id=id, position=r3([x, y, z, yaw]), extent=list(size), built=False))
        return dict(fills=id)

    def store(self, id, piece, x, y, why, yaw=0., size=(.85, .85, 1.3), role="store", z=0., **k):
        self.piece(id, piece, self.spot(id+"-spot", x, y, yaw, size, role, z), role, why, **k)

    def by_wall(self, id, piece, angle, why, start=(0., 0.), z=0., role="store", off=.07, skip=.9, **k):
        """A held piece stood at the wall that is met along `angle` from `start`: its place is read off the built room, from `skip` metres out, its whole height and breadth clear of it."""
        from embreex.mesh_construction import TriangleMesh
        from embreex.rtcore_scene import EmbreeScene
        w, d, h = table()[piece]["size"]
        E = EmbreeScene()
        TriangleMesh(E, np.concatenate([q[0] for rows in self.mesh.parts.values() for q in rows]).astype("f4"))
        f, x = np.array([math.cos(angle), math.sin(angle), 0]), np.array([-math.sin(angle), math.cos(angle), 0])
        O = np.array([np.array([*start, z])+f*skip+x*u+[0, 0, v] for u in np.linspace(-w/2-.05, w/2+.05, 15) for v in np.r_[.05, .07, np.linspace(.10, h+.03, 12)]], "f4")
        far = float(E.run(O, np.tile(f.astype("f4"), (len(O), 1)), query="DISTANCE").min())
        from furnish.put import Boxes
        from furnish_solids import boxed
        far = min(far, float(Boxes(boxed(self.mesh)).cast(O, f).min()))
        p = np.array([*start, z])+f*(skip+far-d/2-off)
        self.piece(id, piece, self.spot(id+"-spot", p[0], p[1], angle-math.pi/2, (w+.02, d+.02, h+.02), role, z), role, why, **k)

    def stand(self, id, piece, angle, why, R, z=0., role="store", keep=(), inner=.9, **k):
        """A held piece stood where the floor is free, as near the wall of a round room and as near `angle` as it can be. keep: (x, y, radius) to leave clear;
        the steps in front of doors are left clear of themselves."""
        from furnish_solids import boxed
        if not hasattr(self, "free") or self.free[0] != (self.mesh.count, len(self.mesh.boxes), z):
            q = [(d["at"][0]-math.cos(d["looks"])*f, d["at"][1]-math.sin(d["looks"])*f, .66) for d in self.doors for f in (.1, .7, 1.3)]
            # Returning from the loft must preserve ground-floor reservations.
            if not hasattr(self, "reserved"):
                self.reserved = {}
            old = self.reserved.get(z, q+[tuple(c) for c in keep])
            self.free = ((self.mesh.count, len(self.mesh.boxes), z), Free(boxed(self.mesh), old))
            self.reserved[z] = self.free[1].keep
        d = table()[piece]["size"][1]
        C = [((R-d/2-t)*math.cos(angle+e*g), (R-d/2-t)*math.sin(angle+e*g), angle+e*g+math.pi/2, t*1.5+e*1.0) for t in np.arange(0, R-inner, .06) for e in np.arange(0, 1.6, .05) for g in (1, -1)]
        got = self.free[1].take(piece, [c[:3] for c in sorted(C, key=lambda c: c[3])], z)
        if got is None:
            raise SystemExit(f"{self.id}: there is no room for a {piece} near {angle}")
        self.piece(id, piece, self.spot(id+"-spot", *got, tuple(v+.02 for v in table()[piece]["size"]), role, z), role, why, **k)

    # rows of furnish.json
    def piece(self, id, piece, put, role, why, **k): self.things.append(dict(id=id, piece=piece, role=role, put=put, why=why, **k))
    def goods(self, id, put, goods, items, why, amount="some", owner=None, **k): self.things.append(dict(id=id, role="goods", put=put, goods=goods, owner=owner or self.whose, amount=amount, items=items, why=why, **k))


# ------------------------------------------------------------------------------------------------ made once and remembered
ITEM = {q["model"].removeprefix("ARGWf"): q["id"] for q in json.loads((HERE.parents[1]/"kits"/"woven-reed"/"items.json").read_text())}


def take_down(sc):
    """What hangs to be taken (things.TAKEN) stands as models of its own where the meshes remember its hook."""
    import things
    from stock import AGA, THREE
    from dress import DRESS
    def model(k):
        if k.startswith("Dress"):
            if k not in sc.models:
                sc.models[k], sc.what[k], sc.sig[k] = DRESS[k[5:]](THREE), "a thing of the house, too heavy or too fast to take", "STAT"
        elif k not in sc.models:
            sc.models[k], sc.what[k], sc.sig[k] = things.TAKEN[k](AGA if k.startswith("Face") else THREE), "taken from where it hangs", "STAT"
    H = {k: things.hooks(m) for k, m in list(sc.models.items())}
    for k, p, a in list(sc.refs):
        for key, at, yaw in H.get(k, ()):
            model(key)
            sc.refs.append((key, spin(a) @ at+p, yaw+a))
    for r in sc.rooms:
        r.hung = things.hooks(r.mesh)
        for i, (key, at, a) in enumerate(r.hung):
            if key.startswith("Dress"):                        # a turned thing has its turn in the model too, by steps of ten degrees
                n = round(math.degrees(a)/10) % 36
                k = f"{key}{n:02d}"
                if k not in sc.models:
                    sc.models[k], sc.what[k], sc.sig[k] = mesh.Mesh().add(DRESS[key[5:]](THREE), (0, 0, 0), math.radians(n*10)), "a thing of the house, too heavy or too fast to take", "STAT"
                r.hung[i] = (k, at, 0.)
                continue
            model(key)
            if key.startswith("Face"):                         # it hangs in one place alone, so its turn is in the model: the explorer turns a room's refs the other way
                sc.models[key], r.hung[i] = mesh.Mesh().add(sc.models[key], (0, 0, 0), a), (key, at, 0.)


KINDS = {FIBRE: "reed", WOOD: "old", SKIN: "cloth", EARTH: "plaster", TURF: "leaf", METAL: "metal", CLOTH: "cloth", GOODS: "glass", SOFT: "cloth", "WrWeave": "cloth"}          # a pane, a lit hide and loose moss take none
OUT_OF_DOORS = weather.Climate(damp=1.2, foot=.62, green=.45, runs=.55, moss=.40, bleach=.30, dust=.12, patch=.42, depth=1.9)
LIVED_IN = weather.Climate(damp=.7, foot=.60, green=.15, dust=.55, soot=.9, patch=.62, depth=2.0)


def wear(m, climate, **where):
    """Damp at the foot, rain and moss outside, soot over a fire and trodden dirt inside, each where it belongs (lite.weather)."""
    for mat, lot in m.parts.items():
        if mat in KINDS:
            for i, (p, uv, c, n) in enumerate(lot):
                k = weather.factor(np.reshape(p, (-1, 3)), np.reshape(n, (-1, 3)), climate, KINDS[mat], **where)
                lot[i] = (p, uv, np.clip(c*k.reshape(np.shape(p)), 0, None), n)


def cached_scene(path, signature):
    """Read only a matching local cache. An interrupted write or legacy file is a miss."""
    try:
        with path.open("rb") as src:
            if src.read(len(signature)) != signature:
                return None
            return pickle.loads(zlib.decompress(src.read()))
    except (FileNotFoundError, zlib.error, EOFError, pickle.UnpicklingError):
        return None


def save_scene(path, signature, scene):
    """Publish one complete file per scene. Never expose a partial pickle to another build."""
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        target = Path(staging)/path.name
        with target.open("wb") as tmp:
            tmp.write(signature)
            tmp.write(zlib.compress(pickle.dumps(scene, protocol=5), level=1))
        target.replace(path)


def made(id):
    """A scene with its shade on, built again only when its code changed."""
    f = MAPS/f"{id}.scene.pkl"
    src = [HERE/f"{SCENES[id]}.py", HERE/"stock.py", HERE/"place.py", *(HERE.parents[1]/"kits"/"woven-reed").glob("*.py"), *(HERE.parents[1]/"kits"/"floating").glob("*.py")]
    sig = hashlib.sha1(b"".join(p.read_bytes() for p in sorted(src))).hexdigest()
    sc = cached_scene(f, sig.encode())
    if sc is not None:
        return sc
    from lite import shade
    sc = importlib.import_module(SCENES[id]).build()
    import lived
    from stock import THREE as own
    for r in sc.rooms:
        lived.tether(r.mesh, own)
        r.strew()
    take_down(sc)
    X, Y = np.meshgrid(np.arange(-60, 61, 3.), np.arange(-60, 61, 3.))
    Q = np.stack([X, Y, sc.ground(X, Y)], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    land = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    skip = (LIT, PANE, ROOTS)
    shade.place(sc.models, [(k, p, y, 1., "") for k, p, y in sc.refs], extra=[land], low=.45, skip=skip, reach=3., store=MAPS/f"{id}.shade.pkl")
    for r in sc.rooms:
        shade.place({r.id: r.mesh}, [(r.id, np.zeros(3), 0., 1., "")], low=.42, skip=skip, reach=1.6, store=MAPS/f"{r.id}.shade.pkl")
    for k, m in sc.models.items():
        if k.startswith("Dress") and k[-1].isdigit():
            wear(m, LIVED_IN, indoors=True)
        elif not k.startswith(("Hung", "Face")):
            wear(m, OUT_OF_DOORS)
    for r in sc.rooms:
        wear(r.mesh, LIVED_IN, indoors=True, fires=[(*q["at"], 1.5) for q in r.fires if q["kind"] in ("cook", "hearth")])
    save_scene(f, sig.encode(), sc)
    return sc


# ------------------------------------------------------------------------------------------------ the rooms' files
def record(sc, r):
    """room.json, furnish.json, solids.json and shell.npy of one room, then the shared check on it."""
    import furnish.check as check
    from furnish_solids import boxed
    f = D/"rooms"/r.id
    f.mkdir(parents=True, exist_ok=True)
    key = PRE+r.id
    doors = [dict(slot=q["slot"], base=PRE+q["leaf"], kind=q["kind"], leaves=1, partner=q["partner"], position=r3([*q["at"], q["looks"]+math.pi/2]), clear=[1.16, 2.12], says=q["says"],
                  arrival=r3([q["at"][0]-math.cos(q["looks"])*1.1, q["at"][1]-math.sin(q["looks"])*1.1, q["at"][2], q["looks"]+math.pi/2])) for q in r.doors]
    sid = lambda *q: "show-woven-floating/"+hashlib.sha1(" ".join(map(str, q)).encode()).hexdigest()[:16]
    refs = [dict(id=sid(r.id, "shell"), mesh=key, type="STAT", slot=None, position=[0., 0., 0.], yaw=0., scale=1., section=f"{sc.id}/{r.id}")]
    refs += [dict(id=sid(r.id, q["slot"]), mesh=PRE+q["leaf"], type="DOOR", slot=q["slot"], position=r3(q["at"]), yaw=round(-math.remainder(q["looks"]+math.pi/2, math.tau), 5), scale=1., section=f"{sc.id}/{r.id}") for q in r.doors]
    refs += [dict(id=sid(r.id, k, i), mesh=PRE+k, type="STAT", slot=None, position=r3(p), yaw=round(-math.remainder(a, math.tau), 5), scale=1., section=f"{sc.id}/{r.id}", taken=not k.startswith("Dress")) for i, (k, p, a) in enumerate(getattr(r, "hung", ()))]
    lo, hi = r.mesh.bounds()
    zones = r.zones or [dict(zone="A", lo=[-r.half[0], -r.half[1], 0.], hi=[r.half[0], r.half[1], r.high], floor=round(3.4*r.half[0]*r.half[1], 1), headroom=min(r.high, 3.))]
    room = dict(shell=r.id, slot=f"{sc.id}/{r.id}", title=r.title, turn=0, about=r.about, turns="places in metres; turns in radians, counter-clockwise seen from above, a turned thing looks along its own +y; the yaw of `refs` alone is the game's, clockwise", ambient=dict(up=[.085, .076, .064], down=[.065, .058, .050], sides=[.078, .069, .058]),
                built={"for": r.whose, "by": r.folk, "holder": r.whose, "sleeps": sum(s["kind"] == "bed" for s in r.spots)}, gives=r.gives, operator=r.whose, arrival=doors[0]["arrival"], doors=doors, bounds=dict(lo=r3(lo), hi=r3(hi)), zones=zones, checks={}, routes={},
                views=r.views, uses=[], serves=r.serves, reserves=r.reserves, spots=r.spots, walls=[], windows=[], plants=r.plants, fires=r.fires, lights=r.lights, waters=[dict(w, level=w["at"][2], outline=[r3([w["at"][0]+w["radius"]*math.cos(a), w["at"][1]+w["radius"]*math.sin(a), w["at"][2]]) for a in np.linspace(0, math.tau, 24, endpoint=False)]) for w in r.waters], people=r.people, faults=[], refs=refs,
                cost=dict(triangles=r.mesh.count, draws=len(r.mesh.parts), placed=len(refs), models=2, solids=len(r.mesh.boxes)+len(r.mesh.hulls)))
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(f/"solids.json", boxed(r.mesh))
    np.save(f/"shell.npy", np.concatenate([q[0] for rows in r.mesh.parts.values() for q in rows]).astype("f4"))
    old = f/"furnish.json"
    old.write_text(json.dumps(dict(room=r.id, kind=r.kind, whose=r.whose, about=r.about, things=r.things, left_free=r.left, **({"fixed": {PRE+k: (f"taken where it hangs: the item woven-reed:{ITEM[k]} of kits/woven-reed/items.json" if k in ITEM else "part of the house: too heavy, or made fast (kits/woven-reed/dress.py)") for k, *_ in r.hung} } if getattr(r, "hung", None) else {})), indent=1)+"\n")
    return f


class Yard:
    """An open space furnished as a room is: its own metres about `at`, the world's axes. Its solids are read from what stands in the scene."""
    def __init__(self, id, name, at, half, use, kind, about, whose, way):
        self.id, self.name, self.at, self.half, self.use, self.kind, self.about, self.whose, self.way = id, name, np.asarray(at, float), half, use, kind, about, whose, way
        self.reserves, self.things, self.left, self.people, self.gives, self.want, self.keep = [], [], [], [], [], [], []

    piece, goods = Room.piece, Room.goods

    def store(self, id, piece, at, yaw, why, **k):
        """A held piece on the nearest free ground to `at`, in the scene's metres. It is stood when the scene is whole (settle)."""
        self.want.append((id, piece, at, yaw, why, k))

    def settle(self, sc):
        """Every wanted piece stood where the finished scene leaves room for it."""
        F = Free(yard_solids(sc, self), [(*(np.asarray(self.way, float)[:2]-self.at[:2])*f, .7) for f in (1., .75, .5)]+[tuple(k) for k in self.keep])
        for id, piece, at, yaw, why, k in self.want:
            x, y = at[0]-self.at[0], at[1]-self.at[1]
            C = sorted(((x+i*.12, y+j*.12) for i in range(-16, 17) for j in range(-16, 17)), key=lambda c: math.hypot(c[0]-x, c[1]-y))
            z = 0.
            got = F.take(piece, [(*c, yaw) for c in C if abs(c[0]) < self.half[0]+.6 and abs(c[1]) < self.half[1]+.6], z)
            if got is None:
                raise SystemExit(f"{self.id}: there is no room for a {piece} near {at}")
            self._store(id, piece, got, z, why, **k)
        self.want = []

    def _store(self, id, piece, at, z, why, **k):
        self.reserves.append(dict(role="store", id=id+"-spot", position=r3([*at[:2], z, at[2]]), extent=[round(v+.02, 3) for v in table()[piece]["size"]], built=False))
        self.piece(id, piece, dict(fills=id+"-spot"), "store", why, **k)

    def top(self, id, at, yaw, size, z):
        """A built top out of doors: at in the scene's metres."""
        self.reserves.append(dict(role="top", id=id, position=r3([at[0]-self.at[0], at[1]-self.at[1], at[2]-self.at[2]+z, yaw]), extent=list(size), built=True, top=0.))


def yard_solids(sc, y):
    from furnish_solids import boxed
    near = mesh.Mesh()
    r = max(y.half)+3
    for k, p, a in sc.refs:
        lo, hi = sc.models[k].bounds()
        if math.hypot(*(p-y.at)[:2]) < r+max(np.abs([lo[:2], hi[:2]]).max(), 0):
            q = mesh.Mesh()
            q.boxes, q.hulls = sc.models[k].boxes, sc.models[k].hulls
            near.add(q, p-y.at, a)
    S = [b for b in boxed(near) if abs(b[0][0]) < y.half[0]+2 and abs(b[0][1]) < y.half[1]+2 and b[0][2]-b[1][2]/2 < 3.5 and b[0][2]+b[1][2]/2 > -1]
    e = .6                                                  # the ground itself, where it stands out of the water
    for u in np.arange(-y.half[0]-2, y.half[0]+2.01, e):
        for v in np.arange(-y.half[1]-2, y.half[1]+2.01, e):
            z = float(sc.ground(y.at[0]+u, y.at[1]+v))-y.at[2]
            if z > -1:
                S.append(((float(u), float(v), min(z, .0 if abs(z) < .09 else z)-.1), (e, e, .2), np.eye(3)))
    return S


def record_yard(sc, y):
    import furnish.check as check
    if y.want:
        y.settle(sc)
    f = D/"outdoors"/y.id
    f.mkdir(parents=True, exist_ok=True)
    S = yard_solids(sc, y)
    w = [*(np.asarray(y.way, float)[:2]-y.at[:2]), 0., 0.]
    w[3] = math.atan2(-w[1], -w[0])-math.pi/2
    room = dict(shell=y.id, title=y.name, outdoors=True, world=[round((sc.o[0]+y.at[0])*U, 1), round((sc.o[1]+y.at[1])*U, 1), round(y.at[2]*U, 1)], turn=0, operator=y.whose, about=y.about, arrival=r3(w), doors=[dict(slot="the way in", kind="way in", position=r3(w), arrival=r3(w))],
                checks={}, views={}, lights=[], fires=[], reserves=y.reserves, zones=[dict(zone="A", lo=[-y.half[0], -y.half[1], 0.], hi=[y.half[0], y.half[1], 3.4], floor=round(4*y.half[0]*y.half[1], 1), headroom=3.)], uses=[], serves=[], walls=[], people=y.people, gives=y.gives, built=dict(by="Argonian"))
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(f/"solids.json", S)
    (f/"furnish.json").write_text(json.dumps(dict(room=y.id, kind=y.kind, whose=y.whose, about=y.about, things=y.things, left_free=y.left), indent=1)+"\n")
    return f


def checked(f):
    import contextlib
    import io
    import furnish.check as check
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            check.main([str(f), "--plan", str(MAPS/f"{f.name}.plan.png")])
        except SystemExit:
            pass
    return b.getvalue()


# ------------------------------------------------------------------------------------------------ the outside's files
def world(sc, p): return [round(float(v)*U, 1) for v in np.asarray(p, float)+sc.o]


def rows(sc):
    out, seen = [], {}
    for k, p, y in sc.refs:
        i = f"{sc.id} {k} {p.round(2).tolist()} {round(y, 2)}"
        if i in seen:
            raise SystemExit(f"twice in one place: {i}")
        seen[i] = 1
        out.append(dict(id="show-woven-floating/"+hashlib.sha1(i.encode()).hexdigest()[:16], key=PRE+k, section=sc.id, pos=world(sc, p), turn=round(-math.remainder(y, math.tau), 6), scale=1., what=sc.what.get(k, k)))
    return out


def door_rows(sc):
    out, R = [], {r.id: r for r in sc.rooms}
    t = lambda a: round(-math.remainder(a, math.tau), 4)
    for q in sc.doors:
        out.append(dict(id=q["slot"], slot=q["slot"], building=q["building"], kind="entry", key=PRE+q["key"], pos=world(sc, q["at"]), turn=t(q["yaw"]), middle=world(sc, q["at"]+[0, 0, 1.06]), arrival=world(sc, q["arrival"]), facing=t(q["yaw"]), what=q["what"], partner=q["slot"]+"/in", **({"lock": q["lock"]} if q["lock"] else {})))
        if not any(d["partner"] == q["slot"] for d in R[q["room"]].doors):
            raise SystemExit(f"{q['slot']}: the room has no such door")
    for r in sc.rooms:
        for d in r.doors:
            a = d["looks"]+math.pi/2
            arr = d["at"]-[math.cos(d["looks"])*1.1, math.sin(d["looks"])*1.1, 0]
            m = lambda p: [round(float(v)*U, 1) for v in p]
            out.append(dict(id=d["slot"], slot=d["slot"], building=r.id, kind=d["kind"], key=PRE+d["leaf"], room=f"rooms/{r.id}", pos=m(d["at"]), turn=t(a), middle=m(d["at"]+[0, 0, 1.06]), arrival=m(arr), facing=t(a), what=d["says"], partner=d["partner"]))
    slots = {q["slot"]: q for q in out}
    for q in out:
        if slots.get(q["partner"], {}).get("partner") != q["slot"]:
            raise SystemExit(f"{q['slot']}: its other side does not lead back")
    return out
