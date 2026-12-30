"""python cities/show-wild-deep/write.py [space ...]     room.json, solids.json, shell.npy and furnish.json of each space in draft/rooms and draft/outdoors, then the furniture check. Prints each fault in a line.

SOLID=1 is wanted: what a body meets comes with it. `--plan DIR` also draws each plan."""
import json
import math
import os
import shutil
import sys

os.environ.setdefault("SOLID", "1")
import numpy as np  # noqa: E402

from base import HERE, U  # noqa: E402
import scenes  # noqa: E402

DRAFT = HERE/"draft"


def world(s, p):
    """A point of the space in the show's own world units."""
    return [round((p[0]+s.centre[0])*U, 1), round((p[1]+s.centre[1])*U, 1), round(p[2]*U, 1)]


def placed(s):
    """Every triangle of the space where it stands."""
    out = []
    for k, at, yaw, scale, _ in s.refs:
        c, q = math.cos(yaw), math.sin(yaw)
        T = np.concatenate([v[0] for v in s.P[k]["mesh"].merged().values()])*scale
        out.append(T@np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]])+np.array(at))
    return np.concatenate(out).astype("f4")


def blocks(s):
    """Solids as the furniture check reads them: boxes as they are; a hull as the slabs that fill it, cut to its own outline."""
    from scipy.spatial import ConvexHull, QhullError
    rows = []
    for k, at, yaw, scale, _ in s.refs:
        m = s.P[k]["mesh"]
        c, q = math.cos(yaw), math.sin(yaw)
        R = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1.]])
        for x, y, z, w, d, h, a in m.boxes:
            e, f = math.cos(a+yaw), math.sin(a+yaw)
            rows.append((R@np.array([x, y, z])*scale+at, (w*scale, d*scale, h*scale), np.array([[e, -f, 0], [f, e, 0], [0, 0, 1.]])))
        for P in m.hulls:
            P = np.asarray(P)@R.T*scale+at
            try:
                V = P[ConvexHull(P[:, :2]).vertices][:, :2]
            except QhullError:
                continue
            e = np.roll(V, -1, 0)-V
            best = min((np.ptp(V@[math.cos(t), math.sin(t)])*np.ptp(V@[-math.sin(t), math.cos(t)]), t) for t in np.arctan2(e[:, 1], e[:, 0]))[1]
            b = np.array([[math.cos(best), math.sin(best)], [-math.sin(best), math.cos(best)]])
            q_ = V@b.T
            lo, hi = q_.min(0), q_.max(0)
            mid = (lo+hi)/2@b
            rows.append((np.array([*mid, (P[:, 2].min()+P[:, 2].max())/2]), (*(hi-lo)*.92, np.ptp(P[:, 2])), np.array([[b[0, 0], -b[0, 1], 0], [b[0, 1], b[0, 0], 0], [0, 0, 1.]])))
    return rows


def drawn_floor(s, T, step=.24, reach=2.4):
    """Columns under the drawn ground round every spot, and tall ones where rock or a wall stands."""
    from lite.walked import _drop, _scene
    S, rows, done = _scene(T), [], set()
    for q in s.reserves:
        x, y, z = q["position"][:3]
        n = int(reach/step)
        P = np.array([(round(x/step+i)*step, round(y/step+j)*step, z+1.7) for i in range(-n, n+1) for j in range(-n, n+1)])
        d = _drop(S, P, 6.)[0]
        for (a, b, c), e in zip(P, d):
            k = (round(a, 2), round(b, 2), round(z))
            if k in done or not np.isfinite(e) or e >= 6.:
                continue
            done.add(k)
            top = c-e-.012
            rows.append((np.array([a, b, top-.4]), (step, step, .8), np.eye(3)))
    return rows


