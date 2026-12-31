#!/usr/bin/env bash
# Run from a checkout with the explorer dependencies. Never edit the live review page.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
city=show-velothi
LC_ALL=C git fetch --no-tags --filter=blob:none origin refs/heads/kits/id-velothi refs/heads/export/show-velothi
lane=$(git rev-parse FETCH_HEAD)
snapshot=$(awk '$0 ~ /branch .export\/show-velothi./ {print $1}' "$(git rev-parse --git-path FETCH_HEAD)")
source=$(git show "${snapshot:?no Velothi export fetched}:manifest.json" |
    python -c 'import json,sys; print(json.load(sys.stdin)["made_at"])')
[[ $source =~ ^[0-9a-f]{40}$ ]] && git merge-base --is-ancestor "$source" "$lane" ||
    { echo "Export source is outside the Velothi lane" >&2; exit 1; }
mkdir -p work
stage=$(mktemp -d "$PWD/work/velothi-${source:0:8}.XXXXXXXX")
printf 'Source %s\nExport %s\n' "$source" "$snapshot" | tee "$stage/revisions.txt"
echo "Staging in $stage"
git archive "$source" "cities/$city/draft" "cities/$city/scenes.json" \
    docs/identities/velothi/studies/studies.json docs/identities/velothi/studies/close docs/identities/velothi/handover.md |
    tar -x -C "$stage"
# Use the lead's local explorer revision, keeping its output separate from the last copy.
git archive HEAD tools/explore.py viewer/explorer kits/core cities/dressing | tar -x -C "$stage"
env -u GIT_ALTERNATE_OBJECT_DIRECTORIES python tools/export.py take "$city" "$source" "$stage/cities/$city/draft/Data"
cd "$stage"
# A shared software renderer can time out with two cities open at
# once. The packers also write to the same temporary prop sheets.
# Check all centres together, then pack and draw one scene at a time.
python tools/explore.py "$city" --all --drawn
scenes=$(python -c 'import json; print(*(x["id"] for x in json.load(open("cities/show-velothi/scenes.json"))["scenes"]))')
for scene in $scenes; do
    python tools/explore.py "$city" --scenes "$scene"
    python tools/explore.py "$city" --scenes "$scene" --drawn --walk
    python tools/explore.py "$city" --scenes "$scene" --drawn --pictures
done
# Write the index only once the packs, pictures, scores and door walks agree.
python - "$source" "$snapshot" <<'PY'
import json
import sys
from pathlib import Path

city = Path("cities/show-velothi")
out = Path("work/explore/show-velothi")
close = Path("docs/identities/velothi/studies/close")
scenes = json.loads((city / "scenes.json").read_text())["scenes"]
scores = {}
for scene in scenes:
    key = scene["id"]
    pack = json.loads((out / key / "scene.json").read_text())
    if pack["id"] != key or set(pack["rooms"]) != set(scene["rooms"]):
        raise SystemExit(f"{key} has different rooms in the explorer")
    for i in range(1, len(scene["views"]) + 1):
        if not (out / "pictures" / f"{key}-{i}.jpg").stat().st_size:
            raise SystemExit(f"Missing picture {key}-{i}")
    for name in [key, *scene["rooms"]]:
        reading = json.loads((close / f"{name}.json").read_text())
        whole = reading["whole"]["score"]
        grid = [s["score"] for s in reading["squares"] if isinstance(s.get("score"), (int, float))]
        mean = sum(grid) / len(grid)
        scores[name] = dict(scene=key, whole=whole, mean=round(mean, 2), counted=len(grid),
                            passed=min(whole, mean) >= 95)
if len(scenes) != 5 or len(scores) != 17:
    raise SystemExit("Incomplete Velothi review")
index = dict(source=sys.argv[1], export=sys.argv[2], scores=scores)
Path("review.json").write_text(json.dumps(index, indent=2) + "\n")
PY
echo "Review files in $stage/work/explore/$city"
echo "Source, export and scores in $stage/review.json"
