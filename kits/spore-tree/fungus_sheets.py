"""The sheets of the spore tree, by the names it wears. The painters are the library's: kits/core/sheets/root.py."""
from sheets import root


def flesh():
    """Pale flesh in long threads that flow up the stem, split and lifted in slivers, bruised brown in its clefts."""
    return root.sinew(2048, 2., 101, ((104, 90, 68), (194, 182, 154), (230, 222, 200)), 0., 0., .5, 9)


def gill():
    """The leaves that hang under a cap: threads that run down them, part and join, thin between."""
    C, h, s, m = root.sinew(1024, 1., 131, ((70, 82, 84), (136, 148, 144), (206, 216, 208)), 0., .1, .18, 15)
    return C.transpose(1, 0, 2).copy(), h.T.copy()*.6, s.T.copy(), m


MADE = dict(SpoFlesh=flesh, SpoCap=root.cap, SpoGlow=root.glow, SpoGill=gill)
