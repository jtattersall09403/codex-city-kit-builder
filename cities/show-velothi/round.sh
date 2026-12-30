#!/bin/sh
# sh cities/show-velothi/round.sh street high-doors [OUT.jpg]: one round over one scene: rooms, models, explorer, its pictures on one sheet
cd "$(dirname "$0")/../.." || exit 1
python cities/show-velothi/rooms.py "$1" | grep -v "no fault" | grep -v "^==" | grep -v " 0 faults"
python cities/show-velothi/build.py "$1" | tail -2
python tools/explore.py show-velothi --scenes "$2" --pictures --walk 2>&1 | grep -i "wrong\|fault\|error\|MB" | head -14
python - "$2" "${3:-/tmp/e.jpg}" <<'P'
import glob, sys
from PIL import Image
f = sorted(glob.glob(f'work/explore/show-velothi/pictures/{sys.argv[1]}-*.jpg'))
w = Image.new('RGB', (2*760, ((len(f)+1)//2)*428))
for i, p in enumerate(f):
    w.paste(Image.open(p).resize((760, 428)), (i % 2*760, i//2*428))
w.save(sys.argv[2], quality=84)
P
