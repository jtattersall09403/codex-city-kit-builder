"""python cities/show-root-canopy/build.py [scene ...]     The show scenes of the root-canopy lane as game files, with every record beside them. NIFLY names nifly's folder.

    village rootroad eggbank caps fallen      only these are made again; the rest is remembered from the last run
    --records                                 the records alone, no model written
"""
import hashlib
import json
import math
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import place
from place import D, HERE, PRE, ROOT, U, check, rid, rk
from lite import mesh, shade

SCENES = ("village", "rootroad", "eggbank", "caps", "fallen")
WORK = ROOT/"work/root-canopy"
BLADES = "Reeds", "Sward", "CampSward", "CapTurf", "WardenFringe", "BankLip", "HallTwigs", "KnotMoss", "RoadDownWall", "KnotThroat", "KnotMossPads", "KnotHairs", "KnotMossButtress", "KnotMossFeet", "NestMoss", "NestRings", "TrunkFurs"          # a blade's foot stands in the mud: shaded like a solid it goes black
SKIP = (rk.LEAF, rk.MOSS, rk.HIDE, rk.AMBER, rk.GLOW)
TEX = r"Argonia\RootAndSap"


def world(P, p):
    return P.w(p)


def far_cut(m, cell=.75):
    """The same shape for far away: corners gathered to a net of `cell` metres, faces that fall together left out."""
    out = mesh.Mesh()
    size = max(m.bounds()[1]-m.bounds()[0])
    cell = max(cell, size/26)
    for k, rows in m.parts.items():
        if k in ("RooFibre", rk.MOSS, rk.CLOTH, "RooGoods", "RooWood") and size > 9:
            continue
        P = np.concatenate([r[0] for r in rows])
        V, C, N = (np.concatenate([r[i] for r in rows]) for i in (1, 2, 3))
        if k == rk.LEAF:          # every fourth card, at twice its size
            n = len(P)//4*4
            i = (np.arange(n//4)//2) % 4 == 0
            q = P[:n].reshape(-1, 4, 3, 3)[i]
            c = q.reshape(len(q), -1, 3).mean(1)[:, None, None]
            out.tris(k, (c+(q-c)*1.7).reshape(-1, 3, 3), V[:n].reshape(-1, 4, 3, 2)[i].reshape(-1, 3, 2), C[:n].reshape(-1, 4, 3, 3)[i].reshape(-1, 3, 3), N[:n].reshape(-1, 4, 3, 3)[i].reshape(-1, 3, 3))
            continue
        Q = P.reshape(-1, 3)
        key, inv = np.unique(np.round(Q/cell).astype(int), axis=0, return_inverse=True)
        inv = inv.ravel()
        w = np.bincount(inv)[:, None]
        M = np.stack([np.bincount(inv, Q[:, i]) for i in range(3)], 1)/w
        B = np.stack([np.bincount(inv, C.reshape(-1, 3)[:, i]) for i in range(3)], 1)/w
        t = inv.reshape(-1, 3)
        ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
        s, first = np.unique(np.sort(t[ok], 1), axis=0, return_index=True)
        t, V, N = t[ok][first], V[ok][first], N[ok][first]
        f = np.cross(M[t[:, 1]]-M[t[:, 0]], M[t[:, 2]]-M[t[:, 0]])
        bad = (f*N.sum(1)).sum(1) < 0
        t[bad], V[bad], N[bad] = t[bad][:, ::-1], V[bad][:, ::-1], N[bad][:, ::-1]
        out.tris(k, M[t], V, B[t], N)
    return out


def ground_solids(P):
    return None


def make(name):
    """One scene: its pieces shaded where they stand, its rooms, its records."""
    import importlib
    import rooms
    import spaces
    t = time.time()
    P = importlib.import_module(name).outside()
    P.P.update(place.shared())
    P.refs += place.hung(P.P, P.refs)
    X, Y = np.meshgrid(np.arange(-46, 46.1, 1.), np.arange(-46, 46.1, 1.))
    Z = P.g(X, Y)
    Q = np.stack([X, Y, Z], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    land = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    WORK.mkdir(parents=True, exist_ok=True)
    shade.place({k: m for k, m in P.P.items() if k not in BLADES}, [(k, np.array([x, y, z]), r, 1., "") for k, x, y, z, r, _ in P.refs if k not in BLADES], extra=[land], low=.40, reach=2.6, skip=SKIP, store=WORK/f"{name}.shade")
    R = []
    for f in rooms.ALL:
        r = None
        if ROOM_OF[f.__name__] == name:
            r = f().write()
            r.P.update({k: v for k, v in place.shared().items()})
            shade.place({k: v for k, v in r.P.items() if k not in place.SHARED and k not in BLADES}, [(k, np.array([x, y, z]), q, 1., "") for k, x, y, z, q, _ in r.refs if k not in place.SHARED and k not in BLADES], low=.42, reach=1.8, skip=SKIP, store=WORK/f"{r.name}.shade")
            print("==", r.name)
            check.main([str(D/"rooms"/r.name)])
            R.append(r)
    S = [f(P) for f in spaces.ALL[name]]
    print(name, "made in", round(time.time()-t, 1), "s", flush=True)
    raw = lambda m: (m.parts, m.boxes, m.hulls)
    return name, dict(scene=P.scene, c=P.c, P={k: raw(m) for k, m in P.P.items()}, big=P.big, refs=P.refs, doors=P.doors, fires=P.fires, lights=P.lights, held=P.held, hist=P.hist, plants=P.plants, start=P.start, spaces=S, land=(X[0], Y[:, 0], Z),
                      rooms=[dict(name=r.name, P={k: raw(m) for k, m in r.P.items()}, refs=r.refs) for r in R])


ROOM_OF = dict(trunk_house="village", hung_guest="village", hung_family="village", root_road="rootroad", egg_gallery="eggbank", minder_lodge="eggbank", sedge_lodge="eggbank", stem_lodging="caps", gill_hall="caps", trunk_hall="fallen")


NEW = []


def remembered(want):
    out, todo = {}, []
    code = max(q.stat().st_mtime for d in (HERE, *(ROOT/"kits"/k for k in ("root-and-sap", "canopy", "spore-tree", "core/lite"))) for q in (*d.glob("*.py"), *d.glob("furnish.json")))
    for n in SCENES:
        f = WORK/f"{n}.pkl"
        if n in want or not f.exists() or (not want and f.stat().st_mtime < code):          # with no scene named, whatever is older than the code is made again
            todo.append(n), NEW.append(n)
        else:
            out[n] = pickle.loads(f.read_bytes())
    with ProcessPoolExecutor(4) as ex:
        for n, d in ex.map(make, todo):
            (WORK/f"{n}.pkl").write_bytes(pickle.dumps(d))
            out[n] = d
    return {n: out[n] for n in SCENES}


def unraw(q):
    m = mesh.Mesh()
    m.parts, m.boxes, m.hulls = {k: list(v) for k, v in q[0].items()}, list(q[1]), list(q[2])
    return m


def main(a):
    from lite import nif
    rk.paint()
    W = remembered([q for q in a if not q.startswith("-")])
    P, big, refs, doors, fires, lights, held, hist, plants, spaces = {}, set(), [], [], [], [], [], [], [], []
    ren = lambda n, k: k if k in place.SHARED else f"{n[:3].title()}{k}"
    for n, d in W.items():
        w = lambda p: [round(float(v)*U, 1) for v in np.asarray(p, float)+d["c"]]
        for k, q in d["P"].items():
            P[ren(n, k)] = unraw(q)
        big |= {ren(n, k) for k in d["big"]}
        for i, (k, x, y, z, r, what) in enumerate(d["refs"]):
            refs.append(dict(id=rid(n, i, k), key=PRE+ren(n, k), section=d["scene"], pos=w((x, y, z)), turn=round(-r, 5), scale=1, what=what))
        for q in d["doors"]:
            i = f"show-root-canopy/{q['room']}"
            f = -(q["angle"]-math.pi/2)          # the way one looks who comes out, clockwise from north
            doors.append(dict(id=i, slot=q["room"], building=d["scene"], kind=q["kind"], key=PRE+"Leaf" if q["leaf"] else None, pos=w(q["at"]), turn=round(f, 4), middle=w(q["at"]), arrival=w(q["arrival"]), facing=round(f, 4), leaf=q["leaf"], clear=[q["w"], q["h"]], what=q["what"], partner=f"{i}/door"))
        fires += [dict(q, at=w(q["at"]), **({"light_at": w(q["light_at"])} if "light_at" in q else {})) for q in d["fires"]]
        lights += [dict(q, at=w(q["at"]), radius=q["radius"]*U, id=f"{d['scene']}-{q['id']}") for q in d["lights"]]
        held += [dict(q, at=w(q["at"]), turn=-q["turn"]) for q in d["held"]]
        hist += [dict(id=f"{d['scene']}/hist", role="hist", pos=w(q["at"]), at=w(q["at"]), turn=0, radius=round(q["r"]*U), height=round(q["high"]*U), what=q["what"]) for q in d["hist"]]
        spaces += d["spaces"]
        for r in d["rooms"]:
            for k, q in r["P"].items():
                P[k] = unraw(q)
                if k not in place.SHARED:
                    big.add(k)
        plants += green(n, d, w)
    lit = []          # outdoors no lit lamp stands nearer another than 8.4 m: where two would, the fire keeps its light and the lamp only glows
    for q in sorted(fires, key=lambda q: q["kind"] != "cook"):
        if q["light"] and any(math.dist(q["at"], r["at"]) < 8.5*U for r in lit):
            q["light"], q["why"] = False, "a fire or a lamp nearer than 8.4 metres lights this spot"
            q.pop("light_at", None)
        elif q["light"]:
            lit.append(q)
    D.mkdir(exist_ok=True)
    J = lambda f, v: (D/f).write_text(json.dumps(v, indent=1)+"\n")
    (D/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in refs))
    J("interactions.json", doors), J("fires.json", fires), J("lights.json", lights), J("held.json", held), J("reservations.json", hist), J("plants.json", plants), J("spaces.json", dict(spaces=spaces)), J("counts.json", dict(anchor=[0, 0], placements=len(refs), doors=len(doors), rooms=sum(len(d["rooms"]) for d in W.values())))
    xs, ys = np.arange(-60, 280.1, 1.), np.arange(-262, 272.1, 1.)          # one ground for all of it: the scenes' own, and open water between
    G = np.full((len(ys), len(xs)), -1.5)
    X, Y = np.meshgrid(xs, ys)
    import importlib
    for n, d in W.items():
        f, c = importlib.import_module(n).ground, d["c"]
        r = np.hypot(X-c[0], Y-c[1])
        k = np.clip((52-r)/12, 0, 1)
        G = np.where(k > 0, G*(1-k)+f(X-c[0], Y-c[1])*k, G)
    np.savez_compressed(D/"land.npz", x=xs*U, y=ys*U, z=G*U, height=G*U)
    J("water.json", [dict(id="marsh", kind="marsh", level=0., what="black, still water", outline=[[-6000, -20000], [22000, -20000], [22000, 20000], [-6000, 20000]])])
    print(len(refs), "placed,", len(doors), "doors,", sum(P[k].count for k in P), "triangles in", len(P), "models")
    if "--records" in a:
        return
    at = D/"Data"/"meshes"/"Argonia"/"RootCanopy"          # only what was made again is written again; what no scene uses any more goes
    at.mkdir(parents=True, exist_ok=True)
    for f in at.glob("*.nif"):
        if f.stem[len(PRE):] not in P:
            f.unlink()
    fresh = {k for k in P if not (at/f"{PRE}{k}.nif").exists()} | {ren(q, k) for q in NEW for k in W[q]["P"]} | {k for q in NEW for r in W[q]["rooms"] for k in r["P"]}
    if os.environ.get("LOOSE"):          # for a look: what is over its cost is said and drawn all the same
        from lite import cost
        for k, m in P.items():
            if m.count > 40000:
                print(f"OVER its cost: {k} {m.count:,} triangles")
        for k in ("building", "model"):
            cost.LIMITS[k] = dict(cost.LIMITS[k], triangles=90000)
    n = nif.write([dict(path=at/f"{PRE}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, big=k in big) for k, m in P.items() if k in fresh], TEX, rk.LOOKS)
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B[PRE+k] = dict(model=rf"Argonia\RootCanopy\{PRE}{k}.nif", sig="DOOR" if k == "Leaf" else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    J("bases.json", B)
    used = {r["key"] for r in refs}
    L = {k: far_cut(m) for k, m in P.items() if PRE+k in used and max(m.bounds()[1]-m.bounds()[0]) > 7.3}
    far = D/"Data"/"LOD"/"meshes"/"Argonia"/"RootCanopy"
    far.mkdir(parents=True, exist_ok=True)
    for f in far.glob("*.nif"):
        if f.stem[len(PRE):-6] not in L:
            f.unlink()
    nif.write([dict(path=far/f"{PRE}{k}_lod_0.nif", name=f"{PRE}{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items() if k in fresh or not (far/f"{PRE}{k}_lod_0.nif").exists()], TEX, rk.LOOKS)
    (D/"lod").mkdir(exist_ok=True)
    J("lod/lod.json", [dict(model=B[PRE+k]["model"], lod=rf"Argonia\RootCanopy\{PRE}{k}_lod_0.nif", triangles=m.count) for k, m in L.items()])
    print(len(n), "models written;", len(L), "far cuts,", sum(m.count for m in L.values()), "of", sum(P[k].count for k in L))
    sheets()


def sheets():
    """Every sheet painted since it was last packed, packed."""
    from lite import dds
    rk.paint()
    t = D/"Data"/"textures"/"Argonia"/"RootAndSap"
    old = [k for k in rk.LOOKS if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (rk.MAPS/f"{k}_d.png").stat().st_mtime]
    if old:
        print("packed", *dds.pack(rk.MAPS, t, old, {k: rk.SIZES.get(k, 1024) for k in old}, 1))


def green(name, d, w):
    """The game's own ferns and shrubs, asked for by rows: at the feet of trunks and roots and along the water, clear of every way and thing."""
    import importlib
    f = importlib.import_module(name).ground
    g = rk.rng(sum(map(ord, name)))
    keep = []
    for k, x, y, z, r, _ in d["refs"]:
        q = d["P"].get(k)
        if q is None:
            continue
        c, s = math.cos(r), math.sin(r)
        for h in q[2]:
            v = np.asarray(h) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T+(x, y, z)
            if v[:, 2].min() < 2.6:
                m = v[:, :2].mean(0)
                keep.append((*m, float(np.linalg.norm(v[:, :2]-m, axis=1).max())*.8))
        for b in q[1]:
            m = np.array([x+c*b[0]-s*b[1], y+s*b[0]+c*b[1]])
            keep.append((*m, .5*math.hypot(b[3], b[4])))
    for q in d["doors"]:
        keep.append((*q["at"][:2], 2.6)), keep.append((*q["arrival"][:2], 1.6))
    for s in d["spaces"]:
        O = (np.array(s["outline"])/U)-d["c"][:2]
        lo, hi = O.min(0), O.max(0)
        for u in np.arange(lo[0]+.6, hi[0], 1.2):
            for v in np.arange(lo[1]+.6, hi[1], 1.2):
                keep.append((u, v, .75))
    keep.append((*d["start"][:2], 2.5))
    keep += [(*q["at"][:2], 5.5) for q in d["hist"]]
    keep += dict([("egg-bank", [(6.2, -5.6, 2.8), (6.6, -3.2, 2.2)])]).get(d["scene"], [])          # the way up from the bridge to the Wardens' yard: nothing tall stands in it
    keep += dict([("three-caps", [(-1.9, -8.3, 2.), (-1., -10., 2.2), (.6, -10.6, 2.4), (2., -11.2, 2.4), (3.6, -11.8, 2.6), (0., -9., 2.), (2., -9.8, 2.), (4.8, -9.4, 2.4), (7.2, -8.8, 2.6), (9.8, -7.6, 2.6), (12., -6.4, 2.2), (4.0, -11.6, 2.4), (6.5, -11., 2.4), (8.8, -10.2, 2.4), (11., -8.8, 2.2), (-9.8, -10.4, 2.6)]), ("tapped-root", [(0, 1.5, 2.6), (0, 3.6, 2.6), (0, 5.6, 2.6), (0, 7.8, 2.6), (0, -1.5, 2.2)])]).get(d["scene"], [])          # what was built here is not hidden behind a fern
    K = np.array(keep)
    out = []
    kinds = dict(fern=(.46, .78, 1.0), leafy=(.66, 1.1, .9), shrub=(.9, 1.6, 1.4), palm=(1.4, 2.5, 1.8))
    for i in range(7000):
        if len(out) >= 190:
            break
        x, y = g.uniform(-27, 27, 2)
        z = float(f(np.array(x), np.array(y)))
        if z < .16:
            continue
        kind = ("fern", "fern", "leafy", "fern", "shrub", "leafy", "palm")[int(g.integers(7))]
        lo, hi, wide = kinds[kind]
        gap = np.hypot(K[:, 0]-x, K[:, 1]-y)-K[:, 2]
        if gap.min() < wide*.45 or (gap.min() > 2.2 and g.random() < .55) or any(math.hypot(x-q[0], y-q[1]) < (wide+q[2])*.42 for q in [(p["_"][0], p["_"][1], p["_"][2]) for p in out]):
            continue
        s = max(abs(float(f(np.array(x+e), np.array(y+h)))-z) for e, h in ((.4, 0), (-.4, 0), (0, .4), (0, -.4)))
        if s > .35:
            continue
        out.append(dict(id=f"{d['scene']}-green-{len(out)}", kind=kind, at=w((x, y, z-.02)), tall=round(float(g.uniform(lo, hi)), 2), wide=wide, turn=round(float(g.uniform(0, 6.28)), 3), _=(x, y, wide)))
    for q in out:
        q.pop("_")
    return out


if __name__ == "__main__":
    main(sys.argv[1:])
