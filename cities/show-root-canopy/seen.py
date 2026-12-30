"""python cities/show-root-canopy/seen.py     After `tools/explore.py show-root-canopy --all --pictures`: its pictures, small, into progress/pictures and the hand-over's list."""
import json
import subprocess
import sys

from PIL import Image

from place import CITY, HERE, ROOT

DRAFT = HERE/"draft/seen.json"
before = {r["picture"].split("/")[-1]: r for r in json.loads(DRAFT.read_text())} if DRAFT.exists() else {}          # what a reader said of the last picture of each view stays beside the new one
how = " ".join(sys.argv[1:])          # what was done since, in a sentence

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
rows = json.loads(DRAFT.read_text())
for r in rows:
    r["picture"] = f"cities/{CITY}/progress/pictures/"+r["picture"].split("/")[-1]
    o = before.get(r["picture"].split("/")[-1])
    if o and o.get("read") and how:
        r["was"] = o.get("was", [])+[dict(picture=o["picture"].split("/")[-1], read=o["read"], says=o.get("says", ""), cured=how)]
    elif o and o.get("was"):
        r["was"] = o["was"]
DRAFT.write_text("[\n"+",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)+"\n]\n")
