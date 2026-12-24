"""python cities/coldbrine/paint.py [name ...]     Every sheet both places show, into draft/maps; a sheet already there is left. Four at once, about a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import sheet
from stock import HERE
from sheets import field

OUT = HERE/"draft"/"maps"


def ground(seed=5):
    """For the pictures only: rough grass, where the game has its own ground. Bare earth and mud are the model's own colour over it."""
    n = field.noise
    big, mid = n(seed, 2, 9, 1.4), n(seed+1, 8, 60, 1.)
    blade = n(seed+2, 20, 500, .55, stretch=2.6)+.8*n(seed+3, 30, 600, .5, stretch=.45)
    grass = .55+.45*field.ease(.5*big+mid+.5*blade, -1.2, .9)
    C = field.mix(np.array((.105, .088, .058), "f4"), np.array((.098, .108, .046), "f4"), grass)
    C = C*(1+.24*blade*grass+.10*mid)[..., None]
    h = .012*blade*grass+.008*mid+.010*big
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.12+0*h).astype("f4"), 3., "plaster", .7), 3., None, None)


def mud(seed=15):
    """For the pictures only: a trodden road."""
    n = field.noise
    big, mid, fine = n(seed, 2, 9, 1.4), n(seed+1, 8, 90, 1.), n(seed+2, 90, 700, .4)
    C = np.array((.17, .135, .098), "f4")*(1+.16*big+.16*mid+.10*fine)[..., None]
    stone = field.ease(n(seed+3, 40, 200, .3), 2.1, 2.5)
    C = field.mix(C, np.array((.26, .24, .21), "f4"), .7*stone)
    h = .010*big+.008*mid+.001*fine+.006*stone
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.15+0*h).astype("f4"), 3., "plaster", .8), 3., None, None)


ALL = dict(**sheet.OWN, grass=ground, mud=mud)


def one(k):
    c, h, s, m, a, g = ALL[k]()
    field.save(OUT, k, c, h, s, m, alpha=a, glow=g)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return k


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [k for k in ALL if k in want or not want and not (OUT/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, todo):
            print("painted", k, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
