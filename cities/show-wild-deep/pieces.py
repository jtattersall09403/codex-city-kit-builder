"""python cities/show-wild-deep/pieces.py OUT.jpg     The standard cave pieces of kits/wild-deep/deep.py, joined to one another end to end and seen from above with their roofs off: three countries of rock, one ring."""
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base  # noqa: F401  (sets the paths)
import deep
from stock import CUT, skins

# what, its place and its turn: each stands on the end of the one before it
PLAN = (("run", dict(length=4), (0, 0, 0), 0.), ("fork", dict(length=8), (4, 0, 0), 0.), ("run", dict(length=8, turn=45), (12, 0, 0), 0.),
        ("chamber", dict(long=9., wide=7., high=5., ways=(("w", "walk"), ("e", "walk"), ("n", "walk"))), (7.1, 0, 0), 0.), ("end", dict(length=4), (14.2, 0, 0), 0.))
ROCK = (("JUNGLE", 0), ("LIME", -17), ("BURNT", -34))


def make(a):
    c, i = a
    k, w, *_ = PLAN[i]
    return getattr(deep, k)(getattr(deep, c), seed=3+i, **w)


def main(out):
    from lite.show import Stage
    st = Stage(skins(), CUT, base.ROOT/"work"/"wild-deep"/"maps", sun=(58, 215), sky=1.4)
    todo = [(c, i) for c, _ in ROCK for i in range(len(PLAN))]
    with ProcessPoolExecutor(3) as p:
        made = dict(zip(todo, p.map(make, todo)))
    r = 8/(math.pi/4)
    bend = np.array([12+r*math.sin(math.pi/4), r*(1-math.cos(math.pi/4)), 0])
    for (c, i), M in made.items():
        q = {}
        for m, (P, UV, C, N) in M.merged().items():                    # the roof and what hangs in it are left out
            k = (N[..., 2].reshape(len(P), -1).mean(1) > -.25) & (P[..., 2].mean(1) < 2.7)
            if k.any():
                q[m] = (P[k], UV[k], C[k], N[k])
        st.piece(f"{c}{i}", q)
        y = dict(ROCK)[c]
        if i < 3:
            at, yaw = np.array(PLAN[i][2], float), 0.
        else:                                                          # past the bend everything lies at 45 degrees
            at, yaw = bend+np.array([math.cos(math.pi/4), math.sin(math.pi/4), 0])*PLAN[i][2][0], math.pi/4
        st.place(f"{c}{i}", at+(0, y, 0), yaw)
    st.shoot(out, (13, -48, 50), (14, -14, 0), 34, (1800, 1300), 24, .3)


if __name__ == "__main__":
    main(sys.argv[1])
