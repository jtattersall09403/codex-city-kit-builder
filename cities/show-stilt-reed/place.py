"""python cities/show-stilt-reed/place.py [--models]     The whole show as the game's files and records: models, far cuts, sheets, refs, doors, fires, lights, plants, land.

Run paint.py, rooms.py and yards.py first; it says so when they have not been. Five scenes on one ground, 200 m apart (SCENES in yards.py). NIFLY names nifly's folder."""
import hashlib
import json
import math
import re
import multiprocessing
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import base  # noqa: F401
import rooms
import yards
from stock import FOLDER, LOOKS, PAINT, SIZE, craft, mesh  # noqa: F401
from lite import cost, dds, nif, shade

HERE = Path(__file__).resolve().parent
D = HERE/"draft"
PRE, SUB = "ARGSrd", "StiltReed"
U = yards.U
A = np.array([*yards.ANCHOR, 0.])
idn = lambda *a: "stilt-reed/"+hashlib.sha1("|".join(map(str, a)).encode()).hexdigest()[:16]
w3 = lambda p: [round(float(v), 1) for v in np.asarray(p, float)*U+A]
dump = lambda f, o: (D/f).write_text(json.dumps(o, indent=1, default=float)+"\n")


def _site(k):
    s = yards.site(k) if k in yards.SCENES else rooms.made(k).site
    return SimpleNamespace(**{q: getattr(s, q) for q in ("name", "made", "refs", "fires", "lights", "plants", "doors", "meta")})


def gather():
    """Every site by name, with where its metres lie, and one table of models."""
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("fork")) as ex:
        S = dict(zip([*yards.SCENES, *rooms.ALL], ex.map(_site, [*yards.SCENES, *rooms.ALL])))
    sites = {k: (S[k], np.array([*o, 0.])) for k, (_, o) in yards.SCENES.items()}
    R = {k: SimpleNamespace(site=S[k]) for k in rooms.ALL}
    made, meta, uses, clash = {}, {}, {}, []
    for name, s in [*((k, s) for k, (s, _) in sites.items()), *((k, r.site) for k, r in R.items())]:
        for k, m in s.made.items():
            if k in made and made[k] is not m:
                a, b = made[k], m
                if a.count != b.count or not np.allclose(a.bounds(), b.bounds(), atol=1e-4):
                    clash.append(f"{k} ({a.count} and {b.count} triangles), one of them in {name}")
                s.made[k] = made[k]
            made.setdefault(k, m)
            meta.setdefault(k, "hall" if k in HALLS else s.meta[k].get("kind"))
        for r in s.refs:
            uses.setdefault(r["key"], set()).add(name)
    if clash:
        raise SystemExit("two different models have one name: "+"; ".join(clash))
    return sites, R, made, meta, uses


HALLS = ("InHall",)          # a hall of 62 square metres, not a room
NOW = ()


def shaded(sites, R, made, uses):
    global NOW
    NOW = (sites, R, made, uses)
    (D/"maps").mkdir(exist_ok=True)
    jobs = [*sites, *R, None]
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("fork")) as ex:          # each leaves its shade in its store, which the second pass reads
        list(ex.map(_shade, jobs))
    for j in jobs:
        _shade(j)


def _shade(only):
    """The shade of what stands in one scene or room alone; None: of what several share."""
    sites, R, made, uses = NOW
    row = lambda r: (r["key"], np.array(r["at"]), r["yaw"], r["scale"])
    for name, s, low in [*((k, s, .52) for k, (s, _) in sites.items()), *((k, r.site, .58) for k, r in R.items())]:
        if name != only:
            continue
        mine = {k: made[k] for k in s.made if uses.get(k) == {name}}
        if mine:
            shade.place(mine, [row(r) for r in s.refs if r["key"] in mine], [mesh_of(made[r["key"]], r) for r in s.refs if r["key"] not in mine], low=low, skip=("SrGlass", "SrDay"), store=D/"maps"/f"shade_{name}.pkl")
    if only is not None:
        return
    both = {k: made[k] for k, v in uses.items() if len(v) > 1}
    shade.place(both, [(k, np.zeros(3), 0., 1.) for k in both for _ in (0, 1)], low=.6, skip=("SrGlass", "SrDay"), store=D/"maps"/"shade_both.pkl")


def mesh_of(m, r):
    c, s = math.cos(r["yaw"]), math.sin(r["yaw"])
    M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
    return np.concatenate([(np.asarray(v[0], float).reshape(-1, 3) @ M*r["scale"]+r["at"]).reshape(-1, 3, 3) for v in m.merged().values()])


