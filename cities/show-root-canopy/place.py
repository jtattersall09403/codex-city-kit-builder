"""The show ground of the root-canopy lane: where every piece stands, its doors, fires, held things and spaces, and the records the game side reads.

Metres here, 70 of the game's units to one; 0, 0 of the ground is 0, 0 of the world. Five scenes lie 200 m apart on one marsh whose water is at z = 0.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [p for p in (str(ROOT/"kits/root-and-sap"),) if p not in sys.path]
import rootkit as rk  # noqa: E402
import herbs  # noqa: E402
from lite import mesh  # noqa: E402
from furnish import check  # noqa: E402

U = 70.
CITY, PRE = "show-root-canopy", "ARGRcn"
D = HERE/"draft"
HELD = json.loads((ROOT/"kits/core/furnish/held.json").read_text())
HELD = HELD.get("things", HELD) if isinstance(HELD, dict) else HELD
rid = lambda *a: f"{CITY}/"+hashlib.sha1("|".join(map(str, a)).encode()).hexdigest()[:16]


def held(*names):
    """Ids of held loose things by their names, one each."""
    out = []
    for n in names:
        q = [i for i, r in HELD.items() if r["name"] == n]
        if not q:
            q = [i for i, r in HELD.items() if n in r["name"]]
        if not q:
            raise KeyError(f"no held thing is called {n}")
        out.append(q[0])
    return out


class Place:
    def __init__(s, scene, centre, ground):
        s.scene, s.c, s.f = scene, np.array([*centre, 0.], float), ground
        s.P, s.big, s.refs, s.doors, s.fires, s.lights, s.held, s.hist, s.spaces, s.plants, s.furn = {}, set(), [], [], [], [], [], [], [], [], {}

    def g(s, x, y):
        """The ground at a point of the scene."""
        return s.f(np.asarray(x, float), np.asarray(y, float))

    def add(s, key, m, big=False):
        s.P[key] = m
        if big:
            s.big.add(key)
        return key

    def put(s, key, x=0., y=0., z=None, yaw=0., what="", m=None, big=False, n=None):
        """Stand a piece in the scene's own metres. m: its mesh, the first time. z None: on the ground."""
        if m is not None:
            s.add(key, m, big)
        z = float(s.g(x, y)) if z is None else z
        s.refs.append((key, float(x), float(y), float(z), float(yaw), what or key))
        return s

    def door(s, room, d, x=0., y=0., yaw=0., what="", leaf="Leaf", kind="entry"):
        """A way in: d is what Trunk.door or .gap gave, on a piece that stands at x, y turned by yaw."""
        c, q = math.cos(yaw), math.sin(yaw)
        X, Y, z = d["at"]
        p = np.array([x+c*X-q*Y, y+q*X+c*Y, z+d.get("z", 0.)])
        a = d["angle"]+yaw
        out = np.array([math.cos(a), math.sin(a), 0])
        s.doors.append(dict(room=room, at=p, angle=a, w=d["w"], h=d["h"], leaf=bool(leaf), what=what, kind=kind, arrival=p+out*1.5))
        if leaf:
            f = a+math.pi/2
            h = p-np.array([math.cos(f), math.sin(f), 0])*d["w"]/2
            s.refs.append((leaf, *map(float, h), float(f), what or "the door"))
        return p

    def fire(s, i, kind, at, width, light=True, **k):
        s.fires.append(dict(id=f"{s.scene}-{i}", kind=kind, at=[float(v) for v in at], width=width, light=light, shadow=False, fixture=PRE+("Lamp" if kind == "lantern" else f"{FIRES[s.scene]}Hearth"), **({"light_at": [float(at[0]), float(at[1]), float(at[2])-.42]} if kind == "lantern" else {}), **k))

    def lantern(s, i, at, yaw=0., key="Lamp", light=True, why=None):
        """One of the lane's own lamps, with the row for its flame."""
        s.refs.append((key, *map(float, at), float(yaw), "a lamp of hide"))
        s.fire(i, "lantern", (at[0], at[1], at[2]-LAMP), .10, light, **({"why": why} if why else {}))

    def stand(s, i, form, want, at, yaw=0., why=""):
        """A fixed or loose thing of the game's, by its own id."""
        s.held.append(dict(id=f"{s.scene}-{i}", form=form, want=want, at=[round(float(v), 3) for v in at], turn=round(yaw, 4), why=why))

    # ---- in the world
    def w(s, p):
        p = np.asarray(p, float)+s.c
        return [round(float(v)*U, 1) for v in p]


FIRES = {"crown-village": "Vil", "tapped-root": "Roo", "egg-bank": "Egg", "three-caps": "Cap", "fallen-tree": "Fal"}
LAMP = .62          # how far under its hook a lamp's wick is


def tilt(m, at, axis, a):
    """A model turned by a about a level axis through `at`."""
    x = rk.unit(np.asarray(axis, float))
    K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
    R = np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K @ K
    at = np.asarray(at, float)
    out = mesh.Mesh()
    for k, rows in m.parts.items():
        for P, V, C, N in rows:
            out._put(k, (P-at) @ R.T+at, V, C, N @ R.T)
    for h in m.hulls:
        out.hull((np.asarray(h)-at) @ R.T+at)
    for x, y, z, w, d, h, t in m.boxes:
        c, q = math.cos(t), math.sin(t)
        B = np.array([(i*w/2, j*d/2, k*h/2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) @ np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]]).T+(x, y, z)
        out.hull((B-at) @ R.T+at)
    return out


def shared():
    """Pieces every scene uses: the door leaf and the lamp of hide."""
    import cell
    import lamp
    return dict(Leaf=cell.leaf(), Lamp=lamp.lamp(), **herbs.models())


SHARED = ("Leaf", "Lamp", *herbs.BUNCHES, "HungGourds", "HungRoots", "HungSapSkin")
WHAT = dict(HungGourds="gourds in a net", HungRoots="roots on a string", HungSapSkin="a skin of sap hung to thicken")


def hung(P, refs, extra=()):
    """Rows for all that the pieces placed in `refs` leave hanging to be taken: (key, x, y, z, yaw, what). extra: meshes that stand at the origin besides."""
    out = []
    for m, x, y, z, a in [(P[k], *q[:4]) for k, *q in refs if k in P]+[(m, 0., 0., 0., 0.) for m in extra]:
        c, s = math.cos(a), math.sin(a)
        for k, p, t in m.__dict__.get("hung", ()):
            out.append((k, float(x+c*p[0]-s*p[1]), float(y+s*p[0]+c*p[1]), float(z+p[2]), float(a+t), WHAT.get(k, "herbs hung to dry")))
    return out
