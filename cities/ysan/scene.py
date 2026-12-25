"""python cities/ysan/scene.py     What look.py draws: every piece where it stands, the ground, the water, stand-ins for the held tents. Run paint.py and plan.py first."""
import pickle

import numpy as np

import models
import plan
from stock import HERE, LOOKS, mesh

d = HERE/"draft"/"maps"
P = {k: m.merged() for k, m in models.pieces().items()}
used = {k for m in P.values() for k in m}
G = plan.heights()
Z = np.array(G["z"])
nj, ni = Z.shape
X, Y = np.meshgrid(G["x0"]+np.arange(ni)*G["step"], G["y0"]+np.arange(nj)*G["step"])
M = mesh.Mesh()
M.grid("ground", np.stack([X, Y, Z], -1), np.stack([X/4, Y/4], -1), np.where(Z < .25, .45, 1.))
W = mesh.Mesh()
W.quad("water", (-400, -400, 0), (500, -400, 0), (500, 400, 0), (-400, 400, 0))
T = mesh.Mesh()
for q in ([(-2.1, -1.7, 0), (2.1, -1.7, 0), (.2, -1.5, 3.4)], [(2.1, 2.1, 0), (-2.1, 2.1, 0), (0, 1.4, 3.3)]):
    if q[0][1] > 0:
        T.poly("tent", q)
for s in (-1, 1):
    a = [(s*2.15, -2.1, 0), (s*2.15, 2.1, 0), (0, 1.8, 3.4), (0, -2.2, 3.5)]
    T.quad("tent", *(a if s > 0 else a[::-1]))
P.update(Ground=M.merged(), Water=W.merged(), Tent=T.merged())
skins = {k: (1, (.5, .45, .38), LOOKS.get(k, {}).get("gloss", 30), LOOKS.get(k, {}).get("spec", .3)) for k in used}
skins.update(ground=(1, (.23, .19, .12), 10, .1), water=(1, (.03, .055, .05), 400, .6), tent=(1, (.30, .20, .10), 10, .1), glow=(1, (1., .8, .5), 10, .1))
R = [(k, x, y, a, z, 1.) for k, x, y, a, z, *_ in plan.seated()]
R += [("Tent", x, y, a, z, s) for n, (x, y, a, z, s) in plan.tents().items() if n != "Trader"]+[("Ground", 0, 0, 0, 0, 1.), ("Water", 0, 0, 0, 0, 1.)]
raw = lambda a: (np.asarray(a, "f4").tobytes(), tuple(int(v) for v in np.shape(a)))
R = [(r[0], *map(float, r[1:])) for r in R]
(d/"scene.pkl").write_bytes(pickle.dumps(dict(pieces={k: {q: [raw(a) for a in v] for q, v in m.items()} for k, m in P.items()}, refs=R, skins=skins, maps=str(d), head=tuple(map(float, plan.HEAD)))))
n = [(k, sum(len(v[0]) for v in P[k].values())) for k, *_ in R if k not in ("Ground", "Water", "Tent")]
print(len(n), "placed,", sum(v for _, v in n), "triangles,", sum(len(P[k]) for k, _ in n), "draws")
