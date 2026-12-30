"""What can be seen from where, by rays against the real triangles and the real ground. Used to choose the points that the quests ask for."""
import functools
import math

import numpy as np

import plan
import spaces

EYE = 1.62


@functools.lru_cache(None)
def scene():
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    x0, y0, s, Z = plan.grid()
    X, Y = np.meshgrid(x0+np.arange(Z.shape[1])*s, y0+np.arange(Z.shape[0])*s)
    Q = np.stack([X, Y, Z], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    T = [np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]+[spaces.triangles(i) for i in range(len(spaces.SEATED))]
    t = np.linspace(0, 2*math.pi, 13)       # the room the held tree takes: a post and a crown, only for asking what it hides
    x, y, _ = plan.TREE
    z = plan.ground(x, y)
    for (r0, z0), (r1, z1) in (((1.7, -.5), (1.7, 2.6)), ((1.7, 2.6), (4.8, 4.5)), ((4.8, 4.5), (2.4, 8.)), ((2.4, 8.), (.1, 8.5))):
        lo, hi = np.stack([x+r0*np.cos(t), y+r0*np.sin(t), 0*t+z+z0], -1), np.stack([x+r1*np.cos(t), y+r1*np.sin(t), 0*t+z+z1], -1)
        T += [np.stack([lo[:-1], lo[1:], hi[1:]], 1), np.stack([lo[:-1], hi[1:], hi[:-1]], 1)]
    S = rs.EmbreeScene()
    TriangleMesh(S, np.concatenate(T).astype("f4"))
    return S


def clear(eyes, targets, short=.12):
    """For each eye and target: nothing stands between them, all but the last `short` metres."""
    e, t = np.asarray(eyes, "f4").reshape(-1, 3), np.asarray(targets, "f4").reshape(-1, 3)
    e, t = np.broadcast_arrays(e, t)
    d = t-e
    L = np.linalg.norm(d, axis=1)
    hit = scene().run(np.ascontiguousarray(e, "f4"), np.ascontiguousarray(d/L[:, None], "f4"), query="DISTANCE")
    return hit > L-short


def share(eye, i):
    """How much of a placed piece is seen from one point: the share of its triangles' middles."""
    c = spaces.triangles(i).mean(1)
    return float(clear(np.array(eye)[None], c, .25).mean())
