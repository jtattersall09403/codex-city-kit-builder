"""Gemin: vaults cut by a people born without eyes. Two slabs lean together over a cleft; below, every wall has a groove for the hand and every floor a line for the foot."""
import math

import numpy as np

import ground
import bays
import works_ay as W
from halls import Halls, Place

FOOT = .06                                                # the floor at the end of the cleft


def outside():
    P = Place("Gemin")
    P.put("AySlabA", lambda: W.tilt(W.rock((.85, 1.5, 6.6), 1, 1500, .10), "y", .50), -1.7, 1.75, 7.6, .12)
    P.put("AySlabB", lambda: W.tilt(W.rock((.80, 1.3, 7.4), 2, 1500, .11), "y", -.44), 1.5, -1.25, 8.4, -.10)
    P.put("AyGeminMouth", mouth, 0, -5.6, FOOT-.1, 0.)
    for i, (x, y, z, s, t) in enumerate(((-2.75, -2.7, 1.7, (1.15, 3.0, 2.5), .06), (2.8, -2.5, 1.6, (1.15, 3.1, 2.6), -.07), (-2.7, 3.0, 2.8, (1.0, 2.9, 1.5), -.08), (2.8, 3.2, 2.9, (1.05, 2.7, 1.4), .10))):
        P.put(f"AyCleftWall{i}", lambda s=s, i=i: W.rock(s, 5+i, 800, .15), x, y, z, t)
    for i, (x, y, s) in enumerate(((-8.5, 5.6, 1.5), (8.9, -4.4, 1.9), (-6.3, -7.8, 1.2), (5.2, 8.4, 1.0), (-11.6, -1.4, .9), (11.4, 5.6, 1.2))):
        P.put(f"AyGeminRock{i}", lambda s=s, i=i: W.rock((s, s*.8, s*.62), 11+i, 420, .20, worn=.4), x, y, float(ground.ground(220+x, 220+y))+.1, i*1.1)
    P.put("AyRingingStones", W.ringing_stones, 5.6, 7.4, float(ground.ground(225.6, 227.4)), .5)
    P.put("AyCleftWays", cleft_ways, 0, 0, 0)
    g = bays.rng("gemin plants")
    for i in range(24):
        a, r = g.uniform(0, math.tau), g.uniform(8, 38)
        x, y = r*math.cos(a), r*math.sin(a)
        P.plants.append(dict(id=f"over-{i}", kind=("fern", "leafy", "shrub", "tree")[i % 4], at=[round(x, 2), round(y, 2), round(float(ground.ground(220+x, 220+y)), 2)], tall=(.9, 1.1, 1.6, 10.)[i % 4], wide=(1., 1.1, 1.6, 6.)[i % 4]))
    for i, (x, y, z) in enumerate(((-1.1, -4.0, FOOT+.05), (1.15, -3.4, FOOT+.15))):
        P.put("AyFoxfire0", W.foxfire, x, y, z), P.light((x*.7, y, z+.5), (.55, .95, .80), 26, 3.5, "pale fungus")
    P.doors.append(dict(slot="ayleid/gemin", base="AyGeminDark", at=[0, -6.6, FOOT], turn=math.pi, to="VaultsOfGemin", says="into the dark"))
    return P


def mouth():
    """The way in: a round mouth worn through the living rock by hands, with the first length of the groove at each side."""
    m = W.rock((3.4, 1.3, 2.9), 3, 2400, .10, hole=(1.05, -1.72, 9.), voxel=.17)
    from lite.mesh import Mesh
    out = Mesh()
    out.add(m, (0, 0, 2.78))
    A = [(1.25*math.cos(a), 1.06+1.4*math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]]
    for o in (1, -1):
        out.poly("AyDark", [(x, -1.0, z) for x, z in A[::o]], None, .02)
    return out


def cleft_ways():
    """Three ridges down the cleft's floor: the first thing a foot learns."""
    import carve
    f = lambda x, y: float(ground.ground(220+x, 220+y))
    return carve.ways("w", [[(o*.2+.1*math.sin(y), y) for y in np.linspace(5.6, -4.0, 18)] for o in (-1, 0, 1)], f)["w"]


