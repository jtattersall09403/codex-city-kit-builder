"""The materials of the woven-reed and floating kits' show, and its three peoples. Metres everywhere."""
import math
from dataclasses import replace
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/"kits"/"core"), str(ROOT/"kits"/"woven-reed"), str(ROOT/"kits"/"floating")]
from lite import craft, mesh, netting, wares  # noqa: E402
from sheets import cliff, cloth, fibre, field, glass, goods, hide, hung, metal, moss, net, painted, tide, pelt, beast, plaster, root, soft, soil, strand, strewn, vellum, weave, wild, embers, wood  # noqa: E402,F401
import folk  # noqa: E402

FIBRE, WOOD, SKIN, LIT, EARTH, TURF, METAL, PANE, CLOTH, GOODS, ROOTS, SOFT, STRAW, PAINTED, HUNG, WICKER, MUD = "WrFibre", "WrWood", "WrSkin", "WrLit", "WrEarth", "WrTurf", "WrMetal", "WrPane", "WrCloth", "WrGoods", "WrRoots", "WrSoft", "WrStraw", "WrPainted", "WrHung", "WrWicker", "WrMud"
VELLUM, BOARDS, LIT2, NET, TIDE = "WrVellum", "WrBoards", "WrLitB", "WrNet", "WrTide"
WEAVE, PELT, EMBER, RIVER, BONE, BEAST, FACES = "WrWeave", "WrPelt", "WrEmber", "WrRiver", "WrBone", "WrBeast", "WrFaces"
CARVED = {BEAST: "beast", FACES: "faces"}          # sheets that were baked with their models: kits/woven-reed/made
mesh.TILE.update({LIT2: 1., NET: 1., BOARDS: 2., VELLUM: 1., PELT: pelt.METRES, BONE: 2., BEAST: 2., FACES: 2., WEAVE: weave.METRES, EMBER: 1., RIVER: 1., FIBRE: 2., WOOD: 2., SKIN: 2., LIT: 1., EARTH: 3., TURF: 4., METAL: 1., PANE: 1., CLOTH: 1., GOODS: 2., ROOTS: 1., SOFT: 2., STRAW: 1., PAINTED: 3., HUNG: 1., WICKER: 1.6, MUD: 2.4})
WARES = goods.Goods(wares=(goods.Ware((150, 96, 62), (112, 58, 40), (222, 198, 150), (140, 92, 62), "comb", .15), goods.Ware((92, 86, 72), (64, 74, 66), (196, 176, 128), (120, 88, 62), "coil", .35)),
                    sack=(158, 138, 96), mark=(), heaps=("shell", "rice", "roots"), seed=4)
DYED = cloth.Cloth(cells=dict(red=((132, 44, 34), (206, 164, 92), "fringe:stripe"), teal=((44, 98, 98), (212, 184, 120), "straight:band"), ochre=((192, 134, 52), (92, 44, 36), "fringe:step"), bark=((112, 88, 62), (160, 136, 98), "fringe:plain")), fade=.35, dirt=.4, seed=4)


def _straw():                                  # the straw of the thatch laid stem by stem over its row, its loose ends as thin (docs/solved-materials.md)
    L = fibre.Fibre(straw=(232, 202, 144), cane=(190, 160, 114), rope=(134, 112, 80), dark=(50, 40, 28), dye=(168, 130, 84), age=.16, weave="twill", strand=.019, seed=4)
    c, h, s, m, a = fibre.sheet(L, 2048)
    strand.shag(c, h, s, a, L.straw, hem=strand.FINE)
    strand.reeds(c, h, s, L.cane, seed=4, stain=.8)
    strand.plaited(c, h, s, (226, 194, 134), (96, 66, 40), seed=4)
    strand.trodden(c, h, seed=4, wear=.35)
    return c, h, s, m, a


def _five(q): return q if len(q) > 4 else (*q, None)


def _lit(q): return (*q[:4], None, q[4])          # glass gives its light where the others give their cut-out


