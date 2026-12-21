"""Read-only handoff from finish_items to the Thorn place shard. Scope: House Ulvarys."""
import argparse
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .finish_items import ROOT, digest, require
else:
    from finish_items import ROOT, digest, require

ROOM = "HomeThorn_Ulvarys"
GOLD = "Skyrim.esm:00000F"
PILOT = {"letters": "correspondence", "gold": "cash"}


def unique(rows, field, value):
    found = [r for r in rows if r[field] == value]
    require(len(found) == 1, f"expected one {field}={value}, found {len(found)}")
    return found[0]


def form(value):
    require(isinstance(value, str) and re.fullmatch(r".+\.(?:es[mpl]):[0-9a-f]{6}", value, re.I)
            and not value.endswith(":000000"), f"need plugin and local form key, got {value!r}")
    return value


def handoff(review):
    manifest = json.loads((ROOT / "cities/thorn/items.json").read_text())
    require(review["place"] == "thorn" and review["source"] == digest(manifest), "stale or foreign receipt")
    batch = unique(review["spaces"], "space", ROOM)
    targets = {}
    for tid, asset in PILOT.items():
        t = unique(manifest["spaces"][ROOM]["things"], "id", tid)
        spec = manifest["assets"][asset]
        require(t["asset"] == asset and spec["type"] == "CONT" and spec["use"] == "open"
                and t["owner"] == "House Ulvarys", f"revisit {tid} contract")
        binding = unique(batch["bindings"], "id", tid)
        # Game layout.ref_id(name, tid), including unchanged refs absent from ops.
        token = f"{ROOM}#kit-thorn-{ROOM}/{tid}".encode()
        rid = "LAY" + hashlib.sha1(token).hexdigest()[:10].upper() + "PLACE"
        require(binding == dict(t, ref=rid), f"{tid}: wrong layout binding")
        unique(batch["bindings"], "ref", rid)
        base = form(review["assets"][asset]["base"])
        targets[tid] = dict(space=ROOM, ref=rid, source_base=base, owner=t["owner"],
                            gold=400 if tid == "gold" else 0, obligation=t["after"])
    require(len({t["source_base"].lower() for t in targets.values()}) == 2, "same base for chest and strongbox")
    return targets


def audit(targets, plan, owner, letters):
    """Trace the source CONT through the stock copy to one active in-room REFR."""
    require(plan["place_id"] == "thorn" and plan.get("stock"), "missing Thorn stock plan")
    form(owner)
    require(letters and len(set(k.lower() for k in letters)) == len(letters)
            and all(form(k).lower() != GOLD.lower() for k in letters), "need distinct reviewed letter forms")
    expected = {"letters": {k: 1 for k in letters}, "gold": {GOLD: 400}}
    for tid, target in targets.items():
        ref = unique(plan["refs"], "id", target["ref"])
        require(ref["space"] == ROOM and ref["kind"] == "container" and not ref.get("src")
                and not ref.get("disabled") and not ref.get("removed"), f"{tid}: expected active kit container")
        require(ref.get("owner") == owner, f"{tid}: wrong owner")
        fk, base = form(ref["fk"]), form(ref["base"])
        unique(plan["refs"], "fk", fk)
        unique(plan["refs"], "base", base)
        copies = plan["stock"]["containers"]
        c = unique(copies, "ref", fk)
        require(unique(copies, "fk", base) is c and c["row"] is True and c["from"] == target["source_base"]
                and ref["stock_base_from"] == c["from"] and base.lower() != c["from"].lower(), f"{tid}: wrong source or stock copy")
        got = {}
        for entry in c["items"]:
            key, n = entry["item"], entry["count"]
            require(type(n) is int and n > 0 and key not in got, f"{tid}: duplicate or invalid item")
            got[key] = n
        require(got == expected[tid], f"{tid}: expected {expected[tid]}, found {got}")
        target.update(placed=fk, stock_base=base, owner_form=owner, contents=got, lock=ref.get("lock"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--owner")
    parser.add_argument("--letter", action="append")
    a = parser.parse_args()
    targets = handoff(json.loads(a.review.read_text()))
    if a.plan:
        audit(targets, json.loads(a.plan.read_text()), a.owner, a.letter)
    elif a.owner or a.letter:
        parser.error("supply --plan to audit owner and contents")
    print(json.dumps(dict(status="plan checked, runtime outstanding" if a.plan else "requirements only",
                          containers=targets), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, TypeError) as exc:
        raise SystemExit(f"container-stock: {exc}")
