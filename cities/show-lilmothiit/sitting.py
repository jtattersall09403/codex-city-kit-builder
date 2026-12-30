"""python cities/show-lilmothiit/sitting.py FOLDER     Every view that shots.py drew, put on the hand-over's list (tools/handover.py add) with its eye and look."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import land

KEY = {"den-village": "den", "kite-hall": "kites", "shell-pits": "shell", "lake-tavern": "lake", "mould-halls": "mould"}
out = HERE/"progress/seen"
out.mkdir(parents=True, exist_ok=True)
for s in json.loads((HERE/"scenes.json").read_text())["scenes"]:
    o = land.AT[KEY[s["id"]]]
    for v in s["views"]:
        n = f"{s['id']}--{v['name'].replace(' ', '-')}.jpg"
        f = Path(sys.argv[1])/n
        if not f.exists():
            print("no picture", n)
            continue
        q = out/n.replace("'", "")
        Image.open(f).convert("RGB").resize((1280, 720), Image.LANCZOS).save(q, quality=80)
        t = lambda p: "="+",".join(f"{x:.2f}" for x in p)
        row = ["--room", v["room"]] if v.get("room") else ["--eye"+t(v["eye"]), "--look"+t(v["look"]), "--origin="+f"{o[0]*land.U},{o[1]*land.U}"]
        r = subprocess.run([sys.executable, str(ROOT/"tools/handover.py"), "add", "show-lilmothiit", "--picture", str(q.relative_to(ROOT)), *row, "--what", f"{s['title']}: {v['name']}"], capture_output=True, text=True, cwd=ROOT)
        if r.returncode:
            print(n, (r.stdout+r.stderr).strip()[-300:])
