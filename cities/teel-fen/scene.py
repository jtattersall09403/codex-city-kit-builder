"""python cities/teel-fen/scene.py     What look.py draws: every piece where it stands, on the ground, with the water. Paint the sheets first (models are remembered)."""
import math
import pickle

import numpy as np

import models
import plan
from stock import LOOKS, MOSS, mesh

MAPS = models.MAPS


def land():
    x0, y0, s, Z = plan.grid()
    X, Y = np.meshgrid(x0+np.arange(Z.shape[1])*s, y0+np.arange(Z.shape[0])*s)
    M = mesh.Mesh()
    M.grid("ground", np.stack([X, Y, Z], -1), np.stack([X/3.1, Y/3.1], -1), np.where(Z < .25, .55, 1.))
    W = mesh.Mesh()
    W.quad("water", (-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0))
    far = mesh.Mesh()       # the marsh going on beyond the survey, for the pictures
    e = [(-900, -900, 900, -90), (-900, 90, 900, 900), (-900, -90, -175, 90), (125, -90, 900, 90)]
    for a, b, c, d in e:
        far.quad("ground", (a, b, 1.6), (c, b, 1.6), (c, d, 1.6), (a, d, 1.6))
    return dict(Ground=M.merged(), Water=W.merged(), Beyond=far.merged())


def sedge():
    """Grass and sedge as the game's own ground cover would stand here: pictures only, never exported."""
    g = np.random.default_rng(4)
    out = []
    import yards_free as free
    for x, y, h in free.tufts(g):
        out.append(("Tuft%d" % g.integers(4), x, y, g.uniform(0, 6.28), plan.ground(x, y)-.03, h))
    return out


def tufts():
    out = {}
    for k in range(4):
        g = np.random.default_rng(k)
        M = mesh.Mesh()
        for i in range(34):
            a, r = g.uniform(0, 6.28), g.uniform(0, .20)
            b = np.array([r*math.cos(a), r*math.sin(a), 0])
            t = g.uniform(0, 6.28)
            d = np.array([math.cos(t), math.sin(t), 0])
            h, l, w = g.uniform(.35, 1.), g.uniform(.10, .55), g.uniform(.006, .012)
            s = np.array([-d[1], d[0], 0])*w
            p0, p1, p2 = b, b+d*l*.3*h+(0, 0, .62*h), b+d*l*h+(0, 0, .95*h)
            c = np.array([.60, .62, .30])*g.uniform(.45, 1.15)*np.array([g.uniform(.9, 1.35), 1, .9])
            M.quad("sedge", p0-s, p0+s, p1+s*.8, p1-s*.8, [(0, 0)]*4, np.stack([c*.35, c*.35, c, c]))
            M.tris("sedge", [p1-s*.8, p1+s*.8, p2], [(0, 0)]*3, np.stack([c, c, c*1.15]).clip(0, 1))
        out[f"Tuft{k}"] = M.merged()
    return out


def main():
    P = {k: m.merged() for k, m in models.finished().items()}
    used = {k for m in P.values() for k in m}
    P.update(land())
    P.update(tufts())
    skins = {k: (1, (.5, .45, .38), LOOKS.get(k, {}).get("gloss", 30), LOOKS.get(k, {}).get("spec", .3)) for k in used}
    skins.update(ground=(1, (.20, .175, .13), 30, .3), water=(1, (.03, .045, .035), 400, .6), sedge=(1, (1., 1., 1.), 8, .1))
    R = [(k, x, y, a, z, 1.) for k, x, y, a, z, _ in plan.seated()]
    x, y, a = plan.GATE
    z = [r for r in plan.seated() if r[0] == "Mouth"][0][4]
    R += [("Gap", x, y+.30, a, z, 1.), ("Ground", 0, 0, 0, 0, 1.), ("Water", 0, 0, 0, 0, 1.), ("Beyond", 0, 0, 0, 0, 1.)]
    R += sedge()
    import json
    (MAPS/"seated.json").write_text(json.dumps(plan.seated()))
    raw = lambda a: (np.asarray(a, "f4").tobytes(), tuple(int(v) for v in np.shape(a)))
    (MAPS/"scene.pkl").write_bytes(pickle.dumps(dict(pieces={k: {q: [raw(a) for a in v] for q, v in m.items()} for k, m in P.items()}, refs=[(r[0], *map(float, r[1:])) for r in R], skins=skins, maps=str(MAPS), cut=[MOSS])))
    n = [(k, sum(len(v[0]) for v in P[k].values())) for k, *_ in R if not k.startswith(("Ground", "Water", "Beyond", "Tuft"))]
    print(len(n), "placed,", sum(v for _, v in n), "triangles,", sum(len(P[k]) for k, _ in n), "draws")


if __name__ == "__main__":
    main()
