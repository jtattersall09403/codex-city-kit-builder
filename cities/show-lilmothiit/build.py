"""python cities/show-lilmothiit/build.py records [scene ...] | export     Records and checks of the scenes, or every model as a game file (records first)."""
import importlib
import json
import math
import sys

import numpy as np

import land
import rec

SCENES = dict(den=("s_den", ("warren",), ("village",)), kites=("s_kites", ("hall",), ("lee",)), shell=("s_shell", ("pits",), ("beach",)), lake=("s_lake", ("tavern", "half"), ("landing",)), mould=("s_mould", ("halls",), ("lip",)))


def have(want=()):
    return [k for k in SCENES if (rec.HERE/f"{SCENES[k][0]}.py").exists() and (not want or k in want)]


def rooms(k):
    M = importlib.import_module(SCENES[k][0])
    return [getattr(M, f)() for f in SCENES[k][1]]


def site(keys):
    s = rec.Site()
    for k in keys:
        importlib.import_module(SCENES[k][0]).outside(s)
    return s


def records(want=()):
    out = {}
    for k in have(want):
        for R in rooms(k):
            R.write()
            out[R.name] = R
    s = site(have())
    for k in have():
        for f in SCENES[k][2]:
            getattr(importlib.import_module(SCENES[k][0]), f)(s)
    return s, out


if __name__ == "__main__":
    if sys.argv[1] == "records":
        records(sys.argv[2:])
    else:
        import export_all
        export_all.main(sys.argv[2:])
