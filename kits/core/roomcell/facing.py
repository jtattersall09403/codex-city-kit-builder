"""Which way every face a person can see is turned. A face seen from behind is one the game leaves undrawn.

`turned(room)` casts rays from standing eyes all over each floor and returns {(piece, material): share of all rays} for first hits on a back.
"""
from collections import Counter
from math import cos, sin
import numpy as np
import bpy                                              # noqa: F401  it carries mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .prove import S, volume

TWO = ('screen', 'tree')                                # reed and cord, drawn on both sides


def turned(room, rays=220, seed=5, where=None):
    V, F, who = [], [], []
    n = 0
    for key, x, y, z, a in room.items:
        R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
        for m, q in room.pieces[key].tri.items():
            P = np.array([t[0] for t in q]) @ R.T + (x, y, z)
            V.append(P.reshape(-1, 3))
            F += [(n + 3 * i, n + 3 * i + 1, n + 3 * i + 2) for i in range(len(P))]
            who += [(key, m)] * len(P)
            n += 3 * len(P)
    tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), F, all_triangles=True)
    V3, lo = volume(room)
    g = np.random.default_rng(seed)
    bad, total = Counter(), 0
    eyes = [p for p in room.spots() if True][1::2]
    for e in eyes:
        d = g.normal(size=(rays, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        o = Vector(e.tolist())
        k = ((e - lo) / S).astype(int)
        if (V3[tuple(slice(max(0, c - 2), c + 3) for c in k)]).any():          # the eye stands inside something
            continue
        for v in d:
            v = Vector(v.tolist())
            at, normal, i, far = tree.ray_cast(o, v)
            total += 1
            if at is None:
                bad['nothing there', ''] += 1
                if where is not None:
                    where.append(('nothing there', '', -1, tuple(round(c, 2) for c in v), (0, 0, 0), tuple(round(float(c), 2) for c in e)))
            elif normal.dot(v) > 1e-4:
                back = tree.ray_cast(at + v * .003, -v)
                if back[0] is not None and back[1].dot(v) < 0 and back[3] < .007 or who[i][1] in TWO:       # drawn on both sides
                    continue
                bad[who[i]] += 1
                if where is not None:
                    where.append((*who[i], i, tuple(round(c, 2) for c in at), tuple(round(c, 2) for c in normal), tuple(round(float(c), 2) for c in e)))
    return {k: c / max(total, 1) for k, c in bad.most_common()}
