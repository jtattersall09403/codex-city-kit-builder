#!/bin/bash
# bash go.sh SCENE OUT [--big]     Build a scene, check its rooms and yards, then draw outside and rooms side by side; stops where something fails.
set -e
cd "$(dirname "$0")"
rm -rf "$2"
python try.py "$1"
(python look.py "$2" "$1" --out $3 2>&1 | grep -A12 "Traceback" || true) & (python look.py "$2" "$1" --rooms $3 2>&1 | grep -A12 "Traceback" || true) & wait
python - "$2" <<'P'
import sys, glob, json, math
from pathlib import Path
from PIL import Image
o = Path(sys.argv[1]); id = None
f = sorted(o.glob("*.jpg"), key=lambda p: p.stat().st_mtime)
print(end="")
V = {v["name"].replace(" ", "-"): bool(v.get("room")) for s in json.loads(Path("scenes.json").read_text())["scenes"] for v in s["views"]}
for t, room in (("out", False), ("in", True)):
    q = [p for p in f if any(p.stem.endswith(n) and r == room for n, r in V.items())]
    for j in range(0, len(q), 6):
        im = [Image.open(p).resize((800, 495)) for p in q[j:j+6]]
        S = Image.new("RGB", (1606, math.ceil(len(im)/2)*500))
        for i, m in enumerate(im): S.paste(m, (i % 2*806, i//2*500))
        S.save(o/f"sheet-{t}{j//6}.png"); print(o/f"sheet-{t}{j//6}.png", [p.stem[len(p.stem.split('-')[0]):] for p in q[j:j+6]])
P
