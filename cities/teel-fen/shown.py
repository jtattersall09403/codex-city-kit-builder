"""python cities/teel-fen/shown.py     What dresses the place, for the pictures only: the pieces of our own dressing kit where furnish.json has them, and plants drawn
leaf by leaf where plants.json has a row. Nothing here is exported: the game puts its own plants on the rows. Writes maps/shown.pkl, which scene.py adds."""
import json
import math
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE/"draft"
KIT = HERE.parent/"dressing"
IDS = {q["word"].rsplit(",", 1)[0] for q in json.loads((KIT/"draft"/"pieces.json").read_text())["pieces"].values() if q["make"] == "Argonian"}


def blade(out, base, d, long, wide, rise, fall, col, fold=.35, n=5):
    """One leaf: folded along its middle, rising and then going over."""
    t = np.linspace(0, 1, n)
    s = np.array([-d[1], d[0], 0.])
    P = base+np.outer(t*long, d)+np.outer(rise*t-fall*t**2, (0, 0, 1.))
    w = wide*np.sin(np.pi*np.clip(t*.86+.10, 0, 1))**.8
    w[-1] = .001
    L, R = P-np.outer(w, s)+np.outer(w*fold, (0, 0, 1)), P+np.outer(w, s)+np.outer(w*fold, (0, 0, 1))
    c = np.outer(.55+.5*t, col)
    for A, B, ca in ((L, P, 1.), (P, R, .82)):
        for i in range(n-1):
            out.append((A[i], B[i], B[i+1], c[i]*ca, c[i+1]*ca))
            out.append((A[i], B[i+1], A[i+1], c[i]*ca, c[i+1]*ca))


def broad(out, base, d, long, wide, rise, fall, col, n=9):
    """One wide leaf: a stalk's trough opening to a blade with a pale rib, waved at its rim."""
    t = np.linspace(0, 1, n)
    s = np.array([-d[1], d[0], 0.])
    P = base+np.outer(t*long, d)+np.outer(rise*t-fall*t**2.4, (0, 0, 1.))
    w = wide*(.16+.84*np.sin(np.pi*np.clip(t*.80+.16, 0, 1))**1.3)*np.where(t > .99, .02, 1)
    X = []
    for v in (-1, -.5, 0, .5, 1):
        X.append(P+np.outer(w*v, s)+np.outer(w*(.42*abs(v)*(1-.6*t)+.10*abs(v)*np.sin(t*17+v*3+long*40)), (0, 0, 1)))
    shade = np.array([.92, 1.02, 1.45, 1.0, .88])
    c = np.outer(.45+.6*t, col)
    for k in range(4):
        for i in range(n-1):
            A, B = X[k], X[k+1]
            out.append((A[i], B[i], B[i+1], c[i]*shade[k], c[i+1]*shade[k+1]))
            out.append((A[i], B[i+1], A[i+1], c[i]*shade[k], c[i+1]*shade[k]))


