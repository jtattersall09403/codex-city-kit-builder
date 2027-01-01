"""The Kothringi kits' common ground: their sheets by name, one dressed or rough stone, one skin over any curved face, and an arch.

Every wall, vault, dome and tower of both kits is a `skin`: a flat outline in metres (s along, z up) with its openings cut in it, laid over
any curve by a function. Every single stone is a `stones`: eight corners with worn arrises. Nothing else in the kits draws masonry.
"""
import math
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT/"kits/core", ROOT/"kits/kothringi-stone", ROOT/"kits/kothringi-deep"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import mapbox_earcut as earcut  # noqa: E402
from lite import craft, mesh, relief  # noqa: E402
from lite import fieldwall
from lite.mesh import Mesh  # noqa: E402,F401
from sheets import embers, fibre, metal, strand, weave, wood  # noqa: E402

FIELD, STONE, PAVE, ROCK, MOON = "KoField", "KoStone", "KoPave", "KoRock", "KoMoon"      # fieldstone wall; one stone's own face; slabs underfoot; living rock; moonstone
METAL, FIBRE, WOOD, BEAD, CARVE, CLOTH, GOODS, CLAY, REED, LEAF, DAY, LAMP, EMBER, WEAVE, ROOT_ = "KoMetal", "KoFibre", "KoWood", "KoBead", "KoCarve", "KoCloth", "KoGoods", "KoClay", "KoReed", "KoLeaf", "KoDay", "KoLamp", "KoEmber", "KoWeave", "KoRoot"
HUNG = "KoHung"
CAPTAIN, FIGURES, GUARD = "KoCaptain", "KoFigures", "KoGuard"          # what ko_sculpt.py has carved: each a sheet of its own
TILES = {FIELD: 4., STONE: 2.6, PAVE: 4., ROCK: 2.8, MOON: 2.6, METAL: 2., FIBRE: 2., REED: 2., WOOD: 2., BEAD: 1., CARVE: 1., CLOTH: 1., GOODS: 1., CLAY: 4., LEAF: 2., DAY: 1., LAMP: 1., EMBER: 1., WEAVE: 2., ROOT_: 2., CAPTAIN: 1., FIGURES: 1., GUARD: 1., HUNG: 1., "KoUnder": 2., "KoMoss": 1.}
mesh.TILE.update(TILES)
LOOKS = {FIELD: dict(gloss=26, spec=.25), STONE: dict(gloss=28, spec=.28), PAVE: dict(gloss=40, spec=.4), ROCK: dict(gloss=30, spec=.3), MOON: dict(gloss=90, spec=.8, tint=(.95, 1., 1.05)),
         METAL: dict(metal.LOOK, solid="metal"), FIBRE: dict(gloss=16, spec=.18, solid="wood", cutout=True), REED: dict(gloss=20, spec=.22, solid="wood", cutout=True), WOOD: dict(gloss=28, spec=.25, solid="wood"),
         DAY: dict(gloss=5, spec=.0, glow=1.), LAMP: dict(gloss=5, spec=.0, glow=1.), EMBER: dict(gloss=10, spec=.05, glow=.8), WEAVE: dict(gloss=8, spec=.04, solid="cloth", cutout=True, two=True), ROOT_: dict(gloss=16, spec=.14, solid="wood"), "KoUnder": dict(gloss=12, spec=.12, solid="wood", cutout=True), "KoMoss": dict(gloss=8, spec=.05, solid="wood", cutout=True, two=True), HUNG: dict(gloss=30, spec=.2, solid="wood", cutout=True, two=True), GUARD: dict(gloss=28, spec=.25), CAPTAIN: dict(gloss=30, spec=.25), FIGURES: dict(gloss=60, spec=.45, tint=(.97, 1., 1.03)), LEAF: dict(gloss=18, spec=.16, solid="wood", cutout=True, two=True), BEAD: dict(gloss=160, spec=1., glow=.9), CARVE: dict(gloss=28, spec=.28), CLOTH: dict(gloss=6, spec=.02, solid="cloth", cutout=True, two=True), GOODS: dict(gloss=60, spec=.4), CLAY: dict(gloss=16, spec=.15)}
