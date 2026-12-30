#!/bin/bash
# bash round.sh [SCENE ...]     One round: every changed scene built side by side, the models written, each scene packed and drawn; then hand.py.
cd "$(dirname "$0")"; S=${@:-reed-island book-bells leviathan-camp lantern-inn tower-and-shell}
export NIFLY=${NIFLY:-$PWD/../../work/scratch/nifly}
echo $S | tr ' ' '\n' | xargs -P3 -I{} sh -c 'python try.py {} > ../../work/{}.log 2>&1 || tail -3 ../../work/{}.log; grep -h "%\|foot has\|SystemExit\|no room\|[1-9][0-9]* faults" ../../work/{}.log | cut -c1-300'
set -o pipefail; python build.py | tail -6 && cd ../.. && python tools/explore.py show-woven-floating --scenes $(echo $S | tr ' ' ,) --all --pictures 2>&1 | grep -v "draws,"
