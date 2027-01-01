"""python cities/show-woven-floating/build.py [SCENE ...]     Every model, sheet and record of the show as the hand-over wants them. NIFLY names nifly's folder.

A scene that did not change is read from memory; its models are written again only when their own arrays changed."""
import hashlib
import json
import math
import sys

import numpy as np

import place
from place import D, MAPS, PRE, SCENES, U, r3, spin, world
from stock import CARVED, HERE, LOOKS, PAINT, SIZE, mesh  # noqa: F401
from lite import dds, nif

FOLDER = r"Argonia\WovenFloating"
TOPS = ("DartStall", "BookStall", "TradeStall", "CookTable")          # the models goods are laid on out of doors: said here, because the export would else read a basket hall for a basket
M = D/"Data"/"meshes"/"Argonia"/"WovenFloating"


def put(n, x): (D/n).write_text(json.dumps(x, indent=1)+"\n")


def far(m, size):
    """A cut for what is seen from a great way off: its broad faces, thinned, small ones left out."""
    parts = m.merged()
    A = {k: np.linalg.norm(np.cross(v[0][:, 1]-v[0][:, 0], v[0][:, 2]-v[0][:, 0]), axis=1) for k, v in parts.items()}
    n = sum(len(a) for a in A.values())
    cut = np.sort(np.concatenate(list(A.values())))[::-1][min(n-1, max(60, n//8))]
    return {k: [q[A[k] > cut] for q in v] for k, v in parts.items() if (A[k] > cut).any()}


def alike(a, b):
    f = lambda m: (m.count, sorted(m.parts), [round(float(sum(q[0].sum() for q in r)), 1) for _, r in sorted(m.parts.items())])
    return f(a) == f(b)


def own_names(S):
    """One name is one model in the whole show: where a scene makes another of the same name, its own takes the scene's letters."""
    seen = {}
    for sc in S.values():
        tail = "".join(q[0].upper() for q in sc.id.split("-"))
        new = {k: k+tail for k, m in sc.models.items() if k in seen and not alike(m, seen[k])}
        n = lambda k: new.get(k, k)
        sc.models = {n(k): m for k, m in sc.models.items()}
        sc.what, sc.sig, sc.big = {n(k): v for k, v in sc.what.items()}, {n(k): v for k, v in sc.sig.items()}, {n(k) for k in sc.big}
        sc.refs = [(n(k), p, y) for k, p, y in sc.refs]
        for q in sc.doors:
            q["key"] = n(q["key"])
        for q in sc.fires:
            if str(q.get("fixture", "")).startswith(PRE):
                q["fixture"] = PRE+n(q["fixture"][len(PRE):])
        for r in sc.rooms:
            for q in r.doors:
                q["leaf"] = n(q["leaf"])
        for k, m in sc.models.items():
            seen.setdefault(k, m)


def main(want):
    S = {k: place.made(k) for k in SCENES if (HERE/f"{SCENES[k]}.py").exists()}
    own_names(S)
    models, home, big, sig, rooms, kinds = {}, {}, set(), {}, set(), {}
    for sc in S.values():
        for k, m in sc.models.items():
            if k in models:                                 # one name is one model: a second scene's own gets its scene's number
                continue
            models[k], home[k], sig[k] = m, sc.id, sc.sig.get(k, "STAT")
        big |= sc.big
        for r in sc.rooms:
            models[r.id], home[r.id], sig[r.id] = r.mesh, sc.id, "STAT"
            rooms.add(r.id)
            kinds[r.id] = "hall" if r.kind in ("hall", "inn") or r.id == "BasketRoom" else "room"          # a hall as tall as a mill, where a family also sleeps
            f = place.record(sc, r)
            said = place.checked(f).strip().splitlines()
            print("\n".join(q for q in said if "(no fault)" not in q and "0 faults" not in q) or "", end="")
        for y in getattr(sc, "yards", ()):
            said = place.checked(place.record_yard(sc, y)).strip().splitlines()
            print("\n".join(q for q in said if "(no fault)" not in q and "0 faults" not in q) or "", end="")
    keys = MAPS/"written.json"
    old = json.loads(keys.read_text()) if keys.exists() else {}
    new, rows, lod = {}, [], []
    look = hashlib.md5(json.dumps(LOOKS, sort_keys=True, default=str).encode()).hexdigest()
    for k, m in models.items():
        h = hashlib.md5(look.encode())
        for mat, rs in sorted(m.parts.items()):
            h.update(mat.encode())
            for q in rs:
                for a in q:
                    h.update(np.asarray(a, "f4").tobytes())
        h.update(json.dumps([[*map(float, b)] for b in m.boxes]).encode())
        h.update(b"".join(np.asarray(q, "f4").tobytes() for q in m.hulls))
        new[k] = h.hexdigest()
        lo, hi = m.bounds()
        size = float(np.linalg.norm(hi-lo))
        if new[k] != old.get(k) or not (M/f"{PRE}{k}.nif").exists():
            rows.append(dict(path=M/f"{PRE}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, goods=k.startswith(TOPS), big=k in big, **({"kind": kinds[k]} if k in rooms else {})))
            if size > 7.3 and k not in rooms:
                rows.append(dict(path=D/"Data"/"LOD"/"meshes"/"Argonia"/"WovenFloating"/f"{PRE}{k}_lod_0.nif", name=f"{PRE}{k}_lod_0", far=True, parts=far(m, size)))
        if size > 7.3 and k not in rooms:
            lod.append(dict(model=rf"{FOLDER}\{PRE}{k}.nif", lod=rf"{FOLDER}\{PRE}{k}_lod_0.nif", triangles=sum(len(v[0]) for v in far(m, size).values())))
    t = D/"Data"/"textures"/"Argonia"/"WovenFloating"
    worn = {q for m in models.values() for q in m.parts}
    stale = [k for k in (*PAINT, *CARVED) if k in worn and (not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (MAPS/f"{k}_d.png").stat().st_mtime)]
    if stale:
        dds.pack(MAPS, t, stale, {k: SIZE.get(k, 1024) for k in stale}, 1)
    if rows:
        nif.write(rows, FOLDER, LOOKS)
        keys.write_text(json.dumps(new))
    B = {}
    for k, m in models.items():
        lo, hi = m.bounds()
        B[PRE+k] = dict(model=rf"{FOLDER}\{PRE}{k}.nif", sig=sig[k], obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
    put("bases.json", B)
    (D/"lod").mkdir(exist_ok=True)
    put("lod/lod.json", lod)
    R = [r for sc in S.values() for r in place.rows(sc)]
    (D/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in R))
    put("interactions.json", [r for sc in S.values() for r in place.door_rows(sc)])
    F = []
    for sc in S.values():
        for f in sc.fires:
            f = dict(f, id=f"{sc.id}/{f['id']}", at=world(sc, f["at"]))
            F.append(f)
    put("fires.json", F)
    put("lights.json", [])
    put("occlusion.json", [])
    put("reservations.json", [dict(q, at=world(sc, q["at"]), id=f"{sc.id}/{q['id']}") for sc in S.values() for q in getattr(sc, "reserved", ())])
    put("plants.json", [dict(p, id=f"{sc.id}/{p['id']}", at=world(sc, p["at"])) for sc in S.values() for p in sc.plants])
    put("water.json", [dict(id=f"{sc.id}/lake", what="the world's own water at height 0, still", at=world(sc, (0, 0, 0)), level=0., colour=[.050, .098, .066], outline=[world(sc, (x, y, 0))[:2] for x, y in ((-75, -75), (75, -75), (75, 75), (-75, 75))]) for sc in S.values()]
        + [dict(id=f"{r.id}/{q['id']}", room=f"rooms/{r.id}", what=q["what"], at=[round(v*U, 1) for v in q["at"]], level=round(q["at"][2]*U, 1), colour=q.get("colour", [.10, .34, .24]), outline=[[round((q["at"][0]+q["radius"]*math.cos(a))*U, 1), round((q["at"][1]+q["radius"]*math.sin(a))*U, 1)] for a in np.arange(12)*math.tau/12]) for sc in S.values() for r in sc.rooms for q in r.waters])
    put("spaces.json", dict(spaces=[dict(id=y.id, name=y.name, use=y.use, **{"for": y.about}, holder=y.whose, ground=round(float(y.at[2])*U, 1), outline=[world(sc, (y.at[0]+i*y.half[0], y.at[1]+j*y.half[1], 0))[:2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        ways_in=[dict(at=world(sc, (*y.way[:2], y.at[2])), **{"from": "the way in"}, main=True)], ways=[dict(line=[world(sc, (*y.way[:2], y.at[2])), world(sc, y.at)], wide=1.2, **{"for": "people"})], pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[]) for sc in S.values() for y in getattr(sc, "yards", ())]))
    X = np.arange(-75, 75.1, 1.)
    xs, ys = np.arange(-80, 480.1, 1.5), np.arange(-80, 280.1, 1.5)
    gx, gy = np.meshgrid(xs, ys)
    Z, W = np.full(gx.shape, -5.), np.zeros(gx.shape)
    for sc in S.values():                                   # each scene's own ground, eased into a level bed between them
        dx, dy = gx-sc.o[0], gy-sc.o[1]
        r = np.maximum(abs(dx), abs(dy))
        k = np.clip((88-r)/16, 0, 1)
        near = r < 90
        z = np.full(gx.shape, -5.)
        z[near] = sc.ground(dx[near], dy[near])
        Z = Z*(1-k)+z*k
        W = np.maximum(W, k)
    np.savez_compressed(D/"land.npz", x=xs*U, y=ys*U, z=(Z*U).astype("f4"))
    put("counts.json", dict(anchor=[0., 0.], placements=len(R), models=len(models), sheets=len(worn), rooms=len(rooms), doors=sum(len(sc.doors) for sc in S.values()), triangles={sc.id: sum(sc.models[k].count for k, _, _ in sc.refs) for sc in S.values()},
                             draws={sc.id: sum(len(sc.models[k].parts) for k, _, _ in sc.refs) for sc in S.values()}, solids=sum(len(m.boxes)+len(m.hulls) for m in models.values())))
    del X
    print(len(models), "models,", len(rows), "written,", len(R), "placed,", len(stale), "sheets packed")


if __name__ == "__main__":
    main(sys.argv[1:])
