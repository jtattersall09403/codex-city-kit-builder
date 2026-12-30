"""Scene two: a hall under a hill, hung with kites, that the fox-folk dug to hide their children. A ramp goes down its wall past eighty sleeping-holes to three rooms and standing water."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_green as E_
import den_rich as R_
import den_room as M_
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
                views=[v(k, "from the hollow way", (1.2, -26.), (0., -11., 4.2), 24), v(k, "at the door", (-1.6, -21.4), (.1, -15.5, 2.7), 26), v(k, "on the hill among the poles", (-6.5, -5.2), (3.5, 5., 7.6), 24), v(k, "from the road", (-11.6, -23.6), (1., -6., 4.2), 24), v(k, "the scholar's camp", (15.5, 15.8), (11., 21., 1.8), 24)],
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
    s.put("MouthWay", m, o+p+K.out(a)*1.22)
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
        K.line_pole(m, (CX+x, CY+y, gz(x, y)-.2), b, g.uniform(5.0, 7.2), (CX+q[0], CY+q[1], gz(*q)-.05), i)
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
    lift = lambda x, y: land.ground(CX+np.asarray(x), CY+np.asarray(y))
    # the hollow way: its banks held by stones and plaited fences, all of it overgrown
    m = Mesh()
    for k in (-1, 1):
        L = [(k*2.0, -14.6), (k*2.25, -17.), (k*2.35, -19.6), (k*2.6, -22.4)]
        E_.stone_bank(m, L, .62, lift, 3+k, (.17, .36), (k, 0))
        E_.fence(m, [(k*3.0, -15.0), (k*3.2, -17.5), (k*3.3, -20.), (k*3.7, -23.6)], .82, lift, 5+k)
    s.put("HollowWay", s_den.moved_(m, (0, -19., 0)), (CX, CY-19., 0.))
    from shapely.geometry import LineString, Point
    path = LineString([(.4, -14.), (0, -19.), (.8, -24.), (2., -34.)]).buffer(1.05)
    camp = Point(11., 21.4).buffer(3.6)
    grow = lambda x, y: not path.contains(Point(x, y)) and not camp.contains(Point(x, y)) and math.hypot(x, y+12.2) > 3.6
    for i, (x0, y0, x1, y1) in enumerate(((-20, -27, -1, -8), (1, -27, 20, -8), (-20, -8, 0, 12), (0, -8, 20, 12), (-10, 12, 18, 27))):
        m = Mesh()
        ok = lambda x, y: x0-.1 <= x <= x1+.1 and y0-.1 <= y <= y1+.1 and path.distance(Point(x, y)) > .2 and not camp.contains(Point(x, y))
        E_.sod(m, lift, (x0-.5, y0-.5, x1+.5, y1+.5), ok, .95, .03, i)
        P = E_.strew(lift, (x0, y0, x1, y1), 1000 if i < 2 else 760, i+3, grow, 2.6, .35)
        E_.sward(m, P[::4], i, "fern")
        E_.sward(m, np.delete(P, slice(0, None, 4), 0), i+9, "grass", (.2, .56))
        s.put(f"KiteSward{i}", m, (CX, CY, 0.), 0., "building")
    m = Mesh()
    P = np.concatenate([E_.along([(k*2.3, -14.6), (k*2.6, -19.6), (k*3., -24.)], 110, .7, lift, 8+k, True) for k in (-1, 1)])
    P = P[[grow(x, y) for x, y, _ in P]]
    E_.sward(m, P, 31, "fern")
    P = E_.along([(.4, -15.4), (0, -19.), (.8, -24.), (2., -31.)], 150, .8, lift, 12, True, .85)
    E_.sward(m, P, 32, "low")
    s.put("WayGreen", m, (CX, CY, 0.), 0., "building")
    g = np.random.default_rng(12)
    n = 0
    while n < 64:
        t, r = g.uniform(0, math.tau), g.uniform(15, 33)
        x, y = r*math.cos(t), r*math.sin(t)
        if not grow(x, y) or (abs(x-1) < 3.4 and y < -8):
            continue
        k = ("fern", "leafy", "fern", "shrub", "leafy", "flowering")[n % 6]
        s.plant(k, CX+x, CY+y, g.uniform(.7, 1.25) if k != "shrub" else g.uniform(1.1, 2.1), t)
        n += 1
    ring = [(25, "tree", 12.6), (27, "tallpalm", 13.), (30, "tree", 11.), (24, "banana", 5.5), (28, "tree", 12.9), (32, "tree", 12.), (24, "palm", 2.5), (31, "tallpalm", 15.)]
    for i in range(34):
        t = -1.15+i*(math.tau-.85)/34+.05*math.sin(i*5)
        r, k, h_ = ring[i*3 % 8]
        q = r+1.5*math.sin(i*2.7)
        if not camp.buffer(2.5).contains(Point(q*math.cos(t), q*math.sin(t))):
            s.plant(k, CX+q*math.cos(t), CY+q*math.sin(t), h_*(.86+.14*math.sin(i*1.9)**2), t)
    s.lamp("scholar-fire", (CX+11.6, CY+21.2, gz(11.6, 21.2)+.12), "cook", width=.6)
    m = Mesh()
    for i in range(9):
        t = i*math.tau/9
        K.pebble(m, (CX+11.6+.5*math.cos(t), CY+21.2+.5*math.sin(t), gz(11.6, 21.2)-.04), .16)
    for k in (-1, 1):                                       # his shelter: a hide over two hoops
        F.limb(m, [(CX+8.2+k*1.05, CY+21.4+q, gz(8.2, 21.4)-.1+z) for q, z in ((-1.1, 0.), (-.95, 1.1), (-.4, 1.85), (.3, 1.95), (.95, 1.2), (1.15, 0.))], .04, W, "beam1", 6, 1.)
    from lite import wares
    z = gz(8.2, 21.4)
    q = [(CX+9.5, CY+21.75, z+1.98), (CX+6.9, CY+21.75, z+1.98), (CX+6.9, CY+20.25, z+.70), (CX+9.5, CY+20.25, z+.70)]
    K.awning(m, *q, "brown", 3)
    from den_stock import S as CORD, craft as cr
    for p, dx in ((q[2], -.45), (q[3], .45), (((q[2][0]+q[3][0])/2, q[2][1], z+.66), 0.)):     # pegged down on its low side
        e = np.array([p[0]+dx, p[1]-.75, gz(p[0]+dx-CX, p[1]-.75-CY)+.10])
        cr.rope(m, [np.array(p), e], .010, CORD, sides=4, tail=False)
        F.limb(m, [e+[0, .06, -.25], e+[0, -.05, .10]], [.022, .028], W, "beam1", 5, .95)
    M_.mats(m, [(CX+8.2, CY+21.0, .03, 2.1, .95)], 4, z+.03)
    M_.log_seat(m, (CX+10.6, CY+20.5, gz(10.6, 20.5)-.03), .20, .34, 2)
    M_.log_seat(m, (CX+12.5, CY+20.4, gz(12.5, 20.4)-.03), .22, .36, 5)
    from den_green import boulder
    g = np.random.default_rng(6)
    for i in range(12):                                     # ash and burnt ends round the fire
        t = g.uniform(0, math.tau)
        e = np.array([CX+11.6+.8*math.cos(t), CY+21.2+.8*math.sin(t), gz(11.6, 21.2)+.02])
        F.limb(m, [e, e+[g.normal(0, .16), g.normal(0, .16), .02]], [.022, .014], W, "beam0", 5, (.22, .20, .19))
    s.here("ScholarCamp", m, (CX+10, CY+21, 1.2))


def lee(s):
    S = Space(s, "KiteLee", "The scholar's camp", "a hide over two hoops, a fire and a table of drawings, on the side of the hill where no wind comes", CX+11.6, CY+21.4, (3.0, 2.2), whose=SCHOLAR)
    S.reserve("table", "table", 1.9, .3, 0., (.95, .9, .9))
    S.reserve("crate", "store", -1.6, 1.5, math.pi, (.65, .5, .4))
    S.reserve("chest", "chest", -2.2, .2, 1.7, (.75, .52, .55))
    S.things += [it("table", "small table", "table", "he draws what he may not touch", SCHOLAR, fills="table"), it("stool", "stool", "seat", "he sits facing the fire", SCHOLAR, at="table", side="back", gap=.16), it("crate", "crate", "store", "paper, kept dry", SCHOLAR, fills="crate"),
                 box("chest", "small chest", "household", 1, "his money and three kite-poles that he was told to leave", SCHOLAR, fills="chest"), it("drawn", "small wide basket", "store", "drawings that the wind would have", SCHOLAR, at="crate", side="left", gap=.15), goods("drawings", "table", "papers", "his book on the marsh peoples, a letter, ink, a pen and a candle", SCHOLAR, "certificate|ink|pen|candle|book: Tribes of Murkmire", "some")]
    S.write((0., -1.7, 0.), "the ground between his table and his fire")


HOLES, TOP = 40, 7.0


def hall():
    R = Room("KiteHall", "The hall of kites", "one round hall as deep as a tower is high, a ramp down its wall past eighty sleeping-holes, and a kitchen, a school and a sickroom that open off the water at its foot", "temple", WHO, ((.050, .054, .064), (.018, .018, .018), (.030, .031, .034)), "the middle of the hall, over which the kites hang")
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
    M_.lips(m, c, .062, None, 1.2, .08)
    # each hole has its sign and here and there its curtain; a band of runners follows the ramp down between floor and roof
    H_ = [(q[0], q[1]) for q in c.niches]
    for i, (a, z) in enumerate(H_):
        up = i % 2
        if up:
            M_.signs(m, c, [(a, z+.70)], .26)
        if i % 5 in (0, 3) or i % 5 == 4:                   # something small hangs in the mouth: a kite, a charm on a cord
            q = c.at+c.dir(a)*(c.rz(z+.5)-.13)+c.side(a)*(.36 if i % 2 else -.36)+[0, 0, z+.70]
            craft.rope(m, [q+c.dir(a)*.12+[0, 0, .05], q, q-[0, 0, .10]], .006, K.S, sides=3, tail=False)
            K.card(m, [[q-[0, 0, .08+y*.30]+c.side(a)*x*w_-c.dir(a)*.03*(1-abs(x)) for x in (-1, 0, 1)] for y, w_ in ((0, .015), (.42, .12), (1., .012))], K.PAPERS["ribbon"], col=(1., .95, .9))
            craft.rope(m, [q-[0, 0, .37], q-[0, 0, .46]+c.side(a)*.03, q-[0, 0, .56]], .008, K.S, sides=3, col=(1.5, .7, .3), tail=False)
        if i % 5 in (1, 2):
            p = c.at+c.dir(a)*(c.rz(z+.3)-.10)
            w = .20+.06*(i % 3)
            F.limb(m, [p+c.side(a)*x+[0, 0, z+.70] for x in (.52, -.52)], .018, W, "beam1", 5, K.PALE)
            M_.curtain(m, p+c.side(a)*.44+[0, 0, z+.70], -c.side(a), -c.dir(a), 2.2*w, .55+.05*(i % 3), "orange" if i % 3 else "brown", i)
        if i % 5 in (0, 3):                                 # what they slept in is still there: a roll of matting, straw pushed to the mouth
            b = c.at+c.dir(a)*(c.rz(z+.2)+.16)+[0, 0, z+.10]
            F.limb(m, [b+c.side(a)*x+c.dir(a)*.03*math.sin(x*9+i) for x in (-.30, 0, .30)], .075, K.S, "mat", 7, (1.25, .95, .62) if i % 2 else (1.3, .72, .40))
        elif i % 5 == 4:
            M_.wheel(m, c.at+c.dir(a)*(c.rz(z+.3)-.04)+c.side(a)*.62+[0, 0, z+.36], a+math.pi, .24, i)
    for i in range(13):
        a = a0-.55-i*.46
        z = zr(a)+2.72
        if z < 9.5:
            M_.runners(m, c, a-.232, a+.232, z, 1.0, i*.49, climb=TOP/(a0-a1)/c.R)
    for i, a in enumerate(np.arange(a0-.8, a1+.3, -1.05)):  # pegs with small things on them where the wall between the holes is wide
        z = zr(a)+2.45
    R.here("KiteHall", m, (0, 0, 0), "hall")
    m = Mesh()
    F.ledge(m, c, a_in+.24, a_in-.22, TOP, TOP, 2.0, 1.1, 5)
    F.ledge(m, c, a0, a1, TOP, .02, 1.95, 1.0, 6)
    from den_green import boulder
    g = np.random.default_rng(15)
    for i in range(120):                                    # the water's edge: stones and clods that have come off the walls
        t = g.uniform(0, math.tau)
        if all(abs(math.remainder(t-q[0], math.tau))*c.R > q[5]/2+.35 for q in c.gates if q[2] < 2.):
            boulder(m, c.dir(t)*(c.rz(.1)-g.uniform(.0, .55)**1.4)+[0, 0, .02], g.uniform(.10, .34), i, .7, (.66, .56, .46), .5)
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
            w_ = .05*math.sin(i*2.3)
            R_.log(m, [P[-1]-[0, 0, .25], P[-1]+[w_, -w_, .45], P[-1]+[w_*.6, w_, .98]], [.068, .058, .050], W, "beam0", i, .95, 7, 2)
            for h_ in (.86, .45):
                R_.lashing(m, P[-1]+[w_*.6, 0, h_], (0, 0, 1.), .066, 4, .013, c.side(a))
    X = np.array(P)
    for h_ in (.86, .45):
        R_.log(m, X[:-1]+[[0, 0, h_+.028*math.sin(i*1.7+h_*9)] for i in range(len(X)-1)], np.full(len(X)-1, .042), W, "beam1", int(h_*10), 1.05 if h_ > .5 else .9, 7, 9)
    for i in range(0, N-2):                                 # and under the upper one cords with a child's treasures: shells, seeds, a scrap of paper
        for u in (.25, .5, .75):
            q = X[i]*(1-u)+X[i+1]*u+[0, 0, .84]
            l_ = .18+.16*((i*7+int(u*4)*5) % 5)/4
            craft.rope(m, [q, q-[0, 0, l_]], .0045, K.S, sides=3, tail=False)
            for j in range(3):
                e = q-[0, 0, l_*(.4+.3*j)]
                F.limb(m, [e+[0, 0, .022], e+[0, 0, .006], e-[0, 0, .020]], [.004, .018-.003*j, .004], W if (i+j) % 2 else K.S, "beam1" if (i+j) % 2 else "reed", 5, ((1.3, 1.1, .8), (1.5, .7, .3), (.7, .5, .4))[(i+j) % 3])
    L_ = c.dir(a_in+.24)*(c.rz(TOP)-1.8)
    for a in np.linspace(a_in+.24, a_in-.2, 3):
        q = c.dir(a)*(c.rz(TOP)+.12-1.94)+[0, 0, TOP]
        F.limb(m, [q-[0, 0, .25], q+[0, 0, .92]], .055, W, "beam0", 7, .95)
    F.limb(m, [c.dir(a)*(c.rz(TOP)+.12-1.94)+[0, 0, TOP+.86] for a in np.linspace(a_in+.24, a_in-.2, 5)], .035, W, "beam1", 6, 1.05)
    for i in range(0, N-2, 1):
        q = (X[i]+X[i+1])/2
        d = X[i+1]-X[i]
        m.solid(q+[0, 0, .5], (np.hypot(*d[:2])+.05, .08, 1.0), math.atan2(d[1], d[0]))
    for i in range(1, N-1):                                 # half logs set against the ramp's face, a rail pegged along their heads
        q = X[i]-c.dir(a0-i*6.3/N)*.02
        lo = max(.0, X[i][2]-1.02)
        if X[i][2]-lo > .3:
            F.limb(m, [[q[0], q[1], lo-.05], [q[0], q[1], X[i][2]-.02]], [.085, .07], W, "beam1", 6, .82)
    F.limb(m, [p-[0, 0, .09] for p in X[:-1]], .075, W, "beam0", 7, .88)
    R.here("RampRail", m, (0, 0, 3.))
    m = Mesh()                                              # what holds the hill up: great bent poles to a ring at the crown, two rings of withies, roots
    for i in range(9):
        t = i*math.tau/9+.12
        near = (a0-t) % math.tau                            # it springs from over the holes, wherever the ramp is there
        foot = 10. if abs(math.remainder(t-a_in, math.tau)) < .4 else min(9.4, zr(a0-near)+3.9)
        v0 = float(np.interp(foot, c.z_, c.v_))
        k = int(np.argmax(c.r_ < 1.62))
        P = np.array([c.f(np.array(t*c.R), np.array(v))-c.dir(t)*.16 for v in np.linspace(v0, c.v_[k], 12)])
        P[-1, 2] -= .1
        Q = M_.smooth(P, 2)
        R_.log(m, Q, np.linspace(.27, .17, len(Q)), W, "beam0", i, np.linspace(.75, .95, len(Q)), 9, 3)
        for k in (-1, 1):                                   # two thinner poles bound to each, that were pulled down with it
            R_.log(m, Q[::2]+K.side(t)*k*np.linspace(.27, .15, len(Q[::2]))[:, None]+c.dir(t)*.03, np.linspace(.10, .06, len(Q[::2])), W, "beam1", i+20+9*k, .85, 6, 1)
        for j in (1, 4, 7, 10):
            craft.bind(m, P[j], P[min(j+1, 11)]-P[j-1], .36-.013*j, 7, K.S, rope=.026, sides=11, col=(1.0, .78, .52))
        b = P[0]+c.dir(t)*.34-[0, 0, .55]
        R_.log(m, [b, P[0]+[0, 0, .1]], [.20, .17], W, "beam1", i, .85, 8, 1)
        K.cliff_stone(m, b-c.dir(t)*.16-[0, 0, .10], .44, i, "LmEarth", (1., .94, .86))      # a corbel of clay carries each
        craft.member(m, P[0]-K.side(t)*.55-[0, 0, .08]+c.dir(t)*.10, P[0]+K.side(t)*.55-[0, 0, .08]+c.dir(t)*.10, .20, .16, W, "beam0", up=(0, 0, 1), col=.85, seed=i)
        for z in (9.6, 11.0):
            if z < P[0, 2]:
                continue
            j = int(np.argmin(abs(P[:, 2]-z)))
            R_.lashing(m, P[j]-c.dir(t)*.10, P[min(j+1, 11)]-P[j-1], .27, 6, .024, c.side(t))
    for z in (9.6, 11.0):                                   # bundles of withies round the hill's inside, bound every pace
        for k, (y, w, r_) in enumerate(((0, .075, .34), (.12, .050, .30), (-.11, .055, .31), (.03, .045, .44))):
            A = np.linspace(0, math.tau, 41)
            F.limb(m, [c.dir(b)*(c.rz(z+y)-r_+.015*math.sin(b*9+k*2))+[0, 0, z+y+.03*math.sin(b*7+k)] for b in A], w, W, "beam0" if k % 2 else "beam1", 6, (1.0-.08*k, .90-.07*k, .78-.06*k), tip=False)
        for b in np.arange(0, math.tau, .30):
            craft.bind(m, c.dir(b)*(c.rz(z)-.36)+[0, 0, z], c.side(b), .165, 3, K.S, rope=.020, sides=8, col=(.95, .72, .48))
    zc = float(c.z_[int(np.argmax(c.r_ < 1.62))])-.18
    crown = Mesh()
    R_.frame_rows(crown, c, 1.62, zc, .20, 3, 9)
    R_.fringe(crown, c, 1.66, zc+.05, 34, (.35, 1.5), 4)
    R.here("HallCrown", crown, (0, 0, 10.))
    for k, (lo, hi) in enumerate(((.60, .74), (.74, .88))):
        grown = Mesh()
        R_.roots_of(grown, c, 7, 5+k, 1.5, lo, hi)
        R.here(f"HallRoots{k}", grown, (0, 0, 10.))
    R.here("HallRibs", m, (0, 0, 10.))
    # kites: a few great ones in the middle, the rest before the holes
    m = Mesh()
    g = np.random.default_rng(8)
    for i in range(7):
        a, r, z = i*2.4, 1.2+i*.52, 9.2-i*1.02+g.uniform(-.3, .3)
        K.kite(m, (r*math.cos(a), r*math.sin(a), z), "great" if i % 3 == 0 else "fox", a+1.9, .30+.1*(i % 3), (r*.5*math.cos(a), r*.5*math.sin(a), min(12.4, c.H-.1-.05*r*r)), i)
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
    A = [K.shelf(kitchen, t, .95, w) for t, w in ((-.9, 2.3), (.95, 1.5))]+[K.shelf(school, -.05, 1.0, .9), K.shelf(school, 3.35, 1.0, .9)]+[K.shelf(sick, 1.2, .85, 1.5), K.shelf(sick, 5.0, .85, .9)]
    NK = M_.niches(kitchen, [(1.62, 1.55), (1.86, 1.55), (2.1, 1.55), (4.02, 1.55), (4.26, 1.55)], .48, .36)
    NQ = M_.niches(sick, [(2.28, 1.02), (2.96, 1.02), (3.64, 1.02), (4.36, 1.05)], .52, .38)
    kitchen.build(m)
    M_.lips(m, kitchen, .055)
    M_.ribs(m, kitchen, 6, .42, .12, .5, (.66,), seed=6)
    K.hearth(m, kitchen.at, .78, None, 4)
    M_.withy_hood(m, kitchen.at, .85, 1.95, kitchen.H-.1, 5)
    K.roots(m, kitchen, 12, 3, (.5, 1.2))
    g = np.random.default_rng(12)
    for i in range(9):                                      # the orange dye-root, that grew out of the wall and back into it
        t, z, l = g.uniform(.10, .80), g.uniform(1.75, 2.45), g.uniform(.35, .95)
        P = []
        for k in np.linspace(0, 1, 7):
            t += g.normal(0, .035)
            q = kitchen.f(np.array((t % math.tau)*kitchen.R), np.array(float(np.interp(z-l*k, kitchen.z_, kitchen.v_))))
            P.append(q-kitchen.dir(t)*(.045*math.sin(k*math.pi)-.02))
        F.limb(m, P, np.array([.020, .042, .050, .040, .028, .016, .006])*g.uniform(.6, 1.1), W, "beam0", 6, np.array((1.75, .66, .22))*g.uniform(.75, 1.), tip=False)
    M_.ash(m, kitchen.at, .46, 3)
    for i, t in enumerate((1.55, 1.78, 2.02)):
        K.jar(m, kitchen.at+kitchen.dir(t)*2.62, .85-.12*i, .28-.03*i, i % 2, i, i != 1)
    M_.pegs(m, kitchen, -1.75, 1.55, 1.6, "bhnhb", 3)
    M_.pegs(m, kitchen, 2.75, 1.5, 1.3, "hbnh", 6)
    M_.wall_herbs(m, kitchen, 1.4, 2.5, 2.25, 8, 3, .32)
    M_.wall_herbs(m, kitchen, 3.8, 4.9, 2.25, 8, 5, .32)
    M_.runners(m, kitchen, -2.2, -.2, 2.02, .34, .3)
    R.here("Kitchen", m, kitchen.at, "room")
    m = Mesh()
    q = kitchen.at
    M_.mats(m, [(q[0]+.4, q[1]+1.6, .2, 1.9, 1.1), (q[0]-.5, q[1]-1.7, .5, 1.9, 1.1), (q[0]+1.7, q[1]-.1, 1.5, 1.7, 1.)], 4, q[2]+.018)
    M_.sherds(m, q+[-1.4, 1.5, 0], .5, 10, 2)
    M_.litter(m, q, 2.7, 20, 7, (.06, .14))
    R.here("SoftKitchen", m, kitchen.at)
    m = Mesh()
    school.build(m)
    M_.lips(m, school, .055)
    M_.ribs(m, school, 6, .52, .12, .5, (.72,), seed=7)
    K.painting(m, school, 2.07, .92, 2.75, 1.22, "ash")
    R_.plaster(R_.more(m, "Lath"), school, 8, 3, spare=[(2.07, .92, 2.75, 1.22), (.80, 1.0, 1.7, 1.3)])
    M_.runners(m, school, -.75, .42, 1.62, .42)
    M_.runners(m, school, 2.62, 3.9, 1.62, .42, .4)
    q = school.at
    B1, B2 = M_.bench(m, school, -.95, .72, .36, .55, mat="LmLime"), M_.bench(m, school, 2.62, 4.05, .36, .55, mat="LmLime")
    K.low_table(m, q+[0., 1.55, 0], .62, .38, 1)
    for i, (x, y) in enumerate(((-1.45, .15), (-.5, -.12), (.5, -.12), (1.45, .15), (-1.0, -.95), (0., -1.1), (1.0, -.95))):
        (M_.log_seat if i % 3 != 1 else K.seat)(m, q+[x, y, 0], .20, .27 if i % 3 != 1 else .16, i)
    K.seat(m, q+[.1, 2.35, 0], .30, .22, 3)
    A_ = np.linspace(.98, .60, 5)                           # five masks in a row on their rail, small coats on the rail below
    for i, t in enumerate(A_):
        K.mask(m, q+school.dir(t)*(school.rz(2.0)-.09)+[0, 0, 2.02], t+math.pi, i, .24)
    F.limb(m, [q+school.dir(t)*(school.rz(2.0)-.05)+[0, 0, 2.05] for t in np.linspace(1.06, .52, 6)], .035, W, "beam1", 6)
    M_.pegs(m, school, .80, 1.52, 1.25, "cc-c", 7)
    M_.garland(m, q+[-2.55, .5, 2.72], q+[2.55, .8, 2.72], .22, 11, .22, 5)
    K.roots(m, school, 12, 8, (.4, 1.1))
    R.here("School", m, school.at, "room")
    m = Mesh()
    M_.mats(m, [(q[0]-1.0, q[1]-.3, .15, 2.0, 1.2), (q[0]+1.0, q[1]-.3, -.12, 2.0, 1.2), (q[0], q[1]-1.35, .05, 2.1, 1.1), (q[0]+.1, q[1]+1.7, .1, 2.0, 1.1)], 5, q[2]+.018)
    for i, (x, y) in enumerate(((-1.05, .62), (1.0, .60), (-.45, -.62), (.52, -.60))):
        M_.cushion(m, q+[x, y, .05], i, .36, .36, .10, ("plain", "orange")[i % 2], i)
    for i, (p, a) in enumerate((B1[0], B1[-1], B2[0], B2[-1])):
        M_.cushion(m, p, a+math.pi, .40, .32, .11, ("orange", "brown")[i % 2], i+4)
    M_.litter(m, q, 3.1, 60, 9, (.06, .15))
    for t in np.arange(0, 6.2, .55):
        R_.scatter(m, q+school.dir(t)*(school.rz(.2)-.75), .5, 9, int(t*10), "crumb")
        R_.scatter(m, q+school.dir(t)*1.9, .9, 9, int(t*11), "straw")
    R.here("SoftSchool", m, school.at)
    m = Mesh()
    sick.build(m)
    M_.lips(m, sick, .055)
    M_.ribs(m, sick, 7, .20, .11, .5, (.72,), seed=8)
    soft = Mesh()
    for i, t in enumerate((1.95, 2.62, 3.30, 3.98)):
        p = sick.at+sick.dir(t)*2.06
        K.nest(m, p, t+H, 1.0, .74, i)
        M_.cushion(soft, p+sick.side(t)*.27+[0, 0, .20], t+math.pi, .32, .24, .10, "plain", i)
        M_.sheet(soft, [p+sick.side(t)*x+sick.dir(t)*y+[0, 0, .245] for x, y in ((-.44, .28), (-.44, -.28), (.10, -.30), (.10, .30))], (1.35, 1.25, 1.08), .018, i, 4, 4, .06)
        M_.wheel(m, sick.at+sick.dir(t)*(sick.rz(1.62)-.05)+[0, 0, 1.50], t+math.pi, .34, i)
        M_.signs(m, sick, [(t, .96)], .26)
    K.mask(soft, sick.at+sick.dir(3.30)*1.92+[0, 0, .33], 3.30+math.pi, 0, .22)
    M_.wall_herbs(m, sick, 1.5, 4.5, 2.10, 27, 3, .32)
    for t in (1.3, 1.95, 2.62, 3.3, 3.98, 4.6, 5.4):
        R_.scatter(soft, sick.at+sick.dir(t)*(sick.rz(.2)-.75), .55, 9, int(t*10), "crumb")
        R_.scatter(soft, sick.at+sick.dir(t+.2)*(sick.rz(.2)-1.35), .7, 14, int(t*11), "straw")
    for i, t in enumerate((2.285, 3.64)):                   # undyed cloth between two beds, worn to holes
        p = sick.at+sick.dir(t)*(sick.rz(1.9)-.40)
        o = sick.dir(t)
        M_.sheet(m, [p-o*.60+[0, 0, 2.08], p+o*.28+[0, 0, 2.10], p+o*.30+[0, 0, .42], p-o*.46+[0, 0, .50]], (1.5, 1.42, 1.25), .06, i, 6, 7, .3)
    K.painting(m, sick, .60, .8, 1.6, .55, "tally")
    R_.plaster(R_.more(m, "Lath"), sick, 7, 5, low=1.9, high=2.9, spare=[(.60, .8, 1.6, .55)])
    CASE = []
    for i, t in enumerate((2.96, 1.60, 4.33)):              # cases of clay between the beds, with what was given
        CASE += K.clay_case(m, sick.at+sick.dir(t)*(sick.rz(.4)-.22), t+math.pi, .62, .32, .80, i)
    K.roots(m, sick, 10, 4, (.4, 1.2))
    p = sick.at+[.35, -.1, 0]                               # a cold brazier of clay on three feet
    prof = [(.04, .30), (.17, .32), (.27, .38), (.335, .47), (.345, .54), (.375, .555), (.38, .585), (.35, .60), (.31, .585), (.285, .52), (.20, .46), (.01, .44)]
    m.lathe("LmEarth", p, prof, 20, np.array([.6, .75, .85, .92, .8, 1.05, 1.15, 1.1, .8, .5, .35, .3])[:, None]*np.array([1.15, .82, .66]), wraps=1)
    for i in range(3):
        a_ = i*math.tau/3+.4
        F.limb(m, [p+K.out(a_)*.20+[0, 0, .42], p+K.out(a_)*.31+[0, 0, .30], p+K.out(a_)*.30+[0, 0, .12], p+K.out(a_)*.36+[0, 0, .015]], [.085, .070, .050, .062], M_.CLAY[M_.EARTH], "all", 7, (1.05, .76, .60))
        F.limb(m, [p+K.out(a_+1.05)*.36+[0, 0, .50], p+K.out(a_+1.05)*.42+[0, 0, .515], p+K.out(a_+1.05)*.41+[0, 0, .46], p+K.out(a_+1.05)*.345+[0, 0, .43]], .017, M_.CLAY[M_.EARTH], "all", 5, (1.0, .72, .56), tip=False)
    M_.ash(m, p+[0, 0, .44], .22, 5)
    m.solid(p+[0, 0, .29], (.6, .6, .58))
    M_.stool(m, sick.at+[-.35, .75, 0], .6, .42, .28, .32, 4)
    R.here("Sickroom", m, sick.at, "room")
    M_.mats(soft, [(sick.at[0]+.1, sick.at[1]+.5, .3, 1.9, 1.1), (sick.at[0]+.6, sick.at[1]-1.2, 1.2, 1.6, 1.)], 6, sick.at[2]+.018)
    M_.litter(soft, sick.at, 2.7, 26, 11, (.05, .13))
    R.here("SoftSick", soft, sick.at)
    R.fill("k-niche", NK, [("small pots of dye, dried to a cake", "dye|crock"), ("bowls", "bowl|bowl"), ("a kettle", "kettle"), ("roots", "root|garlic")], WHO)
    R.fill("s-niche", NQ, [("a doll, tucked in", "doll"), ("a bottle and a beaker", "bottle|beaker"), ("herbs", "herb|nightshade"), ("a turtle of wood", "doll turtle")], "free")
    R.fill("case", CASE, [("bowls", "bowl|bowl"), ("bottles, most of them empty", "bottle|bottle"), ("a mortar and a bottle", "mortar|bottle|beaker"), ("linen and a beaker", "beaker|bowl"), ("a dish and herbs", "dish|herb"), ("small bottles in a row", "bottle|beaker|bottle")], WHO)
    R.top("bench-l", B1[1][0], B1[1][1], (.8, .30, .5))
    R.top("bench-r", B2[1][0], B2[1][1], (.8, .30, .5))
    R.things += [goods("l-bench", "bench-l", "household", "toys, left in a row", "free", "doll turtle|doll|doll spriggan|flute", "full"), goods("l-bench-2", "bench-r", "papers", "schoolbooks, swollen with damp", "free", "book: A Children's Anuad|book: Yellow Book of Riddles|chart|book: How Hackwing Got Her Tail", "full")]
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    # light: three pipes of day, the herb-woman's lamps, the hearth is cold
    for i, (x, y, w) in enumerate(((1.4, .8, 15000), (-2.2, 1.7, 9000), (.2, -2.6, 9000))):
        R.day(f"pipe-{i+1}", (x, y, 12.0-.05*(x*x+y*y)), (x*1.9, y*1.9, 0.), w, (.80, .90, 1.), 14., .62, .25, "the day that comes down a clay pipe with a kite's line")
    R.glow("water", (0., 0., .9), 700, (.66, .80, .90), 9., 1.4, "the day thrown up by the standing water")
    m, L = Mesh(), []
    for i, a in enumerate((a0-.55, a0-2.05, a0-3.55, a0-5.0)):
        z = zr(a)+2.6
        r = c.rz(min(z, 11))-.55
        p = c.dir(a)*r+[0, 0, z]
        F.limb(m, [c.dir(a)*(c.rz(min(z, 11))+.1)+[0, 0, z+.12], p+[0, 0, .1], p], .03, W, "beam1", 6)
        L.append(K.lantern(m, p))
    for q, z in ((kitchen, 2.75), (school, 2.85), (sick, 2.65)):
        t_, r_, z = {id(kitchen): (2.6, 1.15, 2.75), id(school): (1.22, 1.45, 2.42), id(sick): (2.78, 1.05, 2.38)}[id(q)]
        p = q.at+q.dir(t_)*r_+[0, 0, z]
        craft.rope(m, [p+[0, 0, q.H-z-.15], p-[0, 0, .05]], .009, K.S, sides=4, tail=False)
        L.append(K.lantern(m, p))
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
    st(kitchen, (2.40, "wide basket", "dye-root, cut this spring"), (3.05-.3, "deep basket", "peel"), (.72, "tied sack", "old flour, gone to stone"), (-.28, "small firewood stack", "driftwood"), (4.44, "tall jar", "dry"), (3.0, "small lidded basket", "string"), (-2.12, "crate", "paste pots", "crate"), (-1.55, "small wide basket", "nutshells"), (4.90, "small crate", "orange paper in rolls"), (5.22, "small lidded basket", "canes cut to length"), (.2, "small wide basket", "more dye-root"))
    X += [goods("k-shelf", "shelf-0", "kitchen", "bowls, a pot and a ladle, all of them small", "free", "bowl|pot|ladle|dish", "full"), goods("k-shelf-2", "shelf-1", "stores", "dye-root and garlic", WHO, "root|garlic|dye", "some")]
    st(school, (1.75, "scroll chest", "the school's few books, swollen shut"), who="free")
    R.top("teacher", (2.6, 15.75, .745), -H, (.75, .75, .6))
    X += [goods("teacher-top", "teacher", "papers", "a pen, ink and a letter that stops in the middle", "free", "pen|ink|certificate", "some"), goods("l-shelf", "shelf-2", "household", "a flute and a doll", "free", "flute|doll", "some"), goods("l-shelf-2", "shelf-3", "papers", "a candle", "free", "candle|ink", "few")]
    st(sick, (.30, "wide jar", "water, once"), (-.62, "washstand", "for the healers' hands"), (5.98, "small lidded basket", "linen"), (1.45, "small wide basket", "rags"), (.66, "tall jar on a foot", "vinegar"), who="free")
    X += [goods("s-shelf", "shelf-4", "offerings", "a mortar, nightshade and a bottle: what they tried", "free", "mortar|nightshade|bottle|mountain flower blue", "some"), goods("s-shelf-2", "shelf-5", "offerings", "a garnet, given to whoever would sit up", "free", "gem garnet|beaker", "few")]
    for q, t, r, a, p, w in ((school, 3.35, 2.25, .4, "small crate", "slates"), (school, 5.30, 2.2, .2, "small wide basket", "acorns to count with"), (kitchen, 3.75, 1.45, .5, "deep basket", "dye-root, scraped and ready"), (kitchen, 1.3, 1.9, .5, "small wide basket", "onion skins, for the yellow"), (sick, 4.75, 1.25, .5, "small lidded basket", "lint")):
        R.by(q, t, r, a, p, w, WHO if q is kitchen else "free")
    R.spot("chest", c, a_in+.75, 4.9, a_in+.75+H, (.75, .52, .55), "chest")
    X += [box("chest", "small chest", "treasure", 2, "the teacher's: silver, and a light coat; it stands in the water under the ramp's foot", "free", fills="chest")]
    R.gives = dict(who=WHO, before="a painted way", use="dungeon", open="by day", lock="none", gives=[dict(kind="treasure", what="the teacher's chest", new=False, at=["chest"]), dict(kind="goods", what="dye-root, a flute and medicines", new=False, at=["k-shelf-2", "s-shelf"])], why="eighty holes, and somebody has hung a kite before each")
    R.view("from the ramp's head", (1.5, -6.9, TOP+1.62), (-2.2, 2.0, 6.1), 12)
    R.view("from the water", (-4.2, -4.6, 1.65), (1.6, 1.8, 5.2), 16)
    R.view("the painted way", (.15, -17.3, TOP+1.62), (.3, -9.5, TOP+1.40), 20)
    p = c.dir(a0-1.05)*6.8
    R.view("half way down", (p[0], p[1], zr(a0-1.05)+1.6), tuple(c.dir(a0-2.4)*7.4+[0, 0, zr(a0-2.4)+1.3]), 19)
    R.view("the school", tuple(school.at+[-.4, -2.6, 1.6]), tuple(school.at+[.1, 2., .9]), 18)
    R.view("the sickroom", tuple(sick.at+[2.1, -.7, 1.6]), tuple(sick.at+[-1.5, .5, .7]), 18)
    R.view("the kitchen", tuple(kitchen.at+[-2.3, -.4, 1.6]), tuple(kitchen.at+[1.4, .2, 1.1]), 18)
    return R
