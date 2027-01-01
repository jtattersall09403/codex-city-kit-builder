"""The hill of chimes: a gate, a street that curls up two terraces past fallen round houses, chime-towers between the roofs, a ring of standing stones,
and the kings' broken drum hall at the top. Kothringi, dead since the Flu; robbers have camped in the hall. Rooms: the hall and one whole house."""
import math

import numpy as np

import ko_carve as V  # noqa: F401
import ko_deep as Q  # noqa: F401
import ko_dress as X
import ko_gear as G
import ko_green as L
import ko_metal as T
import ko_stone as K
from ko_base import PAVE, TIMBER, Mesh, craft, cuboid, heap, stones, tone, wave
from lite import cover
from site_ import D, FOOT, LOW as LOWPLANTS, Scene, Space, piece

ROOFHOLE = ((58, 112, .42, .82),)                    # where the one whole house has begun to go: day falls through it on the hearth
TOP, MID, LOW = 6.6, 4.2, 1.9                      # the three levels
R1, R2, RG = 14.6, 26., 34.                        # the upper terrace's edge, the lower's, the gate's ring
DOOR = dict(w=1.05, h=2.1)
HOUSE = [dict(a=-90, **DOOR), dict(a=-20, w=.42, h=.60, z=1.30), dict(a=200, w=.42, h=.60, z=1.30)]
HALL = [dict(a=-90, w=2.0, h=3.0), *[dict(a=a, w=.55, h=.9, z=1.9) for a in (-40, 0, 40, 140, 180, 220)], dict(a=90, w=1.7, h=2.6)]
HGONE = [(a, a+12, float(np.clip(q+.10*math.sin(a*1.7), 0, .8)) if q > .05 else 0., 1.) for a in range(-180, 180, 12) for q in [float(np.interp(a, (-180, -120, -84, -50, -14, 0, 110, 150, 180), (.62, .66, .50, .44, .18, 0, 0, .42, .62)))]]      # it fell in from the north-east: the hole's edge is ragged, its poles stand


def ground(x, y):
    r = np.hypot(x, y)
    a = np.degrees(np.arctan2(y, x))
    n = .10*wave(np.stack([x, y, 0*x], -1), 5., 3)
    z = np.where(r < R1-1.3, TOP, np.where(r < R2-1.3, MID, np.interp(r, [R2, RG+1, 52, 70], [LOW, LOW, .55, .5])))
    z = z+(n+.04*wave(np.stack([x, y, 0*x], -1), 2., 5))*np.clip((r-RG-.5)/2, 0, 1)
    # the banks have slipped where a wall has fallen
    slip = np.clip(1-np.abs((a-150+180) % 360-180)/12, 0, 1)
    return z+slip*np.where((r >= R2-.3) & (r < R2+5), (MID-LOW)*np.clip(1-(r-R2+.3)/4.5, 0, 1)*.9, 0)


def tower(h, r, arms, reach, seed):
    m = K.tower(h, r, arms, reach, seed=seed)
    L.climb(m, r+.03, 5.5, 200+seed*70, 4.6, 1.5, seed+60, batter=0)
    L.climb(m, r+.03, 4.5, 30+seed*50, 3.2, 1.3, seed+61, batter=0)
    return m


def overgrown(m, r, z, k, seed):
    """A length of terrace with what has grown on it: k 0 a spill, 1 a climber and a spill, 2 the same the other way about."""
    w = 15*D*r
    if k < 2:
        L.spill(m, r+.05, z+.12, 7.5, w*.62, 1.3, seed)
    if k == 1:
        L.climb(m, r+.03, z, 5, z*.95, 1.8, seed+1)
    if k == 2:
        L.climb(m, r+.03, z, 10, z*.9, 2.2, seed)
        L.spill(m, r+.05, z+.12, 4, w*.35, 1.0, seed+2)
    return m


def drum_floor(r=7.45):
    """Boards laid over a hollow, some gone, so the hall sounds underfoot; one ring of stone round the edge."""
    import shapely as sh
    m = Mesh()
    hole = sh.Polygon([(2.4, 1.0), (3.5, .7), (3.9, 2.0), (3.1, 2.7), (2.2, 2.2)])
    g = sh.Point(0, 0).buffer(r-1.05, quad_segs=10)-hole
    cover.boards_over(m, g, (1, 0), 0., TIMBER, w=.30, thick=.07, col=.86, seed=4)
    K.disc(m, r, -.01, PAVE, hole=r-1.1, seed=3, thick=.3)
    m.poly(PAVE, [(x, y, -1.4) for x, y in np.array(hole.buffer(1.2).exterior.coords)[:-1][::-1]], None, .16)
    for x in (2.6, 3.4):
        craft.member(m, (x, .2, -.17), (x, 3.2, -.17), .2, .2, TIMBER, "beam0", arris=0)
    m.hull([(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, math.tau, 13)[:-1] for q in (6.5,) for z in (-.4, 0.)])
    return m


