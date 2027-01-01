"""python cities/show-kothringi/build.py [--records | --sheets]     Every model of the show as a game file with its far model and sheets, and the records of where everything stands.
NIFLY names nifly's folder. --records writes the records alone, --sheets packs the sheets alone."""
import json
import math
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import scenes
import site_
from ko_base import LOOKS, Mesh
from lite import shade
from site_ import CITY, DRAFT, PRE, U

FOLDER = "Kothringi"
SHEETS = ["KoField", "KoStone", "KoPave", "KoRock", "KoCarve", "KoMetal", "KoBead", "KoFibre", "KoReed", "KoWood", "KoCloth", "KoGoods", "KoClay", "KoLeaf", "KoDay", "KoMoon", "KoLamp", "KoEmber", "KoWeave", "KoRoot", "KoCaptain", "KoFigures", "KoGuard", "KoHung", "KoUnder", "KoMoss"]
SMALL = {"KoLamp", "KoEmber", "KoDay", "KoMetal", "KoBead", "KoCloth", "KoGoods"}


def key_of(k):
    return PRE+k


def far(m, share=8):
    """A far cut: each material thinned to an eighth, no colour, no small things."""
    import fast_simplification as fs
    out = Mesh()
    for mat, (P, UV, C, N) in m.merged().items():
        if mat in ("KoBead", "KoCloth", "KoWeave", "KoLeaf", "KoDay", "KoLamp", "KoEmber", "KoHung", "KoMoss"):
            continue
        n = max(24, len(P)//share)
        V, k = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True)
        T = k.reshape(-1, 3)
        T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
        if len(T) > n:
            V, T = fs.simplify(V.astype("f4"), T.astype("i4"), target_reduction=1-n/len(T), agg=8)
        Q = np.asarray(V, float)[T]
        nn = np.abs(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])).argmax(1)
        a, b = np.array([1, 0, 0])[nn], np.array([2, 2, 1])[nn]
        k = site_.LOOK_TILE.get(mat, 4.)
        uv = np.stack([np.take_along_axis(Q, a[:, None, None].repeat(3, 1), 2)[..., 0], np.take_along_axis(Q, b[:, None, None].repeat(3, 1), 2)[..., 0]], -1)/k
        out.tris(mat, Q, uv)
    return out


