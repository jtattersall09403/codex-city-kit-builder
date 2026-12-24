"""The home in the giant's head: what is added to the exterior's shell (stone.head_piece, HeadHall). Its own frame: +y looks out of the mouth.

A run of spare blocks goes up beside the left wall to the empty eye, the way out over the brow."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import head  # noqa: E402
from stock import SEA, STONE, block, mesh, rand, tone  # noqa: E402

F = head.FLOOR
N, RISE, GO = 9, .30, .30
X = (-2.50, -1.66)
Y0 = -3.25                                   # the first step's front
TOP = F+N*RISE


def steps():
    M, R = mesh.Mesh(), rand("ysan steps to the eye")
    for i in range(N):       # each block lies on the last, squared for the giant and never set in it; every third runs through as a bed for the next
        y0, z = Y0+i*GO, F+(i+1)*RISE
        y1 = y0+GO+.06 if i < N-1 else -.12
        x1 = X[1]+R.uniform(-.05, .05)
        new = i in (1, 4, 5)
        block(M, (X[0], y0, z-RISE+.004), (x1, y1, z), R, tone(R, .80, .98) if new else R.uniform(1.25, 1.5), wear=.035, show="tse", mat=STONE if new else SEA)
    for y0, y1, z0, z1 in ((Y0+2*GO, -.12, F, F+2*RISE), (Y0+4*GO, -.12, F+2*RISE, F+4*RISE), (Y0+6*GO, -.12, F+4*RISE, F+6*RISE), (Y0+8*GO, -.12, F+6*RISE, F+8*RISE)):       # the body of the pile under them
        y = y0
        while y < y1-.02:
            w = min(R.uniform(.55, .95), y1-y)
            w = y1-y if y1-y-w < .35 else w
            block(M, (X[0], y+.004, z0+.004), (X[1]-.03+R.uniform(-.03, .03), y+w-.004, z1), R, tone(R, .75, .95) if R.random() < .35 else R.uniform(1.2, 1.45), wear=.035, show="en", mat=STONE if R.random() < .3 else SEA)
            y += w
    M.hull([(x, y, z) for x in X for y, z in ((Y0-.05, F+.02), (Y0+N*GO-.3, TOP), (-.12, TOP), (-.12, F), (Y0-.05, F-.1))])
    return M


if __name__ == "__main__":
    print(steps().count)
