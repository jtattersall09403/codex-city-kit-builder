"""python cities/coldbrine/outline.py     Both outlines, black on white, from the road north, the south and the lake, and the one plan. Coarse masses at true size; the built models take their place once they exist (BUILT=1)."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import land
from land import HERE, hedge

OUT = HERE/"progress"/"gallery"


def block(P, z0, z1, top=1.):
    P = np.asarray(P, float)
    m = P.mean(0)
    lo = np.column_stack([P, np.full(len(P), z0)])
    hi = np.column_stack([m+(P-m)*top, np.full(len(P), z1)])
    T = []
    for i in range(len(P)):
        j = (i+1) % len(P)
        T += [[lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]]]
    return T+[[hi[0], hi[i], hi[i+1]] for i in range(1, len(P)-1)]


def rect(x, y, a, w, d):
    c, s = math.cos(a), math.sin(a)
    return [(x+p*c-q*s, y+p*s+q*c) for p, q in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))]


def house(x, y, a, w, d, z, wall, ridge, hip=0.):
    c, s = math.cos(a), math.sin(a)
    at = lambda p, q, h: (x+p*c-q*s, y+p*s+q*c, h)
    A = [at(-w/2, -d/2, z+wall), at(w/2, -d/2, z+wall), at(w/2, d/2, z+wall), at(-w/2, d/2, z+wall)]
    R = [at(-w/2+hip, 0, z+ridge), at(w/2-hip, 0, z+ridge)]
    return block(rect(x, y, a, w-.8, d-.8), z-.3, z+wall)+[[A[0], A[1], R[1]], [A[0], R[1], R[0]], [A[2], A[3], R[0]], [A[2], R[0], R[1]], [A[1], A[2], R[1]], [A[3], A[0], R[0]]]


def coarse():
    T = []
    for i, P in enumerate(land.WALLS):
        for a, b in zip(P[::2], P[2::2]):
            m, d = (a+b)/2, b-a
            T += block(rect(*m, math.atan2(d[1], d[0]), np.linalg.norm(d), .9), land.LEVEL[i]-.6, land.LEVEL[i]+.2)
    Y = land.YARD
    x, y, a, z = Y["PanHouse"]
    T += house(x, y, a, 18.6, 7.8, z, 2.3, 5.2)
    for p in (-4.4, 3.6):
        T += block(rect(x+p*math.cos(a), y+p*math.sin(a), a, .9, .9), z+3, z+6.9)
    x, y, a, z = Y["Hut"]
    T += house(x, y, a, 6., 5.2, z, 2.6, 4.7)
    x, y, a, z = Y["Shed"]
    T += house(x, y, a, 8.8, 5.4, z, 2.1, 3.8, 1.2)
    x, y, a, z = Y["Headframe"]
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p, q = np.array((x+i*2.7, y+j*2.7)), np.array((x+i*.7, y+j*.7))
        lo, hi = rect(*p, 0, .36, .36), rect(*q, 0, .36, .36)
        for k in range(4):
            n = (k+1) % 4
            A = [(*lo[k], z), (*lo[n], z), (*hi[n], z+8.6), (*hi[k], z+8.6)]
            T += [[A[0], A[1], A[2]], [A[0], A[2], A[3]]]
    C = [(x+1.1*math.cos(t), y+.0, z+8.9+1.1*math.sin(t)) for t in np.linspace(0, math.tau, 15)[:-1]]
    T += [[C[0], C[i], C[i+1]] for i in range(1, 13)]
    M = []
    S = np.arange(0, land.HLEN+.1, 1.4)
    g = np.random.default_rng(4)
    top = lambda s: 13.1+.55*math.sin(s*.11+1)+.35*math.sin(s*.31)-1.2*math.exp(-(min(s, land.HLEN-s)/2.6)**2)
    for a, b in zip(S, S[1:]):
        if abs((a+b)/2-land.GAP) < 2.6:
            M += block([hedge(a, -6)[:2], hedge(b, -6)[:2], hedge(b, 6)[:2], hedge(a, 6)[:2]], 7.4, 11.5)
            continue
        M += block([hedge(a, -6.6)[:2], hedge(b, -6.6)[:2], hedge(b, 6.6)[:2], hedge(a, 6.6)[:2]], 4.6, top(a)+g.uniform(-.2, .2), .97)
        for u in (-6., -3, 3, 6.):
            M += block(rect(*hedge(a+g.uniform(0, .6), u)[:2], g.uniform(0, 3), .34, .34), -1, 5)
    x, y = hedge(land.GAP, 3.6)[:2]
    M += house(x, y, land.HTURN, 10.4, 6.6, 7.9, 2.2, 7.2, 1.6)
    return dict(coldbrine=np.array(T, float), marshgate=np.array(M, float))


def built():
    import importlib.util
    import scene
    return {k: np.concatenate(v) for k, v in scene.solids().items()}


def draw(T, eye, aim, lens, size=(1500, 500), ink=(0, 0, 0), im=None):
    """Plain projection: every triangle one flat ink."""
    im = im or Image.new("RGB", size, "white")
    D = ImageDraw.Draw(im)
    e, f = np.asarray(eye, float), np.asarray(aim, float)-np.asarray(eye, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1.))
    r /= np.linalg.norm(r)
    q = np.cross(r, f)
    V = np.asarray(T, float)-e
    x, y, z = V @ r, V @ q, V @ f
    ok = (z > .5).all(1)
    k = lens/36*size[0]
    px, py = size[0]/2+x[ok]/z[ok]*k, size[1]/2-y[ok]/z[ok]*k
    for a, b in zip(px, py):
        if a.max() > 0 and a.min() < size[0]:
            D.polygon(list(zip(a, b)), fill=ink)
    return im


VIEWS = dict(north=((66, 100, 7.), (14, -8, 5), 26), top=((8, 97, 8.6), (6, -10, 3.5), 20), south=((58, -96, 3.2), (24, -18, 6), 26), lake=((-36, -78, 2.2), (14, -22, 6), 22))


def main():
    M = built() if os.environ.get("BUILT") else coarse()
    G = land.triangles(step=2)
    rows = []
    for k, (e, a, l) in VIEWS.items():
        for n, T in (("Coldbrine", M["coldbrine"]), ("Marshgate", M["marshgate"]), ("both", np.concatenate(list(M.values())))):
            im = draw(G, e, a, l, (1000, 330), (205, 205, 205))
            rows.append(draw(T, e, a, l, (1000, 330), (0, 0, 0), im))
    sheet = Image.new("RGB", (3020, 340*len(VIEWS)), "white")
    for i, im in enumerate(rows):
        sheet.paste(im, (i % 3*1010, i//3*340))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT/"c01-outlines.jpg", quality=88)
    plan().save(OUT/"c02-plan.jpg", quality=90)


def plan(k=8):
    """The one drawing: ground, road, pans, yard, hedge and the strip that stays grass."""
    x0, x1, y0, y1 = -80, 100, -85, 100
    P = lambda x, y: ((x-x0)*k, (y1-y)*k)
    Z = land.LAND
    gy, gx = np.gradient(Z)
    sh = np.clip(.72+(-gx*.7+gy*.7)*.7, .3, 1)[..., None]*np.array((.62, .68, .50))
    sh[Z < 0] = (.35, .45, .55)
    a, b, c, d = int(x0-land.X0), int(x1-land.X0), int(y0-land.Y0), int(y1-land.Y0)
    im = Image.fromarray((sh[c:d, a:b][::-1]*255).astype("u1")).resize(((x1-x0)*k, (y1-y0)*k), Image.BICUBIC)
    D = ImageDraw.Draw(im)
    H = [hedge(-1, -17), hedge(land.HLEN+1, -17), hedge(land.HLEN+1, 17), hedge(-1, 17)]
    D.line([P(*q[:2]) for q in [*H, H[0]]], fill=(235, 235, 160), width=2)
    D.polygon([P(*q[:2]) for q in (hedge(0, -7), hedge(land.HLEN, -7), hedge(land.HLEN, 7), hedge(0, 7))], fill=(28, 48, 26))
    D.line([P(*hedge(-3, 0)[:2]), P(*hedge(land.HLEN+3, 0)[:2])], fill=(10, 14, 16), width=3*k)
    D.line([P(*q) for q in land.ROADLINE.coords], fill=(168, 142, 100), width=4*k)
    T = ((96, 130, 60), (134, 150, 70), (170, 62, 48), (122, 26, 34), (206, 128, 130), (200, 200, 196), (246, 246, 242))
    for f, t, w in zip(land.FLOORS, T, land.WALLS):
        D.polygon([P(*q) for q in f.exterior.coords], fill=t)
    for w in land.WALLS:
        D.line([P(*q) for q in w], fill=(70, 66, 62), width=k)
    for n, (x, y, a, z) in land.YARD.items():
        w, d, _ = land.PADS[n]
        D.polygon([P(*q) for q in rect(x, y, a, w-.8, d-.8)], fill=(58, 46, 38))
    for o in (land.HOLLOW, land.ADIT):
        x, y = o["at"]
        D.ellipse([*P(x-3.5, y+3.5), *P(x+3.5, y-3.5)], fill=(30, 28, 30))
    return im


if __name__ == "__main__":
    main()
