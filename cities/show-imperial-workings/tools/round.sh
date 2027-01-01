#!/bin/bash
# round.sh "modules" scene...: build only these, draw them wide (and walk), 
cd "$(git rev-parse --show-toplevel)"; M=$1; shift
.venv-bpy/bin/python cities/show-imperial-workings/build.py $M > work/build.log 2>&1; grep "[1-9] faults$\|Error\|written\|lays\|over" work/build.log | cut -c1-200
for s in "$@"; do (python3 tools/explore.py show-imperial-workings --scenes $s --walk > work/explore-$s.log 2>&1) & done; wait; grep -h "WRONG\|walked" work/explore-*.log | cut -c1-200
cities/show-imperial-workings/tools/wide.sh "$@" 2>/dev/null
for s in "$@"; do python3 cities/show-imperial-workings/tools/sheet.py work/w-$s.jpg 3 960 $(ls work/wide/show/pictures/$s-*.jpg | sort -V); done; echo ROUND DONE
