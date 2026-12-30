"""What a person stands on and bumps into in the mine: few convex blocks, read from the hollow as it was cut and not drawn by hand."""
import math

import numpy as np

import mine

STEP = .5


def nominal(x, y):
    """The height of the floor somebody is on over a point: the nearest way's, or the room's."""
    best, z = np.full(x.shape, 99.), np.zeros(x.shape)
    rows = [(d-w, f) for (d, f), w in ((mine.along(P, x, y), w) for P, w in ((mine.STAIR, 1.45), (mine.GAL, 1.35), (mine.FACE, 1.35), (mine.OUT, 1.35), (mine.HOLE, 1.35), (mine.RUN, 1.45), (mine.NECK, 1.3)))]
    x0, x1, y0, y1 = mine.ROOM
    rows += [(np.hypot(x, y)-9.4, np.full(x.shape, .45)), (np.maximum(np.maximum(x0-x, x-x1), np.maximum(y0-y, y-y1)), np.full(x.shape, .4)), (np.maximum(np.abs(x-mine.WORK[0])-3.3, np.abs(y-mine.WORK[1])-2.9), np.full(x.shape, .6)),
             (np.hypot(x-mine.LAIR[0], (y-mine.LAIR[1])*1.15)-4., np.full(x.shape, .4)), (np.hypot(x-mine.OLD_AT[0], y-mine.OLD_AT[1])-4.6, mine.slope(x, y))]
    for d, f in rows:
        z = np.where(d < best, f, z)
        best = np.minimum(best, d)
    return best, z


def floors():
    """(X, Y, open, height): the ground plan at half metres."""
    U = mine.rock()[1]
    x, y = np.arange(-48.5, 20.1, STEP), np.arange(-18.5, 37.1, STEP)
    X, Y = np.meshgrid(x, y)
    d, z = nominal(X, Y)
    air = np.zeros(X.shape, bool)
    F = np.full(X.shape, np.nan)
    for j, i in np.argwhere(d < 1.6):
        p = (X[j, i], Y[j, i], z[j, i]+1.25)
        if U.at([p])[0] < 0:
            air[j, i] = True
            F[j, i] = p[2]-U.reach(p, (0, 0, -1.), 6.)
    return X, Y, air, F, z


def _rects(on, ok):
    """Cut a map of cells into rectangles, the biggest first by a plain greedy run; ok(rectangle) may refuse one."""
    left, out = on.copy(), []
    for j, i in np.argwhere(on):
        if not left[j, i]:
            continue
        w = h = 1
        grow = True
        while grow:
            grow = False
            if i+w < on.shape[1] and left[j:j+h, i+w].all() and ok(j, i, h, w+1):
                w, grow = w+1, True
            if j+h < on.shape[0] and left[j+h, i:i+w].all() and ok(j, i, h+1, w):
                h, grow = h+1, True
        left[j:j+h, i:i+w] = False
        out.append((j, i, h, w))
    return out


def blocks():
    """(floor hulls, wall boxes), metres."""
    X, Y, air, F, z = floors()
    G = np.where(np.isfinite(F), F, 0)

    def fit(j, i, h, w):
        q = F[j:j+h, i:i+w]
        x, y = X[j:j+h, i:i+w].ravel(), Y[j:j+h, i:i+w].ravel()
        a = np.stack([np.ones(q.size), x, y], -1)
        k, *_ = np.linalg.lstsq(np.stack([x-x.mean(), y-y.mean()], -1), q.ravel()-q.mean(), rcond=None)      # a strip one cell wide lies level across
        c = np.array([q.mean()-k[0]*x.mean()-k[1]*y.mean(), *k])
        return c, float(np.abs(a @ c-q.ravel()).max()) if np.hypot(*k) < .55 else 9.      # a bank is stepped, cell by cell
    H = []
    for j, i, h, w in _rects(air & np.isfinite(F), lambda j, i, h, w: max(h, w) < 13 and fit(j, i, h, w)[1] < .09):
        c, _ = fit(j, i, h, w)
        k = STEP/2
        q = [(X[j, i]-k, Y[j, i]-k), (X[j, i+w-1]+k, Y[j, i]-k), (X[j, i+w-1]+k, Y[j+h-1, i]+k), (X[j, i]-k, Y[j+h-1, i]+k)]
        if h*w == 1:
            c = np.array([G[j, i], 0, 0])
        H.append([(a, b, c[0]+c[1]*a+c[2]*b-o) for a, b in q for o in (0., .4)])
    p = np.pad(air, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    wall = near & ~air
    B = []
    for j, i, h, w in _rects(wall, lambda j, i, h, w: min(h, w) == 1 and np.ptp(z[j:j+h, i:i+w]) < .8):
        lo, hi = z[j:j+h, i:i+w].min()-.6, z[j:j+h, i:i+w].max()+3.2
        B.append((X[j, i]+(w-1)*STEP/2, Y[j, i]+(h-1)*STEP/2, (lo+hi)/2, w*STEP, h*STEP, hi-lo, 0.))
    return H, B


if __name__ == "__main__":
    import time
    t = time.time()
    H, B = blocks()
    print(len(H), "floors", len(B), "walls", round(time.time()-t, 1), "s")
