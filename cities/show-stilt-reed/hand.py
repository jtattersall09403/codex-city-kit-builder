"""python cities/show-stilt-reed/hand.py [--wide] [scene ...]     Puts the drawn views (work/draw) into progress/views and lists each in the hand-over with what stands in it.
--wide reuses wide.py cameras where they match, leaving unchanged views alone."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CITY = "show-stilt-reed"
OUT = ROOT/"cities"/CITY/"progress/views"
OUT.mkdir(parents=True, exist_ok=True)
from pairs import OF

wide = "--wide" in sys.argv
scenes = [a for a in sys.argv[1:] if not a.startswith("--")]
primary = {v:k for k,v in OF.items()}
yards = {v.rsplit("-",1)[0]:k for k,v in OF.items() if k in ("lake","harbour","skull","steps","weir","gallery")}
for s in json.loads((ROOT/"cities"/CITY/"scenes.json").read_text())["scenes"]:
    if scenes and s["id"] not in scenes:
        continue
    for i, v in enumerate(s["views"], 1):
        p = OUT/f"{s['id']}-{i}.jpg"
        source = ROOT/"work/draw"/p.name
        if wide:
            matches = ROOT/"work/wide"
            if p.stem in primary:
                source = matches/(primary[p.stem]+".jpg")
            elif "room" not in v:
                source = matches/(yards[s["id"]]+"-yard-"+p.name)
            if not source.exists():
                source = ROOT/"work/draw"/p.name
            if not source.exists() and p.exists():
                continue
        with Image.open(source) as picture:
            picture.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=80)
        g = lambda a: ",".join(str(round(k*70+o)) for k, o in zip(a, (140000, 140000, 0)))
        where = ["--room", v["room"]] if v.get("room") else ["--eye="+g(v["eye"]), "--look="+g(v["look"])]
        r = subprocess.run([sys.executable, str(ROOT/"tools/handover.py"), "add", CITY, "--picture", str(p.relative_to(ROOT)), *where, "--what", v["name"]], capture_output=True, text=True, cwd=ROOT)
        print(p.name, (r.stdout+r.stderr).strip()[-160:])
        r.check_returncode()
