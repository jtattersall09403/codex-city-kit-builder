"""Scene three: a landing of Blackrose. A tavern on tall stilts stands over a drowned fox-folk dome, and its cellar is the dome; a shop fills half of another on the shore."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_green as E_
import den_lake as Q
import den_rich as R_
import den_room as M_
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
CZ_ = .32                                                   # the cellar's deck
DR, DH, D0 = 4.9, 5.9, -2.75                                # the old dome: radius, height, foot
HOUSE = dict(long=10.4, wide=6.6, z=FL, wall=2.3, roof=2.75, door=("s", 3.1), windows=[("s", -.4), ("s", -3.4), ("n", 1.6), ("n", -2.2), ("e", 1.2), ("w", -1.4)], seed=4)
WELL = (-4.55, .55, -.75, 1.85)                             # the hole in its floor, over the stair
HALF = (13.5, 20.2)                                         # the half dome's middle, on the shore
HR, HH, CUT = 4.2, 4.0, 1.1


def SCENE(v):
    k = "lake"
    return dict(id="lake-tavern", key=k, title="A landing at Blackrose", peoples=["lake-people", "lilmothiit"], review=True, line="The lake people of Blackrose built their tavern on stilts over a drowned house of the fox-folk. Its cellar is the old stone room, with the lake standing in it, and a swimmer can leave by the old door.", radius=36, rooms=["LakeTavern", "HalfShop"], start=(8.5, 18.5, 200.), hour="night",
                views=[v(k, "from the landing", (9.3, -11.6, 2.75), (-.5, .5, 4.6), 22), v(k, "from the shore", (4.6, 18.6), (-1.5, 2., 4.6), 24), v(k, "from a boat", (-17., -13.5, 1.0), (-2., 1., 3.6), 26), v(k, "the half dome", (15.4, 12.8), (13.5, 19.6, 3.0), 20), v(k, "under the tavern", (5.6, 6.6, .75), (-.6, .2, 1.6), 20), v(k, "from the lake", (17., -15., 1.4), (0., 4., 4.4), 28)],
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
    M_.carved_band(m, d, 3.10, .62, None, None, 0, .07, outside=True)
    M_.carved_band(m, d, 4.35, .42, None, None, 1, .05, outside=True)
    g = np.random.default_rng(6)
    for i in range(90):                                     # weed at the water's line, moss and ferns that have rooted in its joints
        t, z = g.uniform(0, math.tau), (2.72 if i % 2 else g.uniform(3.6, 5.2))
        p = d.at+d.dir(t)*(d.rz(z)+.03)+[0, 0, z]
        q = d.side(t)*g.uniform(.22, .42)
        if i % 2:
            K.cliff.card(m, p+q, p-q, np.array([0, 0, -g.uniform(.25, .5)])+d.dir(t)*.10, "beard" if i % 4 == 1 else "moss", col=(.75, .95, .55), N=d.dir(t)+[0, 0, .6], bow=.04)
        else:
            E_.sward(m, [p], i, "mixed", (.18, .42), [d.dir(t)])
    s.put("StoneDome", m, o, 0., "building")
    m = Mesh()
    for i, (x, y, r, n_) in enumerate(((-6.2, -3.4, 1.8, 15), (-2.4, -6.3, 1.5, 11), (5.6, -2.6, 1.3, 9), (-7.4, 3.2, 1.8, 14), (2.0, 6.4, 1.6, 12), (12.4, -7.2, 1.8, 14), (4.6, 12.0, 2.2, 18), (-3.8, 13.0, 2.2, 18))):
        E_.pads(m, (x, y), r, n_, 0., i, (.16, .40))
    T_ = np.linspace(0, math.tau, 70)
    E_.sward(m, [[5.15*math.cos(t)+.2*math.sin(t*9), 5.15*math.sin(t)+.2*math.cos(t*7), -.12] for t in T_ if abs(math.remainder(t-math.pi, math.tau)) > .3], 5, "dune", (.35, .9))
    s.put("LakeGreen", m, o, 0., "building")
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
    # what its people have hung on it and mended it with
    m = Mesh()
    from lite import cover as cv
    Y_, X_ = h.Y, h.X
    for i, (x, w_, z0, z1) in enumerate(((-4.4, 1.0, .5, 2.15), (-1.9, 1.2, .3, 2.1), (1.45, .9, .55, 2.2))):      # mats over the gaps, on the side one comes from
        cv.mat_over(m, [(x-w_/2, -Y_-.14, FL+z1), (x+w_/2, -Y_-.14, FL+z1), (x+w_/2, -Y_-.17, FL+z0), (x-w_/2, -Y_-.17, FL+z0)], S, sag=.02, fringe=.16, col=.95, seed=i, out=(0, -1, 0))
    for i, (y, w_, z0, z1) in enumerate(((-1.6, 1.1, .4, 2.0), (2.3, 1.2, .3, 2.2))):
        cv.mat_over(m, [(X_+.14, y-w_/2, FL+z1), (X_+.14, y+w_/2, FL+z1), (X_+.17, y+w_/2, FL+z0), (X_+.17, y-w_/2, FL+z0)], S, sag=.02, fringe=.16, col=.9, seed=i+4, out=(1, 0, 0))
    for i, (x, k_) in enumerate(((-3.1, "hide"), (2.15, "eel"), (4.55, "hide"))):
        Q.hoop_skin(m, (x, -Y_-.20, FL+1.35+.1*(i % 2)), -H, .40, k_, i)
    Q.net(m, [(X_+.30, -3.0, FL+.95), (X_+.30, .8, FL+1.05), (X_+.42, .6, FL-1.3), (X_+.42, -2.8, FL-1.2)], 10, 6, .3, 2)
    Q.strung(m, (-5.1, -4.80, FL+2.25), (-.6, -4.80, FL+2.25), 9, 3, "geh")
    Q.strung(m, (.9, -4.80, FL+2.25), (5.2, -4.80, FL+2.25), 8, 4, "eg")
    for x in (-5.15, -.6, .9, 5.25):                        # posts of the gallery's eave, and the eave: poles and hides over the door
        F.limb(m, [(x, -4.80, FL-.1), (x+.02, -4.80, FL+2.42)], [.06, .05], G, "beam0", 6, .95)
    F.limb(m, [(-5.5, -4.80, FL+2.40), (0, -4.80, FL+2.44), (5.6, -4.80, FL+2.38)], .05, G, "beam1", 6)
    for i in range(7):
        x = -5.3+i*1.55
        q = [(x, -Y_-.02, FL+2.78), (x+1.6, -Y_-.02, FL+2.78), (x+1.62, -5.05, FL+2.44), (x-.02, -5.05, FL+2.46)]
        m.add(__import__("lite.wares", fromlist=["x"]).cloth(q, K.dyes(), "brown" if i % 3 else "orange", sag=.07, hem="raw", col=(.55, .50, .42) if i % 3 else (.50, .42, .34), seed=i))
    e_ = Q.pipe(m, (-3.2, 1.7, FL+2.3+2.2), 1.9, .12, 3)
    s.put("LakeHung", m, o, 0., "building")
    m = Mesh()                                              # what is on the gallery and over its rail: washing, nets, lines, floats, traps, a tub
    for i, (x, r_, l_) in enumerate(((-4.6, "orange", .85), (-4.15, "brown", .7), (-3.7, "brown", .95), (-3.2, "orange", .6))):
        M_.strip(m, (x, -4.80, FL+2.02), -H, l_, .30, r_, i)
    craft.rope(m, craft.sag((-5.15, -4.80, FL+2.08), (-2.7, -4.80, FL+2.08), .06, 7), .010, S, sides=4, tail=False)
    F.limb(m, [(-2.7, -4.80, FL-.1), (-2.7, -4.80, FL+2.42)], .045, G, "beam0", 6, .9)
    Q.net(m, [(-2.5, -4.90, FL+1.02), (-.2, -4.90, FL+1.00), (-.4, -4.98, FL-.75), (-2.3, -4.98, FL-.65)], 9, 6, .30, 7)
    Q.net(m, [(4.1, -4.90, FL+1.02), (5.35, -4.90, FL+1.02), (5.3, -4.98, FL-.4), (4.2, -4.98, FL-.5)], 6, 5, .22, 8)
    for i, x in enumerate((.45, .95, 1.35)):
        M_.coil(m, (x, -4.88, FL+.95), -H, .17+.02*(i % 2), i)
    for i, (x, y, r_, h_) in enumerate(((-4.75, -3.75, .22, .55), (-4.2, -3.72, .19, .42), (-1.1, -3.70, .24, .62), (.55, -3.70, .20, .48))):      # eel traps of withy, stood against the wall
        for j in range(7):
            q_ = r_*(1.0 if j in (0, 1) else .96-.10*max(0, j-3))
            K.cover_ring(m, (x, y, FL+.04+h_*j/6), q_, .013, None, (1.2, 1.0, .74), "beam1")
        for j in range(10):
            t = j*math.tau/10
            F.limb(m, [(x+r_*math.cos(t), y+r_*math.sin(t), FL+.02), (x+r_*1.0*math.cos(t), y+r_*math.sin(t), FL+h_*.5), (x+r_*.62*math.cos(t), y+r_*.62*math.sin(t), FL+h_*1.02)], .010, G, "beam1", 4, (1.1, .9, .66), tip=False)
        m.solid((x, y, FL+h_/2), (2*r_, 2*r_, h_))
    s.put("GalleryThings", m, o)
    hut = Q.House(5.0, 3.6, 3.3, 1.95, 1.75, ("s", .8), [("s", -1.2), ("e", 0.), ("w", 0.)], 12, hoops=1.25, over=.45)      # a neighbour, further out on the water, and the walk between
    m = Mesh()
    hut.outside(m, 5, .05)
    s.put("LakeHut", m, o+[-21., 13., 0], -.35, "building")
    s.put("LakeHut", m, o+[-27., -4., .3], .5)
    m = Mesh()
    hut.legs(m, lambda x, y: BED(-21., 13.), (0, 0), 3, 2, seed=4)
    s.put("LakeHutLegs", m, o+[-21., 13., 0], -.35, "building")
    s.put("LakeHutLegs", m, o+[-27., -4., .3], .5)
    m = Mesh()
    Q.deck(m, [(-20.5, 6.0), (-18.9, 6.0), (-18.9, 11.4), (-20.5, 11.4)], 1.5, BED, (0, 0), (0, 1), 2.4, 9)
    Q.deck(m, [(-20.5, 4.6), (-11.0, 4.6), (-11.0, 6.0), (-20.5, 6.0)], 1.5, BED, (0, 0), (1, 0), 2.4, 10)
    Q.rail(m, [(-20.4, 11.3), (-20.4, 4.7), (-11.1, 4.7)], 1.5)
    s.put("LakeFarWalk", m, o, 0., "building")
    s.smoke("lake-chimney", o+e_, "LakeHung")
    for i, (x, y, t) in enumerate(((-33., 12., .5), (-27., 31., -.3), (36., -2., 1.2), (31., 34., .2))):      # the quarter goes on, in the mist
        s.put("LakeHouse", s.pieces["LakeHouse"], o+[x, y, .9 if y < 20 else -.6], t)
        s.put("StoneDome" if i % 2 else "LakeHung", s.pieces["StoneDome" if i % 2 else "LakeHung"], o+[x+(9 if i % 2 else 0), y+(3 if i % 2 else 0), .9 if y < 20 else -.6], t)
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
    b = Mesh()
    Q.canoe(b, (0, 0, -.12), 0., 5.4, 1.15, .52, 7)
    b.solid((0, 0, .15), (4.6, .95, .6))
    s.put("LakeBoat", b, o+[4.6, -13.9, 0], .08)
    s.put("LakeBoat", b, o+[-9.4, -4.2, 0], 1.9)
    s.put("LakeLadder", works.ladder(1.6, G, S), o+[4.2, -12.65, -.45], 0.)
    s.glows = []
    for i, (x, y, t, h_) in enumerate(((10.7, -12.8, 2.6, 3.9), (-13.5, -9., .5, 4.4), (-19., 6., -.4, 4.7), (6.9, 9.6, 3.6, 3.8), (21., -4., 2.9, 4.6))):
        m = Mesh()
        p = Q.lamp_pole(m, (0, 0, .3), BED(x, y), h_, i, .75, t)
        s.put(f"LampPole{i}", m, o+[x, y, 0])
        s.lamp(f"lake-lamp-{i}", o+[x, y, 0]+p, fixture=f"ARGLmLampPole{i}")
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
    M_.carved_band(m, d, 1.55, .56, .12, math.pi-.12, 0, .06, outside=True)
    for i in range(34):
        t = .1+i*(math.pi-.2)/34
        z = 1.2+2.9*abs(math.sin(i*2.3))
        E_.sward(m, [d.dir(t)*(d.rz(z)+.02)+[0, 0, z]], i, "mixed", (.18, .45), [d.dir(t)+[0, 0, .4]])
    s.put("HalfDome", m, o+[hx, hy, g], 0., "building")
    m = Mesh()
    Q.half_front(m, (0, 0, 0), -H, li, "skin", door=(1.5, 1.12, 2.14), windows=(-1.35,), seed=3)
    for i, (x, z, k_) in enumerate(((-2.7, 1.45, "hide"), (.35, 2.55, "eel"), (-.4, 1.35, "hide"))):
        Q.hoop_skin(m, (x, -.30, z), -H, .40, k_, i+5)
    s.put("HalfFront", m, o+[hx, hy-CUT, g])
    p = np.array([hx-(-1.5), hy-CUT-.05, g])                # across is counted the other way about seen from the front
    p[0] = hx+K.side(-H)[0]*1.5
    s.put("LakeDoor", Q.door(seed=1), o+p, -H)
    s.slot("lake/half", "HalfDome", "LakeDoor", o+p, -H, 2.1, "the hide buyer's door")
    m = Mesh()                                              # a porch before the buyer's door, and two steps down to it from the walk
    Q.deck(m, [(11.7, 16.5), (16.9, 16.5), (16.9, hy-CUT-.10), (11.9, hy-CUT-.10)], g-.03, BED, (0, 0), (1, 0), 2.4, 7)
    Q.rail(m, [(12.9, 16.58), (16.8, 16.58), (16.8, hy-CUT-.3)], g-.03)
    if LZ-g > .15:
        Q.flight(m, (12.75, 17.3, g-.03), (11.25, 16.8, LZ), 1.2, 3, False)
    s.put("HalfPorch", m, o, 0., "building")
    rng = np.random.default_rng(6)
    for i in range(34):
        x, y = rng.uniform(-30, 32), rng.uniform(17.5, 33)
        if BED(x, y) > .5 and math.hypot(x-hx, y-hy) > 6 and not (9 < x < 16 and y < 20) and math.hypot(x+7.5, y-20.6) > 4:
            s.plant("leafy" if i % 2 else "fern", CX+x, CY+y, rng.uniform(.6, 1.3), i)
    for i in range(26):                                     # trees along the shore, and out in the shallows
        x = -34+i*2.75+math.sin(i*4)
        y = 24+5*abs(math.sin(i*1.9))+(0 if i % 4 else -5)
        if not (7 < x < 19 and y < 25):
            s.plant(("tree", "tallpalm", "tree", "shrub", "tree", "banana")[i % 6], CX+x, CY+y, (12.5, 14., 11., 2., 12.9, 6.)[i % 6], i)
    for x, y, t in ((-22., -6., 13.), (-25., 6., 12.), (19., 5., 12.5), (24., -13., 13.), (-17., 16., 12.)):
        s.plant("tree", CX+x, CY+y, t, x)
    lift = lambda x, y: land.ground(CX+np.asarray(x), CY+np.asarray(y))
    for i, (x0, x1) in enumerate(((-20, 2), (2, 24))):
        m = Mesh()
        grow = lambda x, y: BED(x, y) > .12 and math.hypot(x-hx, y-hy) > 4.9 and not (10.4 < x < 15.8 and y < 19.2) and math.hypot(x+7.5, y-20.6) > 3.0
        E_.sod(m, lift, (x0-.5, 15., x1+.5, 28.), lambda x, y: x0-.1 <= x <= x1+.1 and BED(x, y) > .25 and not (10.6 < x < 15.6 and y < 19.), 1., .03, i)
        P = E_.strew(lift, (x0, 15., x1, 28.), 460, i+3, grow, 2.4, .4)
        E_.sward(m, P[::4], i, "fern")
        E_.sward(m, np.delete(P, slice(0, None, 4), 0), i+9, "dune", (.35, .95))
        s.put(f"ShoreSward{i}", m, o, 0., "building")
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
    from lite import cover as cv
    for i, (x, sd) in enumerate(((-4.6, 1), (-.4, 1), (3.0, 1), (-1.9, -1), (1.35, -1))):      # mats and skins over the draught
        y = sd*(h.Y-.16)
        w_ = 1.05+.2*(i % 2)
        cv.mat_over(m, [(x-w_/2, y, FL+2.12), (x+w_/2, y, FL+2.12), (x+w_/2, y-sd*.02, FL+.75), (x-w_/2, y-sd*.02, FL+.75)], S, sag=.02, fringe=.12, col=.92, seed=i, out=(0, -sd, 0))
    for i, (y, k_) in enumerate(((-2.4, "hide"), (.35, "eel"), (2.45, "hide"))):
        Q.hoop_skin(m, (-h.X+.22, y, FL+1.72), 0., .42, k_, i)
        Q.hoop_skin(m, (h.X-.22, y*.9+.1, FL+1.85), math.pi, .38, "eel" if i % 2 == 0 else "hide", i+7)
    R.put("TavernRoom", m, big="room")
    m = Mesh()                                              # what hangs from the ties: a canoe, nets, gourds, eels, herbs
    z = FL+h.wall
    tilt = np.array([[1, 0, 0], [0, math.cos(.62), -math.sin(.62)], [0, math.sin(.62), math.cos(.62)]])      # it hangs heeled over, so that one looks into it
    Q.canoe(m, (.3, -.85, z+.42), .10, 4.7, 1.0, .46, 3, tilt)
    for x in (-.95, 1.55):
        craft.rope(m, [(x, -1.75, z+1.55), (x, -1.62, z+.75), (x, -1.32, z+.42), (x, -.85, z+.36), (x, -.46, z+.62), (x, -.38, z+1.0), (x, -.52, z+1.75)], .020, S, sides=6, tail=False)
        craft.bind(m, (x, -1.70, z+1.20), (0, .1, 1.), .024, 4, S, rope=.012, sides=7)
    Q.net(m, [(-4.9, -2.6, z+.05), (-2.4, -2.6, z+.05), (-2.4, -1.2, z+.10), (-4.9, -1.2, z+.10)], 8, 4, .42, 3)
    Q.net(m, [(2.9, 3.0, z+.02), (5.0, 3.0, z+.02), (5.0, 1.6, z+.05), (2.9, 1.6, z+.05)], 7, 4, .35, 4)
    for i, (x, k_) in enumerate(((-3.4, "gh"), (-1.7, "egh"), (.02, "ge"), (4.92, "ehs"))):
        Q.strung(m, (x, .1, z-.02), (x, 2.9, z-.02), 7, i+5, k_, .06)
    Q.strung(m, (-4.9, 2.95, FL+2.05), (-1.0, 2.95, FL+2.05), 9, 9, "sgh")
    R.put("TavernHung", m)
    soft = Mesh()
    M_.mats(soft, [(-.55, -1.35, .1, 2.5, 1.5), (-3.3, -1.7, 1.6, 2.2, 1.5), (3.2, -2.3, 0., 1.9, 1.1), (4.2, -.1, 1.5, 1.8, 1.1), (1.8, .1, .02, 2.6, .9)], 3, FL+.012)
    for i, (y) in enumerate((-.75, -.2, .35)):
        M_.cushion(soft, (-h.X+.52, y, FL+.47), 0., .42, .38, .12, ("orange", "brown")[i % 2], i)
    R.put("SoftTavern", soft)
    d = F.Chamber((0, 0, D0+.15), DR-.55, DH-.45, "stone", 41, open_=2.45, up=.1)
    d.gate(math.pi, "two", h=2.0, reach=DR-.3)
    A = [K.shelf(d, .95, 3.85, 1.5), K.shelf(d, 2.1, 3.85, 1.5), K.shelf(d, 5.35, 3.65, 1.5)]
    NC = M_.niches(d, [(3.72, 3.02), (4.25, 3.02), (4.78, 3.02), (5.95, 3.02)], .74, .46)
    m = Mesh()
    from shapely.geometry import box as box_
    a_, z_ = 2.665, 2.12-d.at[2]      # where the stair goes through its rim the old stone was taken down
    v_ = float(np.interp(z_, d.z_, d.v_))
    d.cuts.append((box_(d.R*(a_-.285), v_, d.R*(a_+.285), d.v_[-1]+1), a_, None))
    d.build(m)
    for i in range(9):                                      # its broken edge, dressed by nobody
        b = a_-.27+.54*i/8
        E_.boulder(m, d.at+d.dir(b)*(d.rz(z_-.06)+.05)+[0, 0, z_-.10-.03*(i % 2)], .15+.03*(i % 3), i+40, .6, (.72, .72, .66), .3)
    from lite import cover
    T_ = np.linspace(0, math.tau, 13)
    z1 = d.at[2]+float(np.interp(-2.45, -d.r_[:-3], d.z_[:-3]))
    x0, x1, y0, y1 = WELL[0]-.08, -1.95, WELL[1]-.06, WELL[3]+.06      # the stair goes up through the skirt in a boarded shaft of its own
    zb = lambda x: CZ_+(.15-x)/(.15-WELL[0])*(FL-CZ_)-.42
    from lite import cover as cv
    for y, k in ((y0, 1), (y1, -1)):
        for x in np.arange(x0, x1, .24):
            craft.member(m, (x+.12, y, zb(x+.24)-.15), (x+.12, y, FL-.02), .235, .04, G, f"board{int(x*9) % 4}", up=(0, k, 0), arris=0., col=.52+.10*math.sin(x*7), seed=int(x*50) % 99, ends=(False, False))
    for x in np.arange(x0, x1, .24):
        craft.member(m, (x+.12, y0, zb(x+.12)), (x+.12, y1, zb(x+.12)), .26, .04, G, f"board{int(x*5) % 4}", arris=0., col=.42, seed=int(x*31) % 99, ends=(False, False))
    craft.member(m, (x0, (y0+y1)/2, zb(x0)-.1), (x0, (y0+y1)/2, FL-.02), y1-y0, .04, G, "board1", up=(1, 0, 0), arris=0., col=.45, ends=(False, False))
    for i in range(12):                                     # the mat skirt, seen from inside, on its poles
        if i in (4, 5):                                     # beside the shaft the gap is boarded
            for t in np.linspace(T_[i], T_[i+1], 7)[:-1]+math.tau/144:
                x, y = 2.62*math.cos(t), 2.62*math.sin(t)
                if y0-.02 < y < y1+.02 and x > x0-.4:
                    continue
                craft.member(m, (x, y, z1-.08), (x, y, FL-.05), .245, .04, G, f"board{int(t*20) % 4}", up=(-math.cos(t), -math.sin(t), 0), arris=0., col=.5, seed=int(t*40) % 99, ends=(False, False))
            continue
        a, b = 2.62*np.array([math.cos(T_[i]), math.sin(T_[i])]), 2.62*np.array([math.cos(T_[i+1]), math.sin(T_[i+1])])
        cover.mat_over(m, [(*a, FL-.1), (*b, FL-.1), (*b, z1-.05), (*a, z1-.05)], S, fringe=0., hem=False, thick=.02, col=.62, seed=i, out=(-a[0], -a[1], 0))
        F.limb(m, [(*a*.97, z1), (*a*.97, FL-.05)], .045, G, "beam0", 6, .75)
    M_.carved_band(m, d, 3.95, .55, None, None, 0, .06, plain=True)
    M_.carved_band(m, d, 4.52, .30, None, None, 1, .04)
    M_.lips(m, d, .07, STONE, 1.0)
    old = R_.more(m, "Carved")
    R_.relief(old, d, 3.98, .46, 0., math.tau, .050, False, 2, .055)
    for z_, t_ in ((3.90, .075), (4.50, .085), (4.84, .06)):
        M_.cornice(old, d, z_, t_)
    ring_ = [math.tau*i/60 for i in range(61)]              # a ledge of cut stone at the lake's line, where things were set down
    for i in range(60):
        b0, b1 = ring_[i]+.004, ring_[i+1]-.004
        b = (b0+b1)/2
        if not M_.clear(d, b, .25) or 0 < b < math.pi or b > 6.2:
            continue
        w_, h_ = .52+.05*math.sin(i*2.1), .16+.02*math.sin(i*3.3)
        m.box(STONE, d.at+d.dir(b)*(d.rz(2.4)-w_/2+.05)+[0, 0, 2.68+h_/2], (w_, (b1-b0)*d.R*.97, h_), b, .78+.14*math.sin(i*5.7))
        m.box(STONE, d.at+d.dir(b)*(d.rz(2.1)-.10)+[0, 0, 1.33], (.34, (b1-b0)*d.R*.97, 2.62), b, .55+.08*math.sin(i*4.1))
        if i % 3 == 0:
            E_.boulder(m, d.at+d.dir(b)*(d.rz(2.4)-.18)+[0, 0, 2.88], .07+.05*(i % 5)/4, i, .7, (.66, .66, .60), .5)
    grown = R_.more(m, "Weed")
    for i, t in enumerate((3.45, 4.0, 4.52, 5.05, 5.62, 6.12)):      # weed and root that came in at the joints and spread
        R_.spread(grown, d, t, 4.35+.35*math.sin(i*2.3), .95, i+5, 5, (S, "bark"), (.46, .56, .28) if i % 2 else (.70, .56, .42), .55)
        R_.root_mass(grown, d.at+d.dir(t+.12)*(d.rz(4.9)-.03)+[0, 0, 4.9], -d.dir(t+.12)*.7-np.array([0, 0, .5]), .62, i+60, 3, 11)
    m2 = R_.more(m, "Frame")                                # what holds the tavern up over it: joists as thick as a thigh, posts from the old rim, a trimmer round the stair
    for y in (-2.05, -1.15, -.25, 2.25):
        r_ = math.sqrt(2.62**2-y*y)
        R_.log(m2, [(x, y+.02*math.sin(x*2), FL-.20) for x in np.linspace(-r_, r_, 7)], np.full(7, .115), G, "beam0", int(y*10)+40, .72, 9, 3)
    for i in range(12):
        t = i*math.tau/12
        if 2.2 < t < 3.1:
            continue
        p_ = np.array([2.50*math.cos(t), 2.50*math.sin(t), 0])
        R_.log(m2, [p_+[0, 0, z1-.10], p_+[0, 0, (z1+FL)/2], p_+[0, 0, FL-.10]], [.095, .085, .090], G, "beam1", i, .82, 8, 2)
        R_.lashing(m2, p_+[0, 0, FL-.34], (0, 0, 1.), .095, 5, .016)
        q_ = np.array([2.50*math.cos(t+math.tau/12), 2.50*math.sin(t+math.tau/12), 0])
        if not 2.2 < t+math.tau/12 < 3.1:
            F.limb(m2, [p_+[0, 0, z1+.25], (p_+q_)/2+[0, 0, (z1+FL)/2-.05], q_+[0, 0, FL-.30]], .040, G, "beam1", 6, .75)
    g = np.random.default_rng(8)
    for i in range(30):                                     # moss and lime down the walls, weed at the lake's line
        t = g.uniform(0, math.tau)
        z = g.uniform(3.0, 3.8)
        if not M_.clear(d, t, .3):
            continue
        p = d.at+d.dir(t)*(d.rz(z)-.03)+[0, 0, z]
        q = d.side(t)*g.uniform(.2, .42)
        M_.weed(m, p, -d.dir(t), i)
    # the old hearth, an island now, with what swimmers leave on it
    hq = np.array([-1.15, -1.75, 0.])
    isl = R_.more(m, "Island")
    A_ = np.linspace(0, math.tau, 25)
    for j, (r_, z_) in enumerate(((1.04, -.62), (1.0, -.40), (.99, -.18), (.95, .02))):      # courses of rough stone laid by hand, each set back a little on the last
        i, t = 0, g.uniform(0, .3)
        end = t+math.tau-.12
        while t < end:
            q_ = g.uniform(.12, .19)
            E_.boulder(isl, hq+K.out(t)*(r_-.05+g.normal(0, .02))+[0, 0, z_], q_*1.12, i+j*40, .70, np.array((.72, .70, .64))*g.uniform(.7, 1.12), .20+.5*(j == 3)*(i % 3 == 0))
            t += q_*1.72/r_
            i += 1
    for i in range(12):                                     # flat stones for its brim
        t = i*math.tau/12+g.normal(0, .04)
        E_.boulder(isl, hq+K.out(t)*.84+[0, 0, .155], .235*g.uniform(.85, 1.1), i+300, .26, np.array((.74, .72, .66))*g.uniform(.8, 1.1), .35)
    R_.scatter(isl, hq+[0, 0, .12], .5, 24, 4, "twig")
    for j, (r_, z0, z1) in enumerate(((.98, d.at[2]-.05, -.55), (.80, -.55, .06))):
        n_ = 11
        for i in range(n_):
            t = i*math.tau/n_+.3*j
            w_ = 2*r_*math.tan(math.pi/n_)*.97
            zz = np.arange(z0, z1-.01, .5) if j == 0 else [z0]
            for z in zz:
                hh = min(.5, z1-z)
                m.box(STONE, hq+K.out(t)*(r_-.16)+[0, 0, z+hh/2], (.32*g.uniform(.95, 1.1), w_, hh*.97), t, g.uniform(.72, .98))
    m.lathe(STONE, hq, [(.80, .10), (.55, .06), (.02, .05)], 14, .6)
    for i in range(9):
        t = i*math.tau/9
        E_.boulder(m, hq+K.out(t)*.62+[0, 0, .14], .11+.03*(i % 3), i, .7, (.7, .7, .66), .5)
    m.solid(hq+[0, 0, (d.at[2]+.18)/2], (1.7, 1.7, .18-d.at[2]))
    R.put("DrownedRoom", m, big="room")
    m = Mesh()
    Q.stone_door(m, (-DR+.62, 0, D0+.15), 0., 1.5, 2.0)
    R.put("StoneDoorIn", m)
    p = np.array([-DR+.22, 0, D0+.15])
    R.put("DrownedDoor", Q.door(1.48, 2.02, 3), p, 0.)
    R.door("lake/drowned", "DrownedDoor", "", p, 0., 1.48, 2.0, "out under the lake")
    R.ways[-1]["arrival"][2] = -1.05                        # one swims here
    # the cellar's deck: half the round, a hand over the water, and the stair up through the floor
    CZ = .32
    m = Mesh()
    a = np.linspace(.05, math.pi-.05, 20)
    rr = d.rz(CZ-d.at[2])-.06
    Q.deck(m, [(rr*math.cos(t), rr*math.sin(t)) for t in a], CZ, lambda x, y: d.at[2], (0, 0), (1, 0), 2.0, 5)
    x0, x1 = rr*math.cos(a[-1]), rr*math.cos(a[0])
    y = rr*math.sin(a[0])
    Q.rail(m, [(x0+.1, y+.06), (x1-.1, y+.06)], CZ, gaps=[(3.4, 4.7)])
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
    m = Mesh()                                              # nets on the cellar's wall, a raft tied to the deck, eel traps
    for i, (t0, t1) in enumerate(((.55, 1.25), (1.75, 2.45))):
        z = 1.75
        p, q = (np.array([*(d.dir(t)*(d.rz(z-d.at[2])-.16))[:2], z]) for t in (t1, t0))
        Q.net(m, [p, q, q-[0, 0, .75], p-[0, 0, .75]], 7, 4, .16, i+11)
    rg = np.random.default_rng(14)                          # a raft of trunks lashed to two poles, and tied by a line to a stake
    for i in range(8):
        y_ = -.55-.185*i
        R_.log(m, [(-3.35+rg.normal(0, .06), y_, .03), (-2.6, y_+rg.normal(0, .012), .05), (-1.95+rg.normal(0, .07), y_, .03)], np.array([.092, .098, .088])*rg.uniform(.85, 1.1), G, "beam0", i+7, np.array((.80, .76, .64))*rg.uniform(.75, 1.1), 8, 2)
    for x in (-3.05, -2.25):
        R_.log(m, [(x, -.42, .165), (x+.02, -1.2, .175), (x, -2.02, .165)], [.044, .048, .042], G, "beam1", int(-x*9), .9, 7, 2)
        for i in range(8):
            R_.lashing(m, (x, -.55-.185*i, .150), (0, 1., 0), .062, 3, .012)
    F.limb(m, [(-3.6, -.35, -1.2), (-3.58, -.36, .35), (-3.6, -.35, .62)], [.07, .065, .055], G, "beam0", 7, .8)
    R_.lashing(m, (-3.59, -.355, .38), (0, 0, 1.), .066, 5, .014)
    craft.rope(m, [(-3.58, -.36, .38), (-3.3, -.42, .16), (-3.05, -.45, .17)], .014, S, sides=5, tail=False)
    for i in range(3):
        craft.rope(m, [(-2.62+(.20-.03*i)*math.cos(t), -1.1+(.20-.03*i)*math.sin(t), .16+.025*i) for t in np.linspace(0, math.tau, 15)], .013, S, sides=5, tail=False)
    R.put("CellarThings", m)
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
    R.fill("old-niche", NC, [("a candle for whoever swims in", "candle|shell"), ("jars that the lake has not taken", "crock|pot"), ("a shell, and what was in it", "shell|gem amethyst|candle"), ("a bowl of the fox-folk's", "bowl|beaker")], "free")
    X, X0, Y0 = R.things, h.X-.14, h.Y-.14
    rs = lambda i, piece, x, y, a, role, why, who=KEEP, z=FL: (R.reserve(i, role, x, y, a, tuple(round(v+.03, 2) for v in __import__("rec").PIECES[piece]["size"]), z), X.append(it(i, piece, role, why, who, fills=i)))
    rs("counter", "counter", 2.35, 1.02, math.pi, "table", "between the keeper and the room")
    rs("counter-2", "counter", .38, 1.02, math.pi, "table", "the same, where food is handed over")
    rs("shelf-back", "wide shop shelves", 1.45, Y0-.18, math.pi, "store", "bottles and cups, behind the keeper")
    rs("shelf-back-2", "narrow barrel stand", 4.45, Y0-.36, math.pi, "store", "the cask that is open")
    rs("burner", "wood burner", 1.35, -Y0+.45, 0., "station", "fish stew, all day")
    rs("table-1", "round table", -.55, -1.35, 0., "table", "for four who know each other", "free")
    rs("table-2", "square table", -3.35, -1.75, 0., "table", "for cards", "free")
    rs("table-3", "small table", 4.35, -.9, H, "table", "for one who watches the door", "free")
    for i, (t, side_) in enumerate((("table-1", "left"), ("table-1", "right"), ("table-1", "back"), ("table-2", "right"), ("table-2", "back"), ("table-3", "right"))):
        X.append(it(f"stool-{i+1}", "stool", "seat", "a seat", "free", at=t, side=side_, gap=.10))
    rs("bench", "back bench", -X0+.35, -.35+.05, -H, "seat", "under the hoops, for a long evening", "free")
    rs("cask-1", "store barrel", .30, Y0-.42, math.pi, "store", "spirits")
    rs("basket-w", "small lidded basket", -2.5, -2.95, 0., "store", "candle ends")
    rs("sack-1", "tied sack", -4.75, 2.85, math.pi, "store", "saltrice, by the stair's head")
    rs("rug-1", "woven rug", -.55+1.9, -1.35-.3, H, "dressing", "won at cards")
    rs("urn", "tall jar", -4.75, -2.85, 0., "store", "drinking water, off the roof")
    rs("basket-f", "flat basket" if False else "small wide basket", -1.55, -2.95, 0., "store", "shells of what was eaten")
    rs("c-sack", "tied sack", -.75, 2.9, math.pi, "store", "roots", z=CZ)
    rs("net", "rope and net on a post", -X0+.25, -1.6, -H, "store", "a customer's")
    rs("c-cask", "wide barrel stand", 1.75, 2.35, math.pi-.55, "store", "it stays cold here all summer", z=CZ)
    rs("c-crate", "stack of crates", 2.95, .85, H, "store", "saltrice, over the water", z=CZ)
    rs("c-chest", "small chest", .25, 3.35-.1, math.pi, "chest", "", z=CZ)
    X.pop()
    X += [box("c-chest", "small chest", "treasure", 3, "what the keeper finds on the old floor when the lake is low; the keeper has the key", KEEP, fills="c-chest"),
          goods("on-counter", "counter", "for sale", "beakers, a bottle and a bowl of stew", KEEP, "beaker|bottle|murkmire stew|ale", "full"), goods("on-counter-2", "counter-2", "for sale", "eel, flatbread and a chowder", KEEP, "eelfin meat cooked|saltrice flatbread|mud chowder|dish", "some"),
          goods("on-back", "shelf-back", "for sale", "bottles, ale, bog brew and cups", KEEP, "bottle|bog brew|ale|beaker|sujamma poisoned|book: Cuisine of the Murkmire", "full"), goods("on-1", "table-1", "kitchen", "three beakers and a candle", "free", "beaker|bowl|candle|bottle", "some"), goods("on-2", "table-2", "household", "coins, a beaker and a dagger stuck by its point", "free", "coin|beaker|iron dagger", "some"),
          goods("on-3", "table-3", "kitchen", "one bottle, one beaker, and a book left open on its face", "free", "bottle|beaker|book: The Poison Song, Book I", "few"), goods("c-shelf-0", "shelf-0", "stores", "cheese and garlic, in the fox-folk's niche", KEEP, "cheese|garlic|food leek", "some"), goods("c-shelf-1", "shelf-1", "stores", "eggs and roots", KEEP, "egg|root|mushroom", "some"),
          goods("c-shelf-2", "shelf-2", "offerings", "over the water, where only a swimmer reaches: a garnet that somebody left the fox", "free", "gem garnet|beaker", "few")]
    R.people = [dict(who=KEEP, at="counter", side="back", does="pours")]
    R.gives = dict(who=KEEP, before="a door over the lake", use="inn", open="by day", lock="none", gives=[dict(kind="service", what="a meal, a drink and talk", new=False, at=["counter"]), dict(kind="treasure", what="the keeper's finds", new=False, at=["c-chest"]), dict(kind="way", what="a way out under the lake", new=False, at=["door-1"])], why="a stair in a tavern's floor goes down into somebody else's house")
    R.top("hearth-top", (-1.15, -1.75, .19), 0., (.9, .9, .6))
    X.append(goods("on-hearth", "hearth-top", "offerings", "candles, a shell and a stone, left by people who swam in to leave them", "free", "candle|candle|shell|gem amethyst|candle", "full"))
    for i, (x, y) in enumerate(((-1.35, -1.6), (-.95, -1.95), (-1.05, -1.5))):
        R.fires.append(dict(id=f"offering-{i}", kind="candle", at=[x, y, .34], light=i == 0, fixture="hearth-top"))
    R.view("along the room", (4.75, -2.35, FL+1.62), (-2.6, .75, FL+1.75), 14)
    R.view("from the counter", (1.6, 2.35, FL+1.62), (-1.2, -2.6, FL+1.1), 18)
    R.view("down the stair", (-4.75, 1.2, FL+1.6), (-.4, 1.2, .9), 17, .3)
    R.view("in the drowned room", (2.35, 1.35, CZ+1.62), (-2.6, -1.9, 1.05), 13, .4)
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
    M_.lips(m, c, .06, STONE, 1.0)
    M_.carved_band(m, c, 2.28, .52, -.12, math.pi+.12, 0, .06, plain=True)
    M_.carved_band(m, c, 2.86, .32, -.02, math.pi+.02, 1, .04)
    stone = R_.more(m, "Arch")
    R_.relief(stone, c, 2.31, .43, -.10, math.pi+.10, .048, False, 3, .055)
    for z_, t_ in ((2.24, .065), (2.83, .075), (3.20, .055)):
        M_.cornice(stone, c, z_, t_, -.08, math.pi+.08)
    R_.vault_ribs(stone, c, (.42, 1.02, 1.57, 2.12, 2.72), 3.2, .55, .30, .13, 4)
    line_ = np.array([[x, -CUT+.42, z] for x, z in li])*[.985, 1, .985]
    R_.arch_ring(stone, line_, (0, 1., 0), .46, .26, 5)
    for k in (-1, 1):                                       # its two piers, with a cap each
        x_ = k*(abs(li[0][0])-.22)
        for i in range(5):
            m.box(STONE, (x_, -CUT+.42, .24+.46*i), (.50-.02*(i % 2), .56+.02*(i % 2), .445), 0., .80+.12*math.sin(i*3+k))
        m.box(STONE, (x_-k*.03, -CUT+.42, 2.52), (.62, .68, .16), 0., 1.)
        m.solid((x_, -CUT+.42, 1.2), (.5, .56, 2.4))
    g = np.random.default_rng(9)
    for i in range(20):
        t = g.uniform(.05, math.pi-.05)
        z = g.uniform(1.9, 2.7)
        p = c.at+c.dir(t)*(c.rz(z)-.04)+[0, 0, z]
        q = c.side(t)*g.uniform(.15, .32)
        M_.weed(m, p, -c.dir(t), i)
    B_ = []
    for i, (t, z, w_) in enumerate(((.42, 1.62, 1.35), (1.15, 1.62, 1.35), (2.02, 1.62, 1.35), (2.75, 1.62, 1.35))):
        r = math.sqrt(c.rz(z)**2-(w_/2)**2)-.03
        p = c.dir(t)*r
        s_ = c.side(t)*w_/2
        B_.append(Q.board_shelf(m, (p-s_)[:2], (p+s_)[:2], z, .30, i))
    for i, (t, w_) in enumerate(((.42, 1.2), (1.15, 1.25), (2.02, 1.25), (2.75, 1.2))):      # and a second board over each
        r = math.sqrt(c.rz(2.0)**2-(w_/2)**2)-.03
        p, s_ = c.dir(t)*r, c.side(t)*w_/2
        B_.append(Q.board_shelf(m, (p-s_)[:2], (p+s_)[:2], 2.0, .26, i+4))
    for i, (t, wh) in enumerate(((.42, "bcb"), (1.58, "cbc"), (2.75, "bnb"))):      # straps, lines and nets on pegs between the niches and the boards
        M_.pegs(m, c, t+(.36 if i == 1 else 0), 1.36, .95, wh, i+3)
    R.put("HalfRoom", m, big="room")
    soft = Mesh()
    M_.mats(soft, [(.5, .1, .05, 2.3, 1.1), (-1.9, 1.2, 1.0, 1.7, 1.0), (1.9, 1.9, 2.0, 1.5, .9)], 3)
    R.put("SoftHalf", soft)
    m = Mesh()
    Q.half_front(m, (0, -CUT, 0), -H, li, "plank", door=(1.5, 1.12, 2.14), windows=(-1.35,), inner=True, seed=3)
    R.put("HalfFrontIn", m)
    p = np.array([K.side(-H)[0]*1.5, -CUT+.03, 0])
    R.put("LakeDoor", Q.door(seed=1), p, H)
    R.door("lake/half", "LakeDoor", "", p, H, 1.12, 2.14, "out to the shore")
    m = Mesh()
    F.limb(m, [(-3.3, .3, 2.62), (0, .35, 2.70), (3.3, .3, 2.62)], .055, G, "beam0", 7, .9)
    from lite import wares
    F.limb(m, [(-2.9, 1.5, 2.95), (0, 1.55, 3.05), (2.9, 1.5, 2.95)], .045, G, "beam0", 6, .9)
    for i, (x, y, k) in enumerate(((-2.7, .32, "eel"), (-1.85, .33, "hide"), (-1.0, .34, "eel"), (1.5, .34, "hide"), (2.35, .33, "eel"), (-2.0, 1.5, "hide"), (-.9, 1.52, "eel"), (.2, 1.53, "hide"), (1.3, 1.52, "hide"), (2.1, 1.5, "eel"))):
        Q.hoop_skin(m, (x, y, 2.17+.03*(i % 3) if y < 1 else 2.42+.05*(i % 3)), -H+.15*math.sin(i*3), .28+.04*(i % 3), k, i, 1.2)
    L = [K.lantern(m, (.55, .35, 2.66), .4, .15), K.lantern(m, (-1.5, 2.2, 3.05), .4, .15)]
    craft.rope(m, [(-1.5, 2.2, 3.4), (-1.5, 2.2, 3.05)], .009, S, sides=4, tail=False)
    for x, y, z, top in [(x, y, (2.17+.03*(i % 3) if y < 1 else 2.42+.05*(i % 3))+(.28+.04*(i % 3))*1.2, 2.66 if y < 1 else 2.99) for i, (x, y) in enumerate(((-2.7, .32), (-1.85, .33), (-1.0, .34), (1.5, .34), (2.35, .33), (-2.0, 1.5), (-.9, 1.52), (.2, 1.53), (1.3, 1.52), (2.1, 1.5)))]:
        if top > z+.05:
            craft.rope(m, [(x, y, top), (x, y, z)], .008, S, sides=3, tail=False)      # each hoop's own cord to the pole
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
    R.fill("board", B_, [("hides, folded", "crocodile pelt|gwar hide|leather|netch leather", "full"), ("boots and straps", "boot|leather strips|boot|basket", "full"), ("jars of salt and wax", "crock|wax|glazed pot|crock|bottle", "full"), ("scale by the handful", "bowl|chitin plate|slaughterfish scales|pot", "full"), ("pots of dye and fat", "pot|crock|glazed pot|pot", "full"), ("oil and brine", "bottle|crock|bottle|glazed pot", "full"), ("more pots", "glazed pot|pot|crock|bowl", "full"), ("what nobody has asked for in years", "crock|basket|bottle|pot", "full")], HIDE)
    for i, (t, r, p_, w_) in enumerate(((.60, 3.2, "deep basket", "horn and claw"), (.98, 3.35, "wide jar", "fat, for the leather"), (2.22, 3.35, "tall jar", "brine"), (2.60, 3.2, "wide basket", "tails"))):
        R.by(c, t, r, t+H, p_, w_, HIDE)
    X += [it("stool", "stool", "seat", "his own", HIDE, at="counter", side="left", gap=.15), it("rug", "rush rug", "dressing", "where hides are thrown down", HIDE, at="counter", side="front", gap=.25),
          goods("on-counter", "counter", "for sale", "a crocodile's hide, a pair of scales' worth of claws, a pen", HIDE, "crocodile pelt|swamp leviathan claws|pen|coin", "some"), goods("s0", "shelf-0", "for sale", "scales and chitin", HIDE, "slaughterfish scales|mudcrab chitin|ripper eel scales", "full"), goods("s1", "shelf-1", "for sale", "leather", HIDE, "leather|leather strips|gwar hide", "full"),
          goods("s2", "shelf-2", "for sale", "teeth and tusks", HIDE, "tusk|lizard tooth|claw", "full"), goods("s3", "shelf-3", "tools", "a dagger, wax and a broom's head", HIDE, "iron dagger|wax|hammer|book: Confessions Of A Khajiit Fur Trader", "some"), goods("s4", "shelf-4", "offerings", "a turtle's shell that is not for sale", HIDE, "turtle shell|candle", "few")]
    R.people = [dict(who=HIDE, at="counter", side="back", does="buys hides")]
    R.gives = dict(who=HIDE, before="half a house", use="shop", open="by day", lock="none", gives=[dict(kind="service", what="buys hides, sells leather", new=False, at=["counter"])], why="the other half fell in the lake")
    R.view("from the door", (-2.5, -.45, 1.62), (.9, 2.5, 1.65), 13.5)
    R.view("from the back", (1.9, 2.75, 1.62), (-1.0, -.9, 1.55), 14.5)
    return R
