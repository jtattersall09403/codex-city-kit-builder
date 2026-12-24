"""Every model of Highwater, made once and remembered: a source file that has not changed is not run again."""
import hashlib
import pickle
import sys

import cave
import dress
import flower
import home
import leaves
import plan
from stock import HERE, mesh
from lite import collide

FILES = dict(leaves=("leaf", "leaves", "moss", "planks", "stock", "plan"), flower=("leaf", "flower", "stock"), home=("home", "stock"), dress=("dress", "home", "plan", "leaves", "stock"), cave=("cave", "sculpt", "throat", "afloat", "plan", "leaf", "stock"))
MAKE = dict(leaves=lambda: leaves.pieces(plan.ground), flower=lambda: dict(Flower=flower.shell()), home=home.pieces, dress=dress.pieces, cave=cave.pieces)


def pieces(want=None):
    d = HERE/"draft"/"maps"
    d.mkdir(parents=True, exist_ok=True)
    out = {}
    for k, files in FILES.items():
        if want and k not in want:
            continue
        sig = hashlib.sha1(b"".join((HERE/f"{f}.py").read_bytes() for f in files)+repr(mesh.TILE).encode()+(HERE.parents[1]/"kits/core/lite/collide.py").read_bytes()).hexdigest()[:12]
        f = d/f"{k}.pkl"
        old = pickle.loads(f.read_bytes()) if f.exists() else (None, None)
        if old[0] != sig:
            P = {n: (m.parts, m.boxes, collide.level_or_three(m.hulls)) for n, m in MAKE[k]().items()}
            f.write_bytes(pickle.dumps((sig, P)))
            old = (sig, P)
            print("made", k, file=sys.stderr)
        for n, (parts, boxes, hulls) in old[1].items():
            m = mesh.Mesh()
            m.parts, m.boxes, m.hulls = parts, boxes, hulls
            out[n] = m
    return out
