"""Choose measured Velothi furnishing groups, without a dependency on the show city.

    from vs_furnish import furnish
    plan = furnish("HighHome", seed=17, groups=["window", "pantry"])
    for row in plan["things"]:
        print(row["role"], row.get("piece"), row.get("items"))

Omit groups for the whole space. Set complete=True to take all the source
bundles in order. A bundle keeps a support and its goods together. The order
of optional bundles suggests the order along a wall, not fixed positions.

Give furniture its own spot using extent in metres, or place a seat 'at'
the indicated table and side. For goods, 'on' names another row or a built
ledge with the indicated extent and free height (head) above it. Supply a wall for hung/against. Lay individual
goods or containers by the origin and bounds in measures.jsonl. Adapt owners
and reasons, allow the stated paths, then solve and check the new room.
"""
import json
from pathlib import Path
from random import Random


def furnish(space, seed=0, groups=None, *, complete=False):
    """Return a fresh selection. A group's draw is independent of other groups."""
    kit = json.loads(Path(__file__).with_name("furnish.json").read_text(encoding="utf-8"))
    room = kit["spaces"][space]
    choices = room["groups"]
    if groups is None:
        groups = choices
    names = [groups] if isinstance(groups, str) else list(groups)
    if not names or len(set(names)) != len(names):
        raise ValueError("choose one or more distinct furnishing groups")
    things, habits, items = [], {}, {}
    for name in names:
        group = choices[name]
        habits[name] = group["habit"]
        extra = group["optional"]
        if not complete:
            rng = Random(f"{space}/{name}/{seed}")
            extra = rng.sample(extra, rng.randint(*group["take"]))
        for bundle in group["always"] + extra:
            for key in bundle:
                row = room["things"][key]
                things.append(row)
                for item in row.get("items", []):
                    items[item] = kit["items"][item]
    return dict(space=space, kind=room["kind"], palette=room["palette"], habits=habits,
                leave_free=room["leave_free"], things=things, items=items)


def furnish_many(space, count, seed=0, groups=None):
    """Draw distinct inventories for a run of similar rooms.

    Ignore changes of order within a group. Small sets such as the bare
    barn have few choices. Report a shortfall instead of silently reusing
    the same selection. A single room can always use furnish directly.
    """
    if count < 0:
        raise ValueError("negative room count")
    picked = {}
    for offset in range(4*count):
        plan = furnish(space, seed=seed+offset, groups=groups)
        key = frozenset(row["id"] for row in plan["things"])
        picked.setdefault(key, plan)
        if len(picked) == count:
            break
    if len(picked) < count:
        raise ValueError(f"{space}: found {len(picked)} distinct selections for {count} rooms")
    return list(picked.values())
