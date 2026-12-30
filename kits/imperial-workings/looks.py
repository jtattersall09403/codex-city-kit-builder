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
from sheets import cliff, fibre, field, glass, leaf, masonry, metal, moss, roof, wood      # noqa: E402
from lite import craft, mesh                                                               # noqa: E402

MAPS = ROOT/'work/imperial-workings/maps'
BAY = 4.2
S = masonry.Stone
STONE = S(base=(118, 116, 106), pale=(158, 154, 138), joint=(52, 50, 43), others=(((104, 98, 84), .22), ((128, 130, 124), .16)), grain='rock_08', high=(.26, .46), long=(.42, 1.05), split=.18, deep=.018, proud=.010, corner=.036, chips=.75,
          pits=.8, tool='margin', tooled=.3, vary=.8, belly=.007, stain=.75, moss=.16, mosscolour=(66, 78, 34), runs=.35, depth=1.15, seed=71)
BRICK = S(base=(122, 74, 58), pale=(158, 108, 86), joint=(94, 84, 72), others=(((92, 56, 47), .28), ((138, 92, 68), .22), ((74, 58, 54), .14)), grain='rock_05', high=(.068, .080), long=(.20, .25), gap=.011, deep=.012, proud=.005, tilt=.004, rough=.0016,
          corner=.010, crooked=.003, chips=.55, pits=.5, vary=.75, flush=.12, belly=.002, stain=.7, moss=.10, mosscolour=(66, 78, 34), runs=.3, depth=1.05, seed=72)
FLAG = S(base=(108, 106, 98), pale=(150, 147, 134), joint=(46, 42, 34), others=(((96, 90, 78), .3),), grain='rock_05', lay='slabs', slabs=30, gap=.010, deep=.012, proud=.006, tilt=.005, chips=.7, vary=.6, stain=.7, moss=.14, mosscolour=(62, 74, 34),
         worn=.4, wet=.35, depth=1., seed=73)
ROCK = cliff.Face(scans=(('rock_wall_02', 1.), ('excavated_soil_wall', .5)), ramp=((.022, .018, .014), (.125, .098, .072), (.27, .22, .165)), contrast=.9, beds=6, bed=.5, runs=.4, run=(.05, .034, .02), lichen=(((.23, .105, .035), .16, 7),), shine=.3, metres=4.2, seed=74)
CHALK = cliff.Face(scans=(('quarry_wall', 1.), ('marble_cliff_05', .35)), ramp=((.46, .44, .37), (.80, .78, .70), (.96, .94, .88)), contrast=.42, depth=.55, beds=4, bed=.35, runs=.35, run=(.20, .20, .13), lichen=(((.20, .23, .12), .08, 9),), shine=.08, metres=4.2, seed=75)
EARTH = cliff.Face(scans=(('brown_mud_03', 1.), ('brown_mud_02', .5)), ramp=((.022, .016, .010), (.092, .066, .043), (.17, .125, .085)), contrast=.6, beds=0, runs=0., shine=.35, metres=4.2, seed=76)
WOOD = wood.Wood(base=(96, 74, 52), grey=.38, smoke=.10, wear=.5, checks=1.0, knots=6, tool='adze', moss=.12, depth=1.1, seed=77)
FIBRE = fibre.Fibre(straw=(150, 128, 82), cane=(138, 116, 72), rope=(134, 112, 80), dark=(44, 34, 22), age=.5, weave='plain', strand=.014, seed=78)
IRON = metal.of(metal.IRON, rust=.75)
SLATE = roof.Roof(shape='slate', base=(74, 80, 84), others=(((92, 94, 92), .3), ((58, 60, 66), .3)), across=16, down=14, askew=.7, broken=.3, vary=.7, moss=.4, mosscolour=(66, 78, 34), seed=5)
LEAF = leaf.Leaf(plants=(*leaf.CLIMBER, 'bush', 'fern', 'ivy', 'grass') if 'grass' in getattr(leaf, 'PLANTS', ()) else (*leaf.CLIMBER, 'bush', 'fern', 'ivy', 'bloom'), form='heart', size=1.1, low=(34, 48, 18), high=(98, 116, 44), bloom=(150, 150, 120), seed=79)

