"""The waystation's one piece of its own: the plinth its eagle stands on, with the hollow behind its missing panel.

    NIFLY=<nifly> python cities/calvian/plinth.py     # draft/Data/meshes/Argonia/Gideon/ArgCalPlinth.nif + draft/bases.json

Squared stones with worn arrises, in the ruin family's own sheets. Metres, the ground at nought, the hollow facing south.
Tried first: the kit's Plinth (one plain cube), DucalBase (1.3 m, solid), Skyrim's Imperial blocks. None has a hollow.
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"kits"/"core"))
from lite import mesh, nif  # noqa: E402

mesh.TILE.update(freestone=2.6, oldstone=2.6, worn=2.6)
LOOKS = {k: dict(gloss=30., spec=.25) for k in ("freestone", "oldstone", "worn")}
WIDE, SIDE, DEEP = 2.4, .45, 1.1            # the body, its side walls, how far in the hollow goes
FOOT, LINTEL, CAP, TOP = .25, 1.35, 1.7, 1.95
R = random.Random(7)


def stone(M, mat, lo, hi, wear=.028, turn=None, col=1.):
    """One squared stone between two corners, its arrises worn off. turn: (3x3, origin) for a fallen one."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    c, h = (lo+hi)/2, (hi-lo)/2
    k = [min(wear*R.uniform(.7, 1.8), .3*min(h)) for _ in range(8)]
    corner = {}
    for i in range(8):
        s = np.array([1 if i >> a & 1 else -1 for a in range(3)])
        for a in range(3):          # the corner of the face across axis a
            p = h-k[i]
            p[a] = h[a]
            corner[i, a] = c+s*p
    if turn is not None:
        corner = {q: turn[0] @ (p-c)+turn[1] for q, p in corner.items()}
    mid = np.mean(list(corner.values()), 0)

    def put(*q):
        P = np.array([corner[x] for x in q])
        if mesh.normal(P) @ (P.mean(0)-mid) < 0:
            P = P[::-1]
        M.poly(mat, P, col=col)
    for a in range(3):
        b, d = (a+1) % 3, (a+2) % 3
        for s in (0, 1):
            f = [s << a | u << b | v << d for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
            put(*[(i, a) for i in f])
        for u in (0, 1):
            for v in (0, 1):
                i, j = u << b | v << d, 1 << a | u << b | v << d
                put((i, b), (j, b), (j, d), (i, d))
    for i in range(8):
        put((i, 0), (i, 1), (i, 2))


def tone():
    return R.uniform(.80, 1.)


def plinth():
    M, w = mesh.Mesh(), WIDE/2
    j = lambda: R.uniform(-.012, .012)      # no two stones sit quite flush
    # the footing, a course of long stones, most of it under the mud
    for x0, x1 in ((-1.5, -.45), (-.45, .6), (.6, 1.5)):
        for y0, y1 in ((-1.5, 0), (0, 1.5)):
            stone(M, "oldstone", (x0, y0+j(), -.6), (x1, y1+j(), FOOT+j()/2), .04, col=tone()*.9)
    # the walls about the hollow
    H = (LINTEL-FOOT)/3
    for n in range(3):
        z0, z1 = FOOT+n*H, FOOT+(n+1)*H
        cut = (-w, -.35, .5, w) if n % 2 else (-w, -.55, .2, w)
        for s in (-1, 1):
            for y0, y1 in zip(cut, cut[1:]):
                a, b = sorted((s*(w+j()), s*(w-SIDE)))
                stone(M, "worn", (a, y0, z0), (b, y1, z1), col=tone())
        m = -.2 if n % 2 else .25
        for x0, x1 in ((-w+SIDE, m), (m, w-SIDE)):
            stone(M, "worn", (x0, w-.5, z0), (x1, w+j(), z1), col=tone())
    # the core at the hollow's back, dark
    y = -w+DEEP
    M.quad("oldstone", (-w+SIDE, y, FOOT), (w-SIDE, y, FOOT), (w-SIDE, y, LINTEL), (-w+SIDE, y, LINTEL), col=.42)
    # the stones over it, the front one whole across the hollow
    stone(M, "worn", (-w, -w, LINTEL), (w, -.45, CAP), .04, col=.95)
    stone(M, "worn", (-w, -.45, LINTEL), (.1, w, CAP), col=tone())
    stone(M, "worn", (.1, -.45, LINTEL), (w, w, CAP), col=tone())
    # the cap, one corner of it gone
    o = w+.14
    stone(M, "freestone", (-o, -o, CAP), (.35, .1, TOP), .05, col=tone()*.74)
    stone(M, "freestone", (-o, .1, CAP), (-.2, o, TOP), .05, col=tone()*.74)
    stone(M, "freestone", (-.2, .1, CAP), (o, o, TOP), .05, col=tone()*.74)
    stone(M, "freestone", (.35, -o+.42, CAP), (o-.3, .1, TOP), .09, col=tone()*.7)
    # the panel that closed it, prised off and dropped flat in the mud beside the front, one end a little sunk
    t = math.radians(7)
    lean = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    a = math.radians(-24)
    spin = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    at = np.array([-2.35, -1.75, .06])
    stone(M, "freestone", (-.68, -.5, -.07), (.68, .5, .07), .03, (spin @ lean, at), .7)

    def shade(P, N):
        k = np.interp(P[:, 2], [-.1, .5, 1.2], [.55, .85, 1.])
        inside = (abs(P[:, 0]) < w-SIDE+.03) & (P[:, 1] < y+.02) & (P[:, 2] > FOOT-.05) & (P[:, 2] < LINTEL+.03)
        deep = np.clip((P[:, 1]+w)/DEEP, 0, 1)
        return np.where(inside, k*(1-.55*deep), k)
    M.shade(shade)
    M.solid((0, 0, (FOOT-.6)/2), (3, 3, FOOT+.6))
    for s in (-1, 1):
        M.solid((s*(w-SIDE/2), 0, (FOOT+LINTEL)/2), (SIDE, WIDE, LINTEL-FOOT))
    M.solid((0, (y+w)/2, (FOOT+LINTEL)/2), (WIDE-2*SIDE, w-y, LINTEL-FOOT))
    M.solid((0, 0, (LINTEL+CAP)/2), (WIDE, WIDE, CAP-LINTEL))
    M.solid((0, .1, (CAP+TOP)/2), (2*o-.1, 2*o-.3, TOP-CAP))
    M.hull([(spin @ lean) @ np.array([x, q, z])+at for x in (-.68, .68) for q in (-.5, .5) for z in (-.07, .07)])
    return M


if __name__ == "__main__":
    M = plinth()
    d = HERE/"draft"
    f = d/"Data"/"meshes"/"Argonia"/"Gideon"/"ArgCalPlinth.nif"
    print(nif.write([dict(path=f, parts=M.merged(), boxes=M.boxes, hulls=M.hulls)], r"Argonia\Gideon", LOOKS))
    lo, hi = M.bounds()
    (d/"bases.json").write_text(json.dumps({"ArgCalPlinth": dict(
        model=r"Argonia\Gideon\ArgCalPlinth.nif", sig="STAT",
        obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])}, indent=1)+"\n")
