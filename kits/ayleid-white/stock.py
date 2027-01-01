"""The materials of the Ayleid kit, and the few small helpers its parts share. Metres everywhere.

White stone: AyWhite (dressed courses), AyPave (floor slabs), AyTrim (carved bands), AyWelk (welkynd crystal, glows), AyMetal (bronze gone green, silver).
Orma: AyOrma (wet bare limestone), AyDark (cut dark limestone), AyWorn (the same where hands and feet have polished it). What time brought: AySilt, AyCover (turf, rubble, hanging green), AyBook (pressed books), AyLeaf (creepers).
The frontier: AyBrick, AyPlaster, AyTile, AyWood, AyPane, AyFibre, AyCloth.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"core"))
from lite import craft, mesh  # noqa: E402
from sheets import fibre, metal, wood, leaf  # noqa: E402

WHITE, PAVE, TRIM, WELK, METAL, DARK, SILT, COVER, BOOK, LEAF = ("AyWhite", "AyPave", "AyTrim", "AyWelk", "AyMetal", "AyDark", "AySilt", "AyCover", "AyBook", "AyLeaf")
ORT = "AyOrma"
SLATE = "AySlate"
WORN, FOX = "AyWorn", "AyFox"
BRICK, PLASTER, TILE, WOOD, PANE, FIBRE, CLOTH = ("AyBrick", "AyPlaster", "AyTile", "AyWood", "AyPane", "AyFibre", "AyCloth")
FOLIAGE = leaf.Leaf(low=(38, 58, 30), high=(96, 122, 60), bloom=(206, 214, 226),
                     flowers=.35, plants=(*leaf.PLANTS[:5], "mat", "trails", "posy"))
FLOOD = "AyFlood"
RAIN = "AyRain"
BARK = "AyBark"
CODEX = "AyCodex"
TUFA = "AyTufa"
TRACK = "AyTrack"
CHASED = "AyChased"
QUARTZ = "AyQuartz"
SHED, LOCKS, WASH = "AyShed", "AyLocks", "AyWash"
EMBER = "AyEmber"
OWN = (SLATE, EMBER, TRACK, CODEX, TUFA, CHASED, RAIN, SHED, LOCKS, WASH, QUARTZ, BARK, FLOOD, ORT, WHITE, PAVE, TRIM, WELK, METAL, DARK, SILT, COVER, BOOK, LEAF, WORN, FOX, BRICK, PLASTER, TILE, WOOD, PANE, FIBRE, CLOTH)
mesh.TILE.update({SLATE: 3.2, EMBER: 1., TRACK: 4., CODEX: 1.21, TUFA: 1., CHASED: .81, RAIN: 4., SHED: 1., LOCKS: 2., WASH: 2., QUARTZ: 1., BARK: 2.4, FLOOD: 4., ORT: 3.2, WHITE: 4., PAVE: 4., TRIM: 4., WELK: 1., METAL: 1., DARK: 3.2, WORN: 3.2, FOX: 1., SILT: 4., COVER: 4., BOOK: 2., LEAF: 1., BRICK: 4., PLASTER: 4., TILE: 4., WOOD: 2., PANE: 1., FIBRE: 2., CLOTH: 4.})
_f = "Ayleid\\"
LOOKS = {SLATE: dict(gloss=18,spec=.11), EMBER: dict(gloss=10,spec=.05,glow=1.6,solid="stone"), TRACK: dict(gloss=44, spec=.41,solid="dirt"), CODEX: dict(gloss=60,spec=.54,solid="cloth"), TUFA: dict(gloss=72, spec=.74), CHASED: dict(gloss=174, spec=1., env=("Ore_Steel_e", .66), solid="metal"), RAIN: dict(gloss=238, spec=1.), QUARTZ: dict(gloss=225, spec=1., env=("Ore_Steel_e", 1.53)), BARK: dict(gloss=75, spec=.67, solid="wood"), FLOOD: dict(gloss=140, spec=.93), ORT: dict(gloss=46, spec=.61), WHITE: dict(gloss=45, spec=.45), PAVE: dict(gloss=102, spec=.76), TRIM: dict(gloss=50, spec=.5), WELK: dict(gloss=200, spec=1., glow=1.6), METAL: dict(gloss=160, spec=1., solid="metal", env=("Bronze_e", 1.)),
         DARK: dict(gloss=70, spec=.5), WORN: dict(gloss=110, spec=.8), FOX: dict(gloss=60, spec=.5, glow=.8, solid="wood"), SILT: dict(gloss=60, spec=.35, solid="dirt"), COVER: dict(gloss=12, spec=.1, cutout=True, two=True, solid="dirt"), BOOK: dict(gloss=18, spec=.15, solid="cloth"),
         LEAF: dict(gloss=15, spec=.1, cutout=True, two=True, solid="cloth"), BRICK: dict(gloss=30, spec=.3), PLASTER: dict(gloss=20, spec=.2), TILE: dict(gloss=35, spec=.35), WOOD: dict(gloss=30, spec=.3, solid="wood"),
         PANE: dict(gloss=150, spec=.9, glow=1., solid="wood"), FIBRE: dict(gloss=16, spec=.2, cutout=True, solid="wood"), CLOTH: dict(gloss=14, spec=.12, two=True, solid="cloth")}
for _key in (SHED, LOCKS, WASH):
    LOOKS[_key] = dict(gloss=10, spec=.1, cutout=True, two=True, solid="dirt")
for _k, _v in LOOKS.items():
    _v["sheet"] = _f+_k
W = craft.Stock(WOOD, wood.rows(), 2., hewn=.6)
F = fibre.stock(FIBRE, coat=False)
BRONZE, SILVER = craft.Stock(METAL, metal.rows(0), 1., "bronze", metal.EDGED), craft.Stock(METAL, metal.rows(1), 1., "silver", metal.EDGED)
# the bands of the carved sheet: v from its foot, and metres high as painted. All run 4 m along and repeat.
BANDS = dict(wells=(.752, .998, 1.), flutes=(.502, .748, 1.), script=(.377, .498, .5), knots=(.252, .373, .5), mould=(.127, .248, .5), plain=(.002, .123, .5))


def rand(name):
    return random.Random(str(name))


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def sweep(m, mat, path, ring, up=None, uv0=0., row=None, col=1., caps=(False, False), smooth=False, scale=None, across=None):
    """Carry a closed outline (x across, y up; counter-clockwise seen from the path's end) along a path. up: one direction or one a point.
    row: a band of the carved sheet (v0, v1) that the outline is fitted to; else metres. scale: one a point. Flat faces unless smooth."""
    P, R = np.asarray(path, float), np.asarray(ring, float)
    n, k = len(P), mesh.TILE[mat]
    d = np.diff(P, axis=0)
    T = unit(np.r_[d[:1], unit(d[:-1])+unit(d[1:]), d[-1:]] if n > 2 else np.r_[d, d])
    U = np.broadcast_to(np.array((0, 0, 1.)) if up is None else np.asarray(up, float), (n, 3))
    X = unit(np.cross(T, U))
    Y = np.cross(X, T)
    s = np.ones(n) if scale is None else np.asarray(scale, float)
    Q = P[:, None]+(X[:, None]*R[None, :, :1]+Y[:, None]*R[None, :, 1:])*s[:, None, None]
    L = uv0+np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
    c = np.broadcast_to(np.asarray(col, float) if np.ndim(col) else np.full(n, float(col)), (n,)) if np.ndim(col) < 2 else np.asarray(col)
    e = np.r_[0, np.cumsum(np.linalg.norm(np.roll(R, -1, 0)-R, axis=1))]
    v = e/k if row is None else row[0]+(row[1]-row[0])*e/e[-1]
    if smooth:
        G = np.concatenate([Q, Q[:, :1]], 1)
        uv = np.stack(np.broadcast_arrays((L/k)[:, None], v[None]), -1)
        m.grid(mat, G, uv, np.repeat(c[:, None], len(R)+1, 1) if c.ndim == 1 else c[:, None]*np.ones((1, len(R)+1, 1)), True, back=True)
    else:
        for j in range(len(R)):
            q = (j+1) % len(R)
            g = np.stack([Q[:, j], Q[:, q]], 1)
            uv = np.stack(np.broadcast_arrays((L/k)[:, None], np.array([v[j], v[j+1]])[None]), -1)
            m.grid(mat, g, uv, np.repeat(c[:, None], 2, 1) if c.ndim == 1 else c[:, None]*np.ones((1, 2, 1)), True, back=True)
    for i, on in ((0, caps[0]), (-1, caps[1])):
        if on:
            m.poly(mat, Q[i] if i else Q[i][::-1], None, float(np.mean(c[i]))*.9)
    return Q


def jag(m, mat, ring, up, g, deep=.25, col=.86):
    """A broken end: the open ring closed by a rough fan that stands and falls about its middle. ring counter-clockwise seen from outside."""
    Q = np.asarray(ring, float)
    u = unit(up)
    c = Q.mean(0)+u*g.uniform(-.2, .6)*deep
    mid = c+(Q-Q.mean(0))*.55+u*np.array([g.uniform(-.7, 1.)*deep for _ in Q])[:, None]
    n = len(Q)
    for i in range(n):
        j = (i+1) % n
        for t in ((Q[i], Q[j], mid[j]), (Q[i], mid[j], mid[i]), (mid[i], mid[j], c)):
            t = np.array(t)
            if np.cross(t[1]-t[0], t[2]-t[0]) @ u < 0:
                t = t[::-1]
            m.tris(mat, t, mesh.planar(t, mat, u if abs(u[2]) > .8 else None), col*g.uniform(.85, 1.1))


def slab(m, mat, x0, y0, x1, y1, z0, z1, ease=.03, col=1., under=False, row=None):
    """A dressed slab with its upper edges eased: 18 triangles."""
    a, b = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0+ease, y0+ease), (x1-ease, y0+ease), (x1-ease, y1-ease), (x0+ease, y1-ease)]
    k = mesh.TILE[mat]
    for i in range(4):
        j = (i+1) % 4
        L = math.dist(a[i], a[j])
        s = (a[i][0]*.7+a[i][1]*.9)
        uv = None
        if row:
            uv = [(s/k, row[0]), ((s+L)/k, row[0]), ((s+L)/k, row[1]), (s/k, row[1])]
        m.quad(mat, (*a[i], z0), (*a[j], z0), (*a[j], z1-ease), (*a[i], z1-ease), uv, np.array([.72, .72, 1, 1])*col)
        m.quad(mat, (*a[i], z1-ease), (*a[j], z1-ease), (*b[j], z1), (*b[i], z1), None if not row else [(s/k, row[1]-.01), ((s+L)/k, row[1]-.01), ((s+L)/k, row[1]), (s/k, row[1])], 1.06*col)
    m.quad(PAVE if row else mat, *[(*p, z1) for p in b], None, col)
    if under:
        m.quad(mat, *[(*p, z0) for p in a[::-1]], None, .6*col)


def turn(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([p[0]*c-p[1]*s, p[0]*s+p[1]*c, *p[2:]])


def finish(make, *dimensions, colours=None, **settings):
    """Construct at the requested dimensions and multiply linear RGB per sheet.

    Example: finish(works_ay.column, 6., .31, broken=3.4,
                    colours={WHITE:(.82, .95, .90), TRIM:(.72, .84, .80)})
    Native dimensions preserve tile frequency, contacts and the collision skin.
    A new mesh owns its colours even if the source builder caches its work.
    """
    source = make(*dimensions, **settings)
    result = mesh.Mesh().add(source)
    for mat, colour in (colours or {}).items():
        if mat not in OWN:
            raise KeyError(mat)
        rgb = np.asarray(colour, float)
        if rgb.shape != (3,) or not np.isfinite(rgb).all() or np.min(rgb) < 0:
            raise ValueError(f"Expected three nonnegative colour multipliers for {mat}")
        for _, _, c, _ in result.parts.get(mat, ()):
            c[:] = np.clip(c*rgb, 0., 1.)
    return result


def shoulder(width=7.32, opening=3., depth=.60, height=.45, colours=None):
    """Two buried return stones centred on a clear passage, top at z=0."""
    if not (width > opening > 0 and min(depth, height, (width-opening)/2) > .08):
        raise ValueError("The passage needs a positive bearing on each side")
    m = mesh.Mesh()
    for side in (-1, 1):
        a,b = sorted([side*opening/2, side*width/2])
        slab(m, WHITE, a, -depth, b, 0, -height, 0, .018)
        m.solid(((a+b)/2, -depth/2, -height/2), (b-a, depth, height))
    return finish(lambda: m, colours=colours)
