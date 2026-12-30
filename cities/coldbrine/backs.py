"""python cities/coldbrine/backs.py [outside|Mine|PanHouse|Hut|Shed ...]     Every face whose back a walker can see: in the game such a face is not there."""
import importlib
import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import inside_look
import land
import models
from check import soil, turned
from lite import faces
from stock import FIBRE, LEAF


def look(P, refs, eyes, name, skip=(LEAF,), ground=None):
    T, of = [], []
    for k, x, y, a, z, s in refs:
        for mat, r in P[k].items():
            if mat not in skip:
                T.append(turned(r[0], x, y, a, z, s))
                of += [(k, mat)]*len(r[0])
    if ground is not None:
        T.append(ground)
        of += [("ground", "")]*len(ground)
    T = np.concatenate(T)
    bad = faces.backs(T, np.array(eyes, float))
    area = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2
    C = Counter()
    for i in bad:
        C[of[i]] += area[i]
    out = [f"{name}: {len(T)} faces, {len(eyes)} eyes, {len(bad)} seen from behind: "+", ".join(f"{k[0]}/{k[1]} {v:.2f}" for k, v in C.most_common(12))]
    n = Counter()
    for i in sorted(bad, key=lambda i: -area[i]):
        n[of[i]] += 1
        if n[of[i]] < 3 and area[i] > .004:
            out.append(f"   {of[i]} {T[i].mean(0).round(2)} {area[i]:.3f} from {np.round(eyes[bad[i]], 1)}")
    return "\n".join(out[:26])


def one(name):
    if name in ("north", "south"):
        P, R = {}, []
        for p in ("coldbrine", "marshgate"):
            P.update({k: m.merged() for k, m in models.pieces(p).items()})
            R += models.refs(p)
        place = "coldbrine" if name == "north" else "marshgate"
        R = [r for r in R if r[0] in models.pieces(place)]
        E = models.eyes(place)
        return look(P, R, E, name, ground=soil())
    D = importlib.import_module(inside_look.ROOMS[name]).scene(name)
    E = [v[0] for k, v in D["views"].items() if k != "plan"]
    return look(D["pieces"], [(*q[:5], 1.) for q in D["placed"]], E, name)


if __name__ == "__main__":
    want = sys.argv[1:] or ["north", "south", "Mine", "PanHouse", "Hut", "Shed"]
    with ProcessPoolExecutor(3) as ex:
        for s in ex.map(one, want):
            print(s, flush=True)
