"""Scene one: a den village of the fox-folk round its pool, and the warren under its great dome."""
import math

import numpy as np

import den_fit as K
import den_green as E_
import den_form as F
import den_rich as R_
import den_room as M_
import den_turf as T
import land
from den_stock import EARTH, FLOOR, STONE, W, craft
from lite import cover, wares
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it

CX, CY = land.AT["den"]
WHO = "the digger who has made camp"
WARM = (1., .60, .30)
# the domes: name, x, y, size, seed, mouth (turn, width) or None
CLAN, BACK = (0., 11.5), (-13.5, 7.5)


def gz(x, y):
    return float(land.ground(CX+x, CY+y))


def dome(s, key, x, y, size, seed, mouths=(), leaf=.33, sink=0., ruin=None, gone=0., **k):
    z = gz(x, y)
    h = T.Hump((0, 0, 0), size=size, seed=seed, mouths=mouths, sink=sink, ruin=ruin, **k)
    m = Mesh()
    h.build(m)
    if leaf is not None:
        T.leaves(R_.more(m, "Leaves") if ruin else m, h, seed, low=leaf, gone=gone, tail=not gone)
    s.put(key, m, (CX+x, CY+y, z-.04), 0., "building")
    return h, np.array([CX+x, CY+y, z-.04])


