"""What every file of the root-canopy lane starts from: the three kits' paths, sheets, looks and stocks, and the few laying tools they share.

    import rootkit as rk
    rk.paint()                       every sheet that is not there yet, into work/root-canopy/maps
    rk.WOOD, rk.FIBRE, rk.GOODS      stocks for the shared library's calls
    rk.LIVE, rk.DEAD, rk.STONE       the three states of a root: a tint of one sheet, never a second model

Eight sides: decks, floors, rooms and stairs are cut in eighths of a circle. RADII are half the width across flats, STOREY one floor.
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT/"kits/spore-tree", ROOT/"kits/canopy", HERE, ROOT/"kits/core"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import grown  # noqa: E402
from grown import SKIN, STRAND, frames, sheet, spline, tube, unit  # noqa: E402,F401
from lite import craft, grown as gripping, mesh, strand, wares  # noqa: E402
from sheets import soil, cloth, embers, fibre, field, goods, leaf, metal, moss, pelt, root, stone, weave, wood  # noqa: E402

MAPS = ROOT/"work/root-canopy/maps"
MUD, AMBER, HEART, HIDE = "RooMud", "RooSap", "RooHeart", "RooHide"
BARK = "RooBark"          # an old trunk and its limbs, cleft deep; STRAND is living root
LEAF, MOSS, CLOTH, WICK = "RooLeaf", "RooMoss", "RooCloth", "RooWick"
FLESH, CAP, GLOW, GILL = "SpoFlesh", "SpoCap", "SpoGlow", "SpoGill"
EARTH = "SpoEarth"          # the white hall's floor: pale, beaten, cracked as it dried
VEIN = "SpoVein"          # a gill seen near: pale veins that fork down dark flesh
RADII, STOREY, EIGHTH = (2.4, 3.6, 4.8), 3.2, math.pi/4
LIVE, DEAD, STONE = np.array([1., .96, .90]), np.array([.88, .98, 1.16]), np.array([.72, .88, 1.02])

mesh.TILE.update({BARK: 2.4, MUD: 2.4, AMBER: 1.2, HEART: 2.4, HIDE: 1., FLESH: 2., CAP: 3., GLOW: 1., GILL: 1., LEAF: 1., MOSS: 1., WICK: 1.2, "RooStone": 1.6, "RooIron": metal.METRES, "RooCushion": .7, "RooWet": 1.6, "RooOsier": 1.6, "SpoVein": 1., "SpoThread": 1., "SpoEarth": 4., "RooEarth": 3.})
WOOD = craft.Stock("RooWood", wood.rows(), wood.METRES, hewn=1.)
FIBRE = fibre.stock("RooFibre", coat=True)
OSIER = craft.Stock("RooOsier", {"osier": (0., 1.)}, 1.6, "wood")          # a wicker wall a step away: cover.osiers
ROOT_ = craft.Stock(STRAND, gripping.ROWS, 2.4)          # the lane's bark for lite/grown.py: roots that grip, fork and thin
EMBER = embers.stock("RooEmber")
FUR = pelt.stock("RooFur")          # skins with their hair on: drape.fur
WEAVE = weave.stock("RooWeave")          # bedding, sacking, curtains, throws: lite/drape.py
IRON = craft.Stock("RooIron", metal.rows(0), metal.METRES, "iron", whole=metal.EDGED)          # the blades of tools and nothing else
CLOTHS = cloth.Cloth(cells=dict(hide=((116, 88, 58), (70, 50, 34), "hide"), leafgreen=((74, 86, 48), (168, 132, 72), "fringe:step"), amber=((168, 112, 48), (70, 52, 36), "straight:band"), straw=((158, 142, 92), (74, 92, 66), "fringe:stripe")), fade=.45, dirt=.45, seed=7)
PADS = "RooCushion"          # moss that stands off what it grows on: hang.cushions
WARE = goods.Goods(wares=(goods.Ware((104, 84, 58), (70, 74, 48), (186, 140, 66), (116, 88, 60), "coil", .35), goods.Ware((78, 70, 56), (96, 82, 58), (150, 156, 108), (104, 84, 62), "comb", .15)), sack=(136, 116, 80), mark=(), heaps=("roots", "greens", "shell"), age=.2, seed=6)
DYES = wares.dyes(CLOTHS, CLOTH)
GOODS = wares.shelf(WARE, "RooGoods")
LEAVES = leaf.Leaf(low=(28, 40, 22), high=(80, 96, 44), stem=(60, 48, 34), tip=(112, 90, 50), broad=.8, full=1.25, dry=.12, plants=("bush", "fern", "ivy", "curtain", "beard", "trails", "mat", "bloom"), bloom=(168, 40, 34), seed=11)
CELL = leaf.cells(LEAVES)

LOOKS = {STRAND: dict(gloss=38, spec=.42, solid="wood"), "SpoEarth": dict(gloss=60, spec=.5, solid="dirt"), "RooEarth": dict(gloss=46, spec=.40, solid="dirt"), "SpoThread": dict(gloss=16, spec=.12, solid="dirt"), "SpoVein": dict(gloss=44, spec=.34, solid="wood"), "RooOsier": dict(gloss=18, spec=.18, cutout=True, two=True, solid="wood"), "RooWet": dict(gloss=70, spec=.85, solid="wood"), "RooCushion": dict(gloss=8, spec=.06, solid="dirt"), BARK: dict(gloss=18, spec=.18, solid="wood"), SKIN: dict(gloss=34, spec=.36, solid="wood"), HEART: dict(gloss=30, spec=.28, solid="wood"),
         MUD: dict(gloss=46, spec=.38, solid="dirt"), MOSS: dict(gloss=12, spec=.12, cutout=True, solid="dirt"), LEAF: dict(gloss=16, spec=.15, cutout=True, two=True, solid="dirt"),
         AMBER: dict(gloss=200, spec=1., glow=.02, solid="wood"), HIDE: dict(gloss=40, spec=.3, glow=.7, two=True, solid="cloth"),
         WICK: dict(gloss=20, spec=.22, solid="wood"),
         "RooWood": dict(gloss=24, spec=.25, solid="wood"), "RooFibre": dict(gloss=14, spec=.14, cutout=True, two=True, solid="wood"), CLOTH: dict(gloss=12, spec=.10, cutout=True, two=True, solid="cloth"),
         "RooEmber": dict(gloss=10, spec=.05, glow=1.6), "RooFur": dict(gloss=14, spec=.10, cutout=True, two=True, solid="cloth"), "RooStone": dict(gloss=26, spec=.2, solid="stone"), "RooWeave": dict(gloss=10, spec=.06, cutout=True, two=True, solid="cloth"),
         "RooIron": dict(metal.LOOK), "RooGoods": dict(gloss=40, spec=.35), FLESH: dict(gloss=40, spec=.34, solid="wood"), CAP: dict(gloss=50, spec=.40, solid="wood"), GLOW: dict(gloss=60, spec=.4, glow=.30, solid="wood"), GILL: dict(gloss=24, spec=.16, solid="wood")}
SIZES = {STRAND: 2048, "RooOsier": 2048, "SpoEarth": 2048, "RooEarth": 2048, "RooWet": 2048, BARK: 2048, FLESH: 2048, "RooWeave": 2048, "RooWood": 2048, "RooFibre": 2048, HEART: 2048, LEAF: 2048, "RooIron": 512, GILL: 1024}
CUT = [k for k, v in LOOKS.items() if v.get("cutout")]


def thatched(look, n=2048):
    """The fibre sheet with its straw laid stem by stem, for lite/reed.py."""
    from sheets import strand as stems
    c, h, s, m, al = fibre.sheet(look, n)
    c, h, s, al = stems.shag(c, h, s, al, look.straw, hem=stems.FINE)
    return c, h, s, m, al


def painters():
    import fungus_sheets
    from importlib import util          # this folder's sheets.py, which shares its name with the library's package
    spec = util.spec_from_file_location("root_sheets", HERE/"sheets.py")
    own = util.module_from_spec(spec)
    spec.loader.exec_module(own)
    P = {k: own.MADE[k] for k in own.MADE if k in LOOKS}
    P.update(fungus_sheets.MADE)
    P["RooWood"] = lambda: wood.timber(wood.Wood(base=(104, 82, 58), grey=.42, tool="hewn", moss=.22, rings=90, checks=.8, joints=False, seed=13), n=2048)
    P["RooFibre"] = lambda: thatched(fibre.Fibre(straw=(142, 123, 90), cane=(118, 99, 72), rope=(122, 102, 76), dye=(112, 94, 58), age=.35, wet=.2, weave="twill", strand=.022, lay=.07, seed=13))
    P[LEAF] = lambda: leaf.leaf(LEAVES)
    P[MOSS] = lambda: moss.moss(9, (40, 43, 29), (98, 102, 72), (88, 74, 50))
    P[CLOTH] = lambda: cloth.cloth(CLOTHS)
    P["RooIron"] = lambda: metal.pair(metal.of(metal.IRON, rust=.25, rub=.6), metal.of(metal.IRON, rust=.5))
    P["RooEmber"] = embers.embers
    P["RooCushion"] = root.cushion
    P["RooOsier"] = root.osiers
    P["RooEarth"] = lambda: (*soil.dug((84, 64, 44), (40, 30, 21), (116, 92, 64), cracks=1.1, packed=.35, stones=700, threads=420)[:3], 3.)
    P["SpoEarth"] = lambda: soil.dug((98, 92, 80), (50, 46, 41), (134, 128, 114), cracks=2.4, packed=.7, stones=900, threads=160)[:4]
    P["RooWet"] = lambda: root.sinew(2048, 1.6, 23, ((60, 46, 33), (106, 82, 57), (150, 121, 86)), .10, 1., .30, 5)
    P["RooFur"] = pelt.pelt
    P["RooWeave"] = weave.weave
    P["RooStone"] = lambda: stone.rock()
    P["RooGoods"] = lambda: goods.goods(WARE)
    return P


def paint_one(k, out=MAPS):
    C, h, s, m, *more = painters()[k]()
    more = [q for q in more if q is not None]
    field.save(out, k, C, h, s, m, **({"glow" if LOOKS[k].get("glow") else "alpha": more[0]} if more else {}))
    (out/f"{k}.png").write_bytes((out/f"{k}_d.png").read_bytes())
    return k


def paint(want=()):
    from concurrent.futures import ProcessPoolExecutor
    MAPS.mkdir(parents=True, exist_ok=True)
    todo = [k for k in LOOKS if (k in want if want else not (MAPS/f"{k}_d.png").exists())]
    if todo:
        with ProcessPoolExecutor(3) as ex:
            print("painted", *ex.map(paint_one, todo))


# ---- laying tools
def sheet(M, mat, X, UV, N, col=1.):
    """grown.sheet, with a colour for every corner allowed too: (rows, across, 3)."""
    c = np.asarray(col, float)
    grown.sheet(M, mat, np.asarray(X, float), np.asarray(UV, float), np.asarray(N, float), np.clip(c, 0, 1).reshape(-1, 3) if c.ndim == 3 else np.clip(c, 0, 1))


def loft(M, mat, A, B, col=1., uv=None, n=None, look=None):
    """A skin from the line A to the line B, both taken at n even steps. It looks the way `look` points (a vector, or a point it faces as ('to', p))."""
    n = n or max(len(A), len(B))
    A, B = spread(A, n), spread(B, n)
    X = np.stack([A, B])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff((A+B)/2, axis=0), axis=1))]
    w = np.linalg.norm(A-B, axis=1).mean()
    t = mesh.TILE.get(mat, 1.)
    U = np.stack([np.stack([s*0, s], -1), np.stack([s*0+w, s], -1)])/t if uv is None else uv
    e = np.gradient(X[0], axis=0)
    N = unit(np.cross(e, B-A))
    N = np.stack([N, N])
    L = look[1]-X if isinstance(look, tuple) and isinstance(look[0], str) else np.broadcast_to(np.asarray(look, float), X.shape)
    N = np.where((N*L).sum(-1, keepdims=True) < 0, -N, N)
    sheet(M, mat, X, U, N, col)


def spread(P, n):
    """The same line at n even steps, its corners rounded off by no more than a step."""
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    w = np.linspace(0, s[-1], n)
    return np.stack([np.interp(w, s, P[:, i]) for i in range(3)], -1)


arch = strand.arch


def wand(M, P, r, stock=None, row="bark", sides=5, col=1., tip=False):
    """The library's, in this lane's own fibre."""
    strand.wand(M, P, r, stock or FIBRE, row, sides, col)


def ngon(r, n=8, turn=EIGHTH/2, a0=0, a1=None):
    """Corners of a round thing cut in eighths, r across the flats' middle, from side a0 to side a1."""
    k = r/math.cos(math.pi/n)
    a = turn+np.arange(a0, (n if a1 is None else a1+1))*2*math.pi/n
    return np.stack([k*np.cos(a), k*np.sin(a)], -1)


