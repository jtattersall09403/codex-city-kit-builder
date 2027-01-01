"""python cities/show-velothi/build.py [scene ...] [--no-sheets]     Every model of the scenes as a game file, with its far model and sheets, and all that our side and the explorer read of them. NIFLY names nifly's folder.

A scene named alone is built alone, for a quick look; the hand-over builds all of them."""
import hashlib
import json
import math
import pickle
import re
import shutil
import sys
import time

import numpy as np

import land
import place
from place import BIG, DRAFT, FOLDER, NAME, PRE, ROOT, S, U, Mesh, r3, wrap

FAR = 7.                                                    # metres: what is longer has a far cut


def copy(m):
    q = Mesh()
    q.parts, q.boxes, q.hulls = {a: list(b) for a, b in m.parts.items()}, m.boxes, m.hulls
    return q


def stood():
    """Everything where it stands, the insides set far off from each other: [(key, (x, y, z), turn, scale)], and where an eye may be."""
    R, E = [], []
    for s in place.SITES:
        c = np.array([*s.c, 0.])
        R += [(k, np.array([x, y, z])+c, a, 1.) for k, x, y, a, z in s.refs]
        E += [np.array(v[0])+c for v in s.views.values()]
        E += [np.array([x, y, s.g(x, y)+1.65])+c for x in np.arange(-36, 37, 9.) for y in np.arange(-36, 37, 9.) if s.g(x, y) > -1]
        E += [np.array(p)+c+[0, 0, 1.6] for p in getattr(s, "stands", ())]
    for i, r in enumerate(place.ROOMS):
        c = np.array([3000.+i*200, 0., 0.])
        R += [(k, np.array([x, y, z])+c, a, 1.) for k, x, y, a, z in r.refs]
        E += [np.array(v[0])+c for v in r.views.values()]
        for z in r.zones:
            lo, hi = np.array(z["lo"]), np.array(z["hi"])
            n = np.maximum(2, np.round((hi-lo)[:2]/2.6)).astype(int)
            E += [np.array([x, y, lo[2]+1.6])+c for x in np.linspace(lo[0]+.7, hi[0]-.7, n[0]) for y in np.linspace(lo[1]+.7, hi[1]-.7, n[1])
                  if not hasattr(r, "inside") or r.inside(x,y)]
    return R, np.array(E, float)


def finished():
    """The models as they are exported: no back that anybody sees, and the corner shade in them. Kept while nothing has moved."""
    from lite import faces, shade
    P = place.models()
    R, E = stood()
    used = {r[0] for r in R}
    P = {k: v for k, v in P.items() if k in used}
    h = hashlib.sha1(place.signature().encode()+repr([(k, r3(p), round(a, 3)) for k, p, a, s in R]).encode()+repr(np.round(E, 2).tolist()).encode())
    for k in sorted(P):
        h.update(k.encode()+str(P[k].count).encode())
    f = DRAFT/"work"/f"finished-{'-'.join(sorted(s.id for s in place.SITES))[:60]}.pkl"
    if f.exists():
        sig, Q = pickle.loads(f.read_bytes())
        if sig == h.hexdigest():
            for k, (a, b, c) in Q.items():
                P[k] = Mesh()
                P[k].parts, P[k].boxes, P[k].hulls = a, b, c
            return P, R
    P = {k: copy(m) for k, m in P.items()}
    t = time.time()
    n = faces.mend(P, [(k, p, a, s, k) for k, p, a, s in R], E, (S.CLOTH, S.SILK, S.FIBRE), rounds=2)
    faces.seal(P, [(k, p, a, s, k) for k, p, a, s in R], E, (S.CLOTH, S.SILK, S.FIBRE))
    print("faces", dict(n) if isinstance(n, dict) else n, round(time.time()-t), "s", flush=True)
    grounds = []
    for s in place.SITES:                                   # the earth shades the feet of what stands in it
        A = np.arange(-40, 41, 2.)
        X, Y = np.meshgrid(A+s.c[0], A+s.c[1], indexing="ij")
        G = np.stack([X, Y, land.ground(X, Y)], -1)
        q = np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]], 2).reshape(-1, 4, 3)
        grounds.append(q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3))
    # Shade remembers the corners of each batch separately. A sealed
    # edge can repartition the same triangles, so always give each
    # material one batch, as it will have in the exported mesh.
    for m in P.values():
        m.parts = {mat: [batch] for mat, batch in m.merged().items()}
    shade.place(P, R, extra=grounds, low=.42, store=DRAFT/"work"/"shade-by-material.pkl")
    f.write_bytes(pickle.dumps((h.hexdigest(), {k: (m.parts, m.boxes, m.hulls) for k, m in P.items()})))
    print("shaded", round(time.time()-t), "s", flush=True)
    return P, R


