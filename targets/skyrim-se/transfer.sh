set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=../scratch/pkgs:../project:${PYTHONPATH:-}
# tools/city.py transfer names the site: --site cities/NAME stages under NAME. Gideon by default.
export SITE_NAMESPACE=${SITE_NAMESPACE:-gideon}
# pack.py and publish.py read it from the environment. Mesh folder as pack.mesh_folder: gideon -> Argonia/Gideon.
lower=${SITE_NAMESPACE,,}
if [[ "$lower" == thorn ]] || { [[ -f survey/plan.json ]] && grep -q 'thorn-district-v1' survey/plan.json; }; then
    echo 'Thorn has no accepted placement set for transfer.' >&2
    exit 1
fi
folder=Argonia/${lower^}
python src/surface_bake.py --verify
p=$(mktemp -d "$PWD"/../scratch/transfer.XXXXXX)
mkdir "$p/Data"
cp -r Data/textures "$p/Data/"
MESH_OUT="$p/Data/meshes/$folder" python src/export.py --namespace "$SITE_NAMESPACE"
source=.
if test "${PACK:-1}" != 0; then
 # Pack by the recorded policy, export again and read both exports back.
 # A failed gate stops here, before the long project build. PACK=0 keeps the modular export.
 anchor=$(python -c "import sys;sys.path.insert(0,'src');import stage;print(*stage.anchor(sys.argv[1])[:2])" "$SITE_NAMESPACE")
 python src/pack.py "$p/packed" --anchor $anchor --meshes "$p/Data/meshes/$folder"
 rm -r "$p/Data/meshes"
 mv "$p/packed/Data/meshes" "$p/Data/meshes"
 # Object LOD candidates sit beside Data. They are for the LOD generator run, never for Data itself.
 if test -d "$p/packed/LOD"; then mv "$p/packed/LOD" "$p/LOD"; fi
 source="$p/packed"
fi
bash src/project.sh > "$p/project.log" || { tail -20 "$p/project.log"; exit 1; }
project=$(sed -n 's/^Project variant in //p' "$p/project.log")
printf '%s\n' "$p" "$project"
python src/publish.py "$p/Data" "$project" --source "$source"
rm -f "$p"/packed/atlas/city?.bin
