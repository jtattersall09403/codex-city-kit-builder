#!/bin/sh
# Run from the repository with the setup environment active.
# round.sh module scene-id [contact-sheet] [additional review camera group]
set -eu
cd "$(dirname "$0")/../.."
bench=cities/show-velothi
python "$bench/rooms.py" "$1"
python "$bench/thresholds.py" "$1"
python tools/furnished.py check show-velothi
python "$bench/loose.py"
# Rebuild all the finished scenes. Their models, ground and references share a draft.
modules=$(cd "$bench" && python -c 'import land,pathlib; print(" ".join(n for n in land.SCENES if pathlib.Path(n+".py").is_file()))')
python "$bench/build.py" $modules --clean
python tools/explore.py show-velothi --scenes "$2" --pictures --walk
if [ -n "${4:-}" ]; then python "$bench/inspect_views.py" "$2" "$4"; fi
montage work/explore/show-velothi/pictures/"$2"-*.jpg -tile 2x -geometry 760x428+1+1 "${3:-/tmp/e.jpg}"
# Register the first sitting only. A cure keeps the earlier reader's finding.
if ! grep -q "/$2-1.jpg" "$bench/draft/seen.json" 2>/dev/null; then
    python "$bench/record.py" "$2" ${4:+"$4"}
fi