def vaults():
    """The hollows, every level: (Hollow, the floor's height at each place that is furnished)."""
    from carve import Hollow
    R = Hollow("AyGemin", voxel=.30, soft=.6, rough=.05, seed=3, hand=1.12)
    R.way([(0, 2, 0), (0, -4, 0), (-1.5, -9, -.8), (0, -14, -1.6)], 2.2, 2.7)
    R.vault((0, -20.5, -1.6), (5.6, 5.0), 4.4, 2.4)                                         # the listening room
    for i in range(7):
        a = math.pi*.06+i*math.pi*.147+math.pi
        R.hole((5.45*math.cos(a), -20.5+4.9*math.sin(a), .35+.3*(i % 2)), .46)
    R.way([(4, -20.5, -1.6), (9.5, -21.5, -1.6), (13.5, -19, -2.6), (17, -15, -3.4)], 2.0, 2.5)
    R.vault((20.5, -10.5, -3.4), (4.2, 7.6), 3.4, 3.)                                        # where they slept
    for i in range(4):
        for q in (-1, 1):
            R.slot((20.5+q*4.25, -15.3+i*3.1, -2.62), (.95, 1.12, .52), 0., .3)
    R.way([(-4, -21, -1.6), (-9, -22.5, -2.4), (-13, -26, -4.), (-13, -31, -5.)], 2.0, 2.5)
    R.vault((-13.5, -37.5, -6.4), (5.2, 5.6), 5.0, 2.4)                                     # the cistern
    R.way([(-9.2, -38, -5.), (-4, -39, -5.6), (0, -39, -6.6), (4, -39, -7.4)], 2.0, 2.5)
    R.way([(20.5, -4, -3.4), (24, -1, -4.2), (28.5, -5, -5.2), (29, -14, -6.4), (26, -24, -7.4), (17, -34, -7.4)], 2.1, 2.6)
    R.vault((11., -41, -7.4), (7.4, 7.8), 6.6, 2.3)                                         # the vault at the foot
    R.vault((11., -47.6, -6.9), (3.0, 2.0), 3.2, 2.4)
    return R


