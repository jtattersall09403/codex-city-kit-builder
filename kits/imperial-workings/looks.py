"""The sheets of the Imperial Workings kit, and how each is dressed.   .venv-bpy/bin/python kits/imperial-workings/looks.py     paints what changed

Grey squared stone, brick gone red-black with damp, slate, rusted iron, mine timber, dark drift rock and pale chalk. TILE is the kit's own
bay, 4.2 m, for whatever is laid in courses: a wall panel of one bay carries one whole picture, so any panel meets any other.
"""
import hashlib, sys, time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT/'kits/core', Path(__file__).resolve().parent):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
from sheets import cliff, cloth, fibre, field, glass, leaf, masonry, metal, moss, roof, wood      # noqa: E402
from lite import craft, mesh, wares                                                               # noqa: E402

MAPS = ROOT/'work/imperial-workings/maps'
BAY = 4.2
S = masonry.Stone
STONE = S(base=(116, 113, 102), pale=(156, 151, 134), joint=(86, 81, 70), others=(((108, 102, 88), .26), ((124, 123, 113), .18), ((104, 102, 93), .10)), grain='rock_08', high=(.24, .44), long=(.40, .98), gap=.008, split=.14, deep=.011, proud=.011, tilt=.004, corner=.026, chips=.6,
          pits=.7, tool='margin', tooled=.25, vary=.34, belly=.005, flush=.38, stain=.95, moss=.26, mosscolour=(72, 80, 40), runs=.55, depth=1.05, seed=71)
DRESS = cliff.Face(scans=(('worn_rock_natural_01', 1.), ('sandstone_cracks', .30)), ramp=((.060, .055, .043), (.195, .184, .150), (.350, .332, .280)), contrast=.44, fine=.85, deep=.014, depth=.7, beds=0, runs=.35, run=(.07, .072, .045), lichen=(((.085, .10, .035), .14, 9), ((.30, .22, .10), .08, 6)), shine=.14, metres=4.2, seed=70)            # one stone and no joint: for what is modelled stone by stone
BRICK = S(base=(116, 72, 58), pale=(158, 118, 98), joint=(112, 101, 86), others=(((94, 60, 52), .28), ((132, 90, 68), .18), ((82, 62, 58), .12)), grain='rock_05', high=(.068, .080), long=(.20, .25), gap=.009, deep=.007, proud=.005, tilt=.004, rough=.0016,
          corner=.010, crooked=.003, chips=.5, pits=.5, vary=.55, flush=.34, belly=.002, stain=1.0, moss=.16, mosscolour=(72, 80, 40), runs=.5, depth=1.0, seed=72)
FLAG = S(base=(112, 108, 97), pale=(156, 150, 134), joint=(78, 70, 56), others=(((98, 90, 76), .3), ((124, 122, 114), .15)), grain='rock_05', lay='slabs', slabs=46, gap=.006, deep=.0045, proud=.007, tilt=.006, chips=.6, vary=.5, flush=.35, stain=.95, moss=.18, mosscolour=(68, 76, 36),
         worn=.45, wet=.45, depth=.95, seed=73)
ROCK = cliff.Face(scans=(('rock_face_03', 1.), ('cliff_side', .40)), ramp=((.022, .018, .014), (.125, .098, .072), (.27, .22, .165)), contrast=.9, beds=6, bed=.5, runs=.4, run=(.05, .034, .02), lichen=(((.17, .10, .045), .10, 7),), shine=.3, metres=4.2, seed=74)
CHALK = cliff.Face(scans=(('rock_face_03', 1.), ('marble_cliff_03', .22)), ramp=((.42, .34, .23), (.80, .70, .53), (.97, .90, .74)), contrast=.74, depth=.85, deep=.022, fine=.30, beds=4, bed=.22, bands=(((.66, .53, .34), .12),), runs=.6, run=(.30, .26, .15), lichen=(((.50, .40, .22), .12, 5), ((.30, .33, .16), .06, 8)), shine=.08, metres=4.2, seed=75)           # laid in beds, some ochre, some grey
TROD = replace(CHALK, scans=(('rock_boulder_cracked', 1.), ('sandstone_cracks', .45)), beds=0, bed=0., bands=(), runs=.35, ramp=((.34, .285, .20), (.70, .62, .475), (.92, .85, .70)), seed=82)           # the same chalk where it lies level: no bed shows in a floor or a roof
BARK = cliff.Face(scans=(('bark_brown_02', 1.),), turned=True, ramp=((.022, .016, .010), (.165, .125, .084), (.40, .32, .225)), contrast=.72, deep=.018, depth=.8, fine=.0, beds=0, runs=0., lichen=(((.085, .10, .034), .20, 7), ((.26, .27, .18), .12, 9)), shine=.12, metres=1.6, seed=81)           # its furrows run along the sheet, as they run along a root
EARTH = cliff.Face(scans=(('brown_mud_03', 1.), ('brown_mud_02', .5)), ramp=((.022, .016, .010), (.092, .066, .043), (.17, .125, .085)), contrast=.6, beds=0, runs=0., shine=.35, metres=4.2, seed=76)
WOOD = wood.Wood(base=(96, 74, 52), grey=.38, smoke=.10, wear=.5, checks=1.0, knots=6, tool='adze', moss=.12, depth=1.1, seed=77)
FIBRE = fibre.Fibre(straw=(150, 128, 82), cane=(138, 116, 72), rope=(134, 112, 80), dark=(44, 34, 22), age=.5, weave='plain', strand=.014, seed=78)
IRON = metal.of(metal.IRON, rust=.75)
SLATE = roof.Roof(shape='slate', base=(74, 80, 84), others=(((92, 94, 92), .3), ((58, 60, 66), .3)), across=16, down=14, askew=.7, broken=.3, vary=.7, moss=.4, mosscolour=(66, 78, 34), seed=5)
LEAF = leaf.Leaf(plants=(*leaf.CLIMBER, 'bush', 'fern', 'grass', 'ivy'), form='heart', size=1.1, low=(34, 48, 18), high=(98, 116, 44), bloom=(150, 150, 120), seed=79)

