"""What every file of Teel-Fen starts from: the paths, the family it is built of and the looks of its sheets."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [p for p in (str(ROOT/"kits"/"root-and-sap"), str(ROOT/"kits"/"core")) if p not in sys.path]
import grown  # noqa: E402
from grown import SKIN, STRAND, Body, tube, unit  # noqa: E402,F401
from lite import mesh  # noqa: E402

MUD, MOSS, AMBER = "RooMud", "RooMoss", "RooAmber"
mesh.TILE.update({MUD: 2.4, MOSS: 1., AMBER: 1.2})
LOOKS = {STRAND: dict(gloss=26, spec=.30, solid="wood"), SKIN: dict(gloss=34, spec=.36, solid="wood"), MUD: dict(gloss=46, spec=.38, solid="dirt"),
         MOSS: dict(gloss=12, spec=.12, cutout=True, solid="dirt"), AMBER: dict(gloss=50, spec=.5, glow=1.0, solid="wood")}
V = lambda *a: np.array(a, float)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def arrays(m):
    """All of a model's triangles."""
    return np.concatenate([r[0] for rows in m.parts.values() for r in rows])
