"""python cities/show-woven-floating/studies.py     Writes docs/identities/woven-floating/studies/studies.json and its README from the rows here. The verdict, what is still short and the squares behind it are tools/closeup.py's: they are kept as it wrote them."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT/"docs/identities/woven-floating/studies"
# name: of, price, take, leave, rounds, verdict
R = json.loads((D/"rows.json").read_text())
had = {r["picture"]: r for r in json.loads((D/"studies.json").read_text())} if (D/"studies.json").exists() else {}
KEPT = "against", "verdict", "says", "close"
out = [{**dict(of=r["of"], picture=f"{k}.jpg", price=r["price"], take=r["take"], leave=r["leave"], against=f"cities/show-woven-floating/progress/pairs/{k}.jpg", verdict="short", says="not yet held square by square"),
        **({q: had[f"{k}.jpg"][q] for q in KEPT if q in had[f"{k}.jpg"]} if had.get(f"{k}.jpg", {}).get("close") else {})} for k, r in R.items()]
(D/"studies.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)+"\n")
said = {r["picture"]: r for r in out}
T = ["# The studies of woven reed and floating villages", "", "*Written by `python cities/show-woven-floating/studies.py` from `rows.json`. Change that, not this page.*", "",
     "Three came with the brief. The other fourteen were made on 30 December 2026 with `google/nano-banana-3/edit` at 1K, 16 to 9, each at its first try, for "
     f"{sum(r['price'] for r in R.values()):.2f} dollars in all. Our own picture of the same view was the reference, so shape and layout are ours and the study shows what was missing.", "",
     "Every prompt opened: \"A Skyrim Special Edition in-game screenshot, HUD hidden, with the best high resolution mods. Repaint this view of my own built scene, same camera, same buildings in the same places and shapes. Raise detail, depth, wear and how lived in it is.\" "
     "It closed with what must not be there: people, text, Nordic or East Asian forms, chairs. Between them stood the words under **Asked for**.", ""]
for k, r in R.items():
    T += [f"## {k}.jpg", "", f"Shows: {', '.join(r['of'])}. Price: {r['price']:.3f}.", ""]
    if r.get("asked"): T += [f"**Asked for**: {r['asked']}", ""]
    T += [f"**Judged**: {r['judged']}", "", f"**Taken**: {r['take']}.", "", f"**Left out**: {r['leave']}.", "", *([f"**Rounds**: {r['rounds']}", ""] if r.get("rounds") else []), f"**Held against it**: {said[k+'.jpg']['verdict']}. {said[k+'.jpg']['says']}", ""]
(D/"README.md").write_text("\n".join(T).rstrip()+"\n")
print(len(out), "studies,", sum(r["verdict"] == "equal" for r in out), "equalled")