COPPER = craft.Stock(METAL, metal.rows(0), metal.METRES, "bronze", metal.EDGED)
IRON = craft.Stock(METAL, metal.rows(1), metal.METRES, "iron", metal.EDGED)
OLD = fibre.stock(FIBRE, coat=True)          # the Kothringi's thatch: grey, rotted
NEW = fibre.stock(REED, coat=True)           # the Chime-Keepers' reed: straw-yellow, tight
TIMBER = craft.Stock(WOOD, wood.rows(), wood.METRES, hewn=.8)      # split and hewn with a narrow iron, never sawn
UNDER = craft.Stock("KoUnder", strand.rows(), strand.METRES, "fibre")      # thatch as it is seen from the room under it
COAL = embers.stock(EMBER)
WOOL = weave.stock(WEAVE)         # every cloth of the living and the last rags of the dead, dyed by the corner
ROOTS = craft.Stock(ROOT_, {"bark": (0., 1.)}, 2.)
DYE = dict(red=(.66, .20, .15), blue=(.22, .36, .58), yellow=(.86, .62, .24), hide=(.60, .50, .38), green=(.34, .44, .30), pale=(.92, .86, .74))

PALE = np.array([1., .985, .955])


def rng(*k):
    return np.random.default_rng([abs(hash(str(v))) % 65521 if isinstance(v, str) else int(abs(v)*97) % 65521 for v in k] or [1])


def rng_s(name):
    """A seed from a word, the same on every run."""
    return np.random.default_rng(list(str(name).encode()))


def wave(P, size=1., seed=0):
    """Smooth unevenness between about -1 and 1 at points [.., 3], `size` metres from bump to bump. Cheap, and the same everywhere."""
    P = np.asarray(P, float)/size
    g = np.random.default_rng(seed+77)
    out = 0.
    for k in range(5):
        d = g.normal(size=3)
        d /= np.linalg.norm(d)
        out = out+np.sin(P @ d*g.uniform(1.6, 3.6)+g.uniform(0, 6.28)+1.3*np.sin(P @ np.roll(d, 1)*1.7+k))
    return out/2.6


