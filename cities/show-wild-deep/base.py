"""What a scene is made of: a Space is one room or one stretch of open ground, in its own metres, with everything that stands in it said once.

    s = Space("GlassHome", "A knapper's home", centre=(0, 0), inside=True)
    s.piece("GlassHomeShell", mesh, kind="room"); s.use("GlowCaps1", (3, 2, 0), .4)
    s.fire(...); s.light(...); s.plant(...); s.held(...); s.door(...); s.reserve(...); s.zone(...); s.thing(...); s.goods(...)
"""
import hashlib
import math
import os
import pickle
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/"kits"/"wild-deep"), str(HERE)]
import stock  # noqa: E402
from stock import mesh  # noqa: E402

CACHE = ROOT/"work"/"wild-deep"/"cache"
CENTRES = dict(burnt=(0., 0.), falls=(320., 0.), feather=(0., 320.), jungle=(320., 320.))          # where each scene stands on the one ground, metres
U = 70.
SOLID = os.environ.get("SOLID") == "1"          # what a body meets is worked out for the export alone: it takes longer than the drawing


class Space:
    def __init__(self, name, title, about, scene, inside=True, centre=None, kind="lair", people="", hour="day"):
        self.name, self.title, self.about, self.scene, self.inside, self.kind, self.people, self.hour = name, title, about, scene, inside, kind, people, hour
        self.centre = centre or CENTRES[scene]
        self.P, self.refs, self.fires, self.lights, self.plants, self.heldrows, self.doors, self.reserves, self.zones, self.uses, self.things = {}, [], [], [], [], [], [], [], [], [], []
        self.water, self.falls, self.left, self.views, self.checks, self.windows, self.walls, self.lives, self.gives, self.serves, self.ways = [], [], [], {}, {}, [], [], [], [], [], []
        self.ambient, self.fog, self.arrival, self.ground, self.extra = ((.03, .035, .04), (.015, .016, .018), (.022, .026, .03)), dict(near=8., far=70., most=.35, colour=(.10, .13, .13)), None, None, {}

    # -- models
    def piece(self, key, m, kind=None, big=False, at=(0, 0, 0), yaw=0., door=False, what=""):
        if not m.count:
            return
        self.P[key] = dict(mesh=m, kind=kind, big=big, door=door)
        self.use(key, at, yaw, what=what)

    def store(self, key, m, kind=None, big=False):
        """A model that `use` places as often as wanted."""
        self.P[key] = dict(mesh=m, kind=kind, big=big, door=False)

    def shell(self, name, skin, *a, kind="room", **k):
        for (i, j), m in skin.meshes(*a, solid=SOLID, **k).items():
            self.piece(f"{name}{chr(65+i)}{j}", m, kind=kind)

    def use(self, key, at, yaw=0., scale=1., what=""):
        self.refs.append((key, tuple(round(float(v), 4) for v in at), round(float(yaw), 5), scale, what))

    # -- light, growth, held pieces
    def fire(self, id, kind, at, width=None, light=True, **k):
        self.fires.append({"id": id, "kind": kind, "at": [round(float(v), 3) for v in at], **({"width": width} if width else {}), "light": light, **k})

    def light(self, id, at, radius, colour, strength=1., shadow=False, kind="glow", fixture=""):
        self.lights.append(dict(kind=kind, id=id, at=[round(float(v), 2) for v in at], radius=radius, strength=strength, colour=list(colour), shadow=shadow, fixture=fixture))

    def plant(self, kind, at, tall, wide=None, **k):
        from lite.plants import KINDS
        q = KINDS[kind]
        tall = min(max(tall, q["least"]), q["most"])
        wide = max(wide or 0., q["spread"]*tall)
        self.plants.append({"id": f"{self.name}-{kind}-{len(self.plants)}", "kind": kind, "at": [round(float(v), 3) for v in at], "tall": round(tall, 2), "wide": round(wide, 2), "turn": round(len(self.plants)*2.4 % 6.28, 2), **k})

    def held(self, id, base, at, turn=0., why="", scale=1.):
        self.heldrows.append(dict(id=id, base=base, at=[round(float(v), 3) for v in at], turn=round(turn, 4), scale=scale, why=why))

    # -- what the furniture reads
    def door(self, slot, base, at, yaw, arrival, partner, says, kind="entry", clear=(1.2, 2.2), leaves=0):
        p = [*[round(float(v), 3) for v in at], round(yaw, 4)]
        a = [*[round(float(v), 3) for v in arrival[:3]], round(arrival[3] if len(arrival) > 3 else yaw, 4)]
        self.doors.append(dict(slot=slot, base="ARGWil"+base, kind=kind, leaves=leaves, partner=partner, position=p, arrival=a, clear=list(clear), says=says))
        self.arrival = self.arrival or a

    def zone(self, id, lo, hi, headroom=2.4):
        self.zones.append(dict(zone=id, lo=list(map(float, lo)), hi=list(map(float, hi)), floor=round((hi[0]-lo[0])*(hi[1]-lo[1]), 1), headroom=headroom))

    def reserve(self, id, role, at, turn, extent, built=False):
        self.reserves.append(dict(id=id, role=role, position=[*[round(float(v), 3) for v in at], round(turn, 4)], extent=list(extent), built=built))

    def part(self, use, at, size):
        self.uses.append(dict(use=use, at=list(at), size=list(size)))

    def thing(self, id, piece, role, put, why, **k):
        self.things.append(dict(id=id, piece=piece, role=role, put=put, **k, why=why))

    def made(self, id, what, role, put, why, **k):
        self.things.append(dict(id=id, made=what, role=role, put=put, **k, why=why))

    def goods(self, id, put, goods, items, why, amount="some", owner="nobody", **k):
        self.things.append(dict(id=id, role="goods", put=put, goods=goods, owner=owner, amount=amount, items=list(items), **k, why=why))

    def free(self, id, at, why, wall=None):
        self.left.append(dict(id=id, at=at, **({"wall": wall} if wall else {}), why=why))

    def view(self, name, eye, look, lens=22):
        self.views[name] = (tuple(map(float, eye)), tuple(map(float, look)), lens)

    @property
    def count(self):
        return sum(self.P[r[0]]["mesh"].count for r in self.refs)


