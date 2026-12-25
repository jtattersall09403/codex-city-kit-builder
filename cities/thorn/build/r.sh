#!/bin/bash
# Render named views: r.sh TAG VIEW... (one process, all cores; about 12 s a view)
W=/home/user/codex-city-kit-builder/work/Thorn; O=${OUT:-$W/shots}; mkdir -p $O; T=$1; shift; cd "$(dirname "$0")"
${PY:-/home/user/venv/bin/python} scene.py "$@" --maps $W/maps --out $O --spp ${SPP:-8} --size ${SIZE:-1000x625} --tag $T 2>&1 | grep "assembled\|Error\|MISS\|^shot"
