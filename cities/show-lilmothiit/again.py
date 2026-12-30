"""python cities/show-lilmothiit/again.py FOLDER ROUND OUT HOW     After a cure: every picture that was not read as good, or HOW all of them, is set on the hand-over's list again with its new drawing, and the message for one or two strangers is written to OUT-0.md, OUT-1.md."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
D = Path("cities/show-lilmothiit/progress/seen")
folder, n, out, how = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
new = {p.name.replace("'", ""): p for p in folder.glob("*.jpg")}
rows = json.loads((ROOT/"cities/show-lilmothiit/draft/seen.json").read_text())
for r in rows:
    p = Path(r["picture"])
    base = p.stem.rpartition("-")[0] if p.stem[-1].isdigit() else p.stem
    q = D/f"{base}-{n}.jpg"
    Image.open(new[base+".jpg"]).convert("RGB").resize((1280, 720), Image.LANCZOS).save(ROOT/q, quality=80)
    subprocess.run([sys.executable, "tools/handover.py", "cured", "show-lilmothiit", p.name, how, "--picture", str(q)], check=True, capture_output=True, cwd=ROOT)
    if q != p:
        (ROOT/p).unlink(missing_ok=True)
s = subprocess.run([sys.executable, "tools/handover.py", "reader", "show-lilmothiit"], capture_output=True, text=True, cwd=ROOT).stdout
pre, rest = s.split("The pictures:\n")
L = [x for x in rest.split("\n\nAnswer")[0].splitlines() if x.startswith("- ")]
end = "\n\nAnswer"+rest.split("\n\nAnswer")[1]
note = "Not counted, whoever finds it: water, haze, mist, sky, the far edge, the bare ground far out, how bright or flat the light is or how a flame is drawn, and the plain stand-ins for things the game already holds (benches, tables, barrels, crates, bottles, bowls, food, bedding, trees and palms).\n\nThe pictures (paths from "+str(ROOT)+"):\n"
own, ctl = L[:-2], L[-2:]
half = (len(own)+1)//2
for i, part in enumerate((own[:half], own[half:])):
    Path(f"{out}-{i}.md").write_text(pre+note+"\n".join(part+ctl)+end+f"\n\nWrite those lines to {out}-{i}.jsonl. Return only the counts.")
print(len(rows), "pictures")
