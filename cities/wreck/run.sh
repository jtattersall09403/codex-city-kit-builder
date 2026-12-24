#!/usr/bin/env bash
# Everything of the wreck from nothing: her sheets, her models, her records. About three minutes.
set -e
cd "$(dirname "$0")"; export NIFLY=${NIFLY:-$HOME/.argonia/tools/nifly} OPENBLAS_NUM_THREADS=2; PY=${PY:-$HOME/.argonia/venv/bin/python}
[ -f maps/hull.png ] || $PY paint.py
$PY export.py
