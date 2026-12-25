"""Thorn's shared sheets: tile sizes, atlas cells and trim strips. The painter is paint.py."""
import sys
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite import mesh

# material: (metres a repeat, flat preview colour, gloss, specular strength)
from sheets import leaf as leaves

SKINS = dict(
    plaster=(4., (.62, .50, .36), 20, .15), ashlar=(3., (.50, .42, .32), 30, .3), glyph=(3., (.23, .21, .18), 35, .4),
    rubble=(3., (.36, .34, .31), 25, .25), bond=(4., (.46, .41, .34), 25, .25), rock=(4., (.30, .28, .24), 25, .25), trim=(4., (.35, .10, .09), 40, .35), tile=(2.4, (.42, .15, .08), 45, .4),
    worn=(4., (.36, .30, .21), 20, .15), glaze=(2.4, (.07, .16, .27), 45, .28), gilt=(2., (.85, .55, .14), 80, 1.), wood=(2., (.20, .12, .07), 25, .25),
    timber=(2., (.17, .10, .06), 25, .25), metal=(.5, (.24, .17, .09), 160, 1., ('Bronze_e', 1.5)),
    thatch=(2.4, (.45, .33, .16), 12, .1), weave=(2., (.48, .35, .19), 12, .1), flags=(4., (.33, .28, .24), 50, .5),
    setts=(3., (.30, .26, .22), 45, .45), cloth=(1., (.45, .07, .08), 10, .05), openings=(1., (.10, .07, .05), 45, .4),
    leaf=(1., (.16, .25, .06), 20, .06), relief=(1., (.27, .25, .21), 35, .4), bark=(2., (.20, .15, .10), 12, .1),
    wares=(4., (.40, .28, .16), 40, .3), land=(6., (.13, .15, .05), 10, .05), mud=(5., (.06, .065, .04), 110, .9), water=(20., (.02, .07, .09), 120, 1.))
mesh.TILE.update({k: v[0] for k, v in SKINS.items()})
CUTOUT = {'cloth', 'leaf', 'worn'}

# Atlas cells (u0, v0, u1, v1), v up.
OPEN = dict(door_dres=(0, 0, .25, .5), door_wood=(.25, 0, .5, .5), shop=(.5, 0, 1, .5),
            win_amber=(0, .5, .25, .75), win_lattice=(0, .75, .25, 1), shutter=(.25, .5, .5, .75), win_grille=(.25, .75, .5, 1),
            dark=(.5, .5, .75, .75), louvre=(.5, .75, .75, 1), fret=(.75, .5, 1, .75), gate=(.75, .75, 1, 1))
GLASS = dict(paneglass='openings', lampglass='openings')      # one sheet, two materials of their own: the game lights a window and a lamp each its own way


def glazed(U, c=None):
    """Which triangles of the openings sheet are lit glass: the three window pictures."""
    c = U.mean(1) if c is None else c; u, v = c[:, 0] % 1, c[:, 1]; return ((u < .25) & (v > .5)) | ((u < .5) & (v > .75))


def lamp(m):
    """A lamp's glass is told from a window's by one whole turn of the sheet, which draws the same."""
    m.parts['openings'] = [(P, U+glazed(U)[:, None, None]*np.array([1., 0]), C, N) for P, U, C, N in m.parts['openings']]; return m


def panes(m):
    """Lit glass out of the openings sheet into materials of its own."""
    rows = m.parts.pop('openings', None)
    if not rows: return m
    P, U, C, N = (np.concatenate([r[i] for r in rows]) for i in range(4)); g = glazed(U); hung = g & (U.mean(1)[:, 0] >= 1)
    for k, q in (('openings', ~g), ('paneglass', g & ~hung), ('lampglass', hung)):
        if q.any(): m.parts[k] = [(P[q], U[q]-(np.array([1., 0]) if k == 'lampglass' else 0), C[q], N[q])]
    return m


# Strips of the trim sheet: v range and the metres they stand for.
TRIM = dict(wine=(0, .125, .5), glyphs=(.125, .25, .5), key=(.25, .375, .5), blue=(.375, .5, .5), gold=(.5, .5625, .25),
            cope=(.5625, .6875, .5), fretstone=(.6875, .875, .75), bronze=(.875, .9375, .25), dark=(.9375, 1., .25))
RELIEF = dict(serpent=(0, 0, .25, 1), mask=(.25, .5, .75, 1), spiral=(.75, .75, 1, 1), panel=(.25, .25, .75, .5),
              square=(.75, .5, 1, .75), eagle=(.25, 0, .75, .25), rosette=(.75, .25, 1, .5), steps=(.75, 0, 1, .25))
CLOTH = dict(wine=(0, .75, 1, 1), ochre=(0, .5, 1, .75), indigo=(0, .25, 1, .5), banner=(0, 0, .25, .25), rust=(.25, 0, 1, .25))
# The goods of Thorn's streets, all on one sheet so that a street's dressing is one draw. Rows run along U over 4 m (v0, v1); heaps are seen from above, .57 m a side.
WARES = dict(boards=(.91, 1.), wicker=(.83, .91), sack=(.74, .83), rope=(.712, .74), iron=(.70, .712), sea=(.57, .70), earth=(.44, .57), bolts=(.36, .44), rug=(.28, .36))
HEAPS = {k: ((i % 7)/7, .14*(1-i//7), (i % 7+1)/7, .14*(1-i//7)+.14) for i, k in enumerate(('peach', 'plum', 'gourd', 'greens', 'roots', 'stone', 'shell', 'rice', 'saffron', 'madder', 'indigo', 'salt', 'coal', 'petals'))}
# Broken lime over rubble, 4 m a sheet: `foot` and `head` run along a wall, `corner` cells meet the corner at their left edge.
WORN = dict(foot=(0, 0, 1, .25), head=(0, .90, 1, 1), corner1=(0, .26, .3, .89), corner2=(.3, .26, .55, .89), blob1=(.56, .62, 1, .89), blob2=(.56, .26, .80, .61), blob3=(.81, .44, 1, .61), blob4=(.81, .26, 1, .43))
PLANT = leaves.Leaf(plants=(*leaves.CLIMBER, 'bush', 'grass', 'ivy', 'bloom'), form='heart', size=1., low=(40, 54, 20), high=(118, 130, 52), bloom=(176, 34, 104), seed=7)          # Thorn's own leaf: bougainvillea, seven centimetres long
LEAVES = leaves.cells(PLANT); LEAF = {k: (a, 1-d, c, 1-b) for k, (a, b, c, d) in LEAVES.items()}


def cell(rect, uv):
    """Map 0..1 pairs into an atlas rectangle, a hair inside its edge."""
    import numpy as np
    a, b, c, d = rect; e = .004; uv = np.asarray(uv, float)
    return np.stack([a+e+uv[..., 0]*(c-a-2*e), b+e+uv[..., 1]*(d-b-2*e)], -1)