CLOTH = cloth.Cloth(cells=dict(linen=((150, 142, 122), (112, 104, 88), 'straight:band'), blue=((84, 98, 112), (140, 134, 116), 'straight:plain'), rust=((134, 66, 48), (164, 128, 82), 'straight:band'), olive=((104, 104, 70), (142, 130, 92), 'straight:stripe')), fade=.6, dirt=.7, folds=.8, seed=80)

PAINT = dict(iwtrod=lambda: cliff.face(TROD), iwbark=lambda: cliff.face(BARK), iwdress=lambda: cliff.face(DRESS), iwcloth=lambda: cloth.cloth(CLOTH), iwstone=lambda: masonry.stone(STONE), iwbrick=lambda: masonry.stone(BRICK), iwflag=lambda: masonry.stone(FLAG), iwrock=lambda: cliff.face(ROCK), iwchalk=lambda: cliff.face(CHALK), iwearth=lambda: cliff.face(EARTH),
             iwwood=lambda: wood.timber(WOOD), iwfibre=lambda: fibre.sheet(FIBRE), iwmetal=lambda: metal.pair(IRON, metal.BRONZE), iwslate=lambda: roof.roof(SLATE), iwleaf=lambda: leaf.leaf(LEAF), iwmoss=lambda: moss.moss(), iwglass=lambda: glass.window(glass.Window()))
SETTING = dict(iwtrod=TROD, iwbark=BARK, iwdress=DRESS, iwcloth=CLOTH, iwstone=STONE, iwbrick=BRICK, iwflag=FLAG, iwrock=ROCK, iwchalk=CHALK, iwearth=EARTH, iwwood=WOOD, iwfibre=FIBRE, iwmetal=IRON, iwslate=SLATE, iwleaf=LEAF, iwmoss='', iwglass=glass.Window())

mesh.TILE.update({k: BAY for k in ('iwdress', 'iwstone', 'iwbrick', 'iwflag', 'iwrock', 'iwchalk', 'iwtrod', 'iwearth')}); mesh.TILE.update(iwwood=2., iwslate=2., iwbark=1.6, water=4.)
W = craft.Stock('iwwood', wood.rows(), wood.METRES)
F = fibre.stock('iwfibre')
I = craft.Stock('iwmetal', metal.rows(0), metal.METRES, 'metal', metal.EDGED)
B = craft.Stock('iwmetal', metal.rows(1), metal.METRES, 'metal', metal.EDGED)
DYES = wares.dyes(CLOTH, 'iwcloth')
GLASS = craft.Stock('iwglass', {'pane': (.0, 1.)}, 1., 'glass')
LOOKS = dict(iwbark=dict(gloss=18, spec=.18, solid='wood'), iwdress=dict(gloss=30, spec=.35), iwcloth=dict(gloss=12, spec=.1, solid='wood', cutout=True, two=True), iwstone=dict(gloss=30, spec=.35), iwbrick=dict(gloss=26, spec=.3), iwflag=dict(gloss=60, spec=.6), iwrock=dict(gloss=34, spec=.4, solid='stone'), iwchalk=dict(gloss=16, spec=.15), iwtrod=dict(gloss=22, spec=.2), iwearth=dict(gloss=60, spec=.5, solid='dirt'),
             iwwood=dict(gloss=24, spec=.25, solid='wood'), iwfibre=dict(gloss=14, spec=.12, solid='wood', cutout=True, two=True), iwmetal=dict(**metal.LOOK, solid='metal'), iwslate=dict(gloss=34, spec=.4), iwleaf=dict(gloss=20, spec=.2, cutout=True, two=True),
             iwmoss=dict(gloss=12, spec=.1, cutout=True, two=True), iwglass=dict(gloss=60, spec=.4, glow=1.))
[v.setdefault('sheet', f'Imperial\\{k}') for k, v in LOOKS.items()]
CUT = ('iwcloth', 'iwfibre', 'iwleaf', 'iwmoss')


def skins(): return {**{k: (1., (.4, .4, .4), v.get('gloss', 30), v.get('spec', .3)) for k, v in LOOKS.items()}, 'water': (1., (.030, .048, .030), 200, .6)}


def one(k):
    t = time.time(); r = PAINT[k](); field.save(MAPS, k, *r[:4], alpha=r[4] if len(r) > 4 and k != 'iwglass' else None, glow=r[4] if k == 'iwglass' and len(r) > 4 else None); d = MAPS/f'{k}_d.png'
    if d.exists(): d.replace(MAPS/f'{k}.png')
    (MAPS/f'{k}.key').write_text(mark(k)); return f'{k} {time.time()-t:.0f}s'


def mark(k): return hashlib.sha1((repr(SETTING[k])+''.join((ROOT/f'kits/core/sheets/{f}.py').read_text() for f in ('field', 'masonry', 'cliff', 'wood', 'fibre', 'metal', 'roof', 'cloth', 'leaf', 'glass', 'moss'))).encode()).hexdigest()


def main():
    MAPS.mkdir(parents=True, exist_ok=True); todo = [k for k in PAINT if not (MAPS/f'{k}.key').exists() or (MAPS/f'{k}.key').read_text() != mark(k)]
    if todo:
        with ProcessPoolExecutor(3) as ex: print(*ex.map(one, todo), sep='\n')


if __name__ == '__main__': main()
