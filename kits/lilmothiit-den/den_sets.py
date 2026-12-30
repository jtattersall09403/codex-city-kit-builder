"""The furnishing sets of furnish.json as rows for a room's furnish.json.

    rows, built, takes = den_sets.group("hearth-ring", "a", "a herder", tops=dict(shelf=["shelf-0"], niche=["niche-0", "niche-1"], built=["bench-a"]))
    python kits/lilmothiit-den/den_sets.py      every word is one the table or held.json has; exit 1 while one is not

rows: pieces with their relations and goods, ids led by the prefix. The first piece still needs its place (`put`). built: the kit's own functions to call for the group. takes: what of items.json to hang (den_room.hang).
tops: the ids of the shelves, niches and benches that the room holds; goods for them are dealt out in turn, and left out where there is none."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = HERE.parents[1]/"kits/core/furnish"
SETS = json.loads((HERE/"furnish.json").read_text(encoding="utf-8"))["peoples"]


def held():
    out = {}
    for k, v in json.loads((CORE/"held.json").read_text(encoding="utf-8"))["things"].items():
        out.setdefault(v["name"].lower(), []).append(k)
    return {n: min(v, key=lambda k: (not k.startswith("Skyrim.esm"), k)) for n, v in out.items()}


def group(name, prefix, user, people=None, tops=()):
    """Rows, built, takes of one group."""
    G = next(q["groups"][name] for p, q in SETS.items() if name in q["groups"] and people in (None, p))
    H, tops, ids = held(), {k: list(v) for k, v in dict(tops).items()}, {q["id"] for q in G["pieces"]}
    rows = [dict(q, id=f"{prefix}-{q['id']}", user=user, put={k: f"{prefix}-{v}" if k == "at" else v for k, v in q["put"].items()}) for q in G["pieces"]]
    for i, q in enumerate(G["goods"]):
        on = q["on"]
        if on in ids:
            tops_ = [f"{prefix}-{on}"]
        else:
            free = tops.get(on.partition(":")[0], [])
            tops_ = [free.pop(0)] if free else []
        rows += [dict(id=f"{prefix}-g{i}", role="goods", put={"on": t}, goods=q["goods"], owner=user, amount=q["amount"], items=[H[n] for n in q["items"]], why=q["why"]) for t in tops_]
    return rows, G["built"], G["takes"]


def faults():
    T, H = json.loads((CORE/"table.json").read_text(encoding="utf-8"))["pieces"], held()
    new = {r["model"].removeprefix("ARGLm") for r in json.loads((HERE/"items.json").read_text(encoding="utf-8"))}
    out = []
    for p, q in SETS.items():
        for n, G in q["groups"].items():
            out += [f"{n}: the table has no {r['piece']}" for r in G["pieces"] if r["piece"] not in T]
            out += [f"{n}: no held thing is called {i}" for r in G["goods"] for i in r["items"] if i not in H]
            out += [f"{n}: items.json has no {t}" for t in G["takes"] if t not in new]
    return out


if __name__ == "__main__":
    bad = faults()
    print("\n".join(bad) or f"{sum(len(q['groups']) for q in SETS.values())} groups, every word known")
    sys.exit(bool(bad))
