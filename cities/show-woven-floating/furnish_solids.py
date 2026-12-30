"""A mesh's collision as upright boxes for the shared furnishing check: a leaning plate becomes a stack of slices, each the slice's own reach along the plate."""
import math

import numpy as np
from scipy.spatial import ConvexHull


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def boxed(m, step=.22):
    out = [(tuple(b[:3]), tuple(b[3:6]), spin(b[6])) for b in m.boxes]
    for h in m.hulls:
        h = np.asarray(h, float)
        z0, z1 = h[:, 2].min(), h[:, 2].max()
        if z1-z0 < .02:
            continue
        try:
            E = ConvexHull(h).simplices
        except Exception:
            continue
        pairs = {tuple(sorted(p)) for t in E for p in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2]))}
        flat = np.ptp(h[:, 0]) > 1.5 and np.ptp(h[:, 1]) > 1.5 and z1-z0 < .6          # a floor's tile
        n = 1 if flat else max(1, math.ceil((z1-z0)/step))
        q = h[:, :2]-h[:, :2].mean(0)
        a = 0. if flat else math.atan2(*np.linalg.svd(q, full_matrices=False)[2][0][::-1])
        R = spin(a)
        for lo, hi in zip(np.linspace(z0, z1, n+1), np.linspace(z0, z1, n+1)[1:]):
            c, S = (lo+hi)/2, []
            for i, j in pairs:
                p, r = h[i], h[j]
                if (p[2]-c)*(r[2]-c) < 0:
                    S.append(p+(r-p)*(c-p[2])/(r[2]-p[2]))
            if len(S) < 3:
                continue
            S = np.array(S) @ R
            a0, a1 = S[:, :2].min(0), S[:, :2].max(0)
            if min(a1-a0) < .004:
                continue
            if flat and (a1-a0).prod() > 1.15*ConvexHull(S[:, :2]).volume:              # not a rectangle: strips
                k = max(2, math.ceil((a1-a0)[0]/.3))
                H = S[:, :2][ConvexHull(S[:, :2]).vertices]
                for x0, x1 in zip(np.linspace(a0[0], a1[0], k+1), np.linspace(a0[0], a1[0], k+1)[1:]):
                    x, Y = (x0+x1)/2, []
                    for p, r in zip(H, np.roll(H, -1, 0)):
                        if (p[0]-x)*(r[0]-x) < 0:
                            Y.append(p[1]+(r[1]-p[1])*(x-p[0])/(r[0]-p[0]))
                    if len(Y) > 1:
                        out.append((tuple(R @ np.array([x, (min(Y)+max(Y))/2, c])), (x1-x0, max(Y)-min(Y), hi-lo), R))
                continue
            out.append((tuple(R @ np.array([*(a0+a1)/2, c])), (*(a1-a0), hi-lo), R))
    return out
