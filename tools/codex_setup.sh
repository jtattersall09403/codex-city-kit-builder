#!/usr/bin/env bash
# Everything a new Codex environment needs to build, draw and check a kit. Needs the internet; safe to run twice.
#   bash tools/codex_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
V=work/scratch/py313                       # the renderer (bpy 5.1.2) runs on Python 3.13 only
mkdir -p work/scratch
if [ ! -x $V/bin/python ]; then
  if command -v python3.13 >/dev/null && python3.13 -m venv $V 2>/dev/null; then :; else
    command -v uv >/dev/null || python3 -m pip install -q uv 2>/dev/null || python3 -m pip install -q --user --break-system-packages uv
    UV=$(command -v uv || echo "$HOME/.local/bin/uv")
    rm -rf $V; "$UV" venv -q --seed --python 3.13 $V
  fi
fi
PY=$PWD/$V/bin/python
$PY -m pip install -q -r requirements.txt scikit-image fast-simplification trimesh bpy==5.1.2
N=work/scratch/nifly
if [ ! -f $N/build/libnifly.a ]; then      # the model writer
  mkdir -p work/scratch
  [ -d $N/src ] || git clone -q https://github.com/ousnius/nifly.git $N
  git -C $N checkout -q 108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515
  mkdir -p $N/build
  (cd $N/build && printf '%s\n' ../src/*.cpp | xargs -P"$(nproc)" -n1 g++ -std=c++17 -O1 -ffp-contract=off -I../include -I../external -c && ar rcs libnifly.a ./*.o)
fi
if [ ! -d ../skyrim-argonia ]; then        # the skills and the designs of the game's repository, to read only
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/jtattersall09403/skyrim-argonia ../skyrim-argonia
  git -C ../skyrim-argonia sparse-checkout set .claude/skills docs/design newworld/sources/styles
fi
$PY -c "import numpy, scipy, shapely, PIL, mapbox_earcut, embreex; print('python ready')"
$PY -c "import bpy; print('renderer ready', bpy.app.version_string)"
ls $N/build/libnifly.a ../skyrim-argonia/.claude/skills/place-kit-session/SKILL.md
echo "Now, in every new shell: source $V/bin/activate; export NIFLY=$PWD/$N"
