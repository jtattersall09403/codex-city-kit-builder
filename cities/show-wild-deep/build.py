"""python cities/show-wild-deep/build.py [--quick] [--only A,B]     Every model as a game file with its far cut, the sheets, and all the lists the explorer and the intake read. NIFLY names nifly's folder.

write.py runs first (rooms and their furniture). --quick writes the lists alone. --only builds these spaces and leaves what the last build made of the others."""
import json
import math
import os
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["SOLID"] = "1"
import numpy as np  # noqa: E402

import scenes  # noqa: E402
import write  # noqa: E402
from base import CENTRES, HERE, ROOT, U  # noqa: E402
from stock import CUT, LOOKS, OWN, TWO_K, mesh  # noqa: E402

DRAFT, FOLDER = HERE/"draft", "Argonia\\WildDeep"
MAPS = ROOT/"work"/"wild-deep"/"maps"


def far(m, share=8):
    """A far cut: each material thinned by itself, its picture and colour taken from the nearest corner that looks the same way."""
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    out = mesh.Mesh()
    for k, (P, UV, C, N) in m.merged().items():
        if k in CUT and k not in ("WilCover",) or len(P) < 12:
            continue
        V, T = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)
        T = T.reshape(-1, 3)
        V2, T2 = fs.simplify(V.astype("f4"), T.astype("i4"), target_count=max(4, len(P)//share), agg=7)
        if not len(T2):
            continue
        Q = V2[T2].astype(float)
        n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])
        ok = np.linalg.norm(n, axis=1) > 1e-6
        Q, n = Q[ok], n[ok]/np.linalg.norm(n[ok], axis=1, keepdims=True)
        f = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
        f = f/np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
        tree = cKDTree(np.column_stack((P.mean(1), f*1.5)))
        i = tree.query(np.column_stack((Q.mean(1), n*1.5)))[1]
        # the nearest face's own picture carried on over the larger one
        a, e1, e2 = P[i, 0], P[i, 1]-P[i, 0], P[i, 2]-P[i, 0]
        g = np.stack([np.stack([(e1*e1).sum(1), (e1*e2).sum(1)], -1), np.stack([(e1*e2).sum(1), (e2*e2).sum(1)], -1)], -1)+np.eye(2)*1e-9
        d = Q-a[:, None]
        b = np.stack([(d*e1[:, None]).sum(-1), (d*e2[:, None]).sum(-1)], -1)
        w = np.linalg.solve(g[:, None], b[..., None])[..., 0]
        uv = UV[i, 0][:, None]+w[..., :1]*(UV[i, 1]-UV[i, 0])[:, None]+w[..., 1:]*(UV[i, 2]-UV[i, 0])[:, None]
        out.tris(k, Q, uv, np.repeat(C[i].mean(1)[:, None], 3, 1), np.repeat(n[:, None], 3, 1))
    return out


def kept(name):
    scenes.space(name)                                                 # made and kept, so that whoever asks next only reads it


def one(name):
    """The models of a space and its rows."""
    from lite import cost, nif
    s, noted = scenes.whole(name), {}

    def note(models, counts, looks):                                   # each space keeps its own costs: they are written once, when all are made
        with tempfile.TemporaryDirectory() as d:
            q = Path(d)/"Data"
            was([{**m, "path": q/Path(m["path"]).name} for m in models if not m.get("far")], counts, looks)
            f = Path(d)/"cost.json"
            noted.update(json.loads(f.read_text()) if f.exists() else {})
    was, cost.note = cost.note, note
    data = DRAFT/"Data"
    P = {f"ARGWil{k}": v for k, v in s.P.items()}
    row = lambda k, v: dict(path=data/"meshes"/"Argonia"/"WildDeep"/f"{k}.nif", parts=v["mesh"].merged(), boxes=v["mesh"].boxes, hulls=v["mesh"].hulls, goods=False, **({"kind": v["kind"]} if v["kind"] else {}), **({"big": True} if v["big"] else {}))
    counts = nif.write([row(k, v) for k, v in P.items()], "Argonia", LOOKS, jobs=1)
    B, L = {}, []
    for k, v in P.items():
        lo, hi = v["mesh"].bounds()
        B[k] = dict(model=rf"{FOLDER}\{k}.nif", sig="DOOR" if v["door"] else "STAT", obnd=[*(math.floor(q*U) for q in lo), *(math.ceil(q*U) for q in hi)])
        if not s.inside and max(hi-lo) > 512/U and not v["door"]:
            m = far(v["mesh"])
            if m.count:
                L.append(dict(path=data/"LOD"/"meshes"/"Argonia"/"WildDeep"/f"{k}_lod_0.nif", name=f"{k}_lod_0", far=True, parts=m.merged(), n=m.count))
    if L:
        nif.write([{a: b for a, b in q.items() if a != "n"} for q in L], "Argonia", LOOKS, jobs=1)
    cost.note = was
    return name, B, [dict(model=rf"{FOLDER}\{q['name'][:-6]}.nif", lod=rf"{FOLDER}\{q['name']}.nif", triangles=q["n"]) for q in L], sum(c["triangles"] for c in counts.values()), len(counts), noted