PAINT = dict(iwstone=lambda: masonry.stone(STONE), iwbrick=lambda: masonry.stone(BRICK), iwflag=lambda: masonry.stone(FLAG), iwrock=lambda: cliff.face(ROCK), iwchalk=lambda: cliff.face(CHALK), iwearth=lambda: cliff.face(EARTH),
             iwwood=lambda: wood.timber(WOOD), iwfibre=lambda: fibre.sheet(FIBRE), iwmetal=lambda: metal.pair(IRON, metal.BRONZE), iwslate=lambda: roof.roof(SLATE), iwleaf=lambda: leaf.leaf(LEAF), iwmoss=lambda: moss.moss(), iwglass=lambda: glass.window(glass.Window()))
SETTING = dict(iwstone=STONE, iwbrick=BRICK, iwflag=FLAG, iwrock=ROCK, iwchalk=CHALK, iwearth=EARTH, iwwood=WOOD, iwfibre=FIBRE, iwmetal=IRON, iwslate=SLATE, iwleaf=LEAF, iwmoss='', iwglass=glass.Window())

mesh.TILE.update({k: BAY for k in ('iwstone', 'iwbrick', 'iwflag', 'iwrock', 'iwchalk', 'iwearth')}); mesh.TILE.update(iwwood=2., iwslate=2., water=4.)
W = craft.Stock('iwwood', wood.rows(), wood.METRES)
F = fibre.stock('iwfibre')
I = craft.Stock('iwmetal', metal.rows(0), metal.METRES, 'metal', metal.EDGED)
B = craft.Stock('iwmetal', metal.rows(1), metal.METRES, 'metal', metal.EDGED)
GLASS = craft.Stock('iwglass', {'pane': (.0, 1.)}, 1., 'glass')
LOOKS = dict(iwstone=dict(gloss=30, spec=.35), iwbrick=dict(gloss=26, spec=.3), iwflag=dict(gloss=60, spec=.6), iwrock=dict(gloss=34, spec=.4, solid='stone'), iwchalk=dict(gloss=16, spec=.15), iwearth=dict(gloss=60, spec=.5, solid='dirt'),
             iwwood=dict(gloss=24, spec=.25, solid='wood'), iwfibre=dict(gloss=14, spec=.12, solid='wood', cutout=True, two=True), iwmetal=dict(**metal.LOOK, solid='metal'), iwslate=dict(gloss=34, spec=.4), iwleaf=dict(gloss=20, spec=.2, cutout=True, two=True),
             iwmoss=dict(gloss=12, spec=.1, cutout=True, two=True), iwglass=dict(gloss=60, spec=.4, glow=1.))
CUT = ('iwfibre', 'iwleaf', 'iwmoss')


def skins(): return {**{k: (1., (.4, .4, .4), v.get('gloss', 30), v.get('spec', .3)) for k, v in LOOKS.items()}, 'water': (1., (.030, .048, .030), 200, .6)}


def one(k):
    t = time.time(); r = PAINT[k](); field.save(MAPS, k, *r[:4], alpha=r[4] if len(r) > 4 and k != 'iwglass' else None, glow=r[4] if k == 'iwglass' and len(r) > 4 else None); d = MAPS/f'{k}_d.png'
    if d.exists(): d.replace(MAPS/f'{k}.png')
    (MAPS/f'{k}.key').write_text(mark(k)); return f'{k} {time.time()-t:.0f}s'


def mark(k): return hashlib.sha1((repr(SETTING[k])+''.join((ROOT/f'kits/core/sheets/{f}.py').read_text() for f in ('field', 'masonry', 'cliff', 'wood', 'fibre', 'metal', 'roof', 'leaf', 'glass', 'moss'))).encode()).hexdigest()


def main():
    MAPS.mkdir(parents=True, exist_ok=True); todo = [k for k in PAINT if not (MAPS/f'{k}.key').exists() or (MAPS/f'{k}.key').read_text() != mark(k)]
    if todo:
        with ProcessPoolExecutor(3) as ex: print(*ex.map(one, todo), sep='\n')


if __name__ == '__main__': main()
