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
                if any(b[1].dot(v) < -1e-4 for b in tree.find_nearest_range(at, .002)):      # drawn on both sides
                    continue
                bad[who[i]] += 1
                if where is not None:
                    where.append((*who[i], i, tuple(round(c, 2) for c in at), tuple(round(c, 2) for c in normal), tuple(round(float(c), 2) for c in e)))
    return {k: c / max(total, 1) for k, c in bad.most_common()}


def triangles(room):
    """Every drawn triangle where it stands, and (piece, material, its number there) of each."""
    T, who = [], []
    for key, x, y, z, a in room.items:
        R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
        for m, q in room.pieces[key].tri.items():
            T.append(np.array([t[0] for t in q]) @ R.T + (x, y, z))
            who += [(key, m, i) for i in range(len(q))]
    return np.concatenate(T), who


def standing(room, heights=(.55, 1.2, 1.7, 2.1), each=3):
    """Eyes over every spot a body can walk to from a door: sitting low, standing, and the camera over a shoulder where nothing solid is within a hand of it."""
    from .prove import near, walk
    from scipy import ndimage as ndi
    V, lo = volume(room)
    lab = walk(V)
    home = set()
    for k in room.sockets():
        if k['role'] == 'door':
            x, y, z = k['at']
            home |= near(lab, lo, (x + 1.2 * sin(k['yaw']), y - 1.2 * cos(k['yaw']), z), .4)
    I = np.argwhere(np.isin(lab, list(home)))
    I = I[(I[:, 0] % each == 0) & (I[:, 1] % each == 0)]
    fat = ndi.binary_dilation(V, np.ones((3, 3, 3)))
    out = []
    for h in heights:
        E = I + (0, 0, int(round(h / S)))
        E = E[(E < V.shape).all(1)]
        E = (E[~fat[tuple(E.T)]] + .5) * S + lo
        if h > 1.75 and len(E):                        # a camera is above the height the solids are proved for, so it may be inside a drawn stone; a head may not
            from lite import faces
            T, _ = triangles(room)
            E = faces.clear(faces._scene(T), T, E)
        out.append(E)
    return np.concatenate(out)


def behind(room, **k):
    """{(piece, material): dict(faces, area, at, eye, ids)} of what a walker meets from behind, by the shared check `lite.faces.backs`. In the game each is a hole."""
    from lite import faces
    T, who = triangles(room)
    E = standing(room)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    A = np.linalg.norm(N, axis=1) / 2
    out = {}
    ring = lambda q: min(tuple(map(tuple, np.roll(q, -i, 0))) for i in range(3))         # its corners in turn, whichever is named first
    Q = np.round(T * 2000 + .3137).astype(int)                                           # off the round numbers, where two equal corners could part
    whole = {ring(q) for q in Q}
    for t, e in sorted(faces.backs(T, E, **k).items(), key=lambda q: -A[q[0]]):
        if ring(Q[t][::-1]) in whole:                  # its other side lies on it: seen edge on, the shared check slides past that side
            continue
        o = out.setdefault(who[t][:2], dict(faces=0, area=0., at=T[t].mean(0).round(2).tolist(), eye=E[e].round(2).tolist(), n=N[t].round(2).tolist(), ids=set()))
        o['faces'] += 1
        o['area'] += float(A[t])
        o['ids'].add(who[t][2])
    return out
