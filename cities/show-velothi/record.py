"""Register one explorer sitting. The pictures stay in the local work folder."""
import json
import subprocess
import sys
from pathlib import Path

city = "show-velothi"
refresh = "--refresh" in sys.argv
scene, *extras = [v for v in sys.argv[1:] if v != "--refresh"]
rows = json.loads(Path(__file__).with_name("scenes.json").read_text())["scenes"]
row = next(q for q in rows if q["id"] == scene)
def cameras():
    for i, view in enumerate(row["views"], 1):
        yield f"{scene}-{i}", view
    groups = json.loads(Path(__file__).with_name("review.json").read_text())
    for name in extras:
        for i, (title, room, eye, look, lens) in enumerate(groups[name], 1):
            yield f"{name}-{i}", dict(name=title, eye=eye, look=look, **({"room": room} if room else {}))


if refresh:
    # Recompute sight lines after moving a piece or camera. Preserve the
    # stranger's reading, including every earlier finding and its cure.
    sys.path.insert(0, "tools")
    import handover as h
    draft = h.folder(city)
    seen = h.load(draft)
    known = {Path(r["picture"]).stem: r for r in seen}
    pieces = h.big(draft)
    for name, view in cameras():
        if "room" not in view:
            eye, look = [[h.UNITS*x for x in view[k]] for k in ("eye", "look")]
            known[name]["saw"] = h.saw(pieces, eye, look)
    h.save(draft, seen)
    raise SystemExit(0)


for name, view in cameras():
    picture = Path("work/explore")/city/"pictures"/f"{name}.jpg"
    if not picture.is_file():
        raise FileNotFoundError(picture)
    cmd = [sys.executable, "tools/handover.py", "add", city, "--picture", str(picture), "--what", view["name"]]
    if "room" in view:
        room = view["room"]
        furnish = Path(__file__).parent/"draft"/"rooms"/room/"furnish.json"
        cmd.extend(["--room", room, "--kind", json.loads(furnish.read_text())["kind"]])
    else:
        cmd.extend(["--origin=0,0", *("--"+k+"="+",".join(map(str, view[k])) for k in ("eye", "look"))])
    subprocess.run(cmd, check=True)
