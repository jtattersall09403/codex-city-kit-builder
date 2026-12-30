"""Scene two: a hall under a hill, hung with kites, that the fox-folk dug to hide their children. A ramp goes down its wall past eighty sleeping-holes to three rooms and standing water."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_turf as T
import land
from den_stock import W, craft
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it

CX, CY = land.AT["kites"]
WHO = "the herb-woman who hangs the kites"
SCHOLAR = "a scholar from Blackrose"


def gz(x, y):
    return float(land.ground(CX+x, CY+y))


def SCENE(v):
    k = "kites"
    return dict(id="kite-hall", key=k, title="The hall of kites", peoples=["lilmothiit"], review=True, line="The fox-folk dug this hall under a hill to hide their children from raiders. New paper kites hang before the sleeping-holes, and dead water stands on the floor.", radius=34, rooms=["KiteHall"], start=(0., -27., 0.), hour="morning",
                views=[v(k, "from the hollow way", (1.2, -26.), (0., -11., 4.2), 24), v(k, "at the door", (-1.6, -21.4), (.1, -15.5, 2.7), 26), v(k, "on the hill among the poles", (-6.5, -5.2), (3.5, 5., 7.6), 24), v(k, "from the road", (-15., -27.), (0., -4., 4.4), 26), v(k, "the scholar's camp", (15.5, 15.8), (11., 21., 1.8), 24)],
                inside=("KiteHall", "s_kites", "hall"), stands_for=["lilmothiit-ruin-1-m107", "lilmothiit-ruin-23-m103", "lilmothiit-ruin-m6-m97", "lilmothiit-ruin-12-m110"],
                covers=["mouth", "den-door", "vent", "chamber", "run", "ramp", "holes", "hearth", "clay-shelf", "kites", "charms", "murals", "fox-bed", "low-set", "toys", "store-jars", "flood", "hoops"])


def outside(s):
    s.section = "kites"
    h = T.Hump((0, 0, 0), 4.2, 3.7, seed=21, mouths=[(-H, "way")], foot=.8)
    m = Mesh()
    h.build(m, plants=40)
    T.leaves(m, h, 21, low=.50, tail=True)
    o = np.array([CX, CY-12.2, 1.2])
    s.put("DomeGate", m, o, 0., "building")
    p, a, w, hh, _ = h.face(0)
    m = Mesh()
    K.mouth(m, (0, 0, 0), a, w, hh, 6)
    s.put("MouthWay", m, o+p+K.out(a)*1.0)
    s.put("DenDoorWide", K.door(w, hh, 2), o+p, a)
    s.slot("kites/hall", "DomeGate", "DenDoorWide", o+p, a, hh, "the door of the kite hall")
    m = Mesh()                                              # the wind's poles, all bent one way, each with its pipe
    g = np.random.default_rng(3)
    for i in range(13):
        t, r = i*2.4+g.uniform(-.3, .3), 1.8+i*.78
        x, y = r*math.cos(t), r*math.sin(t)
        if y < -7.5:
            continue
        b = (1.5+g.uniform(-.2, .3), .5+g.uniform(-.2, .2))
        q = (x+b[0]*.8, y+b[1]*.8)
        K.line_pole(m, (CX+x, CY+y, gz(x, y)-.2), b, g.uniform(3., 4.4), (CX+q[0], CY+q[1], gz(*q)-.05), i)
    s.here("HillPoles", m, (CX, CY, 6.))
    m = Mesh()
    for x in (-3.4, 3.4):                                   # posts down the hollow way, charms between
        P = [K.post(m, (CX+x*(1+.05*i), CY-16.8-i*3.4, gz(x, -16.8-i*3.4)-.3), 2.7, .075, (0, 0), i+int(x)+60, rings=(.86,)) for i in range(3)]
        for a_, b_ in zip(P, P[1:]):
            K.charms(m, a_-[0, 0, .1], b_-[0, 0, .1], .34, 7, int(a_[1]), .19)
    s.here("WayPosts", m, (CX, CY-20, 1.2))
    m = Mesh()
    import s_den
    r = F.Run([(CX+x, CY+y, 0) for x, y in ((.4, -15.4), (0, -19.), (.8, -24.), (2., -31.))], (2.2, 1), step=.7, floor=False)
    X = np.linspace(-1, 1, 6)
    G = r.P[:, None]+r.S[:, None]*(X[None, :, None]*1.1*(1+.22*F.noise3(r.P, 4, 2.2))[:, None, None])
    G[..., 2] = land.ground(G[..., 0], G[..., 1])+.035-.10*(np.abs(X) > .99)
    m.grid("LmFloor", G, G[..., :2]/4., np.interp(np.abs(X), [0, .6, 1.], [1.05, .9, .55])[None]*np.ones(G.shape[:2]), True, back=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0))
    s.put("KitePath", s_den.moved_(m, (CX, CY, 0)), (CX, CY, 0.), 0., "building")
    g = np.random.default_rng(12)
    n = 0
    while n < 44:
        t, r = g.uniform(0, math.tau), g.uniform(13, 34)
        x, y = r*math.cos(t), r*math.sin(t)
        if (abs(x-1) < 3.6 and y < -8) or math.hypot(x-11, y-20) < 5:
            continue
        s.plant("fern" if n % 3 else "leafy", CX+x, CY+y, g.uniform(.6, 1.2), t)
        n += 1
    for x, y, k, t in ((-25, 14, "tree", 11.), (22, 26, "tree", 12.), (27, -8, "banana", 7.), (-22, -20, "tree", 10.), (12, -27, "palm", 2.4), (-9, 29, "tallpalm", 13.)):
        s.plant(k, CX+x, CY+y, t, x)
    s.lamp("scholar-fire", (CX+11.6, CY+21.2, gz(11.6, 21.2)+.12), "hearth", width=.6)
    m = Mesh()
    for i in range(9):
        t = i*math.tau/9
        K.pebble(m, (CX+11.6+.5*math.cos(t), CY+21.2+.5*math.sin(t), gz(11.6, 21.2)-.04), .16)
    for k in (-1, 1):                                       # his shelter: a hide over two hoops
        F.limb(m, [(CX+8.2+k*1.05, CY+21.4+q, gz(8.2, 21.4)-.1+z) for q, z in ((-1.1, 0.), (-.95, 1.1), (-.4, 1.85), (.3, 1.95), (.95, 1.2), (1.15, 0.))], .04, W, "beam1", 6, 1.)
    from lite import wares
    z = gz(8.2, 21.4)
    m.add(wares.cloth([(CX+9.4, CY+21.75, z+2.0), (CX+7.0, CY+21.75, z+2.0), (CX+7.0, CY+20.35, z+.75), (CX+9.4, CY+20.35, z+.75)], K.dyes(), "brown", sag=.10, hem="raw", seed=3))
    s.here("ScholarCamp", m, (CX+10, CY+21, 1.2))


def lee(s):
    S = Space(s, "KiteLee", "The scholar's camp", "a hide over two hoops, a fire and a table of drawings, on the side of the hill where no wind comes", CX+11.6, CY+21.4, (3.0, 2.2), whose=SCHOLAR)
    S.reserve("table", "table", 1.7, .5, 0., (.95, .9, .9))
    S.reserve("crate", "store", -1.6, 1.5, math.pi, (.65, .5, .4))
    S.reserve("chest", "chest", -1.9, -.4, -1.4, (.75, .52, .55))
    S.things += [it("table", "small table", "table", "he draws what he may not touch", SCHOLAR, fills="table"), it("stool", "stool", "seat", "he sits facing the fire", SCHOLAR, at="table", side="back", gap=.12), it("crate", "crate", "store", "paper, kept dry", SCHOLAR, fills="crate"),
                 box("chest", "small chest", "household", 1, "his money and three kite-poles that he was told to leave", SCHOLAR, fills="chest"), goods("drawings", "table", "papers", "a letter, ink, a pen and a candle", SCHOLAR, "certificate|ink|pen|candle", "some")]
    S.write((0., -1.7, 0.), "the ground between his table and his fire")


HOLES, TOP = 40, 7.0


def hall():
    R = Room("KiteHall", "The hall of kites", "one round hall as deep as a tower is high, a ramp down its wall past eighty sleeping-holes, and a kitchen, a school and a sickroom that open off the water at its foot", "temple", WHO, ((.075, .078, .088), (.026, .026, .026), (.046, .047, .050)), "the middle of the hall, over which the kites hang")
    c = F.Chamber((0, 0, 0), 8.6, 12.6, seed=31, step=.62)
    a_in = -H
    top = c.gate(a_in, "way", TOP, reach=c.rz(TOP)+.55)
    kitchen, school, sick = F.Chamber((13.4, 3.2, .36), 3.2, 3.0, seed=32), F.Chamber((2.6, 14.2, .36), 3.4, 3.1, skin="lime", seed=33), F.Chamber((-13.0, 4.6, .36), 3.1, 2.9, skin="lime", seed=34)
    ang = lambda q: math.atan2(q.at[1], q.at[0])
    runs = {}
    for k, q in (("Kitchen", kitchen), ("School", school), ("Sick", sick)):
        t = ang(q)
        runs[k] = F.Run([c.gate(t, "way"), q.gate(t+math.pi, "way")], "way", seed=len(k))
    door = np.array([0., -20.4, TOP+.5])
    painted = F.Run([top, (.5, -13., TOP+.1), (.3, -17., TOP+.35), (*door, H)], "way", skin="lime", seed=35)
    a0, a1 = a_in-.20, a_in-.20-6.45                        # the ramp's turn, from the landing to the water
    zr = lambda a: TOP*(1-(a0-a)/(a0-a1))
    n = 0
    for i in range(HOLES):
        a = a0-.16-i*(6.45-.62)/HOLES
        z = zr(a)
        if any(abs(math.remainder(a-t, math.tau)) < .24 and z < 2.9 for t in (ang(kitchen), ang(school), ang(sick))) or (abs(math.remainder(a-a_in, math.tau)) < .22 and z > 3.4):
            continue
        for up in (.42, 1.30):
            c.niche(a+(.03 if up > 1 else 0), z+up, .86, .60, 1.35, tint=.9)
            n += 1
    R.holes = n
    m = Mesh()
    c.build(m)
    R.here("KiteHall", m, (0, 0, 0), "hall")
    m = Mesh()
    F.ledge(m, c, a_in+.24, a_in-.22, TOP, TOP, 2.0, 1.1, 5)
    F.ledge(m, c, a0, a1, TOP, .02, 1.95, 1.0, 6)
    R.here("KiteRamp", m, (0, 0, 3.))
    # a kerb of bent rails along the ramp's edge, on stub posts, with cords of charms
    m = Mesh()
    N = 34
    P = []
    for i in range(N+1):
        a = a0-i*6.3/N
        z = zr(a)
        r = c.rz(max(z, 0.))+.12-1.95+.06
        P.append(c.dir(a)*r+[0, 0, z-.05])
        if i % 2 == 0 and i < N:
            F.limb(m, [P[-1]-[0, 0, .25], P[-1]+[0, 0, .92]], [.06, .045], W, "beam0", 7, .95)
    X = np.array(P)
    for h_ in (.86, .45):
        F.limb(m, X[:-1]+[0, 0, h_], .035, W, "beam1", 6, 1.05 if h_ > .5 else .9)
    L_ = c.dir(a_in+.24)*(c.rz(TOP)-1.8)
    for a in np.linspace(a_in+.24, a_in-.2, 3):
        q = c.dir(a)*(c.rz(TOP)+.12-1.94)+[0, 0, TOP]
        F.limb(m, [q-[0, 0, .25], q+[0, 0, .92]], .055, W, "beam0", 7, .95)
    F.limb(m, [c.dir(a)*(c.rz(TOP)+.12-1.94)+[0, 0, TOP+.86] for a in np.linspace(a_in+.24, a_in-.2, 5)], .035, W, "beam1", 6, 1.05)
    for i in range(0, N-2, 1):
        q = (X[i]+X[i+1])/2
        d = X[i+1]-X[i]
        m.solid(q+[0, 0, .5], (np.hypot(*d[:2])+.05, .08, 1.0), math.atan2(d[1], d[0]))
    R.here("RampRail", m, (0, 0, 3.))
    m = Mesh()                                              # what holds the hill up: great bent poles to a ring at the crown, two rings of withies, roots
    for i in range(11):
        t = i*math.tau/11+.12
        v0 = float(np.interp(8.4 if abs(math.remainder(t-a_in, math.tau)) > .4 else 10., c.z_, c.v_))
        P = [c.f(np.array(t*c.R), np.array(v))-c.dir(t)*.06 for v in np.linspace(v0, c.v_[-1]*.955, 9)]
        craft.bent(m, P, .24, .20, W, "beam0", up=c.side(t), arris=.02, col=.95, seed=i)
        b = P[0]+c.dir(t)*.2-[0, 0, .5]
        craft.member(m, b, P[0]-c.dir(t)*.10+[0, 0, .1], .26, .16, W, "beam1", col=.9, seed=i+30)
    for z in (9.6, 11.4):
        K.cover_ring(m, (0, 0, z), c.rz(z)-.18, .07, col=(1., .9, .8))
    K.cover_ring(m, (0, 0, 12.35), 1.5, .11, col=K.RUST)
    K.roots(m, c, 22, 5, (1., 2.6), .8)
    R.here("HallRibs", m, (0, 0, 10.))
    # kites: a few great ones in the middle, the rest before the holes
    m = Mesh()
    g = np.random.default_rng(8)
    for i in range(7):
        a, r, z = i*2.4, 1.2+i*.52, 9.2-i*1.02+g.uniform(-.3, .3)
        K.kite(m, (r*math.cos(a), r*math.sin(a), z), "great" if i % 2 == 0 else "fox", a+1.9, .30+.1*(i % 3), (r*.5*math.cos(a), r*.5*math.sin(a), min(12.4, c.H-.1-.05*r*r)), i)
    R.here("KitesGreat", m, (0, 0, 7))
    m = Mesh()
    for i in range(16):
        a = a0-.45-i*.36
        z = zr(a)+1.95
        r = c.rz(min(z, 9))-2.35-.4*(i % 3)
        K.kite(m, (r*math.cos(a), r*math.sin(a), z-.2+g.uniform(-.2, .5)), "fox" if i % 3 else "kit", a+H*(1 if i % 2 else -1)+g.normal(0, .3), .2+g.uniform(0, .3), (c.rz(z+1.5)*.97*math.cos(a), c.rz(z+1.5)*.97*math.sin(a), z+1.5), i+20)
    R.here("KitesSmall", m, (0, 0, 4))
    # the painted passage
    m = Mesh()
    painted.build(m)
    K.painting_run(m, painted, .06, .94, .62, 1.35, "frieze")
    for i, t in enumerate(np.linspace(0, 1, 6)):
        p, a, w, h = painted.at(t)
        K.rib(m, p, a, 2*w, h, i+2, .12, col=1.)
        if 0 < i < 5:
            K.charms(m, p+K.side(a)*w*.75+[0, 0, h*.80], p-K.side(a)*w*.75+[0, 0, h*.80], .10, 5, i, .15)
    R.here("PaintedWay", m, (0, -14., TOP))
    R.put("DenDoorWide", K.door(*F.WIDTHS["way"], 2), door, H)
    R.door("kites/hall", "DenDoorWide", "", door, H, *F.WIDTHS["way"], "out to the hollow way")
    for k, r in runs.items():
        m = Mesh()
        r.build(m)
        for i, t in enumerate((.02, .98)):
            p, a, w, h = r.at(t)
            K.rib(m, p, a, 2*w, h, i, .12)
        R.here("Way"+k, m, r.P[r.n//2])
    # three rooms
    m = Mesh()
    A = [K.shelf(kitchen, t, .95, w) for t, w in ((-.9, 2.3), (.95, 1.5))]+[K.shelf(school, t, .8, w) for t, w in ((.6, 1.5), (2.65, .9))]+[K.shelf(sick, 1.2, .85, 1.5), K.shelf(sick, 5.0, .85, .9)]
    kitchen.build(m)
    K.hearth(m, kitchen.at, .72, kitchen.H-.1, 4)
    K.roots(m, kitchen, 9, 3, (.8, 1.7))
    for i in range(7):                                      # the orange dye-root, that grew into the wall
        t = .15+i*.09
        p = kitchen.at+kitchen.dir(t)*(kitchen.rz(2.2)-.02)+[0, 0, 2.25]
        F.limb(m, [p, p-kitchen.dir(t)*.10-[0, 0, .3], p-kitchen.dir(t+.1)*.05-[0, 0, .62], p-kitchen.dir(t)*.12-[0, 0, .95]], [.04, .05, .03, .006], W, "beam0", 6, (1.75, .66, .22), tip=False)
    for i, t in enumerate((1.55, 1.78, 2.02)):
        K.jar(m, kitchen.at+kitchen.dir(t)*2.62, .85-.12*i, .28-.03*i, i % 2, i, i != 1)
    K.peg_rail(m, kitchen, -1.75, 1.7, 1.4, 5, 3)
    R.here("Kitchen", m, kitchen.at, "room")
    m = Mesh()
    school.build(m)
    K.painting(m, school, H, .72, 2.9, 1.5, "ash")
    K.painting(m, school, -.42, .85, 3.0, 1.35, "frieze")
    K.painting(m, school, 3.65, .85, 2.4, 1.35, "frieze")
    q = school.at
    K.low_table(m, q+[0., 1.55, 0], .55, .38, 1)
    for i, (x, y) in enumerate(((-1.35, -.1), (-.5, -.35), (.45, -.35), (1.3, -.1), (-.95, -1.15), (0., -1.3), (.95, -1.15))):
        K.seat(m, q+[x, y, 0], .23, .20, i)
    K.seat(m, q+[.1, 2.35, 0], .30, .26, 3)
    for i, t in enumerate((1.18, 1.98)):
        K.mask(m, q+school.dir(t)*(school.rz(2.1)-.10)+[0, 0, 2.3], t+math.pi, i)
    R.here("School", m, school.at, "room")
    m = Mesh()
    sick.build(m)
    for i, t in enumerate((1.95, 2.62, 3.30, 3.98)):
        K.nest(m, sick.at+sick.dir(t)*2.10, t+H, 1.0, .74, i)
        K.mask(m, sick.at+sick.dir(t)*(sick.rz(1.6)-.09)+[0, 0, 1.72], t+math.pi, i, .24)
    K.painting(m, sick, .60, .8, 1.6, 1.3, "ash")
    K.roots(m, sick, 3, 4, (.3, .7))
    R.here("Sickroom", m, sick.at, "room")
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    # light: three pipes of day, the herb-woman's lamps, the hearth is cold
    for i, (x, y, w) in enumerate(((1.4, .8, 15000), (-2.2, 1.7, 9000), (.2, -2.6, 9000))):
        R.day(f"pipe-{i+1}", (x, y, 12.0-.05*(x*x+y*y)), (x*1.9, y*1.9, 0.), w, (.80, .90, 1.), 14., .62, .25, "the day that comes down a clay pipe with a kite's line")
    R.glow("water", (0., 0., .9), 480, (.66, .80, .90), 9., 1.4, "the day thrown up by the standing water")
    m, L = Mesh(), []
    for i, a in enumerate((a0-.55, a0-2.05, a0-3.55, a0-5.0)):
        z = zr(a)+2.6
        r = c.rz(min(z, 11))-.55
        p = c.dir(a)*r+[0, 0, z]
        F.limb(m, [c.dir(a)*(c.rz(min(z, 11))+.1)+[0, 0, z+.12], p+[0, 0, .1], p], .03, W, "beam1", 6)
        L.append(K.lantern(m, p))
    for q, z in ((kitchen, 2.75), (school, 2.85), (sick, 2.65)):
        L.append(K.lantern(m, q.at+q.dir(-.6 if q is not kitchen else 2.6)*1.15+[0, 0, z]))
    p, a, w, h = painted.at(.55)
    L.append(K.lantern(m, p+[0, 0, h-.03], .32, .12))
    R.here("HallLamps", m, (0, 0, 5))
    for i, p in enumerate(L):
        R.lamp(f"lantern-{i+1}", p)
    ring = [(8.6*math.cos(t), 8.6*math.sin(t)) for t in np.linspace(0, math.tau, 40, endpoint=False)]
    R.pools = [(ring, .20, (.30, .38, .36))]
    R.water = [dict(id="hall-water", level=.20, depth=.2, what="black water to the ankle, still; the kites lie in it", outline=[[round(x, 2), round(y, 2)] for x, y in ring])]
    R.zone("A", c, 3., .62)
    for n_, q in (("K", kitchen), ("L", school), ("S", sick)):
        R.zone(n_, q)
    X = R.things
    st = lambda q, *rows, who=WHO: [R.stand(q, t, p, w, who, i[0] if i else None) for t, p, w, *i in rows]
    st(kitchen, (2.32, "wide basket", "dye-root, cut this spring"), (3.05-.3, "deep basket", "peel"), (.45-.02, "tied sack", "old flour, gone to stone"), (-.28, "small firewood stack", "driftwood"), (4.05-.02, "tall jar", "dry"), (3.88-.1, "small lidded basket", "string"), (-2.12, "crate", "paste pots", "crate"), (-1.42, "small wide basket", "nutshells"), (4.62, "small crate", "orange paper in rolls"), (5.1, "small lidded basket", "canes cut to length"), (.2, "small wide basket", "more dye-root"))
    X += [goods("k-shelf", "shelf-0", "kitchen", "bowls, a pot and a ladle, all of them small", "free", "bowl|pot|ladle|dish", "full"), goods("k-shelf-2", "shelf-1", "stores", "dye-root and garlic", WHO, "root|garlic|dye", "some")]
    st(school, (.0+.12, "small crate", "slates"), (3.05, "small lidded basket", "chalk"), (5.45, "scroll chest", "the school's few books, swollen shut"), (5.05, "small wide basket", "acorns to count with"), (.38+.75, "tall jar on a foot", "lamp oil"), (3.62+.1, "bench", "for the parents who came to listen"), who="free")
    R.reserve("teacher", "top", q := 2.6, 15.75, 0., (.75, .75, .6), .74, True) if False else R.reserve("teacher", "top", 2.6, 15.75, 0., (.75, .75, .6), .73, True)
    X += [goods("teacher-top", "teacher", "papers", "a pen, ink and a letter that stops in the middle", "free", "pen|ink|certificate", "some"), goods("l-shelf", "shelf-2", "household", "a flute and a doll", "free", "flute|doll", "some"), goods("l-shelf-2", "shelf-3", "papers", "a candle", "free", "candle|ink", "few")]
    st(sick, (.18, "wide jar", "water, once"), (-.62, "washstand", "for the healers' hands"), (5.98, "small lidded basket", "linen"), (.95-.45, "small wide basket", "rags"), (4.6, "tall jar on a foot", "vinegar"), who="free")
    X += [goods("s-shelf", "shelf-4", "offerings", "a mortar, nightshade and a bottle: what they tried", "free", "mortar|nightshade|bottle|mountain flower blue", "some"), goods("s-shelf-2", "shelf-5", "offerings", "a garnet, given to whoever would sit up", "free", "gem garnet|beaker", "few")]
    R.spot("chest", c, a_in+.75, 5.6, a_in+.75+H, (.75, .52, .55), "chest")
    X += [box("chest", "small chest", "treasure", 2, "the teacher's: silver, and a light coat; it stands in the water under the ramp's foot", "free", fills="chest")]
    R.gives = dict(who=WHO, before="a painted way", use="dungeon", open="by day", lock="none", gives=[dict(kind="treasure", what="the teacher's chest", new=False, at=["chest"]), dict(kind="goods", what="dye-root, a flute and medicines", new=False, at=["k-shelf-2", "s-shelf"])], why="eighty holes, and somebody has hung a kite before each")
    R.view("from the ramp's head", (.9, -6.9, TOP+1.62), (-1.2, 3.5, 4.6), 17)
    R.view("from the water", (-4.2, -4.6, 1.65), (1.6, 1.8, 5.2), 16)
    R.view("the painted way", (.15, -18.6, TOP+2.05), (.3, -9.5, TOP+1.25), 22)
    p = c.dir(a0-1.5)*6.7
    R.view("half way down", (p[0], p[1], zr(a0-1.5)+1.6), tuple(c.dir(a0-3.0)*6.4+[0, 0, zr(a0-3.)+1.2]), 19)
    R.view("the school", tuple(school.at+[-.4, -2.6, 1.6]), tuple(school.at+[.1, 2., .9]), 18)
    R.view("the sickroom", tuple(sick.at+[2.1, -.7, 1.6]), tuple(sick.at+[-1.5, .5, .7]), 18)
    R.view("the kitchen", tuple(kitchen.at+[-2.3, -.4, 1.6]), tuple(kitchen.at+[1.4, .2, 1.1]), 18)
    return R