def card(M, c, u, v, cell, col=1., mat=LEAF, bend=.18, out=None, both=False):
    """One leaf card, its foot at c, u across it and v up it, folded down its middle; lit as the plant it stands on is lit."""
    u0, v0, u1, v1 = CELL[cell] if mat == LEAF else (0, 0, 1, 1)
    c, u, v = (np.asarray(q, float) for q in (c, u, v))
    if out is not None and np.cross(u, v) @ np.asarray(out, float) < 0:          # its lit face is the one that is seen
        u = -u
    n = unit(np.cross(u, v))*np.linalg.norm(u)*bend
    X = np.array([[c-u/2, c+n, c+u/2], [c-u/2+v, c+n+v, c+u/2+v]])
    U = np.array([[(q, 1-v1) for q in (u0, (u0+u1)/2, u1)], [(q, 1-v0) for q in (u0, (u0+u1)/2, u1)]])
    k = unit(np.cross(u, v))*(1, 1, .25) if both else out if out is not None else np.cross(u, v)          # both: a frond seen from either side is lit by the way it faces, near level; lit from over it, its back is black
    N = np.broadcast_to(unit(k), X.shape)
    M.grid(mat, X, U, col, smooth=False)
    P, UV, C, _ = M.parts[mat][-1]
    M.parts[mat][-1] = (P, UV, C, np.broadcast_to(N[0, 0], P.shape).copy())


def rng(seed):
    return np.random.default_rng(abs(int(seed)))