def models():
    for i, (gone, top) in enumerate((((( 0, 160, .0, 1.), (160, 250, .45, 1.)), (2.7, .5, 10, 120)), (((-60, 200, .0, 1.), (200, 300, .30, 1.)), (2.7, .3, 60, 190)), (((0, 360, .0, 1.),), (2.7, .8, 100, 260)))):
        def ruin(gone=gone, top=top, i=i):
            m = K.drum(3.3, 2.7, holes=HOUSE, top=K.broken(i+3, *top), seed=i+20, moss=.42, near=(False, False), glass=[(-131, -106, 1.2, 2.0, 9, i)])
            if i < 2:
                m.add(K.dome(4.3, 2.62, 3.0, gone=gone, seed=i, fine=False))
            for j, (a, h, w) in enumerate(((-140+20*i, 2.4, 2.2), (-38-8*i, 1.9, 1.8), (60+30*i, 2.3, 2.6))):
                L.climb(m, 3.97, 2.7, a, h, w, 11*i+j, holes=[(-104, 0, -76, 2.5), (-28, 1.1, -12, 2.1), (192, 1.1, 208, 2.1)])
            return m
        piece(f"Ruin{i}", ruin, big=True)
        piece(f"RuinIn{i}", lambda i=i: K.bench(K.disc(Mesh(), 3.4, .0, seed=i), 3.25, 20, 150, seed=i).add(G.hearth(cold=True, seed=i, far=True)))
    def whole():
        m = K.drum(3.3, 2.7, holes=HOUSE, side="out", seed=31, moss=.35, glass=[(-74, -42, 1.1, 2.1, 26, 8)])
        m.add(K.dome(4.35, 2.62, 3.1, gone=ROOFHOLE, seed=5, poles=True, under=True))
        m.add(K.chimney(3.4, .40, 3), (-1.2, 3.40, 2.2))
        for j, (a, h, w) in enumerate(((-128, 2.3, 2.0), (30, 2.2, 2.4), (150, 2.4, 2.6))):
            L.climb(m, 3.97, 2.7, a, h, w, 40+j, holes=[(-104, 0, -76, 2.5), (-28, 1.1, -12, 2.1), (192, 1.1, 208, 2.1)])
        return m
    piece("House", whole, big=True)
    piece("Tower12", lambda: tower(16.5, 1.05, 5, 2.1, 1), big=True)
    piece("Tower15", lambda: tower(20.5, 1.2, 6, 2.5, 4), big=True)
    piece("Tower9", lambda: tower(12.5, .9, 4, 1.7, 6), big=True)
    piece("TowerSnapped", lambda: K.tower(12.5, 1., state="snapped", seed=3))
    piece("TowerFallen", lambda: K.fallen_tower(13., 1., seed=3))
    def hallwall():
        m = K.drum(7.5, 3.6, .9, holes=HALL, top=K.broken(9, 3.6, 2.2, 10, 95), side="both", seed=40, moss=.35, near=("afar", False))
        m.shade(lambda P, N: np.where((np.hypot(P[:, 0], P[:, 1]) < 7.62) & (P[:, 2] < 3.6), .40, 1.))          # under a roof it is dim, so its door reads as a way in
        return m
    piece("HallWall", hallwall, big=True)
    piece("HallDome", lambda: K.dome(9.1, 3.5, 6.2, gone=HGONE, seed=9, thick=.16, course=.7, fine=False), big=True)
    piece("HallFloor", drum_floor)
    piece("HallHide", lambda: X.drape(1.95, 2.75, "hide", 4, 9, .46))
    for i in range(3):
        piece(f"Terrace15g{i}", lambda i=i: overgrown(K.terrace(R1, TOP-MID+.1, 0, 15, seed=10+i, moss=.6, near=(False, False)), R1, TOP-MID+.1, i, 70+i))
    piece("Terrace15", lambda: K.terrace(R1, TOP-MID+.1, 0, 15, seed=1, near=(False, False)))
    piece("Terrace15b", lambda: K.terrace(R1, TOP-MID+.1, 0, 15, seed=2, moss=.7, near=(False, False)))
    for i in range(3):
        piece(f"Terrace26g{i}", lambda i=i: overgrown(K.terrace(R2, MID-LOW+.1, 0, 15, seed=10+i, moss=.6, near=(False, False)), R2, MID-LOW+.1, i, 70+i))
    piece("Terrace26", lambda: K.terrace(R2, MID-LOW+.1, 0, 15, seed=3, near=(False, False)))
    piece("Terrace26b", lambda: K.terrace(R2, MID-LOW+.1, 0, 15, seed=4, moss=.7, near=(False, False)))
    for r, z, n in ((R1, TOP-MID, "15"), (R2, MID-LOW, "26")):
        piece("TerraceEnd"+n, lambda r=r, z=z: K.terrace(r, z+.1, 0, 10.9 if r > 20 else 8.7, seed=7, moss=.6))
    for i in range(6):
        piece(f"Wire{i}", lambda i=i: wires(i), big=True)
    G_ = lambda x, y: float(ground(np.array([x], float), np.array([y], float))[0])
    arc = lambda r, a0, a1, n=9: [(r*math.cos(a*D), r*math.sin(a*D)) for a in np.linspace(a0, a1, n)]
    piece("WayGate", lambda: K.way([(-11, -72), (-8, -60), (-3.2, -50), (-.4, -41), (0, -36), (0, -29.6)], 2.6, G_, 2, ragged=.5, size=(.62, .52)))
    piece("WayStreet", lambda: K.way([(0, -25.4), (1.0, -22.6), (5.5, -19.6), (10, -16.8), (12.9, -13.6)], 2.5, G_, 3, size=(.56, .46)))
    piece("WayHouses", lambda: K.way(arc(17.1, -86, -196, 14), 1.9, G_, 4, ragged=.45, size=(.74, .62)))
    piece("WayTop", lambda: K.way([(9.6, -9.6), (6.2, -9.4), (2.2, -8.8), (0, -7.4)], 2.3, G_, 5))
    piece("StepsLow", lambda: K.steps(13, 3.0, (MID-LOW)/13, .36, curve=9, seed=2))
    piece("StepsHigh", lambda: K.steps(13, 2.6, (TOP-MID)/13, .36, curve=9, seed=3))
    def landing(w, deep=1.25):
        m, g = Mesh(), np.random.default_rng(4); E = np.linspace(-w/2, w/2, 4)+np.r_[0, g.uniform(-.15, .15, 2), 0]
        stones(m, [cuboid(((a+b)/2, deep*(j+.5)/2, -.34), (b-a-.015, deep/2-.015, .34), 0) for a, b in zip(E, E[1:]) for j in (0, 1)], K.STONE, .84, .03, .008, g); m.solid((0, deep/2, -.2), (w, deep, .4))
        return m
    piece("LandingLow", lambda: landing(3.2)); piece("LandingHigh", lambda: landing(2.8))
    piece("Gate", lambda: gate(), big=True)
    def ringgreen():
        m = K.drum(RG-.45, 2.6, .8, a0=0, a1=15, top=lambda a: 1.9+.34*np.round(1.5*np.sin(np.asarray(a)*.9+1.)), seed=15, moss=.7, cap=True, near=(False, False))
        L.climb(m, RG+.38, 1.9, 4.5, 1.8, 2.2, 21)
        L.climb(m, RG+.38, 1.9, 11.5, 1.5, 2.0, 22)
        X.foot(m, [((RG+.62)*math.cos(a*D), (RG+.62)*math.sin(a*D)) for a in np.linspace(.6, 14.4, 7)], 31, z=lambda x, y: .42, big=.24)
        return m
    piece("GateRingG", ringgreen, big=True)
    piece("GateRing", lambda: K.drum(RG-.45, 2.6, .8, a0=0, a1=15, top=lambda a: 1.9+.34*np.round(1.5*np.sin(np.asarray(a)*.9)), seed=5, moss=.6, cap=True, near=(False, False)))
    piece("GateRingLow", lambda: K.drum(RG-.45, 1.6, .8, a0=0, a1=15, top=lambda a: np.maximum(.5, 1.5-.10*np.asarray(a)), seed=6, moss=.7, cap=True, near=(False, False)))
    for i, (h, c) in enumerate(((3.4, "tri0"), (2.9, None), (3.8, "ring1"), (2.5, "wave0"))):
        piece(f"Menhir{i}", lambda h=h, c=c, i=i: K.menhir(h, 1.05, .6, i+2, (.12*(i-1), .1), c))
    piece("Altar", lambda: K.altar(cell="tri0"))
    piece("Triskel", lambda: K.boulder(1.2, 3, carve="tri1"))
    piece("Triskel2", lambda: K.boulder(.9, 6, carve="spiral"))
    piece("ChimeFrame", lambda: T.frame())
    piece("ChimeDoor", lambda: T.gate(1.7, 2.55))
    piece("DoorPlank", lambda: K.leaf(1.05, 2.08))
    piece("Rubble", lambda: (lambda m: (heap(m, (0, 0, 0), 1.7, .5, 22, np.random.default_rng(3), (.16, .6)), m)[1])(Mesh()))
    piece("Strings", lambda: T.curtain(1.5, 1.7, seed=3, torn=.4))
    piece("ShelfC", lambda: G.curved_shelf(3.3, -28, 28))
    piece("Bunk", lambda: G.bunk(seed=1))
    piece("Hearth", lambda: G.hearth(seed=2, pot=True, cold=True))
    piece("HearthCold", lambda: G.hearth(seed=5))


