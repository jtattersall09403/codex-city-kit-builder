#!/bin/bash
# round.sh STUDY...     One round of some studies: their rooms and the yards checked, the changed models, the pack, the wide pictures (work/wide) and the reader's folders cut (work/close/STUDY).
# One build at a time on a machine: a second waits for the first.
set -euo pipefail
if (( !$# )); then echo "usage: round.sh STUDY..." >&2; exit 1; fi
cd "$(dirname "$0")/../.."; export NIFLY=${NIFLY:-$PWD/work/scratch/nifly} OMP_NUM_THREADS=1; mkdir -p work/close
C=cities/show-stilt-reed; S=docs/identities/stilt-reed/studies
declare -A AT=([weir]=weir-house [WeirHouse]=weir-house [PostHouse]=weir-house [skull]=bone-post [HutLow]=bone-post [HutHigh]=bone-post [ClayCellar]=bone-post [SkullRoom]=bone-post [steps]=drowned-steps [StiltHall]=drowned-steps [RoseHouse]=drowned-steps [harbour]=two-harbours [Vault]=two-harbours [RoofHouse]=two-harbours [HullHouse]=two-harbours [gallery]=burnt-gallery [BurntRoom]=burnt-gallery)
for n in lake AleHouse CraneHouse SaltHouse InkHouse SailHouse ReedHouse PearlHouse; do AT[$n]=lake-table; done
exec 9>/tmp/stilt-build.lock; flock 9
rooms=(); scenes=(); for s in "$@"; do scenes+=("${AT[$s]}"); [[ $s =~ ^[A-Z] ]] && rooms+=("$s"); done
mapfile -t scenes < <(printf '%s\n' "${scenes[@]}" | sort -u)
python tools/solved.py check show-stilt-reed
if (( ${#rooms[@]} )); then
  printf '%s\n' "${rooms[@]}" | xargs -P3 -I{} python $C/rooms.py {}
fi
python $C/yards.py
python $C/scenes.py >/dev/null
python $C/place.py --quick 2>&1 | grep -v shaded | cut -c1-240 | tail -6
python $C/draw.py "${scenes[@]}" --pack --only 99; flock -u 9; exec 9>&-          # drawing takes one core: the next build may start
python $C/wide.py --both "$@"
shopt -s nullglob
for n in "$@"; do
  views=("work/wide/$n.jpg" "work/wide/$n-left.jpg" "work/wide/$n-right.jpg")
  if [[ $n == steps ]]; then views+=("work/wide/$n-under.jpg"); fi
  name=$n; study=$n
  if [[ $n =~ ^[a-z] ]]; then name=${AT[$n]}; fi
  if [[ ${AT[$n]} == lake-table ]]; then study=lake; fi
  other=(work/wide/"$n"-room-*.jpg work/wide/"$n"-yard-*.jpg)
  python tools/ownlook.py cut "work/own/$name" "${views[0]}" "${other[@]}" "${views[@]:1}"
  python tools/closeup.py cut "work/close/$name" "$S/$study.jpg" "${views[@]}" | tail -1
done
