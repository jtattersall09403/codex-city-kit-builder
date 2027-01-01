"""What lies underfoot, painted loose and cut out: straw, reed ends, leaf and dust, to lay flat over any floor, deck or trodden ground.

    colour, height, shine, metres, alpha = strewn.strewn(strewn.Strewn())      # LOOKS: cutout=True, gloss=10, spec=.08
    strewn.lay(m, 'MyStraw', points, size=.9, z=.02, seed=1)                    # cards on a floor; points: (x, y) or (x, y, z), one each

One sheet holds four pictures: `wisp` (a few stems), `scatter`, `thick` (a trodden heap, dark in its middle) and `drift`, a strip that is thick along one side: it lies along the
foot of a wall. A floor of single modelled stems reads as sticks; forty of these cards, 80 triangles, read as a floor that is lived on. Keep a few modelled stems among them.
"""
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import field
from .field import ease, noise
from .masonry import lin

CELL = dict(wisp=(0, 0), scatter=(1, 0), thick=(0, 1), drift=(1, 1))


@dataclass(frozen=True)
class Strewn:
    straw: tuple = ((196, 166, 104), (168, 136, 82), (132, 104, 62), (98, 78, 50), (212, 188, 132))
    dust: tuple = (74, 58, 40)
    stem: tuple = (2.0, 5.6)            # how thick a stem is, pixels of a cell of 1024: 4 to 10 for reed
    long: float = 1.                    # how long: 1 for chopped straw, 2.6 for reed as it was pulled
    many: float = 1.                    # how many: fewer where they are long and thick
    seed: int = 1


def strewn(look=Strewn(), n=1024):
    g, N = np.random.default_rng(look.seed+71), n*2
    h2 = N//2
    col, hei, alp = Image.new("RGB", (N, N), tuple(look.dust)), Image.new("L", (N, N), 0), Image.new("L", (N, N), 0)
    dc, dh, da = (ImageDraw.Draw(q) for q in (col, hei, alp))
    bed = np.zeros((N, N), "f4")
    yy, xx = np.mgrid[:h2, :h2]/h2
    for name, (cx, cy) in CELL.items():
        count = dict(wisp=34, scatter=230, thick=900, drift=760)[name]
        count = max(9, round(count*look.many))
        for i in range(count):
            f = i/count
            if name == "drift":
                x, y, a = g.uniform(.10, .90), .95-abs(g.normal(0, .26)), g.normal(0, .42)
            else:
                r, b = dict(wisp=.17, scatter=.25, thick=.19)[name]*abs(g.normal(0, 1)), g.uniform(0, math.tau)
                x, y, a = .5+r*math.cos(b), .5+r*math.sin(b), g.uniform(0, math.tau) if name != "wisp" else g.normal(.6, .5)
            L, w = min(.80, g.uniform(.05, .20)*(1.5 if name == "wisp" else 1)*look.long*(1 if g.random() < .6 else .45)), g.uniform(*look.stem)*N/2048
            bend = g.normal(0, .07)*L
            t = np.linspace(-.5, .5, 7)
            X, Y = x+L*t*math.cos(a)-bend*(1-4*t*t)*math.sin(a), y+L*t*math.sin(a)+bend*(1-4*t*t)*math.cos(a)
            if X.min() < .015 or Y.min() < .015 or X.max() > .985 or Y.max() > .985:
                continue
            P = [((cx+p)*h2, (cy+q)*h2) for p, q in zip(X, Y)]
            c = np.array(look.straw[int(g.integers(len(look.straw)))])*g.uniform(.72, 1.12)*(.62+.38*f)
            up = int(60+180*f)
            dc.line([(p[0]+w*.6, p[1]+w*.8) for p in P], fill=tuple(int(q*.25) for q in c), width=round(w*1.4))          # its own shadow
            da.line(P, fill=255, width=round(w*1.15))
            dc.line(P, fill=tuple(int(min(255, q)) for q in c), width=round(w))
            dc.line([(p[0]-w*.18, p[1]-w*.22) for p in P], fill=tuple(int(min(255, q*1.22)) for q in c), width=max(1, round(w*.30)))
            dh.line(P, fill=up, width=round(w))
            if g.random() < .25:                              # a joint in the reed
                k = P[int(g.integers(1, 6))]
                dc.ellipse([k[0]-w*.6, k[1]-w*.6, k[0]+w*.6, k[1]+w*.6], fill=tuple(int(q*.6) for q in c))
        q = noise(look.seed+5+cx+2*cy, 5, 70, 1.1, shape=(h2, h2))
        if name == "drift":
            b = ease(yy+.10*q, .62, .84)*ease(np.minimum(xx, 1-xx)+.04*q, .06, .16)*(yy < .985)
        else:
            b = 1-ease(np.hypot(xx-.5, yy-.5)+.05*q, dict(wisp=.0, scatter=.10, thick=.21)[name], dict(wisp=.04, scatter=.22, thick=.33)[name])
        bed[cy*h2:(cy+1)*h2, cx*h2:(cx+1)*h2] = b*(.0 if name == "wisp" else 1)
    fine = noise(look.seed+9, 60, 500, .6, shape=(N, N))
    dirt = (bed*(.62+.38*fine) > .42).astype("f4")
    C = np.asarray(col, "f4")
    cut = np.maximum(np.asarray(alp, "f4")/255, dirt)
    down = lambda a: np.asarray(Image.fromarray(a.astype("f4")).resize((n, n), Image.BOX), "f4")
    # the colour runs on past each stem, so that no dark line shows at the cut
    near = np.asarray(col.filter(ImageFilter.GaussianBlur(3)), "f4")
    C = np.where((cut > .02)[..., None], C, near)
    C = np.stack([down(C[..., k]) for k in range(3)], -1)
    H = down(np.asarray(hei.filter(ImageFilter.GaussianBlur(1)), "f4")/255)*.006
    c = lin(C)*(1+.10*noise(look.seed+3, 3, 30, 1.1, shape=(n, n)))[..., None]
    return c.clip(0, 1).astype("f4"), H.astype("f4"), np.full((n, n), .12, "f4"), 1., (down(cut)*1.35).clip(0, 1).astype("f4")