def inside():
    import carve
    h = Halls("VaultsOfGemin", seed=1)
    R = vaults()
    for k, m in R.pieces(tris=46000, chunk=12., uvscale=1.35).items():
        h.put(k, lambda m=m: m, 0, 0)
    on = lambda z, r: (lambda p: abs(R.level(np.array([[p[0], p[1], 0.]]))[0]+1.12-z) < r)
    rails = {}
    for z in (0., -.8, -1.6, -2.4, -3.2, -4., -4.8, -5.6, -6.4, -7.4):        # a level way keeps its groove whole; where a way falls the groove goes down with it in steps
        for k, m in carve.rail(R, (z+1.12,), keep=on(z+1.12, .42)).items():
            rails[f"{k}L{abs(int(z*10))}"] = m
    for k, m in rails.items():
        h.put(k, lambda m=m: m, 0, 0)
    flat = lambda x, y: float(R.level(np.array([[x, y, 0.]]))[0])+.0
    L = []
    par = lambda P, o: [(x+o*.22*n[0], y+o*.22*n[1]) for (x, y), n in zip(P, normals(P))]
    for P in ([(0, 1.6), (0, -4), (-1.5, -9), (0, -14), (0, -17)], [(3, -20.5), (9.5, -21.5), (13.5, -19), (17, -15), (20.5, -11)], [(-3, -21), (-9, -22.5), (-13, -26), (-13, -31)], [(20.5, -10), (20.5, -4), (24, -1), (28.5, -5), (29, -14), (26, -24), (17, -34), (13.5, -38)], [(-9.6, -38), (-4, -39), (4, -39), (8, -40)]):
        L += [par(P, o) for o in ((-1, 0, 1) if P[0][0] in (0, 3) else (-1, 1) if P[0][0] < 0 else (0,))]
    L += [[(r*math.cos(a), -20.5+r*math.sin(a)) for a in np.linspace(0, math.tau, 50)] for r in (.7, 1.25, 1.8)]
    L += [[(11+r*math.cos(a), -41+r*math.sin(a)) for a in np.linspace(.3, math.tau-.3, 60)] for r in (1.6, 2.2, 2.8, 3.4)]
    for i, l in enumerate(L):
        h.put(f"AyFloorWay{i}", lambda l=l, i=i: carve.ways("w", [l], flat)["w"], 0, 0)
    # what they made for the hand and the ear
    for i in range(7):
        a = math.pi*.06+i*math.pi*.147+math.pi
        h.put("AyEchoJar", W.echo_jar, 5.62*math.cos(a), -20.5+5.05*math.sin(a), .33+.3*(i % 2), a+math.pi/2)
    h.thing("ringing", "AyRingingStones", W.ringing_stones, 0, -22.9, -1.6, 0, role="dressing", size=(2.2, 1., .9), why="bars of stone, each with its own note: struck from the long end to the short, they say which way is down", tried="nothing held is an instrument of stone")
    for i, (x, y, t, z) in enumerate(((-1.22, -10.4, -math.pi/2-.2, -1.0), (17.2, -5.4, -math.pi/2+.55, -3.4), (3.95, -44.7, -math.pi/2+.55, -7.4), (18.0, -44.5, math.pi/2-.5, -7.4))):
        h.put(f"AyKnobWall{i % 2}", lambda i=i: W.knob_wall(i % 2), x, y, z, t)
    for i, (x, y, t) in enumerate(((-3.6, -18.2, .8), (3.4, -23.2, 2.6))):
        h.thing(f"seat-{i}", "AyWornBench", worn_bench, x, y, -1.6, t, role="seat", size=(1.7, .5, .44), why="to sit still and listen", tried="held benches are timber", top=(1.5, .4, .44) if i else None)
    h.goods("seat-1", ["ArgonianLakeHouse.esl:00000C", "HearthFires.esm:003043"], "a bowl, and clay with a thumb's print in it", "household", "few")
    h.thing("bowls", "AyWornTable", worn_table, 20.4, -10.4, -3.4, .2, top=(1.6, .9, .52), size=(1.8, 1.1, .52), why="they ate from one low stone, round which a hand finds every bowl", tried="stone tables of the game are square and Nordic")
    h.goods("bowls", ["ArgonianLakeHouse.esl:00000C", "ArgonianLakeHouse.esl:000009", "King of the Murkmire.esp:098ECC"], "bowls, a dish, a bone flute", "household", "some")
    h.goods({"against": "n", "in": "zone:sleeping vault", "along": .35}, ["HearthFires.esm:003043", "ArgonianLakeHouse.esl:00000C", "Skyrim.esm:034CD6"], "clay for writing with the thumb, a stack of bowls, bedding gone to rags", "stores", "some", wide=1.4)
    h.thing("heart", "AyOrmaChest", orma_chest, 11., -47.9, -6.92, math.pi, role="container", size=(1.3, .8, .8), why="what they valued most, in a chest with no lock: its catch is found by touch", tried="held chests have locks and pictures to be seen")
    h.goods({"against": "s", "in": "zone:foot vault", "along": .2}, ["Skyrim.esm:01D4EC", "Skyrim.esm:0319E3", "Skyrim.esm:034CDD"], "a dead explorer's torches, a cup, and what the centipedes left of him", "stores", "some", wide=1.4)
    box = [(-13.5+5.6*math.cos(a), -37.5+6.*math.sin(a)) for a in np.linspace(0, math.tau, 25)[:-1]]
    h.water.append(dict(outline=box, at=[0, 0, -5.25], what="the cistern: the fourth level is flooded"))
    g = bays.rng("fox")
    for i, (x, y, w) in enumerate(((-.8, -5.6, 30), (.7, -12.6, 34), (-4.1, -17.4, 60), (4.2, -17.7, 50), (1.6, -24.6, 60), (11.2, -20.6, 34), (18.4, -16.2, 50), (23.6, -11.2, 60), (18., -4.6, 50), (-9.6, -23.2, 36), (-13.7, -29.4, 36), (-10.4, -33.9, 60), (-3.2, -39.6, 36), (28.0, -4.8, 36), (28.2, -14.6, 36), (24.4, -26.2, 36), (6., -36.4, 90), (16.6, -39.6, 90), (12.6, -46.6, 70), (6.2, -45.8, 80))):
        z = flat(x, y)
        h.put(f"AyFoxfire{i % 3}", lambda i=i: W.foxfire(i % 3, 1.2), x, y, z+.03, g.uniform(0, 6))
        h.light((x, y, z+.75), (.58, .95, .82), w*1.5, 6.5, "pale fungus")
    for x, y in ((-15.8, -36), (-11.6, -40.4), (-14, -39.8)):
        h.put("AyFoxfire1", lambda: W.foxfire(1, 1.2), x, y, -6.36), h.light((x, y, -5.7), (.50, 1., .82), 170, 6, "the fungus that grows under water")
    h.light((0, 1.4, 2.0), (.85, .92, 1.), 130, 7, "what day comes down the cleft", id="cleft-day")
    h.light((11, -41, -3.6), (.62, .85, .95), 420, 12, "the glow of all the fungus in the foot vault")
    h.zones += [dict(zone="first way", lo=[-1.6, -14, -1.6], hi=[1., 2, 2.7]), dict(zone="listening room", lo=[-4.6, -24.6, -1.6], hi=[4.6, -16.4, 2.6]), dict(zone="sleeping vault", lo=[17., -16.8, -3.4], hi=[24., -4.2, -.3]), dict(zone="cistern", lo=[-17.6, -42, -6.4], hi=[-9.4, -33, -1.6]), dict(zone="foot vault", lo=[5.4, -46.6, -7.4], hi=[16.6, -35.4, -1.])]
    h.put("AyGeminDark", dark_door, 0, 1.9, 0)
    h.doors.append(dict(slot="ayleid/gemin/in", base="AyGeminDark", at=[0, 1.9, 0.], turn=math.pi, to="outside", says="up into the light"))
    h.free += [dict(id="echo", at="zone:listening room", why="the floor is kept clear so that a footstep comes back clean"), dict(id="foot", at="zone:foot vault", why="nothing stands in the great vault: it is there to be heard")]
    return h