def record(s):
    T = placed(s)
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    r = dict(shell=s.name, slot=f"show-wild-deep/{s.name}", title=s.title, turn=0, about=s.about, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", scene=s.scene)
    if s.inside:
        r |= dict(ambient=dict(zip(("up", "down", "sides"), map(list, s.ambient))), fog=dict(says="the air of the place", **{k: list(v) if isinstance(v, tuple) else v for k, v in s.fog.items()}))
    else:
        r |= dict(outdoors=True, world=world(s, (0, 0, 0)), views={})
    r |= dict(built=dict(by=s.people or "nobody", **{"for": s.people or "nobody"}, holder=s.people or "nobody", sleeps=len([t for t in s.things if t.get("role") == "bed"])), gives=dict(who=s.people or "nobody", gives=s.gives), lives=[], operator=s.people or "nobody", arrival=s.arrival, doors=s.doors,
              bounds=dict(lo=[round(float(v), 2) for v in lo], hi=[round(float(v), 2) for v in hi]), zones=s.zones or [dict(zone="A", lo=[round(float(v), 2) for v in lo], hi=[round(float(v), 2) for v in hi], floor=round(float((hi[0]-lo[0])*(hi[1]-lo[1])), 1), headroom=3.)],
              checks=s.checks, routes={}, uses=s.uses, serves=s.serves, reserves=s.reserves, walls=s.walls, windows=s.windows, plants=s.plants if s.inside else [], fires=s.fires, lights=s.lights, held=s.heldrows, people=[], waters=s.water, falls=s.falls, **({"water": s.water[0]["level"]} if s.inside and s.water else {}))
    if s.inside:
        r["views"] = {k: [list(e), list(a), l] for k, (e, a, l) in s.views.items()}
        r["refs"] = [dict(id=f"show-wild-deep/{s.name}/{i}", mesh="ARGWil"+k, type="DOOR" if s.P[k]["door"] else "STAT", slot=None, position=list(at), yaw=yaw, scale=scale, section=f"show-wild-deep/{s.name}") for i, (k, at, yaw, scale, _) in enumerate(s.refs)]
        r["cost"] = dict(triangles=s.count, draws=sum(len(s.P[k[0]]["mesh"].merged()) for k in s.refs), placed=len(s.refs), models=len(s.P), solids=sum(len(s.P[k[0]]["mesh"].hulls)+len(s.P[k[0]]["mesh"].boxes) for k in s.refs))
    return r, T


KIND = dict(home="home", hall="hall", inn="inn", temple="temple", lair="cave", yard="yard", street="street")


def one(name, plan=None):
    s = scenes.whole(name)
    r, T = record(s)
    d = DRAFT/("rooms" if s.inside else "outdoors")/name
    d.mkdir(parents=True, exist_ok=True)
    from furnish import check
    B = blocks(s)
    if not s.inside or s.kind in ("lair", "temple"):                  # a wild floor is no box: its solids round each spot are read from what is drawn
        B = drawn_floor(s, T)
    check.write_solids(d/"solids.json", B)
    np.save(d/"shell.npy", T)
    f = dict(room=name, kind=KIND[s.kind], about=s.about, whose=s.people or "nobody", narrow=[], table=check.table()["digest"], left_free=s.left, things=s.things, **({"fixed": s.extra["fixed"]} if s.extra.get("fixed") else {}))
    r["ref_frame"] = "metres-ccw"                                     # the walk tool reads it: without it every part stands at the room's middle
    (d/"room.json").write_text(json.dumps(r, indent=1)+"\n")
    faults, room = check.check(r, f, check.read_solids(d/"solids.json"), drawn=T)
    (d/"furnish.json").write_text(json.dumps(f, indent=1, ensure_ascii=False)+"\n")
    if plan:
        check.plan(room, r, f"{plan}/{name}.png", px=70)
    return name, [(i, w) for i, w in faults if "no piece is called 'None'" not in w and not (KIND[s.kind] in ("cave", "yard", "street", "temple") and i == "room")]


def main(argv):
    plan = argv[argv.index("--plan")+1] if "--plan" in argv else None
    want = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i-1] != "--plan")] or list(scenes.SPACES)
    from concurrent.futures import ProcessPoolExecutor
    n = 0
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 3))) as ex:
        for name, faults in ex.map(one, want, [plan]*len(want)):
            n += len(faults)
            print(name, "clean" if not faults else "")
            for i, w in faults:
                print("   ", i, "|", w[:170])
    return n


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
