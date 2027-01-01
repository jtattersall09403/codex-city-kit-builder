#!/usr/bin/env bash
# Run from a downloaded copy of this script, before cloning the workshop.
set -euo pipefail
lane=${1:?usage: bash clone_lane.sh stilt-reed [destination]}
dest=${2:-codex-city-kit-builder}
url=${KIT_REMOTE:-https://github.com/jtattersall09403/codex-city-kit-builder.git}
git check-ref-format "refs/heads/kits/id-$lane"
git clone --filter=blob:none --single-branch --no-tags --branch "kits/id-$lane" -- "$url" "$dest"
git -C "$dest" remote set-branches --add origin main
git -C "$dest" fetch origin