def turn(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def cord(m, at, axis, w, h, n, r, stock=None, col=(.80, .26, .18)):
    """Turns of dyed cord round a pole or a joint: craft.turns in a colour."""
    stock = stock or NEW
    craft.turns(m, at, axis, w, h, n, r, stock)
    P, U, C, N = m.parts[stock.mat][-1]
    m.parts[stock.mat][-1] = (P, U, np.clip(np.asarray(C)*np.asarray(col)*1.15, 0, 1), N)


def tone(g, n, lo=.72, hi=1.):
    """A shade for each of n stones, no two alike, some warmer, some with lichen's grey-green."""
    v = g.uniform(lo, hi, n)[:, None]*np.stack([np.ones(n), g.uniform(.96, 1.01, n), g.uniform(.88, 1.0, n)], 1)
    return np.clip(v, 0, 1)


_FACE = [((0, 3, 2, 1), 2), ((4, 5, 6, 7), 2), ((0, 1, 5, 4), 1), ((2, 3, 7, 6), 1), ((1, 2, 6, 5), 0), ((3, 0, 4, 7), 0)]         # bottom, top, front (-y), back, right, left


def stones(m, C, mat=STONE, col=None, bevel=.03, rough=.012, g=None, skip=(), shine=1.06):
    """Many stones at once, 44 triangles each. C [n, 8, 3]: corners, the foot counter-clockwise from the front left, then the head.
    bevel: how much of each arris is worn off, metres: .02 a dressed step, .05 a fieldstone, .1 a boulder. skip: faces nobody sees (0 foot .. 5 left)."""
    C = np.array(C, float).reshape(-1, 8, 3)
    n = len(C)
    if not n:
        return
    g = g or np.random.default_rng(3)
    e = lambda i: C[:, i]-C[:, 0]
    out = (np.cross(e(1), e(3))*e(4)).sum(1) < 0              # corners given left-handed, as on a wall seen from inside, are turned about
    C[out] = C[out][:, [3, 2, 1, 0, 7, 6, 5, 4]]
    C = C+g.uniform(-rough, rough, C.shape)
    col = tone(g, n) if col is None else np.broadcast_to(np.asarray(col, float) if np.ndim(col) else np.full(3, float(col)), (n, 3))
    mid = C.mean(1)
    E = {i: [j for f, _ in _FACE for a, j in zip(f, f[1:]+f[:1]) if a == i] for i in range(8)}
    P, Nn = {}, {}
    ax = [C[:, [1, 2, 5, 6]].mean(1)-C[:, [0, 3, 4, 7]].mean(1), C[:, [2, 3, 6, 7]].mean(1)-C[:, [0, 1, 4, 5]].mean(1), C[:, 4:].mean(1)-C[:, :4].mean(1)]
    ax = [a/np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9) for a in ax]
    off = g.random((n, 6, 2))*4
    k = mesh.TILE.get(mat, 1.)
    T, U, N, K = [], [], [], []
    lim = lambda L: np.minimum(bevel, .32*L)
    for q, (f, _) in enumerate(_FACE):
        a, b, c, d = (C[:, i] for i in f)
        nn = np.cross(c-a, d-b)
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        Nn[q] = nn
        for z in range(4):
            i, p, r = f[z], f[z-1], f[(z+1) % 4]
            u, v = C[:, p]-C[:, i], C[:, r]-C[:, i]
            lu, lv = np.linalg.norm(u, axis=1, keepdims=True), np.linalg.norm(v, axis=1, keepdims=True)
            P[i, q] = C[:, i]+u/np.maximum(lu, 1e-9)*lim(lu)+v/np.maximum(lv, 1e-9)*lim(lv)
    def uv(X, q):
        a, b = ((0, 1), (0, 1), (0, 2), (0, 2), (1, 2), (1, 2))[q]
        d = X-mid
        return np.stack([(d*ax[a]).sum(1), (d*ax[b]).sum(1)], 1)/k+off[:, q]
    def put(X, qs, shade, uq):
        for t in range(1, len(X)-1):
            i = (0, t, t+1)
            T.append(np.stack([X[j] for j in i], 1))
            N.append(np.stack([Nn[qs[j]] for j in i], 1))
            U.append(np.stack([uv(X[j], uq) for j in i], 1))
            K.append(np.repeat((col*shade)[:, None], 3, 1))
    for q, (f, _) in enumerate(_FACE):
        if q not in skip:
            put([P[i, q] for i in f], [q]*4, 1., q)
    seen = set()
    for q, (f, _) in enumerate(_FACE):
        for i, j in zip(f, f[1:]+f[:1]):
            w = next(r for r, (h, _) in enumerate(_FACE) if r != q and i in h and j in h)
            if (min(q, w), max(q, w)) in seen or (q in skip and w in skip):
                continue
            seen.add((min(q, w), max(q, w)))
            put([P[j, q], P[i, q], P[i, w], P[j, w]], [q, q, w, w], shine, q)
    for i in range(8):
        qs = [q for q, (f, _) in enumerate(_FACE) if i in f]
        if sum(q in skip for q in qs) > 1:
            continue
        a, b, c = qs
        X = [P[i, a], P[i, b], P[i, c]]
        w = np.cross(X[1]-X[0], X[2]-X[0])
        if (w*(C[:, i]-mid)).sum(1).mean() < 0:
            X, a, b, c = [X[0], X[2], X[1]], a, c, b
        put(X, [a, b, c], shine, a)
    m.tris(mat, np.concatenate(T), np.concatenate(U), np.clip(np.concatenate(K), 0, 1), np.concatenate(N))


def cuboid(at, size, yaw=0., lean=(0, 0), top=1.):
    """Eight corners of a stone standing at `at` (the middle of its foot). lean: how far the head is moved."""
    w, d, h = size
    q = np.array([(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0)])
    hi = q*[top, top, 1]+[lean[0], lean[1], h]
    return np.concatenate([q, hi]) @ turn(yaw).T+np.asarray(at, float)