def wires(only):
    """Metal rope from tower to tower and up to the hall, with chimes and beads on it: the town is one instrument. One span of it, in the scene's own metres."""
    m = Mesh()
    top = {k: np.array([r*math.cos(a*D), r*math.sin(a*D), z]) for k, a, r, z in (("a", -68, 23.2, MID+15.3), ("b", 14, 23., MID+19.2), ("c", -104, 12.6, TOP+11.3), ("d", 128, 22.5, MID+15.3), ("e", 60, 24., MID+11.3), ("f", -143, 24.4, MID+5.6))}
    for i, (p, q, sag) in enumerate((("a", "c", .9), ("a", "b", 2.6), ("c", "f", 1.6), ("b", "e", 1.4), ("e", "d", 2.2), ("d", "f", 2.0))):
        if i != only:
            continue
        L = T.span(top[p], top[q], sag, 16)
        T.wire(m, L, .028)
        n = len(L)
        for j in range(2, n-2, 3):
            if (i+j) % 4 == 3:
                continue
            m.add(T.cluster(3+j % 3, .7+.12*(j % 5), .10, i*9+j, high=True), L[j])
        for j in range(3, n-3, 5):
            T.string(m, L[j]-[0, 0, .02], L[j]-[0, 0, 1.3+.3*(j % 3)], 0, .15, i*7+j, (.03, .05), .008)
    if only != 5:
        return m
    a = top["f"]                                            # one that has parted, its end lying on the bank
    T.wire(m, [a, a+[-.5, -.7, -2.], a+[-.9, -1.5, -4.6], a+[-1.6, -2.4, -5.5], a+[-3.0, -2.9, -5.6]], .028)
    return m


