"""The sheets of the Empire above ground. The names are the workings' own, so every piece of theirs is laid in them; the painters' settings are this kit's.

Grey squared stone, brick gone dark, slate; on the villas rose lime over brick, under round tile; oak hewn and silvered. Everything damp and green from the foot up.
"""
import sys
from dataclasses import replace
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT/'kits/core', ROOT/'kits/imperial-workings', Path(__file__).resolve().parent):
    while str(p) in sys.path: sys.path.remove(str(p))
    sys.path.insert(0, str(p))                                                       # this folder stands first: `import looks` is this file for the workings' pieces too
import hashlib, time                                                                  # noqa: E402,E401
from concurrent.futures import ProcessPoolExecutor                                    # noqa: E402
from sheets import cliff, cloth, embers, fibre, field, glass, leaf, masonry, metal, moss, plaster, roof, root, strand, weave, wood       # noqa: E402
PANES = glass.Window(tints=(((112, 104, 74), .42), ((88, 104, 90), .26), ((132, 116, 78), .18), ((66, 92, 90), .14)), inside=.85, even=.30, dirt=.75, tilt=.8)          # old panes: no two the same, some put in from other windows, grimed at the lead
from lite import craft, grown, mesh, wares                                                 # noqa: E402
MAPS = ROOT/'work/imperial-above/maps'; BAY = 4.2; S = masonry.Stone
STONE = S(base=(112, 110, 101), pale=(160, 156, 141), joint=(70, 66, 56), others=(((104, 98, 84), .24), ((124, 124, 116), .20), ((96, 98, 92), .14), ((120, 104, 86), .06)), grain='rock_08', high=(.24, .46), long=(.38, 1.02), gap=.010, split=.16, deep=.016, proud=.014, tilt=.005, corner=.030, chips=.75,
          pits=.8, tool='margin', tooled=.22, vary=.38, belly=.007, flush=.22, stain=1., moss=.28, mosscolour=(70, 80, 38), runs=.6, depth=1.15, seed=171)
DRESS = cliff.Face(scans=(('white_plaster_rough_01', 1.), ('rock_face_03', .30)), ramp=((.055, .050, .040), (.205, .195, .162), (.355, .338, .288)), contrast=.62, fine=.80, deep=.015, depth=.85, beds=0, runs=.35, run=(.07, .072, .045), lichen=(((.085, .10, .035), .10, 11),), shine=.14, metres=4.2, seed=170)
BRICK = S(base=(118, 70, 54), pale=(162, 120, 98), joint=(108, 97, 82), others=(((92, 58, 50), .28), ((136, 92, 68), .18), ((80, 60, 56), .14)), grain='rock_05', high=(.068, .080), long=(.20, .25), gap=.010, deep=.010, proud=.006, tilt=.005, rough=.0018,
          corner=.012, crooked=.004, chips=.6, pits=.6, vary=.6, flush=.28, belly=.003, stain=1., moss=.18, mosscolour=(70, 80, 38), runs=.5, depth=1.08, seed=172)
