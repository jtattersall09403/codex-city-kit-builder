"""Scene three: a landing of Blackrose. A tavern on tall stilts stands over a drowned fox-folk dome, and its cellar is the dome; a shop fills half of another on the shore."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_lake as Q
import den_turf as T
import land
from den_stock import G, R as S, STONE, craft
from lite import works
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it, moved

CX, CY = land.AT["lake"]
KEEP, HIDE = "the tavern-keeper", "the hide buyer"
BED = lambda x, y: float(land.ground(CX+x, CY+y))
FL = 4.0                                                    # the tavern's floor
DR, DH, D0 = 4.9, 5.9, -2.75                                # the old dome: radius, height, foot
HOUSE = dict(long=10.4, wide=6.6, z=FL, wall=2.3, roof=2.75, door=("s", 3.1), windows=[("s", -.4), ("s", -3.4), ("n", 1.6), ("n", -2.2), ("e", 1.2), ("w", -1.4)], seed=4)
WELL = (-4.55, .55, -.75, 1.85)                             # the hole in its floor, over the stair
HALF = (13.5, 20.2)                                         # the half dome's middle, on the shore
HR, HH, CUT = 4.2, 4.0, 1.1


def SCENE(v):
    k = "lake"
    return dict(id="lake-tavern", key=k, title="A landing at Blackrose", peoples=["lake-people", "lilmothiit"], review=True, line="The lake people of Blackrose built their tavern on stilts over a drowned house of the fox-folk. Its cellar is the old stone room, with the lake standing in it, and a swimmer can leave by the old door.", radius=36, rooms=["LakeTavern", "HalfShop"], start=(8.5, 18.5, 200.), hour="dusk",
                views=[v(k, "from the landing", (9.3, -11.6, 2.75), (-.5, .5, 4.6), 22), v(k, "from the shore", (4.6, 18.6), (-1.5, 2., 4.6), 24), v(k, "from a boat", (-17., -13.5, 1.0), (-2., 1., 3.6), 26), v(k, "the half dome", (11.4, 13.6), (13.6, 19.6, 3.0), 20), v(k, "under the tavern", (6.9, 4.5, .75), (-.5, .2, 1.4), 20), v(k, "from the lake", (17., -15., 1.4), (0., 4., 4.4), 28)],
                inside=[("LakeTavern", "s_lake", "tavern"), ("HalfShop", "s_lake", "half")], stands_for=["blackrose", "blackrose-prison", "shalaia", "lujei", "ka-asei", "amalaja"],
                covers=["stone-dome", "half-front", "stone-door", "stilts", "lake-house", "deck", "floor-hatch", "far-lamps", "drying", "bar", "flood", "clay-shelf", "store-jars", "murals"])


def swell(x, y):
    return BED(x, y)


def outside(s):
    s.section = "lake"
    o = np.array([CX, CY, 0.])
    # the old domes
    d = F.Chamber((0, 0, D0), DR, DH, "stone", 41, floor=False, outer=True, open_=2.75, up=.05)
    d.gate(math.pi, "two", h=2.0, reach=DR-.2)
    m = Mesh()
    d.gates_shown = False
    d.build(m)
    broken(m, d, 2.75, 41)
    s.put("StoneDome", m, o, 0., "building")
    m = Mesh()
    Q.stone_door(m, (-DR-.12, 0, D0), math.pi, 1.5, 2.0)
    s.put("StoneDoor", m, o)
    dr = np.array([-DR+.25, 0, D0])
    s.put("DrownedDoor", Q.door(1.48, 2.02, 3), o+dr, math.pi)
    s.slot("lake/drowned", "StoneDome", "DrownedDoor", o+dr, math.pi, 2.0, "the fox-folk's own door, two metres under the lake")
    d = F.Chamber((0, 0, 0), 4.4, 4.0, "stone", 42, floor=False, outer=True)      # one that lies whole under the water
    d.gate(-1.1, "two", h=2.0, reach=4.2)
    m = Mesh()
    d.build(m)
    Q.stone_door(m, d.dir(-1.1)*4.5, -1.1, 1.5, 2.0)
    z = BED(-14.5, 8.)
    s.put("StoneDomeWhole", m, o+[-14.5, 8., z-1.35], 0., "building")
    d = F.Chamber((0, 0, 0), 3.4, 3.2, "stone", 43, floor=False, outer=True)       # and one to its crown in the shore's mud
    m = Mesh()
    d.build(m)
    s.put("StoneDomeSunk", m, o+[-7.5, 20.6, BED(-7.5, 20.6)-1.7], 0., "building")
    # the tavern
    h = Q.House(**HOUSE)
    m = Mesh()
    h.outside(m)
    s.put("LakeHouse", m, o, 0., "building")
    m = Mesh()
    h.legs(m, BED, (CX*0, 0), 4, 3, skip=lambda x, y: math.hypot(x, y) < 4.7, seed=2)
    for t in np.arange(8)*math.tau/8+.3:                    # short legs stand on the old stone itself
        p = np.array([3.6*math.cos(t), min(3.1, max(-3.1, 3.6*math.sin(t))), 0])
        r = math.hypot(*p[:2])
        z = D0+DH*math.sin(math.acos(min(1, r/DR)**(1/.52)))-.1
        F.limb(m, [[*p[:2], z], [*p[:2], FL-.1]], [.10, .085], G, "beam0", 7, .95)
        craft.turned(m, (*p[:2], z-.04), (0, 0, 1), [(0, .2), (.10, .19)], G, "board0", 8, .8)
    s.put("LakeLegs", m, o, 0., "building")
    m = Mesh()                                              # a skirt of mats from the broken crown to the floor: it keeps the lake's wind out of the cellar
    from lite import cover
    A = np.linspace(0, math.tau, 13)
    for i in range(12):
        a, b = 2.86*np.array([math.cos(A[i]), math.sin(A[i])]), 2.86*np.array([math.cos(A[i+1]), math.sin(A[i+1])])
        cover.mat_over(m, [(*a, FL-.08), (*b, FL-.08), (*b*1.03, 2.70), (*a*1.03, 2.70)], S, fringe=.18, col=.85, seed=i, out=(a[0], a[1], 0))
    s.put("CellarSkirt", m, o)
    p = np.array([HOUSE["door"][1], -h.Y-.05, FL])
    s.put("LakeDoor", Q.door(seed=1), o+p, -H)
    s.slot("lake/tavern", "LakeHouse", "LakeDoor", o+p, -H, 2.1, "the tavern's door")
    # decks: a gallery before the door, a stair down to the landing, the walk to the shore
    m = Mesh()
    Q.deck(m, [(-5.2, -4.85), (5.4, -4.85), (5.4, -3.40), (-5.2, -3.40)], FL-.02, BED, (0, 0), (1, 0), 2.4, 1)
    Q.rail(m, [(-5.1, -3.5), (-5.1, -4.78), (5.32, -4.78)], FL, gaps=[(1.2+7.0, 1.2+8.6)])
    s.put("LakeGallery", m, o, 0., "building")
    m = Mesh()
    LZ = 1.05
    Q.deck(m, [(-2.6, -12.6), (10.4, -12.6), (10.4, -8.7), (-2.6, -8.7)], LZ, BED, (0, 0), (1, 0), 2.5, 2)
    Q.deck(m, [(7.1, -8.7), (8.7, -8.7), (8.7, 7.), (7.1, 7.)], LZ, BED, (0, 0), (0, 1), 2.6, 3)
    Q.deck(m, [(7.1, 7.), (8.7, 7.), (11.9, 16.6), (10.3, 17.2)], LZ, BED, (0, 0), (.32, 1), 2.6, 4)
    Q.rail(m, [(-2.5, -8.8), (-2.5, -12.5), (10.3, -12.5), (10.3, -8.8)], LZ, gaps=[(5.4, 8.3)])
    Q.rail(m, [(8.62, -8.6), (8.62, 6.9), (11.7, 16.2)], LZ)
    s.put("LakeLanding", m, o, 0., "building")
    m = Mesh()
    Q.flight(m, (2.85, -8.95, LZ), (2.85, -4.88, FL-.02), 1.2, 1)
    s.put("LakeStair", m, o)
    b = works.boat(5.0, 1.35, .55, G, "lapped", S)
    s.put("LakeBoat", b, o+[4.6, -13.9, 0], .08)
    s.put("LakeBoat", b, o+[-9.4, -4.2, 0], 1.9)
    s.put("LakeLadder", works.ladder(1.6, G, S), o+[4.2, -12.65, -.45], 0.)
    s.glows = []
    for i, (x, y, t, h_) in enumerate(((10.7, -12.8, 2.6, 3.9), (-13.5, -9., .5, 4.4), (-19., 6., -.4, 4.7), (6.9, 9.6, 3.6, 3.8), (21., -4., 2.9, 4.6))):
        m = Mesh()
        p = Q.lamp_pole(m, (0, 0, .3), BED(x, y), h_, i, .75, t)
        s.put(f"LampPole{i}", m, o+[x, y, 0])
        s.lamp(f"lake-lamp-{i}", o+[x, y, 0]+p)
    m = Mesh()
    p = np.array([4.3, -3.55, FL+2.05])
    F.limb(m, [p+[0, .15, .12], p+[0, -.35, .16], p+[0, -.4, .05]], .03, G, "beam1", 6)
    L = K.lantern(m, p+[0, -.4, .05], .38, .14)
    s.put("DoorLamp", m, o)
    s.lamp("lake-door-lamp", o+L)
    m = Mesh()
    Q.skin_rack(m, (-.9, -11.6, LZ), H, 2.6, 2.1, 1)
    Q.skin_rack(m, (17.6, 15.9, 0), .9, 2.4, 2., 3, foot=-BED(17.6, 15.9)+.2)
    s.put("SkinRacks", m, o)
    # a net-drying loft: four stories of nothing but poles, the lake people's second outline
    m = Mesh()
    t = Q.House(3.6, 3.0, 5.2, 0., 1.7, None, (), 9, hoops=1.2, over=.4)
    t.wall = .0
    t.floor(m)
    t.roofing(m, 3, .12)
    t.legs(m, BED, (-13., -1.), 2, 2)
    for x in (-1.7, 1.7):
        for y in (-1.4, 1.4):
            F.limb(m, [(x, y, 5.0), (x, y, 5.55)], .07, G, "beam0", 6)
    for z in (2.0, 3.7):
        for k in (-1, 1):
            F.limb(m, [(-2.1, k*1.55, z), (2.1, k*1.55, z+.05)], .045, G, "beam1", 6)
    Q.skin_rack(m, (0., 0., 5.2), H, 2.6, 1.15, 5, foot=0.)
    for i in range(3):
        cover.mat_over(m, [(-1.1+i*1.1, -1.58, 3.72), (-.25+i*1.1, -1.58, 3.72), (-.25+i*1.1, -1.60, 2.35), (-1.1+i*1.1, -1.60, 2.35)], S, sag=.03, fringe=.2, seed=i, out=(0, -1, 0))
    s.put("DryingLoft", m, o+[-13., -1., 0], 0., "building")
    lad = works.ladder(5.2, G, S)
    s.put("LoftLadder", lad, o+[-13.+2.05, -1., .0], H)
    # half a dome, and its front
    hx, hy = HALF
    g = BED(hx, hy-1.5)
    d = F.Chamber((0, 0, 0), HR+.45, HH+.40, "stone", 44, floor=False, outer=True)
    line = d.slice(-H, CUT)
    m = Mesh()
    d.build(m)
    inner = F.Chamber((0, 0, 0), HR, HH, "stone", 44, floor=False)
    li = inner.slice(-H, CUT)
    f = lambda L_, off=0.: np.array([[x, -CUT-off, z] for x, z in L_])
    n = 40
    re = lambda L_: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(L_)), L_[:, k]) for k in (0, 1)], -1)
    F.loft(m, STONE, f(re(line)), f(re(li)), 4., (.9, .88, .82), 1, away=(0, -30, 2.), inside=True)
    s.put("HalfDome", m, o+[hx, hy, g], 0., "building")
    m = Mesh()
    Q.half_front(m, (0, 0, 0), -H, li, "skin", door=(1.5, 1.12, 2.14), windows=(-1.35,), seed=3)
    s.put("HalfFront", m, o+[hx, hy-CUT, g])
    p = np.array([hx-(-1.5), hy-CUT-.05, g])                # across is counted the other way about seen from the front
    p[0] = hx+K.side(-H)[0]*1.5
    s.put("LakeDoor", Q.door(seed=1), o+p, -H)
    s.slot("lake/half", "HalfDome", "LakeDoor", o+p, -H, 2.1, "the hide buyer's door")
    m = Mesh()
    r = F.Run([(CX+x, CY+y, 0) for x, y in ((11., 16.6), (12.6, 17.8), (14.2, 18.6))], (1.8, 1), step=.6, floor=False)
    X = np.linspace(-1, 1, 6)
    P = r.P[:, None]+r.S[:, None]*(X[None, :, None]*1.1)
    P[..., 2] = land.ground(P[..., 0], P[..., 1])+.03
    m.grid("LmFloor", P, P[..., :2]/4, .85, True, back=bool(np.cross(P[1, 1]-P[1, 0], P[2, 0]-P[1, 0])[2] < 0))
    s.put("ShorePath", moved(m, (CX, CY, 0)), (CX, CY, 0.))
    rng = np.random.default_rng(6)
    for i in range(34):
        x, y = rng.uniform(-30, 32), rng.uniform(17.5, 33)
        if BED(x, y) > .5 and math.hypot(x-hx, y-hy) > 6 and not (9 < x < 16 and y < 20) and math.hypot(x+7.5, y-20.6) > 4:
            s.plant("leafy" if i % 2 else "fern", CX+x, CY+y, rng.uniform(.6, 1.3), i)
    for x, y, k, t in ((-22, 27, "tree", 12.), (26, 27, "tree", 11.), (3, 31, "banana", 7.), (-14, 31, "tallpalm", 13.)):
        s.plant(k, CX+x, CY+y, t, x)
    s.water.append(dict(id="show-lilmothiit/lake", what="the lake: brown, slow, two and a half metres deep here", level=0., at=land.world(CX, CY, 0), outline=[land.world(CX+a, CY+b)[:2] for a, b in ((-60, -60), (60, -60), (60, 18), (-60, 18))], flow=0))


def broken(m, d, r, seed, low=.35):
    """The ragged ring where a stone crown fell: loose blocks on the edge, the wall's thickness seen."""
    g = np.random.default_rng(seed)
    z = float(np.interp(-r, -d.r_[:-3], d.z_[:-3]))
    A = np.linspace(0, math.tau, 25)
    out = np.array([d.at+d.dir(a)*(r+.02)*1.10+[0, 0, z+.02] for a in A])
    inn = np.array([d.at+d.dir(a)*(r-.10)+[0, 0, z+.06] for a in A])
    F.loft(m, STONE, out, inn, 4., .85, 1, away=d.at+[0, 0, 30.], inside=True)
    for i in range(15):
        a = i*math.tau/15+g.uniform(-.1, .1)
        p = d.at+d.dir(a)*(r+g.uniform(-.02, .10))+[0, 0, z-.03]
        m.box(STONE, p, (g.uniform(.28, .4), g.uniform(.4, .75), g.uniform(.12, .34)), a+g.normal(0, .1), g.uniform(.7, 1.))


