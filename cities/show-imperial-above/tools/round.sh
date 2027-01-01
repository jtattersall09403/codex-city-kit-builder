#!/bin/bash
# round.sh "modules" scene...: build these modules, pack the scenes, draw them 2560 wide into work/wide/show/pictures, a sheet of each in work/w-<scene>.jpg. Modules: cage cage-watch, fort flooded-fort, light_ reef-light, street drowned-street. WALK=1 opens the doors too.
set -uo pipefail; cd "$(git rev-parse --show-toplevel)"; M=$1; shift; rm -f work/explore-*.log work/wide/*.log; export NIFLY=${NIFLY:-$PWD/work/scratch/nifly}; C=show-imperial-above
.venv-bpy/bin/python cities/$C/build.py $M > work/build.log 2>&1 || { grep -v Warn work/build.log | tail -5; echo BUILD STOPPED; exit 1; }
grep "[1-9] faults$\|models\|lays" work/build.log | cut -c1-200
for s in "$@"; do python3 tools/explore.py $C --scenes $s ${WALK:+--walk} > work/explore-$s.log 2>&1 & done; wait; grep -h "WRONG\|walked\|triangles in" work/explore-*.log | cut -c1-220
rm -rf work/viewer; cp -r viewer/explorer work/viewer; sed -i 's/width: 1600, height: 900/width: 2560, height: 1440/; s/snapshot(1600)/snapshot(2560)/' work/viewer/shoot.js; mkdir -p work/wide/show; cp -n work/explore/three-*.js work/wide/ 2>/dev/null
for s in "$@"; do ln -sfn ../../explore/$C/$s work/wide/show/$s; (node work/viewer/shoot.js work/wide/show $s pictures > work/wide/$s.log 2>&1) & done; wait; grep -h WRONG work/wide/*.log
for s in "$@"; do .venv-bpy/bin/python - $s <<'P'
import glob, sys
from PIL import Image
n = sys.argv[1]; F = sorted(glob.glob(f'work/wide/show/pictures/{n}-*.jpg'), key=lambda f: int(f.rsplit('-', 1)[1][:-4])); W = Image.new('RGB', (1920, 540*((len(F)+1)//2))); [W.paste(Image.open(f).convert('RGB').resize((960, 540)), (i % 2*960, i//2*540)) for i, f in enumerate(F)]; W.save(f'work/w-{n}.jpg', quality=88)
P
done; echo ROUND DONE
