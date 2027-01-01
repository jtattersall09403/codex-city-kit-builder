#!/bin/bash
# round.sh STUDY...     One round of some studies: their rooms and the yards checked, the changed models, the pack, the wide pictures (work/wide) and the reader's folders cut (work/close/STUDY).
# One build at a time on a machine: a second waits for the first.
cd "$(dirname "$0")/../.."; export NIFLY=${NIFLY:-$PWD/work/scratch/nifly} OMP_NUM_THREADS=1; mkdir -p work/close
C=cities/show-stilt-reed; S=docs/identities/stilt-reed/studies
declare -A AT=([weir]=weir-house [WeirHouse]=weir-house [PostHouse]=weir-house [skull]=bone-post [HutLow]=bone-post [HutHigh]=bone-post [ClayCellar]=bone-post [SkullRoom]=bone-post [steps]=drowned-steps [StiltHall]=drowned-steps [RoseHouse]=drowned-steps [harbour]=two-harbours [Vault]=two-harbours [RoofHouse]=two-harbours [HullHouse]=two-harbours [gallery]=burnt-gallery [BurntRoom]=burnt-gallery)
exec 9>/tmp/stilt-build.lock; flock 9
rooms=(); scenes=(); for s in "$@"; do scenes+=("${AT[$s]}"); [[ $s =~ ^[A-Z] ]] && rooms+=("$s"); done
mapfile -t scenes < <(printf '%s\n' "${scenes[@]}" | sort -u)
python tools/solved.py check show-stilt-reed | grep -v 'every surface'
{ printf '%s\n' "${rooms[@]}" | grep . | xargs -P3 -I{} python $C/rooms.py {}; python $C/yards.py; } 2>&1 | grep -v ' 0 faults' | tail -25 | cut -c1-240
python $C/scenes.py >/dev/null && python $C/place.py --quick 2>&1 | grep -v shaded | cut -c1-240 | tail -6
python $C/draw.py "${scenes[@]}" --pack --only 99 | grep WRONG; flock -u 9; exec 9>&-          # drawing takes one core: the next build may start
python $C/wide.py "$@" | grep WRONG
for n in "$@"; do d=work/close/$n; k=$n; [[ $n =~ ^[a-z] ]] && k=${AT[$n]}; mkdir -p $d; [ -f $d/form.json ] || cp $S/close/$k.json $d/form.json
python tools/closeup.py cut $d $S/$n.jpg work/wide/$n.jpg work/wide/$n-left.jpg work/wide/$n-right.jpg $(ls work/wide/$n-under.jpg 2>/dev/null) | tail -1; done