def chips(m, C, K, mat=STONE, g=None):
    """Small stones half in the ground, 10 triangles each: their five open sides, for what is too small for a worn arris. C, K: as for `stones`."""
    C = np.asarray(C, float).reshape(-1, 8, 3)
    if not len(C):
        return
    k, off = mesh.TILE.get(mat, 1.), (g or np.random.default_rng(3)).random((len(C), 1, 2))*3
    mid = C.mean(1, keepdims=True)
    for f, a, b in (((4, 5, 6, 7), 0, 1), ((0, 1, 5, 4), 0, 2), ((2, 3, 7, 6), 0, 2), ((1, 2, 6, 5), 1, 2), ((3, 0, 4, 7), 1, 2)):
        q = C[:, f]
        N = q-mid
        N = N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        u, v = (np.linalg.norm(q[:, i]-q[:, 0], axis=-1)[:, None] for i in (1, 3))          # by the face's own sides: a stone in a wall looks outward with its head
        uv = np.stack([u*[[0, 1, 1, 0]], v*[[0, 0, 1, 1]]], -1)/k+off
        shade = np.asarray(K, float)[:, None]*(1. if a+b == 1 else .72)*np.ones((1, 4, 1))
        for t in ((0, 1, 2), (0, 2, 3)):
            m.tris(mat, q[:, t], uv[:, t], np.clip(shade[:, t], 0, 1), N[:, t])


def heap(m, at, r, h, n, g, size=(.18, .5), mat=STONE, bevel=.05, ground=None, col=None, squash=1.):
    """Fallen stones lying in a low heap, each on its own turn. ground(x, y): what they lie on."""
    A, d = g.uniform(0, math.tau, n), r*np.sqrt(g.random(n))
    S_ = np.sort(size[0]*(size[1]/size[0])**g.random(n))[::-1]   # the big ones fell first: each later one lies on the ground or on what is under it, never on air
    C, lie = [], []
    for a, q, s in zip(A, d, S_):
        x, y = at[0]+q*math.cos(a), at[1]+q*math.sin(a)*squash
        w, e, t_ = s*g.uniform(.9, 1.4), s*g.uniform(.7, 1.), s*g.uniform(.45, .75)
        foot = at[2] if ground is None else ground(x, y)
        under = [z1 for x1, y1, r1, z1 in lie if math.hypot(x-x1, y-y1) < .62*(r1+w/2)]
        z = max(under)-.22*t_ if under else foot-.22*t_
        if z+t_ > foot+max(h, .6*size[1])*1.15:
            continue
        c = cuboid((0, 0, 0), (w, e, t_), g.uniform(0, 6.3))
        t = g.uniform(-.2, .2, 2)
        C.append(c @ np.array([[1, 0, t[0]], [0, 1, t[1]], [-t[0], -t[1], 1]]).T+[x, y, z])
        lie.append((x, y, w/2, z+t_))
    C = np.array(C)
    K = tone(g, len(C)) if col is None else np.broadcast_to(np.asarray(col, float) if np.ndim(col) else np.full(3, float(col)), (len(C), 3))
    big = np.array([np.linalg.norm(c[1]-c[0]) > .30 or size[1] < .2 for c in C])          # what is small lies half hidden among the rest and has no worn arris of its own
    stones(m, C[big], mat, K[big], bevel, .03, g)
    chips(m, C[~big], K[~big], mat, g)


RELIEF, HIGH = True, 2.7
MAPS = ROOT/"cities/show-kothringi/draft/maps"
_TILES = {}


def tile_(near=True, mat=FIELD):
    """One repeat of the fieldstone sheet as a mesh, or of how living rock breaks; made once and kept beside the sheets."""
    k = mat, near if near in ("far", "afar") else "near"
    if k not in _TILES:
        import ko_paint
        _TILES[k] = relief.tile(ko_paint.FIELD if mat == FIELD else ko_paint.CRAG, MAPS/f"{mat}_{k[1]}.npz", k[1] == "near", sheet=mat == FIELD, coarse=2.2 if k[1] == "afar" else 1.)
    return _TILES[k]


