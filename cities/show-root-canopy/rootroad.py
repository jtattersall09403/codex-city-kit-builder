"""Scene 2, the tapped root: a root of the Hist rears out of an undercut bank, furred with taps; between its feet a round road runs down inside it."""
import math

import numpy as np

from place import Place, rk
import decks
import lodge
import road
import roots
import sap
from lite import mesh, wares, works
from village import far, mid, recentre

S = math.pi/2


def ground(x, y):
    """A river in front, a bank as high as a house behind it, cut away where the root came out."""
    b = 7.2+1.4*np.sin(x*.11)+.6*np.sin(x*.29+1)-3.2*np.exp(-(x/5.5)**4)          # where the bank's foot runs
    k = np.clip((y-b+4.4)/5.2, 0, 1)
    k = k*k*(3-2*k)
    top = 4.9+.5*np.sin(x*.17+1)*np.sin(y*.13)
    shelf = .55+.12*np.sin(x*.4)*np.sin(y*.5)
    d = np.clip((y+9+2.2*np.sin(x*.09+.6))/4.5, 0, 1)
    z = -1.6+(shelf+1.6)*d*d*(3-2*d)
    z = z+(top-shelf)*k*(y > -8)
    m = np.exp(-((x/2.3)**4+((y-4.4)/4.)**4))          # the way in is trodden level
    return z*(1-m)+.55*m


def outside():
    P = Place("tapped-root", (220, 0), ground)
    g = P.g
    # the root that rears up over the river: its head blunt and dead, its foot in the bank
    M = mesh.Mesh()
    L = [(-9.5, 13, -1.5), (-8.0, 9.4, 3.2), (-6.6, 4.8, 7.4), (-4.6, .2, 9.0), (-1.4, -4.4, 8.2), (2.2, -7.2, 7.6)]
    C, R = roots.great(M, L, [2.7, 2.6, 2.3, 2.0, 1.85, 1.35], rk.DEAD, sides=24, plies=3, twist=.16, strands=9, seed=4, ends=(False, True), moss=.25)
    f = rk.unit(np.gradient(C, axis=0))
    n = len(C)

    def face(u, v):
        i = (.42+.57*u)*(n-1)
        k = int(min(i, n-2))
        c, r, t = C[k]+(C[k+1]-C[k])*(i-k), R[k]+(R[k+1]-R[k])*(i-k), f[k]
        s = rk.unit(np.cross(t, (0, 0, 1.)))
        b = np.cross(s, t)
        a = math.radians(-175+350*v)-S
        o = s*math.cos(a)+b*math.sin(a)
        return c+o*r*.99, o
    sap.taps(M, face, 150, 5, .30)
    g_ = rk.rng(8)
    sap.drips(M, [face(g_.uniform(.3, 1), g_.uniform(.4, .6))[0] for i in range(9)], 3, 1.1, .05)
    P.put("Rearing", 0, 0, 0, 0, "the root that rears out of the bank, furred with taps", M, True)
    # two more that hold the bank up, and what runs over the shelf
    M = mesh.Mesh()
    roots.great(M, [(10, 14, 2.), (8.8, 9.0, 5.6), (7.4, 5.4, 4.0), (6.6, 2.6, .9), (6.4, -1.2, .3), (7.2, -6., -1.6)], [1.5, 1.35, 1.15, 1.0, .8, .5], rk.DEAD, seed=9, strands=6, moss=.4)
    roots.great(M, [(3.8, 12, 4.2), (3.4, 8.0, 4.6), (4.6, 5.0, 2.6), (4.0, 2.4, .5), (2.8, -1.5, -.4)], [.7, .66, .6, .5, .3], rk.DEAD, seed=10, strands=3, sides=12)
    roots.great(M, [(-4.5, 12, 4.4), (-3.9, 7.8, 4.8), (-3.5, 5.0, 2.9), (-4.2, 2.0, .5), (-6.4, -1.8, -.4)], [.8, .72, .62, .5, .32], rk.DEAD, seed=12, strands=3, sides=12)
    P.put("Bracing", 0, 0, 0, 0, "roots that hold the bank", M, True)
    m = road.mouth(3, rk.DEAD)
    P.put("RoadMouth", 0, 4.0, .55, 0, "the mouth of the road inside the root", m.M)
    P.door("RootRoad", dict(at=(0, 4.0, .55), angle=-S, w=2.6, h=2.6), what="the dark between the roots", leaf=None)
    # the gatherers' yard
    for i, (x, y, a, row) in enumerate(((9.6, -1.6, .35, "amber"), (12.6, 3.4, 1.2, "straw"))):
        P.put(f"HideShelter{i}", x, y, None, a, "a shelter of laced hide", works.canopy(3.4, 2.8, rk.DYES, row, rk.WOOD, rk.FIBRE, posts="pole", hem="raw", seed=6+i))
    from village import hearth, lamp_arm
    P.put("Hearth", 6.6, -4.4, None, .6, "a ring of clay and root for the fire", hearth())
    P.fire("yard", "cook", (6.6, -4.4, float(g(6.6, -4.4))+.13), .8)
    for i, (x, y, z, q) in enumerate(((2.3, 2.6, 2.75, 2.4), (-9.0, -2.6, 2.9, .5), (14.2, .6, 3.0, 2.6))):
        P.put("LampArm", x, y, z, q, "a bent withy for a lamp", lamp_arm() if i == 0 else None)
        P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    J = [wares.jar(rk.GOODS, "ware0", .86, .28, lid=rk.WOOD, seed=1), wares.jar(rk.GOODS, "ware1", .62, .25, seed=2)]
    for i, (x, y, k) in enumerate(((11.0, -2.4, 0), (11.55, -2.0, 1), (10.4, -2.7, 1), (2.9, -3.2, 0), (3.5, -3.5, 1), (13.2, 3.9, 0))):
        P.put(f"SapJar{k}", x, y, None, i*1.1, "a jar for sap", J[k] if f"SapJar{k}" not in P.P else None)
    P.put("Trough", -2.2, -4.6, None, .5, "a trough under the head of the root, half full", trough())
    P.put("Jetty", 5.2, -9.4, 0, -S, "the gatherers' landing", works.jetty([(0, 0), (6., 0)], 2., rk.WOOD, rk.FIBRE, z=.7, start=True, seed=7))
    P.put("Boat", 8.0, -14.6, -.1, 1.3, "a gatherers' boat", works.boat(4.6, 1.25, .48, rk.WOOD, "lapped", rk.FIBRE, seed=6))
    for i in range(5):
        x, y = 15.5+i*1.15, -3.4+.6*math.sin(i*2)
        P.put(f"Stake{i%3}", x, y, None, i, "a grave-stake", lodge.stake((2.0, 2.7, 3.3)[i % 3], 20+i) if i < 3 else None)
    far(P, ((-16, 17, .2), (16, 18, 1.3), (-1, 24, 2.8), (-28, 12, 4), (30, 14, .8), (24, -2, 2.0), (-20, -3, 5)))
    P.start = (5.2, -10.6, .7, 340)
    return P


def trough():
    M = mesh.Mesh()
    roots.great(M, [(-1.5, 0, .22), (0, 0, .20), (1.5, 0, .24)], [.36, .40, .34], rk.DEAD, sides=12, plies=1, n=6, strands=0, ends=(True, True), moss=0, solid=False)
    sap.pool(M, np.array([(1.25*math.cos(a), .25*math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]]), .60)
    M.solid((0, 0, .3), (3., .75, .6))
    return M
