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

VIEWS = dict(road=((-108, 14, 3.4), (-50, -5, 9), 24), sea=((52, -14, 1.8), (-30, 2, 8), 28), south=((-14, -72, 3), (-40, -3, 8), 24), end=((32, 4.3, 2.9), (-40, -2, 8), 28), island=((150, 4, 6), (-30, 0, 8), 50),
             root=((-24, -5, 3.0), (-8, 7, 3.4), 24), mouth=((5, 11, 1.9), (-8, 11, 3.4), 24), jaw=((1.5, 7.5, 2.0), (-4.5, 10.5, 1.4), 28), socket=((-14, 24, 3.4), (-9.5, 11, 5.4), 26),
             arch=((35, 14, 1.0), (30, 6, .4), 28), arch2=((31, 11.5, .9), (28.9, 6.4, .2), 30), deck=((0, 3.6, 2.9), (30, 4.6, 2.6), 24), cords=((25.5, 5.6, 2.9), (31, 2.4, 2.0), 26),
             hand=((-31, -31.5, 3.6), (-45, -20.5, 3.6), 24), feet=((-47, -44, 3.4), (-60, -20, 8.4), 22), scaffold=((-96, -34, 3.3), (-71, -19, 8), 24), back=((-52, 9, 4.1), (-62, -14, 10), 20), neck=((-61.6, -12.8, 25.6), (-5, 6, 2), 20), rim=((-54, -34, 27), (-61.5, -13, 23.6), 34),
             steps=((1.5, 21., .9), (-4.5, 13, .6), 30),
             middle=((-44, 6, 4.2), (-24, 9, 3.2), 22), kiln=((-39, 1.5, 4.0), (-24, 14, 3.6), 24), seat=((-50, 1, 3.9), (-58, -8, 2), 24), lintel=((-40.5, 2.6, 3.7), (-37.5, 6.4, 2.8), 30), lane=((-60, 12.5, 4.0), (-69, 28, 3.8), 22), piles=((-92, 14, 3.2), (-70, 24, 4.6), 24), air=((10, -80, 55), (-42, -2, 2), 30), north=((-38, 46, 3.2), (-52, 4, 7), 24))

INSIDE = dict(inl=((.8, -4.6, 2.7), (-2.6, .6, 2.6), 18), inr=((-.8, -4.6, 2.7), (2.6, .6, 2.6), 18), teethl=((.6, -.6, 2.75), (-2.2, 4.5, 2.6), 20), teethr=((-.6, -.6, 2.75), (2.2, 4.5, 2.6), 20), backl=((1.6, .4, 2.7), (-1.8, -5., 2.4), 18), backr=((-1.6, .4, 2.7), (1.8, -5., 2.4), 18), socketin=((1.2, -3.8, 2.8), (-2.4, -.4, 5.), 20))       # from the hall, in the head's own metres


def at(f, x, y, z):
    c, s = math.cos(f[2]), math.sin(f[2])
    return f[0]+c*x-s*y, f[1]+s*x+c*y, f[3]+z


def main():
    out, *want = sys.argv[sys.argv.index("--")+1:]
    D = pickle.loads((HERE/"draft"/"maps"/"scene.pkl").read_bytes())
    S = Stage(D["skins"], cutout=(), maps=D["maps"], haze=0., both=("water", "ground", "tent"))
    for k, m in D["pieces"].items():
        S.piece(k, {q: [np.frombuffer(a[0], 'f4').reshape(a[1]) for a in v] for q, v in m.items()})
    for k, x, y, a, z, s in D["refs"]:
        S.place(k, (x, y, z), a, s)
    if set(want) & set(INSIDE):
        import bpy
        L = bpy.data.lights.new("hall", "POINT")
        L.energy, L.color, L.shadow_soft_size = 160, (1, .78, .5), .3
        o = bpy.data.objects.new("hall", L)
        bpy.context.scene.collection.objects.link(o)
        o.location = at(D["head"], 0, -2.2, 3.4)
    for v in want or VIEWS:
        eye, aim, lens = VIEWS[v] if v in VIEWS else [w if k == 2 else at(D["head"], *w) for k, w in enumerate(INSIDE[v])]
        S.shoot(Path(out)/f"{v}.jpg", eye, aim, lens, size=(1100, 690), spp=14)


main()
