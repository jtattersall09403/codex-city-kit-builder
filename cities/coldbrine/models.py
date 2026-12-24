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
FILES = dict(marshgate=dict(hedge=("hedge",), house=("house", "hedge")), coldbrine=dict(pans=("pans",), yard=("yard",), rocks=("rocks",), mine=("mine",)))
ROOT = ("land", "stock")


def _file(n):
    return next((p/f"{n}.py" for p in SRC.values() if (p/f"{n}.py").exists()), None)


def pieces(place, want=None):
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


def refs(place, want=None):
    """(piece, x, y, turn, z, scale) of everything that stands outdoors."""
    out = []
    for k in FILES[place]:
        if _file(k) is None or want and k not in want or k == "mine":
            continue
        out += importlib.import_module(k).site()
    return out
