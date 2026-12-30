"""Every model of the show as a game file, with its far cut, bases, sheets, doors, lights, water, plants and ground. python cities/show-lilmothiit/build.py export [--no-sheets]"""
import json
import math
import shutil

import numpy as np
from PIL import Image

import build
import den_stock as D
import land
import rec
from land import U
from lite import dds, nif

FOLDER = "LilmothiitDen"
KIND = {}


def put(f, x):
    (rec.DRAFT/f).write_text(json.dumps(x, indent=1)+"\n")


def far(m):
    """A cut for the far land: a seventh of the triangles, by joining corners on a grid that grows with the piece."""
    import fast_simplification as fs
    out = {}
    for k, (P, UV, C, N) in m.merged().items():
        if len(P) < 60 or k in (D.PAPER,):
            continue
        V, t = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True)
        t = t.reshape(-1, 3)
        ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
        t = t[ok]
        if len(t) < 40:
            continue
        v, f = fs.simplify(V.astype("f4"), t.astype("i4"), target_reduction=.88)
        if not len(f):
            continue
        q = v[f].astype(float)
        from scipy.spatial import cKDTree
        i = cKDTree(P.reshape(-1, 3)).query(q.reshape(-1, 3))[1]
        n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        uv = UV.reshape(-1, 2)[i].reshape(-1, 3, 2)
        out[k] = (q, uv, np.ones(q.shape), np.repeat(n[:, None], 3, 1))
    return out


def near(parts):
    """The game keeps a texture's place in half precision: far from nought a picture turns to stripes. Each face is moved a whole number of repeats back to nought."""
    out = {}
    for k, (P, UV, C, N) in parts.items():
        UV = np.array(UV, float)
        if np.abs(UV).max(initial=0) > 6:
            c = UV.reshape(-1, 3, 2).mean(1)
            step = 4.                                       # by fours, so that most neighbours move together and share their corners
            UV -= (np.round(c/step)*step)[:, None]
        out[k] = (P, UV, C, N)
    return out


