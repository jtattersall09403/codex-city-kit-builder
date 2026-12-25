"""What every file of Teel-Fen starts from: the paths, the family it is built of and the looks of its sheets."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:] = [str(ROOT/"kits"/"core"), str(ROOT/"kits"/"root-and-sap")]+[p for p in sys.path if Path(p).name not in ("core", "root-and-sap")]          # core first: root-and-sap has a sheets.py of its own
import grown  # noqa: E402
from grown import SKIN, STRAND, Body, tube, unit  # noqa: E402,F401
from lite import mesh  # noqa: E402
from sheets import field, moss  # noqa: E402

MUD, MOSS, AMBER = "RooMud", "RooMoss", "RooAmber"
mesh.TILE.update({MUD: 2.4, MOSS: 1., AMBER: .34})
LOOKS = {STRAND: dict(gloss=26, spec=.30, solid="wood"), SKIN: dict(gloss=34, spec=.36, solid="wood"), MUD: dict(gloss=46, spec=.38, solid="dirt"),
         MOSS: dict(gloss=12, spec=.12, cutout=True, solid="dirt"), AMBER: dict(gloss=50, spec=.5, glow=1.0, solid="wood")}


def hanging(out=HERE/"draft"/"maps"):
    """The library's hanging moss, browner and greener than it comes, as the shade in the crocodile and the marsh would have it."""
    if (out/"RooMoss.key").exists():
        return
    C, h, s, m, *more = moss.moss(9, (58, 58, 34), (150, 152, 88), (128, 104, 66))
    field.save(out, MOSS, C, h, s, m, *more)
    (out/"RooMoss.png").write_bytes((out/"RooMoss_d.png").read_bytes())
    (out/"RooMoss.key").write_text("moss.moss 9\n")


V = lambda *a: np.array(a, float)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def arrays(m):
    """All of a model's triangles."""
    return np.concatenate([r[0] for rows in m.parts.values() for r in rows])


def double(T):
    """Which faces have a second face three millimetres behind them that looks the other way."""
    from scipy.spatial import cKDTree
    T = np.asarray(T, float)
    N = unit(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]))
    out = np.zeros(len(T), bool)
    C = T.mean(1)
    for i, j in cKDTree(C).query_pairs(.0034):
        if (N[i]*N[j]).sum() < -.98:
            out[i] = out[j] = True
    return out


def close(P, eyes, where=None):
    """A face whose back somebody can see gets a second face there, so nothing shows through. P: {key: model}; where: {key: [(x, y, turn, z), ...]}, at the middle when left out."""
    from lite import faces
    T, own = [], []
    for k, m in P.items():
        for x, y, a, z in (where or {}).get(k, [] if where else [(0, 0, 0, 0)]):
            for mat, rows in m.parts.items():
                for j, q in enumerate(rows):
                    T.append(q[0] @ spin(a).T+(x, y, z))
                    own += [(k, mat, j, i) for i in range(len(q[0]))]
    todo = {}
    T = np.concatenate(T)
    twice = double(T)
    for i in faces.backs(T, eyes):
        k, mat, j, f = own[i]
        if mat != MOSS and not twice[i]:
            todo.setdefault((k, mat, j), set()).add(f)
    for (k, mat, j), f in todo.items():
        q, f = P[k].parts[mat][j], sorted(f)
        t, uv, col, n = (np.asarray(a)[f][:, ::-1] for a in q)
        g = unit(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]))
        P[k].parts[mat].append((t+g[:, None]*.003, uv, col, -n))          # three millimetres behind the first, so neither ever lies in the other
    return sum(len(f) for f in todo.values())
