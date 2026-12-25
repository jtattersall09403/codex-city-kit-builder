"""Can a body go up it? A walk over the solids alone, as the game would have it: floors under a grid of points, headroom over them,
no step over 0.4 m.   python cities/rocks/walk.py [country ...]
"""
import sys
from collections import deque
import numpy as np
import kit

STEP, HEAD, GRID = .4, 1.85, .3
UP = {'StairCliff': -.5, 'RampBank15': -.35, 'StepsBank15': -.35, 'StepsBank08': -.35, 'Landmark': None}    # how far below its top a walker must come


def solids(m):
    from scipy.spatial import ConvexHull
    out = [ConvexHull(h, qhull_options='QJ').equations for h in m.hulls]
    for b in m.boxes:
        c, s = np.cos(b[6]), np.sin(b[6]); R = np.array(((c, s, 0), (-s, c, 0), (0, 0, 1.))); h = np.array(b[3:6]) / 2; o = R @ np.array(b[:3]); out.append(np.concatenate((np.c_[R, -(o + h)], np.c_[-R, o - h])))
    return out


def reach(m, ground=0.):
    """The highest floor a body gets to from the ground round it, and how many floors it stood on."""
    lo, hi = m.bounds(); X, Y = np.meshgrid(np.arange(lo[0] - 1, hi[0] + 1, GRID), np.arange(lo[1] - 1, hi[1] + 1, GRID), indexing='ij'); P = np.stack((X.ravel(), Y.ravel()), 1); A, B = [], []
    for e in solids(m):
        c = -(P @ e[:, :2].T + e[:, 3]); n = e[:, 2]; up, dn = n > 1e-6, n < -1e-6; flat = ~up & ~dn; top = np.where(up, c / np.where(up, n, 1), np.inf).min(1); bot = np.where(dn, c / np.where(dn, n, 1), -np.inf).max(1); ok = (top > bot) & (c[:, flat] >= 0).all(1); A.append(np.where(ok, bot, np.nan)); B.append(np.where(ok, top, np.nan))
    A, B = np.array(A), np.array(B); shape = X.shape; F = []
    for i in range(len(P)):
        a, b = A[:, i], B[:, i]; q = ~np.isnan(a); a, b = a[q], b[q]; tops = [ground, *b[b > ground]]; F.append(sorted({round(float(t), 2) for t in tops if not ((a < t + HEAD) & (b > t + .06)).any()}))
    F = np.array(F + [None], object)[:-1].reshape(shape); start = [(0, j, ground) for j in range(shape[1]) if ground in F[0, j]]; seen = set(start); todo = deque(start); best = ground
    while todo:
        i, j, z = todo.popleft(); best = max(best, z)
        for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= u < shape[0] and 0 <= v < shape[1]:
                for t in F[u, v]:
                    if t - z <= STEP and t - z > -1.5 and (u, v, t) not in seen: seen.add((u, v, t)); todo.append((u, v, t))
    return best, len(seen)


if __name__ == '__main__':
    for c in sys.argv[1:] or kit.countries.KINDS:
        n = [k for k in UP if k in kit.names(c)]
        for k, m in kit.pieces(c, n).items(): b, f = reach(m); print(f'{c:20}{k:14} top {m.bounds()[1][2]:5.1f}  walked to {b:5.1f}  over {f} floors', flush=True)
