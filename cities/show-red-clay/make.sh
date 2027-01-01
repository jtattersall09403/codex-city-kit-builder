#!/bin/bash
# bash cities/show-red-clay/make.sh        everything after a change: sheets, rooms, yards, models (about 2 minutes). NIFLY names nifly's folder.
# bash cities/show-red-clay/make.sh look   and then the explorer's pictures and its walk through every door (about 5 minutes)
cd "$(dirname "$0")/../.."; python kits/red-clay-mound/paint.py cities/show-red-clay/draft/maps; cd cities/show-red-clay
printf '%s\n' PotterHouse DyeShop Kiln WallRoom BuriedStreet Burrow HerbHouse StoneHall | xargs -P4 -I{} sh -c 'python record.py {} > draft/maps/{}.log 2>&1'; grep -h "faults\|Error" draft/maps/*.log; python outdoors.py | grep "faults\|Error"; python build.py | grep -v no.room | cut -c1-300
[ "$1" = look ] && cd ../.. && python tools/explore.py show-red-clay --pictures --walk
