"""python cities/ysan/green.py     What grows at Ysan: draft/plants.json, rows for the game's own plants (kits/core/lite/plants.py). Salt ground: low clumps and stiff leaves along the tide's edge and where nobody treads, a few palms at the back. None on the haulway, a walk or the open middle."""
import json
import math
import random

import numpy as np

import foot
import haul
import models
import plan
from lite import plants
from stock import HERE

# middle, how far it reaches, how many, of what: chosen on the plan by hand
BEDS = [((-104, 40), 7, 7, ("palm", "leafy", "leafy", "shrub"), "behind the road, where the sand stops moving"), ((-100, 55), 6, 4, ("tallpalm", "palm"), "the first palms of the mainland"), ((-92, 47), 6, 5, ("leafy", "shrub", "palm"), "the back of the piles"),
        ((-72, 44), 5, 5, ("leafy", "leafy", "shrub"), "the north shore, above the tide"), ((-56, 37), 4, 4, ("leafy", "shrub"), "behind the great pile"), ((-104, -16), 7, 6, ("leafy", "palm", "shrub"), "the hollow south of the road"),
        ((-96, -34), 7, 6, ("leafy", "leafy", "shrub"), "the south shore, above the tide"), ((-103, -30), 5, 2, ("tallpalm",), "two palms by the south shore"), ((-79, -33), 4, 4, ("leafy", "shrub"), "in the lee of the tail"),
        ((-45, -39), 6, 6, ("leafy", "leafy", "shrub"), "the point before the giant's feet"), ((-66, -5), 6, 4, ("leafy", "leafy"), "at the giant's back, where rain runs off it"), ((-44, 14), 3, 2, ("leafy",), "between the piles and the shed"),
        ((-37, 24), 4, 4, ("leafy", "shrub"), "behind the shed"), ((-17, 23), 4, 4, ("leafy", "leafy", "shrub"), "behind the head, out of the wind"), ((-14, 5), 4, 3, ("leafy",), "beside the jetty's shore end"),
        ((-38, -18), 4, 3, ("leafy",), "on the shore, by the blocks set down there"), ((-88, 8), 4, 3, ("leafy", "shrub"), "inside the bend of the haulway"), ((-58, 11), 4, 3, ("leafy",), "beside the haulway")]
TALL = dict(leafy=(.66, 1.05), shrub=(.7, 1.3), palm=(1.3, 2.4), tallpalm=(8, 12))


def taken(G):
    """The ground that something stands on, in squares half a metre wide."""
    P, out = models.pieces(), set()
    for k, x, y, a, z, *_ in plan.seated():
        if k.startswith(("Jetty", "Arch")):
            continue
        T = np.concatenate([r[0].reshape(-1, 3, 3) for rows in P[k].parts.values() for r in rows])
        Q = np.concatenate([T.reshape(-1, 3), T.mean(1), (T[:, 0]+T[:, 1])/2, (T[:, 1]+T[:, 2])/2, (T[:, 2]+T[:, 0])/2])
        Q = Q[Q[:, 2]+z < 6.]
        c, s = math.cos(a), math.sin(a)
        out |= set(map(tuple, np.floor(np.stack([c*Q[:, 0]-s*Q[:, 1]+x, s*Q[:, 0]+c*Q[:, 1]+y], 1)*2).astype(int)))
    return np.array(sorted(out))/2+.25


def rows():
    G, R = plan.heights(), random.Random("ysan green")
    W, S = foot.ways(True), taken(G)
    H = np.concatenate([haul.line(r)[0] for r in haul.ROUTES.values()])
    out, at = [], []
    for (cx, cy), reach, n, kinds, why in BEDS:
        made = tries = 0
        while made < n and tries < 400:
            tries += 1
            a, d = R.uniform(0, math.tau), reach*R.random()**.6
            p = np.array([cx+d*math.cos(a), cy+d*math.sin(a)])
            k = kinds[made % len(kinds)]
            tall = round(R.uniform(*TALL[k]), 2)
            half = .5*plants.KINDS[k]["spread"]*tall*(.35 if k == "tallpalm" else 1.)
            z = plan.ground(G, *p)
            if z < .55 or np.hypot(*(S-p).T).min() < half+.15 or (np.hypot(*(W[:, :2]-p).T) < W[:, 2]+half).any() or np.hypot(*(H-p).T).min() < 1.7+half or any(math.dist(p, q) < .6*(half+h) for q, h in at):
                continue
            at.append((p, half))
            made += 1
            out.append(dict(id=f"ysan/plant-{len(out)+1:02d}", kind=k, at=plan.world(*p, z-.02), tall=tall, turn=round(R.uniform(0, math.tau), 2), why=why))
        if made < n:
            print(f"{why}: {made} of {n}")
    return out


if __name__ == "__main__":
    r = rows()
    bad = plants.faults(r, (), plants.UNITS)
    (HERE/"draft"/"plants.json").write_text("[\n"+",\n".join(json.dumps(q) for q in r)+"\n]\n")
    print(len(r), "plants,", len(bad), "faults", *bad[:5])
    raise SystemExit(bool(bad))