def lay(m, mat, points, size=.9, z=.02, seed=0, kinds=("scatter", "thick", "scatter", "wisp"), col=1., wall=None):
    """Cards laid flat, each a hair over the last so that none flickers. wall(p): the way from p to the wall behind it, for a strip of `drift`. 2 triangles each."""
    g = np.random.default_rng(abs(int(seed))+17)
    for i, p in enumerate(points):
        p = np.array([p[0], p[1], (p[2] if len(p) > 2 else 0)+z+.0011*(i % 9)], float)
        w = wall(p) if wall else None
        k = "drift" if w is not None else kinds[int(g.integers(len(kinds)))]
        a = math.atan2(w[1], w[0])-math.pi/2 if w is not None else g.uniform(0, math.tau)
        s = size*g.uniform(.75, 1.25)
        x, y = np.array([math.cos(a), math.sin(a), 0])*s/2, np.array([-math.sin(a), math.cos(a), 0])*s/2*(.72 if w is not None else 1)
        cx, cy = CELL[k]
        e = .006
        u0, u1, v0, v1 = cx/2+e, cx/2+.5-e, 1-cy/2-e, .5-cy/2+e
        if g.random() < .5:
            u0, u1 = u1, u0
        c = np.asarray(col, float)*g.uniform(.78, 1.12)
        q = [p-x+y, p-x-y, p+x-y, p+x+y] if w is None else [p-x+y*.0, p-x-y*2, p+x-y*2, p+x+y*.0]          # a drift ends at the wall
        uv = [(u0, v1), (u0, v0), (u1, v0), (u1, v1)]
        if np.cross(q[1]-q[0], q[2]-q[0])[2] < 0:
            q, uv = q[::-1], uv[::-1]
        m.quad(mat, *q, uv, c)
    return m
