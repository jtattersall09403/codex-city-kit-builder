#!/bin/bash
set -euo pipefail
root=$PWD
export PROJECT_SITE=1 ARGONIA=${ARGONIA:-$root/../project}
export PYTHONPATH="$root/../scratch/pkgs:$ARGONIA:$root/src:${PYTHONPATH:-}" OPENBLAS_NUM_THREADS=1
tempdir=$(mktemp -d "$root/../scratch/project.XXXXXX")
mkdir -p "$tempdir"/{atlas,survey,Review}
# Project registration reuses the exact surveyed recipes and native sources.
KIT_LEAFCARDS=$(python src/leaf_transfer.py --project)
export KIT_LEAFCARDS
if [[ "$KIT_LEAFCARDS" == 1 ]]; then export KIT_PROFILE=game; fi
ln -s "$root/materials" "$tempdir/materials"
ln -s "$root/plans" "$tempdir/plans"
cp survey/plan.json "$tempdir"/survey
cd "$tempdir"
python "$root"/src/build.py
python "$root"/src/quality.py
python "$root"/src/support.py
python "$root"/src/headroom.py --strict
python "$root"/src/berths.py
python "$root"/src/waterline.py
python "$root"/src/navigate.py
python "$root"/src/export.py
python "$root"/src/stage.py ProjectDraft
cp -R Review ProjectDraft/
# stage.py writes reservations.json in world units with the original survey markers embedded.
test -f ProjectDraft/reservations.json
cp survey/{placements,district,walks,fleet,spaces,blocks,arena}.json ProjectDraft/
mkdir -p ProjectDraft/Data
mv Data/meshes ProjectDraft/Data/
cp -R "$root"/Data/textures ProjectDraft/Data/
echo "Project variant in $tempdir/ProjectDraft"
