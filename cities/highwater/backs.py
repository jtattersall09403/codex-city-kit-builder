"""python cities/highwater/backs.py     Every face whose back a walker can see: in the game such a face is not there. Outside, then the cavern and its house."""
import math
from collections import Counter

import numpy as np

import below
import cave
import models
import plan
import views
from outline import turned
from lite import faces


def look(refs, eyes, name, skip=("HigMoss",), ground=None):
    P = models.pieces()
    T, of = [], []
    for k, x, y, a, z in refs:
        for mat, rows in P[k].parts.items():
            if mat not in skip:
                q = turned(np.concatenate([r[0] for r in rows]), x, y, a, z)
                T.append(q)
                of += [(k, mat)]*len(q)
    if ground is not None:          # what is under the ground is hidden by it
        T.append(ground)
        of += [("ground", "")]*len(ground)
    T = np.concatenate(T)
    bad = faces.backs(T, np.array(eyes, float))
    area = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2
    C = Counter()
    for i in bad:
        C[of[i]] += area[i]
    print(name, len(T), "faces,", len(eyes), "eyes,", len(bad), "seen from behind:", {k: round(float(v), 2) for k, v in C.most_common(8)})
    seen = Counter()
    for i in sorted(bad, key=lambda i: -area[i]):
        seen[of[i]] += 1
        if seen[of[i]] > 2:
            continue
        print("  ", of[i], T[i].mean(0).round(2), round(float(area[i]), 3), "from", np.round(eyes[bad[i]], 1))
    return [f"{name} {k[0]} {k[1]}: {v:.1f} m2 turned about" for k, v in C.items() if v > 4]        # slivers at a seam are none; a piece inside out is


def main():
    E = [v[0] for v in views.VIEWS.values()]
    for n, (x, y) in __import__("leaves").AT.items():       # round about under every leaf
        for a in range(0, 360, 90):
            p = x+6*math.cos(math.radians(a+20*n)), y+6*math.sin(math.radians(a+20*n))
            if math.hypot(p[0]-9, p[1]-13.5) > 4:       # not inside the hole's own shell
                E.append((*p, max(plan.ground(*p), -.8)+1.65))
    n = look([(k, x, y, a, z) for k, x, y, a, z, _ in plan.site()], E, "outside:", ground=plan.land())
    E = [v[0] for k, v in below.VIEWS.items() if k not in ("plan", "roof")]
    dry = len(E)
    for x, y, d, how in cave.PADS:                          # a swimmer: under each leaf and beside it, looking up
        E += [p for p in ((x, y+.3, -1.3), (x+d*.8, y, -.9)) if p[2] > float(cave.bed(*p[:2]))+.4]
    for x in range(-24, 27, 6):                             # and about the lake, near its floor, and with his head out
        for y in range(-15, 16, 6):
            if math.hypot(x, y) < .8*float(cave.edge(math.atan2(y, x))) and all(math.hypot(x-p[0], y-p[1]) > 2.5 for p in cave.PILLARS):
                E += [(x, y, z) for z in (max(float(cave.bed(x, y))+.5, -3.), .36) if z > float(cave.bed(x, y))+.4]
    E = [e for e in E if all(math.hypot(e[0]-x, e[1]-y) > 1.5*max(r) for x, y, _, r, _ in cave.SHORE)]       # none stands inside a block
    for x, y in ((-30.5, 5.), (-29.5, 7.5), (-28., -5.), (-26., 4.)):       # and who walks the beach to its ends
        E.append((x, y, float(cave.bed(x, y))+1.65))
    print(dry, "dry eyes and", len(E)-dry, "of a swimmer and on the beach")
    n += look([(k, at[0], at[1], a, at[2]) for k, at, a in cave.placed()], E, "below:")
    print("FAULTS: "+"; ".join(n) if n else "no faults")
    return n


if __name__ == "__main__":
    raise SystemExit(bool(main()))
