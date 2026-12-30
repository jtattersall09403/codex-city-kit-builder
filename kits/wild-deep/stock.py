"""Wild Deep's materials: every sheet the kit lays, its look in the game and its rows. Metres everywhere.

Rock: WilJungle (brown rock under moss, for a jungle below ground), WilLime (cream limestone), WilSea (black wet rock), WilBurn (peat baked black, striped), WilSilt (banded clay and silt).
What water laid: WilFlow. Floors: WilShingle (stones and silt), WilLoam (leaf mould and moss), WilAsh (cracked clay plates). Fire and glass: WilVein (crust with fire in its cracks), WilGlass (black glass with bark printed in it).
What glows: WilGrow. WilCrystal takes any colour from its corners. The peoples: WilChar (charred timber), WilDrift (sea-bleached timber), WilFibre, WilIron, WilShell, WilHide, WilFeather. WilBark (roots), WilMould (rock furred with light), WilPane (a lamp behind old glass; the sky in a hole), WilFall (falling water, still: it stands behind the game's own). WilCover (turf, rubble, fringe, bark), WilLeaf, WilMoss."""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT/"kits"/"core", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from lite import cliff, craft, mesh  # noqa: E402
from sheets import fibre, metal, wood  # noqa: E402

JUNGLE, LIME, SEA, BURN, SILT, FLOW, SHINGLE, LOAM, ASH, VEIN, GLASS, GROW, CRYSTAL, CHAR, DRIFT, FIBRE, IRON_, SHELL, HIDE, FEATHER, COVER, LEAF, MOSS, BARK, MOULD, PANE, FALL = OWN = tuple("Wil"+k for k in (
    "Jungle", "Lime", "Sea", "Burn", "Silt", "Flow", "Shingle", "Loam", "Ash", "Vein", "Glass", "Grow", "Crystal", "Char", "Drift", "Fibre", "Iron", "Shell", "Hide", "Feather", "Cover", "Leaf", "Moss", "Bark", "Mould", "Pane", "Fall"))
TWO_K = (JUNGLE, LIME, SEA, BURN, SILT)
mesh.TILE.update({JUNGLE: 4.5, LIME: 4.5, SEA: 4.5, BURN: 4., SILT: 4., FLOW: 4., SHINGLE: 3., LOAM: 3., ASH: 3., VEIN: 3., GLASS: 2., GROW: 1., CRYSTAL: 1.5, CHAR: wood.METRES, DRIFT: wood.METRES, FIBRE: 2., IRON_: metal.METRES, SHELL: 2., HIDE: 2., FEATHER: 1., COVER: 4., LEAF: 1., MOSS: 1., BARK: 1.6, MOULD: 2., PANE: 1., FALL: 2.})
_ = "Wild\\"
LOOKS = {**{k: dict(sheet=_+k, gloss=40, spec=.40) for k in (JUNGLE, LIME, BURN, LOAM)}, SEA: dict(sheet=_+SEA, gloss=70, spec=.7), SILT: dict(sheet=_+SILT, gloss=45, spec=.45, solid="dirt"), FLOW: dict(sheet=_+FLOW, gloss=90, spec=.75), SHINGLE: dict(sheet=_+SHINGLE, gloss=60, spec=.55, solid="dirt"),
         ASH: dict(sheet=_+ASH, gloss=25, spec=.2, solid="dirt"), VEIN: dict(sheet=_+VEIN, gloss=40, spec=.3, glow=2.2), GLASS: dict(sheet=_+GLASS, gloss=180, spec=1., glow=.45), GROW: dict(sheet=_+GROW, gloss=60, spec=.4, glow=1.5, two=True, solid="wood"),
         CRYSTAL: dict(sheet=_+CRYSTAL, gloss=200, spec=1.), PANE: dict(sheet=_+PANE, gloss=80, spec=.4, glow=1.2), FALL: dict(sheet=_+FALL, gloss=60, spec=.5, cutout=True, two=True, solid="cloth"), CHAR: dict(sheet=_+CHAR, gloss=45, spec=.4, solid="wood"), DRIFT: dict(sheet=_+DRIFT, gloss=20, spec=.2, solid="wood"), FIBRE: dict(sheet=_+FIBRE, gloss=16, spec=.2, solid="wood", cutout=True), IRON_: dict(sheet=_+IRON_, solid="metal", **metal.LOOK),
         SHELL: dict(sheet=_+SHELL, gloss=110, spec=.8), HIDE: dict(sheet=_+HIDE, gloss=18, spec=.2, two=True, solid="cloth"), FEATHER: dict(sheet=_+FEATHER, gloss=20, spec=.2, cutout=True, two=True, solid="cloth"), COVER: dict(sheet=_+COVER, gloss=20, spec=.2, cutout=True, solid="dirt"),
         BARK: dict(sheet=_+BARK, gloss=20, spec=.2, solid="wood"), MOULD: dict(sheet=_+MOULD, gloss=20, spec=.2, glow=1.4),
         LEAF: dict(sheet=_+LEAF, gloss=25, spec=.25, cutout=True, two=True, solid="cloth"), MOSS: dict(sheet=_+MOSS, gloss=10, spec=.1, cutout=True, two=True, solid="cloth")}
CUT = (FIBRE, FEATHER, COVER, LEAF, MOSS, FALL)
CHARRED = craft.Stock(CHAR, wood.rows(), wood.METRES)
BLEACHED = craft.Stock(DRIFT, wood.rows(), wood.METRES)
REED = fibre.stock(FIBRE)
RUST = craft.Stock(IRON_, metal.rows(0), metal.METRES, "iron", whole=metal.EDGED)
BRONZE = craft.Stock(IRON_, metal.rows(1), metal.METRES, "iron", whole=metal.EDGED)


def shine(M, q, kind="lamp"):
    """A plane that gives light and has nothing behind it: "lamp", a pane with a lamp or the sunset in it; "sky", the open sky at the head of a hole. q: its corners, seen from the front, in order."""
    v = dict(lamp=(.55, .97), sky=(.03, .45))[kind]
    n = len(q)
    q = np.asarray(q, float)
    a = np.linspace(0, math.tau, n, endpoint=False)+math.pi/4+math.pi
    M.poly(PANE, [tuple(p) for p in q], [(.5+.42*math.cos(b), (v[0]+v[1])/2+(v[1]-v[0])*.48*math.sin(b)) for b in a], 1.)


def rand(name):
    return random.Random(name)


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def ease(a, lo=0., hi=1.):
    t = np.clip((np.asarray(a, float)-lo)/(hi-lo), 0, 1)
    return t*t*(3-2*t)


def cells(sheet="leaf"):
    from sheets import leaf
    import paint
    return leaf.cells(paint.LEAVES)


def skins():
    """The same looks for the previews (lite/show.py)."""
    return {k: (1, (.4, .35, .25), v.get("gloss", 30), v.get("spec", .3), *([v["env"]] if v.get("env") else [])) for k, v in LOOKS.items()}
