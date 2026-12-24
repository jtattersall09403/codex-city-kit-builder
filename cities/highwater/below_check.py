"""python cities/highwater/below_check.py     Walks the cavern: throat to beach, the young leaves to the house, its room; reads its cost. Seconds."""
import sys

import numpy as np

import afloat
import cave
import models
import throat
from stock import spin
from lite import walked


def solids(P, refs):
    from lite import collide
    return np.concatenate([np.concatenate(collide.surface(P[k].boxes, P[k].hulls)).reshape(-1, 3) @ spin(a).T+np.asarray(at) for k, at, a in refs if P[k].boxes or P[k].hulls]).reshape(-1, 3, 3).astype("f4")


def main():
    P = models.pieces(["cave"])
    refs = [r for r in cave.placed() if r[0] != "CaveDark"]
    T = solids(P, refs)
    T = T[T[..., 2].max(1) > -.45]              # under a man's depth he swims: no way on foot
    way = throat.winding(36)
    W, _ = walked.walk(T, [tuple(way[3]+(0, 0, .3))], step=.2)
    W = W[W[:, 2] > -.35]
    x, y, z = afloat.RAFT
    faults = []
    goals = [("the throat's foot", throat.FOOT), ("the beach", (-27.6, -2., 0))]+[(f"young leaf {i+1}", q[:2]) for i, q in enumerate(cave.PADS) if q[3] in ("bears", "broad")]
    goals += [("the moss-cutter", cave.by_stalk(*cave.CUTTER, .05)[:2]), ("his satchel", cave.by_stalk(*cave.SATCHEL, .05)[:2]), ("the porch", (x-2.6, y+1.6)), ("the rail", (x-3.4, y-1.4)), ("the house's room", (x+1., y)), ("the bed's side", (x+2., y+.3))]
    for n, g in goals:
        d = np.hypot(W[:, 0]-g[0], W[:, 1]-g[1])
        k = int(d.argmin())
        ok = d[k] < .45
        print(f"  walk to {n}: nearest {d[k]:.2f} m at {W[k, 2]:.2f}", "" if ok else "NOT REACHED")
        if not ok:
            faults.append(n)
    t = {k: P[k].count for k, *_ in cave.placed()}
    print(" ", t, sum(t.values()))
    if max(t.values()) > 40000 or sum(t.values()) > 135000:
        faults.append("cost")
    print("FAULTS: "+", ".join(faults) if faults else "no faults")
    return faults


if __name__ == "__main__":
    sys.exit(bool(main()))
