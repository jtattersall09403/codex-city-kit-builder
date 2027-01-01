"""What the xanmeer peoples' stone looks like: settings for the shared painters, and how each sheet takes the light.

    from xanlook import STONE, LOOKS, SKINS, stock
A place takes `quarry('pale')` or `quarry('black')` and paints under its own sheet names with cities/show-xanmeer/paint.py as the pattern.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [p for p in (str(ROOT/'kits/core'),) if p not in sys.path]
from lite import craft, mesh, wares                                    # noqa: E402
from sheets import cloth, embers, fibre, glass, goods, leaf, metal, trim, weave, wood       # noqa: E402
from sheets.masonry import Stone, of                            # noqa: E402

FOLDER = 'Argonia\\Xanmeer'
# The great blocks of the first builders, Tsonac's quarry bleached by three thousand years: high courses, no mortar, broken arrises.
PALE = Stone(base=(158, 148, 124), pale=(196, 187, 162), joint=(46, 44, 33), others=(((136, 126, 101), .26), ((178, 164, 132), .18), ((140, 132, 110), .12)), grain='rock_08', high=(.46, .82), long=(.70, 1.75), split=.22, gap=.013,
             deep=.020, proud=.012, tilt=.007, rough=.0052, corner=.026, crooked=.0055, chips=.55, pits=.8, tool='peck', tooled=.5, vary=.62, belly=.005, moss=.58, mosscolour=(66, 74, 38), runs=1.1, stain=.7, seed=31)
BLACK = of(PALE, base=(74, 74, 70), pale=(112, 112, 104), joint=(24, 25, 21), others=(((60, 62, 60), .3), ((92, 90, 82), .15)), grain='dark_rock', seed=41)


def quarry(kind='pale'):
    """The sheets of one stone. The Stone-Sleepers lay smaller blocks and fill their joints with red clay."""
    a = dict(pale=PALE, black=BLACK)[kind]
    return dict(
        XanWall=a,
        XanRed=of(a, high=(.30, .50), long=(.42, 1.05), base=tuple(min(255, v+10) for v in a.base), joint=(150, 56, 36), flush=.30, gap=.020, deep=.012, moss=.32, runs=.7, chips=.4, tool='comb', tooled=.6, stain=.35, seed=a.seed+1),
        XanInner=of(a, moss=.34, runs=.8, stain=.75, chips=.5, base=tuple(int(v*.93) for v in a.base), joint=(52, 46, 36), seed=a.seed+2),
        XanFlag=of(a, high=(.85, 1.30), long=(.80, 1.75), base=tuple(int(v*.84) for v in a.base), pale=tuple(int(v*.86) for v in a.pale), joint=(66, 64, 42), split=.12, gap=.016, deep=.012, proud=.006, tilt=.004, corner=.05, crooked=.012, chips=.7, tool='none', moss=.54, mosscolour=(60, 68, 36), runs=0, worn=.3, wet=.35, seed=a.seed+3))


STONE = quarry()
TIMBER = wood.Wood(base=(112, 88, 62), grey=.42, wear=.5, checks=.55, knots=4., tool='hewn', seed=33)
FIBRE = fibre.Fibre(straw=(166, 142, 96), cane=(138, 116, 76), rope=(150, 128, 92), age=.5, wet=.2, seed=34)
METALS = metal.of(metal.BRONZE, green=.62, dents=.4, rub=.45, seed=35), metal.of(metal.GILT, seed=36)      # old bronze, and the little gold there is
LEAF = leaf.Leaf(plants=leaf.CLIMBER, seed=37) if hasattr(leaf, 'CLIMBER') else leaf.Leaf()
PANE = glass.Window(pattern='square', tints=(((214, 164, 74), .4), ((232, 190, 104), .3), ((176, 122, 48), .3)), lamp=(255, 196, 96), seed=38)
CLAY = goods.Goods()
DYES = cloth.Cloth(cells=dict(red=((150, 52, 38), (40, 92, 80), 'fringe:step'), jade=((46, 96, 82), (178, 140, 78), 'dagged:band'), straw=((176, 150, 102), (120, 58, 40), 'fringe:stripe'), dun=((124, 104, 76), (70, 60, 46), 'scallop:plain')), fade=.4, dirt=.5, folds=.5, seed=39)

LOOKS = {k: dict(v) for k, v in dict(
    XanWall=dict(gloss=34, spec=.35), XanRed=dict(gloss=30, spec=.3), XanInner=dict(gloss=46, spec=.5), XanFlag=dict(gloss=44, spec=.40), XanSlab=dict(gloss=40, spec=.4), XanDry=dict(gloss=44, spec=.4), XanCarve=dict(gloss=36, spec=.35), XanRock=dict(gloss=30, spec=.3), XanVotive=dict(gloss=34, spec=.3), XanGods=dict(gloss=34, spec=.3), XanBeasts=dict(gloss=38, spec=.35), XanEarth=dict(gloss=26, spec=.25, solid='stone'), XanSmall=dict(gloss=90, spec=.7), XanKneeling=dict(gloss=34, spec=.3), XanWorks=dict(gloss=44, spec=.45), XanSnake=dict(gloss=46, spec=.45),
    XanTrim=dict(gloss=34, spec=.35), XanPaint=dict(gloss=34, spec=.35), XanRelief=dict(gloss=36, spec=.4), XanMetal=dict(metal.LOOK, solid='metal'), XanWood=dict(gloss=26, spec=.3, solid='wood'),
    XanFibre=dict(gloss=20, spec=.2, cutout=True, solid='wood'), XanCloth=dict(gloss=14, spec=.12, cutout=True, solid='cloth'), XanLeaf=dict(gloss=24, spec=.25, cutout=True, solid='wood'), XanMoss=dict(gloss=12, spec=.1, cutout=True, solid='wood'), XanTurf=dict(gloss=8, spec=.06), XanFrond=dict(gloss=8, spec=.06, cutout=True, solid='stone'), XanCave=dict(gloss=18, spec=.15), XanTread=dict(gloss=40, spec=.35),
    XanGoods=dict(gloss=44, spec=.4), XanWeave=dict(gloss=10, spec=.1, solid='cloth'), XanRoot=dict(gloss=22, spec=.25, solid='wood'), XanEmber=dict(gloss=8, spec=.05, glow=1.6, solid='stone'), XanGlow=dict(gloss=60, spec=.5, glow=1.4)).items()}
for k in ('XanWall', 'XanRed', 'XanInner', 'XanFlag', 'XanSlab', 'XanDry', 'XanSnake', 'XanCarve', 'XanRock', 'XanCave', 'XanTread'): mesh.TILE[k] = 4.
mesh.TILE.update(XanTurf=1., XanFrond=1., XanVotive=1., XanGods=1., XanBeasts=1., XanEarth=1., XanSmall=1., XanKneeling=1., XanWorks=1., XanTrim=4., XanPaint=4., XanRelief=1., XanGlow=1.)
SKINS = {k: (1, (.5, .45, .38), v.get('gloss', 30), v.get('spec', .3), *([v['env']] if v.get('env') else [])) for k, v in LOOKS.items()}
CARVED = dict(XanVotive='votive', XanGods='gods', XanBeasts='beasts', XanEarth='earth', XanSmall='small', XanKneeling='kneeling', XanWorks='works')      # sheets that were baked with their sculpts: kits/xanmeer-ruin/made
CUT = tuple(k for k, v in LOOKS.items() if v.get('cutout'))

WOOD = craft.Stock('XanWood', wood.rows(), wood.METRES, hewn=.8)
REED = fibre.stock('XanFibre', coat=False)          # no roof here is thatched
BRONZE = craft.Stock('XanMetal', metal.rows(0), 1., 'bronze', whole=metal.EDGED)
GILT = craft.Stock('XanMetal', metal.rows(1), 1., 'bronze', whole=metal.EDGED)
BAND = {k: (1-(y+h-3)/2048, 1-(y+3)/2048, h/512) for k, (y, h) in trim.BANDS.items()}      # v from the foot, v at the head, metres high
PANEL = {k: ((x+4)/2048, 1-(y+h-4)/1024, (x+w-4)/2048, 1-(y+4)/1024) for k, (x, y, w, h) in trim.PANELS.items()}
GOODS = wares.shelf(CLAY, 'XanGoods')
EMBER = embers.stock('XanEmber')
WEAVE = weave.stock('XanWeave')
BARK = craft.Stock('XanRoot', dict(bark=(0., 1.)), 2.4)
