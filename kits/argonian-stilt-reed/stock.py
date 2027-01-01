"""What everything of this kit is made of: the sheets, their rows, how the game lights them, and each people's colours.

    from stock import *        # WOOD, BURNT, REED, WATTLE, CHAR, BEAST, IRON, COPPER, GOODS, DYES, GLASS stocks; PLASTER, WHITE, BRICK, TILE, CLAY names

A people is a `People`: which timber, reed, wall and tints its shells wear. Give it to any shell of `house.py` and to `gear.py`. The same
functions then make a Riverback's fish house and a Lilmoth merchant's: only the set over them differs.
"""
import math
import random
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [p for p in (str(HERE), str(ROOT/"kits"/"core")) if p not in sys.path]
from lite import beasts, cover, craft, mesh, parts, wares, works  # noqa: E402
from sheets import beast, chart, cloth, embers, fibre, glass, goods, hung, masonry, metal, mire, net, plaster, roof, root, soil, strand, weave as yarn, wood  # noqa: E402

Mesh = mesh.Mesh
Z = np.array([0, 0, 1.])
FOLDER = r"Argonia\StiltReed"


def white():
    """The harbour's pale stone in blocks, with one band of it in a single piece along the top of the sheet: for columns, copings, sills and steps."""
    look = masonry.Stone(base=(196, 184, 158), pale=(222, 212, 188), joint=(104, 94, 74), grain="rock_08", high=(.34, .56), long=(.55, 1.25), split=.2, chips=.8, tool="none", moss=.28, runs=.6, vary=.6, deep=.015, stain=.55, seed=14)
    c, h, s, m = masonry.stone(look)
    c2, h2, s2, _ = masonry.stone(replace(look, high=(.5, .5), long=(4., 4.), split=0., vary=.2, chips=.3, moss=.2))
    n = c.shape[0]//8
    for a, b in ((c, c2), (h, h2), (s, s2)):
        a[:n] = b[n:2*n]
        a[3:n-3] = b[n+3:2*n-3]
    return c, h, s, m


def reed():
    """Rope, cane, mats and reed as every kit has them, with the thatch and its loose ends laid stem by stem."""
    look = fibre.Fibre(straw=(172, 142, 88), cane=(142, 114, 72), rope=(134, 112, 80), dye=(120, 58, 46), weave="lozenge", age=.32, wet=.18, strand=.026, seed=6)
    c, h, s, m, a = fibre.sheet(look, 2048)
    c, h, s, a = strand.shag(c, h, s, a, (158, 130, 82), seed=6, hem=strand.FINE)
    return c, h, s, m, a


HOURS = tuple(glass.HOURS)          # the strips of SrDay from its top: what a room sees out of its windows


# --------------------------------------------------------------------------------- the sheets, as paint.py paints them
CLOTHS = cloth.Cloth(cells=dict(rose=((158, 84, 74), (206, 178, 132), "fringe:step"), indigo=((62, 78, 92), (176, 160, 120), "dagged:band"),
                                sail=((158, 142, 110), (110, 92, 66), "straight:plain"), blood=((96, 34, 28), (44, 34, 30), "tongue:plain")), fade=.45, dirt=.55, folds=.6, seed=11)
WARES = goods.Goods(wares=(goods.Ware((150, 82, 54), (92, 58, 44), (206, 184, 140), (128, 84, 58), "step", .35), goods.Ware((74, 84, 70), (110, 112, 84), (186, 168, 124), (112, 90, 66), "comb", .5)),
                    sack=(150, 128, 90), mark=(84, 50, 38), heaps=("roots", "shell", "salt"), age=.25, seed=8)
BRICKS = masonry.Stone(base=(118, 76, 60), pale=(148, 104, 82), joint=(134, 124, 104), others=(((92, 62, 54), .3), ((132, 100, 82), .22), ((126, 82, 58), .15)), grain="rock_01", high=(.075, .085), long=(.21, .25), chips=.6, tool="none", moss=.25, runs=.5, vary=.8,
                       deep=.012, corner=.008, gap=.010, crooked=.004, belly=.003, stain=.7, seed=15)
