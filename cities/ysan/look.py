"""blender -b --python-exit-code 1 -P cities/ysan/look.py -- OUT [view ...]     The whole place from a walker's eye, with ground and water."""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
from lite.show import Stage  # noqa: E402

VIEWS = dict(jaw=((1.5, 7.5, 2.0), (-4.5, 10.5, 1.4), 28), jaw2=((-5, 20, 1.2), (-5, 11, 1.6), 26), arch2=((31, 11.5, .9), (28.9, 6.4, .2), 30), road=((-106, 26, 3.7), (-46, 8, 8), 28), sea=((52, -14, 1.8), (-30, 5, 8), 30), south=((-14, -62, 3), (-36, 3, 8), 26), end=((32, 4.3, 2.9), (-40, 6, 8), 32), island=((150, 4, 6), (-30, 5, 8), 50),
             root=((-24, -5, 3.0), (-8, 7, 3.4), 24), mouth=((5, 11, 1.9), (-8, 11, 3.4), 24), hand=((-26, -4, 3.2), (-40, 7, 4), 24), feet=((-42, -16, 3.4), (-55, 8, 9), 22), arch=((35, 14, 1.0), (30, 6, .4), 28),
             air=((20, -60, 45), (-36, 2, 2), 30), neck=((-56.6, 14.5, 25.5), (10, 4, 0), 22), north=((-44, 40, 3.2), (-55, 14, 7), 24), scaffold=((-90, -6, 3.4), (-66, 9, 8), 24))


def main():
    out, *want = sys.argv[sys.argv.index("--")+1:]
    D = pickle.loads((HERE/"draft"/"maps"/"scene.pkl").read_bytes())
    S = Stage(D["skins"], cutout=(), maps=D["maps"], haze=0., both=("water", "ground", "tent"))
    for k, m in D["pieces"].items():
        S.piece(k, {q: [np.frombuffer(a[0], 'f4').reshape(a[1]) for a in v] for q, v in m.items()})
    for k, x, y, a, z, s in D["refs"]:
        S.place(k, (x, y, z), a, s)
    for v in want or VIEWS:
        eye, aim, lens = VIEWS[v]
        S.shoot(Path(out)/f"{v}.jpg", eye, aim, lens, size=(1100, 690), spp=14)


main()
