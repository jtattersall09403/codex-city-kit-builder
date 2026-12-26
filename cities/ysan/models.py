"""Every model of Ysan, made once and remembered: a source file that has not changed is not run again."""
import hashlib
import pickle
import sys

import foot
import haul
import life
import rig
import stacks
import stone
import works
from stock import HERE, mesh

FILES = dict(giant=("form", "giant", "stone", "stock", "bands"), head=("form", "head", "stone", "stock", "bands", "works"), works=("works", "stock"), stacks=("stacks", "stock"), rig=("rig", "giant", "stock"), haul=("haul", "plan", "stock"), life=("life", "form", "giant", "head", "stock"), foot=("foot", "stacks", "plan", "form", "giant", "stone", "haul", "stock"))
MAKE = dict(giant=stone.giant_pieces, head=stone.head_piece, works=works.pieces, stacks=stacks.pieces, rig=rig.pieces, haul=haul.pieces, life=life.pieces, foot=foot.pieces)

SHARED = b"".join(p.read_bytes() for p in sorted((HERE.parents[1]/"kits"/"core"/"lite").glob("*.py")) if p.stem in ("craft", "mesh", "works"))       # a change of the shared makers remakes them too


def pieces(want=None):
    d = HERE/"draft"/"maps"
    d.mkdir(parents=True, exist_ok=True)
    out = {}
    for k, files in FILES.items():
        if want and k not in want:
            continue
        sig = hashlib.sha1(b"".join((HERE/f"{f}.py").read_bytes() for f in files)+SHARED+(HERE/"draft"/"heights.json").read_bytes()*(k in ("haul", "foot"))+repr(mesh.TILE).encode()).hexdigest()[:12]
        f = d/f"{k}.pkl"
        old = pickle.loads(f.read_bytes()) if f.exists() else (None, None)
        if old[0] != sig:
            P = {n: (m.parts, m.boxes, m.hulls) for n, m in MAKE[k]().items()}
            f.write_bytes(pickle.dumps((sig, P)))
            old = (sig, P)
            print("made", k, file=sys.stderr)
        for n, (parts, boxes, hulls) in old[1].items():
            m = mesh.Mesh()
            m.parts, m.boxes, m.hulls = parts, boxes, hulls
            out[n] = m
    return out
