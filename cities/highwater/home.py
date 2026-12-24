"""The boat on leaf 3, the player's first home. The boat itself is held; what is given here is its own metres (x along the keel to the bow) and where things go in it."""
import math

import numpy as np

import plan

# in the boat's own metres: x to the bow, y to its left, z over its keel; the turn is the boat's
BED, CHEST, LANTERN = (-1.55, .10, .52), (.55, .0, .50), (-.62, .34, 1.62)


def on(p):
    x, y, z, a = plan.BOAT
    c, s = math.cos(a), math.sin(a)
    return x+c*p[0]-s*p[1], y+s*p[0]+c*p[1], z+p[2]


def spots(face):
    a = plan.BOAT[3]
    return [("home.bed", "bed", *on(BED), a+math.pi/2, "the player's bunk under the tilt, head to the stern"),
            ("home.chest", "container", *on(CHEST), a+math.pi/2, "the player's chest, amidships, before the mast"),
            ("home.lantern", "light", *on(LANTERN), a, "a lantern hung from the tilt's front hoop")]