def outside(s):
    s.section = "den"
    h, o = dome(s, "DomeClan", *CLAN, "clan", 2, [(-1.75, "two")])
    p, a, w, hh, _ = h.face(0)
    m = Mesh()
    K.mouth(m, (0, 0, 0), a, w, hh, 1)
    s.put("MouthTwo", m, o+p+K.out(a)*1.28)
    s.put("DenDoor", K.door(w, hh, 1), o+p, a)
    s.slot("den/warren", "DomeClan", "DenDoor", o+p, a, hh, "the great dome's door: boards in a bent hoop")
    h, o = dome(s, "DomeBack", *BACK, "home", 11, [(-.75, "two")])
    p, a, w, hh, _ = h.face(0)
    m = Mesh()
    K.mouth(m, (0, 0, 0), a, w, hh, 4, cloth=False)
    s.put("MouthTwoB", m, o+p+K.out(a)*1.28)
    s.put("DenDoor", K.door(w, hh, 1), o+p, a)
    s.slot("den/back", "DomeBack", "DenDoor", o+p, a, hh, "the small dome's door: the warren's other way out")
    # the rest of the village: one fallen in, one sunk to its roof, stores, and dens for kits
    dome(s, "DomeFallen", 12.5, 6.5, "home", 5, ruin=(-2.35, .85), leaf=.42, gone=.30)
    dome(s, "DomeSunk", -13., -5.5, "home", 6, sink=.95, leaf=.45, gone=.30)
    dome(s, "DomeKitA", -5.6, 17.8, "kit", 7, leaf=.25)
    dome(s, "DomeKitB", 14., -4.6, "kit", 8, [(2.6, (.72, .92))], leaf=.36)
    dome(s, "DomeKitC", 7.2, 17.5, "kit", 9, [(-1.9, (.72, .92))], leaf=.36)
    dome(s, "DomeStore", -18., 0.5, "kit", 10, leaf=.30)
    m = Mesh()                                              # the ridge over the winding run, between the two doors
    T.Bank([(-4.2, 13.6, 0), (-7.4, 14.6, 0), (-10.4, 12.6, 0), (-12., 10., 0)], 3.4, 1.0, 12, ends=(.5, .5)).build(m)
    s.put("RidgeRun", m, (CX, CY, gz(-8, 13)-.05), 0., "building")
    for i, (x, y) in enumerate(((-3.2, 13.2), (-7.7, 14.7), (1.6, 14.4))):
        z = gz(x, y)+(2.35 if i != 1 else .85)
        m = Mesh()
        e = K.vent(m, (0, 0, 0), .62+.1*i, .18, i)
        s.put(f"Vent{i}", m, (CX+x, CY+y, z))
        if i < 2:
            s.smoke(f"den-vent-{i}", (CX+x, CY+y, z+.75), f"Vent{i}")
    # paths of trodden earth, laid as thin aprons at the mouths and round the pool
    line = [(-1.2, 4.6), (-.6, 1.8), (-6.8, 1.6), (-9.6, 3.2)], [(-6.8, 1.6), (-9.2, -4.5), (-3.5, -12.5), (5., -13.), (11., -8.)], [(-3.5, -12.5), (-4.5, -18.), (-3.5, -24.)], [(-.6, 1.8), (5.5, 3.2), (8.6, 3.)], [(5.5, 3.2), (10.6, -1.6), (11., -8.)]
    m = Mesh()
    for i, L in enumerate(line):
        path(m, L, 1.5 if i else 1.8, i)
    s.put("DenPaths", m, (CX, CY, 0.), 0., "building")
    # posts with charms from dome to dome, a drying line, kites on the great dome
    P = {}
    for i, (x, y, h_) in enumerate(((-4.6, 4.4, 2.5), (3.4, 4.2, 2.6), (7.6, 1.4, 2.3), (-9.2, .4, 2.4), (-7.6, -9.6, 2.4), (.6, -14., 2.5), (7.4, -11.6, 2.3))):
        z = gz(x, y)
        m = Mesh()
        P[i] = K.post(m, (CX+x, CY+y, z-.25), h_+.25, .07, (.05*math.sin(i*2), .05*math.cos(i*3)), i+40, rings=(.86,))
        s.here(f"CharmPost{i}", m, (CX+x, CY+y, z))
    for i, (a_, b_) in enumerate(((0, 1), (1, 2), (0, 3), (3, 4), (4, 5), (5, 6))):
        m = Mesh()
        K.charms(m, P[a_]-[0, 0, .1], P[b_]-[0, 0, .1], .42, 9 if i else 11, i+3, .2)
        s.here(f"CharmCord{i}", m, (P[a_]+P[b_])/2)
    m = Mesh()
    for i, (x, y, b, pi) in enumerate(((3.7, 14.9, (1.5, .5), (5.0, 15.4)), (-2.3, 16.3, (1.6, .4), (-.8, 16.7)))):
        K.line_pole(m, (CX+x, CY+y, gz(x, y)-.2+(.6 if i else .6)), b, 3.4, (CX+pi[0], CY+pi[1], gz(*pi)+.15), i)
    s.here("LinePoles", m, (CX, CY+15, 1.2))
    m = Mesh()                                              # the pool's landing: flat stones and a mooring log nobody uses
    g = np.random.default_rng(4)
    for i in range(26):
        t = 2.0+g.uniform(-.9, .9)
        r = 5.6+g.uniform(-.6, .9)
        x, y = 1.+1.25*r*math.cos(t), -5.+r*math.sin(t)
        K.pebble(m, (CX+x, CY+y, gz(x, y)-.08), g.uniform(.2, .45))
    s.here("PoolStones", m, (CX, CY-1, .5))
    m = Mesh()                                              # a drying frame, hides and dyed mats over it
    x0, y0 = -5.6, 5.2
    for k in (-1, 1):
        for q in (-1, 1):
            F.limb(m, [(x0+k*1.1+q*.35, y0+q*.25, gz(x0, y0)-.2), (x0+k*1.1-q*.06, y0-q*.05, gz(x0, y0)+1.95)], [.05, .04], W, "beam1", 6, 1.)
    F.limb(m, [(x0-1.45, y0, gz(x0, y0)+1.85), (x0, y0, gz(x0, y0)+1.80), (x0+1.45, y0, gz(x0, y0)+1.86)], .035, W, "beam0", 6, 1.05)
    for j, (x, row) in enumerate(((-.75, "hide"), (.1, "orange"), (.85, "brown"))):
        z = gz(x0, y0)+1.86
        m.add(wares.cloth([(x0+x-.38, y0+.03, z), (x0+x+.38, y0+.03, z), (x0+x+.36, y0+.10, z-1.05), (x0+x-.36, y0+.10, z-1.05)], K.dyes(), row, sag=.03, hem="raw", seed=j))
    m.solid((x0, y0, gz(x0, y0)+1.), (2.6, .5, 2.))
    s.here("DryingFrame", m, (x0, y0, gz(x0, y0)))
    # green: thick at the feet of what is built and along the paths, trees close behind
    doms = [(0, 11.5, 5.9), (-13.5, 7.5, 4.5), (12.5, 6.5, 4.4), (-13., -5.5, 4.4), (-5.6, 17.8, 2.9), (14., -4.6, 2.9), (7.2, 17.5, 2.9), (-18., .5, 2.9)]
    import shapely
    from shapely.geometry import LineString, Point
    way = shapely.unary_union([LineString(L).buffer(.80 if i else .95) for i, L in enumerate(line)])
    wet = lambda x, y: math.hypot((x-1.)/1.25, y+5.) < 6.3
    yard = shapely.box(-4.8, 1.2, 4.6, 5.6)
    grow = lambda x, y: not wet(x, y) and not way.contains(Point(x, y)) and not yard.contains(Point(x, y)) and all(math.hypot(x-a_, y-b_) > r_-.35 for a_, b_, r_ in doms)
    lift = lambda x, y: land.ground(CX+np.asarray(x), CY+np.asarray(y))
    for i, (x0, y0, x1, y1) in enumerate(((-22, -17, 0, 1.4), (0, -17, 20, 1.4), (-22, 1.4, 0, 23), (0, 1.4, 20, 23))):
        m = Mesh()
        E_.sod(m, lift, (x0-.4, y0-.4, x1+.4, y1+.4), lambda x, y: x0-.1 <= x <= x1+.1 and y0-.1 <= y <= y1+.1 and not wet(x*1.01, y) and way.distance(Point(x, y)) > .25 and not yard.contains(Point(x, y)), .8, .03, i)
        P = E_.strew(lift, (x0, y0, x1, y1), 860, i+3, grow, 2.6, .30)
        E_.sward(m, P[::3], i, "fern")
        E_.sward(m, np.delete(P, slice(0, None, 3), 0), i+9, "grass")
        P = np.concatenate([E_.along(L, 60, 1.3, lift, i*7+j, True, .72) for j, L in enumerate(line)])
        P = P[[x0 <= x < x1 and y0 <= y < y1 and grow(x, y) for x, y, _ in P]]
        E_.sward(m, P, i+20, "low")
        s.put(f"DenSward{i}", m, (CX, CY, 0.), 0., "building")
    m = Mesh()
    P = np.array([(1.+1.25*r*math.cos(t), -5.+r*math.sin(t)) for t, r in zip(np.linspace(0, math.tau, 150), 6.35+.5*np.sin(np.arange(150)*2.4))])
    P = P[[not way.contains(Point(*p)) for p in P]]
    E_.sward(m, np.column_stack([P, lift(P[:, 0], P[:, 1])]), 41, "grass", (.4, .9))
    g = np.random.default_rng(12)                           # the bank's own face: sedge hanging over it, roots out of it, stones slid down it
    P = np.array([(1.+1.25*r*math.cos(t), -5.+r*math.sin(t)) for t, r in zip(g.uniform(0, math.tau, 420), g.uniform(5.35, 6.3, 420))])
    E_.sward(m, np.column_stack([P, lift(P[:, 0], P[:, 1])-.03])[::2], 43, "dune", (.25, .60))
    E_.sward(m, np.column_stack([P, lift(P[:, 0], P[:, 1])-.02])[1::2], 44, "low")
    for i in range(30):
        t, q = g.uniform(0, math.tau), []
        for r in np.linspace(6.35, 5.3, 6):
            t += g.normal(0, .035)
            q.append((1.+1.25*r*math.cos(t), -5.+r*math.sin(t)))
        F.limb(m, [(x, y, float(lift(x, y))+.02+.03*math.sin(j*1.7)) for j, (x, y) in enumerate(q)], np.linspace(g.uniform(.025, .05), .008, 6), W, "beam0", 5, (.95, .86, .72), tip=False)
    for i in range(34):
        t, r = g.uniform(0, math.tau), g.uniform(5.3, 6.3)
        x, y = 1.+1.25*r*math.cos(t), -5.+r*math.sin(t)
        E_.boulder(m, (x, y, float(lift(x, y))+.02), g.uniform(.10, .28), i+60)
    for i, (x, y, r, n_) in enumerate(((4.6, -7.6, 2.0, 20), (-3.4, -3.6, 1.9, 18), (2.4, -1.9, 1.2, 10), (-1.8, -8.6, 1.7, 14), (6.0, -3.6, 1.3, 10))):
        E_.pads(m, (x, y), r, n_, 0., i)
    for i, (x, y, r) in enumerate(((-5.9, -7.2, .62), (-6.3, -5.9, .40), (7.4, -9.0, .70), (8.6, -7.6, .46), (3.9, 1.3, .52), (-4.4, .3, .55), (6.9, -.4, .44), (-1.2, -12.1, .5))):
        E_.boulder(m, (x, y, float(lift(x, y))+r*.18), r, i+3)
    s.put("PoolGreen", m, (CX, CY, 0.), 0., "building")
    g = np.random.default_rng(9)
    n = 0
    while n < 70:
        t, r = g.uniform(0, math.tau), g.uniform(13, 33)
        x, y = r*math.cos(t), r*math.sin(t)
        if (abs(x+3.5) < 2.4 and y < -8) or not grow(x, y):
            continue
        k = ("fern", "leafy", "fern", "shrub", "leafy", "flowering")[n % 6]
        s.plant(k, CX+x, CY+y, g.uniform(.7, 1.25) if k != "shrub" else g.uniform(1.1, 2.1), t)
        n += 1
    ring = [(27, "tree", 12.6), (25, "tallpalm", 13.), (30, "tree", 11.), (23.5, "banana", 5.5), (28, "tree", 12.9), (32, "tree", 12.), (24, "palm", 2.5), (29, "tallpalm", 15.)]
    for i in range(20):                                     # under them, close behind the domes, what makes a wall of leaves
        t = -.55+i*(math.tau-2.1)/20+.06*math.sin(i*3)
        q = 21.5+1.6*math.sin(i*2.1)
        k, h_ = (("tree", 6.4), ("shrub", 2.2), ("tree", 5.2), ("banana", 4.8), ("shrub", 2.0))[i % 5]
        if way.distance(Point(q*math.cos(t), q*math.sin(t))) > 1.5:
            s.plant(k, CX+q*math.cos(t), CY+q*math.sin(t), h_, t)
    for i in range(34):
        t = -.95+i*(math.tau-1.35)/34+.05*math.sin(i*5)     # open to the south, where one comes in
        r, k, h_ = ring[i*3 % 8]
        s.plant(k, CX+(r+1.5*math.sin(i*2.7))*math.cos(t), CY+(r+1.5*math.sin(i*2.7))*math.sin(t), h_*(.86+.14*math.sin(i*1.9)**2), t)
    for i in range(34):                                     # and the marsh forest behind them
        t = -.75+i*(math.tau-1.75)/34+.04*math.sin(i*7)
        q = 35.5+3.*math.sin(i*2.3)
        s.plant(("tree", "tree", "tallpalm")[i % 3], CX+q*math.cos(t), CY+q*math.sin(t), (12.9, 11.8, 14.5)[i % 3], i)
    s.water.append(dict(id="show-lilmothiit/den-pool", what="the den field's pool: still, brown, its bed out of sight", level=0., at=land.world(CX+1, CY-5., 0), outline=[land.world(CX+1+1.25*7.5*math.cos(t), CY-5.+7.5*math.sin(t))[:2] for t in np.linspace(0, math.tau, 24, endpoint=False)], flow=0))