def skin(m, mat, region, f, cell=.8, col=1., flip=False, uv0=(0., 0.), tint=None, grain=None, soft=True, xs=None, zs=None, level=0., proud=0., seed=0, near=True, slabs=5.6, wrap=None):
    """A flat outline (shapely, metres s and z, holes allowed) laid over the face f(s, z) -> points. It looks the way ds x dz points; flip turns it about.
    tint(P, s, z) -> shade. grain: multiply the picture's scale. xs, zs: where it is cut, in place of cells of `cell` metres. level: faces flatter than this take the picture from above, so a dome's crown is not drawn to a point.
    near: a wall of fieldstone has its stones in relief (lite/relief.py); "far" has them coarser, for what stands over 5 m up, "afar" coarser still, for outer walls and towers; False leaves it one sheet. slabs: of living rock, metres one repeat of its breaks covers: 5.6 at arm's length, 9 for a cliff or a cavern."""
    region = sh.orient_polygons(region.buffer(0)) if region.geom_type != "MultiPolygon" else region
    x0, z0, x1, z1 = region.bounds
    xs = np.linspace(x0, x1, max(1, math.ceil((x1-x0)/cell))+1) if xs is None else np.asarray(xs, float)
    zs = np.linspace(z0, z1, max(1, math.ceil((z1-z0)/cell))+1) if zs is None else np.asarray(zs, float)
    S = []
    sh.prepare(region)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            q = box(a, c, b, d)
            if region.contains_properly(q) or region.covers(q):
                S.append(np.array([(a, c), (b, c), (b, d), (a, c), (b, d), (a, d)]))
                continue
            for p in sh.get_parts(region.intersection(q)):
                if p.geom_type != "Polygon" or p.area < 1e-5:
                    continue
                p = sh.orient_polygons(p)
                rings = [np.array(p.exterior.coords)[:-1]]+[np.array(r.coords)[:-1] for r in p.interiors]
                V = np.concatenate(rings)
                t = earcut.triangulate_float64(np.ascontiguousarray(V), np.cumsum([len(r) for r in rings]).astype("uint32")).reshape(-1, 3)
                w = V[t]
                e1, e2 = w[:, 1]-w[:, 0], w[:, 2]-w[:, 0]
                w = np.where((e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0] < 0)[:, None, None], w[:, ::-1], w)
                S.append(w.reshape(-1, 2))
    if not S:
        return
    if (mat == FIELD and near is not False or mat == PAVE and near in ("body", "far")) and RELIEF:          # every stone a body of its own (lite/fieldwall.py): smaller and finer where a player stands close, larger and plainer overhead and on outer walls
        def body(s, v, d=0.):
            s, v = np.asarray(s, float), np.asarray(v, float); e = .02; N = np.cross(np.asarray(f(s+e, v))-np.asarray(f(s-e, v)), np.asarray(f(s, v+e))-np.asarray(f(s, v-e))); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)
            return np.asarray(f(s, v))+N*(-1 if flip else 1)*np.asarray(d, float)[..., None]
        k = dict(size=.62 if near == "body" else .85, flat=1., unlike=.34, gap=.040, deep=.062, proud=(-.026, -.014), dome=.06, lean=.010, moss=.26, earth=(.17, .135, .095), sides=10 if near == "body" else 8, pale=1.1, grit=14 if near == "body" else 0) if mat == PAVE else dict(dict(flat=1.05, unlike=.40, moss=.22), **{"split": dict(size=.31, flat=2.1, sides=9, gap=.016, deep=.05, proud=(.0, .030), lean=.025, worn=.25, dome=.3, unlike=.45, tile=1.9), "far": dict(size=.36, sides=8, gap=.020, deep=.045, proud=(.0, .022), lean=.030), "over": dict(size=.44, sides=7, gap=.024, deep=.045, proud=(.0, .020), lean=.025), "afar": dict(size=.92, sides=7, gap=.044, unlike=.45)}.get(near, dict(size=.37, sides=11, gap=.022, tile=2.1)))
        fieldwall.over(m, region, body, STONE, seed=seed, flip=flip, wrap=wrap, tint=(lambda P, s, v: np.asarray(tint(P, s, v), float).reshape(len(P), -1)*np.asarray(col, float)) if tint is not None else None, **k)
        return
    if mat == ROCK and near is not False and RELIEF:
        x0, z0, x1, z1 = region.bounds
        up = near is True and z1 > HIGH+.5 and abs(float(np.asarray(f(np.array((x0+x1)/2), np.array(HIGH))).ravel()[2])-HIGH) < .05      # its second measure is height: what stands over a walker's head is laid coarser
        for near_, part, free in ((True, region & box(x0-1, z0-1, x1+1, HIGH+.05), (HIGH+.05,)), ("far", region & box(x0-1, HIGH-.05, x1+1, z1+1), (HIGH-.05,))) if up else ((near, region, ()),):
            k = mesh.TILE.get(mat, 1.)/(grain or 1.)
            for q in relief.lay(tile_(near_, mat), part, f, *((k, uv0, flip, tint, col, .35, .62) if mat == FIELD else (slabs, uv0, flip, tint, col, .5, .42)), free=free, **(dict(scale=.34*k/4., sink=.002) if mat == FIELD else dict(wears=k, scale=.75*slabs/5.6))):
                m.tris(mat, *q)
        return
    S = np.concatenate(S)
    s, z = S[:, 0], S[:, 1]
    P = np.asarray(f(s, z), float)
    e = .02
    N = np.cross(np.asarray(f(s+e, z))-np.asarray(f(s-e, z)), np.asarray(f(s, z+e))-np.asarray(f(s, z-e)))
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    k = mesh.TILE.get(mat, 1.)/(grain or 1.)
    UV = np.stack([(s*(-1 if flip else 1)+uv0[0])/k, (z+uv0[1])/k], 1)
    C = np.broadcast_to(np.asarray(col, float) if np.ndim(col) else np.full(3, float(col)), P.shape).copy()
    if tint is not None:
        t = np.asarray(tint(P, s, z))
        C = C*(t if t.ndim == 2 else t[:, None])
    P, UV, C, N = (v.reshape(-1, 3, v.shape[-1]) for v in (P, UV, np.clip(C, 0, 1), N))
    if level:
        q = np.abs(N[..., 2]).mean(1) > level
        UV[q] = P[q][..., :2]/k
    if flip:
        P, UV, C, N = P[:, ::-1], UV[:, ::-1], C[:, ::-1], -N[:, ::-1]
    m.tris(mat, P, UV, C, N if soft else None)
    if proud:
        stick(m, region, f, proud, flip, tint, seed, light=near is False)