LAMPLIT = hide.Hide(base=(196, 142, 84), smoke=.95, seed=3, sewn=4., laced=True, stitch=.50, tall=1.15, lamp=(240, 140, 40), power=.20)          # a panel of the lantern is four and a half times as tall as it is wide
PAINT = {
    FIBRE: _straw,
    WOOD: lambda: _five(wood.timber(wood.Wood(base=(112, 86, 60), grey=.42, tool="hewn", rings=95, checks=.8, joints=False, seed=4), 2048)),
    SKIN: lambda: _five(hide.hide(hide.Hide(seed=2), 2048)),
    LIT: lambda: hide.panels(LAMPLIT, ("leviathan", "heron", "tree", None), across=4, drawn=2.1),
    LIT2: lambda: hide.panels(replace(LAMPLIT, seed=8), ("boat", "fish", None, None), across=4, drawn=2.1),
    EARTH: lambda: _five(plaster.plaster(plaster.Plaster(base=(150, 112, 78), under=(118, 86, 58), beneath="mud", beneathcolour=(112, 84, 58), joint=(84, 62, 42), grain="clay_plaster", trowel=.2, relief=.003, flaked=.0, fallen=.0, cracks=1.1, runs=0, damp=0, drift=.10, seed=4), 1024)),
    TURF: lambda: cliff.cover(4),
    METAL: lambda: _five(metal.pair(metal.BRONZE, metal.IRON)),
    PANE: lambda: _lit(glass.window(glass.Window(pattern="slat", panes=(7, 3), tints=(((214, 158, 84), 1.),), lead=(74, 56, 36), clear=.3, tilt=.1, even=.7, dirt=.35, seed=4))),
    CLOTH: lambda: cloth.cloth(DYED),
    GOODS: lambda: _five(goods.goods(WARES)),
    SOFT: lambda: soft.soft(soft.Soft(wool=(158, 138, 104), a=((128, 48, 34), (44, 88, 92), (70, 48, 36)), b=((38, 82, 92), (176, 122, 52), (118, 46, 34)), skin=((120, 92, 66), (56, 40, 30), (200, 178, 144)), seed=6)),
    STRAW: lambda: strewn.strewn(strewn.Strewn(straw=((168, 142, 94), (140, 114, 74), (110, 88, 56), (84, 66, 44), (186, 164, 116)), long=2.6, stem=(2.6, 6.), many=.9, seed=3)),
    PAINTED: lambda: painted.painted(painted.Painted(flaked=.10, wall=(168, 128, 88), seed=4)),
    HUNG: lambda: hung.hung(hung.Hung(seed=4)),
    WICKER: lambda: _five(root.withies(seed=14)),
    MUD: lambda: soil.trodden(base=(92, 74, 55), dark=(56, 44, 33), pale=(116, 96, 70))[:4]+(None,),
    BONE: lambda: (*beast.old_bone((2048, 2048), 1024, base=(206, 190, 152), cracks=34), 2., None),
    WEAVE: lambda: weave.weave(weave.Weave(stain=.5, seed=4)),
    PELT: lambda: pelt.pelt(),
    EMBER: lambda: _lit(embers.embers()),
    VELLUM: lambda: vellum.vellum(vellum.Vellum(seed=4)),
    BOARDS: lambda: _five(wood.painted(gone=.38)),
    TIDE: lambda: tide.tide(),
    NET: lambda: net.fine(twine=(150, 128, 92)),
    RIVER: lambda: _five(wild.river_stone()),
    ROOTS: lambda: moss.moss(12, (44, 34, 24), (124, 98, 66), (92, 104, 58)),
}
CUT = (NET, TIDE, VELLUM, WEAVE, PELT, FIBRE, TURF, CLOTH, ROOTS, SOFT, STRAW, PAINTED, HUNG)
SIZE = {TIDE: 2048, LIT2: 2048, BOARDS: 2048, WICKER: 2048, VELLUM: 2048, PELT: 2048, BONE: 2048, BEAST: 2048, FACES: 2048, MUD: 2048, WEAVE: 2048, FIBRE: 2048, WOOD: 2048, LIT: 2048, SKIN: 2048, PAINTED: 2048, HUNG: 2048}
LOOKS = {TIDE: dict(gloss=45, spec=.35, cutout=True, two=True, solid="dirt"), NET: dict(gloss=12, spec=.12, cutout=True, two=True, solid="cloth"), LIT2: dict(gloss=30, spec=.3, glow=.45, solid="cloth"), BOARDS: dict(gloss=22, spec=.18, solid="wood"), VELLUM: dict(gloss=16, spec=.10, cutout=True, two=True, solid="cloth"), PELT: dict(gloss=14, spec=.08, cutout=True, two=True, solid="cloth"), BONE: dict(gloss=30, spec=.25, solid="stone"), BEAST: dict(gloss=30, spec=.25, solid="stone"), FACES: dict(gloss=34, spec=.28, solid="wood"), WEAVE: dict(gloss=10, spec=.06, cutout=True, two=True, solid="cloth"), EMBER: dict(gloss=16, spec=.12, glow=1., solid="stone"), RIVER: dict(gloss=24, spec=.2, solid="stone"), FIBRE: dict(gloss=16, spec=.2, cutout=True, solid="wood"), WOOD: dict(gloss=26, spec=.25, solid="wood"), SKIN: dict(gloss=34, spec=.3, solid="cloth"), LIT: dict(gloss=30, spec=.3, glow=.45, solid="cloth"),
         EARTH: dict(gloss=20, spec=.2, solid="dirt"), TURF: dict(gloss=12, spec=.12, cutout=True, solid="dirt"), METAL: dict(**{k: v for k, v in metal.LOOK.items() if k != "sheet"}, solid="metal"), PANE: dict(gloss=60, spec=.4, glow=1., solid="wood"),
         CLOTH: dict(gloss=10, spec=.1, cutout=True, two=True, solid="cloth"), GOODS: dict(gloss=40, spec=.35, solid="stone"), ROOTS: dict(gloss=12, spec=.12, cutout=True, solid="wood"), MUD: dict(gloss=60, spec=.45, solid="dirt"), WICKER: dict(gloss=16, spec=.2, solid="wood"), HUNG: dict(gloss=30, spec=.22, cutout=True, two=True, solid="cloth"), PAINTED: dict(gloss=18, spec=.14, cutout=True, solid="wood"), STRAW: dict(gloss=10, spec=.08, cutout=True, solid="wood"), SOFT: dict(gloss=9, spec=.08, cutout=True, two=True, solid="cloth")}