FLAG = S(base=(110, 106, 95), pale=(154, 148, 132), joint=(74, 66, 53), others=(((96, 88, 74), .3), ((122, 120, 112), .15)), grain='rock_05', lay='slabs', slabs=46, gap=.008, deep=.007, proud=.009, tilt=.007, chips=.7, vary=.5, flush=.28, stain=1., moss=.22, mosscolour=(66, 76, 34), worn=.45, wet=.35, depth=1.05, seed=173)
EARTH = cliff.Face(scans=(('brown_mud_03', 1.), ('brown_mud_02', .5)), ramp=((.022, .016, .010), (.092, .066, .043), (.17, .125, .085)), contrast=.6, beds=0, runs=0., shine=.35, metres=4.2, seed=76)
SAND = replace(EARTH, ramp=((.10, .078, .050), (.30, .24, .165), (.47, .39, .28)), contrast=.5, shine=.10, seed=86)
ROCK = cliff.Face(scans=(('rock_face_03', 1.), ('cliff_side', .40)), ramp=((.018, .018, .017), (.105, .102, .092), (.26, .25, .225)), contrast=.9, beds=5, bed=.45, runs=.4, run=(.05, .05, .03), lichen=(((.20, .17, .06), .08, 7), ((.07, .09, .03), .14, 9)), shine=.35, metres=4.2, seed=176)
ROSE = plaster.Plaster(base=(180, 134, 114), under=(150, 126, 104), washes=(((196, 166, 142), .26), ((158, 108, 90), .16)), beneath='brick', beneathcolour=(122, 72, 56), joint=(112, 100, 84), relief=.0018, trowel=.5, brush=.25, wave=.005, drift=.10, flaked=.20, fallen=.075, mends=.05, cracks=.7, runs=.0, damp=.0, moss=.16, mosscolour=(86, 92, 48), depth=1.1, seed=184)
LIME = replace(ROSE, base=(206, 200, 182), washes=(((190, 180, 156), .22), ((214, 208, 194), .16)), beneath='stone', beneathcolour=(118, 114, 102), fallen=.08, seed=175)
OAK = wood.Wood(base=(96, 64, 40), grey=.24, smoke=.16, wear=.75, checks=1., knots=7, rings=100., tool='planed', moss=.10, depth=1.3, seed=177)
FIBRE = fibre.Fibre(straw=(150, 128, 82), cane=(138, 116, 72), rope=(134, 112, 80), dark=(44, 34, 22), age=.5, weave='plain', strand=.014, seed=178)
IRON = metal.of(metal.IRON, rust=.24)
BRONZE = metal.of(metal.BRONZE, base=(104, 86, 52), skin=(70, 62, 42), green=.95, greencolour=(104, 150, 132), gloss=.6)
SLATE = roof.Roof(shape='slate', base=(72, 78, 82), others=(((92, 94, 92), .3), ((56, 58, 64), .3)), across=16, down=14, askew=.7, broken=.35, vary=.75, moss=.4, mosscolour=(66, 78, 34), seed=5)
TILE = roof.Roof(shape='barrel', base=(134, 80, 60), others=(((106, 64, 50), .3), ((154, 108, 82), .22), ((98, 74, 60), .12)), across=18, down=12, askew=.6, broken=.3, vary=.75, moss=.45, mosscolour=(78, 86, 40), grime=.7, seed=6)
LEAF = leaf.Leaf(plants=(*leaf.CLIMBER, 'bush', 'fern', 'grass', 'ivy'), form='heart', size=1.1, low=(34, 48, 18), high=(98, 116, 44), bloom=(150, 150, 120), seed=79)
CLOTH = cloth.Cloth(cells=dict(linen=((150, 142, 122), (112, 104, 88), 'straight:band'), blue=((84, 98, 112), (140, 134, 116), 'straight:plain'), rust=((134, 66, 48), (164, 128, 82), 'straight:band'), olive=((104, 104, 70), (142, 130, 92), 'straight:stripe')), fade=.6, dirt=.7, folds=.8, seed=80)
WEAVE = weave.Weave(stain=.5, seed=181)


def _fibre():
    c, h, s, me, a = fibre.sheet(FIBRE, n=2048); return strand_coat(c, h, s, me, a)
def strand_coat(c, h, s, me, a):
    out = strand.shag(c, h, s, a, FIBRE.straw, hem=strand.FINE); return (*out[:3], me, out[3])
def _net():
    from sheets import net
    return net.fine()
def _embers(): C, h, s, m, _, g = embers.embers(); return C, h, s, m, g


PAINT = dict(iwdress=lambda: cliff.face(DRESS), iwcloth=lambda: cloth.cloth(CLOTH), iwstone=lambda: masonry.stone(STONE), iwbrick=lambda: masonry.stone(BRICK), iwflag=lambda: masonry.stone(FLAG), iwearth=lambda: cliff.face(EARTH), iwsand=lambda: cliff.face(SAND), iwrock=lambda: cliff.face(ROCK), iwrose=lambda: plaster.plaster(ROSE), iwlime=lambda: plaster.plaster(LIME),
             iwwood=lambda: wood.timber(OAK, n=2048), iwfibre=_fibre, iwmetal=lambda: metal.pair(IRON, BRONZE), iwslate=lambda: roof.roof(SLATE), iwtile=lambda: roof.roof(TILE), iwleaf=lambda: leaf.leaf(LEAF), iwmoss=lambda: moss.moss(), iwglass=lambda: glass.window(PANES), iwweave=lambda: weave.weave(WEAVE), iwbark=lambda: root.strand()[:4], iwember=_embers, iwnet=_net, iwosier=lambda: root.osiers())