def moved_(m, at):
    from rec import moved
    return moved(m, at)


def path(m, L, wide, seed):
    """Trodden earth between two places, its edges uneven, a finger over the ground."""
    r = F.Run([(CX+x, CY+y, 0) for x, y in L], (wide, 1), step=.7, floor=False)
    X = np.linspace(-1, 1, 6)
    G = r.P[:, None]+r.S[:, None]*(X[None, :, None]*wide/2*(1+.22*F.noise3(r.P*1., seed, 2.2))[:, None, None])
    G[..., 2] = land.ground(G[..., 0], G[..., 1])+.035-.10*(np.abs(X) > .99)
    c = np.interp(np.abs(X), [0, .6, 1.], [1.05, .9, .55])[None]*(1+.08*F.noise3(G, seed+3, 1.6, 2))
    m.grid(FLOOR, G, G[..., :2]/4., np.clip(c, 0, 1), True, back=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0))


def village(s):
    """The ground before the great dome, where the digger works by day."""
    S = Space(s, "DenField", "Before the great dome", "a digger's finds laid out to dry between the pool and the door, and a cold camp fire", CX-.2, CY+4.1, (4.2, 1.7), whose=WHO)
    S.reserve("crates", "store", 2.4, .9, 2.6, (.65, .45, .4))
    S.reserve("table", "table", .8, -.1, .2, (.95, .9, .9))
    S.reserve("basket", "store", 3.2, .2, 2., (.5, .5, .6))
    S.reserve("barrel", "store", -3.3, .9, math.pi*1.0, (.7, .7, 1.))
    S.things += [it("crates", "crate", "store", "packed with straw for Blackrose", WHO, fills="crates"), it("table", "small table", "table", "finds are brushed clean here in the light", WHO, fills="table"), it("basket", "deep basket", "store", "earth to be sieved", WHO, fills="basket"),
                 it("stool", "stool", "seat", "the digger sits with the dome behind", WHO, at="table", side="right", gap=.14), it("barrel", "store barrel", "store", "rain water: nobody drinks from the pool", WHO, fills="barrel"),
                 goods("finds", "table", "tools", "a chipped bowl, a beaker and a ladle", WHO, "bowl|beaker|broom", "some")]
    S.write((-1.2, 1.2, 3.1), "the way from the pool to the door")


