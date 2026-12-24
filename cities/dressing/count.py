"""python cities/dressing/count.py [word ...]     Every shape in every make: its triangles, its true size against its row, and what stands wrong."""
import sys
from multiprocessing import Pool
import numpy as np
import shapes as register
from make import WORDS


def one(q):
    w, k = q; s = register.load()[w]; m = register.build(w, k, False).m; lo, hi = m.bounds(); W, D, H = s['size']; bad = []
    if hi[0]-lo[0] > W+.012: bad.append(f'width {hi[0]-lo[0]:.3f}>{W}')
    if -lo[1] > D+.012: bad.append(f'depth {-lo[1]:.3f}>{D}')
    if hi[2] > H+.012: bad.append(f'height {hi[2]:.3f}>{H}')
    if s['wall'] and hi[1] > .003: bad.append(f'{hi[1]:.3f} into the wall')
    if s['hang'] is None and not -.004 < lo[2] < .004: bad.append(f'foot at {lo[2]:.3f}')
    if s['hang'] is not None and lo[2] < -.02: bad.append(f'lowest {lo[2]:.3f}')
    for P, U, C, N in (r for v in m.parts.values() for r in v):
        if not (np.isfinite(P).all() and np.isfinite(U).all() and np.isfinite(N).all()): bad.append('not a number')
    return w, k, m.count, bad


if __name__ == '__main__':
    W = [w for w in register.load() if not sys.argv[1:] or any(a in w for a in sys.argv[1:])]
    with Pool(4) as p: R = p.map(one, [(w, k) for w in W for k in WORDS], 4)
    for w in W:
        r = [q for q in R if q[0] == w]; print(f'{w:34}', *(f'{q[2]:5}' for q in r), ' | '.join(f'{q[1]}: {", ".join(q[3])}' for q in r if q[3]))
    print(len(R), 'models')
