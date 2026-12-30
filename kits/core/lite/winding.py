"""Round things that were drawn inside out. The game and the explorer draw one side of a triangle, Blender draws both, so a root whose
faces look in shows its far wall there and passes here.

    winding.inward(mesh, but=())        [(material, triangles, middle)] of every closed run of triangles whose volume is below nothing

A run is what one call laid down (a grid, a set of tris). A room, a tunnel or a well is meant to look in: leave it out, or name its sheet in `but`."""
import numpy as np


def inward(m, but=(), least=16, open_=.2):
    out = []
    for mat, rows in m.parts.items():
        if mat in but: continue
        for P, *_ in rows:
            T = np.asarray(P, float).reshape(-1, 3, 3)
            if len(T) < least: continue
            n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])/2; area = np.linalg.norm(n, axis=1).sum(); c = T.mean((0, 1))
            if area > 0 and np.linalg.norm(n.sum(0)) < open_*area and ((T.mean(1)-c)*n).sum()/3 < -8e-4*area**1.5: out.append((mat, len(T), c.round(2).tolist()))
    return out
