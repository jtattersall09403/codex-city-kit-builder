"""No root begins or ends in the air: the open end of every free root (grown.tube) must lie inside another part of its model, or in the mud.

    import ends;  ends.loose(lambda: egg.house())          # [(sheet, point, how thick, "first" or "last", how far out)]

A point is inside when the nearest face of the other parts looks away from it. Its middle must be under that face; an end that is as deep as
half its own thickness shows no rim.
"""
import numpy as np
from scipy.spatial import cKDTree

import grown


def points(T, step):
    """Each face as points no further apart than `step`, with the way it looks."""
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    a = np.linalg.norm(n, axis=1)
    T, n = T[a > 1e-9], n[a > 1e-9]/a[a > 1e-9][:, None]
    k = np.clip(np.ceil(np.linalg.norm(T-np.roll(T, 1, 1), axis=2).max(1)/step), 1, 12).astype(int)
    P, N = [], []
    for m in np.unique(k):
        u, v = np.meshgrid(np.arange(m+1)/m, np.arange(m+1)/m)
        w = np.stack([u, v, 1-u-v], -1)[u+v < 1+1e-9]
        on = k == m
        P.append(np.einsum("wc,tcx->twx", w, T[on]).reshape(-1, 3))
        N.append(np.repeat(n[on], len(w), 0))
    return np.concatenate(P), np.concatenate(N)


def loose(make, ground=lambda p: 0., deep=.5):
    grown.ENDS = []
    try:
        M, E = make(), grown.ENDS
    finally:
        grown.ENDS = None
    M = M[0] if isinstance(M, tuple) else M
    E = [e for e in E if e[0] is M]
    P, N, who = [], [], []
    parts = [(mat, i, np.asarray(q[0])) for mat, rows in M.parts.items() for i, q in enumerate(rows)]
    for k, (mat, i, T) in enumerate(parts):
        p, n = points(T, .03)
        P.append(p), N.append(n), who.append(np.full(len(p), k))
    P, N, who = map(np.concatenate, (P, N, who))
    tree, own = cKDTree(P), {(mat, i): k for k, (mat, i, _) in enumerate(parts)}
    out = []
    for _, mat, i, p, r, w in E:
        if p[2]-ground(p) < -.3*r:
            continue
        mine = {own[(mat, i)], own.get((mat, i+1) if w == "last" else (mat, i), -1)}
        near = np.array(tree.query_ball_point(p, max(.6, 4*r)))
        near = near[~np.isin(who[near], list(mine))] if len(near) else near
        far = 9.
        if len(near):
            d = np.linalg.norm(P[near]-p, axis=1)
            for k in np.unique(who[near]):          # inside any one of the other parts is enough
                on = who[near] == k
                j = near[on][d[on].argmin()]
                far = min(far, float((p-P[j]) @ N[j]) if (p-P[j]) @ N[j] < 0 else float(d[on].min()))
        if far > -deep*min(r, .03):
            out.append((mat, p.round(2).tolist(), round(r, 3), w, round(far, 3)))
    return out