PAINT = {
    "SrBark": (lambda: root.sinew(1024,metres=2.4,seed=98,bark=((40,30,22),(126,94,62),(188,154,107)),moss=.41,wet=.3,cleft=1.,n1=17),2.4),
    "SrWood": (lambda: wood.timber(wood.Wood(base=(112, 90, 66), grey=.55, wear=.6, checks=.85, moss=.16, tool="hewn", rings=110, joints=False, seed=5), 2048), 2.),
    "SrDark": (lambda: wood.timber(wood.Wood(base=(54, 42, 34), grey=.12, smoke=.55, wear=.35, checks=1., tool="hewn", rings=120, joints=False, seed=9), 2048), 2.),
    "SrReed": (reed, 2.),
    "SrWattle": (lambda: strand.wattle(strand.Strand(bark=(94, 76, 55), seam=.44, straw=(146, 124, 90), stalk=(2.6, 6.4), stalks=1750, lock=1.7, tuft=(430, (.30, .485), (1.8, 3.8), (.28, .31)), packed=(5, (1.7, 3.4), .10), seed=6)), 2.),
    "SrChar": (strand.char, 2.),
    "SrBeast": (lambda: beast.beast(beast.Beast(seed=3)), 4.),
    "SrRose": (lambda: plaster.plaster(plaster.Plaster(base=(196, 142, 122), under=(170, 134, 108), washes=(((206, 158, 134), .5),), beneath="brick", beneathcolour=(142, 86, 64), joint=(150, 136, 112), grain="white_plaster_rough_01", trowel=.8,
                                                       flaked=.12, fallen=.03, cracks=.6, runs=.7, damp=.9, moss=.55, mosscolour=(74, 92, 50), seed=12)), 4.),
    "SrLime": (lambda: plaster.plaster(plaster.Plaster(base=(225,218,199), under=(187,161,132), washes=(((205,207,194),.6),), beneath="brick", beneathcolour=(146,91,70), joint=(145,130,112), grain="white_plaster_rough_01", trowel=.86, flaked=.075, fallen=.018, cracks=.55, runs=.76, damp=.62, moss=.34, seed=86)), 4.),
    "SrClay": (lambda: plaster.plaster(plaster.Plaster(base=(150, 108, 76), under=(122, 88, 62), beneath="mud", beneathcolour=(112, 80, 56), grain="clay_plaster", trowel=.9, flaked=.05, fallen=.01, cracks=.9, damp=.5, moss=.15, seed=13)), 4.),
    "SrWhite": (white, 4.),
    "SrBrick": (lambda: masonry.stone(BRICKS), 4.),
    "SrTile": (lambda: roof.roof(roof.Roof(base=(156, 82, 56), others=(((126, 66, 50), .35), ((176, 116, 84), .18)), moss=.5, broken=.25, askew=.6, grime=.7, seed=16)), None),
    "SrMetal": (lambda: metal.pair(metal.Metal(rust=.45, seed=17), metal.Metal(base=(74, 50, 34), bright=(168, 120, 84), skin=(48, 38, 30), green=.75, dents=.4, seed=18)), None),
    "SrGoods": (lambda: goods.goods(WARES), 1.),
    "SrCloth": (lambda: cloth.cloth(CLOTHS), 4.),
    "SrGlass": (lambda: glass.window(glass.Window(pattern="slat", panes=(1, 17), tints=(((206, 160, 92), .6), ((186, 132, 74), .4)), lead=(118, 90, 56), clear=.15, even=.75, dirt=.7, seed=19)), 1.),
    "SrDay": (lambda: glass.sky(dict(glass.HOURS, day=((178, 186, 164), (206, 212, 204), (50, 70, 34)))), 2.),
    "SrYarn": (lambda: yarn.weave(yarn.Weave(stain=.45, seed=4)), 2.),
    "SrEmber": (embers.embers, 1.),
    "SrAshes": (lambda: embers.embers(heat=.70, ash=.35), 1.),
    "SrHung": (lambda: hung.hung(hung.Hung(leaf=(88, 98, 58), brown=(132, 92, 62), fine=True, seed=21)), 1.),
    "SrMud": (lambda: soil.trodden((92, 74, 56), (54, 42, 32), (124, 104, 80), seed=41), 4.),
    "SrChart": (chart.chart, 1.),
    "SrNet": (net.fine, 1.),
    "SrTrod": (lambda: mire.mire(wet=(32, 23, 16), damp=(47, 35, 25), dry=(64, 49, 36), ragged=.0), mire.METRES),
}
SIZE = {"SrHung": 2048, "SrMud": 2048, "SrWood": 2048, "SrDark": 2048, "SrYarn": 2048, "SrReed": 2048, "SrWattle": 2048, "SrChar": 2048, "SrBeast": 2048, "SrRose": 2048, "SrWhite": 2048, "SrBrick": 2048}            # the rest are 1024
LOOKS = {"SrWood": dict(gloss=26, spec=.25, solid="wood"), "SrDark": dict(gloss=30, spec=.3, solid="wood"), "SrReed": dict(gloss=16, spec=.18, solid="wood", two=True, cutout=True),
         "SrWattle": dict(gloss=16, spec=.18, solid="wood", two=True, cutout=True), "SrChar": dict(gloss=34, spec=.32, solid="wood"),
         "SrBeast": dict(gloss=46, spec=.45, solid="wood"), "SrRose": dict(gloss=22, spec=.18), "SrClay": dict(gloss=30, spec=.25, solid="dirt"), "SrLime": dict(gloss=22, spec=.18), "SrWhite": dict(gloss=30, spec=.3), "SrBrick": dict(gloss=24, spec=.22),
         "SrTile": dict(gloss=28, spec=.25), "SrMetal": dict(metal.LOOK), "SrGoods": dict(gloss=40, spec=.35), "SrCloth": dict(gloss=14, spec=.1, solid="cloth", cutout=True, two=True), "SrGlass": dict(gloss=60, spec=.5, glow=.85), "SrDay": dict(gloss=10, spec=.0, glow=.85),
         "SrYarn": dict(gloss=10, spec=.06, solid="cloth", cutout=True, two=True), "SrEmber": dict(gloss=10, spec=.05, glow=.9), "SrAshes": dict(gloss=10, spec=.05, glow=.5), "SrHung": dict(gloss=30, spec=.25, cutout=True), "SrMud": dict(gloss=26, spec=.16, solid="dirt"), "SrNet": dict(gloss=12, spec=.12, solid="cloth", cutout=True, two=True), "SrTrod": dict(gloss=60, spec=.45, solid="dirt", cutout=True), "SrChart": dict(gloss=18, spec=.12, solid="cloth", cutout=True)}
