"""Scene four: the fox-folk's store pits in a bank of shell behind a beach. Crabs have them now, and smugglers have cut a door of their own."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_lake as Q
import den_turf as T
import den_wild as N
import land
from den_stock import SHELL, W, craft
from lite import wares
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it, moved

CX, CY = land.AT["shell"]
WHO, FREE = "the smugglers", "free"
gz = lambda x, y: float(land.ground(CX+x, CY+y))


def SCENE(v):
    k = "shell"
    return dict(id="shell-pits", key=k, title="The store pits in the shell bank", peoples=["lilmothiit"], review=False, line="The fox-folk kept their stores in pits dug in a bank of old shells. The sea has broken one open, smugglers use another, and a great crab sits in front of the last.", radius=34, rooms=["ShellPits"], start=(-20., -9., 60.), hour="day",
                views=[v(k, "from the beach", (-15., -12.5), (0., 1., 2.), 24), v(k, "the broken pit", (12.5, -10.5), (15.5, -.5, 1.9), 22), v(k, "the sunken domes", (-22., -5.), (-14.5, 1.5, 1.9), 26), v(k, "the smugglers' door", (4.6, 13.), (2.6, 5., 2.2), 26), v(k, "from the tide", (4., -15.5), (9., 0., 2.2), 24)],
                inside=("ShellPits", "s_shell", "pits"), stands_for=["lilmothiit-ruin-12-m110", "lilmothiit-ruin-14-m113", "shalaia", "lilmothiit-ruin-23-m103"],
                covers=["dome", "mouth", "den-door", "pit", "shell-bank", "shell-wall", "neck-jars", "smugglers", "chamber", "run", "hearth", "murals", "fox-bed", "clay-shelf", "store-jars", "kit-cache"])


def outside(s):
    s.section = "shell"
    o = np.array([CX, CY, 0.])
    for n, (L, w, h, e) in enumerate((([(-12.5, 1.6), (-6., .4), (.5, .8), (6.5, 0.), (12.5, .9)], (6., 9.5, 11., 10.5, 9.), 3.0, (2.5, .4)),)):
        m = Mesh()
        T.Bank([(x, y, gz(x, y)-.15) for x, y in L], w, h, 51+n, ends=e).build(m, sheet=SHELL, plants=0)
        s.put(f"ShellBank{n}", m, o, 0., "building")
    b = T.Bank([(-12.5, 1.6, 0), (-6., .4, 0), (.5, .8, 0), (6.5, 0., 0), (12.5, .9, 0)], 9., 3., 51)
    for i, (x, y) in enumerate(((-7.8, .7), (-2.9, .75), (2.7, .6), (7.6, .15))):
        m = Mesh()
        N.lip(m, (0, 0, 0), .72+.06*(i % 2), .5, i)
        s.put(f"PitLip{i}", m, o+[x, y, gz(x, y)+2.62])
    # the end that the sea broke open: a pit in section
    z = gz(15.5, 0.)+.10
    c = F.Chamber((0, 0, 0), 3.0, 3.5, "shell", 57, open_=.8, up=.35)
    K.neck_jars(Mesh(), c, ())
    li = c.slice(-H+.25, .55)
    m = Mesh()
    c.build(m)
    ou = F.Chamber((0, 0, -.2), 4.3, 4.0, "shell", 58, outer=True, floor=False, open_=.85, up=.1)
    lo = ou.slice(-H+.25, .95)
    a = -H+.25
    n = 40
    re = lambda L_: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(L_)), L_[:, k]) for k in (0, 1)], -1)
    pt = lambda L_, d, z0: np.array([K.out(a)*d-K.side(a)*x+[0, 0, zz+z0] for x, zz in L_])
    ou.build(m, solid=False)
    F.loft(m, SHELL, pt(re(lo), .95, -.2), pt(re(li), .55, 0.), 3., (.95, .92, .86), 1, away=K.out(a)*30+[0, 0, 2.])
    K.neck_jars(m, c, (.5, .78, 1.9, 2.18, 2.5), .55, 3)
    K.neck_jars(m, c, (1.05, 1.32), 1.15, 8)
    K.jar(m, K.out(1.4)*2.2, .8, .26, 0, 4, state="smashed")
    s.put("BrokenPit", m, o+[15.5, 0., z], 0., "building")
    m = Mesh()
    g = np.random.default_rng(5)
    for i in range(22):                                     # fallen blocks of the bank, down to the tide
        x, y = 15.+g.normal(0, 2.4), -3.5-abs(g.normal(0, 3.))
        for j in range(int(g.integers(1, 4))):
            K.cliff_stone(m, (CX+x+j*.12, CY+y+j*.09, gz(x, y)-.10+j*.15), g.uniform(.25, .7)*(1-.22*j), i*7+j, SHELL, (.95, .93, .88))
    s.put("ShellFall", moved(m, (CX+15, CY-4, 0)), (CX+15, CY-4, 0.))
    # two old domes sunk in at the low end; one is the way in
    for i, (x, y, size, mouths, sink) in enumerate(((-14.6, 2.0, "home", [(-2.1, "two")], .0), (-17.2, 7.8, "home", (), 1.0))):
        h = T.Hump((0, 0, 0), size=size, seed=52+i, mouths=mouths, sink=sink, dry=.8)
        m = Mesh()
        h.build(m)
        T.leaves(m, h, 52+i, low=.5, gone=.35 if i else .12, tail=not i)
        q = o+[x, y, gz(x, y)-.04]
        s.put(f"DomeShell{i}", m, q, 0., "building")
        if mouths:
            p, a_, w, hh, _ = h.face(0)
            m = Mesh()
            K.mouth(m, (0, 0, 0), a_, w, hh, 9, cloth=False)
            s.put("MouthTwoC", m, q+p+K.out(a_)*1.0)
            s.put("DenDoor", K.door(w, hh, 1), q+p, a_)
            s.slot("shell/pits", "DomeShell0", "DenDoor", q+p, a_, hh, "the way down to the pits")
    # the smugglers' own door, on the side away from the sea
    x, y = 2.6, 5.0
    q = np.array([CX+x, CY+y, gz(x, y+1.2)])
    m = Mesh()
    N.shored(m, (0, 0, 0), H, 1.12, 2.14, 3)
    m.add(wares.cloth([(-1.5, .1, 2.75), (1.6, .1, 2.72), (1.75, 2.1, 2.25), (-1.6, 2.1, 2.3)], K.dyes(), "brown", sag=.14, hem="raw", seed=4))
    for k in (-1, 1):
        F.limb(m, [(k*1.62, 2.05, -.3), (k*1.60, 2.05, 2.36)], .05, W, "beam1", 6, 1.)
    s.put("ShoredDoor", m, q)
    s.put("LakeDoor", Q.door(seed=1), q, H)
    s.slot("shell/cut", "ShoredDoor", "LakeDoor", q, H, 2.14, "a square door that somebody cut and shored in a hurry")
    m = Mesh()
    T.Bank([(x-4.2, y-1.9, gz(x, y)-.2), (x, y-1.55, gz(x, y)-.2), (x+4.2, y-1.9, gz(x, y)-.2)], 3.6, 2.9, 55, ends=(2., 2.)).build(m, sheet=SHELL, plants=0)
    s.put("ShellShoulder", moved(m, (CX*0, 0, 0)), o, 0., "building")
    g = np.random.default_rng(3)
    for i in range(40):
        x, y = g.uniform(-30, 30), g.uniform(8, 30)
        if math.hypot(x-2.6, y-7) > 5 and math.hypot(x+17, y-8) > 5:
            s.plant("leafy" if i % 3 else "fern", CX+x, CY+y, g.uniform(.6, 1.2), i)
    for x, y, k, t in ((-24, 17, "tallpalm", 12.), (12, 22, "tallpalm", 14.), (25, 14, "palm", 2.4), (-6, 27, "tree", 9.)):
        s.plant(k, CX+x, CY+y, t, x)
    s.water.append(dict(id="show-lilmothiit/sea", what="the sea, coming in", level=0., at=land.world(CX, CY-30, 0), outline=[land.world(CX+a, CY+b)[:2] for a, b in ((-60, -60), (60, -60), (60, -16), (-60, -16))], flow=0))


def beach(s):
    S_ = Space(s, "SmugglersYard", "Behind the shell bank", "sailcloth over a square door, crates that came in by night", CX+2.8, CY+8.6, (4.0, 1.9), whose=WHO)
    S_.reserve("crates", "store", 2.7, -1.2, math.pi, (.95, .42, .72))
    S_.reserve("cart", "store", -2.5, .4, .4, (1.42, .42, .72))
    S_.reserve("cask", "store", 1.7, -1.3, math.pi, (.7, .7, 1.))
    S_.reserve("rope", "store", -1.9, -1.1, 0., (.5, .5, .2))
    S_.things += [it("crates", "stack of crates", "store", "moon sugar under straw", WHO, fills="crates"), it("cart", "handcart on its legs", "store", "for the road to Lilmoth", WHO, fills="cart"), it("cask", "store barrel", "store", "water for the boat", WHO, fills="cask"), it("sack", "tied sack", "store", "sugar", WHO, at="cask", side="left", gap=.1), it("rope", "rope coil", "store", "from a wreck", WHO, fills="rope"),
                  goods("on-cask", "cask", "household", "a bottle and a lantern", WHO, "bottle|lantern")]
    S_.write((0., 1.5, math.pi), "the way from the door to the track")


def pits():
    R = Room("ShellPits", "The store pits", "a chain of round pits in layered shell, each lit from its mouth, and an old house of the fox-folk below them", "store", WHO, ((.105, .108, .115), (.060, .058, .055), (.085, .085, .088)), "the middle of the pit, where the day falls")
    P = [F.Chamber((0, 0, 0), 3.0, 3.5, "shell", 61, open_=.72, up=.9), F.Chamber((8.2, 1.4, -.2), 3.2, 3.6, "shell", 62, open_=.75, up=.8), F.Chamber((16.6, -.6, -.4), 3.3, 3.6, "shell", 63, open_=.72, up=.8), F.Chamber((26.2, 1.6, -.8), 4.4, 4.5, "shell", 64, open_=.95, up=.6), F.Chamber((35.2, .6, -.6), 2.9, 3.3, "shell", 65, open_=.6, up=.9)]
    fox = F.Chamber((9.4, 10.2, -1.5), 3.2, 3.1, "lime", 66)
    ang = lambda a, b: math.atan2(b.at[1]-a.at[1], b.at[0]-a.at[0])
    runs = []
    for i, (a, b, w) in enumerate(zip(P, P[1:], ("two", "two", "way", "one"))):
        runs.append((f"Cut{i}", F.Run([a.gate(ang(a, b), w), b.gate(ang(b, a), w)], w, skin="shell", seed=70+i)))
    runs.append(("Ramp", F.Run([P[1].gate(H+.1, "two"), (8.9, 6.6, -1.1), fox.gate(-H-.15, "two")], "two", skin="shell", seed=75)))
    da, db = np.array([-7.2, -2.2, .5]), np.array([15.2, 6.6, .1])
    runs.append(("In", F.Run([P[0].gate(math.pi+.3, "two"), (*da, .25)], "two", skin="shell", seed=76)))
    runs.append(("Cut", F.Run([P[2].gate(H+.25, "two"), (*db, -H)], "two", (1.3, 2.2), skin="shell", seed=77)))
    P[0].niche(1.9, .5, 1., .66, 1.2)
    A = [K.shelf(P[0], -1.2, .9, 1.5), K.shelf(P[1], -.75, .95, 1.5), K.shelf(P[4], 1.5, .8, 1.5), K.shelf(fox, .4, .95, 1.5), K.shelf(fox, 2.7, .95, .9)]
    for i, c in enumerate(P):
        m = Mesh()
        c.build(m)
        if i in (0, 1, 3, 4):
            J = {0: ((.9, 1.2, 2.6), (2.8,)), 1: ((-2.1, -1.8, 2.4, -1.45), (-1.95,)), 3: ((.7, .92, 1.15, 1.38, 1.62, -.9, -1.12, -1.35), (.82, 1.05, 1.28)), 4: ((.3, .62, -.6), (2.3,))}[i]
            K.neck_jars(m, c, J[0], .55, i*3)
            K.neck_jars(m, c, J[1], 1.2, i*5+1)
        R.here(f"Pit{i}", m, c.at, "room")
    m = Mesh()                                              # the last pit: small beds in a row
    e = P[4]
    for i, t in enumerate((-1.3, -1.95, -2.6+.02)):
        K.nest(m, e.at+e.dir(t)*1.95, t+H, 1.0, .72, i)
    R.here("PitBeds", m, e.at)
    m = Mesh()
    fox.build(m)
    K.hearth(m, fox.at, .62, None, 3)
    K.painting(m, fox, 1.55, .8, 2.0, 1.9, "hearth")
    K.painting(m, fox, 3.7, .85, 2.0, 1.3, "ash")
    K.low_table(m, fox.at+[-1.3, .9, 0], .5, .36, 2)
    for i, (x, y) in enumerate(((-1.9, .2), (-.75, 1.6))):
        K.seat(m, fox.at+[x, y, 0], .23, .2, i)
    R.here("FoxHouse", m, fox.at, "room")
    for k, r in runs:
        m = Mesh()
        r.build(m)
        if k in ("In", "Cut"):
            for i, t in enumerate((.5, .98)):
                p, a, w, h = r.at(t)
                if k == "In":
                    K.rib(m, p, a, 2*w, h, i, .12)
        R.here("Shell"+k, m, r.P[r.n//2])
    m = Mesh()                                              # a crab's scrape through a wall, the smugglers' shoring and awning
    N.shored(m, db-[0, .12, 0], -H, 1.12, 2.14, 4, deep=1.0)
    m.add(wares.cloth([P[2].at+[-1.9, 2.0, 2.45], P[2].at+[.4, 2.55, 2.5], P[2].at+[.5, .4, 2.2], P[2].at+[-1.7, .1, 2.15]], K.dyes(), "brown", sag=.16, hem="raw", seed=2))
    for x, y in ((.5, .4), (-1.7, .1)):
        K.prop(m, P[2].at+[x, y, 0], P[2].at+[x, y, 2.2], 3, .05)
    R.here("Shoring", m, P[2].at)
    R.put("DenDoor", K.door(*F.WIDTHS["two"], 1), da, .25)
    R.door("shell/pits", "DenDoor", "", da, .25, *F.WIDTHS["two"], "out to the low end of the bank")
    R.put("LakeDoor", Q.door(seed=1), db, -H)
    R.door("shell/cut", "LakeDoor", "", db, -H, 1.12, 2.14, "out behind the bank")
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    for i, c in enumerate(P):                               # each lit from its own mouth
        z = c.at[2]+c.z_[-1]
        R.day(f"mouth-{i}", c.at+[.1, .1, z-c.at[2]+.6], c.at+[.7-.3*i % 1, .5, 0], (2600, 2600, 1500, 5200, 2600)[i], (.90, .94, 1.), 7., .85, .3, "the day in the pit's mouth")
        R.glow(f"bounce-{i}", c.at+[.3, .2, .7], (70, 70, 45, 110, 70)[i], (.95, .93, .88), 4.5, .6, "the day off white shell")
    m, L = Mesh(), []
    L.append(K.lantern(m, P[2].at+[1.4, .6, 2.55], .4, .15))
    craft.rope(m, [P[2].at+[1.4, .6, 3.2], P[2].at+[1.4, .6, 2.5]], .009, K.S, sides=4, tail=False)
    L.append(K.lantern(m, fox.at+[1.0, -.6, 2.7], .4, .15))
    R.here("PitLamps", m, P[2].at)
    for i, p in enumerate(L):
        R.lamp(f"lamp-{i+1}", p)
    for n, c in zip("ABCDE", P):
        R.zone(n, c)
    R.zone("F", fox)
    X = R.things
    st = lambda c, *q, who=WHO: [R.stand(c, t, p, w, who, i[0] if i else None) for t, p, w, *i in q]
    p2 = P[2]
    R.reserve("table", "table", p2.at[0]-.75, p2.at[1]+1.25, 0., (1.5, .92, .9), p2.at[2])
    X += [it("table", "work table", "table", "the count is made here, under sailcloth", WHO, fills="table"), it("stool", "stool", "seat", "the headman's", WHO, at="table", side="front", gap=.12), goods("on-table", "table", "papers", "moon sugar, coins, a pen and a candle", WHO, "moon sugar|coin|pen|candle", "full")]
    st(p2, (-.55, "strongbox", "the headman's; he has the key", "box"), (-.95, "stack of crates", "contraband"), (-1.45, "store barrel", "ale"), (-1.85, "crate", "straw"), (-2.25, "tied sack", "sugar"), (.55, "stack of small casks", "spirits"), (.12, "tied sack", "sugar"), (2.65, "wide basket", "shells"))
    k = next(i for i, q in enumerate(X) if q["id"] == "box")
    X[k] = box("box", "strongbox", "treasure", 3, "skooma, coin and stolen blades that wait for a buyer", WHO, fills="box")
    st(P[0], (-.5, "wide basket", "shell"), (2.15, "deep basket", "rope ends"), (-1.75, "tall jar", "dust"), who=FREE)
    st(P[1], (.75, "wide jar", "dust"), (1.05-.0, "lidded basket", "it falls apart when it is touched"), (-.75, "crate", "a robber's: he did not come back for it"), (2.85-.0, "tall jar", "dust"), who=FREE)
    st(P[3], (2.35, "wide basket", "crab claws"), (-1.75, "tall jar", "silver, and coloured glass", "silver"), (-2.1, "wide jar", "the clan's bells and rings"), (1.95, "deep basket", "bones"), (-.5, "wide jar", "dust"), who=FREE)
    st(P[4], (2.75, "small lidded basket", "carved foxes"), (.95, "murk jar", "a sealed jar of healing paste, still good", "mix"), (0.05, "wide jar", "dust"), who=FREE)
    st(fox, (1.05, "wide basket", "driftwood"), (-.35, "firewood", "driftwood"), (3.25, "small lidded basket", "beads"), (-.9, "tall jar", "dry"), (2.2, "deep basket", "cockles"), (-2.45, "wide jar", "dry"), who=FREE)
    X += [goods("s0", "shelf-0", "stores", "a robber's bottle and two lockpicks", FREE, "bottle|lockpick", "some"), goods("s1", "shelf-1", "stores", "beakers of the fox-folk's", FREE, "beaker|dish|pot", "full"), goods("s2", "shelf-2", "offerings", "an amethyst and a doll, for whoever got well", FREE, "gem amethyst|doll", "few"),
          goods("s3", "shelf-3", "household", "bowls and a ladle", FREE, "bowl|dish|ladle", "full"), goods("s4", "shelf-4", "offerings", "a shell with a pearl's place in it", FREE, "shell|candle", "few")]
    R.people = [dict(who=WHO, at="table", side="back", does="counts")]
    R.gives = dict(who=WHO, before="a square door in white shell", use="dungeon", open="by day", lock="none", gives=[dict(kind="goods", what="the sealed jar in the last pit", new=False, at=["mix"]), dict(kind="treasure", what="the smugglers' strongbox", new=False, at=["box"])], why="daylight falls through each pit's mouth on what is left in it")
    R.view("the first pit", (-1.9, -1.3, 1.62), (1.9, .9, 1.1), 17)
    R.view("the smugglers' pit", tuple(p2.at+[1.9, -1.4, 1.62]), tuple(p2.at+[-1.1, 1.0, 1.]), 17)
    R.view("the great pit", tuple(P[3].at+[-3.2, -1.2, 1.62]), tuple(P[3].at+[2.0, 1.2, 1.2]), 16)
    R.view("the last pit", tuple(e.at+[-1.3, 1.6, 1.62]), tuple(e.at+[.5, -1.6, .6]), 16)
    R.view("the fox's house", tuple(fox.at+[.6, -2.3, 1.62]), tuple(fox.at+[-.3, 1.9, 1.1]), 17)
    return R
