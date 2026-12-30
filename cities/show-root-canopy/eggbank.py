"""Scene 3, the egg bank: a root of Helstrom's Hist humps over black water with a woven room under it, and on the far bank the Sedge-Wardens camp by their young Hist. Two peoples side by side."""
import math

import numpy as np

from place import Place, rk
import decks
import lodge
import road
import roots
import sap
from lite import mesh, wares, works
from village import far, hearth, lamp_arm, mid, recentre

S = math.pi/2


def ground(x, y):
    """West the root's bank, east the Wardens' low fen, a channel between."""
    w = 1.15+1.9*np.clip((y-6)/7, 0, 1)**2*(3-2*np.clip((y-6)/7, 0, 1))
    c = np.abs(x+1.2+1.8*np.sin(y*.12))
    k = np.clip((c-3.6)/3.4, 0, 1)
    k = k*k*(3-2*k)
    side = np.where(x < -1.2, w, .62+.10*np.sin(x*.5)*np.sin(y*.4))
    front = np.clip((y+17+1.5*np.sin(x*.2))/5, 0, 1)
    z = -1.6+(side+1.6)*k*front*front*(3-2*front)
    m = np.exp(-(((x+14.6)/3.0)**6+((y-9.2)/3.8)**6))          # the way to the eggs is trodden level
    return z*(1-m)+1.15*m


