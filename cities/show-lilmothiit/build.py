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


def _one(k):
    """One scene whole: its rooms written, its outside, its outdoor spaces. What is said comes back in order."""
    import contextlib
    import io
    say = io.StringIO()
    with contextlib.redirect_stdout(say):
        R = rooms(k)
        for r in R:
            r.write()
        s = site([k])
        for f in SCENES[k][2]:
            getattr(importlib.import_module(SCENES[k][0]), f)(s)
    return s, R, say.getvalue()


def records(want=()):
    """Every scene at once, a process each."""
    from concurrent.futures import ProcessPoolExecutor
    out, S = {}, rec.Site()
    with ProcessPoolExecutor(4) as ex:
        for s, R, say in ex.map(_one, have(want)):
            print(say, end="", flush=True)
            out.update({r.name: r for r in R})
            for i, row in enumerate(s.placed):
                S.sections[len(S.placed)] = s.sections[i]
                S.placed.append(row)
            for k, m in s.pieces.items():
                S.pieces.setdefault(k, m)
            S.big.update(s.big)
            for n in ("fires", "plants", "water", "slots", "spaces"):
                getattr(S, n).extend(getattr(s, n))
    for i, p in enumerate(S.plants):
        p["id"] = f"{rec.CITY}/plant-{i+1}"
    return S, out


if __name__ == "__main__":
    if sys.argv[1] == "records":
        records(sys.argv[2:])
    else:
        import export_all
        export_all.main(sys.argv[2:])
