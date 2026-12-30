"""python cities/teel-fen/scene.py [--bare]     What look.py draws: every piece where it stands, on the ground, with the water. Paint the sheets first (models are remembered)."""
import math
import pickle

import numpy as np

import models
import plan
from stock import LOOKS, MOSS, mesh

MAPS = models.MAPS


def green(X, Y, Z):
    """The colour of the open marsh in the pictures: short growth over mud, bare where people walk and by the water."""
    n = np.sin(X*.21+2*np.sin(Y*.13))+np.sin(Y*.27+1.3*np.sin(X*.17))+.6*np.sin(X*.83+np.sin(Y*.6)*2)*np.sin(Y*.71)
    k = np.clip(.62+.25*n, 0, 1)*np.clip((Z-.15)/.5, 0, 1)
    way = np.array([plan.walked(x, y) for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape)
    k = np.where(way, k*.15, k)[..., None]
    return np.array([1.05, 1., .95])*(1-k)+np.array([.62, 1.05, .42])*k-np.where(Z < .25, .35, 0)[..., None]


def land():
    x0, y0, s, Z = plan.grid()
    X, Y = np.meshgrid(x0+np.arange(Z.shape[1])*s, y0+np.arange(Z.shape[0])*s)
    M = mesh.Mesh()
    ax = 0 if abs(X[1, 0]-X[0, 0]) > 1e-6 else 1          # the two banks of the slump are steep: the mud is laid on them by its true length, and not drawn out
    s = np.cumsum(np.hypot(np.diff(X, axis=ax, prepend=X[:1] if ax == 0 else X[:, :1]), np.diff(Z, axis=ax, prepend=Z[:1] if ax == 0 else Z[:, :1])), axis=ax)
    s = s-np.take(s, [int(np.argmin(abs((X[:, 0] if ax == 0 else X[0])-plan.GATE[0])))], axis=ax)+plan.GATE[0]
    k = np.clip(3-np.hypot(X-plan.GATE[0], Y-plan.GATE[1]+7.2)/6, 0, 1)
    M.grid("ground", np.stack([X, Y, Z], -1), np.stack([(X+k*(s-X))/3.1, Y/3.1], -1), green(X, Y, Z))
    W = mesh.Mesh()
    W.quad("water", (-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0))
    far = mesh.Mesh()       # the marsh going on beyond the survey, for the pictures
    e = lambda lo, hi: np.r_[lo-800, lo-300, lo-90, lo-25, np.linspace(lo, hi, 40), hi+25, hi+90, hi+300, hi+800]
    ex, ey = e(x0, X[0, -1]), e(y0, Y[-1, 0])
    A, B = np.meshgrid(ex, ey)
    cx, cy = A.clip(x0, X[0, -1]), B.clip(y0, Y[-1, 0])
    out = np.hypot(A-cx, B-cy)
    E = plan.ground(cx, cy)
    E = E+(1.1-E)*np.clip(out/60, 0, 1)
    Q = np.stack([A, B, E], -1)
    for u, v in ((slice(0, 5), slice(None)), (slice(43, None), slice(None)), (slice(4, 44), slice(0, 5)), (slice(4, 44), slice(43, None))):
        far.grid("ground", Q[u, v], Q[u, v, :2]/3.1, green(A, B, E)[u, v])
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
    skins.update(ground=(1, (.20, .175, .13), 6, .04), water=(1, (.03, .045, .035), 400, .6), sedge=(1, (1., 1., 1.), 8, .1))
    R = [(k, x, y, a, z, 1.) for k, x, y, a, z, _ in plan.seated()]
    x, y, a = plan.GATE
    z = [r for r in plan.seated() if r[0] == "Mouth"][0][4]
    R += [("Gap", x, y+.30, a, z, 1.), ("Ground", 0, 0, 0, 0, 1.), ("Water", 0, 0, 0, 0, 1.), ("Beyond", 0, 0, 0, 0, 1.)]
    R += sedge()
    import json
    import sys
    if "--bare" not in sys.argv and (MAPS/"shown.pkl").exists():          # --bare: before it was dressed
        more, stand = pickle.loads((MAPS/"shown.pkl").read_bytes())
        P.update(more)
        R += stand
        skins["leaf"] = (1, (.85, .85, .85), 6, .04)
        skins.update({k: (1, (.5, .45, .38), 30, .3) for m in more.values() for k in m if k != "leaf"})
    (MAPS/"seated.json").write_text(json.dumps(plan.seated()))
    raw = lambda a: (np.asarray(a, "f4").tobytes(), tuple(int(v) for v in np.shape(a)))
    (MAPS/"scene.pkl").write_bytes(pickle.dumps(dict(pieces={k: {q: [raw(a) for a in v] for q, v in m.items()} for k, m in P.items()}, refs=[(r[0], *map(float, r[1:])) for r in R], skins=skins, maps=str(MAPS), cut=[MOSS])))
    n = [(k, sum(len(v[0]) for v in P[k].values())) for k, *_ in R if not k.startswith(("Ground", "Water", "Beyond", "Tuft", "Grown", "Kit"))]
    print(len(n), "placed,", sum(v for _, v in n), "triangles,", sum(len(P[k]) for k, _ in n), "draws")


if __name__ == "__main__":
    main()