def records(S):
    rows, doors, fires, plants, spaces, lights = [], [], [], [], [], []
    w = lambda s, p: [round(float((p[0]+s.o[0])*U), 1), round(float((p[1]+s.o[1])*U), 1), round(float(p[2]*U), 1)]
    for s in S:
        n = {}
        for r in s.refs:
            i = n[r["key"]] = n.get(r["key"], -1)+1
            rows.append(dict(id=f"{CITY}/{s.name}/{r['key']}-{i}", key=key_of(r["key"]), section=f"{CITY}/{s.name}", pos=w(s, r["at"]), turn=round(-r["yaw"], 4), scale=r["scale"], what=r["what"]))
        for d in s.doors:
            doors.append(dict(id=f"{CITY}/{d['slot']}", slot=f"{CITY}/{d['slot']}", building=d["building"], kind="entry", key=key_of(d["key"]), pos=w(s, d["at"]), turn=round(-d["turn"], 4), middle=w(s, [*d["at"][:2], d["at"][2]+d["h"]/2]), arrival=w(s, d["arrival"]), facing=round(-d["turn"], 4), what=f"the way into {d['to']}", partner=next((f"{CITY}/{q['slot']}" for q in S_ROOMS[d["to"]].doors if q["partner"] == d["slot"]), None) if d["to"] in S_ROOMS else None))
        lit = []                                             # the game needs 8.4 m between two lights outdoors: the greater fire of a pair gives it, and the lesser burns without one
        for f in sorted(s.fires, key=lambda f: ("forge", "camp", "cook", "hearth", "torch", "candle", "smoke").index(f["kind"]) if f["kind"] in ("forge", "camp", "cook", "hearth", "torch", "candle", "smoke") else 3):
            if f["kind"] != "smoke" and all(math.dist(f["at"], q["at"]) >= 8.45 for q in lit):
                lit.append(f)
        fires += [{**f, "id": f"{CITY}/{f['id']}", "at": w(s, f["at"]), "light": any(f is q for q in lit), **({} if any(f is q for q in lit) else {"why": "it only smokes" if f["kind"] == "smoke" else "a greater fire within 8.4 metres lights the spot"})} for f in s.fires]
        plants += [{**p, "id": f"{CITY}/{p['id']}", "at": w(s, p["at"]), "tall": round(p["tall"], 2)} for p in s.plants]
        for R in s.spaces.values():
            x0, y0, x1, y1 = R.zone
            at = lambda x, y: w(s, (R.out[0]+x, R.out[1]+y, R.out[2]))
            a = R.arrival or [0, 0, 0, 0]
            spaces.append(dict(id=R.name, name=R.title, use={"SmithYard": "yard", "CastingYard": "yard", "BeadStall": "market", "RingAltar": "shrine"}.get(R.name, "court"), **{"for": R.about}, holder=R.whose, outline=[at(x, y)[:2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], ground=at(0, 0)[2],
                               ways_in=[dict(at=at(*a[:2]), **{"from": "the way"}, main=True)], ways=[dict(line=[at(*a[:2]), at((x0+x1)/2, (y0+y1)/2)], wide=1.2, **{"for": "people"})], pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=[*at(*a[:2])[:2], at(0, 0)[2]+round(1.7*U)], target=at((x0+x1)/2, (y0+y1)/2))]))
    (DRAFT/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    for n, v in (("interactions", doors), ("fires", fires), ("plants", plants), ("lights", lights), ("reservations", [dict(role="held Ayleid wall", room="CairnHall", at=[-10.6, 0, 0], size=[5.2, .6, 4.4], why="the stand-in OldWall is left out and held Ayleid pieces set here")]), ("occlusion", [])):
        (DRAFT/f"{n}.json").write_text(json.dumps(v, indent=1)+"\n")
    (DRAFT/"spaces.json").write_text(json.dumps(dict(spaces=spaces), indent=1)+"\n")
    (DRAFT/"water.json").write_text(json.dumps([dict(scene=s.name, id=f"{CITY}/{s.name}/water", kind="marsh", what="the pool and the open water south of it", z=round(s.water*U, 1), outline=[w(s, (x, y, 0))[:2] for x, y in ((-70, -70), (70, -70), (70, 6), (14.9, 6), *[(15.2*math.cos(a), 15.2*math.sin(a)) for a in np.linspace(.3, math.pi-.3, 14)], (-14.9, 6), (-70, 6))]) for s in S if s.water is not None], indent=1)+"\n")
    # the ground of all scenes on one grid of a metre
    x0, x1, y0, y1 = -90, 490, -90, 290
    X, Y = np.meshgrid(np.arange(x0, x1+1, 1.), np.arange(y0, y1+1, 1.))
    Z, W = np.full(X.shape, .5), np.zeros(X.shape)
    for s in S:
        d = np.hypot(X-s.o[0], Y-s.o[1])
        k = np.clip((95-d)/20, 0, 1)
        Z = Z*(1-k)+s._g(X-s.o[0], Y-s.o[1])*k
        W = np.maximum(W, k)
    np.savez_compressed(DRAFT/"land.npz", z=Z.astype("f4")*U, height=Z.astype("f4")*U, weight=W.astype("f4"), x=X[0]*U, y=Y[:, 0]*U)
    J = dict(kit="kothringi", scenes=[])
    M = json.loads((site_.HERE/"scenes.said.json").read_text())
    for s in S:
        q = M[s.name]
        v = [dict(name=k, eye=[round(float(a), 2) for a in (e[0]+s.o[0], e[1]+s.o[1], e[2])], look=[round(float(a), 2) for a in (l[0]+s.o[0], l[1]+s.o[1], l[2])], lens=f) for k in q["show"] for e, l, f in [s.views[k]]]
        ins = [dict(name=f"{R.title.lower()}: {k}", room=r, eye=[round(a, 2) for a in e], look=[round(a, 2) for a in l], lens=f) for r, R in s.rooms.items() for k, (e, l, f) in list(R.views.items())]
        turns = sorted(ins, key=lambda q: [w["name"] for w in ins if w["room"] == q["room"]].index(q["name"]))      # a room at a time in turn, so the first eight views show every room
        v = v[:4]+turns[:4]+v[4:]+turns[4:]
        J["scenes"].append(dict(id=s.name, title=s.said["title"], peoples=q["peoples"], review=q["review"], line=q["line"], centre=[float(a) for a in s.o], radius=q["radius"], rooms=list(s.rooms), start=[*[round(float(a+b), 2) for a, b in zip(q["start"][:2], s.o)], round(s.g(*q["start"][:2]), 2), q["start"][2]], hour=s.said["hour"], views=v, stands_for=q["stands_for"], covers=q["covers"]))
    (site_.HERE/"scenes.json").write_text(json.dumps(J, indent=1)+"\n")
    return rows


S_ROOMS = {}


def main():
    S = scenes.build()
    S_ROOMS.update({n: R for s in S for n, R in s.rooms.items()})
    rows = records(S)
    print(len(rows), "placed outside,", len(S_ROOMS), "rooms,", len(site_.PIECES), "pieces")
    if "--records" in sys.argv:
        return
    from lite import nif
    only = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("--only=")), None)      # a scene or two while they are worked on: the rest of the export stays as it is
    every, S = S, [s for s in S if not only or s.name in only]
    used = {r["key"] for s in S for q in (s, *s.rooms.values()) for r in q.refs}
    P = {k: site_.PIECES[k] for k in site_.PIECES.all() if k in used}
    outside = {r["key"] for s in S for r in s.refs}
    refs = [(r["key"], np.array(r["at"])+[*s.o, 0], r["yaw"], r["scale"], s.name) for s in S for r in s.refs]
    shade.place({k: P[k] for k in outside}, refs, low=.42, skip=("KoBead", "KoMetal", "KoLeaf", "KoDay", "KoLamp", "KoEmber"), store=DRAFT/"maps/shade.pkl", reach=3.5)
    for s in S:
        for R in s.rooms.values():
            keys = {r["key"] for r in R.refs}-outside
            def copy(k):                                     # a piece already shaded elsewhere stands here only to cast its shade
                m = Mesh()
                m.parts = {q: list(v) for q, v in P[k].parts.items()}
                return m
            shade.place({r["key"]: P[r["key"]] if r["key"] in keys and not getattr(P[r["key"]], "done", False) else copy(r["key"]) for r in R.refs}, [(r["key"], r["at"], r["yaw"], 1., R.name) for r in R.refs], low=.5, skip=("KoBead", "KoMetal", "KoLeaf", "KoDay", "KoLamp", "KoEmber"), store=DRAFT/f"maps/shade-{R.name}.pkl", reach=2.5)
            for k in keys:
                P[k].done = True
    if not only:
        shutil.rmtree(DRAFT/"Data/meshes", ignore_errors=True)
        shutil.rmtree(DRAFT/"Data/LOD", ignore_errors=True)
        (DRAFT/"cost.json").unlink(missing_ok=True)
    def row(k, m):
        big = {q: site_.META[k][q] for q in ("big", "kind") if site_.META[k].get(q)}
        return dict(path=DRAFT/"Data/meshes/Argonia"/FOLDER/f"{PRE}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, **big, **({"goods": False} if k in NOGOODS else {}))
    n = nif.write([row(k, m) for k, m in P.items()], f"Argonia\\{FOLDER}", LOOKS)
    L = {}
    for k in outside:
        lo, hi = P[k].bounds()
        if max(hi-lo) > 7.3:
            L[k] = far(P[k])
    nif.write([dict(path=DRAFT/"Data/LOD/meshes/Argonia"/FOLDER/f"{PRE}{k}_lod_0.nif", name=f"{PRE}{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], f"Argonia\\{FOLDER}", LOOKS)
    (DRAFT/"lod").mkdir(exist_ok=True)
    old = {r["model"]: r for r in json.loads((DRAFT/"lod/lod.json").read_text())} if only else {}
    (DRAFT/"lod/lod.json").write_text(json.dumps([*({**old, **{r["model"]: r for r in [dict(model=rf"Argonia\{FOLDER}\{PRE}{k}.nif", lod=rf"Argonia\{FOLDER}\{PRE}{k}_lod_0.nif", triangles=m.count) for k, m in L.items()]}}).values()], indent=1)+"\n")
    B = json.loads((DRAFT/"bases.json").read_text()) if only else {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B[PRE+k] = dict(model=rf"Argonia\{FOLDER}\{PRE}{k}.nif", sig="DOOR" if k in DOORS else "STAT", obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
    (DRAFT/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles;", len(L), "far models")


def sheets():
    """The sheets packed for the game, those that have changed."""
    from PIL import Image
    from lite import dds
    t = DRAFT/"Data/textures/Argonia"/FOLDER
    maps = DRAFT/"maps"
    want = [k for k in SHEETS if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (maps/f"{k}_d.png").stat().st_mtime]
    if want:
        print(dds.pack(maps, t, want, {k: min(Image.open(maps/f"{k}_d.png").width, 1024 if k in SMALL else 2048) for k in want}, 3))


DOORS = {"DoorPlank", "DoorFlap", "DoorFlapS", "DoorOld", "TombDoor", "ChimeDoor"}
NOGOODS = {"BarracksDress", "Ledge", "WayYard"}          # names in which a word for a shelf stands, and nothing is laid on them

if __name__ == "__main__":
    sheets() if "--sheets" in sys.argv else main()
