#!/bin/bash
# loop.sh SCENE [draw.py's --room R / --only 1,2 ...]     One round of a scene: rooms, yards, the changed models, the pack and the pictures.
cd "$(dirname "$0")/../.."; export NIFLY=${NIFLY:-$PWD/work/scratch/nifly}
s=$1; shift
(python cities/show-stilt-reed/rooms.py & python cities/show-stilt-reed/yards.py & wait) | grep -A4 -v " 0 faults" | cut -c1-220
python cities/show-stilt-reed/scenes.py >/dev/null; python cities/show-stilt-reed/place.py --quick 2>&1 | grep -v shaded | cut -c1-200 | tail -4 && python cities/show-stilt-reed/draw.py ${s//,/ } --pack "$@"
