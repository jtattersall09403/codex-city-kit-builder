"""A piece that a city makes for itself, as a row of the furnishing table, so that put.py lays it like any held one.

    from furnish import own
    rows = {'coldbrine salt bin': own.row(mesh, form='coldbrine:SaltBin', kind='store', suits='Dunmer', like='wide barrel stand', made='what the held one lacks')}
    own.write('coldbrine', rows, 'whose furniture this is')          # kits/core/furnish/made/coldbrine.json, which put.table() reads

The piece stands on z 0 with its front to -y. Its outlines are drawn 12 mm outside the shape and never inside it, between a few heights, as table.json has them."""
import hashlib
import json
from pathlib import Path

import numpy as np

CUTS, OUT = (0., .05, .3, .6, .9, 1.3, 1.9, 9.), .012


def outlines(T, lo, hi):
    """What of the triangles lies between two heights, from above: a list of outlines."""
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    got = []
    for t in T[(T[..., 2].max(1) > lo) & (T[..., 2].min(1) < hi+1e-6)]:
        p = [q for q in t if lo <= q[2] <= hi]
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            p += [a+(b-a)*(h-a[2])/(b[2]-a[2]) for h in (lo, hi) if (a[2]-h)*(b[2]-h) < 0]
        if p: got.append(MultiPoint([q[:2] for q in p]).convex_hull.buffer(OUT, quad_segs=2))
    g = unary_union(got); out = []
    for p in getattr(g, 'geoms', [g]):
        e, tol = p.exterior.simplify(OUT/2), OUT
        while len(e.coords) > 25: e, tol = type(p)(p.exterior).buffer(tol, join_style='mitre', mitre_limit=2.).simplify(tol).exterior, tol*1.5
        if type(p)(e).area > .0004: out.append([[round(x, 3), round(y, 3)] for x, y in list(e.coords)[:-1]])
    return out


def row(m, form, kind, suits, like, made, tops=(), front='-y', **more):
    T = np.concatenate([np.asarray(v[0], float).reshape(-1, 3, 3) for v in m.merged().values()]); lo, hi = T.min((0, 1)), T.max((0, 1)); w, d = hi[:2]-lo[:2]
    r = dict(form=form, kind=kind, suits=suits, like=like, made=made, size=[round(float(v), 3) for v in hi-lo], middle=[round(float(v), 3) for v in (hi+lo)[:2]/2], front=front,
             layers=[dict(z=[a, round(min(b, float(hi[2])), 3)], outlines=o) for a, b in zip(CUTS, CUTS[1:]) if a < hi[2]-.004 and (o := outlines(T, a, b))], tops=list(tops), **more)
    if kind in ('table', 'container', 'shelf', 'station'): r.setdefault('use', [dict(side='-y', stand=[round(float(lo[0]+hi[0])/2, 3), round(float(lo[1])-.36, 3)])])
    return r | dict(digest=hashlib.sha1(json.dumps(r, sort_keys=True).encode()).hexdigest()[:12])


def write(city, rows, about):
    f = Path(__file__).with_name('made')/f'{city}.json'; f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(dict(about=about, pieces=rows), separators=(',', ':'))+'\n'); return f
