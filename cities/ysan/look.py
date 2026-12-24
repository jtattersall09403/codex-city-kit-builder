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

VIEWS = dict(sea=((62, -10, 1.8), (-20, 4, 4), 30), south=((-20, -62, 3), (-32, 0, 4), 24), road=((-92, -9, 4.0), (-50, -3, 4.5), 28), street=((-57, -6, 4.1), (-38, 3, 4.6), 24),
             trader=((-49, -1, 4.2), (-52, 12, 4), 26), kiln=((-38, 3.5, 4), (-24, 11, 4.2), 24), root=((-17, 1.5, 3.4), (14, 5.5, 3.2), 28), jetty=((8, 5.5, 2.95), (33, 3.2, 2.6), 28),
             hollow=((4.5, -4.5, 1.3), (2.8, 2, .6), 28), air=((30, -75, 45), (-30, 0, 0), 30), tally=((-31, -4, 4), (-40, -13, 4.5), 24), steps=((14, -6, 1.8), (9, 2, .8), 28), lane=((-55, -8, 4.1), (-54, -30, 3.6), 24))


def main():
    out, *want = sys.argv[sys.argv.index("--")+1:]
    D = pickle.loads((HERE/"draft"/"maps"/"scene.pkl").read_bytes())
    S = Stage(D["skins"], cutout=(), maps=D["maps"], haze=0., both=("water", "ground", "tent"))
    for k, m in D["pieces"].items():
        S.piece(k, {q: [np.array(a) for a in v] for q, v in m.items()})
    for k, x, y, a, z in D["refs"]:
        S.place(k, (x, y, z), a)
    for v in want or VIEWS:
        eye, aim, lens = VIEWS[v]
        S.shoot(Path(out)/f"{v}.jpg", eye, aim, lens, size=(1100, 690), spp=14)


main()
