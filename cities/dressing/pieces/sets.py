"""Fixed sets: what a trade hangs on its wall and nobody carries off."""
import numpy as np
from register import shape


def pegrail(k, W, z, h=.09, pegs=4, L=.07, t=.022, inset=.09, board=None):
    """A rail on a wall with pegs in it; gives the place where each peg holds."""
    if k.arg:
        k.round([(-W/2, -.021, z), (0, -.022, z+.003), (W/2, -.021, z)], .021, 'beam1', 7); 
        for x in (-W/2+.05, W/2-.05): k.tie((x, -.021, z), (1, 0, 0), .040, .040, 4, .0045)
        y = -.038
    elif k.poo: k.board(-W/2, W/2-.015, -t, 0, z-h/2, z+h/2-.006, 'board1'); y = -t
    else:
        k.board(-W/2, W/2, -t, 0, z-h/2, z+h/2, board); y = -t
        if k.imp: k.board(-W/2+.004, W/2-.004, -t-.006, -t+.002, z+h/2-.022, z+h/2-.006)
        for x in (-W/2+.03, W/2-.03): k.pin((x, y, z), (0, -1, 0), .007 if k.imp else .010)
    X = np.linspace(-W/2+inset, W/2-inset, pegs)
    return [k.hook((x, y, z-.004), (0, -1, 0), L, .0085) for x in X]


@shape('rope coils on a rail', 'RopeRail', 'hung', (.95, .17, .66), tried='the held rope coil lies on the floor and is one coil; no rail of rope is held', rooms='a rope seller, a boat builder, a ship\'s store, a quay shed', hang=1.05, stand=False)
def _(k):
    P = pegrail(k, .95, .585, pegs=4, L=.095); cols = [(1., .98, .92), (.80, .74, .62), (1., .95, .85), (.66, .60, .52)]
    for i, (p, R, r, n) in enumerate(zip(P, (.095, .125, .075, .11), (.0085, .011, .006, .009), (3, 3, 4, 3))):
        k.coil((p[0], p[1]+.012, p[2]-.004), (0, -1, 0), R, r, cols[(i+len(k.make+k.make[0])*0+ord(k.make[0])) % 4], n, seg=9)
        q = np.array(p)+(R*.45, -.004, -R*2.0); k.rope([q+(0, .006, .05), q, q+(.012, -.006, -.05), q+(.004, .0, -.115)], r, cols[(i+ord(k.make[0])) % 4], 4)
