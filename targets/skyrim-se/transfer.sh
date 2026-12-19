set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=../scratch/pkgs:../project:${PYTHONPATH:-}
python src/surface_bake.py --verify
p=$(mktemp -d "$PWD"/../scratch/transfer.XXXXXX)
mkdir "$p/Data"
cp -r Data/textures "$p/Data/"
MESH_OUT="$p/Data/meshes/Argonia/Gideon" python src/export.py
source=.
if test "${PACK:-1}" != 0; then
 # Pack by the recorded policy, export again and read both exports back.
 # A failed gate stops here, before the long project build. PACK=0 keeps the modular export.
 anchor=$(python -c "import sys;sys.path.insert(0,'src');import stage;print(*stage.anchor('gideon')[:2])")
 python src/pack.py "$p/packed" --anchor $anchor --meshes "$p/Data/meshes/Argonia/Gideon"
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
