"""One room's furnishing drawn from a people's set (furnish.json): which groups stand in it, how many of each thing, and what lies on them.

    import sets
    R = sets.room('three-waters', 'home', 'uluo/third-house')       # the same name gives the same room; another name another
    for q in R['groups']: q['group'], q['rows']                      # a row: made or piece, count, lot, items (ids), amount, stands

It says what and how much. Where each stands is worked out from the room's own free floor (kits/core/furnish/put.py `against`, `at`, `fills`), the bed and
the bench first, stores last. `python kits/woven-reed/sets.py` shows how unlike a hundred rooms of each kind come out."""
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
_S = {}


def sets():
    if not _S:
        for kit in ("woven-reed", "floating"):
            d = json.loads((ROOT/"kits"/kit/"furnish.json").read_text())
            for n, p in d["peoples"].items():
                _S[n] = dict(p, groups=d["groups"], lots=d["lots"])
    return _S


def room(people, kind, name):
    p = sets()[people]
    r = p["rooms"][kind]
    g = np.random.default_rng(int(hashlib.sha1(f"{people}/{kind}/{name}".encode()).hexdigest()[:12], 16))
    n = int(g.integers(r["of"][0], r["of"][1]+1))
    pick = [*r["always"], *[str(q) for q in g.permutation(r["choose"])[:n]]]
    out = []
    for q in pick:
        rows = []
        for row in p["groups"][q]["rows"]:
            row = dict(row)
            if row.pop("some", 1.) < g.random():
                continue
            for k in ("piece", "lot"):
                if isinstance(row.get(k), list):
                    row[k] = str(g.choice(row[k]))
            if isinstance(row.get("what"), list):           # one word for a line or a blanket, two or three for a rail
                k = int(g.integers(2, 4)) if row["made"].endswith("pegs") else 1
                row["what"] = [str(q) for q in g.permutation(row["what"])[:k]]
            if isinstance(row.get("count"), list):
                row["count"] = int(g.integers(row["count"][0], row["count"][1]+1))
            if isinstance(row.get("age"), list):
                row["age"] = round(float(g.uniform(*row["age"])), 2)
            if "lot" in row:
                L = p["lots"][row["lot"]]
                row["items"] = [L[i]["id"] for i in g.permutation(len(L))[:max(2, int(g.integers(3, 5)))]]
            row["turn"] = round(float(g.uniform(-.12, .12)), 2)          # nothing stands quite square
            rows.append(row)
        out.append(dict(group=q, stands=p["groups"][q].get("stands"), rows=rows))
    return dict(people=people, kind=kind, colours=p["colours"], habits=p["habits"], never=p["never"], groups=out)


if __name__ == "__main__":
    for n, p in sets().items():
        for k in p["rooms"]:
            R = [room(n, k, i)["groups"] for i in range(100)]
            strip = lambda q: json.dumps([[x["group"], [{a: b for a, b in r.items() if a not in ("turn", "stands")} for r in x["rows"]]] for x in q], sort_keys=True)
            print(f"{n:14}{k:16}{len({strip(q) for q in R}):4} unlike rooms in 100, {len({tuple(sorted(x['group'] for x in q)) for q in R}):3} unlike arrangements")
