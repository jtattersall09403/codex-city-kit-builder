"""python cities/highwater/paint.py [name ...]     Every sheet Highwater shows, into draft/maps; a sheet already there is left.

TSONAC: a checkout of build/tsonac-interior, for the preview of TsoIn_timber, which is Tsonac's and already among the game's own copies. YsaFibre is Ysan's, painted here for the preview by the same call.
"""
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import sheet
from stock import HERE
from sheets import fibre, field

OUT = HERE/"draft"/"maps"


def ground(seed=5):
    """For the pictures only: trodden grass and mud where the game has its own ground."""
    import numpy as np
    n = field.noise
    big, mid = n(seed, 2, 9, 1.4), n(seed+1, 8, 60, 1.)
    blade = n(seed+2, 20, 500, .55, stretch=2.6)+.8*n(seed+3, 30, 600, .5, stretch=.45)
    grass = .55+.45*field.ease(.5*big+mid+.5*blade, -1.2, .9)
    C = field.mix(np.array((.105, .085, .052), "f4"), np.array((.085, .092, .036), "f4"), grass)
    C = C*(1+.24*blade*grass+.10*mid)[..., None]
    h = .012*blade*grass+.008*mid+.010*big
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.12+0*h).astype("f4"), 3., "plaster", .7), 3., None, None)


SHARED = dict(ground=ground, YsaFibre=lambda: (*fibre.fibre(fibre.Fibre(straw=(168, 146, 104), cane=(140, 116, 78), rope=(156, 134, 98), age=.5, wet=.15, seed=16))[:3], 2., None, None))


def one(k):
    c, h, s, m, a, g = {**sheet.OWN, **SHARED}[k]()
    field.save(OUT, k, c, h, s, m, alpha=a, glow=g)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return k


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [k for k in {**sheet.OWN, **SHARED} if k in want or not want and not (OUT/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, todo):
            print("painted", k)
    t = os.environ.get("TSONAC")
    if t and not (OUT/"TsoIn_timber.png").exists():
        tmp = OUT/"tso"
        subprocess.run([sys.executable, str(Path(t)/"cities/tsonac/interior/paint.py"), str(tmp), "timber"], check=True)
        for f in tmp.glob("timber*.png"):
            (OUT/f"TsoIn_{f.stem.removesuffix('_d')}.png").write_bytes(f.read_bytes())


if __name__ == "__main__":
    main(sys.argv[1:])
