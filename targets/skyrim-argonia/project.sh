#!/bin/bash
set -euo pipefail
root=$PWD
export PROJECT_SITE=1 ARGONIA=${ARGONIA:-$root/../project}
# transfer.sh passes the site namespace (tools/city.py --site). Gideon by default.
export SITE_NAMESPACE=${SITE_NAMESPACE:-gideon}
lower=${SITE_NAMESPACE,,}
if [[ "$lower" == thorn ]] || { [[ -f survey/plan.json ]] && grep -q 'thorn-district-v1' survey/plan.json; }; then
    echo 'Thorn has no accepted placement set for transfer.' >&2
    exit 1
fi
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
# A site without a fleet gets a printed skip for its water checks, never a crash.
when(){ if test -e "$1"; then shift; "$@"; else echo "skip $(basename "${2%.py}"): this site has no $1"; fi; }
python "$root"/src/build.py
python "$root"/src/quality.py
python "$root"/src/support.py
python "$root"/src/headroom.py --strict
# moorings.py measures lines against catalogue sockets, so list this build's pieces first.
python -c "import compose;compose.catalogue()"
when survey/fleet.json python "$root"/src/berths.py
when survey/fleet.json python "$root"/src/moorings.py --strict
when survey/fleet.json python "$root"/src/waterline.py
python "$root"/src/navigate.py
MESH_OUT=Data/meshes/Argonia/${lower^} python "$root"/src/export.py --namespace "$SITE_NAMESPACE"
if [[ "${PACK:-1}" != 0 ]]; then
  # Cells follow the project anchor, so this registration is packed and read back on its own.
  anchor=$(python -c "import sys,stage;print(*stage.anchor(sys.argv[1])[:2])" "$SITE_NAMESPACE")
  python "$root"/src/pack.py packed --anchor $anchor --cameras "$root/survey" --adopt
  rm -r packed
fi
python "$root"/src/stage.py ProjectDraft
cp -R Review ProjectDraft/
# stage.py writes reservations.json in world units with the original survey markers embedded.
test -f ProjectDraft/reservations.json
cp survey/placements.json ProjectDraft/
for f in district walks fleet spaces blocks arena groups; do if test -f survey/$f.json; then cp survey/$f.json ProjectDraft/; fi; done
mkdir -p ProjectDraft/Data
mv Data/meshes ProjectDraft/Data/
# pack.py --adopt stages object LOD candidates beside Data. See docs/argonia.md for the generator run.
if test -d LOD; then mv LOD ProjectDraft/; fi
cp -R "$root"/Data/textures ProjectDraft/Data/
echo "Project variant in $tempdir/ProjectDraft"
