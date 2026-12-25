#!/usr/bin/env bash
set -euo pipefail
# Usage: execute from workshop root. Absolute GAME_PROJECT (Argonia source decoder),
# NIF_WRITER (compiled binary), and optional RECAST/TMPDIR are required as appropriate.
: "${GAME_PROJECT:?Path to read-only skyrim-argonia checkout (pinned decoder)}"
: "${NIF_WRITER:?Path to compiled workshop writer}"
CITY="$PWD"
SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Staging source layout or published source colocated with report.
if [ -d "$SOURCE/source" ]; then SOURCE="$SOURCE/source"; fi
export KIT_PROFILE=game
export SOIL_PLAN="$CITY/cities/thorn/soil.json"
export OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$SOURCE:$GAME_PROJECT:$CITY/cities/thorn/research/Physical/merchant/overflow:$CITY/cities/thorn/workshop/market:$CITY/kits/thornmarsh:$CITY/kits/core:$CITY/kits/materials:$CITY/work/Thorn/src:$CITY/review:$CITY/tools"
OUT="${1:?Path to new result directory}"
mkdir -p "$OUT"
PY="${PYTHON:-python}"
"$PY" "$SOURCE/nif_overflow.py" --writer "$NIF_WRITER" --out "$OUT/primary.json"
"$PY" "$SOURCE/nif_overflow.py" --writer "$NIF_WRITER" --out "$OUT/alternate.json" --alternate
"$PY" "$SOURCE/combined_overflow.py" --out "$OUT/combined.json"