def far_cut(m):
    """Collapse edges on welded geometry, transferring the nearest surface's finish."""
    import fast_simplification as simplify
    from scipy.spatial import cKDTree
    shapes = m.merged()
    tris = np.concatenate([q[0] for q in shapes.values()])
    verts, indices = np.unique(tris.reshape(-1, 3).round(5), axis=0, return_inverse=True)
    faces = indices.reshape(-1, 3).astype(np.int32)
    limit = max(1, m.count//7)
    v, f = simplify.simplify(verts, faces, target_count=limit, agg=8)
    q = v[f]
    area = np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1)
    q = q[np.argsort(-area)[:limit]]
    if not len(q):
        raise ValueError("empty far cut")
    nearest = cKDTree(tris.mean(axis=1)).query(q.mean(axis=1))[1]
    out, offset = Mesh(), 0
    for mat, (p, uv, c, _) in shapes.items():
        use = (nearest >= offset) & (nearest < offset+len(p))
        take = nearest[use]-offset
        offset += len(p)
        if not len(take):
            continue
        tex = uv[take]
        if mat in (S.WALL, S.FLOOR, S.ASH, S.SHELL):
            tex = np.array([S.mesh.planar(t, mat) for t in q[use]])
        out.tris(mat, q[use], tex, c[take])
    return out


def world(x, y, z):
    return [round(float(v)*U, 1) for v in (x, y, z)]


def records():
    """refs, doors, fires, spaces, water, land: as docs/light-kit.md, section 4, asks for them."""
    refs, doors, fires, lights, spaces, water = [], [], [], [], [], []
    glass = []
    for s in place.SITES:
        cx, cy = s.c
        for k, x, y, a, z in s.refs:
            refs.append(dict(id=place.ident(s.id, k, r3((x, y, z)), round(a, 3)), key=PRE+k, section=f"velothi/{s.id}", pos=world(x+cx, y+cy, z), turn=round(-math.remainder(a, math.tau), 6), scale=1., what=s.whats.get(k, "")))
            if k in getattr(s, "skins", {}):
                radius, rise, foot = s.skins[k]
                glass.append(dict(id=refs[-1]["id"]+"/skin", kind="glow",
                                  at=world(x+cx, y+cy, z+foot+rise/2), colour=[1., .55, .19],
                                  reach=radius, strength=S.GLOW[S.HIDE], shadow=False,
                                  material=S.HIDE, casts_light=False))
            # Storey keys include the tapered width and the four sides.
            face = re.search(r"Storey(\d+)([PASWDN]{4})", k)
            if face:
                panes = place.T.glass(int(face[1])/10, face[2])
                for j, (point, reach) in enumerate(panes):
                    p = place.spin(a) @ point + [x+cx, y+cy, z]
                    glass.append(dict(id=f"{refs[-1]['id']}/glass-{j}", kind="glow",
                                       at=world(*p), colour=[1., .20, .10], reach=reach,
                                       strength=S.GLOW[S.LAMP], shadow=False, material=S.LAMP, casts_light=False))
        for q in s.doors:
            x, y, z = q["at"]
            ax, ay, az = q["arrival"]
            doors.append(dict(id=q["slot"], slot=q["slot"], building=q["room"], kind=q["kind"], key=PRE+q["key"], pos=world(x+cx, y+cy, z), turn=round(-math.remainder(q["a"], math.tau), 4), middle=world(x+cx, y+cy, z+1.35), arrival=world(ax+cx, ay+cy, az), facing=round(-math.remainder(q["facing"], math.tau), 4), what=q["says"], partner=q["slot"]+"/in"))
        for sources, rows in ((s.fires, fires), (s.lights, lights)):
            for f in sources:
                q = {**f, "id": f"velothi/{s.id}/{f['id']}"}
                for key in ("at", "light_at"):
                    if key in f:
                        x, y, z = f[key]
                        q[key] = world(x+cx, y+cy, z)
                rows.append(q)
        for sp in s.spaces:
            spaces.append(place.space_row(s, sp))
        for w in s.waters:
            water.append({**w, "at": world(w["at"][0]+cx, w["at"][1]+cy, w["level"]), "level": round(w["level"]*U, 1), "outline": [world(x+cx, y+cy, 0)[:2] for x, y in w["outline"]]})
    put = lambda n, q: (DRAFT/n).write_text(json.dumps(q, indent=1)+"\n")
    (DRAFT/"refs.jsonl").write_text("".join(json.dumps(q)+"\n" for q in refs))
    put("interactions.json", doors)
    put("fires.json", fires)
    put("lights.json", lights)
    # These are emissive surfaces only. Keep the inventory out of the point lights.
    (place.HERE/"progress"/"glass.json").write_text(json.dumps(glass, indent=1)+"\n")
    put("spaces.json", dict(spaces=spaces))
    put("water.json", water)
    put("plants.json", [p for s in place.SITES for p in getattr(s, "plants", [])])
    put("reservations.json", [])
    put("counts.json", dict(anchor=[0., 0.]))
    x, y = np.arange(-120, 641, 2.), np.arange(-120, 381, 2.)
    X, Y = np.meshgrid(x, y)
    np.savez_compressed(DRAFT/"land.npz", x=x*U, y=y*U, z=(land.ground(X, Y)*U).astype("f4"))
    return refs, doors, fires


