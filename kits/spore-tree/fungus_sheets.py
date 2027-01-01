"""The sheets of the spore tree, by the names it wears. The painters are the library's: kits/core/sheets/root.py."""
from sheets import root


def flesh():
    """Pale flesh in long threads that flow up the stem, split and lifted in slivers, bruised brown in its clefts."""
    return root.sinew(2048, 2., 101, ((134, 122, 98), (196, 186, 160), (226, 219, 198)), 0., 0., .34, 9)


def gill():
    """The leaves that hang under a cap: threads that run down them, part and join, thin between."""
    C, h, s, m = root.sinew(1024, 1., 131, ((70, 82, 84), (136, 148, 144), (206, 216, 208)), 0., .1, .18, 15)
    return C.transpose(1, 0, 2).copy(), h.T.copy()*.6, s.T.copy(), m


MADE = dict(SpoFlesh=flesh, SpoCap=root.cap, SpoGlow=lambda: root.glow(1024, light=.16), SpoVein=lambda: root.membrane(skin=((58, 66, 66), (116, 126, 121)), vein=(172, 184, 176), stems=26, fine=.5), SpoThread=lambda: root.sinew(512, 1., 7, ((158, 152, 134), (200, 196, 178), (226, 222, 206)), 0.), SpoGill=gill)
