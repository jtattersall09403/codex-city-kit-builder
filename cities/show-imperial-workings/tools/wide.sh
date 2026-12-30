#!/bin/bash
# wide.sh scene...: what is packed, drawn 2560 wide into work/wide/show/pictures; the explorer's own shooter is copied, only its size changed
cd "$(git rev-parse --show-toplevel)"; rm -rf work/viewer; cp -r viewer/explorer work/viewer; sed -i 's/width: 1600, height: 900/width: 2560, height: 1440/; s/snapshot(1600)/snapshot(2560)/' work/viewer/shoot.js
mkdir -p work/wide/show; cp -n work/explore/three-*.js work/wide/
for s in "$@"; do ln -sfn ../../explore/show-imperial-workings/$s work/wide/show/$s; (node work/viewer/shoot.js work/wide/show $s pictures > work/wide/$s.log 2>&1) & done; wait; grep -h WRONG work/wide/*.log
