"""Every model of both places, made once and remembered: a source file that has not changed is not run again."""
import hashlib
import importlib
import pickle
import sys
from pathlib import Path

from stock import HERE, mesh

SRC = dict(coldbrine=HERE, marshgate=HERE.parent/"marshgate")
sys.path.insert(1, str(SRC["marshgate"]))
# place: {module: files its models hang on}
FILES = dict(marshgate=dict(hedge=("hedge",), house=("house", "hedge")), coldbrine=dict(pans=("pans",), yard=("yard",), rocks=("rocks", "salt"), joinery=("joinery", "salt")))
ROOT = ("land", "stock")


def _file(n):
    return next((p/f"{n}.py" for p in SRC.values() if (p/f"{n}.py").exists()), None)


def raw(place, want=None):
    d = HERE/"draft"/"maps"
    d.mkdir(parents=True, exist_ok=True)
    out = {}
    for k, files in FILES[place].items():
        if _file(k) is None or want and k not in want:
            continue
        sig = hashlib.sha1(b"".join(_file(f).read_bytes() for f in (*files, *ROOT))).hexdigest()[:12]
        f = d/f"{k}.pkl"
        old = pickle.loads(f.read_bytes()) if f.exists() else (None, None)
        if old[0] != sig:
            P = {n: (m.parts, m.boxes, m.hulls) for n, m in importlib.import_module(k).pieces().items()}
            f.write_bytes(pickle.dumps((sig, P)))
            old = (sig, P)
            print("made", k, file=sys.stderr)
        for n, (parts, boxes, hulls) in old[1].items():
            m = mesh.Mesh()
            m.parts, m.boxes, m.hulls = parts, boxes, hulls
            out[n] = m
    return out


def eyes(place):
    """Where walkers look from: every view, and every nine metres of open ground."""
    import land
    import numpy as np
    import views
    from shapely import distance, points
    from shapely.geometry import box
    from shapely.affinity import rotate, translate
    E = [v[0] for k, v in views.VIEWS.items() if not k.startswith(("afar", "hedge_far"))]
    u = lambda e: float(land.hedge_su(*e[:2])[1])
    if place == "marshgate":
        E = [e for e in E if u(e) < 25]
        return E+[land.hedge(s, v, max(float(land.ground(*land.hedge(s, v)[:2])), -.9)+1.65) for s in np.arange(-6, land.HLEN+8, 7) for v in (-14, -9, 0, 9, 14)]
    B = [translate(rotate(box(-w, -d, w, d), a, origin=(0, 0), use_radians=True), x, y) for (x, y, a, _), w, d in ((land.YARD["PanHouse"], 9.6, 4.), (land.YARD["Hut"], 3.5, 2.8), (land.YARD["Shed"], 4.8, 3.1))]
    E = [e for e in E if u(e) > 15]
    for x in np.arange(-66, 60, 9.):
        for y in np.arange(-32, 100, 9.):
            if all(distance(b, points(x, y)) > .3 for b in B):
                E.append((x, y, float(land.ground(x, y))+1.65))
    return E


def pieces(place, want=None):
    """The models as they are drawn, exported and checked. want: a few modules only, as made, for a quick look."""
    P = raw(place, want)
    if want:
        return P
    import mend
    return mend.mend(P, refs(place), eyes(place), place)


def refs(place, want=None):
    """(piece, x, y, turn, z, scale) of everything that stands outdoors."""
    out = []
    for k in FILES[place]:
        if _file(k) is None or want and k not in want:
            continue
        out += importlib.import_module(k).site()
    return out
