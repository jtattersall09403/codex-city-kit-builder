"""The materials of the woven-reed and floating kits' show, and its three peoples. Metres everywhere."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/"kits"/"core"), str(ROOT/"kits"/"woven-reed"), str(ROOT/"kits"/"floating")]
from lite import craft, mesh, wares  # noqa: E402
from sheets import cliff, cloth, fibre, field, glass, goods, hide, hung, metal, moss, painted, plaster, root, soft, strewn, wood  # noqa: E402,F401
import folk  # noqa: E402

FIBRE, WOOD, SKIN, LIT, EARTH, TURF, METAL, PANE, CLOTH, GOODS, ROOTS, SOFT, STRAW, PAINTED, HUNG, WICKER, MUD = "WrFibre", "WrWood", "WrSkin", "WrLit", "WrEarth", "WrTurf", "WrMetal", "WrPane", "WrCloth", "WrGoods", "WrRoots", "WrSoft", "WrStraw", "WrPainted", "WrHung", "WrWicker", "WrMud"
mesh.TILE.update({FIBRE: 2., WOOD: 2., SKIN: 2., LIT: 1., EARTH: 3., TURF: 4., METAL: 1., PANE: 1., CLOTH: 1., GOODS: 2., ROOTS: 1., SOFT: 2., STRAW: 1., PAINTED: 3., HUNG: 1., WICKER: 1.2, MUD: 2.4})
WARES = goods.Goods(wares=(goods.Ware((150, 96, 62), (112, 58, 40), (222, 198, 150), (140, 92, 62), "comb", .15), goods.Ware((92, 86, 72), (64, 74, 66), (196, 176, 128), (120, 88, 62), "coil", .35)),
                    sack=(158, 138, 96), mark=(), heaps=("shell", "rice", "roots"), seed=4)
DYED = cloth.Cloth(cells=dict(red=((132, 44, 34), (206, 164, 92), "fringe:stripe"), teal=((44, 98, 98), (212, 184, 120), "straight:band"), ochre=((192, 134, 52), (92, 44, 36), "fringe:step"), bark=((112, 88, 62), (160, 136, 98), "fringe:plain")), fade=.35, dirt=.4, seed=4)


def _five(q): return q if len(q) > 4 else (*q, None)


def _lit(q): return (*q[:4], None, q[4])          # glass gives its light where the others give their cut-out


PAINT = {
    FIBRE: lambda: fibre.sheet(fibre.Fibre(straw=(252, 212, 128), cane=(214, 174, 106), rope=(142, 114, 74), dark=(58, 44, 28), dye=(150, 108, 58), age=.10, weave="twill", strand=.019, seed=4)),
    WOOD: lambda: _five(wood.timber(wood.Wood(base=(112, 86, 60), grey=.42, tool="adze", rings=95, checks=.8, joints=False, seed=4))),
    SKIN: lambda: _five(hide.hide(hide.Hide(seed=2), 2048)),
    LIT: lambda: hide.panels(hide.Hide(base=(196, 142, 84), smoke=.75, seed=3, sewn=5., tall=2.5, lamp=(240, 140, 40), power=.33)),
    EARTH: lambda: _five(plaster.plaster(plaster.Plaster(base=(150, 112, 78), under=(118, 86, 58), beneath="mud", beneathcolour=(112, 84, 58), joint=(84, 62, 42), grain="clay_plaster", trowel=.2, relief=.003, flaked=.04, fallen=.0, cracks=.6, runs=0, damp=0, drift=.10, seed=4), 1024)),
    TURF: lambda: cliff.cover(4),
    METAL: lambda: _five(metal.pair(metal.BRONZE, metal.IRON)),
    PANE: lambda: _lit(glass.window(glass.Window(pattern="slat", panes=(7, 3), tints=(((214, 158, 84), 1.),), lead=(74, 56, 36), clear=.3, tilt=.1, even=.7, dirt=.35, seed=4))),
    CLOTH: lambda: cloth.cloth(DYED),
    GOODS: lambda: _five(goods.goods(WARES)),
    SOFT: lambda: soft.soft(soft.Soft(wool=(158, 138, 104), a=((128, 48, 34), (44, 88, 92), (70, 48, 36)), b=((38, 82, 92), (176, 122, 52), (118, 46, 34)), skin=((120, 92, 66), (56, 40, 30), (200, 178, 144)), seed=6)),
    STRAW: lambda: strewn.strewn(strewn.Strewn(seed=3)),
    PAINTED: lambda: painted.painted(painted.Painted(seed=4)),
    HUNG: lambda: hung.hung(hung.Hung(seed=4)),
    WICKER: lambda: _five(root.wicker(seed=144)),
    MUD: lambda: _five(root.mud(seed=54)),
    ROOTS: lambda: moss.moss(12, (44, 34, 24), (124, 98, 66), (92, 104, 58)),
}
CUT = (FIBRE, TURF, CLOTH, ROOTS, SOFT, STRAW, PAINTED, HUNG)
SIZE = {LIT: 2048, SKIN: 2048, PAINTED: 2048, HUNG: 2048}
LOOKS = {FIBRE: dict(gloss=16, spec=.2, cutout=True, solid="wood"), WOOD: dict(gloss=26, spec=.25, solid="wood"), SKIN: dict(gloss=34, spec=.3, solid="cloth"), LIT: dict(gloss=30, spec=.3, glow=.45, solid="cloth"),
         EARTH: dict(gloss=20, spec=.2, solid="dirt"), TURF: dict(gloss=12, spec=.12, cutout=True, solid="dirt"), METAL: dict(**{k: v for k, v in metal.LOOK.items() if k != "sheet"}, solid="metal"), PANE: dict(gloss=60, spec=.4, glow=1., solid="wood"),
         CLOTH: dict(gloss=10, spec=.1, cutout=True, two=True, solid="cloth"), GOODS: dict(gloss=40, spec=.35, solid="stone"), ROOTS: dict(gloss=12, spec=.12, cutout=True, solid="wood"), MUD: dict(gloss=60, spec=.45, solid="dirt"), WICKER: dict(gloss=16, spec=.2, solid="wood"), HUNG: dict(gloss=30, spec=.22, cutout=True, two=True, solid="cloth"), PAINTED: dict(gloss=18, spec=.14, cutout=True, solid="wood"), STRAW: dict(gloss=10, spec=.08, cutout=True, solid="wood"), SOFT: dict(gloss=9, spec=.08, cutout=True, two=True, solid="cloth")}

BASE = dict(fibre=fibre.stock(FIBRE), wood=craft.Stock(WOOD, wood.rows(), 2.), skin=hide.stock(SKIN), lit=LIT, earth=EARTH, turf=TURF, metal=craft.Stock(METAL, metal.rows(0), metal.METRES, "iron", whole=metal.EDGED), pane=PANE,
            glass=craft.Stock(PANE, dict(pane=(0, 1)), 1., "glass"), cloth=wares.dyes(DYED, CLOTH), goods=wares.shelf(WARES, GOODS), roots=ROOTS, soft=SOFT, straw=STRAW, painted=PAINTED, hung=HUNG, wicker=WICKER, mud=MUD)
THREE = folk.three_waters(**BASE)
AGA = folk.agaceph(**BASE)
TUM = folk.tumnatu(**BASE)
INN = folk.lantern_keepers(**BASE)
