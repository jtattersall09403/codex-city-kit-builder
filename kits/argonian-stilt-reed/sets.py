"""The peoples' furnishing set: furnish.json read, and laid into a room by group, so that a hundred rooms are furnished from it and no two are alike.

    import sets
    sets.lay(r, 'cook', RIVER, seed=4, hearth='hearth')            # r is a room.Room; the word on the right is what stands there already
    sets.lay(r, 'sleep', RIVER, seed=4, bed='berth-1')
    sets.lay(r, 'store', RIVER, seed=4, wall='n', zone='A', along=.2)
    sets.built(RIVER, 'seat', seed=2)                              # which of gear.py's own pieces this people sits on, sleeps on, eats at

A group is a handful of things that belong together: what is there, how many of its extras, which of each, the loose things and the words of why. The seed chooses among them. The furnishing
check (kits/core/furnish/check.py) is still run on the room: a group says what stands by what, never where."""
import json
import random
from pathlib import Path

SET = json.loads((Path(__file__).resolve().parent/"furnish.json").read_text(encoding="utf-8"))


def people(who):
    return SET["peoples"][who if isinstance(who, str) else who.id]


def of(v, who, R):
    """One choice out of a list, or out of this people's own list where the set has one."""
    if isinstance(v, dict):
        k = who if isinstance(who, str) else who.id
        v = v.get(k, v.get("any"))
    return R.choice(v) if isinstance(v, list) else v


def rows(group, who, seed=0, **at):
    """The rows a group comes to for this people and seed: [(kind, row)], its anchors filled in from `at`."""
    G, R, out = SET["groups"][group], random.Random(f"{group}|{who if isinstance(who, str) else who.id}|{seed}"), []
    tag = at.pop("tag", f"{group}-{seed}")
    things = [t for t in G["things"] if t.get("always")]
    extra = [t for t in G["things"] if not t.get("always")]
    lo, hi = G.get("extras", [1, len(extra)])
    things += R.sample(extra, min(len(extra), R.randint(lo, hi)))
    here = {}
    for t in things:
        piece = of(t["piece"], who, R)
        if piece is None:
            continue
        here[t["id"]] = f"{tag}-{t['id']}"
        put = {}
        for k, v in t["put"].items():
            if isinstance(v, str) and v.startswith("$"):
                v = here.get(v[1:]) or at.get(v[1:])
                if v is None:
                    put = None
                    break
            put[k] = f"zone:{v}" if k == "in" else round(at.get("along", .5)+v, 3) if k == "along" else v
        if put is None:
            here.pop(t["id"])
            continue
        out.append(("held", dict(id=here[t["id"]], piece=piece, role=t["role"], put=put, why=of(t["why"], who, R), **{k: v for k, v in t.items() if k in ("contents", "lock")})))
    for g in G.get("goods", []):
        on = here.get(g["on"][1:]) or at.get(g["on"][1:])
        if on:
            pool = g["items"].get(who if isinstance(who, str) else who.id, g["items"]["any"]) if isinstance(g["items"], dict) else g["items"]
            n = min(len(pool), R.randint(*g.get("count", [2, 4])))
            got = R.sample(pool, n)
            out.append(("goods", dict(id=f"{on}-goods-{seed}", put=dict(on=on), kind=g["kind"], items=got, why=", ".join(q.split("#")[0] for q in got), amount=R.choice(g.get("amount", ["some"])))))
    return out


def lay(r, group, who, seed=0, **at):
    for kind, row in rows(group, who, seed, **at):
        (r.held if kind == "held" else r.goods)(**row)


def built(who, use, seed=0):
    """(function of gear.py, its arguments) for what this people makes itself: seat, table, bed, wall, work, lamp."""
    v = people(who)["makes"][use]
    return v[seed % len(v)]


def fresh(group, who, n=100):
    """How many different rooms a group gives in n seeds."""
    return len({json.dumps([{k: v for k, v in q.items() if k != "id"} for _, q in rows(group, who, s, tag="x", hearth="h", bed="b", table="t", wall="n", zone="A", counter="c", bench="w")], sort_keys=True) for s in range(n)})
