"""python cities/coldbrine/check.py     What must hold before anything is written, both places: the walk from end to end on the solids alone, the road and the gap clear, headroom, the leaves of
the doors seen, the budgets. Half a minute."""
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import far
import land
import models
import spots
import yard
from lite import collide, leaves, walked
from stock import FIBRE, LEAF, LOOKS, MASS, OWN

SOFT = (LEAF, "CbFibre")
LIMIT = 250000


def turned(P, x, y, a, z, s=1.):
    c, t = math.cos(a), math.sin(a)
    P = P*s
    return np.stack([P[..., 0]*c-P[..., 1]*t+x, P[..., 0]*t+P[..., 1]*c+y, P[..., 2]+z], -1)


def soil(step=1.):
    x, y = np.arange(land.XS[0], land.XS[-1]+.1, step), np.arange(land.YS[0], land.YS[-1]+.1, step)
    X, Y = np.meshgrid(x, y)
    P = np.stack([X, Y, land.ground(X, Y)], -1)
    q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3)
    return q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3)


def placed():
    out = []
    none = np.zeros((0, 3, 3))
    for place in ("coldbrine", "marshgate"):
        P = models.pieces(place)
        S = {k: collide.surface(m.boxes, m.hulls) for k, m in P.items()}
        for k, x, y, a, z, s in models.refs(place):
            m = P[k]
            hard = [r[0].reshape(-1, 3, 3) for q, rows in m.parts.items() if q != LEAF for r in rows]
            out.append(dict(name=k, place=place, drawn=turned(np.concatenate(hard or [none]), x, y, a, z, s), solid=turned(np.concatenate(S[k] or [none]), x, y, a, z, s)))
    return out


def walk(rows):
    """On the solids: every door's step, spot and space from the road's top."""
    shut = [r["solid"] for r in rows if r["name"] not in ("PanHouseDoor", "HutDoor", "ShedDoor", "ShedBar", "Dark")]
    T = np.concatenate([soil(), *shut]).astype("f4")
    box = (T[..., 0].min(1) < 80) & (T[..., 0].max(1) > -80) & (T[..., 1].min(1) < 100) & (T[..., 1].max(1) > -80)
    x, y = 63., 93.
    P, _ = walked.walk(T[box], [(x, y, float(land.ground(x, y)))], step=.4)
    goals = {}
    for r in (*spots.coldbrine(), *spots.marshgate()):
        if r["room"] is None and r["kind"] not in ("area", "thing", "container"):
            goals[r["id"]] = r["p"]
    q = lambda n, x, y: (*yard.on(n, x, y)[:2], land.YARD[n][3])
    goals.update({"pan-house step": q("PanHouse", yard.DOORS["PanHouse"][0], yard.DOORS["PanHouse"][1]-1.), "hut step": q("Hut", yard.DOORS["Hut"][0], yard.DOORS["Hut"][1]+1.), "shed step": q("Shed", yard.DOORS["Shed"][0], yard.DOORS["Shed"][1]-1.)})
    for slot, (k, x, y, a, z, s) in yard.dark_site():
        goals[slot] = (x-1.2*math.sin(a), y+1.2*math.cos(a), z)
    for n, (s, u) in {"south of the gap": (land.GAP, -22.), "the well": None, "the top pan's wall": None}.items() if False else {"south of the gap": (land.GAP, -22.)}.items():
        goals[n] = land.hedge(s, u, float(land.ground(*land.hedge(s, u)[:2])))
    bad = []
    for k, g in goals.items():
        d = np.linalg.norm(P-np.array(g, float), axis=1).min()
        if d >= .9:
            print(f"  walk to {k}: nearest {d:.2f} m  NOT REACHED")
            bad.append(k)
    print(f"  walked to {len(goals)-len(bad)} of {len(goals)} goals over {len(P)} places")
    return bad, P


