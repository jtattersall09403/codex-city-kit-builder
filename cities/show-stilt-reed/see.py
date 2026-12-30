"""python cities/show-stilt-reed/see.py SCENE [view ...]     One scene drawn from its working views into draft/out. BIG=1 for a large picture, HOUR=dusk for another hour."""
import importlib
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from base import KIT, grid  # noqa: E402


def draw(pkl, out, views, big=False):
    r = subprocess.run(["blender", "-b", "--python-exit-code", "1", "-P", str(KIT/"look.py"), "--", str(pkl), str(out), *views], capture_output=True, text=True, env={**os.environ, **({"BIG": "1"} if big else {})})
    if r.returncode:
        raise SystemExit("\n".join((r.stdout+r.stderr).splitlines()[-25:]))


def scene(name):
    M = importlib.import_module(name)
    s = M.build()
    X, Y = grid(-46, -46, 46, 46, 1.)
    s.shot(HERE/"draft"/"out"/f"{name}.pkl", M.VIEWS, HERE/"draft"/"maps", os.environ.get("HOUR", getattr(M, "HOUR", "day")), ground=(X, Y, M.ground(X, Y)), water=((-160, -160, 160, 160), 0.), exposure=getattr(M, "EXPOSURE", 0.))
    print(name, len(s.refs), "placed,", len(s.made), "models,", s.triangles(), "triangles,", sum(len(s.made[r["key"]].parts) for r in s.refs), "draws; heaviest", sorted(((m.count, k) for k, m in s.made.items()), reverse=True)[:4])
    return M


if __name__ == "__main__":
    n, *v = sys.argv[1:]
    M = scene(n)
    v = v or list(M.VIEWS)
    draw(HERE/"draft"/"out"/f"{n}.pkl", HERE/"draft"/"out", v, bool(os.environ.get("BIG")))
    from PIL import Image
    ims = [Image.open(HERE/"draft"/"out"/f"{k}.jpg") for k in v]
    w = 1000 if len(ims) > 1 else 1600
    h = w*ims[0].height//ims[0].width
    c = min(2, len(ims))
    S = Image.new("RGB", (w*c, h*((len(ims)+c-1)//c)))
    [S.paste(i.resize((w, h)), (k % c*w, k//c*h)) for k, i in enumerate(ims)]
    S.save(HERE/"draft"/"out"/f"_{n}.jpg", quality=86)
