"""What stands along Teel-Fen's walks and in its spaces, for `python kits/core/lite/dressed.py cities/teel-fen`: the ground and everything built as
solid, and the ready-made furniture, the plants and the moss on the older figures as dressing. The tree is left out: it is the game's own model, and
its shape is not ours to guess."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import models  # noqa: E402
import plan  # noqa: E402
import spaces  # noqa: E402
from lite import plants as grown  # noqa: E402
from stock import MOSS  # noqa: E402

D = plan.HERE/"draft"
TABLE = json.loads((plan.HERE.parents[1]/"kits"/"core"/"furnish"/"table.json").read_text())["pieces"]
FLAT = ("rug", "mat")          # what lies on the ground is no dressing
back = lambda p: ((p[0]-plan.ANCHOR[0])/plan.U, (p[1]-plan.ANCHOR[1])/plan.U)


def prism(outline, z0, z1):
    """An outline between two heights: its sides and its top."""
    P = np.asarray(outline, float)
    Q = np.roll(P, -1, 0)
    c = P.mean(0)
    up = lambda p, z: np.c_[p, np.full(len(p), z)]
    return np.concatenate([np.stack([up(P, z0), up(Q, z0), up(Q, z1)], 1), np.stack([up(P, z0), up(Q, z1), up(P, z1)], 1),
                           np.stack([up(P, z1), up(Q, z1), up(np.tile(c, (len(P), 1)), z1)], 1)])


def thing(piece, pose, z0):
    """A ready-made piece by its measured outline at every height, where it stands."""
    T = np.concatenate([prism(o, *q["z"]) for q in TABLE[piece]["layers"] for o in q["outlines"]])
    x, y, z, a = pose
    c, s = math.cos(a), math.sin(a)
    return T @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T+(x, y, z0+z)


def furniture():
    """[(space, id, piece, triangles)] of everything that stands in the spaces."""
    out = []
    for f in sorted((D/"outdoors").glob("*/furnish.json")):
        z0 = json.loads((f.parent/"room.json").read_text())["world"][2]/plan.U
        for t in json.loads(f.read_text())["things"]:
            if t.get("pose") and t.get("piece") in TABLE:
                out.append((f.parent.name, t["id"], t["piece"], thing(t["piece"], t["pose"], z0)))
    return out


def ground():
    x0, y0, s, Z = plan.grid()
    X, Y = np.meshgrid(x0+np.arange(Z.shape[1])*s, y0+np.arange(Z.shape[0])*s)
    Q = np.stack([X, Y, np.maximum(Z, 0)], -1)          # the water is as solid to the eye as the ground
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])


def built():
    """(everything built, the moss on it)."""
    solid, moss = [ground()], []
    for i, (k, *_r) in enumerate(spaces.SEATED):
        own = np.concatenate([np.full(len(np.asarray(r[0]).reshape(-1, 3, 3)), m == MOSS) for m, rows in models.pieces()[k].parts.items() for r in rows])
        T = spaces.triangles(i)
        solid.append(T[~own])
        moss.append(T[own])
    return np.concatenate(solid), np.concatenate(moss)


def shape(p):
    """The leaves and the stem of one row of plants.json, in the plan's metres. A row is in the world's units, and those do not begin at the anchor."""
    return np.concatenate([t for t in grown.stand_in(p, plan.U) if len(t)])-(plan.ANCHOR[0]/plan.U, plan.ANCHOR[1]/plan.U, 0)


def growth(rows=None):
    rows = json.loads((D/"plants.json").read_text()) if rows is None else rows
    return np.concatenate([np.zeros((0, 3, 3)), *map(shape, rows)])


def walks():
    """[(id, line, width)] of every way that people walk here."""
    s = {q["id"]: q for q in json.loads((D/"spots.json").read_text())}
    line = lambda i: [back(p) for p in s[i]["line"]]
    x, y = plan.GATE[:2]
    foot = y-plan.LONG-.4
    return [("walk.line", line("walk.line"), 1.5), ("walk.minder", line("walk.minder"), 1.5), ("way.south-east", line("way.south-east"), 3.),
            ("way.slump", [(x, plan.path(x)), (x, foot), (x, y)], 1.5), ("arrive.road", [(36., 17.), (41., 14.), (43.6, 8.)], 1.5)]


def yards():
    out = [(s["id"], [back(p) for p in s["outline"]]) for s in json.loads((D/"spaces.json").read_text())["spaces"]]
    x, y = plan.TREE[:2]
    return out+[("Tree", [(x+9*math.cos(t), y+9*math.sin(t)) for t in np.linspace(0, math.tau, 24, endpoint=False)])]


def measured(rows=None):
    solid, moss = built()
    flat = lambda p: any(w in p.split() for w in FLAT)
    F = furniture()
    return dict(solid=np.concatenate([solid, *(t for *_, p, t in F if flat(p))]), dressing=np.concatenate([moss, growth(rows), *(t for *_, p, t in F if not flat(p))]),
                streets=walks(), spaces=yards(), top=lambda P: np.array([plan.ground(x, y)+2. for x, y in P]))
