"""python cities/show-woven-floating/hand.py [SCENE ...]     The explorer's pictures, made smaller, into draft/pictures and the hand-over's list. Run tools/explore.py --all --pictures first."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = HERE/"draft"/"pictures"
P.mkdir(exist_ok=True)
for s in json.loads((HERE/"scenes.json").read_text())["scenes"]:
    if sys.argv[1:] and s["id"] not in sys.argv[1:]:
        continue
    for i, v in enumerate(s["views"][:8]):
        f = P/f"{s['id']}-{i+1}.jpg"
        Image.open(ROOT/f"work/explore/show-woven-floating/pictures/{f.name}").convert("RGB").resize((1200, 675), Image.LANCZOS).save(f, quality=82)
        a = ["--room", v["room"]] if v.get("room") else ["--eye", ",".join(map(str, v["eye"])), "--look", ",".join(map(str, v["look"])), "--origin", "0,0", "--what", f"{s['title']}: {v['name']}"]
        r = subprocess.run([sys.executable, str(ROOT/"tools/handover.py"), "add", "show-woven-floating", "--picture", str(f.relative_to(ROOT)), *a], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stdout+r.stderr)
