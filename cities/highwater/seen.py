"""python cities/highwater/seen.py     Enters every gallery picture in the hand-over's list (tools/handover.py), with the eye and the look it was drawn from. What readers have said of it, and its cures, stay as they are."""
import json
import subprocess
import sys
from pathlib import Path

import below
import views

HERE = Path(__file__).resolve().parent
OUT = dict(steps="35-steps", skin="36-skin", moss_side="37-moss-side", road="02-road", west="03-west", line="04-line", under="06-under", ramp="07-ramp", foot="08-foot", shrine="09-shrine", flower="10-flower", room="12-room", fire="13-fire", boat="14-boat",
           deck5="15-deck", net="16-net", heap="17-reed", nine="18-broken", beard="19-moss", hole_side="20-hole", hole="28-hole-front", bank="29-bank", shells="31-shells", lap8="32-planks", under7="33-under-seven")
IN = dict(foot="21-foot-of-the-way", leaves="22-leaves", beach="23-beach", throat="24-throat", house="25-house", porch="26-porch", room="27-room", room2="30-room-back", behind="34-broad-leaf")


def main():
    seen = HERE/"draft/seen.json"
    said = {r["picture"]: {k: r[k] for k in ("was", "read", "says", "meant") if k in r} for r in json.loads(seen.read_text())} if seen.is_file() else {}
    title = {r["file"]: r["title"] for r in map(json.loads, (HERE/"progress/gallery/captions.jsonl").read_text().splitlines())}
    tool = [sys.executable, str(HERE.parents[1]/"tools/handover.py"), "add", "highwater"]
    say = lambda p: ",".join(str(v) for v in p)
    for names, room in ((OUT, None), (IN, "Cavern")):
        for v, f in names.items():
            f = f"h{f}.jpg"
            where = ["--room", room] if room else ["--eye="+say(views.VIEWS[v][0]), "--look="+say(views.VIEWS[v][1]), "--origin=-112000,166185"]
            subprocess.run([*tool, "--picture", f"cities/highwater/progress/gallery/{f}", *where, "--what", title.get(f, "")], check=True)
    rows = [{**r, **said.get(r["picture"], {})} for r in json.loads(seen.read_text())]       # `add` writes a row anew
    seen.write_text("[\n"+",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)+"\n]\n")


if __name__ == "__main__":
    main()
