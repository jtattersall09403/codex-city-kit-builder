"""Furnish a round or a long room as the Kothringi or the Chime-Keepers would, from furnish.json: no two seeds give the same room.

    rows = ko_furnish.dress("home", "chime-keepers", seed)                      what stands in it: a list of dicts, piece, role, why, where ("wall" or "floor"), and goods
    ko_furnish.stand_round(space, rows, r, keep=[(-90, 34), (20, 30)])          puts them in a round room of inside radius r, clear of the ways and fixed pieces in keep: (degrees, half width in degrees)
"""
import json
from pathlib import Path

import numpy as np

SET = json.loads(Path(__file__).with_name("furnish.json").read_text(encoding="utf-8"))


def dress(kind, people, seed=0):
    q, g = SET["rooms"][kind][people], np.random.default_rng([seed, len(kind), len(people)])
    out = [dict(piece=p, role=r, why=w, where="floor" if r == "table" else "wall", must=True) for p, r, w in q["must"]]
    for where in ("wall", "floor"):
        L = q[where]
        n = min(len(L), max(0, q["n"][where]+int(g.integers(-1, 2)))) if L else 0
        more = 1 if len(q["must"]) else 2                    # what opens wants room before it: one beside the main chest
        order = []
        for i in g.permutation(len(L)):
            if L[i][1] == "container":
                more -= 1
                if more < 0:
                    continue
            order.append(i)
        for i in order[:n]:
            out.append(dict(piece=L[i][0], role=L[i][1], why=L[i][2], where=where))
    tops = [dict(goods=q["tops"][i][0], why=q["tops"][i][1], items=q["tops"][i][2]) for i in g.permutation(len(q["tops"]))[:q["n"]["tops"]]]
    return out, tops


def stand_round(space, rows, r, keep=(), seed=0, owner="the household", hearth=(0., 0.)):
    """Along the wall in a turn that starts at random, large and small by turns with a hand between, and seats round the middle. space has by_wall and stand (cities/show-kothringi/site_.py)."""
    from site_ import SIZES
    g = np.random.default_rng(seed+5)
    free = np.ones(720, bool)
    A = np.arange(720)/2.
    for a, w in keep:
        free &= np.abs((A-a+180) % 360-180) > w
    wall = [q for q in rows if q["where"] == "wall"]
    wall.sort(key=lambda q: (q["role"] != "bed", -SIZES[q["piece"]][0]))
    t = keep[0][0]+180+float(g.choice((-1, 1))*g.uniform(62, 95)) if keep else float(g.uniform(0, 360))        # the table to one side of the hearth, never in the way in
    start, left = int(g.integers(720)), []
    for i, q in enumerate(wall):
        half = np.degrees(np.arcsin(min(.95, (SIZES[q["piece"]][0]/2+.10)/(r-SIZES[q["piece"]][1]))))
        if q["role"] == "bed":                               # across the fire from the table
            start = int(((t+180-24) % 360)*2)
        at = next((k for k in range(720) if all(free[(start+k+d) % 720] for d in range(-int(half*2), int(half*2)+1, 3))), None)
        if at is None:
            left.append(q["piece"])
            continue
        k = (start+at) % 720
        d = np.arange(-int(half*2)-1, int(half*2)+2)
        free[(k+d) % 720] = False
        start = (k+int(half*2)+int(g.integers(4, 26))) % 720
        extra = dict(owner=owner, contents="household", lock=int(g.integers(0, 3))) if q["role"] == "container" else dict(user=owner) if q["role"] == "bed" else {}
        q["id"] = f"w{i}"
        space.by_wall(q["id"], q["piece"], q["role"], r-.08, A[k], q["why"], must=q.get("must", False), **extra)
    seat = rug = 0
    for i, q in enumerate(q for q in rows if q["where"] == "floor"):
        q["id"] = f"f{i}"
        a, d = np.radians(t), r*.50
        if q["role"] == "seat":
            a, d = (np.radians(t+42), r*.46) if not seat else (np.radians(t+178), r*.40)
            seat += 1
        elif q["role"] == "dressing":
            rug += 1
            if rug > 1:                                     # one before the door is enough for a small floor
                continue
            a, d = np.radians(keep[0][0] if keep else t+180), r*.52
        elif q["role"] == "bed":
            a, d = np.radians(t+90*i), r*.5
        space.stand(q["id"], q["piece"], q["role"], hearth[0]+d*np.cos(a), hearth[1]+d*np.sin(a), float(np.degrees(a)+(-80 if q["role"] == "table" else 180)), q["why"], **(dict(user=owner) if q["role"] == "bed" else {}))
    return left
