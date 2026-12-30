"""python cities/show-lilmothiit/shots.py OUT scene:view,view [scene:view ...]     The explorer's own pictures of chosen views of packed scenes, any number, named for the view. `scene:` alone draws them all."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CITY = "show-lilmothiit"


def one(city, scene, want, n):
    """A copy of the packed scene with only these views, so that two draws at once never meet."""
    J = json.loads((ROOT/"work/explore"/city/scene/"scene.json").read_text())
    V = [v for v in J["views"] if not want or v["name"] in want]
    miss = set(want)-{v["name"] for v in V}
    if miss:
        raise SystemExit(f"{scene}: no view called {miss}: {[v['name'] for v in J['views']]}")
    P = []
    for k in range(0, len(V), 8):
        d = ROOT/"work/explore"/f"shots-{n}-{k}"
        shutil.rmtree(d, ignore_errors=True)
        (d/scene).mkdir(parents=True)
        for f in (ROOT/"work/explore"/city/scene).glob("*.bin"):
            (d/scene/f.name).symlink_to(f)
        (d/scene/"scene.json").write_text(json.dumps({**J, "views": V[k:k+8]}))
        P.append((subprocess.Popen(["node", str(ROOT/"viewer/explorer/shoot.js"), str(d), scene, "pictures"], stdout=subprocess.DEVNULL), d, V[k:k+8]))
    return P


def draw(out, rows):
    """rows: (city, scene, views)."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    P = [p+(s,) for n, (c, s, v) in enumerate(rows) for p in one(c, s, v, f"{c}-{n}")]
    for p, d, V, s in P:
        p.wait()
        for i, v in enumerate(V):
            f = d/"pictures"/f"{s}-{i+1}.jpg"
            if f.exists():
                shutil.copy(f, out/f"{s}--{v['name'].replace(' ', '-')}.jpg")
        shutil.rmtree(d)


if __name__ == "__main__":
    draw(sys.argv[1], [(CITY, a.partition(":")[0], [v for v in a.partition(":")[2].split(",") if v]) for a in sys.argv[2:]])