def landing(s):
    S_ = Space(s, "LakeLandingSpace", "The landing", "where boats tie up below the tavern: hides on a rack, casks that wait for the stair, a bench", CX+4.2, CY-10.7, (5.6, 1.7), use="quay", whose=KEEP, z=1.05)
    S_.reserve("casks", "store", .7, 1.25, math.pi, (1.15, .4, .75), reach=.2)
    S_.reserve("crates", "store", 4.9, -1.2, H*.98, (.95, .42, .72), reach=.2)
    S_.reserve("bench", "seat", -2.6, 1.3, math.pi, (1., .4, .5), reach=.2)
    S_.reserve("fish", "store", -4.1, 1.2, math.pi, (.9, .8, 1.05), reach=.2)
    S_.reserve("rope", "store", 2.6, -1.35, 0., (.5, .5, .2), reach=.2)
    S_.reserve("net", "store", 5.0, .9, H, (.6, .35, 1.2), reach=.2)
    S_.things += [it("casks", "stack of small casks", "store", "swamp spirits, up from a boat this morning", KEEP, fills="casks"), it("crates", "stack of crates", "store", "saltrice, for the tavern", KEEP, fills="crates"), it("bench", "short street bench", "seat", "for whoever waits for a canoe", "free", fills="bench"),
                  it("fish", "fish basket", "store", "gar, still moving", KEEP, fills="fish"), it("rope", "rope coil", "store", "a boat's line", KEEP, fills="rope"), it("net", "rope and net on a post", "store", "a net that wants mending", KEEP, fills="net"),
                  goods("by-bench", None, "stores", "a bottle and a hat somebody forgot", "free", "bottle|hat", against="n", along=.12, wide=.8, **{"in": "zone:A"})]
    S_.write((3.9, 1.2, math.pi), "the way from the stair to the boats")