LOOKS["SrBark"] = dict(gloss=21,spec=.20,solid="wood")
BARK = craft.Stock("SrBark",{"bark":(0.,1.)},2.4)
CUT = ("SrTrod", "SrReed", "SrWattle", "SrCloth", "SrYarn", "SrHung", "SrChart", "SrNet", "SrSeine", "SrTide", "SrFlake")

ROUND = ("board0", "board1", "board2", "board3")          # what a round pole wears: a beam's rows show the axe's flat cuts, which make facets of it
WOOD = craft.Stock("SrWood", wood.rows(), wood.METRES, hewn=.8, pole=ROUND)
DARK = craft.Stock("SrDark", wood.rows(), wood.METRES, hewn=.9, pole=ROUND)                    # charred or tarred: the tint says which
REED = fibre.stock("SrReed", coat=True)
WATTLE = craft.Stock("SrWattle", strand.rows(), strand.METRES, "fibre")          # withy: a wall. under: thatch from below. tuft: loose ends
CHAR = craft.Stock("SrChar", wood.rows(), wood.METRES, hewn=1., pole=ROUND)                    # burnt through: put it on what stood in the fire, at a tint near 1
CHECKED = craft.Stock("SrCoal", wood.rows(), wood.METRES, hewn=1.)                    # burnt deep and stood so for years: split along the grain, cracked across into checks, for a few timbers seen from near
SEAR = craft.Stock("SrSear", wood.rows(), wood.METRES, hewn=1.)                    # smoked and scorched, brown where it was not: most of what a fire left standing
BEAST = beast.stock("SrBeast")
YARN = yarn.stock("SrYarn")                                               # sacks, bedding, blankets, curtains: dyed by vertex colour (lite/drape.py)
ASHES = embers.stock("SrAshes")                                          # a fire that has sunk
MIRE = mire.stock("SrTrod")                                               # mud brought in on feet: cover.mire
COAL = embers.stock("SrEmber")                                            # lite/hearth.py
IRON = craft.Stock("SrMetal", metal.rows(0), metal.METRES, "iron", whole=metal.EDGED)
COPPER = craft.Stock("SrMetal", metal.rows(1), metal.METRES, "iron", whole=metal.EDGED)
GLASS = craft.Stock("SrGlass", dict(pane=(0, 1)), 1., "glass")
GOODS = wares.shelf(WARES, "SrGoods")
DYES = wares.dyes(CLOTHS, "SrCloth")
PLASTER, CLAY, WHITE, BRICK, TILE, SKIN = "SrRose", "SrClay", "SrWhite", "SrBrick", "SrTile", "SrBeast"
mesh.TILE.update({"SrWood": 2., "SrDark": 2., "SrReed": 2., "SrWattle": 2., "SrChar": 2., "SrBeast": 4., "SrLime": 4., "SrRose": 4., "SrClay": 4., "SrWhite": 4., "SrBrick": 4., "SrTile": 4., "SrCloth": 4., "SrGoods": 1., "SrHung": 1., "SrMud": 4., "SrChart": 1., "SrNet": 1., "SrTrod": 2., "SrYarn": 2., "SrEmber": 1., "SrAshes": 1.})