def land():
    """One ground under the four scenes: each has its own land about it, and they run into one another half way."""
    step = 2.
    x, y = np.arange(-120, 442, step), np.arange(-160, 442, step)
    X, Y = np.meshgrid(x, y)
    Z, W = np.zeros(X.shape), np.zeros(X.shape)
    for n in scenes.SPACES:
        s = scenes.space(n)
        if s.inside:
            continue
        cx, cy = s.centre
        d = np.hypot(X-cx, Y-cy)
        w = np.clip(1-(d-70)/150, 1e-6, 1)**4
        Z += w*np.clip(s.ground[4](X-cx, Y-cy), -40, 60)
        W += w
    z = Z/W
    np.savez_compressed(DRAFT/"LAND.npz", x=x*U, y=y*U, z=z*U)


def lists():
    refs, doors, fires, lights, plants, water, spaces = [], [], [], [], [], [], []
    held = []
    for n in scenes.SPACES:
        s = scenes.whole(n)
        P = lambda p: write.world(s, p)
        if s.inside:
            for d in s.doors:
                doors.append(dict(id=d["slot"], slot=d["slot"], building=s.title, kind=d["kind"], key=d["base"], room=f"rooms/{n}", pos=d["position"][:3], turn=d["position"][3], arrival=d["arrival"], what=d["says"], partner=d["partner"]))
            continue
        for i, (k, at, yaw, scale, what) in enumerate(s.refs):
            refs.append(dict(id=f"show-wild-deep/{n}/{i}", key="ARGWil"+k, section=n, pos=P(at), turn=round(-yaw, 5), scale=scale, what=what))
        for d in s.doors:
            doors.append(dict(id=d["slot"], slot=d["slot"], building=s.title, kind=d["kind"], key=d["base"], pos=P(d["position"]), turn=round(-d["position"][3], 5), arrival=P(d["arrival"]), facing=round(-d["arrival"][3], 5), what=d["says"], partner=d["partner"]))
        for f in s.fires:
            fires.append({**f, "id": f"{n}/{f['id']}", "at": P(f["at"]), **({"width": f["width"]} if f.get("width") else {}), **({"light_at": P(f["light_at"])} if f.get("light_at") else {}), **({"shadow": False} if f["kind"] != "smoke" else {})})
        for f in s.lights:
            lights.append({**f, "id": f"{n}/{f['id']}", "at": P(f["at"]), "radius": round(f["radius"]*U, 1), "shadow": False})
        plants += [{**p, "at": P(p["at"])} for p in s.plants]
        for w in s.water:
            water.append(dict(id=f"{n}/{w['id']}", what=w["what"], level=w["level"]*U, **({"colour": w["colour"]} if w.get("colour") else {}), outline=[P((*q, 0))[:2] for q in w["outline"]], kind="pool"))
        for f in s.falls:
            water.append(dict(id=f"{n}/{f['id']}", what=f["what"], fall=True, top=P(f["top"]), foot=P(f["foot"]), wide=f["wide"], turn=-f.get("turn", 0.)))
        held += [{**h, "space": n, "at": P(h["at"]), "turn": -h["turn"]} for h in s.heldrows]
        lo, hi = np.array(s.extra.get("reach", (-26, -20))), np.array(s.extra.get("reach2", (26, 14)))
        spaces.append(dict(id=n, name=s.title, use=s.kind, **{"for": s.about}, holder=s.people, outline=[P((x, y, 0))[:2] for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))], ground=0, ways_in=[], ways=[], pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=P(e), target=P(a)) for e, a, _ in s.views.values()]))
    dump = lambda f, v: (DRAFT/f).write_text(json.dumps(v, indent=1, ensure_ascii=False)+"\n")
    (DRAFT/"refs.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in refs))
    for f, v in dict(interactions=doors, fires=fires, lights=lights, plants=plants, water=water, held=held, spaces=dict(spaces=spaces), reservations=[], counts=dict(anchor=[0, 0], placements=len(refs), rooms=sum(scenes.space(n).inside for n in scenes.SPACES), doors=len(doors))).items():
        dump(f+".json", v)
    return len(refs), len(doors)


def main(argv):
    DRAFT.mkdir(exist_ok=True)
    only = argv[argv.index("--only")+1].split(",") if "--only" in argv else []
    if write.main(only) and "--anyway" not in argv:
        print("the furniture check has faults (above)")
    from lite import cost
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:                       # the largest of them first
        list(ex.map(kept, only or scenes.SPACES))
    cost.before_export([dict(name=k, parts=v["mesh"].merged(), **({"kind": v["kind"]} if v["kind"] else {})) for n in only or scenes.SPACES for k, v in scenes.space(n).P.items()], LOOKS)          # said for all at once, before anything is written
    print("lists", lists(), flush=True)
    land()
    if "--quick" in argv:
        return
    B, L, T, N, last = {}, [], 0, 0, ROOT/"work"/"wild-deep"/"last-build.json"
    if only and last.exists():
        W = json.loads(last.read_text())                              # what each space made the last time
        for n in only:
            for k in W.get(n, {}).get("bases", ()):
                for p in (f"Data/meshes/Argonia/WildDeep/{k}.nif", f"Data/LOD/meshes/Argonia/WildDeep/{k}_lod_0.nif"):
                    if not any(k in W[o]["bases"] for o in W if o not in only):
                        (DRAFT/p).unlink(missing_ok=True)
            W.pop(n, None)
        for q in W.values():
            B |= q["bases"]
            L += q["lods"]
    else:
        W = {}
        shutil.rmtree(DRAFT/"Data"/"meshes", ignore_errors=True)
        shutil.rmtree(DRAFT/"Data"/"LOD", ignore_errors=True)
        (DRAFT/"cost.json").unlink(missing_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:
        done = list(ex.map(one, only or scenes.SPACES))
    old = json.loads((DRAFT/"cost.json").read_text()) if (DRAFT/"cost.json").exists() else {}
    for *_, q in done:
        old |= q
    (DRAFT/"cost.json").write_text(json.dumps({k: old[k] for k in sorted(old)}, indent=0)+"\n")
    for name, b, l, t, c, _ in done:
        B |= b
        L += l
        W[name] = dict(bases=b, lods=l)
        last.write_text(json.dumps(W))
        T, N = T+t, N+c
        print(name, c, "models", t, "triangles", flush=True)
    (DRAFT/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    (DRAFT/"lod").mkdir(exist_ok=True)
    (DRAFT/"lod"/"lod.json").write_text(json.dumps(L, indent=1)+"\n")
    print(N, "models", T, "triangles;", len(L), "far cuts")
    from lite import dds
    t = DRAFT/"Data"/"textures"/"Argonia"/"Wild"
    t.mkdir(parents=True, exist_ok=True)
    want = [k for k in OWN if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (MAPS/f"{k}.png").stat().st_mtime]
    if want:
        got = dds.pack(MAPS, t, want, {k: 2048 if k in TWO_K else 1024 for k in want}, 4)
        print(len(got), "sheets")


if __name__ == "__main__":
    main(sys.argv[1:])
