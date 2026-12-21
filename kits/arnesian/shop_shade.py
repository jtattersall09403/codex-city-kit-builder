"""Privacy fitting at a screen socket. Local origin on the wall at pole height.

The street side faces -Y. The projecting sill lies 220 mm plus the clear
height below this datum. Sill shoulders extend at most 110 mm each side.
Dimensions apply at unit scale. Provide 470 mm of wall at either side.
"""
from dataclasses import dataclass
from math import isfinite

import screens


@dataclass(frozen=True)
class Fit:
    opening: float = 1.32
    height: float = 1.05
    trim: str = 'cedar'

    def __post_init__(self):
        if not (.85 <= self.opening <= 1.37 and .77 <= self.height <= 1.74):
            raise ValueError('Opening outside the supported width or height')
        if self.trim not in ('cedar','oak','redcedar'):
            raise ValueError('Specify cedar, oak or redcedar')

    @property
    def width(self):
        # The spindle tassel must clear the outer edge of the stone sill.
        return self.opening+.48

    @property
    def drop(self):
        # Keep the full roll above the counter with 30 mm nominal clearance.
        return self.height+.11

    @property
    def sill(self):
        return -.22-self.height


def stops(f, fit=Fit()):
    """Stepped rear stops seal oblique views behind the free-hanging roll."""
    w, z = fit.opening, fit.sill
    # The lower rail beds into the sill. Ends house into the jambs. A wider
    # heel fits the rear seat while preserving the full cord envelope.
    def board(x, y, bottom, top, width, depth):
        f.box(fit.trim,x,y,(bottom+top)/2,width,depth,top-bottom,.009,
              hit=True,exposed='crosscut')
    board(0,-.026,z-.016,z+.188,w+.134,.146)
    board(0,-.021,-.249,-.146,w+.098,.114)
    for sign in (-1,1):
        board(sign*(w/2+.009),-.027,z+.17,-.237,.09,.119)
    f.socket('lowerSeat',0,-.026,z)


def shade(f, fit=Fit(), *, seed=17, wear=.7):
    """Static privacy setting. The sales position uses separate open stock."""
    if not isfinite(seed) or not 0 <= wear <= 1:
        raise ValueError('Invalid screen seed or wear')
    screens.blind(f,fit.width,fit.drop,seed=seed,wear=wear)
    stops(f,fit)
