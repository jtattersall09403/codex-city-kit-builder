"""The furnishing sets of the wild country's peoples, as groups that a room calls. The sets themselves are furnish.json.

    import households as F
    F.lay(s, "mine-burners", "sleep", "bed-1", seed="GlassHome", bed="zone:B", wall="w", along=.3)      # rows added to s.things
    F.things("sarpa", "keepsakes", 5, seed)                                                             # ids from a pool, never the same handful twice

A group's rows carry $names that the call fills: `wall`, `in`, `along`, `on`, `at`, a reserve's id. A row of goods names a pool and how many to take from it. The seed picks them, so two rooms of one
people share their habits and nothing else. `python kits/wild-deep/households.py` checks every id and every piece against what is held."""
import copy
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETS = json.loads((HERE/"furnish.json").read_text(encoding="utf-8"))


def things(people, pool, n, seed):
    P = list(SETS["peoples"][people]["pools"].get(pool) or SETS["common"][pool])
    random.Random(f"{people} {pool} {seed}").shuffle(P)
    return [SETS["things"][k] for k in P[:n]]


def _fill(v, k):
    if isinstance(v, str) and v.startswith("$"):
        return k.get(v[1:])
    if isinstance(v, dict):
        return {a: q for a, b in v.items() if (q := _fill(b, k)) is not None}
    return [_fill(q, k) for q in v] if isinstance(v, list) else v


def lay(space, people, group, id, seed="", only=None, **k):
    """Adds a group's rows to space.things, every id with `id` before it. only: these rows of it and no others."""
    G = SETS["peoples"][people]["groups"].get(group) or SETS["groups"][group]
    names = {r["id"] for r in G["rows"]}
    for r in G["rows"]:
        if only and r["id"] not in only or r["id"] in (k.get("without") or ()):
            continue
        r = copy.deepcopy(r)
        pool, take = r.pop("pool", None), r.pop("take", 4)
        r = _fill(r, {"owner": people, "user": people, **k})
        for w in ("on", "at", "beside", "over"):
            if r["put"].get(w) in names:
                r["put"][w] = f"{id}-{r['put'][w]}"
        if isinstance(r.get("piece"), list):
            r["piece"] = random.Random(f"{seed} {id} {r['id']}").choice(r["piece"])
        if pool:
            r["items"] = things(people, pool, take, f"{seed} {id}")
            r["role"] = "goods"
        r["id"] = f"{id}-{r['id']}"
        space.things.append(r)


def main():
    root = HERE.parents[1]
    held = json.loads((root/"kits/core/furnish/held.json").read_text())["things"]
    table = json.loads((root/"kits/core/furnish/table.json").read_text())["pieces"]
    bad = [f"{k}: {v} is not held" for k, v in SETS["things"].items() if v not in held]
    for p, S in [*SETS["peoples"].items(), ("common", dict(pools=SETS["common"], groups=SETS["groups"]))]:
        for n, P in S["pools"].items():
            bad += [f"{p}.{n}: no thing called {q}" for q in P if q not in SETS["things"]]
        for n, G in S["groups"].items():
            for r in G["rows"]:
                for q in (r["piece"] if isinstance(r.get("piece"), list) else [r["piece"]] if "piece" in r else []):
                    if q not in table:
                        bad.append(f"{p}.{n}.{r['id']}: no piece {q}")
                if "pool" in r and not r["pool"].startswith("$") and r["pool"] not in S["pools"] and r["pool"] not in SETS["common"]:
                    bad.append(f"{p}.{n}.{r['id']}: no pool {r['pool']}")
    print("\n".join(bad) or f"{len(SETS['things'])} things, {sum(len(S['groups']) for S in SETS['peoples'].values())+len(SETS['groups'])} groups: all held")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