SETTING = dict(iwdress=DRESS, iwcloth=CLOTH, iwstone=STONE, iwbrick=BRICK, iwflag=FLAG, iwearth=EARTH, iwsand=SAND, iwrock=ROCK, iwrose=ROSE, iwlime=LIME, iwwood=OAK, iwfibre=FIBRE, iwmetal=(IRON, BRONZE), iwslate=SLATE, iwtile=TILE, iwleaf=LEAF, iwmoss='', iwglass=PANES, iwweave=WEAVE, iwbark='', iwember='', iwnet='', iwosier='')
GLOWS = ('iwglass', 'iwember'); BIG = ('iwdress', 'iwstone', 'iwbrick', 'iwflag', 'iwearth', 'iwrock', 'iwrose', 'iwlime', 'iwwood', 'iwfibre', 'iwbark', 'iwosier')
mesh.TILE.update({k: BAY for k in ('iwdress', 'iwstone', 'iwbrick', 'iwflag', 'iwearth', 'iwsand', 'iwrock', 'iwchalk', 'iwtrod')}); mesh.TILE.update(iwwood=2., iwslate=2., iwtile=4., iwrose=4., iwlime=4., iwbark=2.4, water=4.)
W = craft.Stock('iwwood', wood.rows(), wood.METRES, hewn=.8); WH = craft.Stock('iwwood', wood.rows(), wood.METRES, hewn=.5)              # frames and decks; furniture and joinery
F = fibre.stock('iwfibre', coat=True); I = craft.Stock('iwmetal', metal.rows(0), metal.METRES, 'metal', metal.EDGED); B = craft.Stock('iwmetal', metal.rows(1), metal.METRES, 'metal', metal.EDGED)
DYES = wares.dyes(CLOTH, 'iwcloth'); GLASS = craft.Stock('iwglass', {'pane': (.0, 1.)}, 1., 'glass'); WV = weave.stock('iwweave'); E = embers.stock('iwember'); R = craft.Stock('iwbark', grown.ROWS, 2.4)
LOOKS = dict(iwbark=dict(gloss=18, spec=.18, solid='wood'), iwdress=dict(gloss=30, spec=.35), iwcloth=dict(gloss=12, spec=.1, solid='wood', cutout=True, two=True), iwstone=dict(gloss=30, spec=.35), iwbrick=dict(gloss=26, spec=.3), iwflag=dict(gloss=55, spec=.55), iwearth=dict(gloss=60, spec=.5, solid='dirt'), iwsand=dict(gloss=14, spec=.1, solid='dirt'), iwrock=dict(gloss=45, spec=.5, solid='stone'), iwrose=dict(gloss=20, spec=.16), iwlime=dict(gloss=20, spec=.16),
             iwwood=dict(gloss=24, spec=.25, solid='wood'), iwfibre=dict(gloss=14, spec=.12, solid='wood', cutout=True, two=True), iwmetal=dict(**{**metal.LOOK, 'gloss': 26, 'spec': .28}, solid='metal'), iwslate=dict(gloss=34, spec=.4), iwtile=dict(gloss=28, spec=.3), iwleaf=dict(gloss=20, spec=.2, cutout=True, two=True), iwmoss=dict(gloss=12, spec=.1, cutout=True, two=True), iwglass=dict(gloss=60, spec=.4, glow=1.), iwweave=dict(gloss=10, spec=.06, solid='wood', cutout=True, two=True), iwember=dict(gloss=10, spec=.05, glow=1.6), iwnet=dict(gloss=10, spec=.06, solid='wood', cutout=True, two=True), iwosier=dict(gloss=14, spec=.1, solid='wood', cutout=True, two=True))
[v.setdefault('sheet', f'ImperialAbove\\{k}') for k, v in LOOKS.items()]
CUT = ('iwcloth', 'iwfibre', 'iwleaf', 'iwmoss', 'iwweave', 'iwnet', 'iwosier')


def skins(): return {**{k: (1., (.4, .4, .4), v.get('gloss', 30), v.get('spec', .3)) for k, v in LOOKS.items()}, 'water': (1., (.030, .048, .030), 200, .6)}


def one(k):
    t = time.time(); r = PAINT[k](); g = k in GLOWS; field.save(MAPS, k, *r[:4], alpha=r[4] if len(r) > 4 and not g else None, glow=r[4] if g and len(r) > 4 else None); d = MAPS/f'{k}_d.png'
    if d.exists(): d.replace(MAPS/f'{k}.png')
    (MAPS/f'{k}.key').write_text(mark(k)); return f'{k} {time.time()-t:.0f}s'


def mark(k): return hashlib.sha1((repr(SETTING[k])+''.join((ROOT/f'kits/core/sheets/{f}.py').read_text() for f in ('field', {'iwrose': 'plaster', 'iwlime': 'plaster', 'iwslate': 'roof', 'iwtile': 'roof', 'iwwood': 'wood', 'iwfibre': 'strand', 'iwmetal': 'metal', 'iwleaf': 'leaf', 'iwbark': 'root', 'iwember': 'embers', 'iwglass': 'glass', 'iwmoss': 'moss', 'iwcloth': 'cloth', 'iwweave': 'weave', 'iwnet': 'net', 'iwosier': 'root'}.get(k, 'masonry')))).encode()).hexdigest()


def main():
    MAPS.mkdir(parents=True, exist_ok=True); todo = [k for k in PAINT if not (MAPS/f'{k}.key').exists() or (MAPS/f'{k}.key').read_text() != mark(k)]
    if todo:
        with ProcessPoolExecutor(3) as ex: print(*ex.map(one, todo), sep='\n')
    flags()


def flags():
    """The paving in relief: every flag a face of its own, out of its joints, for floors people stand on (lite/relief.py). Made once, then read."""
    from lite import relief
    return relief.tile(FLAG, MAPS.parent/'flags.npz')


if __name__ == '__main__': main()
