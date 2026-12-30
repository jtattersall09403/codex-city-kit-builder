"""python cities/show-root-canopy/seen.py     After `tools/explore.py show-root-canopy --all --pictures`: its pictures, small, into progress/pictures and the hand-over's list."""
import json
import subprocess
import sys

from PIL import Image

from place import CITY, HERE, ROOT

out = HERE/"progress/pictures"
out.mkdir(parents=True, exist_ok=True)
for s in json.loads((HERE/"scenes.json").read_text())["scenes"]:
    for i, v in enumerate(s["views"][:8]):
        f = ROOT/f"work/explore/{CITY}/pictures/{s['id']}-{i+1}.jpg"
        p = out/f"{s['id']}-{i+1}.jpg"
        Image.open(f).convert("RGB").resize((1120, 630), Image.LANCZOS).save(p, quality=78)
        a = [sys.executable, str(ROOT/"tools/handover.py"), "add", CITY, "--picture", str(p)]
        if v.get("room"):
            a += ["--room", v["room"]]
        else:
            a += ["--eye="+",".join(map(str, v["eye"])), "--look="+",".join(map(str, v["look"])), "--origin=0,0"]
        r = subprocess.run(a+["--what", v["name"]], capture_output=True, text=True)
        if r.returncode:
            print(p.name, (r.stdout+r.stderr).strip()[-300:])
