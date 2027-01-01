"""python cities/show-stilt-reed/wide.py [study ...]     The render of each study's view 2560 pixels wide, and two closer ones of its left and right, for tools/closeup.py:
work/wide/<study>.jpg, -left.jpg, -right.jpg. The scenes are packed first: draw.py --pack."""
import json
import os
import subprocess
import sys
from pathlib import Path

from pairs import OF

ROOT = Path(__file__).resolve().parents[2]
CITY = "show-stilt-reed"
S = {f"{s['id']}-{i}": dict(v, scene=s["id"]) for s in json.loads((ROOT/"cities"/CITY/"scenes.json").read_text())["scenes"] for i, v in enumerate(s["views"], 1)}
UNDER = dict(steps="drowned-steps-9")          # what lies under water is judged from under it: a fourth picture
R = []
for k in sys.argv[1:] or OF:
    for end, zoom, aim in (("", 0, 0), ("-left", 1.9, 21), ("-right", 1.9, -21)):
        R.append(dict(S[OF[k]], to=str(ROOT/f"work/wide/{k}{end}.jpg"), zoom=zoom, aim=aim))
    if k in UNDER:
        R.append(dict(S[UNDER[k]], to=str(ROOT/f"work/wide/{k}-under.jpg"), zoom=1, aim=0))
sys.exit(subprocess.run(["node", str(Path(__file__).with_name("shots.js")), str(ROOT/"work/explore"/CITY), json.dumps(R)], env={**os.environ, "WIDE": "2560"}).returncode)
