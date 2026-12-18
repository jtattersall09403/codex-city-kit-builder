set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=../scratch/pkgs:../project:${PYTHONPATH:-}
python src/surface_bake.py --verify
p=$(mktemp -d "$PWD"/../scratch/transfer.XXXXXX)
mkdir "$p/Data"
cp -r Data/textures "$p/Data/"
MESH_OUT="$p/Data/meshes/Argonia/Gideon" python src/export.py
bash src/project.sh > "$p/project.log" || { tail -20 "$p/project.log"; exit 1; }
project=$(sed -n 's/^Project variant in //p' "$p/project.log")
printf '%s\n' "$p" "$project"
python src/publish.py "$p/Data" "$project"