GATE = [(.85-.52, .3, .85+.52, 3.5), (5.55-.52, .3, 5.55+.52, 3.5), (2.7, 3.4, 3.7, 4.5), (1.75, 0, 4.65, 3.6)]          # the signs and the arch, which the ivy leaves free


def gate():
    m = K.wall(6.4, 4.4, 1.1, [dict(x=0, w=2.4, h=3.3)], top=lambda x: 4.5-np.floor(np.abs(np.asarray(x))/.8)*.34, seed=8, moss=.5)
    for s in (-1, 1):
        for i, c in enumerate(("tri0", "wave1", "tri2")):
            K.disc_cut(m, (s*2.35, -.74, .85+1.05*i), (0, -1, 0), .92, c)
    K.disc_cut(m, (0, -.76, 3.92), (0, -1, 0), .8, "tri1")
    L.flat(m, (-3.2, -.68), (3.2, -.68), 0, 3.4, root=1.52, high=3.1, wide=.55, seed=5, holes=GATE)
    f = L.Face((-3.2, -.68, 0), (3.2, -.68, 0), (-3.2, -.68, 3.0), (3.2, -.68, 3.0))
    L.climber.climb(m, f, 6.25, L.LOOK, high=2.8, wide=.7, seed=9, holes=GATE)
    L.climber.spill(m, f, 1.35, 2.5, L.LOOK, drop=.6, seed=8)
    return m


