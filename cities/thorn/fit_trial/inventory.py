"""Extract placement requirements from baked rooms for refitting. No game references."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

CITY = Path(__file__).resolve().parents[1]


def classify(role):
    if re.fullmatch('.* (bed|bunk)|watch bunk [0-9]+', role):
        return 'sleep'
    if role == 'audience seat':
        return 'sit'
    if role in ('arcane enchanter', 'cooking pot', 'alchemy laboratory station'):
        return 'craft'
    if role.endswith(('chest', 'strongbox', 'container')) or role.startswith('evidence '):
        return 'open'
    if role.endswith('shrine'):
        return 'activate'
    if role.endswith('desk'):
        return 'fixed'
    if role.endswith((' access', ' marker')) or role in ('wake','guard','buyer','sentence','prisoner'):
        return 'approach'
    return 'inspect'


def inventory(work):
    sys.path.insert(0, str(work / "src"))
    from clearance import reservations
    records = {r["id"]:r for r in json.loads((CITY/"authority/assignments.json").read_text())["records"]}
    rooms = {}
    tally = Counter()
    for path in sorted((work/"atlas/rooms").glob("*/room.json")):
        key = path.parent.name
        title = records.get(key.removeprefix("HomeThorn_"), {})
        rows = []
        for r in reservations(json.loads(path.read_text())):
            role = r["role"]
            use = classify(role)
            rows.append(dict(id=r["id"], role=role, use=use, frame=r["position"], extent=r["extent"]))
            tally[use] += 1
        rooms[key] = dict(site=title.get("site"), owner=title.get("owner"), operator=title.get("operator"),
                          slots=rows)
    if not rooms:
        raise ValueError("stage room atlases before extracting requirements")
    return dict(scope="Previous shells only. Re-author all frames, supply missing roles and confirm use.",
                count=len(rooms), proposed=dict(sorted(tally.items())), rooms=rooms)


if __name__ == "__main__":
    print(json.dumps(inventory(Path(sys.argv[1]).resolve()), ensure_ascii=False, indent=1))