def outside():
    P = Place("egg-bank", (0, 220), ground)
    g = P.g
    a, top = roots.arch(15.5, 5.0, .95, seed=3, wide=1.3)
    P.put("Arch", -1.2, -2.0, .55, .08, "the root's great hump, steps pared along its back", a, True)
    M = mesh.Mesh()          # it goes under and comes up again, and so into the bank
    roots.great(M, [(6.0, -1.0, -1.6), (8.6, .2, .4), (11.2, 1.0, 1.0), (13.8, .8, .2), (16.4, 0, -1.2)], [.95, .95, .85, .7, .5], seed=6, strands=5)
    roots.great(M, [(-8.6, -2.6, -1.2), (-10.4, -1.6, 1.2), (-12.2, 1.6, 2.4), (-13.2, 5.4, 2.6), (-13.6, 9.0, 1.8), (-13.8, 13., .5)], [1.1, 1.15, 1.2, 1.15, 1.1, 1.0], seed=7, strands=6)
    roots.great(M, [(-17.5, 1.5, -.6), (-17.0, 4.5, 1.4), (-16.0, 8.0, 3.6), (-15.6, 11.5, 3.0)], [.5, .5, .5, .45], seed=8, strands=2, sides=10)
    P.put("Runs", 0, 0, 0, 0, "the same root, going under and coming up", M, True)
    # the egg-minders' woven room, leaning into the root where it lands
    from rooms import minder_ball
    b = minder_ball()
    z = float(g(-9.6, -7.4))
    P.put("MinderBall", -9.6, -7.4, z+.10, .35, "the egg-minders' woven room, let into the bank", b.outside(rope=None), True)
    P.put("MinderRoots", -9.6, -7.4, z, .35, "living roots that hold it down", roots.cage(3.25, 3.75, (-S,), 11, seed=8, thick=.17, weave=1, way=1.9), True)
    c, q = math.cos(.35), math.sin(.35)
    P.door("MinderLodge", dict(at=(0, -b.prof(b.fz)-.05, z+.10), angle=-S, w=1.15, h=1.95), -9.6, -7.4, .35, "the round mouth of the woven room, a hide drawn aside", leaf=None)
    m = road.mouth(5)
    x, y = -14.6, 8.4
    P.put("GalleryMouth", x, y, 1.15, 0, "where the rootlets part: the way to the eggs", m.M)
    P.door("EggGallery", dict(at=(x, y, 1.15), angle=-S, w=2.6, h=2.6), what="the dark between the rootlets", leaf=None)
    # the Wardens: a long lodge, a pen of cane round the young Hist
    l = lodge.Lodge(5.6, 8.2, 3.8, seed=2)
    P.put("WardenLodge", 14.5, 9.5, None, -.28, "the Sedge-Wardens' long lodge", l.outside(), True)
    P.door("SedgeLodge", dict(at=(0, -2.85, .05+float(g(14.5, 9.5))), angle=-S, w=1.3, h=2.1), 14.5, 9.5, -.28, "the lodge's door, a hide hung in a hoop of poles", leaf=None)
    hx, hy = 15.5, -7.5
    A = np.linspace(-S+2*math.pi*.09-.9, -S+2*math.pi*.91-.9, 10)+math.pi*.0
    for i, (u, v) in enumerate(zip(A, A[1:])):
        p, r = np.array([hx+6.2*math.cos(u), hy+6.2*math.sin(u)]), np.array([hx+6.2*math.cos(v), hy+6.2*math.sin(v)])
        z0, z1 = float(g(*p)), float(g(*r))
        c = (p+r)/2
        P.put(f"Fence{i%3}", *c, float(g(*c)), math.atan2(*(r-p)[::-1]), "the woven fence round the young Hist", lodge.screen((-np.hypot(*(r-p))/2, 0, 0), (np.hypot(*(r-p))/2, 0, 0), 1.75, 30+i) if i < 3 else None)
    cage = roots.cage(3.4, 1.35, n=9, ways=(-2.2,), thick=.16, weave=0, seed=5) if False else None
    M = mesh.Mesh()
    sap.pool(M, sap.blob(0, 0, 2.3, 4, 1.15), .03)
    for i in range(9):
        a0 = i*.698+.2
        d = np.array([math.cos(a0), math.sin(a0), 0])
        rk.tube(M, rk.spline([d*.5+(0, 0, .5), d*1.5+(0, 0, .22), d*2.5+(0, 0, .16), d*3.4-(0, 0, .2)], 9), [.22, .17, .12, .06], 6, rk.STRAND, rk.LIVE*.9, tip=False)
    P.put("HistPool", hx, hy, None, 0, "the pool of sap round the Hist's foot", M)
    P.hist.append(dict(at=(hx, hy, float(g(hx, hy))), r=1.6, high=9., what="a young living Hist"))
    # between them
    a_, b_ = np.array([7.3, -10.2, .72]), np.array([-6.3, -11.2, 1.22])
    P.put("FenBridge", *mid(a_, b_), 0, 0, "a low bridge of planks and rope", recentre(decks.bridge(a_, b_, seed=8, sag=.45), mid(a_, b_)))
    P.put("NotchedLog", -11.4, .4, None, 0, "a notched log up to the root's back", decks.notched((1.6, -1.6, 0), (-.3, .6, 2.35)))
    P.put("Hearth", 7.8, 3.6, None, .3, "a ring of clay and root for the fire", hearth())
    P.fire("camp", "cook", (7.8, 3.6, float(g(7.8, 3.6))+.13), .8)
    for i, (x, y) in enumerate(((-18.5, -4), (-20.3, -2.2), (-19.2, .4), (-21.6, 1.4), (-22.3, -4.6), (-17.8, -7.4))):
        P.put(f"Stake{i%3}", x, y, None, i*1.3, "a grave-stake", lodge.stake((2.2, 2.9, 4.6)[i % 3], 40+i) if i < 3 else None)
    for i, (x, y, z, q) in enumerate(((-6.6, -9.6, 3.3, 2.9), (10.2, 5.2, 2.7, .6), (-12.4, 7.2, 3.5, 2.9), (9.6, -10.4, 2.7, .9))):
        P.put("LampArm", x, y, z, q, "a bent withy for a lamp", lamp_arm() if i == 0 else None)
        P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    P.put("WeaveScreen", 10.4, .6, None, .9, "a work screen, half woven", works.screen(2.2, 1.75, rk.FIBRE, rk.WOOD, "weave", broken=.02, seed=4))
    P.put("CaneScreen", 9.2, 12.4, None, 1.7, "a drying screen of cane", works.screen(2.2, 1.75, rk.FIBRE, rk.WOOD, "cane", loose=.1, broken=.05, seed=5))
    P.put("Boat", -.6, -9.0, -.1, 1.45, "a reed-cutter's boat", works.boat(4.4, 1.15, .45, rk.WOOD, "lapped", rk.FIBRE, seed=9))
    far(P, ((-25, 12, .2), (25, 18, 1.3), (3, 25, 2.8), (-9, 24, 4), (28, 2, .8), (-29, -6, 2.0), (27, -16, 5)))
    P.start = (8.6, -11.6, .6, 325)
    return P
