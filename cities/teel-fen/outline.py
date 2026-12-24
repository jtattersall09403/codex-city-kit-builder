"""python cities/teel-fen/outline.py OUT.jpg [YSAN_OUTLINE]     Teel-Fen in black on white from the road, the south and the west; under it, if given, Ysan's sheet, which has Tsonac, Thorn and Gideon on it.

The game's own young Hist is drawn here as a plain post and ball of its measured size, so that the outline can be judged whole. It is in no other picture and in no file of the game.
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import models
import plan
from stock import arrays

W, H = 1500, 330


def ball(c, r, squash=1.):
    t, p = np.meshgrid(np.linspace(0, 2*math.pi, 21), np.linspace(-math.pi/2, math.pi/2, 11))
    P = np.stack([c[0]+r*np.cos(p)*np.cos(t), c[1]+r*np.cos(p)*np.sin(t), c[2]+r*squash*np.sin(p)], -1)
    a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])


def place():
    M = models.pieces()
    T = []
    for k, x, y, a, z, _ in plan.seated():
        c, s = math.cos(a), math.sin(a)
        T.append(arrays(M[k]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T+(x, y, z))
    x, y, _ = plan.TREE
    z = plan.ground(x, y)
    T += [ball((x, y, z+5.6), 4.6, .62), np.array([[(x+1.7*math.cos(t), y+1.7*math.sin(t), z-1), (x+1.7*math.cos(t+.6), y+1.7*math.sin(t+.6), z-1), (x+.8*math.cos(t), y+.8*math.sin(t), z+4)] for t in np.linspace(0, 6.28, 16)])]
    return np.concatenate(T)          # the marsh itself is left out, so that each foot can be seen


def shot(T, eye, aim, wide):
    eye, aim = np.array(eye, float), np.array([aim[0], aim[1], eye[2]], float)
    f = (aim-eye)/np.linalg.norm(aim-eye)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r)
    Q = T-eye
    d = Q @ f
    on = (d > .5).all(1)
    Q, d = Q[on], d[on]
    k = W/math.tan(math.radians(wide/2))
    p = np.stack([W+Q @ r/d*k, H*1.72-Q[..., 2]/d*k], -1)
    I = Image.new("L", (W*2, H*2), 255)
    D = ImageDraw.Draw(I)
    for t in p[((p > -2000) & (p < 9000)).all((1, 2))]:
        D.polygon([tuple(v) for v in t], fill=0)
    return I.resize((W, H), Image.LANCZOS)


VIEWS = {"From the road, north-west of the tree": ((18, 54, 4.6), (34, 0), 84), "The near half, from the south": ((14, -46, 4.6), (18, 0), 84), "The far half, from the south": ((-88, -64, 4.6), (-84, 0), 80), "From the south-west, over the other water": ((-150, -58, 3.6), (-112, -10), 64)}


def main():
    T = place()
    F = ImageFont.load_default(22)
    P = {k: shot(T, *v) for k, v in VIEWS.items()}
    S = Image.new("L", (W+40, len(P)*(H+40)+10), 255)
    D = ImageDraw.Draw(S)
    for i, (k, I) in enumerate(P.items()):
        D.text((20, 8+i*(H+40)), k, 0, F)
        S.paste(I, (20, 38+i*(H+40)))
    if len(sys.argv) > 2:
        O = Image.open(sys.argv[2]).convert("L")
        O = O.resize((W, round(O.height*W/O.width)))
        R = Image.new("L", (S.width, S.height+O.height+44), 255)
        R.paste(S, (0, 0))
        ImageDraw.Draw(R).text((20, S.height+8), "Beside it: Ysan (the first four), then Tsonac, Thorn and Gideon", 0, F)
        R.paste(O, (20, S.height+40))
        S = R
    S.save(sys.argv[1], quality=85)


if __name__ == "__main__":
    main()