def tavern():
    R = Room("LakeTavern", "The tavern over the drowned house", "one long boarded room under a roof of eel skins, and below its floor the round stone room of the fox-folk, waist deep in the lake", "inn", KEEP, ((.080, .070, .058), (.040, .036, .030), (.066, .058, .048)), "the way from the door to the counter, and room to dance")
    h = Q.House(**HOUSE)
    m = Mesh()
    h.inside(m, WELL)
    R.put("TavernRoom", m, big="room")
    d = F.Chamber((0, 0, D0+.15), DR-.55, DH-.45, "stone", 41, open_=2.45, up=.1)
    d.gate(math.pi, "two", h=2.0, reach=DR-.3)
    A = [K.shelf(d, .95, 3.85, 1.5), K.shelf(d, 2.1, 3.85, 1.5), K.shelf(d, 5.35, 3.65, 1.5)]
    m = Mesh()
    d.build(m)
    from lite import cover
    T_ = np.linspace(0, math.tau, 13)
    z1 = d.at[2]+float(np.interp(-2.45, -d.r_[:-3], d.z_[:-3]))
    for i in range(12):                                     # the mat skirt, seen from inside, on its poles
        a, b = 2.62*np.array([math.cos(T_[i]), math.sin(T_[i])]), 2.62*np.array([math.cos(T_[i+1]), math.sin(T_[i+1])])
        cover.mat_over(m, [(*a, FL-.1), (*b, FL-.1), (*b, z1-.05), (*a, z1-.05)], S, fringe=0., hem=False, thick=.02, col=.62, seed=i, out=(-a[0], -a[1], 0))
        F.limb(m, [(*a*.97, z1), (*a*.97, FL-.05)], .045, G, "beam0", 6, .75)
    K.painting(m, d, 4.05, 3.1, 1.9, 1.6, "hearth")
    R.put("DrownedRoom", m, big="room")
    m = Mesh()
    Q.stone_door(m, (-DR+.62, 0, D0+.15), 0., 1.5, 2.0)
    R.put("StoneDoorIn", m)
    p = np.array([-DR+.22, 0, D0+.15])
    R.put("DrownedDoor", Q.door(1.48, 2.02, 3), p, 0.)
    R.door("lake/drowned", "DrownedDoor", "", p, 0., 1.48, 2.0, "out under the lake")
    # the cellar's deck: half the round, a hand over the water, and the stair up through the floor
    CZ = .32
    m = Mesh()
    a = np.linspace(-.62, math.pi+.62, 20)
    rr = d.rz(CZ-d.at[2])-.06
    Q.deck(m, [(rr*math.cos(t), rr*math.sin(t)) for t in a], CZ, lambda x, y: d.at[2], (0, 0), (1, 0), 2.0, 5)
    x0, x1 = rr*math.cos(a[-1]), rr*math.cos(a[0])
    y = rr*math.sin(a[0])
    Q.rail(m, [(x0+.1, y+.06), (x1-.1, y+.06)], CZ, gaps=[(3.2, 4.5)])
    R.put("CellarDeck", m)
    m = Mesh()
    Q.flight(m, (.15, 1.2, CZ), (WELL[0]+.02, 1.2, FL), 1.05, 4)
    R.put("CellarStair", m)
    m = Mesh()
    Q.rail(m, [(WELL[2]+.06, WELL[1]-.02), (WELL[0]+.75, WELL[1]-.02)], FL)
    Q.rail(m, [(WELL[2]+.06, WELL[1]), (WELL[2]+.06, WELL[3])], FL)
    Q.rail(m, [(WELL[2]+.06, WELL[3]), (WELL[0]+.1, WELL[3])], FL)
    R.put("WellRail", m)
    p = np.array([HOUSE["door"][1], -h.Y+.03, FL])
    R.put("LakeDoor", Q.door(seed=1), p, H)
    R.door("lake/tavern", "LakeDoor", "", p, H, *Q.DOOR, "out to the gallery")
    # a warm bowl of coals on a stone, under a hole in the roof; lamps; what hangs
    m, L = Mesh(), []
    for x, y, z in ((3.3, .6, 2.55), (.6, -1.4, 2.6), (-2.6, -1.5, 2.55)):
        q = np.array([x, y, FL+z])
        craft.rope(m, [q+[0, 0, 1.6*(1-.2)], q], .010, S, sides=4, tail=False)
        L.append(K.lantern(m, q, .44, .16))
    q = np.array([1.5, 1.9, FL+2.75])
    L.append(K.lantern(m, q, .36, .13))
    for i, (x, y, k) in enumerate(((1.75, .9, "eel"), (-.55, -.4, "hide"))):
        from lite import wares
        z = FL+h.wall+.02
        m.add(wares.cloth([(x-.02, y-.40, z), (x-.02, y+.40, z), (x+.06, y+.38, z-.72), (x+.06, y-.38, z-.72)], K.dyes(), k, sag=.03, hem="raw", seed=i))
    R.put("TavernLamps", m)
    for i, p in enumerate(L):
        R.lamp(f"lamp-{i+1}", p)
    R.day("hatch", (-2.7, 1.2, FL+2.), (-1.4, 1.0, .3), 500, (1., .74, .48), 5., 1.0, .3, "lamplight that falls down the stair")
    R.glow("under-door", (-3.6, 0., -1.2), 120, (.42, .72, .66), 5., .5, "the lake's own light, in at the drowned door")
    R.glow("under-water", (0.6, -2.2, -.9), 90, (.36, .62, .58), 5., .6, "the same, off the floor")
    for i, (x, y) in enumerate(((-.4, -3.05), (-3.4, -3.05), (1.6, 3.05), (-2.2, 3.05))):
        R.glow(f"window-{i+1}", (x, y, FL+1.5), 26, (1., .66, .40), 3., .3, "the last of the day in oiled skin")
    ring = [((d.R+.1)*math.cos(t), (d.R+.1)*math.sin(t)) for t in np.linspace(0, math.tau, 32, endpoint=False)]
    R.pools = [(ring, 0., (.16, .27, .24))]
    R.water = [dict(id="cellar-water", level=0., depth=2.6, what="the lake, in the old room: clear enough to see the floor by the door's light", outline=[[round(x, 2), round(y, 2)] for x, y in ring])]
    R.zones += [dict(zone="A", lo=[-h.X, -h.Y, FL], hi=[h.X, h.Y, FL+2.3], floor=round(4*h.X*h.Y, 1), headroom=2.3), dict(zone="C", lo=[-3.1, -.6, CZ], hi=[3.1, 3.1, CZ+2.], floor=26., headroom=2.)]
    R.left += [dict(id=f"wall-c-{k}", at="zone:C", wall=k, why="the round stone wall of the old house, with its shelves") for k in "nesw"]
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    X, X0, Y0 = R.things, h.X-.14, h.Y-.14
    rs = lambda i, piece, x, y, a, role, why, who=KEEP, z=FL: (R.reserve(i, role, x, y, a, tuple(round(v+.03, 2) for v in __import__("rec").PIECES[piece]["size"]), z), X.append(it(i, piece, role, why, who, fills=i)))
    rs("counter", "counter", 2.55, 1.16, math.pi, "table", "between the keeper and the room")
    rs("counter-2", "counter", .58, 1.16, math.pi, "table", "the same, where food is handed over")
    rs("shelf-back", "wide shop shelves", 2.75, Y0-.18, math.pi, "store", "bottles and cups, behind the keeper")
    rs("shelf-back-2", "narrow barrel stand", 3.75, Y0-.36, math.pi, "store", "the cask that is open")
    rs("burner", "wood burner", X0-.42, -1.75, H, "station", "fish stew, all day")
    rs("table-1", "round table", -.55, -1.35, 0., "table", "for four who know each other", "free")
    rs("table-2", "square table", -3.35, -1.75, 0., "table", "for cards", "free")
    rs("table-3", "small table", 4.35, -.1, H, "table", "for one who watches the door", "free")
    for i, (t, side_) in enumerate((("table-1", "left"), ("table-1", "right"), ("table-1", "back"), ("table-2", "right"), ("table-2", "back"), ("table-3", "right"))):
        X.append(it(f"stool-{i+1}", "stool", "seat", "a seat", "free", at=t, side=side_, gap=.10))
    rs("bench", "back bench", -X0+.35, -.35+.05, -H, "seat", "under the hoops, for a long evening", "free")
    rs("cask-1", "store barrel", 4.6, Y0-.4, math.pi, "store", "spirits")
    rs("basket-w", "small lidded basket", 1.6, -2.95, 0., "store", "candle ends")
    rs("sack-1", "tied sack", -4.75, 2.85, math.pi, "store", "saltrice, by the stair's head")
    rs("rug-1", "woven rug", -.55+1.9, -1.35-.3, H, "dressing", "won at cards")
    rs("urn", "tall jar", -4.75, -2.85, 0., "store", "drinking water, off the roof")
    rs("basket-f", "flat basket" if False else "small wide basket", -1.55, -2.95, 0., "store", "shells of what was eaten")
    rs("c-sack", "tied sack", -.75, 2.9, math.pi, "store", "roots", z=CZ)
    rs("net", "rope and net on a post", -X0+.25, -1.6, -H, "store", "a customer's")
    rs("c-cask", "wide barrel stand", 1.75, 2.35, math.pi-.55, "store", "it stays cold here all summer", z=CZ)
    rs("c-crate", "stack of crates", 3.05, .45, H, "store", "saltrice, over the water", z=CZ)
    rs("c-chest", "small chest", .25, 3.35-.1, math.pi, "chest", "", z=CZ)
    X.pop()
    X += [box("c-chest", "small chest", "treasure", 3, "what the keeper finds on the old floor when the lake is low; the keeper has the key", KEEP, fills="c-chest"),
          goods("on-counter", "counter", "for sale", "beakers, a bottle and a bowl of stew", KEEP, "beaker|bottle|murkmire stew|ale", "some"), goods("on-counter-2", "counter-2", "for sale", "eel, flatbread and a chowder", KEEP, "eelfin meat cooked|saltrice flatbread|mud chowder|dish", "some"),
          goods("on-back", "shelf-back", "for sale", "bottles, ale, bog brew and cups", KEEP, "bottle|bog brew|ale|beaker|sujamma poisoned", "full"), goods("on-1", "table-1", "kitchen", "three beakers and a candle", "free", "beaker|bowl|candle|bottle", "some"), goods("on-2", "table-2", "household", "coins, a beaker and a dagger stuck by its point", "free", "coin|beaker|iron dagger", "some"),
          goods("on-3", "table-3", "kitchen", "one bottle, one beaker", "free", "bottle|beaker", "few"), goods("c-shelf-0", "shelf-0", "stores", "cheese and garlic, in the fox-folk's niche", KEEP, "cheese|garlic|food leek", "some"), goods("c-shelf-1", "shelf-1", "stores", "eggs and roots", KEEP, "egg|root|mushroom", "some"),
          goods("c-shelf-2", "shelf-2", "offerings", "over the water, where only a swimmer reaches: a garnet that somebody left the fox", "free", "gem garnet|beaker", "few")]
    R.people = [dict(who=KEEP, at="counter", side="back", does="pours")]
    R.gives = dict(who=KEEP, before="a door over the lake", use="inn", open="by day", lock="none", gives=[dict(kind="service", what="a meal, a drink and talk", new=False, at=["counter"]), dict(kind="treasure", what="the keeper's finds", new=False, at=["c-chest"]), dict(kind="way", what="a way out under the lake", new=False, at=["door-1"])], why="a stair in a tavern's floor goes down into somebody else's house")
    R.view("from the door", (3.25, -2.45, FL+1.62), (-2.4, 1.1, FL+1.2), 18)
    R.view("from the counter", (1.6, 2.35, FL+1.62), (-1.2, -2.6, FL+1.1), 18)
    R.view("down the stair", (-4.75, 1.2, FL+1.6), (-.4, 1.2, .9), 17, .3)
    R.view("in the drowned room", (1.9, .75, CZ+1.62), (-2.9, -.9, .5), 16, .4)
    R.view("from the water", (2.2, -2.6, .55), (-1.0, 1.9, 1.3), 17, .4)
    return R


