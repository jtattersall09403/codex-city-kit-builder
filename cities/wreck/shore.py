"""What Ysan's people leave on the shore above her: driftwood stakes hung with knotted cords, one cord for each lost sailor.

Held pieces tried: the rope lines of the Baan Malur docks and the Ashlander post with its rope are rails; no held piece is a knotted
cord, and none is a stake of them.
"""
import math
import numpy as np
from lite import craft
from lite.mesh import Mesh
from cargo import HULL, SACK


def stake(seed, high, cords):
    g = np.random.default_rng(seed); m = Mesh(); lean = g.uniform(-.12, .12, 2); top = np.array([lean[0]*high, lean[1]*high, high]); mid = top*.55+[g.uniform(-.06, .06), g.uniform(-.06, .06), 0]
    craft.bent(m, [(0, 0, -.5), mid, top], .13, .12, HULL, 'beam1', arris=.02, seed=seed, taper=.7)
    a = g.uniform(0, 6.28); arm = np.array([math.cos(a), math.sin(a), .25])*.55; p = top*.86; craft.bent(m, [p-arm*.5, p, p+arm], .06, .055, HULL, 'edge', arris=.01, seed=seed+1, taper=.6)
    for t in np.linspace(0, 6.28, 9)[:-1][:3]: craft.rope(m, [p+[.09*math.cos(q), .09*math.sin(q), .05*math.sin(q+t)] for q in np.linspace(0, 6.28, 8)], .012, SACK, 'rope', 4, tail=False)
    for i in range(cords):
        s = -.45+1.4*(i+.5)/cords; q = p+arm*s*1.0; l = g.uniform(.45, .95); sw = g.normal(0, .03, 2); k = 5; line = [q+[sw[0]*t, sw[1]*t, -l*t] for t in np.linspace(0, 1, k)]
        craft.rope(m, line, .009, SACK, 'rope', 4)
        for t in np.arange(.28, .95, g.uniform(.17, .24)): c = q+[sw[0]*t, sw[1]*t, -l*t]; craft.turned(m, c-[0, 0, .022], (0, 0, 1), [(0, .006), (.012, .022), (.032, .022), (.044, .006)], SACK, 'braid', 6)
    m.hull([(x*.07+lean[0]*z, y*.07+lean[1]*z, z) for z in (-.4, high) for x in (-1, 1) for y in (-1, 1)]); return m


def pieces(): return dict(CordStake1=stake(4, 1.75, 7), CordStake2=stake(9, 1.35, 4), CordStake3=stake(15, 1.05, 3))
