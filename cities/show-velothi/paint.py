"""python cities/show-velothi/paint.py [name ...]     Every sheet of the kit into draft/maps, from the shared painters with this people's settings; a sheet already there is left. Under half a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [p for p in (str(ROOT/"kits/core"), str(ROOT/"kits/velothi-stone")) if p not in sys.path]
import vs_sheets as K  # noqa: E402
from sheets import cloth, fibre, field, glass, masonry, metal, wood  # noqa: E402

OUT = HERE/"draft"/"maps"


def lamp():
    c, h, s, m, g = glass.window(K.LAMP)
    return c, h, s, m, None, g


ALL = dict(VsWall=lambda: masonry.stone(K.WALL), VsFloor=lambda: masonry.stone(K.FLOOR), VsMetal=lambda: metal.pair(K.BRONZE, K.IRON, n=2048), VsPlank=lambda: wood.timber(K.PLANK, n=2048), VsPanel=lambda: wood.timber(K.PANEL, n=2048),
           VsCloth=lambda: cloth.cloth(K.CLOTHS), VsFibre=lambda: fibre.sheet(K.FIBRE), VsLamp=lamp, **K.OWN)


def one(k):
    q = tuple(ALL[k]())
    c, h, s, m, a, g = (*q, *(None,)*(6-len(q)))
    field.save(OUT, k, c, h, s, m, alpha=a, glow=g)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return k, float(np.mean(c))


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [k for k in ALL if k in want or not want and not (OUT/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(3) as ex:
        for k, v in ex.map(one, todo):
            print("painted", k, round(v, 3), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
