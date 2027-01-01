"""python cities/show-root-canopy/look.py trunk_hall[:0,1] [more ...]     A room made, checked and drawn by itself in under a minute: the loop a room is brought to its study in.

    A scene's id (egg-bank:0,1) draws its outside as build.py last wrote it.
    :0,1      only those of the room's views, by number      --at=x,y,z:x,y,z   an eye and what it looks at, for a close look, in place of the views

Each room runs in a process of its own. build.py makes the same room again for the hand-over.
"""
import importlib
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import place
from place import CITY, D, HERE, PRE, ROOT, check


def as_exported(pack):
    """Draw with the sheets as they are exported, 2048 where they are 2048. A page that is sent has to be small, so the explorer halves every sheet of a scene until it fits; a picture need not."""
    if getattr(pack, "whole_sheets", False):
        return pack
    lay = pack.sheets
    pack.sheets = lambda city, mats, out, room_, files, make, lib=None: lay(city, mats, out, 10**9, 40, make, lib)
    pack.whole_sheets = True
    return pack


AT = [q[5:] for q in sys.argv[1:] if q.startswith("--at=")]


def one(name, views):
    import build
    import rooms
    from lite import nif, shade
    import rootkit as rk
    sys.path.insert(0, str(ROOT/"viewer/explorer"))
    pack = as_exported(importlib.import_module("pack"))          # the explorer's, viewer/explorer/pack.py
    t = time.time()
    r = getattr(rooms, name)().write()
    build.WORK.mkdir(parents=True, exist_ok=True)
    shade.place({k: v for k, v in r.P.items() if k not in build.BLADES}, [(k, np.array([x, y, z]), q, 1., "") for k, x, y, z, q, _ in r.refs if k in r.P and k not in build.BLADES], low=.42, reach=1.8, skip=build.SKIP, store=build.WORK/f"{r.name}.shade")
    check.main([str(D/"rooms"/r.name)])
    P = {**{k: m for k, m in r.P.items() if k not in place.SHARED}, **{k: m for k, m in place.shared().items() if any(q[0] == k for q in r.refs)}}
    for k, m in P.items():          # said, and drawn all the same: build.py is the one that refuses
        if m.count > 40000:
            print(f"OVER its cost: {k} {m.count:,} triangles")
    from lite import cost
    for k in ("building", "room"):
        cost.LIMITS[k] = dict(cost.LIMITS[k], triangles=90000)
    nif.write([dict(path=D/"Data/meshes/Argonia/RootCanopy"/f"{PRE}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, big=k not in place.SHARED) for k, m in P.items()], build.TEX, rk.LOOKS)
    build.sheets()
    B = json.loads((D/"bases.json").read_text())
    for k, m in P.items():
        lo, hi = m.bounds()
        B[PRE+k] = dict(model=rf"Argonia\RootCanopy\{PRE}{k}.nif", sig="DOOR" if k == "Leaf" else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    S = next(s for s in json.loads((HERE/"scenes.json").read_text())["scenes"] if r.name in s["rooms"])
    V = [v for v in S["views"] if v.get("room") == r.name]
    V = [V[i] for i in views] if views else V
    V = [dict(V[0], name=f"at {q}", eye=[float(v) for v in q.split(":")[0].split(",")], look=[float(v) for v in q.split(":")[1].split(",")]) for q in AT] or V
    S = dict(S, id=f"look-{r.name}", rooms=[r.name], views=V, radius=9)
    out = ROOT/"work/explore"/CITY
    out.mkdir(parents=True, exist_ok=True)
    C = pack.City(CITY, None)
    pack.scene(C, S, out)
    print(r.name, sum(m.count for m in P.values()), "triangles;", f"{time.time()-t:.0f} s;", *[q for q in C.wrong if "door" not in q and "nothing placed" not in q])
    subprocess.run(["node", str(ROOT/"viewer/explorer/shoot.js"), str(out), S["id"], "pictures"])


def scene(name, views):
    """An outdoor scene as build.py last wrote it, only the views asked for."""
    sys.path.insert(0, str(ROOT/"viewer/explorer"))
    pack = as_exported(importlib.import_module("pack"))          # the explorer's, viewer/explorer/pack.py
    S = next(s for s in json.loads((HERE/"scenes.json").read_text())["scenes"] if s["id"] == name)
    V = [v for v in S["views"] if not v.get("room")]
    V = [V[i] for i in views] if views else V
    V = [dict(V[0], name=f"at {q}", eye=[float(v) for v in q.split(":")[0].split(",")], look=[float(v) for v in q.split(":")[1].split(",")]) for q in AT] or V
    S = dict(S, id=f"look-{name}", rooms=[], views=V)
    out = ROOT/"work/explore"/CITY
    pack.scene(pack.City(CITY, None), S, out)
    subprocess.run(["node", str(ROOT/"viewer/explorer/shoot.js"), str(out), S["id"], "pictures"])


if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if not q.startswith("--")]
    if len(a) == 1:
        n, _, v = a[0].partition(":")
        (scene if "-" in n else one)(n, [int(i) for i in v.split(",") if i])
    else:
        with ThreadPoolExecutor(3) as ex:
            for q in ex.map(lambda q: subprocess.run([sys.executable, __file__, q], capture_output=True, text=True), a):
                print((q.stdout+q.stderr[-1500:]).strip())
