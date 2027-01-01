"""This kit's earth: lite/clay.py with its own sheets."""
from lite import clay as _clay
from lite.clay import *  # noqa: F401,F403
from lite.clay import _line, _sides  # noqa: F401
from stock import MARKS


class Clay(_clay.Clay):
    courses, stain, cells, hollows, seams = {'RcBrick', 'RcDunmer', 'RcWhite', 'RcCoats'}, 'RcMarks', MARKS, .62, .72
    ragged_edge = 'RcEdges', .11, {k: (1-(i+.03)/8, 1-(i+.97)/8) if i else None for i, k in enumerate(('RcTrodden', 'RcSlip', 'RcOchre', 'RcGlaze', 'RcRed', 'RcCoil'))}          # a floor meets its wall in the dirt of the corner, with no edge
