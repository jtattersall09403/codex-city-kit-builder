"""python cities/show-root-canopy/wide.py [study ...]     Each study's own view at 2560 pixels, for tools/closeup.py, into work/explore/show-root-canopy/wide/<study>.jpg.

Run `tools/explore.py show-root-canopy --all` first: it packs the scenes, and without --all it leaves the long trunk as it was. With no names, every pair of pairs.py."""
import re
import subprocess
import sys

from pairs import PAIRS
from place import CITY, ROOT

out = ROOT/"work/explore"/CITY
want = [q for q in sys.argv[1:] if not q.startswith("--")] or list(PAIRS)
js = (ROOT/"viewer/explorer/shoot.js").read_text()          # the explorer's own way of drawing, only larger and only these views
js = js.replace("here = __dirname", f"here = {str(ROOT/'viewer/explorer')!r}").replace("width: 1600, height: 900", "width: 2560, height: 1440").replace("snapshot(1600)", "snapshot(2560)").replace("path.join(out, 'pictures')", "path.join(out, 'wide')")
js = js.replace("{ const t = Date.now(), r = await", "{ if (!ONLY.includes(`${id}-${i + 1}`)) continue; const t = Date.now(), r = await", 1)
assert "2560" in js and "ONLY" in js
SIZE = next((int(q[7:]) for q in sys.argv if q.startswith("--size=")), 2560)          # --size=1280 for your own look: four times as quick
js = js.replace("2560, height: 1440", f"{SIZE}, height: {SIZE*9//16}").replace("snapshot(2560)", f"snapshot({SIZE})")
(out/"wide").mkdir(parents=True, exist_ok=True)
(out/"wide.js").write_text(f"const ONLY = {[PAIRS[q] for q in want]!r};\n{js}")
scenes = sorted({re.sub(r"-\d+$", "", PAIRS[q]) for q in want})
runs = [subprocess.Popen(["node", str(out/"wide.js"), str(out), ",".join(q), "pictures"]) for q in (scenes[::2], scenes[1::2]) if q]
bad = sum(r.wait() for r in runs)
for q in want:
    (out/"wide"/f"{PAIRS[q]}.jpg").replace(out/"wide"/f"{q}.jpg")
sys.exit(bool(bad))
