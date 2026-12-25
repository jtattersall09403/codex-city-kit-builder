#!/usr/bin/env bash
set -euo pipefail
# From workshop root, run against the reviewed source and source coupon directory.
# If archived atlas binaries were removed, the small coupons are rebuilt.
: "${GAME_PROJECT:?Absolute path to pinned independent skyrim-argonia decoder checkout}"
: "${NIF_WRITER:?Absolute path to compiled SSE NIF writer}"
: "${FIELD_SOURCE:?Absolute directory containing final field_culvert.py and field_culvert_review.py}"
: "${FIELD_REVIEW:?Absolute directory containing final plan.json and family proof.json files}"
CITY="$PWD"
SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d "$SOURCE/source" ]; then SOURCE="$SOURCE/source"; fi
export PYTHONPATH="$FIELD_SOURCE:$SOURCE:$GAME_PROJECT:$CITY/cities/thorn/workshop/market:$CITY/kits/thornmarsh:$CITY/kits/core:$CITY/kits/materials:$CITY/work/Thorn/src:$CITY/review:$CITY/tools"
export KIT_PROFILE=game
export SOIL_PLAN="$CITY/cities/thorn/soil.json"
export OPENBLAS_NUM_THREADS=1
"${PYTHON:-python}" "$SOURCE/nif_crossings.py" --review "$FIELD_REVIEW" --writer "$NIF_WRITER" --out "${1:?Path to new JSON receipt}"
