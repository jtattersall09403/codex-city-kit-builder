"""python cities/highwater/outline.py OUT.png [--beside] [--far]     Highwater in black on white from the barge's side, the road and the south; with --beside, four other places under it.

Beside it: Ysan from its own picture on origin/build/ysan (YSAN names the file), and what YSAN's outline.py draws of Tsonac, Thorn and Gideon when their checkouts are there.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import models
import plan

W, H = 1000, 300


def turned(P, x, y, a, z, s=1.):
    c, n = math.cos(a), math.sin(a)
    return np.stack([P[..., 0]*c-P[..., 1]*n, P[..., 0]*n+P[..., 1]*c, P[..., 2]], -1)*s+(x, y, z)


def place(far=False):
    M = models.pieces()
    if far:
        import far as F
        M = {**M, **F.pieces()}
    T = [turned(np.concatenate([r[0] for rows in M[k].parts.values() for r in rows]), x, y, a, z) for k, x, y, a, z, _ in plan.site()]
    return np.concatenate([*T, boat(), plan.land()])


def boat():
    """The held boat at its own bounds, as a plain mass: for the outline only."""
    import home
    x, y, z, a = plan.BOAT
    L, B = home.LONG, home.BEAM
    h = [(-L, 0, 1.55), (-.7*L, -.8*B, 1.2), (0, -B, 1.1), (.7*L, -.75*B, 1.25), (L, 0, 1.75), (.7*L, .75*B, 1.25), (0, B, 1.1), (-.7*L, .8*B, 1.2)]
    k = [(p[0]*.8, p[1]*.35, 0) for p in h]
    T = [[h[i], h[(i+1) % 8], k[i]] for i in range(8)]+[[h[(i+1) % 8], k[(i+1) % 8], k[i]] for i in range(8)]
    m = (home.KEEL+7.46)*home.SIZE
    T += [[(.3, -.09, 0), (.3, .09, 0), (.3, 0, m)], [(.21, 0, 0), (.39, 0, 0), (.3, 0, m)]]
    return turned(np.array(T, float), x, y, a, z)


def shot(T, eye, aim, wide, high=.80):
    eye, aim = np.array(eye, float), np.array([aim[0], aim[1], eye[2]], float)
    f = (aim-eye)/np.linalg.norm(aim-eye)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    Q = T-eye
    d = Q @ f
    on = (d > .5).all(1)
    Q, d = Q[on], d[on]
    k = W/math.tan(math.radians(wide/2))
    p = np.stack([W+Q @ r/d*k, H*2*high-Q @ u/d*k], -1)
    I = Image.new("L", (W*2, H*2), 255)
    D = ImageDraw.Draw(I)
    for t in p[((p > -900) & (p < 5000)).all((1, 2))]:
        D.polygon([tuple(v) for v in t], fill=0)
    D.rectangle((0, H*2*high+3, W*2, H*2), fill=0)
    return I.resize((W, H), Image.LANCZOS)


VIEWS = {"From the barge's side, south-west": ((-78, -50, 5.6), (10, -2, 6), 74), "From the road": ((-62, 44, 3.8), (-22, -10, 6), 84), "From the south": ((6, -62, 3.2), (16, 0, 6), 112)}

if __name__ == "__main__":
    T = place("--far" in sys.argv)
    P = {k: shot(T, *v) for k, v in VIEWS.items()}
    if "--beside" in sys.argv:
        import os
        B = Image.open(os.environ["YSAN"]).convert("L")
        q = np.array(B)       # its captions go: a strip under each panel's solid ground, and the first
        for half in (q[:, :B.width//2], q[:, B.width//2:]):
            solid = np.r_[-1, np.flatnonzero((half < 60).mean(1) > .9)]
            for y in solid[np.r_[np.diff(solid) > 34, True]]:
                half[y+1:y+1+42] = 255
        B = Image.fromarray(q)
        B = B.resize((W, round(B.height*W/B.width)), Image.LANCZOS)
    else:
        B = Image.new("L", (W, 0), 255)
    S = Image.new("L", (W+20, len(P)*(H+20)+B.height+20), 255)
    for i, (k, I) in enumerate(P.items()):
        S.paste(I, (10, 10+i*(H+20)))
    S.paste(B, (10, 10+len(P)*(H+20)))
    S.save(Path(sys.argv[1]), quality=90)
