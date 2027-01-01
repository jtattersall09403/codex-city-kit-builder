"""python cities/show-root-canopy/wide.py [study ...] [--size=1280]     Each study's own view at 2560 pixels, for tools/closeup.py, into work/explore/show-root-canopy/wide/<study>.jpg.

Each view is packed by itself from what build.py last wrote, with every sheet as large as it is exported: a page that is sent halves them to fit, and bark that is sharp in the game then
reads as blurred. With no names, every pair of pairs.py; about three minutes."""
import importlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from look import as_exported
from pairs import PAIRS
from place import CITY, HERE, ROOT

out = ROOT/"work/explore"/CITY
SIZE = next((int(q[7:]) for q in sys.argv if q.startswith("--size=")), 2560)          # --size=1280 for your own look: four times as quick


def one(study):
    sys.path.insert(0, str(ROOT/"viewer/explorer"))
    pack = as_exported(importlib.import_module("pack"))
    scene, _, i = PAIRS[study].rpartition("-")
    S = next(s for s in json.loads((HERE/"scenes.json").read_text())["scenes"] if s["id"] == scene)
    v = S["views"][int(i)-1]
    S = dict(S, id=f"wide-{study}", views=[v], rooms=[v["room"]] if v.get("room") else [], **({"radius": 9} if v.get("room") else {}))
    pack.scene(pack.City(CITY, None), S, out)
    js = (ROOT/"viewer/explorer/shoot.js").read_text()          # the explorer's own way of drawing, only larger
    js = js.replace("here = __dirname", f"here = {str(ROOT/'viewer/explorer')!r}").replace("width: 1600, height: 900", f"width: {SIZE}, height: {SIZE*9//16}").replace("snapshot(1600)", f"snapshot({SIZE})").replace("path.join(out, 'pictures')", "path.join(out, 'wide')")
    assert str(SIZE) in js and "'wide'" in js
    (out/f"wide-{study}.js").write_text(js)
    r = subprocess.run(["node", str(out/f"wide-{study}.js"), str(out), S["id"], "pictures"])
    (out/"wide"/f"wide-{study}-1.jpg").replace(out/"wide"/f"{study}.jpg")
    return r.returncode


if __name__ == "__main__":
    want = [q for q in sys.argv[1:] if not q.startswith("--")] or list(PAIRS)
    (out/"wide").mkdir(parents=True, exist_ok=True)
    if len(want) == 1:
        sys.exit(one(want[0]))
    with ThreadPoolExecutor(2) as ex:
        sys.exit(any(ex.map(lambda q: subprocess.run([sys.executable, __file__, q, f"--size={SIZE}"]).returncode, want)))
