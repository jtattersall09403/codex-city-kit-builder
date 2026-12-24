"""What the pictures show where the game's own furniture will stand, by its measured outline. Never exported."""
import json
from pathlib import Path

import numpy as np

from furnish import check
from stock import FIBRE, SEA, TIMBER, mesh

ROOMS = Path(__file__).resolve().parents[1]/"draft"/"rooms"
CLAY = (.55, .36, .24)
OF = {"sleeping pallet": (FIBRE, (.95, .88, .72)), "rush rug": (FIBRE, (.8, .74, .6)), "net basket": (FIBRE, (.55, .5, .4)), "rope coil": (FIBRE, (.8, .7, .5)), "lidded basket": (FIBRE, (.85, .7, .45)), "wide basket": (FIBRE, (.6, .55, .45)),
      "tall jar": ("clay", CLAY), "murk jar": ("clay", (.34, .26, .2)), "great urn": ("clay", (.42, .38, .33)), "woven urn": ("clay", (.42, .50, .55)), "painted urn": ("clay", (.52, .40, .30))}


def furniture(name, inv=None):
    """All that stands in a room, as one mesh; inv takes the room's own metres to the frame it is drawn in."""
    d = ROOMS/name
    record, furnish = (json.loads((d/f).read_text()) for f in ("room.json", "furnish.json"))
    shell = d/"shell.npy"
    _faults, room = check.check(record, furnish, check.read_solids(d/"solids.json"), drawn=np.load(shell) if shell.exists() else None)
    M = mesh.Mesh()
    inv = inv or (lambda q: q)
    for t in room.things.values():
        if t.piece.get("run") or not hasattr(t, "layers"):
            continue
        mat, tint = OF.get(t.row["piece"], (TIMBER, (.9, .8, .7)))
        for a, b, outs in t.layers():
            for o in outs:
                q = np.asarray(o, float)
                if ((q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]).sum()) < 0:
                    q = q[::-1]
                for u, v in zip(q, np.roll(q, -1, 0)):
                    if np.linalg.norm(u-v) > 1e-3:
                        M.quad(mat, *[inv(np.array(p)) for p in ((*u, a), (*v, a), (*v, b), (*u, b))], None, tint)
                M.poly(mat, [inv(np.array([*k, b])) for k in q], None, tint) if len(q) > 2 else None
    return M
