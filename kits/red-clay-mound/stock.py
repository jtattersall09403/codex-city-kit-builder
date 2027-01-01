"""The red-clay kit's sheets, how each takes light, and what makes each people its own. Metres everywhere.

One clay in five colours, each a sheet: a colour is never made by a strong tint, since the game multiplies a tint in another way than our pictures do.
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'core'))
from lite import climber, craft, mesh, wares, weather  # noqa: E402
from sheets import strand, cloth, fibre, goods, leaf, metal, stains, wood  # noqa: E402

RED, OCHRE, SLIP, MUD, TROD, BAND, COAT = 'RcRed', 'RcOchre', 'RcSlip', 'RcMud', 'RcTrodden', 'RcBand', 'RcCoats'
COIL, MARK, LEAF, CARVED, SILK, ROCK = 'RcCoil', 'RcMarks', 'RcLeaf', 'RcCarved', 'RcSilk', 'RcRock'
GLAZE, BRICK, DUNMER, WHITE = 'RcGlaze', 'RcBrick', 'RcDunmer', 'RcWhite'
WOOD_, REED, GOODS_, CLOTH_, METAL_, GLASS_, DARK = 'RcWood', 'RcReed', 'RcGoods', 'RcCloth', 'RcMetal', 'RcGlass', 'RcDark'
mesh.TILE.update({'RcStraw': 2., 'RcChar': 2., 'RcRug': 1., 'RcFret': 1., 'RcBank': 4., 'RcWet': 4., 'RcEdges': 4., ROCK: 8., COIL: 4., SILK: 1., MARK: 1., LEAF: 1., CARVED: 4., RED: 4., OCHRE: 4., SLIP: 4., MUD: 4., TROD: 4., BAND: 4., COAT: 2., GLAZE: 3., BRICK: 3., DUNMER: 4., WHITE: 4., WOOD_: 2., REED: 2., GOODS_: 1., CLOTH_: 1., METAL_: 1., GLASS_: 1., DARK: 1., 'RcDay': 1., 'RcView': 1., 'RcWater': 1.})
_f = 'RedClay\\'
LOOKS = {'RcEdges': dict(sheet=_f+'RcEdges', gloss=20, spec=.2, cutout=True), ROCK: dict(sheet=_f+ROCK, gloss=25, spec=.2), SILK: dict(sheet=_f+SILK, gloss=30, spec=.2, glow=1.1), COIL: dict(sheet=_f+COIL, gloss=30, spec=.25, solid='dirt'), CARVED: dict(sheet=_f+CARVED, gloss=30, spec=.3), MARK: dict(sheet=_f+MARK, gloss=20, spec=.15, cutout=True), LEAF: dict(sheet=_f+LEAF, gloss=20, spec=.2, cutout=True, two=True), **{k: dict(sheet=_f+k, gloss=22, spec=.18, solid='dirt') for k in (RED, OCHRE, SLIP, TROD, BAND, COAT)}, MUD: dict(sheet=_f+MUD, gloss=55, spec=.5, solid='dirt'), 'RcStraw': dict(sheet=_f+'RcStraw', gloss=14, spec=.15, cutout=True, solid='wood'), 'RcChar': dict(sheet=_f+'RcChar', gloss=40, spec=.4, solid='wood'), 'RcRug': dict(sheet=_f+'RcRug', gloss=8, spec=.08, solid='cloth'), 'RcFret': dict(sheet=_f+'RcFret', gloss=30, spec=.3, cutout=True, two=True, solid='wood'), 'RcBank': dict(sheet=_f+'RcBank', gloss=35, spec=.3, solid='dirt'), 'RcWet': dict(sheet=_f+'RcBank', gloss=170, spec=1.3, solid='dirt'),
         GLAZE: dict(sheet=_f+GLAZE, gloss=160, spec=.9), BRICK: dict(sheet=_f+BRICK, gloss=20, spec=.2), DUNMER: dict(sheet=_f+DUNMER, gloss=30, spec=.3), WHITE: dict(sheet=_f+WHITE, gloss=45, spec=.4),
         WOOD_: dict(sheet=_f+WOOD_, gloss=30, spec=.3, solid='wood'), REED: dict(sheet=_f+REED, gloss=16, spec=.2, cutout=True, solid='wood'), GOODS_: dict(sheet=_f+GOODS_, gloss=60, spec=.5),
         CLOTH_: dict(sheet=_f+CLOTH_, gloss=10, spec=.1, cutout=True, two=True, solid='cloth'), METAL_: dict(sheet=_f+METAL_, **metal.LOOK) if 'sheet' not in getattr(metal, 'LOOK', {}) else {**metal.LOOK, 'sheet': _f+METAL_},
         GLASS_: dict(sheet=_f+GLASS_, gloss=40, spec=.4, glow=1.2), 'RcWater': dict(sheet=_f+'RcWater', gloss=200, spec=.8, cutout=True, two=True), 'RcDay': dict(sheet=_f+'RcDay', gloss=5, spec=0., glow=1.6), 'RcView': dict(sheet=_f+'RcView', gloss=5, spec=0., glow=.9), DARK: dict(sheet=_f+TROD, gloss=10, spec=.05, solid='dirt')}
WOOD = craft.Stock(WOOD_, wood.rows(), wood.METRES)
CHAR = craft.Stock('RcChar', wood.rows(), wood.METRES)
STRAW = craft.Stock('RcStraw', strand.rows(), strand.METRES)
FIBRE = fibre.stock(REED)
METAL = craft.Stock(METAL_, metal.rows(0), 1., 'iron', metal.EDGED if hasattr(metal, 'EDGED') else ())
# the painted bands of slip, eight rows of half a metre: each family has one
ROWS = 'steps', 'water', 'teeth', 'hands', 'eels', 'eggs', 'roots', 'stripes'
BANDS = {k: (1-(i+1)/8+.002, 1-i/8-.002) for i, k in enumerate(ROWS)}

# stains, prints and patches: sixteen cells of one sheet, laid by Clay.mark: (u0, v0, u1, v1), v up
MARKS = stains.cells()
GREEN = leaf.Leaf(low=(44, 58, 28), high=(98, 112, 52), broad=1.4, dry=.18, flowers=.0, size=1.5, form='lobed', plants=('mat', 'trails', 'posy', 'mat2', 'fern', 'bush', 'beard', 'broad'), seed=66); VINE = climber.Look(cells=leaf.cells(GREEN), leaf=LEAF, stem=WOOD_, flower=0., full=.9)

CLOTHS = cloth.Cloth(cells=dict(red=((146, 40, 28), (196, 132, 62), 'fringe:band'), yellow=((196, 146, 52), (132, 48, 30), 'fringe:stripe'), brown=((112, 78, 52), (178, 140, 92), 'fringe:step'), hide=((132, 96, 66), (84, 58, 40), 'hide')), fade=.25, dirt=.4, seed=61)
WARES = goods.Goods(wares=(goods.Ware(base=(150, 70, 42), belt=(206, 178, 138), line=(52, 34, 28), foot=(128, 64, 40), pattern='step', glaze=.15), goods.Ware(base=(44, 84, 88), belt=(150, 92, 48), line=(210, 190, 150), foot=(136, 70, 44), pattern='comb', glaze=.85)), sack=(150, 122, 84), mark=(120, 40, 26), heaps=('madder', 'saffron', 'roots'), age=.25, seed=62)
DYES = wares.dyes(CLOTHS, CLOTH_)
SHELF = wares.shelf(WARES, GOODS_)

# What tells one people from another at a glance: their earth, their colour, their pattern, and how they stand.
PEOPLES = {
    'clay-mound': dict(wall=RED, trim=SLIP, bands=('steps', 'water', 'hands'), door='plank', roof='deep reed, its edge hanging uneven to a man\'s height', stands='on a heaped terrace, one joined to the next', light='kiln light, red and low'),
    'paatru': dict(wall=MUD, trim=MUD, bands=(), door='mat', roof='none: the mud goes over', stands='lower than the bank it is dug in', light='none outside'),
    'stormhold-north': dict(wall=OCHRE, trim=SLIP, bands=('stripes', 'teeth'), door='plank', roof='a tight cap of reed', stands='round at the foot of square stone', light='shaded lamps, and the white of the fall'),
}
CLAYS = {'black': (MUD, (.42, .40, .42)), 'grey': (SLIP, (.58, .56, .56)), 'brown': (MUD, 1.), 'ochre': (OCHRE, 1.), 'white': (SLIP, 1.), 'rose': (SLIP, (1., .74, .66)), 'madder': (RED, 1.)}      # Aroxhu's seven, from the foot up

HOT = weather.Climate(damp=.7, foot=.35, green=.25, runs=.35, dust=.10, moss=.0, bleach=.10, depth=1.2)
BORDER = weather.Climate(damp=1.1, foot=.45, green=.5, runs=.55, dust=.05, moss=.3, bleach=.05, depth=1.3)
WET = weather.Climate(damp=1.4, foot=.4, green=.5, runs=.2, dust=.0, moss=.25, bleach=0., depth=1.2)
KIND = {'RcStraw': 'reed', 'RcChar': 'timber', 'RcRug': 'cloth', 'RcFret': 'timber', 'RcBank': 'plaster', 'RcWet': 'plaster', 'RcEdges': 'plaster', ROCK: 'stone', SILK: 'glass', COIL: 'plaster', CARVED: 'stone', MARK: 'plaster', LEAF: 'reed', RED: 'plaster', OCHRE: 'plaster', SLIP: 'plaster', MUD: 'plaster', TROD: 'plaster', BAND: 'plaster', COAT: 'plaster', GLAZE: 'glass', BRICK: 'brick', DUNMER: 'stone', WHITE: 'stone', WOOD_: 'timber', REED: 'reed', CLOTH_: 'cloth', GOODS_: 'glass', METAL_: 'metal', GLASS_: 'glass', DARK: 'glass', 'RcDay': 'glass', 'RcView': 'glass', 'RcWater': 'glass'}


def spin(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def moved(m, R, at=(0, 0, 0)):
    """A mesh turned any way, its solids with it (a leaned box becomes a hull)."""
    out = mesh.Mesh(); at = np.asarray(at, float)
    for k, rows in m.parts.items(): [out._put(k, P @ R.T+at, U, C, N @ R.T) for P, U, C, N in rows]
    for b in m.boxes: q = np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)])*b[3:6] @ spin(b[6]).T+b[:3]; out.hull(q @ R.T+at)
    for h in m.hulls: out.hull(np.asarray(h) @ R.T+at)
    return out


def pitch(a): c, s = math.cos(a), math.sin(a); return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
def roll(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])