def stick(m, region, f, per=.8, flip=False, tint=None, seed=0, mat=STONE, size=(.20, .46), out=(.02, .06), light=False):
    """Stones that stand proud of a fieldstone face, `per` a square metre: the painted wall then has an edge against the light, and a shadow of its own."""
    g, k = np.random.default_rng(seed+311), 1/math.sqrt(per)
    q = region.buffer(-.24)
    if q.is_empty:
        return
    x0, z0, x1, z1 = q.bounds
    X, Z = np.meshgrid(np.arange(x0, x1+k, k), np.arange(z0, z1+k, k))
    s, z = (X+g.uniform(-.4, .4, X.shape)*k).ravel(), (Z+g.uniform(-.4, .4, X.shape)*k).ravel()
    on = sh.contains_xy(q, s, z) & (g.random(len(s)) > .22)
    s, z = s[on], z[on]
    if not len(s):
        return
    w = size[0]*(size[1]/size[0])**g.random(len(s))
    h = w*g.uniform(.42, .72, len(s))
    P = lambda a, b: np.asarray(f(a, b), float)
    C = np.zeros((len(s), 8, 3))
    o = g.uniform(*out, len(s))
    for i, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        a, b = s+u*w/2*g.uniform(.82, 1.05, len(s)), z+v*h/2*g.uniform(.8, 1.05, len(s))
        N = np.cross(P(a+.02, b)-P(a-.02, b), P(a, b+.02)-P(a, b-.02))
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)*(-1 if flip else 1)
        C[:, i], C[:, i+4] = P(a, b)-N*.07, P(a-u*w*.05, b-v*h*.06)+N*(o*g.uniform(.75, 1.2, len(s)))[:, None]
    c = tone(g, len(s), .62, .90)
    if tint is not None:
        t = np.asarray(tint(P(s, z), s, z))
        c = c*(t if t.ndim == 2 else t[:, None])
    if light:                                                # ten triangles in place of forty: its sides slope, so it needs no arris
        mid = C[:, 4:].mean(1, keepdims=True)
        C[:, 4:] = mid+(C[:, 4:]-mid)*.74
        chips(m, C, np.clip(c, 0, 1), mat, g)
        return
    stones(m, C, mat, np.clip(c, 0, 1), .045, .010, g, skip=(0,))


