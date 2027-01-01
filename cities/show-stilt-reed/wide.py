"""python cities/show-stilt-reed/wide.py [study ...]     The render of each study's view 2560 pixels wide, and two closer ones of its left and right, for tools/closeup.py:
work/wide/<study>.jpg, -left.jpg, -right.jpg. The scenes are packed first: draw.py --pack.
Use --both for one browser pass or --other before the study names to draw the remaining room and yard cameras for ownlook.py."""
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
mode = sys.argv[1] if sys.argv[1:2] in (["--other"], ["--both"]) else ""
for k in sys.argv[2 if mode else 1:] or OF:
    if mode:
        first = S[OF[k]]
        if room := first.get("room"):
            views = json.loads((ROOT/"cities"/CITY/"draft"/"rooms"/room/"room.json").read_text())["views"]
            for key, (eye, look, lens) in views.items():
                if key != "door":
                    R.append(dict(scene=first["scene"], room=room, eye=eye, look=look, lens=lens,
                                  to=str(ROOT/f"work/wide/{k}-room-{key}.jpg")))
        else:
            for key, view in S.items():
                if view["scene"] == first["scene"] and not view.get("room") and key != OF[k]:
                    R.append(dict(view, to=str(ROOT/f"work/wide/{k}-yard-{key}.jpg")))
        if mode == "--other":
            continue
    for end, zoom, aim in (("", 0, 0), ("-left", 1.9, 21), ("-right", 1.9, -21)):
        R.append(dict(S[OF[k]], to=str(ROOT/f"work/wide/{k}{end}.jpg"), zoom=zoom, aim=aim))
    if k in UNDER:
        R.append(dict(S[UNDER[k]], to=str(ROOT/f"work/wide/{k}-under.jpg"), zoom=1, aim=0))
sys.exit(subprocess.run(["node", str(Path(__file__).with_name("shots.js")), str(ROOT/"work/explore"/CITY), json.dumps(R)], env={**os.environ, "WIDE": "2560"}).returncode)
