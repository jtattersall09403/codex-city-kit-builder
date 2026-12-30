"""python cities/coldbrine/paint.py [name ...]     Every sheet both places show, into draft/maps; a sheet already there is left. Four at once, about a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import sheet
from stock import HERE
from sheets import field

sys.path.append(str(HERE.parent/"marshgate"))
import hedge_sheet  # noqa: E402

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


SIDE, WEST, SOUTH = 96., -43., 1.                           # the square of ground that the far sheet shows, metres


def pans_sheet(n=1024):
    """The seven floors from straight above, as their own colours make them."""
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    from shapely import contains_xy
    import land
    import pans
    X, Y = np.meshgrid(WEST+(np.arange(n)+.5)*SIDE/n, SOUTH+SIDE-(np.arange(n)+.5)*SIDE/n)
    lin = lambda k: field.lin(np.asarray(Image.open(OUT/f"{k}_d.png").convert("RGB").resize((256, 256), 1), "f4")/255.) if hasattr(field, "lin") else (np.asarray(Image.open(OUT/f"{k}_d.png").convert("RGB").resize((256, 256), 1), "f4")/255.)**2.2
    F, S = lin(pans.FLOOR), lin(pans.CRUST)
    C, hit = np.ones((n, n, 3), "f4")*.5, np.zeros((n, n), bool)
    for i, f in enumerate(land.FLOORS):
        k = contains_xy(f.buffer(.3), X, Y)
        x, y = X[k], Y[k]
        if i < 6:
            c = pans.shade(i, x, y)*F[(-y/4*256).astype(int) % 256, (x/4*256).astype(int) % 256]
        else:
            wet = np.clip((land.LEVEL[6]+.03-pans.floor_z(i, x, y))/.05, 0, 1)[..., None]
            c = ((1-wet)*np.array((1., .995, .98))+wet*np.array((.66, .60, .56)))*S[(-y/3*256).astype(int) % 256, (x/3*256).astype(int) % 256]
        C[k] = c
        hit |= k
    i = distance_transform_edt(~hit, return_distances=False, return_indices=True)
    C = C[i[0], i[1]]
    z = np.zeros((n, n), "f4")
    return (*field.develop(C.clip(0, 1).astype("f4"), z, z+.2, SIDE, "plaster", 0.), SIDE, None, None)


ALL = dict(**sheet.OWN, **hedge_sheet.OWN, grass=ground, mud=mud, CbPans=pans_sheet)


def one(k):
    c, h, s, m, a, g = ALL[k]()
    field.save(OUT, k, c, h, s, m, alpha=a, glow=g)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return k


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [k for k in ALL if k in want or not want and not (OUT/f"{k}_d.png").exists()]
    last = [k for k in todo if k == "CbPans"]               # it is made from two of the others
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, [k for k in todo if k not in last]):
            print("painted", k, flush=True)
    for k in last:
        print("painted", one(k), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
