#!/bin/bash
# From the repository root. Keep bulky native crops in a temporary directory.
set -eu
d=$(cd "$(dirname "$0")" && pwd)
tool="$PWD/skills/build-with-gideon/scripts/correspondence.py"
out=$(mktemp -d)
echo "Temporary comparison sheets in $out"
for family in architecture furnishing;do
    src="$d/$family"
    if test "$family" = architecture; then
        study="$d/../sweeps-20261221/study.png"
        suffix=/Standard
        revised=v2
    else
        study="$src/study.png"
        suffix=
        revised=v3
    fi
    for rev in v1 "$revised";do
        python -B "$src/review/replay.py" "$tool" "$study" "$src/$rev$suffix" "$src/review/$rev.json" "$out/$family/$rev"
    done
    python -B "$src/review/audit.py" "$src" "$out/$family" > "$out/$family.json"
    cmp "$src/review/opened.json" "$out/$family.json"
    echo "$family matched"
done