def far(m):
    """A seventh of a model for the far cells: its largest faces first, each grown a little to close over what was left out."""
    parts, n = {}, max(24, m.count//8)
    P = m.merged()
    area = {k: np.linalg.norm(np.cross(v[0][:, 1]-v[0][:, 0], v[0][:, 2]-v[0][:, 0]), axis=1) for k, v in P.items()}
    cut = np.sort(np.concatenate(list(area.values())))[::-1][min(n, m.count-1)]
    out = mesh.Mesh()
    for k, v in P.items():
        on = area[k] >= cut
        if on.any():
            q = np.asarray(v[0], float)[on]
            c = q.mean(1, keepdims=True)
            out.tris(k, c+(q-c)*1.06, np.asarray(v[1])[on].reshape(-1, 2), np.asarray(v[2])[on], np.asarray(v[3])[on])
    return out


def records(sites, R):
    refs, fires, lights, plants, doors = [], [], [], [], []
    inner = {}
    for k in R:
        q = json.loads((D/"rooms"/k/"room.json").read_text())
        for d in q["doors"]:
            inner[d["partner"]] = (k, d)
    for name, (s, o) in sites.items():
        for i, r in enumerate(s.refs):
            refs.append(dict(id=idn(name, r["what"], i), key=PRE+r["key"], section=f"show-stilt-reed/{name}", pos=w3(np.add(r["at"], o)), turn=round(-r["yaw"], 6), scale=r["scale"], what=r["what"], **({"slot": r["slot"]} if r.get("slot") else {})))
        for i, f in enumerate(s.fires):
            q = {k: v for k, v in f.items() if k != "of"}
            q.update(id=idn(name, "fire", i), at=w3(np.add(f["at"], o)))
            if "light_at" in q:
                del q["light_at"]
            fires.append(q)
        for q in s.lights:
            lights.append(dict(q, at=w3(np.add(q["at"], o)), radius=round(q["radius"]*U)))
        for i, p in enumerate(s.plants):
            plants.append(dict(p, id=idn(name, "plant", i), at=w3(np.add(p["at"], o))))
        for d in s.doors:
            room, q = inner[d["slot"]]
            face = -(d["yaw"]+math.pi)          # one who comes out looks away from the leaf
            doors.append(dict(id=d["slot"], slot=d["slot"], building=name, kind="entry", key=PRE+d["key"], leads_to=f"rooms/{room}", pos=w3(np.add(d["at"], o)), turn=round(-d["yaw"], 6), middle=w3(np.add(d["at"], o)+[0, 0, 1.]), arrival=w3(np.add(d["arrival"], o)), facing=round(face, 6), what=d["what"], partner=q["slot"]))
            p = q["position"]
            doors.append(dict(id=q["slot"], slot=q["slot"], building=room, kind="entry", key=PRE+(q["base"] or ""), room=f"rooms/{room}", pos=[round(v*U, 1) for v in p[:3]], turn=round(-p[3], 6), middle=[round(p[0]*U, 1), round(p[1]*U, 1), round((p[2]+1)*U, 1)], arrival=[round(v*U, 1) for v in q["arrival"][:3]], facing=round(-q["arrival"][3], 6), what=q["says"], partner=d["slot"]))
    # two flames nearer than 8.4 m share one light: the warmer keeps it, the other is drawn and lights nothing
    kept, rank = [], ("cook", "coals", "brazier", "lantern", "candle")
    for q in sorted(fires, key=lambda q: rank.index(q["kind"]) if q["kind"] in rank else 9):
        q["light"] = bool(q.get("light")) and all(math.dist(q["at"], k["at"]) >= 8.5*U for k in kept)
        if q["light"]:
            kept.append(q)
    (D/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in refs))
    for f, v in (("fires.json", fires), ("lights.json", lights), ("plants.json", plants), ("interactions.json", doors), ("reservations.json", []), ("occlusion.json", []), ("water.json", []), ("spots.json", [])):
        dump(f, v)
    dump("counts.json", dict(anchor=list(yards.ANCHOR), placed=len(refs), doors=len(doors), fires=len(fires), plants=len(plants), rooms=len(R), about="the show's own ground: it stands nowhere in the world"))
    x, y = np.arange(-70., 471., 1.), np.arange(-70., 271., 1.)
    X, Y = np.meshgrid(x, y)
    num, den = np.zeros(X.shape), np.zeros(X.shape)
    for _, (M, o) in yards.SCENES.items():          # each scene's own land, one melting into the next where nobody goes
        r = np.maximum(np.abs(X-o[0]), np.abs(Y-o[1]))
        k = np.clip((100-r)/22, 0, 1)**2+1e-9
        num += k*M.ground(np.clip(X-o[0], -46, 46), np.clip(Y-o[1], -46, 46))
        den += k
    H = num/den
    np.savez_compressed(D/"land.npz", x=x*U+A[0], y=y*U+A[1], height=np.asarray(H*U, "f4"), z=np.asarray(H*U, "f4"), weight=np.ones(H.shape, "f4"))
    return refs


SORTS = (("plant", re.compile(r"^(Y_)?(\w*Grass|Tuft|Weed|Rushes|Pads|Kelp|Moss|Growth|Duckweed|Tussock|Grasp)")),
         ("ware", re.compile(r"^(Y_)?(Hung|Barrel|Jars|Camp(Cask|Bales|Mat|Seat)|Creel|Basket|Bales|Cases|Coil|Lamp|Ham|Traps?|TrapHung|Rack|Pot|Mask|Shield|Spears|Wash|Net(Low|W|Heap)|Float|Wood|Loft(Ham|Lamp)|Shed(Ham|Lamp)|(Roof|Quay|Watch)Lamp)")),
         ("furniture", re.compile(r"^(Y_)?(Camp)?(Table|Seat|Stool|Bench)")))          # what stands about in a place, for docs/cost.md: the game loads and joins it by itself


