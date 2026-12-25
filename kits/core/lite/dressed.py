"""How dressed a street or a yard looks to somebody walking it, by the measure taken on Skyrim's own cities.

    from lite import dressed
    row = dressed.measure(tris, is_dressing, outline, 'street', ground=2.4)      # metres; is_dressing: a flag for each triangle
    row['dressed'], row['blank'], row['good']

Stands: a 2 m square grid over the outline, each dropped by a ray on to what is built. Eyes 1.6 m over it. From each, 36 bearings by 10
pitches, every ray stopping at the first drawn triangle within 14 m and weighed by the cosine of its pitch. A look is 7 bearings side by
side, 36 looks a stand. Its share is the weight of the rays that meet dressing over the weight of the rays that count: those that meet
anything, and those of the five lowest pitches whether they do or not. `dressed` is the middle look's share, `blank` the part of the looks
under .01. Measured on Riften, Windhelm, Solitude, Whiterun and Markarth, the middle of them is the bar (BAR), and both halves of it hold.

Dressing is every tree and plant; what is set down and under 4.5 m across; street fittings under 9 m (lamps, braziers, signs, banners,
awnings, shutters, moss, rope). Walls, roofs, paving, kerbs, stairs, bridges, docks, wells, rubble, rock, water and rugs are not. What is
joined into a larger model is marked part by part before it is joined. In Skyrim's streets nine tenths of the dressing in view is plants:
creepers on walls and piers, ferns at the walls' feet and trees move the figure, and pots and small goods hardly do.

`lengths` cuts a street in pieces of about 28 m, each measured by itself."""
import math

import numpy as np

BAR = dict(street=(.102, .28), yard=(.058, .33))        # (dressed, at least; blank, at most)
PITCH = np.radians([-33, -24, -17, -12, -8, -4, 2, 8, 15, 23]); LOW = np.arange(10) < 5
EYE, REACH, GRID, WIDE = 1.6, 14., 2., 7
_a = np.radians(np.arange(36)*10.)
RAYS = np.stack([np.outer(np.cos(_a), np.cos(PITCH)), np.outer(np.sin(_a), np.cos(PITCH)), np.broadcast_to(np.sin(PITCH), (36, 10))], -1)
WEIGHT = np.broadcast_to(np.cos(PITCH), (36, 10))


def scene(tris):
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    s = EmbreeScene(); TriangleMesh(s, np.asarray(tris, 'f4')); return s


def cast(s, o, d):
    """(how far, which triangle, -1 for none) of each ray."""
    q = s.run(np.ascontiguousarray(o, 'f4'), np.ascontiguousarray(d, 'f4'), query='INTERSECT', output=1); hit = q['primID'].astype(int); return np.where(hit >= 0, q['tfar'], np.inf), hit


def stands(outline, tris, is_dressing, ground, up=2.2, step=.6):
    """Where somebody can stand: the grid over the outline, on what is built. ground: metres, or a function of x, y. None on a thing that is set down, or on a wall or a kerb over `step` high."""
    from shapely import Point
    x0, y0, x1, y1 = outline.bounds; g = ground if callable(ground) else lambda x, y: ground
    P = np.array([(x, y, g(x, y)) for x in np.arange(x0+GRID/2, x1, GRID) for y in np.arange(y0+GRID/2, y1, GRID) if outline.contains(Point(x, y))], float).reshape(-1, 3)
    if not len(P): c = outline.representative_point(); P = np.array([[c.x, c.y, g(c.x, c.y)]])
    d, _ = cast(scene(np.asarray(tris)[~np.asarray(is_dressing)]), P+[0, 0, up], np.tile([0, 0, -1.], (len(P), 1))); z = P[:, 2]+up-d; ok = np.isfinite(d) & (np.abs(z-P[:, 2]) < step); P[:, 2] = np.where(ok, z, P[:, 2]); return P[ok]


def outdoors(s, tris, is_dressing, P):
    """Which stands are in the open and not shut inside a solid stair or wall: most of what is seen from in there is the back of a face."""
    o = np.repeat(P+[0, 0, EYE], 360, 0); d = np.tile(RAYS.reshape(-1, 3), (len(P), 1)); far, hit = cast(s, o, d); T = np.asarray(tris, float)[np.maximum(hit, 0)]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    k = ((hit >= 0) & ~np.asarray(is_dressing)[np.maximum(hit, 0)]).reshape(-1, 360); back = ((n*d).sum(1) > 0).reshape(-1, 360); return (back & k).sum(1) <= .4*np.maximum(k.sum(1), 1)


def looks(s, is_dressing, P):
    """(share of each look, stands by 36; nan where no ray counts), and the rays: (distance, triangle), stands by 36 by 10."""
    is_dressing = np.asarray(is_dressing, bool); o = np.repeat(P+[0, 0, EYE], 360, 0); d, hit = cast(s, o, np.tile(RAYS.reshape(-1, 3), (len(P), 1))); d, hit = d.reshape(-1, 36, 10), hit.reshape(-1, 36, 10)
    met = d <= REACH; w = WEIGHT*(met | LOW); g = WEIGHT*(met & is_dressing[np.maximum(hit, 0)]); near = (np.arange(36)[:, None]+np.arange(WIDE)-WIDE//2) % 36
    a, b = g.sum(2)[:, near].sum(2), w.sum(2)[:, near].sum(2)
    with np.errstate(invalid='ignore'): return np.where(b > 0, a/b, np.nan), d, hit


def measure(tris, is_dressing, outline, kind, ground=0.):
    """One street length or yard: dict(dressed, blank, stands, good, share, at). kind: 'street' or 'yard'."""
    tris = np.asarray(tris); x0, y0, x1, y1 = outline.buffer(40).bounds; near = ((tris[..., :2].max(1) > (x0, y0)) & (tris[..., :2].min(1) < (x1, y1))).all(1); T, D = tris[near], np.asarray(is_dressing)[near]
    P = stands(outline, T, D, ground); s = scene(T); P = P[outdoors(s, T, D, P)] if len(P) else P
    if not len(P): return dict(dressed=0., blank=1., stands=0, good=False, share=np.zeros((0, 36)), at=P)
    q, *_ = looks(s, D, P); v = q[np.isfinite(q)]; a, b = float(np.median(v)), float((v < .01).mean()); lo, hi = BAR[kind]
    return dict(dressed=a, blank=b, stands=len(P), good=a >= lo and b <= hi, share=q, at=P)


def lengths(outline, most=28.):
    """A street's outline in pieces of about `most` metres along its longer side."""
    from shapely import box
    x0, y0, x1, y1 = outline.bounds; w, h = x1-x0, y1-y0; n = max(1, round(max(w, h)/most)); E = np.linspace(0, 1, n+1)
    cut = [box(x0+w*a, y0-1, x0+w*b, y1+1) if w >= h else box(x0-1, y0+h*a, x1+1, y0+h*b) for a, b in zip(E, E[1:])]; out = [outline.intersection(q) for q in cut]; return [q for q in out if q.area > 2]
