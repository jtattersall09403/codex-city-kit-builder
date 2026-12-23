"""The settings behind the pictures docs/images/materials/recipe-*.jpg: one recipe, several cities.

    python tools/recipes_proof.py OUT [stone plaster fibre roof metal glass cloth leaf]     paints those sheets

Start a city's own sheets from the nearest of these, then change them until no other city could own the result.
WEATHER holds the climates of recipe-weather.jpg, for kits/core/lite/weather.py.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
import ironwork_proof  # noqa: E402
from lite import weather  # noqa: E402
from sheets import field  # noqa: E402
from sheets.cloth import Cloth, cloth  # noqa: E402
from sheets.fibre import Fibre, fibre  # noqa: E402
from sheets.glass import Window, window  # noqa: E402
from sheets.leaf import Leaf, leaf  # noqa: E402
from sheets.masonry import Plaster, Stone, of, plaster, stone  # noqa: E402
from sheets.metal import pair  # noqa: E402
from sheets.roof import Roof, roof  # noqa: E402

TS=Stone(base=(158,146,122),pale=(200,190,166),grain='rock_08',high=(.40,.70),long=(.55,1.5),split=.3,chips=.9,tool='none',moss=.32,runs=.75,vary=.9,deep=.016,proud=.009,tilt=.005,gap=.010,pits=.7,seed=1)
TH=Stone(base=(196,170,128),pale=(224,204,166),joint=(96,80,60),others=(((172,138,100),.20),((160,152,134),.10)),grain='rock_01',high=(.24,.46),long=(.40,1.05),split=.16,chips=.7,tool='margin',tooled=.45,vary=.8,deep=.014,proud=.007,tilt=.003,corner=.014,crooked=.005,gap=.011,pits=.4,belly=.006,stain=.6,runs=.3,rough=.0022,seed=2)
STONE=[('Tsonac street wall',TS),('Thorn dressed wall',TH),
('Tsonac paving',of(TS,lay='slabs',base=(136,128,112),split=0,moss=.14,runs=0,wet=.8,worn=.3,deep=.008,corner=.02,rough=.0018,seed=3)),
('Thorn paving',of(TH,high=(.50,.62),long=(.5,.95),others=(((120,64,48),.12),((96,104,100),.16)),tool='comb',worn=.8,flush=0,joint=(92,80,62),seed=4)),
('Tsonac footing, basalt',Stone(base=(74,72,68),pale=(112,108,100),joint=(34,32,28),grain='dark_rock',high=(.4,.64),long=(.5,1.3),moss=.5,deep=.014,proud=.01,rough=.005,gap=.016,shine=.4,seed=5)),
('Thorn rubble in lime',Stone(base=(150,136,112),others=(((120,112,102),.3),((172,140,104),.2)),joint=(190,176,148),grain='quarry_wall',lay='slabs',slabs=130,flush=.7,gap=.03,deep=.016,corner=.03,chips=.4,seed=6))]
PLASTER=[('Tsonac: clay lime on laths, green at the foot',Plaster(base=(188,172,142),under=(138,118,90),beneath='lath',beneathcolour=(104,84,60),grain='clay_plaster',trowel=.9,flaked=.06,fallen=.03,cracks=.7,runs=.6,damp=.9,moss=.5,seed=1)),
('Thorn: ochre limewash on stone',Plaster(base=(224,198,154),under=(204,174,130),washes=(((214,168,116),.5),),beneathcolour=(186,164,130),joint=(128,108,80),grain='white_plaster_rough_01',brush=.6,trowel=.6,flaked=.045,fallen=.003,runs=.5,damp=.5,grime=(110,92,66),seed=4)),
('Gideon: trowelled lime on brick',Plaster(base=(190,150,92),under=(160,128,92),beneath='brick',beneathcolour=(140,84,60),joint=(150,136,112),trowel=1.,flaked=.12,fallen=.04,cracks=.6,runs=.7,damp=.8,moss=.4,seed=7))]
FIBRE=[('Gideon: straw and cane',Fibre()),('Thorn: honey reed, dyed lozenge mat',Fibre(straw=(204,166,96),cane=(176,132,72),rope=(120,70,52),dye=(128,52,44),weave='lozenge',age=.05,strand=.018,seed=2)),('Tsonac: grey swamp reed, wet',Fibre(straw=(128,116,80),cane=(110,104,70),rope=(112,102,78),age=.65,wet=.6,weave='plain',strand=.034,lay=.08,seed=3))]
ROOF=[('Gideon: red barrel tile',Roof()),('Thorn: blue glazed scales',Roof(shape='scale',base=(52,82,122),others=(((44,104,116),.35),((70,64,112),.12)),glaze=.9,moss=.05,across=20,down=16,askew=.15,broken=.05,grime=.3,seed=2)),('Tsonac: mossed stone slates',Roof(shape='slate',base=(128,120,104),others=(((106,102,92),.35),((146,130,106),.2)),across=9,down=8,askew=.9,broken=.45,moss=.62,grime=.8,seed=3))]
METAL = [(c, *look['metal']) for c, look in ironwork_proof.looks().items()]
GLASS=[('Gideon: leaded lozenges',Window()),('Thorn: amber scales in bronze',Window(pattern='scale',panes=(6,6),tints=(((196,130,48),.75),((150,70,40),.15),((92,120,92),.1)),lead=(108,78,46),bar=.012,raised=.006,clear=.85,dirt=.15,seed=2)),('Tsonac: horn in a stepped stone screen',Window(pattern='step',panes=(3,3),tints=(((168,146,104),1.),),lead=(120,110,92),raised=.03,bar=.008,clear=.1,tilt=.15,even=.8,dirt=.7,seed=3))]
CLOTH=[('Gideon',Cloth(cells=dict(a=((132,42,38),(206,186,148),'dagged:stripe'),b=((178,136,84),(98,48,40),'straight:band'),c=((120,96,70),(76,54,40),'hide')))),
('Thorn',Cloth(cells=dict(a=((112,30,58),(210,160,76),'scallop:band'),b=((40,72,108),(206,166,92),'tongue:step'),c=((208,146,58),(120,42,40),'fringe:stripe')),fade=.15,dirt=.1,seed=2)),
('Tsonac',Cloth(cells=dict(a=((126,116,84),(76,96,84),'fringe:step'),b=((150,84,56),(188,166,120),'straight:plain'),c=((96,86,70),(48,44,38),'hide')),fade=.7,dirt=.8,seed=3))]
LEAF=[('Gideon: temperate marsh edge',Leaf()),('Thorn: warm, flowering',Leaf(low=(58,78,30),high=(158,164,72),bloom=(214,52,120),flowers=.75,broad=.8,seed=2)),('Tsonac: deep swamp, broad and dark',Leaf(low=(26,48,34),high=(84,122,74),bloom=(220,196,96),flowers=.15,broad=1.5,dry=.3,tip=(120,104,60),seed=3))]
WEATHER=[('Gideon',weather.Climate(damp=1.3,foot=.6,green=.2,runs=.6,moss=.15,soot=.8)), ('Thorn',weather.Climate(damp=.5,foot=.3,green=0,runs=.18,moss=0,bleach=.35,dust=.4)), ('Tsonac',weather.Climate(damp=2.2,foot=.7,green=.55,runs=.9,moss=.4))]
ALL = dict(stone=(stone, STONE), plaster=(plaster, PLASTER), fibre=(fibre, FIBRE), roof=(roof, ROOF), metal=(pair, METAL),
           glass=(window, GLASS), cloth=(cloth, CLOTH), leaf=(leaf, LEAF))

if __name__ == '__main__':
    for kind in sys.argv[2:] or ALL:
        paint, looks = ALL[kind]
        for n, (title, *look) in enumerate(looks):
            made = paint(*look)
            field.save(sys.argv[1], f'{kind}{n}', *made[:4], **({'glow' if kind == 'glass' else 'alpha': made[4]} if len(made) > 4 else {}))
            print(f'{kind}{n}', title, flush=True)
