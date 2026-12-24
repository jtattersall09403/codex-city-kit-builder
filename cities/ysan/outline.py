"""python cities/ysan/outline.py OUT.png [--beside]     Ysan in black on white from the road, the jetty's end, the sea and the south; with --beside, three other places under it.

Beside it: Tsonac from its exterior's own triangles (TSONAC names its scene.npz), Thorn from the bounds of every placed model (a box each, so its roofs are square here), Gideon from its kit's picture.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import far
import models
import plan
from stock import HERE

W, H = 1000, 360


def turned(P, x, y, a, z, s=1.):
    c, n = math.cos(a), math.sin(a)
    return np.stack([P[..., 0]*c-P[..., 1]*n, P[..., 0]*n+P[..., 1]*c, P[..., 2]], -1)*s+(x, y, z)


def ysan(coarse=False):
    M = {**models.pieces(), **(far.pieces() if coarse else {})}
    P = {k: np.concatenate([r[0] for rows in m.parts.values() for r in rows]) for k, m in M.items()}
    T = [turned(P[k], x, y, a, z) for k, x, y, a, z, *_ in plan.seated()]
    tent = np.array([[(-2.2, -2.1, 0), (2.2, -2.1, 0), (0, -2.1, 3.4)], [(-2.2, 2.1, 0), (2.2, 2.1, 0), (0, 2.1, 3.4)], [(-2.2, -2.1, 0), (0, -2.1, 3.4), (0, 2.1, 3.4)], [(-2.2, -2.1, 0), (-2.2, 2.1, 0), (0, 2.1, 3.4)], [(2.2, -2.1, 0), (0, -2.1, 3.4), (0, 2.1, 3.4)], [(2.2, -2.1, 0), (2.2, 2.1, 0), (0, 2.1, 3.4)]])
    T += [turned(tent, x, y, a, z, s) for n, (x, y, a, z, s) in plan.tents().items() if n != "Trader"]
    G = plan.heights()
    Z = np.array(G["z"], float)
    X, Y = np.meshgrid(G["x0"]+np.arange(Z.shape[1])*G["step"], G["y0"]+np.arange(Z.shape[0])*G["step"])
    Q = np.stack([X, Y, Z], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    T.append(np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]))
    return np.concatenate(T)


def shot(T, eye, aim, wide):
    """What stands against the sky. wide: the degrees across the picture."""
    eye, aim = np.array(eye, float), np.array([aim[0], aim[1], eye[2]], float)       # level, the horizon low in the picture
    f = (aim-eye)/np.linalg.norm(aim-eye)
    r = np.cross(f, [0, 0, 1.])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    Q = T-eye
    d = Q @ f
    on = (d > .5).all(1)
    Q, d = Q[on], d[on]
    k = W*2/2/math.tan(math.radians(wide/2))
    p = np.stack([W+Q @ r/d*k, H*1.72-Q @ u/d*k], -1)
    I = Image.new("L", (W*2, H*2), 255)
    D = ImageDraw.Draw(I)
    for t in p[((p > -900) & (p < 5000)).all((1, 2))]:
        D.polygon([tuple(v) for v in t], fill=0)
    D.rectangle((0, H*1.72, W*2, H*2), fill=0)
    return I.resize((W, H), Image.LANCZOS)


VIEWS = {"From the road": ((-108, 14, 3.4), (-50, -4, 8), 82), "From the end of the jetty": ((32, 4.3, 2.95), (-28, 9, 8), 80), "From the sea, east": ((95, -30, 1.8), (-25, 5, 8), 52), "From the water, south": ((-38, -98, 2.), (-38, 3, 8), 62)}


def beside():
    out = {}
    z = np.load(os.environ.get("TSONAC", "/home/user/codex-city-kit-builder/work/ts/scene.npz"))
    T = np.concatenate([z[k][..., :3] for k in z.files if k.startswith("city:")]).astype(float)
    lo, hi = np.percentile(T.reshape(-1, 3), 1, 0), np.percentile(T.reshape(-1, 3), 99, 0)
    c = (lo+hi)/2
    out["Tsonac"] = shot(T, (c[0]-20, lo[1]-70, 6), (c[0], c[1], 22), 62)
    git = lambda f: subprocess.check_output(["git", "show", f"origin/kits/thorn-faces:cities/thorn/draft/{f}"], cwd=HERE, text=True)
    B = json.loads(git("bases.json"))
    box = np.array([(0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 3, 7), (1, 7, 5)])
    T = []
    for ln in git("refs.jsonl").splitlines():
        r = json.loads(ln)
        o = B.get(r["key"], {}).get("obnd")
        if not o or max(o[3]-o[0], o[4]-o[1]) > 4500:
            continue
        o = np.array(o, float)
        V = np.array([(o[3*i], o[3*j+1], o[3*k+2]) for k in (0, 1) for j in (0, 1) for i in (0, 1)])
        T.append(turned(V[box], *r["pos"][:2], -r["turn"], r["pos"][2], 1.) if r.get("scale", 1) == 1 else turned(V[box]*r["scale"], *r["pos"][:2], -r["turn"], r["pos"][2]))
    T = np.concatenate(T)/70.
    c = np.median(T.reshape(-1, 3), 0)
    lo = np.percentile(T.reshape(-1, 3), 2, 0)
    out["Thorn (boxes)"] = shot(T, (c[0], lo[1]-60, 6), (c[0], c[1], 14), 62)
    g = Image.open(HERE.parents[1]/"docs/images/kits/gideon.jpg").convert("RGB")
    a = np.asarray(g, float)
    sky = np.abs(a-a[8, 8]).sum(-1) < 26
    for x in range(a.shape[1]):       # only what is open to the sky from above
        k = np.argmin(sky[:, x]) if not sky[:, x].all() else len(sky)
        sky[k:, x] = False
    out["Gideon"] = Image.fromarray((sky*255).astype("u1")).resize((W, round(W*a.shape[0]/a.shape[1])), Image.LANCZOS).crop((0, 60, W, 60+H))
    return out


def sheet(P, out, cols=2):
    F = ImageFont.load_default(26)
    rows = -(-len(P)//cols)
    S = Image.new("L", (cols*(W+20)+20, rows*(H+54)+10), 255)
    D = ImageDraw.Draw(S)
    for i, (k, I) in enumerate(P.items()):
        x, y = 20+(i % cols)*(W+20), 10+(i//cols)*(H+54)
        D.text((x, y), k, 0, F)
        S.paste(I, (x, y+36))
    w = min(1600, S.width)
    S.resize((w, round(S.height*w/S.width)), Image.LANCZOS).save(out, quality=90)


if __name__ == "__main__":
    T = ysan("--far" in sys.argv)
    P = {k: shot(T, *v) for k, v in VIEWS.items()}
    if "--beside" in sys.argv:
        P.update(beside())
    sheet(P, Path(sys.argv[1]))