def scenes():
    out = []
    for s in place.SITES:
        c = s.c
        V = [dict(name=n, eye=r3((v[0][0]+c[0], v[0][1]+c[1], v[0][2])), look=r3((v[1][0]+c[0], v[1][1]+c[1], v[1][2])), lens=v[2]) for n, v in s.views.items()]
        for v in V:
            if v["name"] in getattr(s, "hours", {}):
                v["hour"] = s.hours[v["name"]]
        mine = [r for r in place.ROOMS if r.site is s]
        for r in mine:
            V += [dict(name=n, room=r.name, eye=r3(v[0]), look=r3(v[1]), lens=v[2]) for n, v in r.views.items()]
        i = s.info
        out.append(dict(id=s.id, title=i["title"], peoples=i["peoples"], review=i["review"], line=i["line"], centre=r3(c), radius=i["radius"], rooms=[r.name for r in mine], start=r3((i["start"][0]+c[0], i["start"][1]+c[1], i["start"][2]))+[i["start"][3]], hour=s.hour, props="dun", names={r.name: r.title for r in mine}, views=V, stands_for=i["stands_for"], covers=i["covers"]))
        if "water" in i:
            out[-1]["water"]=i["water"]
    return dict(kit="velothi", scenes=out)


def main(argv):
    from lite import dds, nif
    from PIL import Image
    import paint
    names = [a for a in argv if not a.startswith("-")]
    place.load(*names)
    t = time.time()
    P, R = finished()
    d = DRAFT
    if not names or "--clean" in argv:
        shutil.rmtree(d/"Data"/"meshes", ignore_errors=True)
        shutil.rmtree(d/"Data"/"LOD", ignore_errors=True)
        (d/"cost.json").unlink(missing_ok=True)
    records()
    q = scenes()
    if not names:
        (place.HERE/"scenes.json").write_text(json.dumps(q, indent=1)+"\n")
    else:                                                   # a scene alone: its row takes the place of its old one
        f = place.HERE/"scenes.json"
        old = json.loads(f.read_text())["scenes"] if f.exists() else []
        q["scenes"] = [o for o in old if o["id"] not in {n["id"] for n in q["scenes"]}]+q["scenes"]
        f.write_text(json.dumps(q, indent=1)+"\n")
    n = nif.write([dict(path=d/"Data"/"meshes"/"Argonia"/NAME/f"{PRE}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, **({"big": True} if k in BIG or m.count > 6000 else {})) for k, m in P.items()], FOLDER, S.LOOKS)
    out = {r[0] for r in R if r[1][0] < 2000}
    L = {k: far_cut(m) for k, m in P.items() if k in out and np.ptp(np.array(m.bounds()), axis=0).max() > FAR}
    nif.write([dict(path=d/"Data"/"LOD"/"meshes"/"Argonia"/NAME/f"{PRE}{k}_lod_0.nif", name=f"{PRE}{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], FOLDER, S.LOOKS)
    (d/"lod").mkdir(exist_ok=True)
    (d/"lod"/"lod.json").write_text(json.dumps([dict(model=rf"{FOLDER}\{PRE}{k}.nif", lod=rf"{FOLDER}\{PRE}{k}_lod_0.nif", triangles=m.count) for k, m in L.items()], indent=1)+"\n")
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B[PRE+k] = dict(model=rf"{FOLDER}\{PRE}{k}.nif", sig="DOOR" if k in ("Leaf", "Hatch") else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    (d/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles;", len(L), "far;", round(time.time()-t), "s", flush=True)
    if "--no-sheets" not in argv:
        maps, tx = d/"maps", d/"Data"/"textures"/"Argonia"/NAME
        paint.main()
        want = [k for k in S.OWN if not (tx/f"{k}.dds").exists() or (tx/f"{k}.dds").stat().st_mtime < (maps/f"{k}_d.png").stat().st_mtime]
        if want:
            dds.pack(maps, tx, want, {k: Image.open(maps/f"{k}_d.png").width for k in want}, 3)
            print("sheets", want)


if __name__ == "__main__":
    main(sys.argv[1:])
