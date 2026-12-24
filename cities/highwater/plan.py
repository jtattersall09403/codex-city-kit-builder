"""Where everything stands at Highwater. Metres from the place's anchor, x east, y north, z over the water.

    python cities/highwater/plan.py        # draft/refs.jsonl and the rest; reads draft/heights.json

Every model of the leaves is made where it stands, so its place in the world is the anchor plus its own middle and its turn is 0.
"""
import json
import math

import numpy as np

from stock import HERE

ANCHOR = (-112000., 166185.)
U = 70.
SECTION = "Highwater"


def heights():
    return json.loads((HERE/"draft"/"heights.json").read_text())


_G = heights()
_Z = np.array(_G["z"], float)


def ground(x, y):
    i, j = (x-_G["x0"])/_G["step"], (y-_G["y0"])/_G["step"]
    a, b = int(i), int(j)
    f, g, z = i-a, j-b, _Z
    return float(z[b][a]*(1-f)*(1-g)+z[b][a+1]*f*(1-g)+z[b+1][a]*(1-f)*g+z[b+1][a+1]*f*g)


def land():
    """The ground as triangles."""
    X, Y = np.meshgrid(_G["x0"]+np.arange(_Z.shape[1])*_G["step"], _G["y0"]+np.arange(_Z.shape[0])*_G["step"])
    Q = np.stack([X, Y, _Z], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])


def world(x, y, z):
    return [round(ANCHOR[0]+U*x, 1), round(ANCHOR[1]+U*y, 1), round(U*z, 1)]


def site():
    """piece, x, y, turn, z, what it is. The leaves and their stalks are made in the place's own metres."""
    import leaves
    out = [(f"Leaf{n}", 0., 0., 0., 0., w) for n, w in WHAT.items()]+[(f"Stalk{n}", 0., 0., 0., 0., f"the stalk of the {ORDER[n]} leaf") for n in WHAT]
    x, y, z = FLOWER
    out.append(("Flower", x, y, 0., z, "the dried flower, the wardens' home"))
    return out


ORDER = ("", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth")
WHAT = {1: "the first leaf, the wardens'", 2: "the second leaf, the way up", 3: "the third leaf, with the boat", 4: "the fourth leaf, at the bank", 5: "the fifth leaf", 6: "the sixth leaf", 7: "the seventh leaf", 8: "the eighth leaf", 9: "the ninth leaf, the broken one"}
FLOWER = (-50.2, -17.8, 6.4)
BOAT = (-18.6, -16.2, 6.55, math.radians(12))      # its middle, its keel on the leaf, its bow
