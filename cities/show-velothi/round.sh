#!/bin/sh
# Run from the repository with the setup environment active.
set -eu
cd "$(dirname "$0")/../.."
python cities/show-velothi/rooms.py "$1"
python cities/show-velothi/thresholds.py "$1"
python tools/furnished.py check show-velothi
python cities/show-velothi/build.py "$1"
python tools/explore.py show-velothi --scenes "$2" --pictures --walk
python cities/show-velothi/record.py "$2"
montage work/explore/show-velothi/pictures/"$2"-*.jpg -tile 2x -geometry 760x428+1+1 "${3:-/tmp/e.jpg}"
