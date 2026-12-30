"""Wild Deep's materials: every sheet the kit lays, its look in the game and its rows. Metres everywhere.

Rock: WilJungle (brown rock under moss, for a jungle below ground), WilLime (cream limestone), WilSea (black wet rock), WilBurn (peat baked black, striped), WilSilt (banded clay and silt).
What water laid: WilFlow. Floors: WilShingle (stones and silt), WilLoam (leaf mould and moss), WilAsh (cracked clay plates). Fire and glass: WilVein (crust with fire in its cracks), WilGlass (black glass with bark printed in it).
What glows: WilGrow. WilCrystal takes any colour from its corners. The peoples: WilChar (charred timber), WilDrift (sea-bleached timber), WilFibre, WilIron, WilShell, WilHide, WilFeather. WilBark (roots), WilMould (rock furred with light), WilPane (a lamp behind old glass; the sky in a hole). WilCrack (one crack with fire in it, laid as a ribbon), WilThin (a thin place in black glass with the sun behind), WilEar (an ear-shell, outside and inside), WilPaint (wreck boards with old paint, WilDrift's rows), WilStraw (litter of straw and sticks), WilNet (upper half a knotted net, lower half blades of kelp), WilChart (mother of pearl with a coast and its shoals inked on it), WilEgg (a storm beast's egg from pole to pole: left half alive, right half dead), WilCrust (lime laid smooth over whatever stood in its way), WilDead, WilKiln, WilRoots, WilDrips, WilSeam (burnt rock with fire in it), WilStep, WilCove, WilFig (baked from sculpts, four to a sheet: kits/core/lite/sculpt.py), WilInk (a pilot's chart, cut out, laid on pearl), WilFired (clay fired pale, its bands laid at the corners). WilCover (turf, rubble, fringe, bark), WilLeaf, WilMoss."""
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

JUNGLE, LIME, SEA, BURN, SILT, FLOW, SHINGLE, LOAM, ASH, VEIN, GLASS, GROW, CRYSTAL, CHAR, DRIFT, FIBRE, IRON_, SHELL, HIDE, FEATHER, COVER, LEAF, MOSS, BARK, MOULD, PANE, CRACK, THIN, EAR, PAINTED_, STRAW, FIRED, NET, CHART, CRUST, EGG, DEAD, KILN, ROOTS, DRIPS, INK, SEAM, STEP, COVE, FIG, VAULT, STOVE, BUNK = OWN = tuple("Wil"+k for k in (
    "Jungle", "Lime", "Sea", "Burn", "Silt", "Flow", "Shingle", "Loam", "Ash", "Vein", "Glass", "Grow", "Crystal", "Char", "Drift", "Fibre", "Iron", "Shell", "Hide", "Feather", "Cover", "Leaf", "Moss", "Bark", "Mould", "Pane", "Crack", "Thin", "Ear", "Paint", "Straw", "Fired", "Net", "Chart", "Crust", "Egg", "Dead", "Kiln", "Roots", "Drips", "Ink", "Seam", "Step", "Cove", "Fig", "Vault", "Stove", "Bunk"))