BASE = dict(net=netting.stock(NET), tide=tide.stock(TIDE), fibre=fibre.stock(FIBRE, coat=True), wood=craft.Stock(WOOD, wood.rows(), wood.METRES, hewn=.7), skin=hide.stock(SKIN), lit=LIT, lit2=LIT2, earth=EARTH, turf=TURF, metal=craft.Stock(METAL, metal.rows(0), metal.METRES, "iron", whole=metal.EDGED), pane=PANE,
            glass=craft.Stock(PANE, dict(pane=(0, 1)), 1., "glass"), cloth=wares.dyes(DYED, CLOTH), goods=wares.shelf(WARES, GOODS), roots=ROOTS, soft=SOFT, straw=STRAW, painted=PAINTED, hung=HUNG, wicker=WICKER, mud=MUD, weave=weave.stock(WEAVE), ember=embers.stock(EMBER), river=RIVER, bone=craft.Stock(BONE, dict(bone=(0, 1)), 2., "bone"), beast=BEAST, pelt=pelt.stock(PELT), faces=FACES, vellum=VELLUM, boards=craft.Stock(BOARDS, wood.rows(), wood.METRES, hewn=.7))
THREE = folk.three_waters(**BASE)
AGA = folk.agaceph(**BASE)
TUM = folk.tumnatu(**BASE)
INN = folk.lantern_keepers(**BASE)
