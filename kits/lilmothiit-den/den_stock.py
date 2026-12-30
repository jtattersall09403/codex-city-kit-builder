"""The den kit's materials: its sheets, how the game lights each, and the skins its walls can wear. Metres everywhere.

Sheets (den_paint.py paints them): LmEarth dug earth with the marks of claws, LmFloor trodden earth, LmLime painted plaster, LmMural paintings to lay on it, LmShell a bank of shell in
layers, LmMould glowing mould on clay, LmScree loose shell, LmShine mould that is all light, for what is modelled in it, LmStone grey dome stone, LmFlag its floors, LmCarve its carved bands, LmRock river stone with lichen, LmSand a grey beach, LmCover turf, roots and weeds, LmLeaf big dry leaves for a roof, LmPaper charms, kites and masks,
LmWood dark bog timber, LmGrey silvered timber of the lake, LmFibre reed, mat and rope with the orange dye, LmReed the same undyed, for the lake people, LmCloth orange cloth and skins, LmGoods the fox-folk's pots, LmBone old bone,
LmIron, LmPane lamp glass.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = HERE.parents[1]/"kits"/"core"
for p in (str(HERE), str(CORE)):
    if p not in sys.path:
        sys.path.insert(0, p)
from lite import craft, mesh  # noqa: E402
from sheets import fibre, metal, wood  # noqa: E402

import den_form as form  # noqa: E402

EARTH, FLOOR, LIME, MURAL, SHELL, MOULD, STONE, FLAG, COVER, LEAF, PAPER, WOOD, GREY, FIBRE, CLOTH, GOODS, BONE, IRON, PANE = (
    "LmEarth", "LmFloor", "LmLime", "LmMural", "LmShell", "LmMould", "LmStone", "LmFlag", "cover", "LmLeaf", "LmPaper", "LmWood", "LmGrey", "LmFibre", "LmCloth", "LmGoods", "LmBone", "LmIron", "LmPane")
REED, CARVE, ROCK, SAND, SHINE, SCREE, HUNG = "LmReed", "LmCarve", "LmRock", "LmSand", "LmShine", "LmScree", "LmHung"
SHEETS = (HUNG, REED, CARVE, ROCK, SAND, SHINE, SCREE, EARTH, FLOOR, LIME, MURAL, SHELL, MOULD, STONE, FLAG, COVER, LEAF, PAPER, WOOD, GREY, FIBRE, CLOTH, GOODS, BONE, IRON, PANE)
TILE = {HUNG: 1., CARVE: 2., ROCK: 2., SAND: 4., SHINE: .5, SCREE: 2., EARTH: 4., FLOOR: 4., LIME: 4., SHELL: 3., MOULD: 3., STONE: 4., FLAG: 4., WOOD: 2., GREY: 2., FIBRE: 2., REED: 2., CLOTH: 1., GOODS: 1., BONE: 2., IRON: 1., PANE: 1., LEAF: 1., PAPER: 1., MURAL: 1., COVER: 3.2}
mesh.TILE.update(TILE)
_f = "LilmothiitDen\\"
LOOKS = {HUNG: dict(gloss=30, spec=.25, cutout=True, two=True, solid="cloth"), EARTH: dict(gloss=20, spec=.18, solid="dirt"), FLOOR: dict(gloss=20, spec=.15, solid="dirt"), LIME: dict(gloss=25, spec=.2), MURAL: dict(gloss=20, spec=.12, cutout=True), SHELL: dict(gloss=60, spec=.5),
         SCREE: dict(gloss=60, spec=.5), SHINE: dict(gloss=40, spec=.3, glow=1., two=True, solid="dirt"),
         MOULD: dict(gloss=60, spec=.4, glow=1., solid="dirt"), CARVE: dict(gloss=35, spec=.35), ROCK: dict(gloss=30, spec=.25), SAND: dict(gloss=25, spec=.2, solid="dirt"), STONE: dict(gloss=35, spec=.35), FLAG: dict(gloss=45, spec=.4), COVER: dict(gloss=12, spec=.08, cutout=True, two=True, solid="dirt"),
         LEAF: dict(gloss=30, spec=.25, cutout=True, two=True, solid="wood"), PAPER: dict(gloss=15, spec=.1, cutout=True, two=True, solid="cloth"), WOOD: dict(gloss=30, spec=.3, solid="wood"), GREY: dict(gloss=25, spec=.25, solid="wood"),
         FIBRE: dict(gloss=20, spec=.15, cutout=True, solid="wood"), REED: dict(gloss=20, spec=.15, cutout=True, solid="wood"), CLOTH: dict(gloss=20, spec=.15, cutout=True, two=True, solid="cloth"), GOODS: dict(gloss=60, spec=.4), BONE: dict(gloss=50, spec=.4), IRON: dict(metal.LOOK, solid="metal"),
         PANE: dict(gloss=120, spec=.8, glow=1., solid="wood")}
for k_, v_ in LOOKS.items():
    v_["sheet"] = _f+("LmCover" if k_ == COVER else k_)
CUT = (HUNG, COVER, LEAF, PAPER, FIBRE, REED, CLOTH, MURAL)

W, G = craft.Stock(WOOD, wood.rows(), 2.), craft.Stock(GREY, wood.rows(), 2.)
S, R = fibre.stock(FIBRE), fibre.stock(REED)
FE = craft.Stock(IRON, metal.rows(0), 1., "iron", metal.EDGED)

L = form.Look
form.SKINS.update(
    earth=L(EARTH, FLOOR, tint=(1., 1., 1.)),
    lime=L(LIME, FLOOR, tint=(.97, .88, 1.), rough=.03, soot=.30, foot=.72, back=EARTH),
    shell=L(SHELL, FLOOR, 3., 4., rough=.045, bands=True, soot=.15, foot=.62, ftint=(.92, .90, .88)),
    mould=L(MOULD, FLOOR, 3.4, rough=.07, soot=.1, foot=.7, ftint=(.5, .55, .5), back=EARTH),
    stone=L(STONE, FLAG, rough=.012, bands=True, soot=.35, foot=.6),
    bone=L(EARTH, FLOOR, rough=.05, tint=(.78, .80, .74), ftint=(.7, .72, .66)))