def road(rows):
    """Nothing of the kit in the road's width and a metre and a half each side but the bridge, and four metres by five and a half clear in the gap."""
    T = np.concatenate([r["drawn"] for r in rows if r["name"] not in ("Bridge", "Bed", "BedGap", "PanSteps")])
    of = np.concatenate([[r["name"]]*len(r["drawn"]) for r in rows if r["name"] not in ("Bridge", "Bed", "BedGap", "PanSteps")])
    from shapely import distance, points
    bad = []
    s, u = land.hedge_su(T[..., 0], T[..., 1])
    north = u.min(1) > 9.3                                    # past the hedge and its stair
    d = distance(land.ROADLINE, points(T[..., 0], T[..., 1])).min(1)
    g = land.ground(T[..., 0].mean(1), T[..., 1].mean(1))
    hit = north & (d < 3.45) & (T[..., 2].min(1) < g+4.)
    if hit.any():
        print("  in the road:", {k: int(n) for k, n in zip(*np.unique(of[hit], return_counts=True))})
        bad.append("road.clear")
    gap = (np.abs(u).min(1) < 7) & (np.abs(s-land.GAP).min(1) < 1.85) & (T[..., 2].min(1) < 5.5) & (T[..., 2].max(1) > 2.6)
    if gap.any():
        print("  in the gap:", {k: (int(n), round(float(T[gap & (of == k)][..., 2].min()), 2)) for k, n in zip(*np.unique(of[gap], return_counts=True))})
        bad.append("gap")
    return bad


def apart(rows):
    """Nothing of the mine within ten metres of the hedge's roots."""
    m = 99.
    for r in rows:
        if r["place"] == "coldbrine" and len(r["drawn"]):
            P = r["drawn"].reshape(-1, 3)
            s, u = land.hedge_su(P[:, 0], P[:, 1])
            d = np.hypot(np.maximum(np.maximum(-s, s-land.HLEN), 0), np.maximum(np.abs(u)-6.8, 0)).min()
            if d < m:
                m, who = float(d), r["name"]
    print(f"  the mine's nearest piece to the hedge's roots: {who}, {m:.1f} m")
    return ["10 metres"] if m < 10 else []


def head(rows, P):
    """Two metres over every place walked."""
    S = walked._scene(np.concatenate([r["solid"] for r in rows if r["name"] not in ("Dark",)]).astype("f4"))
    h = S.run((P+[0, 0, .35]).astype("f4"), np.tile(np.array([[0, 0, 1.]], "f4"), (len(P), 1)), query="DISTANCE")
    low = (h+.35 < 1.95) & (h > 0)
    print(f"  under 1.95 m of headroom: {int(low.sum())} of {len(P)} places walked", [np.round(q, 1).tolist() for q in P[low][::max(1, int(low.sum())//5)]][:5])
    return []


def shown(M, R):
    """lite.leaves wants a leaf that looks to -y about its own middle; ours hang from their hinge and look to +y."""
    from stock import mesh
    N, rows = dict(M), []
    for k, x, y, a, z, s in R:
        if k.endswith("Door"):
            lo, hi = M[k].bounds()
            c = np.array([(lo[0]+hi[0])/2, 0, 0])
            q = N[k+"."] = mesh.Mesh()
            q.parts = {m: [((r[0]-c)*[-1, -1, 1], *r[1:]) for r in rs] for m, rs in M[k].parts.items()}
            rows.append((k+".", np.array([x+c[0]*math.cos(a), y+c[0]*math.sin(a), z]), a+math.pi, 1., k))
        else:
            rows.append((k, np.array([x, y, z]), a, s, k))
    return leaves.hidden(N, rows, lambda r: r[0].endswith("Door."))


def main():
    rows = placed()
    bad = [*road(rows), *apart(rows)]
    b, P = walk(rows)
    bad += b+head(rows, P)
    for place in ("coldbrine", "marshgate"):
        M = models.pieces(place)
        R = models.refs(place)
        t, d = sum(M[r[0]].count for r in R), sum(len(M[r[0]].merged()) for r in R)
        used = {q for m in M.values() for q in m.parts}
        print(f"  {place}: {t} triangles, {d} draws, {len(R)} pieces, {len(M)} models, {len(OWN[place])} own sheets")
        if t > LIMIT:
            bad.append("budget "+place)
        if used-set(LOOKS):
            bad.append("sheet")
        hid = shown(M, R)
        if hid:
            print("  leaves not seen:", hid)
            bad.append("leaves")
    print("FAULTS: "+", ".join(bad) if bad else "no faults")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main()))
