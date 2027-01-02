"""Who builds: a people's set over the shared parts. A people is its stocks, its tones over them, its colours and its habits.

    from folk import three_waters
    P = three_waters(fibre=..., wood=..., skin=..., ...)        # the stocks are the caller's own sheets (docs/solved-materials.md)

Tones are vertex colours over the sheet: `new` is this year's reed, `old` last year's, `rot` what has begun to go. `P.age(k)` runs 0 new to 1 rotten.
"""
from dataclasses import dataclass

import numpy as np


def srgb(*c):
    """A colour by its everyday numbers, as the light the sheets are multiplied by."""
    c = np.asarray(c, float)/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


@dataclass
class Folk:
    name: str
    fibre: object
    wood: object
    skin: object                                # hide, bone, horn and shell on one sheet (sheets/hide.py)
    lit: str                                    # hide panels that glow (sheets/hide.py panels)
    earth: str
    turf: str
    metal: object
    pane: str
    glass: object
    cloth: object
    goods: object
    roots: str
    soft: str = ""                              # wool blankets, plait and a skin on one sheet (sheets/soft.py)
    straw: str = ""                             # loose straw and dust, cut out, for a floor (sheets/strewn.py)
    painted: str = ""                           # painted friezes and carved faces on one sheet (sheets/painted.py)
    hung: str = ""                              # fish, joints and herbs, cut out (sheets/hung.py)
    wicker: str = ""                            # withies woven on stakes, 1.2 m a sheet (sheets/root.py wicker)
    weave: object = None                        # sacking, linen and wool by the yard, dyed by vertex colour (sheets/weave.py)
    ember: object = None                        # coals, ash and char (sheets/embers.py)
    river: str = ""                             # the skin of a river stone (sheets/wild.py river_stone)
    beast: str = ""                             # the carved skull, jaw and back bones (carve.py beast)
    vellum: str = ""                            # small skins written on and painted (sheets/vellum.py)
    boards: object = None                       # old paint on boards, white, toned by the vertex (sheets/wood.py painted)
    lit2: str = ""                              # the other four panels, where `lit` holds four tall ones
    pelt: object = None                         # long hair on a skin, for what lies on a bed (sheets/pelt.py)
    tide: object = None                         # what the water leaves on wood that stands in it, for lite/tideline.py (sheets/tide.py)
    net: object = None                          # knotted twine, for lite/netting.py (sheets/net.py fine)
    faces: str = ""                             # the riders' six carved faces (carve.py faces)
    bone: object = None                         # a great beast's bone, two metres a sheet (sheets/beast.py old_bone)
    mud: str = ""                               # trodden marsh mud (sheets/root.py mud), 2.4 m a sheet
    new: tuple = (1., 1., 1.)
    old: tuple = (.66, .69, .76)
    rot: tuple = (.30, .32, .34)
    paints: tuple = ()                          # what they paint with, as tones over pale hide; none for a people who do not paint
    finial: str = "tuft"                        # how a round roof ends: tuft, quill, bone, cap
    rib: str = "reed"                           # what holds the skin up: reed (bundles), pole, bone
    door: str = "mat"                           # mat, hide or painted

    def age(self, k):
        k = float(np.clip(k, 0, 1))**1.35*2                      # a year's reed keeps its gold for most of it
        a, b, t = (self.new, self.old, k) if k <= 1 else (self.old, self.rot, k-1)
        return np.asarray(a)*(1-t)+np.asarray(b)*t


def three_waters(**k):
    """Straw gold when new, grey when old; bundled reed for every frame; a tuft tied at the top of a roof."""
    return Folk("three-waters", **k)


def agaceph(**k):
    """Every colour, in flat planes with a dark line between them; thin timber; a quill at the top."""
    return Folk("agaceph", **k, new=(.92, .90, .86), old=(.62, .64, .70), finial="quill", rib="pole", door="painted",
                paints=tuple(map(tuple, (srgb(196, 62, 44), srgb(46, 128, 132), srgb(232, 172, 62), srgb(110, 66, 128), srgb(52, 74, 122), srgb(228, 214, 184), srgb(44, 38, 40)))))


def tumnatu(**k):
    """The colour of the reeds and bones round it: nothing new, nothing bright."""
    return Folk("tumnatu", **k, new=(.70, .74, .72), old=(.48, .52, .52), rot=(.26, .28, .26), finial="bone", rib="bone", door="hide")


def lantern_keepers(**k):
    """The pilots' people of the Topal waters: bent cane, amber hide, salvaged brass."""
    return Folk("lantern-keepers", **k, new=(.92, .90, .84), old=(.60, .62, .66), finial="cap", rib="pole", door="boards")
