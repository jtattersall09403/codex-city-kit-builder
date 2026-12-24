"""python cities/highwater/outline.py OUT.png [--beside] [--far]     Highwater in black on white from the barge's side, the road and the south; with --beside, four other places under it.

Beside it: Ysan from its own picture on origin/build/ysan (YSAN names the file), and what YSAN's outline.py draws of Tsonac, Thorn and Gideon when their checkouts are there.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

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
    """A held boat with a mast, as a plain mass: for the outline only."""
    x, y, z = plan.BOAT[:3]
    a = plan.BOAT[3]
    h = [(-3.6, 0, .9), (-2.4, -1.0, .75), (0, -1.25, .7), (2.4, -1.0, .8), (3.7, 0, 1.1), (2.4, 1.0, .8), (0, 1.25, .7), (-2.4, 1.0, .75)]
    k = [(p[0]*.8, p[1]*.4, 0) for p in h]
    T = [[h[i], h[(i+1) % 8], k[i]] for i in range(8)]+[[h[(i+1) % 8], k[(i+1) % 8], k[i]] for i in range(8)]
    T += [[(.3, -.07, 0), (.3, .07, 0), (.3, 0, 5.4)], [(.23, 0, 0), (.37, 0, 0), (.3, 0, 5.4)], [(-3.4, -.9, .8), (-1.2, -.9, .8), (-2.3, 0, 2.2)], [(-3.4, .9, .8), (-1.2, .9, .8), (-2.3, 0, 2.2)]]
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
    F = ImageFont.load_default(24)
    if "--beside" in sys.argv:
        import os
        B = Image.open(os.environ["YSAN"]).convert("L")
        B = B.resize((W, round(B.height*W/B.width)), Image.LANCZOS)
    else:
        B = Image.new("L", (W, 0), 255)
    S = Image.new("L", (W+20, len(P)*(H+40)+B.height+20), 255)
    D = ImageDraw.Draw(S)
    for i, (k, I) in enumerate(P.items()):
        D.text((10, 6+i*(H+40)), k, 0, F)
        S.paste(I, (10, 36+i*(H+40)))
    S.paste(B, (10, 10+len(P)*(H+40)))
    S.save(Path(sys.argv[1]), quality=90)
