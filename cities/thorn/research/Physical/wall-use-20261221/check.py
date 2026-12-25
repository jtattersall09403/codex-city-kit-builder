"""Check named wall briefs against the revised survey and native intake, without a build."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CITY = HERE.parents[2]


def load(path):
    data = (CITY / path).read_bytes()
    print(sha256(data).hexdigest(), path)
    return json.loads(data)


def require(ok, detail):
    if not ok:
        raise SystemExit(f"Reconcile wall directions: {detail}")


def index(rows, key):
    values = {row[key]: row for row in rows}
    require(len(values) == len(rows), f"duplicate {key}")
    return values


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="show room intent, family, host and reserves")
    args = parser.parse_args()
    plots = load("blocks/district.json")["plots"]
    require(load("plan.json")["district"] == "blocks/district.json", "unexpected district")
    authority = load("authority/assignments.json")
    records = index(authority["records"], "id")
    inventory = load("integration/native-inventory.json")
    require(authority["source"] == inventory["gameMain"], "different game sources")
    portals = index(inventory["portals"], "host")
    buildings = {k for k, r in records.items() if r["kind"] == "building"}
    require(set(portals) == buildings | {"GatePier"}, "portal and building hosts")
    named = {h: p["intendedRoom"] for h, p in portals.items() if p["intendedRoom"]}
    require(len(named) == len(set(named.values())) == 49, "historical name inventory changed")
    rooms = dict(named)
    reserves = {}
    for row in inventory["references"]:
        target = row["target"]
        host, hint = target["host"], target.get("roomHint")
        if hint:
            require(host in records, f"unknown host {host}")
            require(rooms.setdefault(host, hint) == hint, f"room hint changed at {host}")
            reserves.setdefault(host, []).append(row.get("historicReserve") or row["use"])
    require(len(set(rooms.values())) == len(rooms), "shared room name")
    parts = {k: p["role"] for k, p in plots.items()}
    for host, portal in portals.items():
        expected = {k for k, v in parts.items() if v == host}
        require(set(portal["plotParts"]) == expected, f"parts of {host}")
    require(set(parts.values()) <= set(portals), "unknown district host")
    expected_keys = (set(parts) | buildings | set(rooms)) - {"GatePier"}
    # Only body rows start with a code-formatted key.
    rows = []
    for line in (HERE / "README.md").read_text().splitlines():
        if line.startswith("| `"):
            fields = [v.strip() for v in line.strip("|").split("|")]
            require(len(fields) == 3 and all(fields), line)
            rows.append((fields[0].strip("`"), *fields[1:]))
    counts = Counter(k for k, _, _ in rows)
    require(all(n == 1 for n in counts.values()), "duplicate directions")
    require(set(counts) == expected_keys, sorted(set(counts) ^ expected_keys))
    require(len({d for _, d, _ in rows}) == len(rows), "duplicated dressing description")
    if args.list:
        for part, _, _ in rows:
            host = parts.get(part, part)
            role = records[host]
            print(part, host, role["site"], plots.get(part, {}).get("style", "outside district"),
                  rooms.get(host, "pending"), ", ".join(reserves.get(host, [])) or "check intake",
                  sep=" | ")
    print(len(named), "historical rooms,", len(rooms) - len(named), "additional quest room,",
          len(buildings - set(rooms)), "pending buildings,", sum(k != v for k, v in parts.items()),
          "returns,", len(rows), "directions. GatePier excluded as a fitting.")


if __name__ == "__main__":
    main()