def plant(kind, seed):
    """One plant a metre tall, as triangles with their colours."""
    g = np.random.default_rng(seed)
    out = []
    way = lambda a: np.array([math.cos(a), math.sin(a), 0.])
    green = lambda: np.array([.30, .40, .13])*g.uniform(.75, 1.25)*np.array([g.uniform(.85, 1.25), 1, .9])
    if kind == "fern":
        for i in range(15):
            a, q = i*2.4+g.normal(0, .15), g.uniform(.55, 1.)
            d, s, col = way(a), way(a+math.pi/2), green()
            t = np.linspace(.06, 1, 20)
            P = np.outer(t*q*1.0, d)+np.outer(1.75*q*t-1.35*q*t**2, (0, 0, 1.))
            for k, (p, u) in enumerate(zip(P, t)):
                l = .24*q*math.sin(math.pi*min(1, u*.88+.10))**.7
                along = P[min(k+1, 19)]-P[max(k-1, 0)]
                along = along/np.linalg.norm(along)
                for m in (-1, 1):
                    e = s*m*.93+along*.38-np.array([0, 0, .16])
                    b = p+along*.030
                    c = col*(.55+.6*u)
                    out.append((p-along*.012, b, p+e*l*.55+along*.016, c, c*1.1))
                    out.append((p-along*.012, p+e*l*.55+along*.016, p+e*l, c, c*1.15))
            blade(out, np.zeros(3), d, q, .006, 1.75*q, 1.35*q, col*.6, 0., 8)
    elif kind == "leafy":
        for i in range(int(g.integers(15, 24))):
            q = g.uniform(.45, 1.)
            broad(out, way(i*2.4)*.04, way(i*2.4+g.normal(0, .35)), (.80*(1.2-q)+.25)*g.uniform(.8, 1.2), .055+.035*q*g.uniform(.6, 1.2), 1.75*q, .90*q*g.uniform(.7, 1.2), green()*np.array([1.05, .98, .85]))
    else:
        for i in range(9):
            a, q = i*2.4, g.uniform(.6, 1.)
            tip = way(a)*.42*q+np.array([0, 0, .95*q])
            for u in np.linspace(.25, 1, 11):
                p = tip*np.array([u**1.4, u**1.4, u])
                for _ in range(4):
                    blade(out, p, way(g.uniform(0, math.tau)), g.uniform(.10, .17), .030, g.uniform(.01, .10), .08, green()*(.6+.5*u), .3, 4)
            blade(out, np.zeros(3), way(a), .42*q, .008, .95*q, 0., np.array([.10, .07, .04]), 0., 5)
    T = np.array([(a, b, c) for a, b, c, _, _ in out], float)
    C = np.array([(p, p, q) for *_, p, q in out], float)
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    down = N[:, 2] < 0
    T[down], C[down], N[down] = T[down][:, ::-1], C[down][:, ::-1], -N[down]          # every leaf is lit from the sky, on the side it turns up
    k = np.unique(T.reshape(-1, 3).round(4), axis=0, return_inverse=True)[1].reshape(-1)          # soft over each leaf
    soft = np.stack([np.bincount(k, np.repeat(N[:, i], 3)) for i in range(3)], -1)[k]
    return T, np.zeros((len(T), 3, 2)), C, (soft/np.maximum(np.linalg.norm(soft, axis=1), 1e-9)[:, None]).reshape(-1, 3, 3)


def ours():
    """[(piece, x, y, turn, z)] of our own dressing kit's pieces that stand here."""
    out = []
    for f in sorted((D/"outdoors").glob("*/furnish.json")):
        z0 = json.loads((f.parent/"room.json").read_text())["world"][2]/70
        out += [(t["piece"], *t["pose"][:2], t["pose"][3], z0+t["pose"][2]) for t in json.loads(f.read_text())["things"] if t.get("pose") and t.get("piece") in IDS]
    return out


MAKE = '''
import sys, pickle
sys.path.insert(0, sys.argv[1])
import paint, shapes
paint.main()
out = {w: shapes.build(w, "arg").m.merged() for w in sys.argv[3:]}
pickle.dump((out, str(paint.OUT)), open(sys.argv[2], "wb"))
'''


def main():
    from PIL import Image
    maps = D/"maps"
    R = ours()
    words = sorted({r[0] for r in R})
    run = [sys.executable, "-c", MAKE, str(KIT), str(maps/"kit.pkl"), *words]
    pieces, refs = {}, []
    if words:
        subprocess.run(run, check=True, cwd=KIT)
        made, at = pickle.loads((maps/"kit.pkl").read_bytes())
        for w, m in made.items():
            pieces["Kit "+w] = m
            for k in m:
                for end in (".png", "_n.png"):
                    if (Path(at)/(k+end)).exists():
                        Image.open(Path(at)/(k+end)).save(maps/(k+end))
        refs += [("Kit "+w, x, y, a, z, 1.) for w, x, y, a, z in R]
    for kind in ("fern", "leafy", "shrub"):
        for i in range(7):
            pieces[f"Grown {kind} {i}"] = {"leaf": plant(kind, 40+i)}
    for i, p in enumerate(json.loads((D/"plants.json").read_text())):
        x, y, z = p["at"]
        refs.append((f"Grown {p['kind']} {i % 7}", (x+81000)/70, (y-141066)/70, p["turn"], z/70, p["tall"]))
    (maps/"shown.pkl").write_bytes(pickle.dumps((pieces, refs)))
    print(words, len(refs), "stand;", {k: len(m["leaf"][0]) for k, m in pieces.items() if "leaf" in m})


if __name__ == "__main__":
    main()
