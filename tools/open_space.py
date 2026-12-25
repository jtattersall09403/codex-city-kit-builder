"""How dressed an open space looks to somebody standing in it, by the measure taken on Bethesda's own cities.

    from open_space import measure, passes
    r = measure(built, dressing, outline, top)      # triangles in metres, N x 3 x 3; the space's outline, x y; the height its floor is looked for from

Somebody stands every 2 m over the space, each stand dropped by a ray to what is built, the eye 1.6 m above it. Rays go out on 36 bearings and 10
pitches and stop at the first triangle within 14 m, each weighed by the cosine of its pitch. A look is 7 neighbouring bearings. Its share is the
weight of the rays that meet dressing first, over the weight of the rays that count: those that hit anything, and the five that look at the ground.
`dressed` is the middle share of all looks, `blank` the part of them under .01. Both have to hold.

Dressing: every tree and plant; things set down, under 4.5 m across; fittings under 9 m, as lamps, braziers, signs, banners, awnings, moss, rope.
Not dressing: walls, roofs, paving, stairs, rubble, rock, water. Real triangles, both sides, never boxes.
"""
from __future__ import annotations
import numpy as np

EYE, STEP, FAR, WIDE = 1.6, 2., 14., 7
PITCH = np.radians([-33, -24, -17, -12, -8, -4, 2, 8, 15, 23])
GROUND = 5                                                  # the first five count even where they hit nothing
BAR = dict(yard=(.058, .33), street=(.102, .28))            # dressed at least, blank at most


def _scene(T):
    from embreex import rtcore_scene as S
    from embreex.mesh_construction import TriangleMesh
    s = S.EmbreeScene(); TriangleMesh(s, np.asarray(T, "f4")); return s


def _cast(scene, o, d):
    """First hit of each ray: which triangle (-1: none) and how far."""
    r = scene.run(np.asarray(o, "f4"), np.asarray(d, "f4"), output=True)
    at, t = np.full(len(o), -1), np.full(len(o), np.inf)
    at[r["ray_ids"] if "ray_ids" in r else np.arange(len(o))] = r["primID"]
    t[:] = r["tfar"]
    return at, np.where(at >= 0, t, np.inf)


def inside(p, outline):
    a = np.asarray(outline, float); b = np.roll(a, -1, 0); x, y = p[:, :1], p[:, 1:2]
    with np.errstate(divide="ignore", invalid="ignore"):
        k = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0]-a[:, 0])*(y-a[:, 1])/(b[:, 1]-a[:, 1])+a[:, 0])
    return k.sum(1) % 2 == 1


def stands(built, outline, top, step=STEP, shift=(.5, .5)):
    """Where people stand: a square grid over the outline, dropped to what is built."""
    a = np.asarray(outline, float); lo, hi = a.min(0), a.max(0)
    g = np.stack(np.meshgrid(*[np.arange(lo[i]+shift[i]*step, hi[i], step) for i in (0, 1)]), -1).reshape(-1, 2)
    g = g[inside(g, a)]
    if not len(g): return np.zeros((0, 3))
    o = np.c_[g, np.full(len(g), float(top))]
    _, t = _cast(_scene(built), o, np.tile([0, 0, -1.], (len(g), 1)))
    ok = np.isfinite(t); return np.c_[g, top-t][ok]


def measure(built, dressing, outline, top, step=STEP, shift=(.5, .5)):
    built, dressing = (np.asarray(q, float).reshape(-1, 3, 3) for q in (built, dressing))
    P = stands(built, outline, top, step, shift)
    if not len(P): raise ValueError("nobody can stand in this space: is the outline in the same frame as the triangles?")
    B = np.radians(np.arange(0, 360, 10)); b, p = np.meshgrid(B, PITCH, indexing="ij")
    D = np.stack([np.cos(b)*np.cos(p), np.sin(b)*np.cos(p), np.sin(p)], -1).reshape(-1, 3)
    at, t = _cast(_scene(np.concatenate([built, dressing])), np.repeat(P+(0, 0, EYE), len(D), 0), np.tile(D, (len(P), 1)))
    shape = (len(P), len(B), len(PITCH))
    near = (t <= FAR).reshape(shape); dress = near & (at >= len(built)).reshape(shape)
    counts = near | (np.arange(len(PITCH)) < GROUND); w = np.cos(PITCH)
    turn = lambda q: sum(np.roll(q, -k, 1) for k in range(WIDE))
    share = turn((dress*w).sum(2))/np.maximum(turn((counts*w).sum(2)), 1e-9)
    return dict(dressed=round(float(np.median(share)), 4), blank=round(float((share < .01).mean()), 4), stands=P, share=share)


def passes(r, kind="yard"):
    lo, hi = BAR[kind]; return r["dressed"] >= lo and r["blank"] <= hi