COLD = "WilCold"                              # WilSeam where the fire in it has gone out: the same sheet, no light
TWO_K = (JUNGLE, LIME, SEA, BURN, SILT, DEAD, KILN, ROOTS, DRIPS, SEAM, STEP, COVE, FIG, VAULT, STOVE, BUNK)
MADE = {DEAD: "dead", KILN: "kiln", ROOTS: "roots", DRIPS: "drips", SEAM: "seam", STEP: "step", COVE: "cove", FIG: "fig", VAULT: "vault", STOVE: "stove", BUNK: "bunk"}      # sheets baked from sculpts (kits/core/lite/sculpt.py)
mesh.TILE.update({JUNGLE: 4.5, LIME: 4.5, SEA: 4.5, BURN: 4., SILT: 4., FLOW: 4., SHINGLE: 3., LOAM: 3., ASH: 5., VEIN: 3., GLASS: 2., GROW: 1., CRYSTAL: 1.5, CHAR: wood.METRES, DRIFT: wood.METRES, FIBRE: 2., IRON_: metal.METRES, SHELL: 2., HIDE: 2., FEATHER: 1., COVER: 4., LEAF: 1., MOSS: 1., BARK: 1.6, MOULD: 2., PANE: 1., CRACK: 2., THIN: 1., EAR: 1., PAINTED_: wood.METRES, STRAW: 1.6, FIRED: 4., NET: 1., CHART: 1., CRUST: 2.4, EGG: 1., DEAD: 1., KILN: 1., ROOTS: 1., DRIPS: 1., INK: 1., SEAM: 1., COLD: 1., STEP: 1., COVE: 1., FIG: 1., VAULT: 1., STOVE: 1., BUNK: 1.})
_ = "Wild\\"
LOOKS = {**{k: dict(sheet=_+k, gloss=40, spec=.40) for k in (JUNGLE, LIME, BURN, LOAM)}, SEA: dict(sheet=_+SEA, gloss=70, spec=.7), SILT: dict(sheet=_+SILT, gloss=45, spec=.45, solid="dirt"), FLOW: dict(sheet=_+FLOW, gloss=90, spec=.75), SHINGLE: dict(sheet=_+SHINGLE, gloss=60, spec=.55, solid="dirt"),
         ASH: dict(sheet=_+ASH, gloss=25, spec=.2, solid="dirt"), VEIN: dict(sheet=_+VEIN, gloss=40, spec=.3, glow=2.2), GLASS: dict(sheet=_+GLASS, gloss=70, spec=.34), GROW: dict(sheet=_+GROW, gloss=60, spec=.4, glow=1.5, two=True, solid="wood"),
         CRYSTAL: dict(sheet=_+CRYSTAL, gloss=200, spec=1.), PANE: dict(sheet=_+PANE, gloss=80, spec=.4, glow=1.2), CHAR: dict(sheet=_+CHAR, gloss=45, spec=.4, solid="wood"), DRIFT: dict(sheet=_+DRIFT, gloss=20, spec=.2, solid="wood"), FIBRE: dict(sheet=_+FIBRE, gloss=16, spec=.2, solid="wood", cutout=True), IRON_: dict(sheet=_+IRON_, solid="metal", **metal.LOOK),
         SHELL: dict(sheet=_+SHELL, gloss=110, spec=.8), HIDE: dict(sheet=_+HIDE, gloss=18, spec=.2, two=True, solid="cloth"), FEATHER: dict(sheet=_+FEATHER, gloss=20, spec=.2, cutout=True, two=True, solid="cloth"), COVER: dict(sheet=_+COVER, gloss=20, spec=.2, cutout=True, solid="dirt"),
         BARK: dict(sheet=_+BARK, gloss=20, spec=.2, solid="wood"), MOULD: dict(sheet=_+MOULD, gloss=20, spec=.2, glow=1.4),
         CRACK: dict(sheet=_+CRACK, gloss=20, spec=.2, cutout=True, glow=2.4), THIN: dict(sheet=_+THIN, gloss=180, spec=1., glow=1.6), EAR: dict(sheet=_+EAR, gloss=120, spec=.9, cutout=True, two=True), PAINTED_: dict(sheet=_+PAINTED_, gloss=25, spec=.25, solid="wood"), STRAW: dict(sheet=_+STRAW, gloss=16, spec=.2, solid="wood"), FIRED: dict(sheet=_+FIRED, gloss=30, spec=.25, solid="dirt"), NET: dict(sheet=_+NET, gloss=16, spec=.2, cutout=True, two=True, solid="cloth"), CHART: dict(sheet=_+CHART, gloss=110, spec=.8), CRUST: dict(sheet=_+CRUST, gloss=70, spec=.5), DEAD: dict(sheet=_+DEAD, gloss=60, spec=.45), KILN: dict(sheet=_+KILN, gloss=35, spec=.3), ROOTS: dict(sheet=_+ROOTS, gloss=60, spec=.35, solid="wood"), DRIPS: dict(sheet=_+DRIPS, gloss=80, spec=.5), SEAM: dict(sheet=_+SEAM, gloss=35, spec=.3, glow=1.1), COLD: dict(sheet=_+SEAM, gloss=35, spec=.3), STEP: dict(sheet=_+STEP, gloss=40, spec=.28), COVE: dict(sheet=_+COVE, gloss=80, spec=.55), FIG: dict(sheet=_+FIG, gloss=22, spec=.22, solid="wood"), VAULT: dict(sheet=_+VAULT, gloss=90, spec=.6), STOVE: dict(sheet=_+STOVE, gloss=45, spec=.5, solid="metal"), BUNK: dict(sheet=_+BUNK, gloss=20, spec=.2, solid="wood"), INK: dict(sheet=_+INK, gloss=30, spec=.2, cutout=True), EGG: dict(sheet=_+EGG, gloss=70, spec=.55, glow=1.5),
         LEAF: dict(sheet=_+LEAF, gloss=25, spec=.25, cutout=True, two=True, solid="cloth"), MOSS: dict(sheet=_+MOSS, gloss=10, spec=.1, cutout=True, two=True, solid="cloth")}
CUT = (FIBRE, FEATHER, COVER, LEAF, MOSS, INK, CRACK, EAR, NET)
CHARRED = craft.Stock(CHAR, wood.rows(), wood.METRES)
BLEACHED = craft.Stock(DRIFT, wood.rows(), wood.METRES)
PAINTED = craft.Stock(PAINTED_, wood.rows(), wood.METRES)
REED = fibre.stock(FIBRE)
RUST = craft.Stock(IRON_, metal.rows(0), metal.METRES, "iron", whole=metal.EDGED)
BRONZE = craft.Stock(IRON_, metal.rows(1), metal.METRES, "iron", whole=metal.EDGED)


def shine(M, q, kind="lamp"):
    """A plane that gives light and has nothing behind it: "lamp", a pane with a lamp behind it; "evening" and "sea", what is seen out of an opening; "sky", the open sky at the head of a hole. q: its corners, seen from the front, in order."""
    v = dict(lamp=(.77, .98), evening=(.505, .745), sea=(.255, .495), sky=(.02, .23))[kind]
    n = len(q)
    q = np.asarray(q, float)
    if kind in ("evening", "sea"):                                   # a view: level, its foot at the opening's foot. A look out is 5 metres of it wide
        x = np.linalg.norm(q[:, :2]-q[0, :2], axis=1)
        z = (q[:, 2]-q[:, 2].min())/max(np.ptp(q[:, 2]), 1e-6)
        M.poly(PANE, [tuple(p) for p in q], [((q[0, 0]*.13+q[0, 1]*.29) % 1+a/5., v[0]+(v[1]-v[0])*b) for a, b in zip(x, z)], 1.)
        return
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