def normals(P):
    P = np.asarray(P, float)
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    return np.column_stack((-t[:, 1], t[:, 0]))


def dark_door():
    """No leaf: a curtain of dark across the way, to go through."""
    from lite.mesh import Mesh
    m = Mesh()
    A = [(1.3*math.cos(a), 1.3+1.45*math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]]
    for s in (1, -1):
        m.poly("AyDark", [(x*s, -.01*s, z) for x, z in A[::-1]], None, .02 if s > 0 else .5)
    m.solid((0, 0, 1.3), (2.2, .1, 2.6))
    return m


def worn_bench():
    from lite.mesh import Mesh
    from stock import WORN
    m = Mesh()
    X = np.linspace(-.85, .85, 9)
    A = np.linspace(0, math.pi, 9)
    G = np.array([[(x, .27*math.cos(a)*(1-abs(x/.9)**6*.3), (.44-.03*math.cos(x*1.7)**2*(math.sin(a) > .8))*math.sin(a)**.35*(1-abs(x/.88)**8*.5)) for a in A] for x in X])
    m.grid(WORN, G, np.stack([G[..., 0]/3.2, (G[..., 1]+G[..., 2])/3.2], -1), np.interp(G[..., 2], [0, .4], [.7, 1.2]), True)
    if (m.parts[WORN][-1][3][..., 2].mean()) < 0:
        m.parts[WORN].pop()
        m.grid(WORN, G, np.stack([G[..., 0]/3.2, (G[..., 1]+G[..., 2])/3.2], -1), np.interp(G[..., 2], [0, .4], [.7, 1.2]), True, back=True)
    for e, s in ((0, -1), (-1, 1)):
        P = list(G[e])
        n = np.cross(np.subtract(P[2], P[0]), np.subtract(P[5], P[0]))[0]
        m.poly(WORN, P if n*s > 0 else P[::-1], None, .9)
    m.solid((0, 0, .21), (1.7, .5, .42))
    return m


def worn_table():
    from lite.mesh import Mesh
    m = Mesh()
    W.smooth(m, (0, 0, 0), [(.34, 0), (.30, .14), (.42, .34), (.80, .44), (.88, .49), (.84, .53), (.74, .515), (.02, .505)], 18, .66)
    m.solid((0, 0, .26), (1.5, .95, .52))
    return m


def orma_chest():
    """A chest like a river stone cut in two, its lid held by its own weight; three knobs in a row are the catch."""
    from lite.mesh import Mesh
    m = Mesh()
    W.smooth(m, (0, 0, 0), [(.44, 0), (.60, .12), (.65, .34), (.63, .44), (.60, .46)], 18, .62)
    W.smooth(m, (0, 0, .45), [(.60, 0), (.65, .03), (.60, .16), (.40, .28), (.02, .33)], 18, .62)
    for i in range(3):
        W.smooth(m, (-.10+i*.10, .392, .36), [(.028, -.02), (.024, .01), (.002, .03)], 7)
    m.solid((0, 0, .36), (1.2, .75, .72))
    return m


VIEWS = dict(outside={"two slabs on the marsh": ((-19, 25, 4.6), (0, 0, 7.4), 26), "at the cleft": ((1.3, 11.6, 5.4), (0, -4, 2.2), 20), "down in it": ((.1, 3.4, 4.2), (0, -6, 1.2), 16), "from the side": ((23, 11, 5.4), (0, 0, 6.6), 26), "from behind": ((-11, -21, 5.6), (0, 0, 7.), 24)},
             inside={"the first way": ((0, 1.2, 1.65), (-1.0, -9, .3), 15), "the listening room": ((-.4, -16.6, .1), (1.0, -25, -.2), 13), "the sleeping vault": ((18.2, -16.6, -1.7), (22, -6, -2.7), 14), "the cistern": ((-13, -32.6, -3.3), (-13.6, -42, -5.0), 13), "the vault at the foot": ((15.6, -35.9, -5.7), (8.6, -46, -5.4), 13)})
HOUR = "day"
EXPOSURE = dict(outside=.15, inside=1.5)
