"""Thorn's shared sheets: tile sizes, atlas cells and trim strips. The painter is paint.py."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite import mesh

# material: (metres a repeat, flat preview colour, gloss, specular strength)
SKINS = dict(
    plaster=(4., (.62, .50, .36), 20, .15), ashlar=(3., (.50, .42, .32), 30, .3), glyph=(3., (.23, .21, .18), 35, .4),
    rubble=(3., (.36, .34, .31), 25, .25), trim=(4., (.35, .10, .09), 40, .35), tile=(2.4, (.42, .15, .08), 45, .4),
    worn=(4., (.36, .30, .21), 20, .15), glaze=(2.4, (.07, .16, .27), 45, .28), gilt=(2., (.85, .55, .14), 80, 1.), wood=(2., (.20, .12, .07), 25, .25),
    timber=(2., (.17, .10, .06), 25, .25), metal=(.5, (.24, .17, .09), 160, 1., ('Bronze_e', 1.5)), fibre=(2., (.45, .33, .19), 10, .08),
    thatch=(2.4, (.45, .33, .16), 12, .1), weave=(1.6, (.48, .35, .19), 12, .1), flags=(4., (.33, .28, .24), 50, .5),
    setts=(3., (.30, .26, .22), 45, .45), cloth=(1., (.45, .07, .08), 10, .05), openings=(1., (.10, .07, .05), 45, .4),
    leaf=(1., (.16, .25, .06), 20, .2), relief=(1., (.27, .25, .21), 35, .4), bark=(2., (.20, .15, .10), 12, .1),
    wares=(4., (.40, .28, .16), 40, .3), land=(6., (.13, .15, .05), 10, .05), mud=(5., (.06, .065, .04), 110, .9), water=(20., (.02, .07, .09), 120, 1.))
mesh.TILE.update({k: v[0] for k, v in SKINS.items()})
CUTOUT = {'cloth', 'leaf', 'worn'}

# Atlas cells (u0, v0, u1, v1), v up.
OPEN = dict(door_dres=(0, 0, .25, .5), door_wood=(.25, 0, .5, .5), shop=(.5, 0, 1, .5),
            win_amber=(0, .5, .25, .75), win_lattice=(0, .75, .25, 1), shutter=(.25, .5, .5, .75), win_grille=(.25, .75, .5, 1),
            dark=(.5, .5, .75, .75), louvre=(.5, .75, .75, 1), fret=(.75, .5, 1, .75), gate=(.75, .75, 1, 1))
# Strips of the trim sheet: v range and the metres they stand for.
TRIM = dict(wine=(0, .125, .5), glyphs=(.125, .25, .5), key=(.25, .375, .5), blue=(.375, .5, .5), gold=(.5, .5625, .25),
            cope=(.5625, .6875, .5), fretstone=(.6875, .875, .75), bronze=(.875, .9375, .25), dark=(.9375, 1., .25))
RELIEF = dict(serpent=(0, 0, .25, 1), mask=(.25, .5, .75, 1), spiral=(.75, .75, 1, 1), panel=(.25, .25, .75, .5),
              square=(.75, .5, 1, .75), eagle=(.25, 0, .75, .25), rosette=(.75, .25, 1, .5), steps=(.75, 0, 1, .25))
CLOTH = dict(wine=(0, .75, 1, 1), ochre=(0, .5, 1, .75), indigo=(0, .25, 1, .5), banner=(0, 0, .25, .25), rust=(.25, 0, 1, .25))
# The goods of Thorn's streets, all on one sheet so that a street's dressing is one draw. Rows run along U over 4 m (v0, v1); heaps are seen from above, .57 m a side.
WARES = dict(boards=(.91, 1.), wicker=(.83, .91), sack=(.74, .83), rope=(.712, .74), iron=(.70, .712), sea=(.57, .70), earth=(.44, .57), bolts=(.36, .44), rug=(.28, .36))
HEAPS = {k: ((i % 7)/7, .14*(1-i//7), (i % 7+1)/7, .14*(1-i//7)+.14) for i, k in enumerate(('peach', 'plum', 'gourd', 'greens', 'roots', 'fish', 'shell', 'rice', 'saffron', 'madder', 'indigo', 'salt', 'coal', 'petals'))}
# Broken lime over rubble, 4 m a sheet: `foot` and `head` run along a wall, `corner` cells meet the corner at their left edge.
WORN = dict(foot=(0, 0, 1, .25), head=(0, .90, 1, 1), corner1=(0, .26, .3, .89), corner2=(.3, .26, .55, .89), blob1=(.56, .62, 1, .89), blob2=(.56, .26, .80, .61), blob3=(.81, .44, 1, .61), blob4=(.81, .26, 1, .43))
LEAF = dict(bloom=(0, .54, .5, 1), pot=(.01, .505, .49, .533), ivy=(.5, .5, 1, 1), palm=(0, .25, 1, .5), broad=(0, 0, .25, .25), grass=(.25, 0, .5, .25),
            canopy=(.5, 0, .75, .25), fern=(.75, 0, 1, .25))


def cell(rect, uv):
    """Map 0..1 pairs into an atlas rectangle, a hair inside its edge."""
    import numpy as np
    a, b, c, d = rect; e = .004; uv = np.asarray(uv, float)
    return np.stack([a+e+uv[..., 0]*(c-a-2*e), b+e+uv[..., 1]*(d-b-2*e)], -1)