def half():
    R = Room("HalfShop", "The hide buyer's half house", "half a stone room of the fox-folk, shut with planks and eel skin, its niches full of the buyer's goods", "shop", HIDE, ((.080, .072, .060), (.040, .036, .030), (.066, .060, .050)), "where a hunter lays out his hides to be counted")
    c = F.Chamber((0, 0, 0), HR, HH, "stone", 44)
    li = c.slice(-H, CUT)
    A = [K.shelf(c, t, z, w) for t, z, w in ((.42, .95, 1.5), (1.15, .95, 1.5), (2.02, .95, 1.5), (2.75, .95, 1.5), (1.58, 1.72, .9))]
    m = Mesh()
    c.build(m, solid=False)
    m.solid((0, 1.4, -.2), (2*HR, 5.2, .4))
    n = 11
    for i in range(n):
        t = -.22+(math.pi+.44)*(i+.5)/n
        low = [q[1] for q in c.niches if abs(math.remainder(t-q[0], math.tau)) < np.ptp(q[2][:, 0])/2/HR+.05]
        z = min(low, default=2.6)
        m.solid(c.dir(t)*(HR+.14)+[0, 0, z/2], (.28, (HR+.14)*(math.pi+.44)/n, z), t)
    for x in (-3.4, 3.4):
        K.roots(m, c, 1, 3, (.3, .5))
    R.put("HalfRoom", m, big="room")
    m = Mesh()
    Q.half_front(m, (0, -CUT, 0), -H, li, "plank", door=(1.5, 1.12, 2.14), windows=(-1.35,), inner=True, seed=3)
    R.put("HalfFrontIn", m)
    p = np.array([K.side(-H)[0]*1.5, -CUT+.03, 0])
    R.put("LakeDoor", Q.door(seed=1), p, H)
    R.door("lake/half", "LakeDoor", "", p, H, 1.12, 2.14, "out to the shore")
    m = Mesh()
    F.limb(m, [(-3.3, .3, 2.62), (0, .35, 2.70), (3.3, .3, 2.62)], .055, G, "beam0", 7, .9)
    from lite import wares
    for i, (x, k) in enumerate(((-2.6, "eel"), (-1.75, "hide"), (-.95, "eel"), (2.3, "hide"))):
        m.add(wares.cloth([(x-.36, .32, 2.72), (x+.36, .32, 2.72), (x+.34, .40, 2.02), (x-.34, .40, 2.02)], K.dyes(), k, sag=.02, hem="raw", seed=i))
    L = [K.lantern(m, (.55, .35, 2.66), .4, .15), K.lantern(m, (-1.5, 2.2, 3.05), .4, .15)]
    craft.rope(m, [(-1.5, 2.2, 3.4), (-1.5, 2.2, 3.05)], .009, S, sides=4, tail=False)
    R.put("HalfFit", m)
    for i, p in enumerate(L):
        R.lamp(f"lamp-{i+1}", p)
    R.glow("window", (K.side(-H)[0]*-1.35, -CUT+.3, 1.5), 40, (1., .68, .42), 3.5, .3, "the last of the day in oiled skin")
    R.zones.append(dict(zone="A", lo=[-3.0, -CUT, 0.], hi=[3.0, 2.9, 2.4], floor=36., headroom=2.4))
    for k in "nesw":
        R.left.append(dict(id=f"wall-{k}", at="zone:A", wall=k, why="the round wall and its niches" if k != "s" else "the plank front, its door and its window"))
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    X = R.things
    PC = __import__("rec").PIECES
    rs = lambda i, piece, x, y, a, role, why, who=HIDE: (R.reserve(i, role, x, y, a, tuple(round(v+.03, 2) for v in PC[piece]["size"]), 0.), X.append(it(i, piece, role, why, who, fills=i)))
    rs("counter", "counter", .55, 1.05, math.pi, "table", "hides are turned over and priced on it")
    rs("frame", "cloth rack", -3.05, .35, -H-.0, "store", "tanned skins by the yard")
    st = lambda *q: [R.stand(c, t, p, w, HIDE, i[0] if i else None) for t, p, w, *i in q]
    st((1.57, "household chest", "his money", "chest"), (.80, "wide basket", "claws"), (2.42, "deep basket", "eel skins in salt"), (.12, "store barrel", "tanning bark"), (.42, "small crate", "salt"), (2.80, "tied sack", "salt"), (2.02, "small lidded basket", "teeth, sorted"), (1.15, "small wide basket", "horn"), (3.05, "tall jar on a foot", "oil"))
    k = next(i for i, q in enumerate(X) if q["id"] == "chest")
    X[k] = box("chest", "household chest", "stock", 3, "his money and the best skins; he wears the key", HIDE, fills="chest")
    X += [it("stool", "stool", "seat", "his own", HIDE, at="counter", side="left", gap=.15), it("rug", "rush rug", "dressing", "where hides are thrown down", HIDE, at="counter", side="front", gap=.25),
          goods("on-counter", "counter", "for sale", "a crocodile's hide, a pair of scales' worth of claws, a pen", HIDE, "crocodile pelt|swamp leviathan claws|pen|coin", "some"), goods("s0", "shelf-0", "for sale", "scales and chitin", HIDE, "slaughterfish scales|mudcrab chitin|ripper eel scales", "full"), goods("s1", "shelf-1", "for sale", "leather", HIDE, "leather|leather strips|gwar hide", "full"),
          goods("s2", "shelf-2", "for sale", "teeth and tusks", HIDE, "tusk|lizard tooth|claw", "full"), goods("s3", "shelf-3", "tools", "a dagger, wax and a broom's head", HIDE, "iron dagger|wax|hammer", "some"), goods("s4", "shelf-4", "offerings", "a turtle's shell that is not for sale", HIDE, "turtle shell|candle", "few")]
    R.people = [dict(who=HIDE, at="counter", side="back", does="buys hides")]
    R.gives = dict(who=HIDE, before="half a house", use="shop", open="by day", lock="none", gives=[dict(kind="service", what="buys hides, sells leather", new=False, at=["counter"])], why="the other half fell in the lake")
    R.view("from the door", (-.9, -.55, 1.62), (.5, 2.6, 1.25), 17)
    R.view("from the back", (1.9, 2.75, 1.62), (-1.0, -.9, 1.35), 17)
    return R
