"""The home in the giant's head: what is added to the exterior's shell (stone.head_piece, HeadHall). Its own frame: +y looks out of the mouth.

A run of spare blocks goes up beside the left wall to the empty eye, the way out over the brow."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import drying  # noqa: E402
import head  # noqa: E402
from stock import ROPE, SEA, STONE, WOOD, beam, block, craft, mesh, rand, tone  # noqa: E402

F = head.FLOOR
N, RISE, GO = 9, .30, .30
X = (-2.50, -1.66)
Y0 = -3.25                                   # the first step's front
TOP = F+N*RISE
DECK = F+.09                                 # the boards the divers laid, and what everything in the room stands on


def frame(M, R):
    """What the divers have put up overhead: two ship's timbers let into the walls on corbels, a pole between them with the good net over it, and pegs by the way in."""
    z = F+3.12
    for y in (-3.2, -4.72):
        craft.member(M, (-2.62, y, z), (2.62, y, z), .20, .24, WOOD, "b2", col=.78, seed=int(-y*10))
        for s in (-1, 1):
            block(M, (*sorted((s*2.70, s*2.36))[:1], y-.17, z-.34), (sorted((s*2.70, s*2.36))[1], y+.17, z-.12), R, np.array([1., .95, .86])*R.uniform(.8, 1.), show="nsewb", mat=SEA, wear=.03)
            beam(M, (s*2.45, y, z-.62), (s*1.86, y, z-.10), .12, .13, R, col=.7)
            craft.turns(M, (s*1.95, y, z-.02), (1, 0, 0), .25, .30, 4, .016, ROPE)
    for x in (-.85, .95):
        craft.turned(M, (x, -5.0, z+.17), (0, 1, 0), [(0, .05), (2.05, .042)], WOOD, "b4", sides=7, col=.8)
        for y in (-3.2, -4.72):
            craft.turns(M, (x, y, z+.16), (1, 0, 0), .12, .13, 3, .012, ROPE)
    # the net: thrown over both poles, hanging slack between them, its floats along one edge
    X, Y = np.linspace(-.85, .95, 9), np.linspace(-4.55, -3.4, 7)
    P = np.array([[[x, y+R.uniform(-.02, .02), z+.16-.52*(1-((x-.05)/.9)**2)*(.8+.2*math.sin(3*y))+R.uniform(-.015, .015)] for x in X] for y in Y])
    for row in [*P, *P.transpose(1, 0, 2)]:
        craft.rope(M, list(row), .009, ROPE, sides=3, tail=False, col=.95)
    for x in X[1:-1:2]:
        i = int(np.argmin(abs(X-x)))
        craft.turned(M, P[-1, i]-(.05, 0, .03), (1, 0, 0), [(0, .02), (.02, .05), (.08, .05), (.10, .02)], WOOD, "b5", sides=7, col=1.1)
    for y, n in ((-.75, 3), (-1.15, 2), (-1.6, 4), (-2.05, 1)):       # pegs driven into the joints, each with its line
        q = np.array([2.62, y, F+2.35])
        craft.turned(M, q, (-1, 0, .25), [(0, .024), (.24, .018)], WOOD, "b6", sides=6)
        for k in range(n):
            w, l = R.uniform(.05, .10), R.uniform(.35, .75)
            x = 2.62-.10-.03*k
            craft.rope(M, [np.array([x, y-w*.2, q[2]+.05]), np.array([x, y-w, q[2]-l*.6]), np.array([x, y, q[2]-l]), np.array([x, y+w, q[2]-l*.6]), np.array([x, y+w*.2, q[2]+.05])], .011, ROPE, sides=4, tail=False, col=R.uniform(.7, 1.))


def boards():
    """Boards of broken boats laid side by side on the cold stone, so two people can sleep dry; their ends go in under the wall's foot."""
    M, R = mesh.Mesh(), rand("ysan head boards")
    x = -2.44
    k = 0
    while x < 2.44-.05:
        w = min(R.uniform(.24, .36), 2.44-x)
        w = 2.44-x if 2.44-x-w < .2 else w
        edge = .22 if x < -2.2 or x+w > 2.2 else 0
        a, b = -5.06+edge, -.34
        cut = R.uniform(-3.6, -1.8)
        for y0, y1 in ((a, cut-.004), (cut+.004, b)):
            craft.member(M, (x+w/2, y0, DECK-.03), (x+w/2, y1, DECK-.03), w-.012, .06, WOOD, f"b{k % 7}", arris=.008, col=np.array(R.choice([(1., .93, .82), (.86, .84, .80), (.74, .60, .46), (1., .80, .60), (.62, .60, .56)]))*R.uniform(.8, 1.15), seed=k)       # boards of more than one boat
            k += 1
        x += w
    for x0, x1, k in ((-2.62, .35, 5), (.36, 2.62, 2)):       # a spar in two lengths under the ends by the mouth: they stood over a black gap
        craft.member(M, (x0, -.36, DECK-.17), (x1, -.36, DECK-.17), .20, .22, WOOD, f"b{k}", arris=.02, col=np.array((.74, .60, .46))*(1. if k == 5 else .86), seed=90+k)
    frame(M, R)
    drying.hang(M, np.random.default_rng(25))
    M.solid((0, -2.7, DECK-.1), (5., 4.8, .2))
    return M


def steps():
    M, R = mesh.Mesh(), rand("ysan steps to the eye")
    for i in range(N):       # each block lies on the last, squared for the giant and never set in it; every third runs through as a bed for the next
        y0, z = Y0+i*GO, F+(i+1)*RISE
        y1 = y0+GO+.06 if i < N-1 else -.12
        x1 = X[1]+R.uniform(-.05, .05)
        new = i in (1, 4, 5)
        block(M, (X[0], y0, z-RISE+.004), (x1, y1, z), R, R.uniform(1.5, 1.7) if new else R.uniform(1.25, 1.5), wear=.035, show="tse", mat=SEA)       # the later ones are only a little cleaner: clean pale stone looked unfinished here
    for y0, y1, z0, z1 in ((Y0+2*GO, -.12, F, F+2*RISE), (Y0+4*GO, -.12, F+2*RISE, F+4*RISE), (Y0+6*GO, -.12, F+4*RISE, F+6*RISE), (Y0+8*GO, -.12, F+6*RISE, F+8*RISE)):       # the body of the pile under them
        y = y0
        while y < y1-.02:
            w = min(R.uniform(.55, .95), y1-y)
            w = y1-y if y1-y-w < .35 else w
            block(M, (X[0], y+.004, z0+.004), (X[1]-.03+R.uniform(-.03, .03), y+w-.004, z1), R, tone(R, .75, .95) if R.random() < .0 else R.uniform(1.2, 1.45), wear=.035, show="en", mat=SEA)
            y += w
    M.hull([(x, y, z) for x in X for y, z in ((Y0-.05, F+.02), (Y0+N*GO-.3, TOP), (-.12, TOP), (-.12, F), (Y0-.05, F-.1))])
    return M


if __name__ == "__main__":
    print(steps().count, boards().count)
