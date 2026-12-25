"""Read-only replay of the guarded adapter on both rebuilt compact shelf hosts."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from tools.places import kit_surfaces as ks


def read(path):
    return json.loads(path.read_bytes())


def require_rejection(action, reason):
    try:
        action()
    except ValueError as exc:
        if reason not in str(exc):
            raise
        return str(exc)
    raise AssertionError("accepted " + reason)


def run(proof, rooms, old):
    readback = read(proof/"stock-readback.json")
    guard = read(proof/"guard.json")
    requests = read(proof/"actual-supports.json")["requests"]
    solved = read(proof/"solver.json")
    records = read(proof/"handoff.json")
    earlier = read(old/"handoff.json")
    assert set(records) == {"Riana", "Ulvarys"}
    results = {"adapterSHA256": hashlib.sha256(Path(ks.__file__).read_bytes()).hexdigest(),
               "guardSHA256": ks._record_hash(guard), "hosts": {}}
    for host, handoff in records.items():
        request = requests[host]["request"]
        room = request["room"]
        directory = rooms/room
        batch = {handoff["id"]: handoff}
        current = ks.inspect_batch(directory, request, batch, readback, guard=guard)
        assert len(current) == 3 and not handoff["additionalUseConfirmed"]
        reviewed = requests[host]["audit"]
        locked = {}
        for group in request["supports"]:
            key = group["fixture"] + ":" + group["surface"]
            for item in group["things"]:
                locked[item["asset"]] = {"measured": {"size_m": reviewed[key][item["id"]]["size"]}}
        compiled, audit = ks.compile_batch(current, request, locked)
        assert compiled == requests[host]["compiled"] and audit == reviewed
        ks.check_batch(current, audit, dict(solved[host], room=room))
        # Change only the in-memory fixture metadata after checking the current
        # room, index and atlas. This isolates the paired-stale failure.
        context = deepcopy(ks._room_context(directory))
        context[0]["fixedFurnishings"] = [
            earlier[host] if f == handoff else f for f in context[0]["fixedFurnishings"]]
        checks = {}
        for board in handoff["surfaces"]:
            checks[board["id"]] = require_rejection(
                lambda: ks._inspect(context, earlier[host], readback, surface_id=board["id"], guard=guard),
                "stale guarded fixture")
        checks["unguarded"] = require_rejection(
            lambda: ks.inspect_batch(directory, request, batch, readback), "requires a workshop fixture guard")
        results["hosts"][host] = dict(revision=next(iter(current.values()))["revision"],
            compiledAndAuditEqual=True, archivedSolutionChecked=True, refusals=checks,
            routeStationsInArchivedSolve=solved[host]["walking"]["stations"])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", type=Path, default=Path(__file__).parent)
    parser.add_argument("--rooms", type=Path, required=True, help="rebuilt revised/ folder")
    parser.add_argument("--prior", type=Path, required=True, help="grain-20261221/adapter")
    args = parser.parse_args()
    assert __debug__
    print(json.dumps(run(args.proof, args.rooms, args.prior), indent=2))
