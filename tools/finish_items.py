"""Stage a city's native and loose references with the game checkout's measured layout solver.

Run from skyrim-argonia using its Python. Never writes to the place, session or load order.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"[A-Za-z0-9_-]+")
USE = {"sleep": "FURN", "sit": "FURN", "craft": "FURN", "open": "CONT",
       "activate": "ACTI", "harvest": "FLOR"}
GOODS = set("MISC ALCH INGR BOOK WEAP ARMO AMMO KEYM SCRL SLGM".split())


def require(test, why):
    if not test:
        raise ValueError(why)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def validate(doc, place, solver):
    require(doc["schema"] == 1 and doc["place"] == place and doc["spaces"], "wrong or empty plan")
    for room, space in doc["spaces"].items():
        require(NAME.fullmatch(room) and space["things"], f"invalid space {room}")
        if room == "exterior":
            x, y, X, Y = space["box"]
            require(all(map(math.isfinite, (x, y, X, Y))) and x < X and y < Y, "bad exterior survey")
        ids = set()
        for thing in space["things"]:
            key = thing["id"]
            require(NAME.fullmatch(key) and key not in ids, f"{room}: invalid or duplicate {key}")
            ids.add(key)
            require(thing.get("why") and thing.get("owner"), f"{key}: missing use or custody")
            require(sum(bool(thing.get(k)) for k in solver.RELATIONS) == 1, f"{key}: give one relation")
            # Only explicit authored pieces. No inferred extras, typed positions or optional omissions.
            require(not set(thing).intersection(("pos", "rot", "extent", "base", "like", "optional", "kind")),
                    f"{key}: unbound relation required")
            spec = doc["assets"][thing["asset"]]
            require(spec["type"] == USE.get(spec["use"]) if spec["use"] in USE else
                    spec["use"] == "take" and spec["type"] in GOODS, f"{key}: record type")
            require(spec["words"] and all(isinstance(w, str) and w.strip() for w in spec["words"]), key)
            if spec["use"] == "craft":
                require(spec.get("keyword"), f"{key}: specify workbench keyword")
            if thing.get("on") == "room":
                require(all(k in thing for k in ("height", "near", "support_z_m")), f"{key}: missing support")
            passed = solver.to_thing(dict(thing, base="binding"))
            require(not (set(thing) - set(passed) - {"asset", "owner", "why", "after", "support_z_m"}),
                    f"{key}: unsupported fields in request")
        roles = Counter(t["fills"] for t in space["things"] if t.get("fills"))
        require(max(roles.values(), default=0) <= 1, f"{room}: duplicate reservation")


def matches(row, spec):
    return (row.get("type") == spec["type"] and row.get("model") and row.get("has_model", True)
            and not row.get("nordic") and
            (not spec.get("keyword") or spec["keyword"] in (row.get("keywords") or [])))


def discover(doc, catalogue, pieces):
    """Find local options once. Never auto-select a record by text, dimensions or popularity."""
    result = {}
    for asset, spec in doc["assets"].items():
        options = []
        for key, row in catalogue.items():
            if not matches(row, spec):
                continue
            words = " ".join(str(row.get(i) or "") for i in ("edid", "name", "model")).lower()
            if not all(w.lower() in words for w in spec["words"]):
                continue
            hint = pieces.get(key, {})
            options.append(dict(base=key, edid=row.get("edid"), plugin=row.get("plugin"),
                                model=row["model"], record=digest(row), seen=hint.get("seen", 0),
                                approximate_m=hint.get("size"), typical_front=hint.get("front")))
        result[asset] = sorted(options, key=lambda x: (-x["seen"], x["base"]))
    return result


def bind(doc, locks, catalogue, markers):
    require(set(locks) == set(doc["assets"]), "select exactly one reviewed record per asset")
    for key, spec in doc["assets"].items():
        choice = locks[key]
        row = catalogue[choice["base"]]
        require(matches(row, spec) and digest(row) == choice["record"], f"{key}: stale or wrong record")
        if spec["use"] in ("sit", "sleep"):
            kind = {"sit": 1, "sleep": 2}[spec["use"]]
            n = sum(m[4] == kind for m in markers(row["model"]))
            require(n >= spec.get("places", 1) and n > 0, f"{key}: missing furniture markers")
    result = {}
    for room, space in doc["spaces"].items():
        items = []
        for t in space["things"]:
            entry = {k: v for k, v in t.items() if k not in ("asset", "owner", "after", "support_z_m")}
            entry["base"] = locks[t["asset"]]["base"]
            items.append(entry)
        result[room] = dict(name=f"kit-{doc['place']}-{room}", things=items,
                            **{k: space[k] for k in ("box", "points", "keep_free") if k in space})
    return result


def review(full, ops, room, request, solver):
    require(full["verdict"] == "clear" and full["walking"]["status"] == "every station reached"
            and not any(full[k] for k in ("left_out", "overlaps", "users_blocked", "unread"))
            and not full["walking"]["issues"] and full["walking"].get("stations",0) > 0, f"{room}: blocked or incomplete")
    tag = room + "#" + request["name"]
    refs = {solver.ref_id(tag, t["id"]): t["base"] for t in request["things"]}
    require(Counter(t["id"] for t in request["things"]) == Counter(t["id"] for t in full["things"])
            and all(t["result"] == "PLACED" for t in full["things"]), f"{room}: missing pieces")
    added = set()
    for op in ops:
        require(op["op"] == "ref.add" and op["space"] == room, f"{room}: manual reconciliation required")
        r = op["ref"]
        require(r["id"] not in added and r["layout"] == request["name"] and refs[r["id"]] == r["base"],
                f"{room}: unexpected edit")
        added.add(r["id"])
    require(len(added) + full["unchanged"] == len(refs), f"{room}: edit count mismatch")


def stage(doc, locks, solver, output, session, room_file):
    """One solve per whole space, serial for memory. Publish only complete batches."""
    place = doc["place"]
    catalogue = session.catalogue()
    session.verify(locks, catalogue)
    inputs = bind(doc, locks, catalogue, session.markers)
    before = digest(solver.session_ops(place))
    require(not (output / "review.json").exists(), "use a fresh run folder")
    batch = []
    for room, request in inputs.items():
        if room != "exterior":
            shell = room_file(place, room)
            require(shell is not None, f"{room}: kit room not staged")
            roles = Counter(r["role"] for r in json.loads((shell / "room.json").read_text()).get("reserves", []))
            for t in request["things"]:
                if "fills" in t:
                    require(roles[t["fills"]] == 1, f"{room}: missing or ambiguous {t['fills']}")
        else:
            require((solver.kit_site(place) or {}).get("dir"), "exterior survey not registered")
        target = output / room
        target.mkdir()
        write(target / "layout.json", request)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            full = solver.check(place, room, request, d)
            full.pop("ops", None)
            if (d / "plan.png").exists():
                (target / "plan.png").write_bytes((d / "plan.png").read_bytes())
            full["plan"] = "plan.png"
            write(target / "solved.json", full)
            ops = json.loads((d / "ops.json").read_text())
            review(full, ops, room, request, solver)
            for t in request["things"]:
                if t.get("on") == "room":
                    require("height" in t and "near" in t, f"{room}: provide a measured support")
                    hit = next(r for r in full["things"] if r["id"] == t["id"])
                    src = next(r for r in doc["spaces"][room]["things"] if r["id"] == t["id"])
                    z = src["support_z_m"]
                    require(math.isfinite(z) and abs(hit["position"][2] - z) <= 0.012,
                            f"{room}: wrong shelf for {t['id']}")
        requirements = doc["spaces"][room]["things"]
        batch.append(dict(space=room, ops=ops, bindings=[
            dict(ref=solver.ref_id(room+"#"+request["name"], t["id"]), **t) for t in requirements]))
    require(before == digest(solver.session_ops(place)), "studio changed during solve")
    receipt = dict(place=place, scope=doc["scope"], session=before, source=digest(doc), assets=locks,
                   status="geometry only, review before use", spaces=batch)
    pending = output / "pending.json"
    write(pending, receipt)
    pending.replace(output / "review.json")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("place")
    p.add_argument("--manifest", type=Path)
    p.add_argument("--bindings", type=Path)
    p.add_argument("--discover", action="store_true")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    require(NAME.fullmatch(a.place), "invalid place")
    city = ROOT / "cities" / a.place
    doc = json.loads((a.manifest or city / "items.json").read_text())
    game = Path.cwd()
    require((game / "tools/places/layout.py").exists(), "run from the game repo root")
    os.environ["ARGONIA_KIT"] = str(ROOT)
    sys.path.insert(0, str(game))
    from tools.places import layout, kit_intake
    validate(doc, a.place, layout)
    out = a.out or Path(tempfile.mkdtemp(prefix="finish-" + a.place + "-"))
    if a.out:
        out.mkdir(parents=True, exist_ok=False)
    print(out)
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock("places layout " + a.place + " finish-items"):
        from tools.places import draft_bundle, furniture_kit, use_space
        from types import SimpleNamespace
        cache = furniture_kit.OUT / "pieces.json"
        bindings = a.bindings or city / "bindings.json"
        if not draft_bundle.catalogue():
            raise ValueError("build the game catalogue first, no records found")
        if a.discover or not bindings.exists():
            options = discover(doc, draft_bundle.catalogue(), json.loads(cache.read_text()) if cache.exists() else {})
            write(out / "choices.json", options)
            print("Review local records and save the chosen rows by asset in the bindings file.")
            return 0 if a.discover and all(options.values()) else 2
        try:
            from tools.places import kit_bindings
        except ImportError as exc:
            raise ValueError("install the game-side tools.places.kit_bindings module before staging") from exc
        session = SimpleNamespace(catalogue=draft_bundle.catalogue, markers=use_space.markers,
                                  verify=kit_bindings.verify)
        stage(doc, json.loads(bindings.read_text()), layout, out, session, kit_intake.room_dir)
        print("Review staged geometry, ownership and activation in", out / "review.json")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError, TypeError) as e:
        raise SystemExit(f"finish-items: {e}")