def main(argv=()):
    s, R = build.records([a for a in argv if not a.startswith("-")])
    P = dict(s.pieces)
    big = dict(s.big)
    for r in R.values():
        for k, m in r.pieces.items():
            P.setdefault(k, m)
        big.update(r.big)
    from lite import shade                                  # corner shade into the vertices: each room by itself, then what stands outside
    (rec.DRAFT/"shade").mkdir(exist_ok=True)
    dark = (D.PANE, D.SHINE)
    for r in R.values():
        shade.place(r.pieces, [(k, np.array([x, y, z]), a, 1., k) for k, x, y, a, z in r.placed if k in r.pieces], low=.30, skip=dark, reach=1.7, store=rec.DRAFT/"shade"/f"{r.name}.pkl")
    shade.place(s.pieces, [(k, np.array([x, y, z]), a, 1., k) for k, x, y, a, z in s.placed if k in s.pieces], low=.42, skip=dark, reach=2.0, store=rec.DRAFT/"shade"/"outside.pkl")
    import backs
    P.update(backs.cured(s, list(R.values()), build.have([a for a in argv if not a.startswith("-")])))
    for f in ("Data/meshes", "Data/LOD"):                   # our own last export, ignored by git
        if (rec.DRAFT/f).exists():
            shutil.rmtree(rec.DRAFT/f)
    (rec.DRAFT/"cost.json").unlink(missing_ok=True)
    mesh = rec.DRAFT/"Data"/"meshes"/"Argonia"/FOLDER
    rows = []
    for k, m in P.items():
        b = big.get(k)
        n = m.count
        kind = dict(kind="hall") if b == "hall" else dict(kind="room") if b == "room" else dict(kind="building") if b or n > 6000 else {}
        rows.append(dict(path=mesh/f"{rec.PRE}{k}.nif", parts=near(m.merged()), boxes=m.boxes, hulls=m.hulls, goods=False, **kind))
    n = nif.write(rows, "Argonia", D.LOOKS)
    L = {k: q for k, m in s.pieces.items() if np.ptp(np.array(m.bounds()), 0)[:3].max() > 7 and (q := far(m))}
    nif.write([dict(path=rec.DRAFT/"Data"/"LOD"/"meshes"/"Argonia"/FOLDER/f"{rec.PRE}{k}_lod_0.nif", name=f"{rec.PRE}{k}_lod_0", far=True, parts=q) for k, q in L.items()], "Argonia", D.LOOKS)
    (rec.DRAFT/"lod").mkdir(exist_ok=True)
    (rec.DRAFT/"lod"/"lod.json").write_text(json.dumps([dict(model=rf"Argonia\{FOLDER}\{rec.PRE}{k}.nif", lod=rf"Argonia\{FOLDER}\{rec.PRE}{k}_lod_0.nif", triangles=sum(len(v[0]) for v in q.values())) for k, q in L.items()], indent=1)+"\n")
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B[rec.PRE+k] = dict(model=rf"Argonia\{FOLDER}\{rec.PRE}{k}.nif", sig="DOOR" if "Door" in k and k not in ("StoneDoor", "StoneDoorIn", "ShoredDoor") else "STAT", obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
    put("bases.json", B)
    (rec.DRAFT/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in s.refs()))
    I = list(s.slots)
    for r in R.values():
        for w in r.ways:
            p, a = w["position"], w["arrival"]
            I.append(dict(id=w["slot"], slot=w["slot"], building=r.name, kind="entry", key=w["base"], room=f"rooms/{r.name}", pos=[round(v*U, 1) for v in p[:3]], turn=round(-p[3], 4), middle=[round(v*U, 1) for v in (*p[:2], p[2]+w["clear"][1]/2)], arrival=[round(v*U, 1) for v in a[:3]], facing=round(-a[3], 4), what=w["says"], partner=w["partner"]))
    ids = {q["slot"]: q for q in I}
    for q in I:
        assert ids[q["partner"]]["partner"] == q["slot"], q
    put("interactions.json", I)
    put("spaces.json", dict(spaces=s.spaces))
    put("fires.json", s.fires)
    put("water.json", s.water)
    put("plants.json", s.plants)
    put("lights.json", [])
    put("occlusion.json", [])
    put("reservations.json", [])
    put("counts.json", dict(anchor=[0, 0], placed=len(s.placed), models=len(P), triangles=int(sum(m.count for m in P.values())), doors=len(I), rooms=len(R), spaces=len(s.spaces)))
    X, Y = np.meshgrid(land.XS, land.YS)
    np.savez_compressed(rec.DRAFT/"land.npz", x=U*land.XS.astype(float), y=U*land.YS.astype(float), z=(U*land.ground(X, Y)).astype("f4"))
    print(len(P), "models,", sum(m.count for m in P.values()), "triangles;", len(L), "far;", len(s.placed), "placed outside")
    if "--no-sheets" in argv:
        return
    sheets()


def sheets():
    """The sheets that are newer than their game files, packed. Always in the show's own draft."""
    import stage
    t = rec.HERE/"draft"/"Data"/"textures"/"Argonia"/FOLDER
    names = {k: D.LOOKS[k]["sheet"].split("\\")[-1] for k in D.SHEETS}
    for k, q in names.items():                              # the turf's material is called `cover` by the shared code
        if q != k:
            for e in ("", "_d", "_n"):
                if (stage.MAPS/f"{k}{e}.png").exists():
                    shutil.copy2(stage.MAPS/f"{k}{e}.png", stage.MAPS/f"{q}{e}.png")
    want = [q for q in names.values() if not (t/f"{q}.dds").exists() or not (t/f"{q}_n.dds").exists() or (t/f"{q}.dds").stat().st_mtime < (stage.MAPS/f"{q}_d.png").stat().st_mtime]
    if want:
        print(dds.pack(stage.MAPS, t, want, {k: Image.open(stage.MAPS/f"{k}_d.png").width for k in want}, 3))