def warren():
    R = Room("Warren", "The warren under the great dome", "five dug rooms joined in a ring behind a round hearth, a digger's camp in the first of them, and a sixth room that he has not found", "home", WHO, ((.050, .042, .034), (.030, .025, .020), (.042, .035, .028)), "the ring of floor round the hearth, where a clan sat")
    hearth = F.Chamber((0, 0, 0), size="hearth", seed=3, open_=.62, up=.9)
    sleep = F.Chamber((9.4, 2.6, 0.), 3.1, 3.0, seed=5)
    store = F.Chamber((6.2, 11.0, -.75), size="den", seed=6)
    elder = F.Chamber((-8.6, -3.2, 0.), size="den", skin="lime", seed=7)
    kits = F.Chamber((-9.3, 6.6, 0.), 2.2, 2.45, skin="lime", seed=8)
    # ways, each between two gates
    door_a = np.array([-.9, -9.6, .55])
    ga = -1.75
    r_in = F.Run([hearth.gate(ga, "two"), (-1.2, -7., .25), (*door_a, -1.62+math.pi)], "two", seed=11)
    r_sl = F.Run([hearth.gate(.15, "way"), (5.9, 1.5, .05), sleep.gate(math.pi+.12, "way")], "way", seed=12)
    r_st = F.Run([sleep.gate(1.55, "two"), (10.2, 8.2, -.35), (9.8, 10.9, -.7), store.gate(.0, "two")], "two", seed=13)
    door_b = np.array([-3.4, 16.2, .35])
    r_bk = F.Run([store.gate(2.5, "two"), (2.4, 14.6, -.55), (-.6, 15.6, -.1), (*door_b, 0.)], "two", seed=14)
    r_el = F.Run([hearth.gate(math.pi+.12, "two"), (-5.4, -1.4, .0), elder.gate(.45, "two")], "two", seed=15)
    r_ki = F.Run([hearth.gate(2.15, "one"), (-3.6, 5.2, .0), (-5.2, 8.6, .0), (-7.4, 9.6, .0), kits.gate(1.15, "one")], "one", seed=16)
    # holes, shelves
    for i, t in enumerate((-.95, -.42, .12, .66)):
        sleep.niche(t, .42, 1.0, .66, 1.55)
        if i != 1:
            sleep.niche(t+.04, 1.38, .92, .62, 1.45)
    A = [K.shelf(store, -1.35, .9, 1.5), K.shelf(store, 4.2-math.pi*2, 1.05, 1.5), K.shelf(elder, 2.6, 1.0, 1.5), K.shelf(kits, -.6, .8, .9), K.shelf(kits, 3.0, .7, 1.5)]
    N = M_.niches(hearth, [(.66, 1.95), (.86, 1.95), (1.06, 1.95), (1.36, 1.95), (1.56, 1.95), (2.60, 1.95), (2.82, 1.95), (3.62, 1.95), (3.82, 1.95), (4.16, 1.95), (5.02, 1.95), (5.22, 1.95), (5.62, 1.95), (5.82, 1.95)], .52, .40)
    NE = M_.niches(elder, [(1.2, 1.5), (1.55, 1.5), (4.55, 1.5)], .46, .36)
    NS = M_.niches(sleep, [(2.25, 1.55), (2.6, 1.55), (4.45, 1.55), (4.8, 1.55)], .46, .36)
    M, L_ = {}, {}
    for k, c in (("Hearth", hearth), ("Sleep", sleep), ("Store", store), ("Elder", elder), ("Kits", kits)):
        M[k], L_[k] = Mesh(), Mesh()
        m = M[k]
        c.build(m)
        M_.lips(m, c, .055 if k != "Store" else .045)
    m, soft = M["Hearth"], L_["Hearth"]
    M_.ribs(m, hearth, 7, .46, .13, .72, (.66,), seed=1)
    M_.crown_day(m, hearth, .62)
    K.roots(m, hearth, 14, 3, (.35, 1.1), .62)
    fire = K.hearth(m, (0, 0, 0), .72, None, 2)
    M_.withy_hood(m, (0, 0, 0), .80, 1.98, 3.5, 2)
    B1, B2, B3 = M_.bench(m, hearth, .56, 1.76, seed=1), M_.bench(m, hearth, 2.50, 2.92, seed=2), M_.bench(m, hearth, 3.58, 4.22, seed=3)
    for a0, a1 in ((.44, 1.86), (2.46, 2.96), (3.54, 4.26), (4.86, 6.1)):
        M_.runners(m, hearth, a0, a1, 1.44, .40, a0*.2)
    M_.pegs(m, hearth, .96, 1.34, 1.9, "hbh-nb", 1)
    M_.pegs(m, hearth, 3.88, 1.34, 1.7, "chbnh", 2)
    M_.pegs(m, hearth, 5.42, 1.34, 1.9, "bnhc-h", 5)
    for i, (t, w) in enumerate(((.72, .46), (.98, .40), (1.52, .44), (2.62, .42), (2.80, .38), (3.70, .44), (4.06, .42))):
        p = hearth.at+hearth.dir(t)*(hearth.rz(.5)-.24)+[0, 0, .40]
        M_.cushion(soft, p, t+math.pi, w, .36, .15, ("orange", "plain", "brown")[i % 3], i, 1.05 if i % 2 else .9)
    for t in (1.18, 3.86):
        p = hearth.at+hearth.dir(t)*(hearth.rz(.4)-.36)
        M_.plain_mat(soft, p+[0, 0, .415], hearth.side(t)*.62, -hearth.dir(t)*.25, np.random.default_rng(int(t*9)), (1.35, .78, .5), "mat")
    M_.mats(soft, [(1.55, 1.35, 2.2, 2.1, 1.15), (-1.75, 1.35, .8, 2.0, 1.2), (-1.9, -1.0, 2.2, 1.9, 1.1), (1.7, -1.55, .9, 2.2, 1.2), (0., 2.35, .1, 1.9, 1.0), (2.6, .1, 1.5, 1.5, .9)], 3)
    M_.stool(m, (-1.35, .75, .05), 2.6, seed=1)
    M_.stool(m, (.15, 1.55, .05), 1.4, seed=2)
    M_.stool(m, (1.45, .55, .05), .3, .40, .28, .30, 3)
    M_.garland(m, hearth.at+hearth.dir(1.86)*3.1+[0, 0, 2.62], hearth.at+hearth.dir(.44)*3.1+[0, 0, 2.62], .34, 9, .20, 1)
    M_.wall_herbs(m, hearth, 2.40, 3.02, 2.62, 6, 2, .34)
    M_.wall_herbs(m, hearth, 4.86, 5.9, 2.62, 8, 3, .34)
    K.charms(m, hearth.at+hearth.dir(3.5)*3.15+[0, 0, 2.62], hearth.at+hearth.dir(4.4)*3.15+[0, 0, 2.62], .26, 9, 4, .19)
    K.mask(m, hearth.at+hearth.dir(1.21)*(hearth.rz(2.3)-.09)+[0, 0, 2.42], 1.21+math.pi, 0)
    K.mask(m, hearth.at+hearth.dir(4.40)*(hearth.rz(2.0)-.09)+[0, 0, 2.18], 4.40+math.pi, 1, .23)
    M_.litter(soft, hearth.at, 3.7, 26, 2, (.07, .14))
    m, soft = M["Sleep"], L_["Sleep"]
    M_.ribs(m, sleep, 6, 1.0, .11, .42, (.70,), seed=2)
    K.roots(m, sleep, 7, 4)
    M_.runners(m, sleep, -1.25, .95, 2.06, .34)
    M_.runners(m, sleep, 1.95, 2.75, 1.02, .38, .4)
    M_.runners(m, sleep, 3.6, 5.0, 1.02, .38, .2)
    M_.signs(m, sleep, [(t-.24, 1.06) for t in (-.42, .12, .66)]+[(.98, 1.1)], .22)
    M_.wall_herbs(m, sleep, 1.95, 2.85, 2.32, 5, 7, .3)
    M_.pegs(m, sleep, 4.2, 1.5, .9, "cb-", 3)
    for i, t in enumerate((-.95, .12, .66)):                # a scrap of curtain before some of the holes
        p = sleep.at+sleep.dir(t)*(sleep.rz(1.1)-.05)
        q = [p+sleep.side(t)*x+[0, 0, z] for x, z in ((.46, 1.12), (.02, 1.12), (.16, .48), (.44, .46))]
        F.limb(m, [p+sleep.side(t)*x+[0, 0, 1.15] for x in (.60, 0, -.60)], .020, W, "beam1", 6, K.PALE)
        M_.curtain(m, p+sleep.side(t)*.52+[0, 0, 1.15], -sleep.side(t), -sleep.dir(t), (.62, .40, .55)[i], (.68, .74, .60)[i], "orange" if i % 2 == 0 else "brown", i)
        M_.cushion(soft, sleep.at+sleep.dir(t)*(sleep.rz(.7)+.75)+sleep.side(t)*.2+[0, 0, .46], t, .36, .28, .12, "hide", i)
    for i, t in enumerate((-.95, .66)):
        K.charms(m, sleep.at+sleep.dir(t-.2)*2.75+[0, 0, 2.12], sleep.at+sleep.dir(t+.2)*2.75+[0, 0, 2.12], .08, 3, i, .13)
    M_.mats(soft, [(sleep.at[0]-.2, sleep.at[1]+.5, .5, 2.1, 1.2), (sleep.at[0]+1.1, sleep.at[1]-.7, 2.1, 1.7, 1.0), (sleep.at[0]-.9, sleep.at[1]-1., 1.0, 1.5, .9)], 5)
    M_.litter(soft, sleep.at, 2.8, 14, 5, (.06, .13))
    m, soft = M["Store"], L_["Store"]
    M_.ribs(m, store, 5, .25, .12, .4, (.66,), seed=3)
    K.neck_jars(m, store, (-.58, -.36, .50, .72, .94), .32, 3)
    K.neck_jars(m, store, (-.47, .61, .83), .92, 9)
    K.roots(m, store, 8, 5)
    M_.wall_herbs(m, store, 1.3, 2.1, 2.05, 5, 9, .3)
    M_.wall_herbs(m, store, 3.0, 4.6, 2.05, 9, 11, .3)
    K.jar(m, store.at+store.dir(1.35)*2.05, .9, .28, 0, 3, True)
    K.jar(m, store.at+store.dir(1.68)*2.1, .75, .25, 1, 4)
    K.jar(m, store.at+store.dir(1.05)*1.95, .7, .26, 1, 5, state="smashed")
    M_.sherds(soft, store.at+store.dir(.9)*1.5, .5, 12, 3)
    M_.mats(soft, [(store.at[0]-.2, store.at[1]-.1, .9, 1.7, 1.0)], 6, store.at[2]+.018)
    m, soft = M["Elder"], L_["Elder"]
    M_.ribs(m, elder, 6, .95, .11, .4, (.66,), seed=4)
    K.painting(m, elder, -1.45, .80, 4.6, 1.35, "frieze")
    K.painting(m, elder, 1.55, .95, 1.5, .5, "tally")
    K.nest(m, elder.at+elder.dir(-2.55)*1.42, -2.55+H, 3.1, 1.6, 1, pillow=False)
    M_.cushion(soft, elder.at+elder.dir(-2.55)*1.55+elder.side(-2.55)*.98+[0, 0, .22], -2.55+math.pi, .5, .34, .16, "orange", 4)
    K.roots(m, elder, 7, 6, (.4, 1.1))
    M_.wall_herbs(m, elder, 1.0, 2.2, 2.18, 7, 4, .3)
    M_.pegs(m, elder, 3.0, 1.62, 1.1, "cbh", 3)
    M_.mats(soft, [(elder.at[0]+.3, elder.at[1]+.5, .4, 1.9, 1.1), (elder.at[0]+.9, elder.at[1]-.6, 1.7, 1.4, .9)], 7)
    m, soft = M["Kits"], L_["Kits"]
    M_.ribs(m, kits, 5, .55, .09, .32, (.68,), seed=5)
    for i, t in enumerate((-1.45, -2.25)):
        K.nest(m, kits.at+kits.dir(t)*1.36, t+H, .95, .72, i)
        M_.cushion(soft, kits.at+kits.dir(t)*1.36+kits.side(t)*.28+[0, 0, .20], t+math.pi, .30, .24, .10, "hide", i)
        M_.signs(m, kits, [(t, 1.12)], .24)
    M_.runners(m, kits, -2.7, -.95, .72, .36)
    M_.runners(m, kits, 1.75, 2.5, .72, .36, .5)
    M_.pegs(m, kits, 2.15, 1.35, 1.0, "c-c", 2)
    M_.garland(m, kits.at+[-1.4, -.9, 1.92], kits.at+[1.4, -.6, 1.92], .22, 6, .20, 2)
    K.kite(m, kits.at+[.1, .5, 1.95], "kit", .7, .25, kits.at+[.1, .5, 2.42], 3)
    M_.mats(soft, [(kits.at[0]+.2, kits.at[1]+.1, .6, 1.6, 1.0)], 8)
    M_.wheel(m, kits.at+kits.dir(-1.85)*(kits.rz(1.5)-.05)+[0, 0, 1.55], -1.85+math.pi, .30, 1)
    for t in (.4, .75):
        K.jar(m, kits.at+kits.dir(t)*1.70, .62, .23, int(t*4) % 2, 6, True)
    for k, c in (("Hearth", hearth), ("Sleep", sleep), ("Store", store), ("Elder", elder), ("Kits", kits)):
        R.here("Room"+k, M[k], c.at, "room")
        R.here("Soft"+k, L_[k], c.at)
    for k, r in (("In", r_in), ("Sleep", r_sl), ("Store", r_st), ("Back", r_bk), ("Elder", r_el), ("Crawl", r_ki)):
        m = Mesh()
        r.build(m)
        for i, t in enumerate(np.linspace(0, 1, max(2, round(r.length/1.7))+1)):
            if k == "Crawl" and i == 0:
                continue
            p, a, w, h = r.at(t)
            K.rib(m, p, a, 2*w, h, i, .11, broken=k == "Store" and i == 2)
        if k == "Store":
            p, a, w, h = r.at(.5)
            K.prop(m, p+K.side(a)*w*.62, p+K.side(a)*w*.5+[0, 0, h*.88], 1)
            K.prop(m, p-K.side(a)*w*.70+K.out(a)*.5, p-K.side(a)*w*.55+K.out(a)*.4+[0, 0, h*.80], 2)
        R.here("Run"+k, m, r.P[r.n//2])
    m = Mesh()
    t = 2.15
    K.false_wall(m, hearth.at+hearth.dir(t)*(hearth.R+.18), t, 1.16, 2.1, 3, open_=.0)
    R.here("FalseWall", m, hearth.at+hearth.dir(t)*hearth.R)
    for k, p, a in (("den/warren", door_a, 1.52), ("den/back", door_b, 0.)):
        q = np.array([p[0], p[1], p[2]])
        R.put("DenDoor", K.door(*F.WIDTHS["two"], 1), q, a)
        R.door(k, "DenDoor", "out to the pool" if k.endswith("n") and "warren" in k else "out by the small dome", q, a, *F.WIDTHS["two"], "out to the pool" if "warren" in k else "out behind the store")
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    # what gives light: the hearth, the digger's lanterns, the day down the smoke hole
    R.fires.append(dict(id="hearth", kind="hearth", at=[0., 0., .16], light=True, fixture="built in", width=.62))
    m = Mesh()
    L = []
    for c, t, r, z in ((kits, .2, .9, 2.1), (sleep, 2.0, 1.2, 2.72), (elder, .9, .9, 2.55), (store, 2.0, .8, 2.62), (hearth, 5.2, 2.4, 2.8)):
        p = c.at+c.dir(t)*r+[0, 0, z]
        L.append(K.lantern(m, p))
    p, a, w, h = r_in.at(.72)
    L.append(K.lantern(m, p+[0, 0, h-.04], .3, .11))
    R.here("Lanterns", m, (0, 0, 2.))
    for i, p in enumerate(L):
        R.lamp(f"lantern-{i+1}", p)
    R.day("crown", (0, 0, 3.75), (.2, .3, 0), 6000, (.74, .86, 1.), 7., 1.0, .3, "the day down the smoke hole")
    R.glow("crown-sky", (0, 0, 4.05), 160, (.74, .86, 1.), 2.5, .3, "the day at the smoke hole's rim")
    R.glow("kits-crack", kits.at+[.3, .2, 2.0], 170, (.72, .86, 1.), 5., .4, "a crack in the crown, no wider than a hand, where the day comes in", True)
    # furniture
    for n, c in (("A", hearth), ("S", sleep), ("T", store), ("E", elder), ("K", kits)):
        R.zone(n, c)
    X = R.things
    p = elder.at+elder.dir(-2.55)*1.42
    R.reserve("bed", "berth", p[0], p[1], -2.55+H, (2.05, .95, 1.), p[2])
    X += [dict(id="bed", piece="sleeping pallet", role="bed", put={"fills": "bed"}, user=WHO, must=True, why="laid in an elder's clay nest, the only one long enough")]
    R.wall("chest", elder, -.45, (.8, .6, .6), "chest")
    X += [box("chest", "small chest", "household", 2, "his notes, his money and the best of what he has dug; he has the key", WHO, fills="chest"), goods("on-chest", "chest", "papers", "a letter, a pen and ink", WHO, "certificate|pen|ink")]
    st = lambda c, *rows, who=WHO: [R.stand(c, t, p, w, who, i) for t, p, w, *i in rows for i in [i[0] if i else None]]
    st(elder, (1.15, "murk jar", "lamp oil"), (1.84, "lidded basket", "clean clothes"), (1.55, "small lidded basket", "letters"), (-.95, "small crate", "books, and the straw they came in"))
    R.wall("table", hearth, -1.00, (.95, .9, .9), "table")
    X += [it("table", "small table", "table", "he eats and draws his plans on it", WHO, fills="table"), it("stool", "stool", "seat", "he sits with his back to the wall", WHO, at="table", side="front", gap=.06),
          goods("on-table", "table", "kitchen", "his supper: a bowl of soup, bread and a beaker, and a candle", WHO, "bowl|bread|beaker|candle", "some")]
    st(hearth, (5.68, "small firewood stack", "for the night"), (5.94, "crate", "finds for Blackrose, packed in straw", "crate"), (6.14, "deep basket", "earth to be sieved"), (1.93, "tied sack", "saltrice"))
    for t, r, a, p, w in ((1.90, 1.18, 1.0, "iron cooking pot", "soup, off the fire"), (2.72, 2.92, 0., "small lidded basket", "string and labels"), (1.16, 2.84, .3, "small lidded basket", "nails and cord"), (4.2, 2.2, .3, "small wide basket", "ash"), (.80, 2.86, .4, "wide basket", "roots"), (1.52, 2.88, 2., "small wide basket", "sherds of one bowl"), (3.72, 2.86, 1., "small lidded basket", "beads"), (3.94, 2.80, 1., "wide jar", "saltrice"), (3.02, 2.70, .2, "firewood", "bog oak, dug out and dried")):
        R.by(hearth, t, r, a, p, w, WHO, "wood" if p == "firewood" else None)
    R.by(hearth, 5.02, 2.85, 5.02+H, "store barrel", "water from the rain butt", WHO)
    R.fill("niche", N, [("a bowl of the fox-folk's, too small for a grown hand", "bowl|beaker"), ("herbs, tied and put by", "herb|garlic"), ("two pots that he has mended", "crock"), ("a candle burnt down, and a stone somebody liked", "candle|gem garnet"), ("a dish and a ladle", "dish|ladle"), ("his books, out of the damp: what they say of the people whose house this was", "book: Gift of the Lilmothiit|book: Improved Emperor's Guide to Black Marsh I"), ("roots", "root|garlic"), ("two more, read to pieces", "book: Lost Tales of the Famed Explorer II|book: A History of Lilmoth")], WHO)
    R.fill("elder-niche", NE, [("a candle and ink", "candle|ink"), ("a doll nobody has claimed", "doll"), ("small bottles", "bottle|bottle")], WHO)
    R.fill("sleep-niche", NS, [("a flute", "flute"), ("shells that somebody chose", "shell|shell"), ("a beaker", "beaker")], "free")
    X += [goods("bench-a", R.top("bench-a", B1[1][0], B1[1][1], (.9, .30, .5)), "tools", "what he digs with, wiped clean", WHO, "iron dagger|broom|ladle", "some")]
    X += [it("rug", "woven rug", "dressing", "his bed until he found the elder's room", WHO, middle="zone:S", faces="n")]
    st(store, (1.98, "wide basket", "sherds"), (5.60, "crate", "empty"), (3.12, "stack of small casks", "the digger's own: lamp oil and ale"), (3.62, "small crate", "straw"), (.22+5.9, "tied sack", "sifted earth"), (5.0, "tied sack", "sifted earth"), (2.98-.7, "small lidded basket", "beads, counted"))
    X += [goods("shelf-c", "shelf-0", "stores", "jars that he has numbered", WHO, "pot|bowl|pot", "some"), goods("shelf-d", "shelf-1", "stores", "roots and garlic", WHO, "garlic|food leek|root", "some")]
    st(sleep, (1.02, "lidded basket", "small clothes, folded"), (3.95, "wide jar", "dry"), (4.35, "deep basket", "nutshells, and a doll's arm"), (2.34, "small wide basket", "acorns that have gone to dust"), (2.72, "small lidded basket", "beads"), (4.88, "small wide basket", "dust"), (1.83, "small lidded basket", "a kit's shoes"), who="free")
    X += [goods("shelf-e", "shelf-2", "papers", "a candle, ink, a letter and the book he falls asleep over", WHO, "candle|ink|certificate|book: The Seasons of Argonia", "some"),
          goods("shelf-f", "shelf-3", "offerings", "an amethyst and a beaker, put by for a child who did not come back for them", "free", "gem amethyst|beaker", "few"), goods("shelf-g", "shelf-4", "offerings", "a garnet and two coins in a bowl, a kit's whole treasure", "free", "gem garnet|coin|bowl", "some")]
    R.wall("kit-chest", kits, .02, (.45, .35, .3), "chest")
    X += [box("kit-chest", "strongbox", "treasure", 0, "what the clan hid with its children: the best thing in the den, for whoever looks behind the fire", "free", fills="kit-chest")]
    st(kits, (2.55, "small wide basket", "feathers"), (3.55, "small lidded basket", "carved foxes"), (4.05-.12, "small wide basket", "nuts"), who="free")
    R.people = [dict(who=WHO, at="table", side="left", does="draws the den by lamplight")]
    R.gives = dict(who=WHO, before="a way behind the hearth", use="dungeon", open="by day", lock="none", gives=[dict(kind="treasure", what="the kits' hidden box", new=False, at=["kit-chest"]), dict(kind="treasure", what="the digger's chest", new=False, at=["chest"])], why="a player who asks why a wall has roots on one side alone finds the kits' room")
    R.view("at the hearth", (1.75, -2.95, 1.62), (-.9, 1.6, 1.55), 14.5)
    R.view("from the door", (-.95, -7.4, 1.95), (-.1, 0, 1.0), 24)
    R.view("sleeping-holes", sleep.at+[-1.9, -1.2, 1.6], sleep.at+[2.4, .7, 1.05], 20)
    R.view("the stores", store.at+[1.6, -1.2, 1.6], store.at+[-.4, 1.8, .95], 20)
    R.view("the elder's room", elder.at+[1.7, .7, 1.6], elder.at+[-1.5, -.9, .95], 19)
    R.view("behind the fire", kits.at+[.75, 1.35, 1.55], kits.at+[-.6, -1.4, .85], 18)
    return R
