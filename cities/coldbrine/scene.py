"""What look.py draws: every piece of both places where it stands, the ground, the water and the brine. Held pieces are not drawn: no stand-in is ever in a picture."""
import os

import numpy as np
from shapely import distance, points
from shapely.geometry import Polygon

import land
import models
from stock import mesh, noise2


def ground():
    """The land in half metres. The road, the yard and the hollow are trodden earth; the grass meets them by a ragged edge."""
    x, y = np.arange(land.XS[0], land.XS[-1], .75), np.arange(land.YS[0], land.YS[-1], .75)
    X, Y = np.meshgrid(x, y)
    Z = land.ground(X, Y)
    pts = points(X, Y)
    r = distance(land.ROADLINE, pts)-1.9
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    P = {k: v[:2] for k, v in land.YARD.items()}
    h = land.HOLLOW["at"]
    paths = [LineString([(1, -1), P["Headframe"], (-17, -13), P["CookFire"], (-30, -17)]), LineString([(-17, -13), P["Hut"]]), LineString([(-17, -13), (-18.5, -12.5)]), LineString([(-36, -8), (-44, -4), (-60, 1), h, (-62, 18), (-66, 27), land.ADIT["at"]]), LineString([P["CookFire"], (-36, -11), (-36, -8)])]
    yard = distance(unary_union([*[q.buffer(.9) for q in paths], Point(P["CookFire"]).buffer(3.2), Point(P["Headframe"]).buffer(4.5), Polygon([(-35, -13.5), (-13, -11.5), (-13, -14.5), (-35, -16)]), Point(h).buffer(4.), Polygon([(-37, -13), (-37, -27), (-24, -27.5), (-8, -28), (-4, -20), (-1, -9), (-6, -2), (-14, -2.5)])]), pts)
    s, u = land.hedge_su(X, Y)
    ditch = np.where((s > -2) & (s < land.HLEN+2), np.abs(u)-5.2, 9.)
    shore = (Z-.38)*5
    d = np.minimum(np.minimum(r, yard-.3), np.minimum(ditch, shore))+.55*noise2(X*1.6, Y*1.6, 5)+.9*noise2(X*.35, Y*.35, 15)*(yard < r)+.2*noise2(X*5, Y*5, 6)
    near = np.clip(1-(d-.05)/.8, 0, 1)
    A = np.stack([X, Y, Z], -1)
    N = np.stack([-np.gradient(Z, .75, axis=1), -np.gradient(Z, .75, axis=0), np.ones_like(Z)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    wet = np.clip((.55-Z)/.6, 0, 1)
    shade = np.clip((.92-.35*wet)*(1+.07*noise2(X*.6, Y*.6, 9)), .1, 1)
    stone = np.clip((.80-N[..., 2]+.05*noise2(X*2, Y*2, 4))/.12, 0, 1)
    C = np.stack([shade, near, stone], -1)                  # look.py's ground: how light, how much bare earth, how much rock
    q = lambda B: np.stack([B[:-1, :-1], B[:-1, 1:], B[1:, 1:], B[1:, :-1]], 2).reshape(-1, 4, 3)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3)
    T, n = q(A), q(N)
    M = mesh.Mesh()
    side = np.abs(n.mean(1)).argmax(1)
    UV = np.where((side == 2)[:, None, None], T[..., :2], np.where((side == 0)[:, None, None], T[..., 1:], T[..., ::2]))
    M.tris("land", T, UV/3., q(C), n)
    for E, out in ((A[0], (0, -1)), (A[-1], (0, 1)), (A[:, 0], (-1, 0)), (A[:, -1], (1, 0))):       # past its edge it falls away to the bare country
        F = E+np.array([*out, 0])*160.
        F[:, 2] = np.where(E[:, 2] > .62, .5, E[:, 2])
        G = np.stack([E, F]) if out[0]-out[1] > 0 else np.stack([F, E])
        M.grid("land", G, G[..., :2]/3., (.85, 0, 0), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0))
    return M


def make(want=None):
    P, R = {}, []
    for place in ("coldbrine", "marshgate"):
        p = models.pieces(place, want)
        if os.environ.get("FAR"):
            import far
            p.update(far.pieces(place))
        r = [q for q in models.refs(place, want) if q[0] in p]
        P.update({k: p[k].merged() for k in {q[0] for q in r}})
        R += r
    W = mesh.Mesh()
    W.quad("water", (-600, -600, 0), (700, -600, 0), (700, 600, 0), (-600, 600, 0))
    B = mesh.Mesh()
    if want is None or "pans" in want:
        import pans
        for z, ring in pans.waters():
            B.poly("brine", [(*p, z) for p in ring])
    if want is None or "rocks" in want:
        import rocks
        for z, ring in rocks.waters():
            B.poly("pool", [(*p, z) for p in ring])
    far = mesh.Mesh()                                       # the country past the edge of the heights: bare, so that no picture ends in the air
    T = [(-600, -600), (700, -600), (700, land.YS[0]+2), (-600, land.YS[0]+2)], [(land.XS[-1]+15, -150), (700, -150), (700, 600), (land.XS[-1]+15, 600)], [(-600, -150), (land.XS[0]+2, -150), (land.XS[0]+2, 600), (-600, 600)]
    for t in T[:1]+T[2:]:
        far.poly("land", [(*p, .6) for p in t], [(p[0]/3, p[1]/3) for p in t], (.7, 0, 0))
    P.update(Ground=ground().merged(), Water=W.merged(), Far=far.merged())
    R += [(k, 0, 0, 0, 0, 1.) for k in ("Ground", "Water", "Far")]
    if B.parts:
        P["Brine"] = B.merged()
        R.append(("Brine", 0, 0, 0, 0, 1.))
    return dict(pieces=P, refs=R)