@dataclass(frozen=True)
class People:
    id: str
    dark: bool = False                    # charred or tarred timber in place of grey
    tint: tuple = (1., 1., 1.)            # over its reed
    wall: str = "reed"                    # reed, mat, wattle, plank, plaster, scraped, scale, croc, eel, shell, brick, clay
    wash: tuple = (1., 1., 1.)            # over its wall
    trim: str = "tied"                    # what ends its ridges and posts: tied, spike, shell, copper, rope
    lamp: str = "gourd"
    cloth: str = "sail"

    @property
    def wood(self):
        return DARK if self.dark else WOOD


RIVER = People("naka-desh", wall="wattle", tint=(.86, .84, .80), trim="copper", lamp="gourd")
SPIKE = People("hutan-tzel", dark=True, wall="scale", tint=(.62, .60, .58), trim="spike", lamp="bowl", cloth="blood")
COAST = People("murkmire-coast", wall="reed", tint=(1., .96, .86), trim="shell", lamp="cage", cloth="rose")
NAGA = People("naga", dark=True, wall="scraped", tint=(.70, .66, .62), trim="spike", lamp="bowl", cloth="blood")
SOUL = People("soulrest-coast", dark=True, wall="plank", tint=(.90, .86, .80), trim="rope", lamp="cage", cloth="sail")
ARCHON = People("archon-harbour", wall="mat", tint=(1., .98, .92), trim="tied", lamp="cage", cloth="indigo")
OUTLAW = People("outlaws", wall="plank", tint=(.80, .78, .74), trim="tied", lamp="cage", cloth="sail")
BURNER = People("mine-burners", dark=True, wall="reed", tint=(.74, .68, .60), trim="rope", lamp="bowl", cloth="blood")
of = replace


def chance(name):
    return random.Random(str(name))


def V(*p):
    return np.array(p, float)


def unit(v):
    v = np.asarray(v, float)
    return v/(np.linalg.norm(v)+1e-12)


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def tint(c, k=1.):
    return np.clip(np.asarray(c, float)*k, 0, 1.6)
