#!/usr/bin/env bash
# Run from a downloaded copy of this script, before cloning the workshop.
set -euo pipefail
slim=false
if [[ ${1:-} == --slim ]]; then slim=true; shift; fi
lane=${1:?usage: bash clone_lane.sh [--slim] stilt-reed [destination]}
dest=${2:-codex-city-kit-builder}
url=${KIT_REMOTE:-https://github.com/jtattersall09403/codex-city-kit-builder.git}
git check-ref-format "refs/heads/kits/id-$lane"
git clone --no-checkout --filter=blob:none --single-branch --no-tags --branch "kits/id-$lane" -- "$url" "$dest"
git -C "$dest" remote set-branches --add origin main
git -C "$dest" fetch origin
if "$slim"; then
    # Other cities' picture archives. Keep scripts, manifests and all kit studies.
    {
        echo '/*'
        printf '!/cities/%s\n' {thorn,gideon,tsonac}/{research,progress,concepts,workshop}/'**/*.'{jpg,png}
    } | git -C "$dest" sparse-checkout set --no-cone --stdin
fi
git -C "$dest" checkout --quiet
