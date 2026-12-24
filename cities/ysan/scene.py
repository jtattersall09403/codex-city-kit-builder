"""python cities/ysan/scene.py SHEETS     What look.py draws: every piece, the ground, the water, stand-ins for the held tents. SHEETS: the game's own copies."""
import pickle
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import plan
import stacks
import works
from stock import HERE, LOOKS, mesh

d = HERE/"draft"/"maps"
d.mkdir(parents=True, exist_ok=True)
P = {k: m.merged() for k, m in {**stacks.pieces(), **works.pieces()}.items()}
used = {k for m in P.values() for k in m}
for k in ('YsaFibre', 'YsaStone'):       # ours, as painted
    (d/f'{k}.png').write_bytes((d/f'{k}_d.png').read_bytes())
for k in used:
    for e in ("", "_n"):
        f = Path(sys.argv[1])/f"{k}{e}.dds"
        if f.exists() and not (d/f"{k}{e}.png").exists():
            Image.open(f).save(d/f"{k}{e}.png")
G = plan.heights()
Z = np.array(G["z"])
nj, ni = Z.shape
X, Y = np.meshgrid(G["x0"]+np.arange(ni)*G["step"], G["y0"]+np.arange(nj)*G["step"])
M = mesh.Mesh()
M.grid("ground", np.stack([X, Y, Z], -1), np.stack([X/4, Y/4], -1), np.where(Z < .25, .45, 1.))
W = mesh.Mesh()
W.quad("water", (-400, -400, 0), (500, -400, 0), (500, 400, 0), (-400, 400, 0))
T = mesh.Mesh()
T.poly("tent", [(-2.6, -2.5, .42), (2.6, -2.5, .42), (.2, -2.2, 4.1)])
for s in (-1, 1):
    a = [(s*2.7, -2.6, .42), (s*2.7, 2.6, .42), (0, 2.2, 4.2), (0, -2.8, 4.3)]
    T.quad("tent", *(a if s > 0 else a[::-1]))
P.update(Ground=M.merged(), Water=W.merged(), Tent=T.merged())
skins = {k: (1, (.5, .45, .38), LOOKS.get(k, {}).get("gloss", 30), LOOKS.get(k, {}).get("spec", .3)) for k in used}
skins.update(ground=(1, (.10, .115, .05), 10, .1), water=(1, (.03, .055, .05), 400, .6), tent=(1, (.30, .20, .10), 10, .1), glow=(1, (1., .8, .5), 10, .1))
R = [(k, x, y, a, z) for k, x, y, a, z, *_ in plan.seated()]
R += [("Tent", x, y, a, z) for k, x, y, a, z in R if k == "Platform"]+[("Ground", 0, 0, 0, 0), ("Water", 0, 0, 0, 0)]
(d/"scene.pkl").write_bytes(pickle.dumps(dict(pieces={k: {q: [a.tolist() for a in v] for q, v in m.items()} for k, m in P.items()}, refs=R, skins=skins, maps=str(d))))
print(len(R), "placed,", sum(len(v[0]) for k, *_ in R if k in P and k not in ("Ground", "Water") for v in P[k].values()), "triangles")