def sources(*more):
    return [*sorted((ROOT/"kits"/"wild-deep").glob("*.py")), ROOT/"kits/core/lite/hollow.py", HERE/"base.py", *more]


def trod(H, *lines, r=1.3):
    """The floor along these lines is worn smooth before anything is carved there: a walker steps up 40 cm and no more, and a rock's own beds stand higher than that."""
    for L in lines:
        L = np.array(L, float)[:, :2]
        for a, b in zip(L[:-1], L[1:]):
            n = max(1, int(np.linalg.norm(b-a)/(r*.55)))
            H.level(*[(*(a+(b-a)*k/n), r) for k in range(n+1)])
    return H


def pads(H, space):
    """Flat ground where the space's furniture is to stand (furnishing.SPOTS)."""
    from furnishing import SPOTS
    for k, role, x, y, z, turn, size, made in SPOTS.get(space, ()):
        if isinstance(z, (int, float)) and all(a[0]+.5 < v < a[-1]-.5 for a, v in zip(H.ax[:2], (x, y))) and H.o[2]+.5 < z < H.ax[2][-1]:
            H.pad(x, y, max(.75 if made else .9, math.hypot(*size[:2])/2*1.45), z)


def carved(name, make):
    """The hollow and its cut surface, (H, V), kept while the function that carves it and the carver stand as they are."""
    import inspect
    h = hashlib.sha1(inspect.getsource(make).encode()+repr(make.__defaults__).encode()+"".join(repr(__import__("furnishing").SPOTS.get(k)) for k in re.findall(r'pads\(\w+, "(\w+)"\)', inspect.getsource(make))).encode()+(ROOT/"kits/core/lite/hollow.py").read_bytes()+(ROOT/"kits/wild-deep/deep.py").read_bytes()).hexdigest()[:12]
    f = CACHE/f"cut-{name}-{h}.pkl"
    if not f.exists():
        H, V = make()
        H.light()
        CACHE.mkdir(parents=True, exist_ok=True)
        [p.unlink() for p in CACHE.glob(f"cut-{name}-*.pkl")]
        f.write_bytes(pickle.dumps((H, V)))
    return pickle.loads(f.read_bytes())


def _rest(make):
    """The text of a space's file without the other spaces in it: a helper that it calls may stand anywhere there."""
    import inspect
    import scenes
    mod = sys.modules[make.__module__]
    t = inspect.getsource(mod)
    for v in scenes.SPACES.values():
        m, f = v.split(":")
        if m == mod.__name__ and f != make.__name__:
            t = t.replace(inspect.getsource(getattr(mod, f)), "")
    return t


def built(name, make, file):
    """The space, made once for each state of its own file and of the kit's; seconds when nothing changed."""
    import inspect
    h = hashlib.sha1(b"".join(f.read_bytes() for f in sources() if f.name != "paint.py")+inspect.getsource(make).encode()+_rest(make).encode()).hexdigest()[:12]
    f = CACHE/f"{name}-{h}-{int(SOLID)}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    s = make()
    CACHE.mkdir(parents=True, exist_ok=True)
    [p.unlink() for p in CACHE.glob(f"{name}-*.pkl")]
    f.write_bytes(pickle.dumps(s))
    return s
