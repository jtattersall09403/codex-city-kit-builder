#!/usr/bin/env bash
# Run from the review checkout with the normal project environment active.
# No argument follows the latest published export. A commit pins an earlier one.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git fetch origin kits/id-ayleid:refs/remotes/origin/kits/id-ayleid export/show-ayleid:refs/remotes/origin/export/show-ayleid
export_id=$(git rev-parse --verify --end-of-options "${1:-origin/export/show-ayleid}^{commit}")
git merge-base --is-ancestor "$export_id" origin/export/show-ayleid
source_id=$(git show "$export_id:manifest.json" | python -c 'import json,sys;print(json.load(sys.stdin)["made_at"])')
git merge-base --is-ancestor "$source_id" origin/kits/id-ayleid
echo "Ayleid source $source_id and export $export_id"
# Use a clean, versioned input folder. Keep the current checkout and draft intact.
mkdir -p work/scratch
stage=$(mktemp -d "$PWD/work/scratch/ayleid-review.XXXXXXXX")
city="$stage/cities/show-ayleid"
git archive "$source_id" cities/show-ayleid/scenes.json cities/show-ayleid/draft kits/ayleid-white/items.json docs/identities/ayleid/studies | tar -xf - -C "$stage"
git archive "$export_id" Data manifest.json | tar -xf - -C "$city/draft"
PYTHONPATH="tools:${PYTHONPATH:-}" python - "$city" "$source_id" <<'PY'
import json
import sys
from pathlib import Path
from export import files
city=Path(sys.argv[1])
manifest=json.loads((city/"draft/manifest.json").read_text())
if manifest["made_at"]!=sys.argv[2] or files(city/"draft/Data")!=manifest["files"]:
    raise SystemExit("The model files do not match the export manifest")
scenes=json.loads((city/"scenes.json").read_text())["scenes"]
names={"theatre","sculptor","bath","library","gemin","arches"}
if {s["id"] for s in scenes}!=names or not all(s["rooms"] for s in scenes):
    raise SystemExit("Missing a scene or room")
# The kit inventory identifies explicit loose objects, so the goods
# pass reserves their places without drawing a second copy.
items={r["id"]:r for r in json.loads((city.parents[1]/"kits/ayleid-white/items.json").read_text())}
room=json.loads((city/"draft/rooms/SculptorsCourt/room.json").read_text())
knife=items["sculptors-knife"]["model"]
if sum(r.get("mesh")==knife for r in room["refs"]) != 1:
    raise SystemExit("Expected one Sculptor's Knife in the court")
print("Verified",len(manifest["files"]),"files for",len(scenes),"scenes.")
PY
echo "Scores and proofs in $stage/docs/identities/ayleid/studies"
echo "Inputs in $city"
if [[ ${VERIFY_ONLY:-0} == 1 ]]; then exit 0; fi
# Build all six packs first. On CPU-only browsers, opening two 1600-pixel
# scenes alongside two walks can exceed the viewer's three-minute timeout.
status=0
python tools/explore.py show-ayleid --all --folder "$city" || status=$?
# The packer can report a room issue after writing every pack. Keep that
# exit status while still testing every door and picture it did write.
if [[ ${PACK_ONLY:-0} == 1 ]]; then exit "$status"; fi
for task in --walk --pictures; do
    for scene in theatre sculptor bath library gemin arches; do
        python tools/explore.py show-ayleid --folder "$city" --drawn --scenes "$scene" "$task" || status=$?
    done
done
exit "$status"
