"""python cities/highwater/check.py     What must hold before anything is written: the archer's lines, the walk from end to end, what is walked on is solid, the budgets."""
import math
import sys

import numpy as np

import models
import plan
from stock import MOSS
from lite import collide, walked


def turned(P, x, y, a, z):
    c, s = math.cos(a), math.sin(a)
    return np.stack([P[..., 0]*c-P[..., 1]*s+x, P[..., 0]*s+P[..., 1]*c+y, P[..., 2]+z], -1)


def placed(skip=(MOSS,)):
    P = models.pieces()
    out = []
    for k, x, y, a, z, _ in plan.site():
        m = P[k]
        T = [r[0].reshape(-1, 3, 3) for q, rows in m.parts.items() if q not in skip for r in rows]
        S = collide.surface(m.boxes, m.hulls)
        none = np.zeros((0, 3, 3))
        out.append(dict(name=k, drawn=turned(np.concatenate(T or [none]), x, y, a, z).astype("f4"), solid=turned(np.concatenate(S or [none]), x, y, a, z).astype("f4"), stair=False))
    return out


def lines(rows, S):
    """The archer's eye to each beast, against everything drawn and the ground."""
    scene = walked._scene(np.concatenate([r["drawn"] for r in rows]+[plan.land().astype("f4")]))
    e = np.array(S["bow.leaf8"][:3])+(0, 0, 1.62)
    bad = []
    for k in ("npc.mn02.crocodile-1", "npc.mn02.crocodile-2", "npc.mn02.mudcrab-1", "npc.mn02.mudcrab-2"):
        t = np.array(S[k][:3])
        t[2] = max(t[2]+.35, .12)
        v = t-e
        L = np.linalg.norm(v)
        hit = float(scene.run(e[None].astype("f4"), (v/L)[None].astype("f4"), query="DISTANCE", dists=np.array([L], "f4"))[0])
        print(f"  bow.leaf8 to {k}: {L:.1f} m", "clear" if hit >= L*.999 else f"BLOCKED after {hit:.1f} m")
        if hit < L*.999:
            bad.append(k)
    return bad


def walk(rows, seeds, goals):
    T = np.concatenate([plan.land().astype("f4"), *[r["solid"] for r in rows]])
    P, _ = walked.walk(T, seeds, step=.3)
    bad = []
    for k, g in goals.items():
        d = np.linalg.norm(P-np.array(g), axis=1).min()
        print(f"  walk to {k}: nearest {d:.2f} m", "" if d < .75 else "NOT REACHED")
        if d >= .75:
            bad.append(k)
    return bad, P


def main():
    import spots
    import leaves
    R = placed()
    S = {r[0]: r[2:6] for r in spots.rows()}
    bad = lines(R, S)
    goals = {f"leaf {n}": leaves.on(n, *q, 0.) for n, q in {1: (4, -4), 2: (0, 0), 3: (-3, 4), 4: (0, 1), 5: (0, -3), 6: (2, 2), 7: (0, 1), 8: (3, 0), 9: (0, 0)}.items()}
    goals.update({k: S[k][:3] for k in ("bow.leaf8", "watch.zee-nassa", "line.nur-daro")}, **{"flower": np.array(plan.FLOWER)+(1.2, 1.0, .12), "leaf 9, the low rim": leaves.rim(9, leaves.LEAN[9][0], .93)})
    b, P = walk(R, [(-42, 15, plan.ground(-42, 15))], goals)
    bad += b
    n = {r["name"]: len(r["drawn"]) for r in R}
    m = models.pieces()
    tris = sum(m[k].count for k, *_ in plan.site())
    draws = sum(len(m[k].parts) for k, *_ in plan.site())
    print(f"  {tris} triangles, {draws} draws, {len(n)} pieces")
    if any(not flat and len(q) > 3 for p in m.values() for h in p.hulls for q, flat in collide.tops(h)):
        bad.append("a tilted floor with more than three corners")
    if tris > 250000 or draws > 220:
        bad.append("budget")
    print("FAULTS: "+", ".join(bad) if bad else "no faults")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main()))
