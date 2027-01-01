"""python cities/show-velothi/try_.py OUT.jpg EXPR     One piece or tower of the kit on bare ground, four sides on one sheet. EXPR sees T, W, H, M."""
import importlib
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"kits/core"), str(ROOT/"kits/velothi-stone")]
import numpy as np
from PIL import Image
import vs_stock as S
from vs_stock import Mesh


def skins():
    out = {k: (S.mesh.TILE[k], (.5, .5, .5), v.get("gloss", 30), v.get("spec", .3)) for k, v in S.LOOKS.items()}
    out[S.METAL] = (*out[S.METAL][:4], None)
    return {**out, "earth": (4., (.20, .19, .14), 10, .1), "water": (4., (.03, .05, .05), 200, .8)}


def env():
    out = {"Mesh": Mesh, "math": math, "np": np}
    for k, n in dict(T="vs_tower", W="vs_wall", H="vs_hall", M="vs_made", D="vs_hide", B="vs_tomb").items():
        out[k] = importlib.import_module(n)
    return out


def main(out, expr):
    from lite.show import Stage
    q = eval(expr, env())
    P, R = (q[0], q[1]) if isinstance(q, tuple) else ({"one": lambda: q}, [("one", 0, 0, 0, 0)])
    P = {k: v() if callable(v) else v for k, v in P.items()}
    for k, m in P.items():
        print(k, m.count, len(m.parts), "sheets", len(m.boxes)+len(m.hulls), "solids")
    lo = np.min([np.array(P[k].bounds()[0])+[x, y, z] for k, x, y, a, z in R], 0)
    hi = np.max([np.array(P[k].bounds()[1])+[x, y, z] for k, x, y, a, z in R], 0)
    st = Stage(skins(), S.CUTOUT, HERE/"draft/maps", sun=(34, 215), sky=.9)
    g = Mesh()
    g.quad("earth", (-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0))
    from lite import shade
    shade.place(P, [(k, np.array([x, y, z], float), a, 1.) for k, x, y, a, z in R], extra=[np.array([[(-90, -90, 0), (90, -90, 0), (90, 90, 0)], [(-90, -90, 0), (90, 90, 0), (-90, 90, 0)]])], low=.4)
    M = {k: m.merged() for k, m in P.items()}
    if not os.environ.get("BARE"):
        st.piece("g", g.merged()); st.place("g")
    for k, m in M.items():
        st.piece(k, m)
    for k, x, y, a, z in R:
        st.place(k, (x, y, z), a)
    c, s = (lo+hi)/2, float(np.linalg.norm(hi-lo))
    ims = []
    V = os.environ.get("AT")
    size = (640, 640)
    c = np.array([float(v) for v in V.split(",")]) if V else c
    for i, a in enumerate((-115, -30, 60, 160)[:int(os.environ.get("N", 4))]):
        e = c+np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])*s*float(os.environ.get("FAR", 1.05))
        e[2] = float(os.environ.get("EYE", lo[2]+1.8+(hi[2]-lo[2])*.12))
        f = f"/tmp/try{i}.jpg"
        st.shoot(f, tuple(e), tuple(c), 34, size, 12, .3)
        ims.append(Image.open(f))
    w = Image.new("RGB", (640*len(ims), 640))
    for i, im in enumerate(ims):
        w.paste(im, (640*i, 0))
    w.thumbnail((1500, 1500))
    w.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