def arch(s, z, w, h, seg=10, square=False):
    """A round-headed opening's outline, counter-clockwise from the foot on the left; square: a lintel's."""
    if square:
        return np.array([(s-w/2, z), (s+w/2, z), (s+w/2, z+h), (s-w/2, z+h)])
    k = z+h-w/2
    A = np.linspace(0, math.pi, seg+1)
    return np.concatenate([[(s-w/2, z), (s+w/2, z)], np.stack([s+w/2*np.cos(A), k+w/2*np.sin(A)], 1)])


def reveal(m, mat, o, fa, fb, col=.8, foot=False, inner=.62):
    """The thickness of an opening, from the face fa to the face fb, looking into the opening. foot: the sill's top as well."""
    n = len(o)
    A, B = np.asarray(fa(o[:, 0], o[:, 1])), np.asarray(fb(o[:, 0], o[:, 1]))
    k = mesh.TILE.get(mat, 1.)
    run = 0.
    for i in range(n):
        j = (i+1) % n
        L = np.linalg.norm(A[j]-A[i])
        if i == 0 and not foot:
            continue
        D = np.linalg.norm(B[i]-A[i])
        m.quad(mat, A[i], A[j], B[j], B[i], [(run/k, 0), ((run+L)/k, 0), ((run+L)/k, D/k), (run/k, D/k)], [col, col, inner, inner])
        run += L


def surround(m, f, o, wide=.30, out=.07, back=.10, size=.34, mat=STONE, g=None, foot=True, col=None, key=True, teeth=.18, jamb=None):
    """Single stones round an opening, on the face f(s, z, d) (d metres out): jambs of long and short, an arch of wedges or one lintel. teeth: how much longer every second stone is."""
    g = g or np.random.default_rng(5)
    C = []
    cz = o[1:, 1].min()
    q = o[1:]                                     # up the right side, over, and down the left
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0, append=o[:1]), axis=1))]
    q = np.concatenate([q, o[:1]])
    n = max(5, round(L[-1]/size))
    n += 1-n % 2
    E = np.linspace(0, L[-1], n+1)
    if len(o) > 4:                                # jambs end where the arch springs: no stone is bent over that place
        a0, a1 = float(L[1]), float(L[len(o)-2])
        j, k = max(1, round(a0/(jamb or size))), max(5, round((a1-a0)/size)) | 1
        E = np.concatenate([np.linspace(0, a0, j+1)[:-1], np.linspace(a0, a1, k+1), np.linspace(a1, L[-1], j+1)[1:]])
        n = len(E)-1
    at = lambda t: np.array([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])])
    def way(t):
        d = at(min(t+.02, L[-1]))-at(max(t-.02, 0))
        d /= np.linalg.norm(d)
        return np.array([d[1], -d[0]])
    for i, (a, b) in enumerate(zip(E, E[1:])):
        a, b = a-.003, b+.003
        w = wide*(1+teeth if i % 2 else 1-.78*teeth)*g.uniform(.92, 1.08)*(1.12 if key and i == n//2 else 1.)
        p, r = at(a), at(b)
        na, nb = way(a), way(b)
        d = out*g.uniform(.75, 1.2)
        Q = [p-na*.01, p+na*w, r+nb*w, r-nb*.01]
        if Q[1][1] < cz: Q[1][1] = cz
        if Q[2][1] < cz: Q[2][1] = cz
        lo = [np.asarray(f(x, z, -back)).reshape(3) for x, z in Q]
        hi = [np.asarray(f(x, z, d if out > .03 or k_ in (0, 3) else d-.025)).reshape(3) for k_, (x, z) in enumerate(Q)]          # a frame flush with its wall falls away to it, so that no stone shows a dark side
        C.append(lo+hi)
    stones(m, C, mat, col, .022, .008, g, skip=(0,))
