"""python cities/show-stilt-reed/hand.py     Puts the drawn views (work/draw) into progress/views and lists each in the hand-over with what stands in it."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CITY = "show-stilt-reed"
OUT = ROOT/"cities"/CITY/"progress/views"
OUT.mkdir(parents=True, exist_ok=True)
for s in json.loads((ROOT/"cities"/CITY/"scenes.json").read_text())["scenes"]:
    for i, v in enumerate(s["views"], 1):
        p = OUT/f"{s['id']}-{i}.jpg"
        Image.open(ROOT/"work/draw"/p.name).convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=80)
        g = lambda a: ",".join(str(round(k*70+o)) for k, o in zip(a, (140000, 140000, 0)))
        where = ["--room", v["room"]] if v.get("room") else ["--eye="+g(v["eye"]), "--look="+g(v["look"])]
        r = subprocess.run([sys.executable, str(ROOT/"tools/handover.py"), "add", CITY, "--picture", str(p.relative_to(ROOT)), *where, "--what", v["name"]], capture_output=True, text=True, cwd=ROOT)
        print(p.name, (r.stdout+r.stderr).strip()[-160:])