def sort_of(k, m, said):
    """The kind of a model for the cost count: as its row says, or what its name says it is where it keeps to that kind's limit."""
    if said in cost.KINDS:
        return said
    for kind, names in SORTS:
        if names.match(k) and m.count <= cost.LIMITS[kind]["triangles"] and len(m.parts) <= cost.LIMITS[kind]["sheets"]:
            return kind


def model_signature(row):
    """A moved collision face matters even when every visible vertex is unchanged."""
    digest = hashlib.sha256()
    def add(values):
        array = np.ascontiguousarray(values, dtype="<f4")
        digest.update(repr(array.shape).encode())
        digest.update(array)
    for sheet, arrays in sorted(row["parts"].items()):
        digest.update(sheet.encode()+b"\0")
        for array in arrays:
            add(array)
    add(row["boxes"])
    for hull in row["hulls"]:
        add(hull)
    return digest.hexdigest()


def main(argv):
    t = time.time()
    missing = [k for k in rooms.ALL if not (D/"rooms"/k/"furnish.json").exists()]+[k for k in yards.ALL if not (D/"outdoors"/k/"furnish.json").exists()]
    if missing:
        raise SystemExit(f"not furnished yet: {', '.join(missing)}: run rooms.py and yards.py")
    sites, R, made, meta, uses = gather()
    refs = records(sites, R)
    print(f"{len(refs)} placed out of doors, {len(made)} models, {sum(m.count for m in made.values()):,} triangles made, {time.time()-t:.0f} s")
    meta = {k: sort_of(k, m, meta[k]) for k, m in made.items()}
    big = {k for k in made if meta[k] == "building"}
    form = lambda k: {"big": k in big, **({"kind": meta[k]} if meta[k] else {})}
    cost.before_export([dict(path=Path(k), parts=m.merged(), **form(k)) for k, m in made.items()], LOOKS)          # said before the long part
    shaded(sites, R, made, uses)
    print(f"shaded, {time.time()-t:.0f} s")
    big = {k for k in made if meta[k] == "building"}
    q = [dict(path=D/"Data"/"meshes"/"Argonia"/SUB/f"{PRE}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, big=k in big, **({"goods": False} if any(k.startswith("D"+n) for n in rooms.ALL) or k[:2] == "Y_" else {}), **({"kind": meta[k]} if meta[k] and meta[k] != "building" else {})) for k, m in made.items()]
    quick, seen = "--quick" in argv, D/"maps"/"written.json"          # --quick: only what has changed since, and no far cuts: for the loop of a scene, never for the hand-over
    had = json.loads(seen.read_text()) if quick and seen.exists() else {}
    sig = {r["path"].stem: model_signature(r) for r in q}
    q = [r for r in q if had.get(r["path"].stem) != sig[r["path"].stem] or not r["path"].exists()]
    n = nif.write(q, FOLDER, LOOKS) if q else {}
    seen.write_text(json.dumps(sig))
    print(f"{len(n)} models written, {time.time()-t:.0f} s")
    B = {}
    slots = {r["key"] for s, _ in sites.values() for r in s.refs if r.get("slot")}
    for k, m in made.items():
        lo, hi = m.bounds()
        B[PRE+k] = dict(model=rf"Argonia\{SUB}\{PRE}{k}.nif", sig="DOOR" if k in slots else "STAT", obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
    dump("bases.json", B)
    out = {r["key"] for s, _ in sites.values() for r in s.refs}
    if quick:
        return sheets(t)
    L = {k: far(m) for k, m in made.items() if k in out and max(np.subtract(*m.bounds()[::-1])) > 512/70}
    nif.write([dict(path=D/"Data"/"LOD"/"meshes"/"Argonia"/SUB/f"{PRE}{k}_lod_0.nif", name=f"{PRE}{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], FOLDER, LOOKS)
    (D/"lod").mkdir(exist_ok=True)
    dump("lod/lod.json", [dict(model=B[PRE+k]["model"], lod=rf"Argonia\{SUB}\{PRE}{k}_lod_0.nif", triangles=m.count) for k, m in L.items()])
    print(f"{len(L)} far cuts")
    sheets(t)


def sheets(t):
    tex = D/"Data"/"textures"/"Argonia"/SUB
    old = [k for k in PAINT if not (tex/f"{k}.dds").exists() or (tex/f"{k}.dds").stat().st_mtime < (D/"maps"/f"{k}_d.png").stat().st_mtime]
    if old:
        print(dds.pack(D/"maps", tex, old, {k: SIZE.get(k, 1024) for k in old}, 1))
    print(f"{len(old)} sheets packed, {time.time()-t:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
