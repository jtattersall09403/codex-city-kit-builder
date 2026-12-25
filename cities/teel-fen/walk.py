"""python cities/teel-fen/walk.py     The way along the south side of the line, 1.5 metres wide and clear of every arm to 2.1 metres, from the tree to the last post.

It is found, never drawn: the free ground is read from the real triangles and the shortest easy way is taken through it. Writes draft/walk.json."""
import json

import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.graph import route_through_array

import plan
import spaces

STEP, WIDE, TALL = .1, 1.5, 2.1


def free(x0, x1, y0, y1):
    """Metres from each point of the ground to the nearest thing a walker would touch."""
    X, Y = np.arange(x0, x1, STEP), np.arange(y0, y1, STEP)
    full = np.zeros((len(Y), len(X)), bool)
    for i in range(len(spaces.SEATED)):
        P = spaces.cloud(i, .08)
        g = plan.ground(P[:, 0], P[:, 1])
        P = P[(P[:, 2] > g+.12) & (P[:, 2] < g+TALL)]
        a, b = np.floor((P[:, 0]-x0)/STEP).astype(int), np.floor((P[:, 1]-y0)/STEP).astype(int)
        on = (a >= 0) & (a < len(X)) & (b >= 0) & (b < len(Y))
        full[b[on], a[on]] = True
    t = plan.TREE
    full |= np.hypot(X[None]-t[0], Y[:, None]-t[1]) < plan.TREE_ROOM-.9
    z = plan.ground(*np.meshgrid(X, Y))
    return X, Y, distance_transform_edt(~full)*STEP, z


def main():
    L = plan.line()
    X, Y, d, z = free(-72, 47, -26, 6)
    lx = np.array([r[1] for r in L])[::-1]
    ly = np.array([r[2] for r in L])[::-1]
    north = Y[:, None] > np.interp(X, lx, ly)[None]
    gz = np.hypot(*np.gradient(z, STEP))
    ok = (d > WIDE/2+STEP) & ~north & (z > .2) & (gz < .5)
    cost = np.where(ok, 1+.8*np.clip(1.3-d, 0, 1)+2.*np.clip(d-1.5, 0, 6)+3*gz, 1e4)
    ij = lambda x, y: (int(round((y-Y[0])/STEP)), int(round((x-X[0])/STEP)))
    a, b = ij(44.2, -5.2), ij(lx[0]-1.6, ly[0]-1.7)
    P, c = route_through_array(cost, a, b, fully_connected=True, geometric=True)
    P = np.array(P)
    if not ok[P[:, 0], P[:, 1]].all():
        raise SystemExit(f"the walk is shut at {[(round(X[j], 1), round(Y[i], 1)) for i, j in P if not ok[i, j]][::10]}")
    Q = P[::12]
    w = np.stack([X[Q[:, 1]], Y[Q[:, 0]]], 1)
    k = np.r_[w[:1], (w[:-2]+w[1:-1]*2+w[2:])/4, w[-1:]]
    rows = [[round(float(x), 2), round(float(y), 2), round(plan.ground(x, y), 3)] for x, y in k][::-1]
    (plan.HERE/"draft"/"walk.json").write_text(json.dumps(dict(wide=WIDE, clear=TALL, least=round(float(2*d[P[:, 0], P[:, 1]].min()), 2), line=rows))+"\n")
    print(len(rows), "points; the least room beside it", round(float(2*d[P[:, 0], P[:, 1]].min()), 2), "metres; the steepest step", round(float(gz[P[:, 0], P[:, 1]].max()), 2))


if __name__ == "__main__":
    main()
