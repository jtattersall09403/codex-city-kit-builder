"""Rooms furnished from the lane's furnishing sets, so that a hundred of them come out alike in taste and no two the same.

    rows = Dress("root-folk", seed=4).group("sleep", berth="bed-1", who="the trapper") + ...

kits/<kit>/furnish.json holds, for each people, `groups`: the rows of furnish.json that belong together, with $words for what a room says of itself, and
`loose`: the small held things of each trade by name. `@bow:3` in `items` takes three of them, other ones for another seed. A book is named by its whole title in kits/core/furnish/books.jsonl. `kinds` says which groups a
kind of room has. Every row is checked and placed by kits/core/furnish/check.py, as ever.
"""
import json
import re
from pathlib import Path

import numpy as np

KITS = Path(__file__).resolve().parents[1]
HELD = json.loads((KITS/"core/furnish/held.json").read_text())
HELD = HELD.get("things", HELD) if isinstance(HELD, dict) else HELD


BOOKS = {r["title"]: r["id"] for r in map(json.loads, (KITS/"core/furnish/books.jsonl").read_text().splitlines())}


def ids(name):
    if name in BOOKS:          # a real book, by its whole title
        return [BOOKS[name]]
    q = [i for i, r in HELD.items() if r["name"] == name] or [i for i, r in HELD.items() if name in r["name"]]
    if not q:
        raise KeyError(f"no held loose thing is called {name}: python tools/furnished.py held")
    return q


class Dress:
    def __init__(s, people, seed=1):
        s.g, s.groups, s.loose, s.kinds = np.random.default_rng(seed), {}, {}, {}
        for f in sorted(KITS.glob("*/furnish.json")):
            d = json.loads(f.read_text())
            for p, q in d.get("peoples", {}).items():
                s.loose.update(q["loose"])
                if p == people:
                    s.groups.update(q["groups"])
                    s.kinds.update(q["kinds"])
        s.n, s.used = {}, set()

    def items(s, L):
        out = []
        for q in L:
            m = re.fullmatch(r"@([\w -]+?)(?::(\d+))?", q)
            if m:
                pool = s.loose[m[1]]
                fresh, k = [p for p in pool if p not in s.used], min(int(m[2] or 1), len(pool))
                take = [fresh[i] for i in sorted(s.g.choice(len(fresh), min(k, len(fresh)), replace=False))] if fresh else []
                rest = [p for p in pool if p not in take]          # a second bench of the same trade is as full as the first
                take += [rest[i] for i in sorted(s.g.choice(len(rest), k-len(take), replace=False))]
                s.used.update(take)
                out += [i for t in take for i in ids(t)[:1]]
            else:
                out += ids(q)[:1]
        return list(dict.fromkeys(out))

    def group(s, name, **k):
        """The rows of one group. k: what its $words are; tag= keeps two of one group apart; without= leaves rows out by id."""
        s.n[name] = s.n.get(name, 0)+1
        tag = k.pop("tag", "" if s.n[name] == 1 else str(s.n[name]))
        without = k.pop("without", ())
        rows = []
        for r in s.groups[name]:
            if r["id"] in without:
                continue
            r = json.loads(json.dumps(r))
            own = {q["id"] for q in s.groups[name]}

            def say(v):
                if isinstance(v, list):
                    return [say(b) for b in v]
                return re.sub(r"\$(\w+)", lambda m: str(k.get(m[1], m[0])), v) if isinstance(v, str) else v

            def put(v):
                if isinstance(v, dict):
                    return {a: put(b) for a, b in v.items()}
                if isinstance(v, list):
                    return [put(b) for b in v]
                if isinstance(v, str):
                    if v.startswith("$") and v[1:] in k and " " not in v:
                        return k[v[1:]]
                    if v in own:
                        return v+tag
                    return re.sub(r"\$(\w+)", lambda m: str(k.get(m[1], m[0])), v)
                return v
            q = {a: (put(b) if a in ("id", "put") else json.loads(json.dumps(b), object_hook=None) if not isinstance(b, (str, list)) else say(b)) for a, b in r.items()}
            if isinstance(q.get("piece"), list):
                q["piece"] = q["piece"][int(s.g.integers(len(q["piece"])))]
            if isinstance(q.get("why"), list):
                q["why"] = q["why"][int(s.g.integers(len(q["why"])))]
            if "items" in q:
                q["items"] = s.items(r["items"])
            bad = re.findall(r"\$\w+", json.dumps(q))
            if bad:
                raise KeyError(f"{name}: say what {bad} is")
            rows.append(q)
        return rows