def build():
    models()
    S = Scene("hill", (0, 0), ground, title="The hill of chimes", hour="late afternoon")
    # ways: the gate at the south, the low steps north of it, the high steps a quarter turn round
    A1, A2 = -90, -45
    for a in range(0, 360, 15):
        m = a+7.5
        if abs((m-A1+180) % 360-180) > 8 and abs((m-150+180) % 360-180) > 8:
            S.put(("Terrace26g0", "Terrace26", "Terrace26g1", "Terrace26b", "Terrace26g2")[a//15*3 % 5], 0, 0, LOW-.1, a*D, "the lower terrace")
        if abs((m-A2+180) % 360-180) > 8:
            S.put(("Terrace15g1", "Terrace15", "Terrace15g0", "Terrace15g2", "Terrace15b")[a//15*2 % 5], 0, 0, MID-.05, a*D, "the upper terrace")
        if 8 < abs((m-A1+180) % 360-180) < 62:
            S.put(("GateRing", "GateRingG")[a//15 % 2] if abs((m-A1+180) % 360-180) < 40 else "GateRingLow", 0, 0, LOW-.45, a*D, "the town's wall")
    for r, a, k, z in ((R2, A1, "StepsLow", LOW-.02), (R1, A2, "StepsHigh", MID-.02)):
        q = r+13*.36-.75
        S.put(k, q*math.cos(a*D), q*math.sin(a*D), z, a*D+math.pi/2, "steps")
        S.put("Landing"+k[5:], (q-13*.36-.06)*math.cos(a*D), (q-13*.36-.06)*math.sin(a*D), (MID if r == R2 else TOP)+.03, a*D+math.pi/2, "the landing at their head")
        n = "15" if r < 20 else "26"
        w = 10.9 if r > 20 else 8.7                          # from the last whole length, 15 degrees off, to the flight's own cheek
        for b0 in (a+15-w, a-15):
            S.put("TerraceEnd"+n, 0, 0, z-.05, b0*D, "the wall's end beside the steps")
        for s in (-1, 1):                                   # the bank beside the flight
            b = a+s*(9.5 if r > 20 else 11.)
            S.put("Rubble", (r+1.1)*math.cos(b*D), (r+1.1)*math.sin(b*D), z-.05, b, "fallen stones")
    for k in ("WayGate", "WayStreet", "WayHouses", "WayTop"):
        S.put(k, 0, 0, 0, 0, "the paved street")
    S.put("Gate", 0, -RG, LOW-.4, 0, "the gate")
    for k, a, r, t in (("House", -124, 20.2, 0), ("Ruin0", -152, 20.4, 0), ("Ruin1", 176, 20.3, 0), ("Ruin2", -8, 20.2, 0), ("Ruin0", 34, 20.3, 1), ("Ruin1", 92, 20.4, 0)):
        yaw = a*D-math.pi/2 if k != "House" else a*D+math.pi/2+math.pi+.5
        x, y = r*math.cos(a*D), r*math.sin(a*D)
        S.put(k, x, y, MID, yaw, "a round house")
        if k != "House":
            S.put("RuinIn"+k[-1], x, y, MID+.03, yaw+.4, "its floor, bench and hearth")
            S.put("Rubble", x+3.6*math.cos(yaw+1.3), y+3.6*math.sin(yaw+1.3), MID-.12, yaw, "its fallen wall")
    for k, a, r, z in (("Tower12", -68, 23.2, MID), ("Tower15", 14, 23., MID), ("Tower9", -104, 12.6, TOP), ("TowerSnapped", -143, 24.4, MID), ("Tower12", 128, 22.5, MID), ("Tower9", 60, 24., MID)):
        S.put(k, r*math.cos(a*D), r*math.sin(a*D), z-.1, a*D, "a chime-tower")
    S.put("TowerFallen", -26., -23., None, 2.3, "a chime-tower that fell down the hill")
    for i in range(6):
        S.put(f"Wire{i}", 0, 0, 0, 0, "metal rope between the towers")
    S.put("HallWall", 0, 1.2, TOP, 0, "the royal hall")
    S.put("HallHide", 0, 1.2-7.85, TOP+2.82, 0, "a hide hung in the hall's door by those who camp there")
    S.put("HallDome", 0, 1.2, TOP, 0, "its broken dome")
    S.put("HallFloor", 0, 1.2, TOP+.06, 0, "its sounding floor")
    for i in range(14):
        a = -90+(i+.5)*360/14
        if abs((a-A2+180) % 360-180) < 11 or abs((a+90+180) % 360-180) < 10:
            continue
        S.put(f"Menhir{i % 4}", 12.7*math.cos(a*D), 1.2*.4+12.7*math.sin(a*D), TOP, a*D+math.pi/2, "a standing stone")
    S.put("Triskel", -4.6, -39., None, .5, "a carved boulder")
    S.put("Triskel2", 5.4, -29.6, None, -.6, "a carved boulder")
    S.put("Altar", 5.2, -10.2, TOP, .5, "the ring's altar")
    S.door("hall/door", None) if False else None
    S.doors = [dict(id="house", slot="hill/house/out", building="House", key="DoorPlank", to="HillHouse", a=None)]
    hx, hy, yaw = 20.2*math.cos(-124*D), 20.2*math.sin(-124*D), -124*D+math.pi/2+math.pi+.5
    p = np.array([hx, hy])+3.6*np.array([math.sin(yaw), -math.cos(yaw)])
    c, s = math.cos(yaw), math.sin(yaw)
    S.put("DoorPlank", p[0]-c*.525, p[1]-s*.525, MID, yaw, "the house's door", door="hill/house/out")
    S.doors[0].update(at=[*p, MID], turn=yaw, arrival=[*(p+1.1*np.array([math.sin(yaw), -math.cos(yaw)])), MID], w=1.05, h=2.1)
    S.put("ChimeDoor", 0, 1.2+7.95, TOP+.05, 0, "the door of chimes", door="hill/deep/out")
    S.doors.append(dict(id="deep", slot="hill/deep/out", building="HallWall", key="ChimeDoor", to="ChimeGallery", at=[0, 9.15, TOP+.05], turn=0., arrival=[0, 7.9, TOP+.05], w=1.7, h=2.6))
    S.views = {
        "from the causeway": ((-5.2, -55, 2.7), (1.5, -8, 9.4), 25), "at the gate": ((1.6, -40.5, 3.2), (-1.5, -20, 6.2), 24), "on the lower street": ((3.2, -22.6, 6.0), (-13, -14.6, 6.4), 20),
        "up the high steps": ((17.6, -19.2, 5.9), (2, -1, 10.), 24), "the ring and the hall": ((8.8, -11.6, 8.3), (-1.5, 1, 9.4), 20), "from the air": ((30, -31, 25), (-2, 2, 5), 24), "from the north": ((-24, 42, 5), (0, 4, 9), 26)}
    hall(S)
    house(S)
    out(S)
    return S


def hall(S):
    """The kings' hall stands open to the sky, so it is an outdoor space: the robbers' camp under what is left of the dome."""
    R = Space(S, "RoyalHall", "The royal hall", "a great round hall over a hollow, half its dome fallen in, with five robbers camped before a door of chimes", "ring", "the robbers", outdoors=(0, 1.2, TOP+.06), zone=(-7.2, -7.2, 7.2, 7.2), tall=9.)
    S.put("ChimeFrame", -3.4, 1.2+5.3, TOP+.06, .55, "a frame of chimes")
    S.put("HearthCold", 0, 1.0, TOP+.05, .2, "the hall's hearth, lit by the robbers")
    R.arrival = [0, -5.6, 0, 0]
    S.fire("hall-fire", "hearth", (0, 1.0, TOP+.17), .7, "HearthCold", what="the robbers' fire on the kings' hearth", own_logs=True)
    for i, (x, y, a) in enumerate(((-3.6, -1.4, 20), (-3.7, 1.4, -20), (3.7, -1.0, 160))):
        R.stand(f"bed{i}", "sleeping pallet", "bed", x, y, a+90, "a robber sleeps with their feet to the fire", user="a robber")
    for i, p, r, x, y, a, why, k in (("chest", "household chest", "container", 2.3, 5.2, -110, "what they have found so far, under the leader's eye", dict(owner="the robbers", contents="loot", lock=2, must=True)), ("table", "small table", "table", 1.9, -3.0, 90, "carried up from a house to lay the finds on", {}),
                                    ("stool", "stool", "seat", 1.5, 2.6, -120, "by the fire", {}), ("stool2", "stool", "seat", -1.5, 2.5, -60, "by the fire", {}), ("crate1", "crate", "store", -5.1, 3.4, -30, "food for a week", {}), ("crate2", "crate", "store", 5.4, 1.4, 180, "lamp oil and rope", {}),
                                    ("sack", "tied sack", "store", 4.7, 3.2, 210, "bronze, tied up to carry", {}), ("jar", "tall jar", "store", -5.4, 2.4, 0, "water from the well below", {}), ("rope", "rope coil", "store", 4.6, -3.6, 140, "for the shaft beyond the door", {}), ("wood", "short firewood", "store", -2.6, -4.9, 60, "roof poles, broken up to burn", {})):
        R.stand(i, p, r, x, y, a, why, **k)
    R.goods("finds", "table", "offerings", "a burial mask, a silver bar and a dagger, laid out to be valued", "kothringi burial mask|ingot silver|iron dagger|coin", "some")
    R.goods("supper", "chest", "kitchen", "bread, ale and a bowl", "food bread a|ale|bowl", "few")
    R.left += [dict(id="open", at="zone:A", why="the floor sounds underfoot: a clear way from the door to the fire and on to the door of chimes")]
    R.gives = [dict(kind="treasure", what="the robbers' chest and the mask on the table")]


def house(S):
    piece("Idol", idol)
    piece("HouseIn", lambda: K.drum(3.3, 2.7, holes=[*HOUSE, dict(a=122, w=.40, h=.62, z=1.12)], side="in", seed=31, moss=.05, near=("afar", "body")).add(K.disc(Mesh(), 3.45, 0, seed=8, near="body")), big=True)
    piece("HouseRoof", lambda: K.dome(4.35, 2.62, 3.1, gone=ROOFHOLE, seed=5, knot=False, beam=3.34), big=True)
    piece("HouseDress", lambda: housedress(), big=True)
    piece("WallFace", lambda: V.face_stone(.62, "long", .25, 6)); piece("BenchA", lambda: K.bench(Mesh(), 3.27, 205, 262, seed=4))
    R = Space(S, "HillHouse", "A house with its table laid", "one round room under a sound thatch, supper on the table and two of the family in their beds since the Flu", "home", "the dead family", ambient=.045)
    for k in ("HouseIn", "HouseRoof", "HouseDress"):
        R.put(k)
    R.put("BenchA"); R.put("Idol", 3.42*math.cos(122*D), 3.42*math.sin(122*D), 1.12, 122*D-math.pi/2, "a singer in her niche")
    R.put("WallFace", 3.10*math.cos(55*D), 3.10*math.sin(55*D), 1.18, 55*D-math.pi/2, "a face of somebody's dead, let into the wall"); R.put("Hearth", 0, .55, 0, .3)
    R.door("house/in", 0, -3.55, 0, 90, 1.05, 2.1, "hill", "out to the street", leaf="DoorPlank", partner="hill/house/out")
    R.put("ShelfC", 0, 0, 0, 90*D, "stone shelves")
    R.round("Bunk", 2.86, 0, 0, "a stone bunk")
    R.round("Bunk", 2.86, 180, 0, "a stone bunk")
    R.lights += [dict(id="hole", kind="daylight", at=[.2, 2.0, 5.7], radius=9., strength=1.1, colour=[1., .95, .82], shadow=True, fixture="the hole in the thatch"), dict(id="floor", kind="glow", at=[.1, .75, 1.5], radius=3.0, strength=1.3, colour=[1., .95, .82], shadow=False, fixture="day thrown back by the floor"), dict(id="day1", kind="daylight", at=[2.9*math.cos(-20*D), 2.9*math.sin(-20*D), 1.7], radius=5., strength=.9, colour=[1., .90, .72], shadow=True, fixture="the window"), dict(id="day2", kind="daylight", at=[2.9*math.cos(200*D), 2.9*math.sin(200*D), 1.7], radius=5., strength=.6, colour=[.80, .90, 1.], shadow=False, fixture="the window"),
                 dict(id="beads", kind="glow", at=[2.2*math.cos(-58*D), 2.2*math.sin(-58*D), 1.6], radius=2.4, strength=.35, colour=[1., .55, .35], shadow=False, fixture="the beads in the wall")]
    for i, a in ((0, 0), (1, 180)):
        q = 2.86-.48
        R.spot(f"bunk{i}", "top", q*math.cos(a*D), q*math.sin(a*D), .50, a*D+math.pi/2, (2.0, .82, 1.0), True)
    for j, z in enumerate((.95, 1.45)):
        R.spot(f"shelf{j}", "top", 0, 3.12, z, math.pi, (2.4, .30, .44), True)
    a = 233
    R.spot("benchtop", "top", 3.02*math.cos(a*D), 3.02*math.sin(a*D), .44, a*D+math.pi/2, (1.4, .36, .9), True)
    R.stand("table", "round table", "table", -1.0, -.95, 0, "supper is still laid on it", must=True)
    R.stand("stool", "stool", "seat", -.2, -1.45, 200, "pushed back by the last to get up")
    R.by_wall("chest", "household chest", "container", 3.3, 41, "the family's clothes and silver", owner="the dead family", contents="household", lock=1, must=True)
    for j, (p, a, why) in enumerate((("tall jar", 146, "oil, dried to a skin"), ("wide jar", 133, "grain gone to dust"), ("wide jar", -33, "water, long dry"), ("murk jar", -44, "salt"), ("rush rug", None, "worn through before the hearth"), ("small lidded basket", -55, "wool"))):
        if a is None:
            R.stand("rug", p, "dressing", .2, -.75, 90, why)
        else:
            R.by_wall(f"jar{j}", p, "store", 3.3, a, why)
    R.goods("supper", "table", "household", "bowls, spoons and a loaf gone hard, set for three", "bowl|bowl|beaker|dish|ladle|food bread a|beaker|bowl|candle", "full")
    R.goods("high", "shelf1", "household", "glazed bowls and a skull somebody set among them", "glazed bowl|glazed pot|skull|bottle|crock|ewer|glazed pot|glazed bowl|bottle|kothringi burial mask|crock", "full")
    R.goods("low", "shelf0", "household", "a drum, a bone flute and clay pots", "drum|saxhleel bone flute|crock|pot|bowl|beaker|pot|crock|bowl|dish|pot", "full")
    R.goods("left", "bunk0", "household", "bones and a silver necklace where she lay", "skull|gold necklace|cloak", "some")
    R.goods("right", "bunk1", "household", "a cloak folded for a pillow, a burial mask on it", "cloak|kothringi burial mask|cushion", "some")
    R.goods("bench", "benchtop", "tools", "beads half strung, and the maker's knife", "gem garnet|gem amethyst|iron dagger", "few")
    R.gives = [dict(kind="treasure", what="the chest, the necklace and the mask")]
    R.left += [dict(id="wall-s", at="zone:A", wall="s", why="the door and the beads' wall"), dict(id="wall-e", at="zone:A", wall="e", why="a bunk and a window"), dict(id="wall-w", at="zone:A", wall="w", why="a bunk and a window")]
    R.view("from the door", (.2, -2.7, 1.75), (-.2, 1.6, 1.15), 17); R.view("by the shelf", (1.3, 1.5, 1.75), (-1.4, -1.6, .7), 17)


def idol():
    """A singer a forearm high in her niche in the wall, the niche's own back behind her: she looks to -y."""
    m = V.figure("singer", 0, .05, 2200, 3, .30)
    m.boxes, m.hulls = [], []
    stones(m, [cuboid((0, .02, -.04), (.30, .24, .06), 0), cuboid((0, .34, -.12), (.80, .16, .95), 0)], "KoStone", .62, .015, .004)
    m.shade(lambda P, N: np.ones((len(P), 1))*np.array([.62, .55, .44]))          # five hundred years of hearth smoke
    X.wax(m, (0, -.10, .02), 3, 5, .07)
    return m


def housedress():
    """What five hundred years have hung in the house: roots through the hole, herbs gone to straw, a child's chimes; and the day over the hole."""
    m = Mesh()
    L.hanging(m, [(.35, 2.0, 5.3), (-.5, 2.2, 5.2), (.9, 1.6, 5.4), (.1, 2.9, 4.5)], (.9, 2.3), .040, 5, 7)
    for i, (a_, q_) in enumerate(((.3, .5), (1.5, .75), (2.6, .55), (3.8, .8), (5.1, .6))):          # the great ones fork as they come down through the hole
        b_ = np.array([.15+q_*math.cos(a_), 2.05+q_*math.sin(a_)*.8, 5.25]); tip = [b_+[.10*math.sin(3*t+i), .10*math.cos(2*t+i), -1.9*t] for t in (0, .35, .7, 1.)]
        L.limb(m, tip, .050, .008, i+5, 7, (1., .92, .76))
        for k_, t in ((1, .55), (2, .50), (2, .34)): L.limb(m, [tip[k_], tip[k_]+[.16*math.cos(a_+k_*2.1+t*9), .16*math.sin(a_+k_*2.1+t*9), -.5*t], tip[k_]+[.22*math.cos(a_+k_*2.1+t*9), .22*math.sin(a_+k_*2.1+t*9), -1.15*t]], .020, .004, i*3+k_, 5, (1., .92, .76))
    f = lambda s, z: np.stack([s, 1.9+(z-1.2), 6.0-.25*(z-1.2)], -1)
    X.day(m, f, 3.4, 3.0, 0., 0.)
    X.litter(m, (.2, .6, .012), 3.6, 3.4, 110, 3); X.litter(m, (0, -2.2, .012), 2.0, 1.6, 40, 4)
    for i, a in enumerate((48, 62, 116, 128, 152, 24, -8)):
        X.sprout(m, (3.12*math.cos(a*D), 3.12*math.sin(a*D), 0), .34+.05*(i % 3), i, (-math.cos(a*D), -math.sin(a*D)), ("fern", "broad")[i % 3 == 2])
    X.hang(m, X.herbs(1.2, 5, 3, .4, K.under(4.35, 2.62, 3.1, -1.5, 1.9)-2.95), (-1.5, 1.9, 2.95), .7)
    T.string(m, (3.16*math.cos(49*D), 3.16*math.sin(49*D), 2.1), (3.16*math.cos(30*D), 3.16*math.sin(30*D), 2.02), .16, .09, 5, (.012, .020), .004, dull=True)
    for a in (49, 30): craft.member(m, (3.13*math.cos(a*D), 3.13*math.sin(a*D), 2.06), (3.42*math.cos(a*D), 3.42*math.sin(a*D), 2.06), .03, .03, TIMBER, "beam0", arris=.004)
    X.hung(m, T.belltree(seed=8, new=True), (1.75, 1.15, 3.5), K.under(4.35, 2.62, 3.1, 1.75, 1.15))
    return m


def out(S):
    """The gate yard and the ring: what the dead left out of doors."""
    Y = Space(S, "GateYard", "The gate yard", "the first turn of the street inside the gate, where the last cart was left", "works", "nobody", outdoors=(0, -30.2, S.g(0, -30.2)), zone=(-6.5, -2.6, 6.5, 2.4), tall=5.)
    Y.arrival = [0, -2.2, 0, 0]
    for i, (p, x, y, a, why) in enumerate((("handcart on its legs", -4.4, .2, 60, "the cart they packed and never pulled"), ("tall jar", 3.6, .3, 0, "oil, long dry"), ("wide jar", 4.3, 1.1, 0, "grain, long gone"), ("crate", -2.7, 1.3, 90, "linen for the sick"), ("wide jar", -5.8, -1.3, 0, "water for whoever came"), ("tied sack", -2.2, .5, 30, "meal, gone to mould"),
                                              ("crate", 4.6, -.6, 200, "bread for the road"), ("large jar" if False else "tall jar", 3.0, 1.7, 0, "oil"), ("rope coil", -3.5, 1.7, 0, "to lash the load"), ("store barrel", 5.7, .2, -90, "ale"), ("wicker basket", -5.6, 1.3, 0, "a child's clothes"), ("wicker basket", 3.6, -1.4, 0, "tools"), ("small chest", -2.6, -1.0, 0, "somebody's savings, left in the road"))):
        role = "container" if p in ("small chest", "store barrel") else "store"
        Y.stand(f"s{i}", p, role, x, y, a, why, z=S.g(x, y-30.2)-Y.out[2], **(dict(owner="the dead family", contents="household", lock=0) if role == "container" else {}))
    Y.goods("oncart", "s12", "stores", "a drum and a cloak on the chest", "drum|cloak", "few")
    Y.left += [dict(id="way", at="zone:A", why="the street runs through")]
    O = Space(S, "RingAltar", "The ring of standing stones", "a ring open to the sky round a flat stone, where the city's four gods were sung to", "temple", "nobody", outdoors=(5.2, -10.2, TOP), zone=(-2.2, -1.9, 2.2, 1.9), tall=4.)
    O.arrival = [-1.6, -.9, 0, -1.2]
    O.spot("altar", "top", 0, 0, .90, .5, (1.7, .8, .8), True)
    O.stand("urn", "painted urn", "store", 1.45, 1.0, -90, "ashes set down by the last mourners"); O.stand("urn2", "wide jar", "store", -1.3, 1.1, -90, "beads for the dead, spilled and gone")
    O.goods("gifts", "altar", "offerings", "a bone flute, a shell and a garnet in the worn hollow", "saxhleel bone flute|shell|gem garnet", "few")
    O.left += [dict(id="open", at="zone:A", why="people stood here to sing")]
    way = [(0, y, 2.2) for y in range(-60, -27, 2)]+[((R1+6)*math.cos(a*D), (R1+6)*math.sin(a*D), 1.5) for a in range(-100, -30, 6)]+[(13*math.cos(-45*D), 13*math.sin(-45*D), 4), (18*math.cos(-45*D), 18*math.sin(-45*D), 3.4)]
    built = [(20.3*math.cos(a*D), 20.3*math.sin(a*D), 4.1) for a in (-124, -152, 176, -8, 34, 92)]
    S.grow(FOOT, [((R2+.7+.5*(i % 3))*math.cos(a*D), (R2+.7+.5*(i % 3))*math.sin(a*D)) for i, a in enumerate(range(0, 360, 4)) if abs((a+90+180) % 360-180) > 9], 3)
    S.grow(FOOT, [((R1+.7+.4*(i % 3))*math.cos(a*D), (R1+.7+.4*(i % 3))*math.sin(a*D)) for i, a in enumerate(range(0, 360, 6)) if abs((a+45+180) % 360-180) > 14], 4, built)
    S.grow(FOOT, [((20.3+4.35*math.cos(b*D))*math.cos(a*D)-4.35*math.sin(b*D)*math.sin(a*D), (20.3+4.35*math.cos(b*D))*math.sin(a*D)+4.35*math.sin(b*D)*math.cos(a*D)) for a in (-124, -152, 176, -8, 34, 92) for b in range(0, 360, 40) if abs(b-180) > 50 or a in (176, 92)], 5, way)
    road = [(float(np.interp(y, [-72, -60, -50, -41, -36], [-11, -8, -3.2, -.4, 0])), y, 2.3) for y in np.arange(-72, -35, 1.2)]
    S.grow(FOOT, [(s*(1.9+.8*(i % 3))-.35*i, -36-1.6*i) for i in range(12) for s in (-1, 1)], 6, road)
    S.grow((('tree', 11.5, 13.),), [(-14, -39), (-19, -45), (12.5, -41), (17.5, -36.5), (9, -50), (-20, -36)], 37)
    S.grow((("tree", 11., 13.), ("tree", 12., 13.), ("tallpalm", 12., 16.)), [((36.5+3.2*(i % 3))*math.cos(a*D), (36.5+3.2*(i % 3))*math.sin(a*D)) for i, a in enumerate(range(-8, 214, 5)) if abs(a-118) > 5], 31)
    S.grow(LOWPLANTS, [((35.4+2.5*(i % 4))*math.cos(a*D), (35.4+2.5*(i % 4))*math.sin(a*D)) for i, a in enumerate(range(-60, 236, 2))], 32)
    S.grow(FOOT, [(x+1.3*math.sin(y*3+x), y) for x in range(-22, 24, 3) for y in range(-58, -36, 3)], 33, way+[(x, y, 2.3) for y in np.arange(-72, -35, 1.2) for x in [float(np.interp(y, [-72, -60, -50, -41, -36], [-11, -8, -3.2, -.4, 0]))]])
    S.grow((('tree', 11., 13.),), [(13.4*math.cos(a*D), 13.4*math.sin(a*D)) for a in (62, 116, 152)]+[(r*math.cos(a*D), r*math.sin(a*D)) for r, a in ((24.6, 76), (24.2, 109), (24.4, 152), (24.3, 203), (24.6, -34), (24.4, 48), (20.3, -8), (20.2, 176), (30, -128), (31, -58), (32, 200), (31.5, -20))], 36)
    S.forest(37, 80, 95, 21, gaps=[(253, 272)], clear=[(-13, -52, 5), (42, -44, 9), (-24, 42, 5)])
