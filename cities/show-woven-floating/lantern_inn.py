"""An inn inside one great lit lantern of hide, on a raft, with its landing, its ferry and a boat with a hooped cabin. The pilots' water south of Archon."""
import math

import numpy as np

import afloat as A
import fields as D
import fittings as F
import lived as L_
import things as TH
import paint as PT
import woven as W
from items import ITEMS, TITLES
from place import Room, Scene, Yard, islets, r3, spin, table
from stock import BASE, INN as P, THREE, mesh
from lite import cover, craft, drape, wares, works

TAU, RAFT = math.tau, A.RAFT
Z = np.array([0, 0, 1.])
L = dict(r=4.7, h=5.6, kind="lantern")
SEED = 0


def shore(x, y):
    """The fork's mud bank on the south, the channel deep to the north."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = y+15.6+2.2*np.sin(x*.09)+1.1*np.sin(x*.23+1)
    return np.clip(-.30*d, -4.8, .72)+.02*np.sin(x*.7)*np.sin(y*.6)


def g_(sc, x, y): return float(sc.ground(x, y))


def build():
    sc = Scene("lantern-inn", (400, 0), shore=shore)
    sc.put("LeafAmber", W.leaf(P, seed=4), (0, 0, -99), 0., "a door of split boards under straps of old brass", sig="DOOR")
    sc.put("LeafStore", A.cap(P, seed=5), (0, 0, -99), 0., "a hatch of woven cane", sig="DOOR")
    sc.refs.clear()
    # ---- the lantern on its raft
    look = -TAU/4
    sc.put("RaftGreat", A.raft(P, 14.4, 14.4, round=True, floor="boards", seed=3, depth=2), (0, 0, 0), 0., "the great round raft", big=True)
    sc.put("Lantern", lantern(P), (0, 0, RAFT), look, "one lantern of oiled hide as large as a barn, lit from within", big=True)
    at = W.door_at(L["r"], L["h"], "lantern", 0., skin="lit")[0]
    dark = mesh.Mesh()                                      # the dark behind the leaf, so that no light shows round it
    V_ = [np.array([0, a*1.22, b*1.05+.01]) for a, b in W.arch(W.DOOR_W+.10, W.DOOR_H, 13)]
    V_ = V_ if np.cross(V_[1]-V_[0], V_[6]-V_[1])[0] > 0 else V_[::-1]
    dark.poly(P.wood.mat, V_, [(q[1]/2, .3) for q in V_], .03)
    sc.put("DoorDark", dark, spin(look) @ (at-np.array([.11, 0, 0]))+[0, 0, RAFT], look, "the dark in the inn's doorway")
    sc.door("lantern", type("q", (), dict(id="LanternRoom")), spin(look) @ at+[0, 0, RAFT], look, "LeafAmber", "Lantern", "the inn's door")
    # ---- the landing, from the bank to the raft
    sc.put("Landing", TH.tides(works.jetty([(0, -21.5), (0, -7.0)], 2.2, P.wood, P.fibre, z=.60, water=0., foot=-3.4, start=True, end=False, seed=3), P, seed=3), (0, 0, 0), 0., "a plank landing", big=True)
    sc.put("LandingWide", TH.tides(works.jetty([(1.1, -14.2), (7.4, -14.2)], 3.0, P.wood, P.fibre, z=.60, water=0., foot=-3.4, seed=5), P, seed=5), (0, 0, 0), 0., "the ferry's side of the landing", big=True)
    # ---- the ferry, a plank boat, a raft with a cabin
    f = np.array([10.6, -13.8, 0])
    sc.put("FerryRaft", A.raft(P, 6.0, 3.8, seed=7), f, .06, "the ferry: trunks bound side by side", big=True)
    sc.put("FerrySweep", sweep(P), f+[0, 0, RAFT], .06, "the ferryman's sweep on its post")
    c = np.array([-9.4, -11.2, 0])
    ca = 1.18
    sc.put("CabinRaft", A.raft(P, 7.6, 3.4, seed=9), c, ca, "a pilot's raft", big=True)
    sc.put("Cabin", W.run(P, [(-1.7, 0), (1.9, 0)], 2.7, 2.25, skin="hide", sec="round", ends=("open", "open"), age=.35, seed=5, bays=3, ribs="pole"), c+[0, 0, RAFT], ca, "a cabin of hide on bent cane, open at both ends", big=True)
    sc.put("CabinBed", F.berth(P, 1.9, .80, .26, 4)[0], c+spin(ca) @ np.array([.15, .72, RAFT]), ca, "the pilot's bed")
    sc.put("CabinMast", cabin_mast(P), c+spin(ca) @ np.array([2.9, 0, RAFT]), ca, "a mast with a sail of matting, furled")
    sc.put("BoatPlank", works.boat(4.6, 1.3, .55, P.wood, "lapped", P.fibre, seed=4), (3.4, -10.0, -.06), .5, "a plank boat with its oars")
    sc.put("BoatNew", A.boat(THREE, 5.4, 1.2, 2), (-3.4, -13.2, 0), 1.45, "a reed boat, come down with rice")
    # ---- on the raft and the landing
    sc.put("ScreenHeron", figure_screen(P), (4.7, -4.6, RAFT), .8, "a spare panel of the lantern in its frame")
    sc.put("BenchRaft", F.bench(P, 1.8, .46, .40, 3)[0], (-4.3, -4.0, RAFT), -.82, "a bench of bundled cane")
    sc.put("CreelA", F.creel(P, 1.0, .32, 1), (5.9, -2.9, RAFT), 0., "an eel trap")
    sc.put("CreelB", F.creel(P, 1.0, .32, 2, lie=True), (6.2, -13.1, .60), .4, "an eel trap on its side")
    sc.put("NetDry", F.net(P, 2.6, 1.7, 5), (4.6, -15.35, .60), .0, "a net hung to dry")
    g_m = mesh.Mesh()
    for x_ in (-1.12, 1.12):
        TH.moss_on(g_m, P, [(x_, -21.0, .57), (x_, -7.2, .57)], 78, 9+int(x_*3))
    for y_ in (-15.7, -12.7):
        TH.moss_on(g_m, P, [(1.3, y_, .57), (7.3, y_, .57)], 24, 30+int(y_))
    TH.moss_on(g_m, P, [np.array([7.43*math.cos(q), 7.43*math.sin(q), .36]) for q in np.linspace(0, TAU, 64)], 176, 5, (.22, .58))
    for k_ in ("Landing", "LandingWide"):
        TH.weed_piles(g_m, P, sc.models[k_], 70)
    sc.put("Moss", g_m, (0, 0, 0), 0., "weed that hangs along the landing and the raft", big=True)
    sc.put("InnSign", inn_sign(P), spin(look) @ np.array([L["r"]+1.62, -2.05, 0])+[0, 0, RAFT], look, "the sign of an inn: a bush of straw and a great cup")
    for i, (x, y, a) in enumerate(((-2.3, -6.1, .2), (3.6, -5.1, 1.3))):          # where guests drink of an evening
        sc.put("TableRaft", F.low_table(P, w=.86, h=.44, seed=3, round=True)[0] if i == 0 else None, (x, y, RAFT), a, "a table on the raft for the inn's guests")
        for j in range(3):
            b_ = a+j*TAU/3+.5
            sc.put("DrumSeat", L_.drum(P, .20, .34, 3) if i+j == 0 else None, (x+.80*math.cos(b_), y+.80*math.sin(b_), RAFT), b_, "a drum of bound reed to sit on")
    sc.put("PaddlesInn", F.paddles(P, 3, 2), spin(look) @ np.array([L["r"]+.30, 1.55, 0])+[0, 0, RAFT], look+TAU/4, "paddles by the door")
    sc.put("Logs", logs(P), (-6.6, -20.2, g_(sc, -6.6, -20.2)-.05), .25, "logs roped on the bank")
    k, S = F.counter(P, 2.2, .62, .90, 6)
    q = np.array([5.6, -20.4, g_(sc, 5.6, -20.4)-.02])
    sc.put("TradeStall", k, q, TAU/2+.15, "the trader's counter on the bank")
    sc.put("StallShade", F.shade(P, 2.9, 2.2, 2.5, 3), q, TAU/2+.15, "a mat on four poles over the counter")
    sc.put("FishRack", F.rack(P, 2.6, 1.8, 3, seed=8), (10.4, -21.0, g_(sc, 10.4, -21.0)), .3, "a rack of split river fish")
    for i, (x, y, tx, ty) in enumerate(((-7.9, 5.6, 2.2, -1.4), (7.9, 5.2, -2.2, -1.2), (13.9, -10.9, -1.2, -1.2), (-12.8, -8.2, 1.2, -.7), (5.4, -8.2, -1.2, -1.2), (-4.9, -16.2, 1.0, 1.0))):
        sc.put(f"Moor{i}", A.moor(P, 5.0, 1.3, 30+i, to=(tx, ty, .42)), (x, y, 0), 0., "a mooring stake and its line")
    left = mesh.Mesh()                                      # weed and moss on the planks, thick at the edges and about the posts
    g_w = np.random.default_rng(6)
    spots = [(float(g_w.choice((-1, 1))*g_w.uniform(.55, 1.02)), float(g_w.uniform(-20.8, -7.6))) for _ in range(26)]
    def where(g):
        x_, y_ = spots[int(g.integers(len(spots)))]
        q = (x_+float(g.normal(0, .13)), y_+float(g.normal(0, .22)))
        return q if abs(q[0]) < 1.06 else None
    L_.litter(left, P, 1100, where, 7, np.array((.26, .50, .15)), z=lambda x, y: .604)
    L_.litter(left, P, 160, where, 9, .6, z=lambda x, y: .606)
    sc.put("PierWeed", left, (0, 0, 0), 0., "weed that high water left on the landing", big=True)
    lamps = [F.float_lamp(P, 1), F.lamp(P, "post", seed=2)]
    for i, (x, y) in enumerate(((-2.4, -17.6), (13.4, -16.6), (-13.8, -4.0), (12.2, 3.4))):
        sc.lamp("LampAfloat", lamps[0] if i == 0 else (None, lamps[0][1]), (x, y, 0), i*.9, f"lamp-afloat{i}", light=i not in (0, 3), what="a lamp on a raft a hand wide")
    for i, (x, y, z, a) in enumerate(((1.35, -9.0, .60, 0.), (-1.35, -19.0, .60, 3.1))):
        sc.lamp("LampPost", lamps[1] if i == 0 else (None, lamps[1][1]), (x, y, z), a, f"lamp-post{i}", what="a gourd lamp on a post")
    # what the lantern itself gives the water at night: one low light each side of it
    for i, a in enumerate((.45, 2.7)):
        sc.fires.append(dict(id=f"glow{i}", kind="lantern", at=r3(np.array([5.6*math.cos(a), 5.6*math.sin(a), RAFT+2.4])), light=True, fixture="ARGWfLantern"))
    # the raft's edge and the water about it
    for i, (x, y, a) in enumerate(((-5.6, -2.0, .3), (-6.0, -1.2, 1.2), (3.0, -6.2, 2.0), (6.3, -1.0, .6))):
        sc.put("JarsTied", jars(P) if i == 0 else None, (x, y, RAFT), a, "three jars roped together")
    for i, (p, a) in enumerate((((5.2, -3.4, RAFT), .6), ((-5.6, 2.6, RAFT), 1.2))):
        for j, k_ in enumerate((("Crate", "Baskets"), ("Sacks", "Jars"))[i]):
            sc.dress(k_, np.array(p)+spin(a) @ np.array([1.0*j-.5, .3, 0]), a)
    sc.dress("Crate", (2.2, -6.4, RAFT), 2.7), sc.dress("Baskets", (-1.9, -6.5, RAFT), 3.4), sc.dress("Sacks", (-.62, -12.2, .60), TAU/4), sc.dress("Crate", (.55, -16.9, .60), -TAU/4)
    sc.put("HideRack", L_.scraped(P, .95, 1.35, 3, (.80, .50, .26)), (-3.45, -4.95, RAFT), -.5, "a new hide for the lantern, stretched to dry")
    for i, (x, y) in enumerate(((3.9, -6.0), (-6.3, -2.6), (-1.55, -6.9))):
        sc.put("RopeCoil", coil(P) if i == 0 else None, (x, y, RAFT), i*1.1, "mooring line, coiled down")
    sc.stand([(415.8-400, 20.4, 1.2, 24), (423.-400, 14.6, 1.4, 26), (420.-400, 21.5, 1.3, 20), (-7.4, -9.0, 1.1, 18), (-13.4, -14.4, 1.4, 22), (17.4, -12.0, 1.5, 24)], 5, clear=((17, 16, 1.6), (0, -14, 1.3), (12.6, -14.6, 1.6)))
    sc.drift([(12.4, 12.4, .3), (9.0, 9.2, 1.7), (-6.2, -8.0, .9), (3.4, -8.4, 2.4), (15.2, 9.6, .4), (-4.6, -15.0, 2.), (14.6, -9.4, 1.)], P, 3)
    sc.frame(((17, 16), (-1, -3)), n=18)
    sc.far(islets(14, 42, 62, 7, keep=((-TAU/4, .5),)), 7, trees=3.8)
    g = np.random.default_rng(21)
    n = t = 0
    while n < 95 and t < 9000:
        t += 1
        x, y = g.uniform(-42, 42), g.uniform(-40, -8)
        z = float(shore(x, y))
        if -1.1 < z < .25 and not (-11 < x < 13.5 and y > -26):
            sc.plants.append(dict(id=f"reed{n}", kind="reed", at=[x, y, z], tall=round(float(g.uniform(2.2, 3.1)), 2), turn=0.))
            n += 1
    for i, (x, y, kind, tall) in enumerate(((-13, -24, "leafy", 1.6), (14, -25, "leafy", 1.8), (-9.4, -26.4, "tree", 8.5), (16.5, -29, "tree", 9.5), (-19, -29, "tree", 7.5), (8.8, -26.5, "shrub", 1.7), (2.6, -28, "fern", .9), (-3.6, -27, "fern", 1.0))):
        sc.plants.append(dict(id=f"bank{i}", kind=kind, at=[x, y, g_(sc, x, y)], tall=tall, turn=float(i)))
    sc.rooms = [lantern_room(), hull_store()]
    y = Yard("TradeBank", "The trader's bank", (6.6, -20.4, float(q[2])+.0), (3.6, 2.0), "market", "store", "a trader sells picks, rope and lamp oil, and buys what should not be seen", "the bank's trader", (1.6, -21.0))
    y.top("counter", q, TAU/2+.15, [2.1, .52, .7], .90)
    y.goods("wares", dict(on="counter"), "for sale", ITEMS["trade"], "bottles of oil and of something else, a knife, a candle", "full")
    for i, (n_, x, yy, why) in enumerate((("stack of small casks", 8.3, -21.3, "lamp oil"), ("tied sack", 8.6, -21.9, "salt"), ("rope coil", 3.2, -21.9, "mooring line, by the length"), ("crate", 7.3, -22.2, "not yet looked into"), ("murk jar", 7.45, -21.45, "water"))):
        y.store(f"store{i+1}", n_, (x, yy), i*.7, why)
    y.left = [dict(id="open", at="zone:A", why="the way along the bank stays open")]
    y.people = [dict(who="the bank's trader", at="counter", side="back", does="sells")]
    y.gives = [dict(kind="service", what="sells lockpicks, rope and lamp oil, and buys stolen things", new=True)]
    sc.yards = [y]
    return sc


def lantern(P):
    """The outside: ten panels of oiled hide between bent canes, five of them painted; a cap and a ring of old ship's brass."""
    m = W.round_(P, **L, skin="lit", doors=(0.,), age=.2, seed=SEED, bays=20, porch=.9, top=False)
    T = W.Turn(L["r"], L["h"], "lantern")
    B, h, r = P.metal, L["h"], T.radius(L["h"])
    for z, k in ((.16, .06), (h*.5, .02), (h-.12, .05)):
        cover.bundle(m, [T.at(a, T.height(z), k+.04) for a in np.linspace(0, TAU, 41)], .06, P.fibre, tie=.7, sides=6, col=P.age(.3), rope=.012)
    row = "strap" if "strap" in B.rows else next(iter(B.rows))
    craft.turned(m, (0, 0, h-.10), Z, [(0, r+.12), (.02, r+.29), (.05, r+.35), (.08, r+.35), (.095, r+.31), (.15, r+.31), (.165, r+.37), (.20, r+.38), (.225, r+.34), (.26, r+.10), (.62, r*.72), (1.02, r*.36), (1.20, r*.30), (1.24, r*.36), (1.30, r*.36), (1.36, r*.26), (1.78, r*.10), (2.2, .10), (2.5, .16), (2.62, .04)], B, "open" if "open" in B.rows else next(iter(B.rows)), sides=72, col=1.)
    q_ = [(r+.36, .10), (r+.12, .27), (r*.72+.02, .63), (r*.36+.02, 1.03), (r*.31, 1.20)]          # the plates of the cap are lapped and nailed along ribs, and it has been out in a hundred winters
    for i in range(16):
        a = i*TAU/16
        o, s_ = W.spin(a), W.spin(a+TAU/4)
        G_ = np.array([[o*(x+.006)+s_*e*max(.035, .06*x/r)+Z*(h-.10+z+u) for e, u in ((-1, .0), (-.6, .022), (.6, .022), (1, .0))] for x, z in q_])
        m.grid(B.mat, G_, np.array([[(k*.5, B.v(row, v)) for v in (.05, .3, .7, .95)] for k in range(5)]), np.array([.62, .85, 1.05, .9, .7])[:, None, None]*np.ones((5, 4, 1))*np.array([.80, 1.0, .82]), True, flip=bool(np.cross(G_[1, 1]-G_[1, 0], G_[2, 0]-G_[1, 0])[2] < 0))
        for x in (r+.02, r*.86, r*.60, r*.42):
            z = float(np.interp(-x, [-(r+.10), -r*.72, -r*.36], [.26, .62, 1.02]))+.018
            craft.pin(m, o*x+Z*(h-.10+z), o*(x+.02)+Z*(h-.10+z+.045), .024, B, row, heads=(False, True))
    ring = [np.array([.0, .62*math.cos(a), h+3.12+.62*math.sin(a)]) for a in np.linspace(0, TAU, 41)]
    from lite.craft import Stock
    b = Stock(B.mat, B.rows, B.metres, "fibre")
    craft.rope(m, ring, .075, b, row, sides=8, tail=False)
    for i in range(20):                                     # studs where cap meets cane
        a = i*TAU/20
        craft.pin(m, W.spin(a)*(r+.17)+Z*(h+.08), W.spin(a)*(r+.41)+Z*(h+.08), .045, B, row, heads=(False, True))
    m.hull(np.array([[*(W.spin(a)*(r+.3))[:2], h] for a in np.linspace(0, TAU, 12, endpoint=False)]+[[0, 0, h+2.2]]))
    return m


def inn_sign(P):
    """A post with an arm: on it a bush of rice straw, which says drink, and a cup as large as a bucket. Along +x."""
    m = mesh.Mesh()
    works.pole(m, (0, 0, -.2), (0, 0, 3.5), .075, P.wood, seed=3, sides=8)
    works.pole(m, (-.30, 0, 3.22), (1.75, 0, 3.36), .052, P.wood, seed=5, sides=7)
    works.pole(m, (.03, 0, 2.55), (.72, 0, 3.27), .036, P.wood, seed=6, sides=6)
    craft.lashing(m, np.array([0, 0, 3.24]), Z, .20, .22, 5, .017, P.fibre)
    a = np.array([1.38, 0, 3.30])
    craft.rope(m, [a, a-Z*.26], .016, P.fibre, sides=5)
    cover.bundle(m, [a-Z*.22, a-Z*.32, a-Z*.62, a-Z*.98], [.05, .10, .26, .34], P.fibre, tie=9, sides=11, col=P.age(0)*1.1, rope=0, brush=(False, True), seed=4)
    craft.bind(m, a-Z*.34, Z, .115, 5, P.fibre, .018)
    c = np.array([.62, 0, 2.28])
    for s in (-1, 1):
        craft.rope(m, [c+[s*.20, 0, .40], c+[s*.06, 0, .72], [.62, 0, 3.28]], .013, P.fibre, sides=4)
    prof = [(.15, 0), (.21, .05), (.235, .22), (.225, .40), (.25, .44), (.225, .44), (.205, .38), (.20, .10), (0., .08)]
    m.lathe(P.earth, c, prof, n=16, col=(1.0, .62, .44))
    craft.bent(m, [c+[.22, 0, .36], c+[.40, 0, .33], c+[.41, 0, .16], c+[.23, 0, .10]], .05, .05, P.wood, "beam0", up=(0, 1, 0), arris=.012)
    for z in (.10, .33):
        cover.bundle(m, [c+W.spin(q)*.236+Z*z for q in np.linspace(0, TAU, 17)], .012, P.fibre, tie=.4, sides=5, rope=0, col=(.30, .52, .50))
    m.solid((0, 0, 1.75), (.18, .18, 3.5))
    return m


def jars(P):
    m = mesh.Mesh()
    for i, (x, y, h, r) in enumerate(((0, .19, .66, .20), (-.19, -.12, .50, .17), (.20, -.10, .42, .15))):
        m.add(wares.jar(P.goods, f"ware{i % 2}", h, r, lid=P.wood, seed=i), (x, y, 0), i*2.)
    for z in (.20, .27):
        craft.rope(m, [W.spin(a)*np.array([.40, .42, 0])*(1-.10*math.sin(3*a+.6))+Z*z for a in np.linspace(0, TAU, 19)], .013, P.fibre, sides=4, tail=False)
    m.solid((0, 0, .28), (.7, .7, .56))
    return m


def coil(P):
    m = mesh.Mesh()
    for k in range(4):
        craft.rope(m, [W.spin(a)*(.27-.012*k+.012*math.sin(5*a+k))+Z*(.022+.036*k+.006*math.sin(2*a+k)) for a in np.linspace(0, TAU, 19)], .021, P.fibre, sides=5, col=.9-.05*k, tail=False)
    return m


def figure_screen(P):
    m = mesh.Mesh()
    w, h = 1.16, 2.5
    for x in (-w/2, w/2):
        works.pole(m, (x, 0, 0), (x, 0, h+.1), .045, P.wood, seed=int(x*7))
        works.pole(m, (x, -.5, .03), (x, .5, .03), .045, P.wood, seed=int(x*7)+1)
    for z in (.14, h):
        works.pole(m, (-w/2-.12, 0, z), (w/2+.12, 0, z), .04, P.wood, seed=int(z*4))
        for x in (-w/2,w/2):
            craft.lashing(m,np.array([x,0,z]),Z,.16,.18,5,.012,P.fibre)
    for y in (-1, 1):
        PT.lit_wall(m, lambda u, t: np.array([(u-.5)*(w-.1)*-y, .012*y+.074*math.sin(3.14*t)*math.sin(5*u), .18+(h-.24)*t]), lambda u, t: np.array([0, y, 0.]), P, 1, 0, order=(1,), part=(.08, .92))
    m.solid((0, 0, h/2), (w, .2, h))
    return m


def sweep(P):
    m = mesh.Mesh()
    works.pole(m, (-2.5, 0, 0), (-2.5, 0, .95), .08, P.wood, seed=2)
    works.pole(m, (-5.6, .3, -.75), (-1.0, -.1, 1.35), .055, P.wood, seed=4)
    craft.member(m, (-6.6, .39, -1.2), (-5.3, .28, -.62), .30, .035, P.wood, "board1", col=.9)
    craft.bind(m, (-2.5, .03, .72), (1, 0, .45), .10, 4, P.fibre, .018)
    for y in (-1.5, 1.5):                                   # rails a passenger holds
        works.pole(m, (-2.0, y, .85), (2.4, y, .85), .04, P.wood, seed=int(y*5))
        for x in (-1.9, .2, 2.3):
            works.pole(m, (x, y, 0), (x, y, .95), .045, P.wood, seed=int(x*5))
        m.solid((.2, y, .5), (4.4, .1, .95))
    return m


def cabin_mast(P):
    m = mesh.Mesh()
    works.pole(m, (0, 0, -.2), (0, 0, 4.6), .075, P.wood, seed=3)
    craft.lashing(m,np.array([.05,0,3.70]),Z,.21,.21,6,.016,P.fibre)
    works.pole(m, (.10, -1.2, 3.5), (.10, 1.2, 3.9), .045, P.wood, seed=5)
    cover.bundle(m, [(.14, -1.1, 3.42), (.16, 0, 3.50), (.14, 1.1, 3.80)], .15, P.fibre, tie=.42, sides=8, row="mat", col=P.age(.3), rope=.014)
    for y in (-1.6, 1.6):
        craft.rope(m, [(0, 0, 4.4), (-.3, y, 0)], .014, P.fibre, sides=4)
    m.solid((0, 0, 2), (.18, .18, 4))
    return m


def logs(P):
    m = mesh.Mesh()
    for i, (y, z) in enumerate(((-.62, .2), (-.2, .2), (.22, .2), (.64, .2), (-.41, .56), (.01, .56), (.43, .56), (-.2, .92), (.22, .92))):
        works.pole(m, (-2.0-.1*(i % 3), y, z), (2.0+.12*(i % 2), y+.02, z), .20, P.wood, seed=i, sides=8, taper=.94, col=.8)
    for x in (-1.2, 1.2):
        craft.rope(m, [(x,-.92,.11),(x,-.82,.28),(x,-.61,.65),(x,-.39,1.02),(x,-.31,1.105),(x,-.19,1.126),(x,.21,1.126),(x,.32,1.10),(x,.40,1.03),(x,.635,.65),(x,.84,.28),(x,.94,.11)], .025, P.fibre)
        for y in (-.92,.94):
            craft.bind(m,np.array([x,y,.13]),Z,.075,4,P.fibre,.018)
        works.pole(m, (x, -.95, -.3), (x, -.92, .85), .07, P.wood, seed=3)
        works.pole(m, (x, .97, -.3), (x, .94, .85), .07, P.wood, seed=4)
    m.solid((0, 0, .5), (4.1, 1.8, 1.1))
    return m


# ---------------------------------------------------------------------------------------------- the inn
def lantern_room():
    m, ends = W.round_inside(P, **L, skin="lit", doors=(-TAU/4,), age=.2, seed=SEED, bays=20, ribs="pole", hoops=2, floor="mat", wall=.10)
    r0 = L["r"]-.10
    T = W.Turn(r0, L["h"]-.10, "lantern")
    H = L["h"]-.10
    # the cap from below: canes to a brass ring
    A_ = np.linspace(0, TAU, 21)
    k = T.radius(H*.999)
    for i in range(10):
        cover.skin(m, lambda u, t: W.spin((i+u)*TAU/10)*(k*(1-t)+.55*t)+Z*(H+.75*t-.05), P.fibre, "reed", (0, 0, -1), wide=.7, high=1., along="t", col=P.age(.4)*(.8-.12*(i % 2)), seed=i)
    for i in range(20):
        works.pole(m, W.spin(A_[i])*k+Z*(H-.10), W.spin(A_[i])*.5+Z*(H+.62), .045, P.wood, sides=5, seed=i, caps=(False, False))
    craft.turned(m, (0, 0, H+.50), Z, [(0, .50), (.02, .62), (.16, .62), (.18, .50), (.02, .46)], P.metal, "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows)), sides=16)
    m.poly(P.pane, [W.spin(a)*.6+Z*(H+.62) for a in np.linspace(TAU, 0, 14, endpoint=False)], [(.2+.05*math.cos(a), .495+.008*math.sin(a)) for a in np.linspace(TAU, 0, 14, endpoint=False)], (.5, .6, .7))
    r = Room("LanternRoom", "The inn in the lantern", m, (3.1, 3.1), 5.0, "the pilot's widow", "inn", "travellers sleep in bunks round a lamp that pilots steer by", "lantern-inn")
    r.door("lantern", *ends[0], "LeafAmber", "out to the raft")
    # the lamp on its clay hearth
    r.add(F.hearth(P, .80, 5, pot=False), (0, 0, 0), .2)
    r.add(great_lamp(P), (0, 0, .12))
    r.fires.append(dict(id="great-lamp", kind="hearth", at=[0, 0, .62], width=.86, light=True, light_at=[0, 0, 1.55], own_logs=True, fixture="built in"))
    # the gallery under the cap, and its stair
    zg = 2.75
    st, a1 = F.round_stair(P, 3.9, .90, zg, -.95, 1.75, 2, radius=lambda z: T.radius(z)-.12)
    m.add(st)
    m.add(F.ring_shelf(P, T.radius(zg)-.05, zg, 1.20, a1+.02, a1+TAU-1.75-.30, 5, posts=True, rail=.95, bays=9))
    for i, q in enumerate((1.45, 2.12, 2.80, 3.48)):
        r.add(F.berth(P, 1.95, .82, .40, i), spin(q) @ np.array([3.89, 0, 0]), q-TAU/4, id=f"bunk{i+1}")
        r.add(F.berth(P, 1.8, .74, .26, i+7), spin(q+.1) @ np.array([3.94, 0, 0])+[0, 0, zg], q+.1-TAU/4, id=f"loft-bunk{i+1}")
    for i, k in enumerate(("teal", "red", "bark", "teal")):
        r.bed(f"bunk{i+1}", P, k, 1.95, .82, .40, i, long=.55)
        r.bed(f"loft-bunk{i+1}", P, ("bark", "teal", "red", "bark")[i], 1.8, .74, .26, i+4, long=.6)
    hang = lambda q, z, d=1.28: W.spin(q)*(T.radius(zg)-d)+Z*z
    for i, (q0, q1, k) in enumerate(((1.55, 2.05, "cloth"), (2.55, 3.0, "cloth"), (3.65, 4.05, "herb"), (4.15, 4.6, "both"))):
        L_.line(m, P, hang(q0, zg+.90) if k == "cloth" else hang(q0, zg-.18), hang(q1, zg+.90) if k == "cloth" else hang(q1, zg-.18), k, 3+i)
    for i, (q, what) in enumerate(((1.12, ("gourd", "gourd", "coil", "gourd")), (1.78, ("bag", "gourd", "gourd")), (2.46, ("gourd", "coil", "bag", "gourd")), (3.14, ("net", "gourd", "gourd")))):          # rails of gourds, flasks and guests' gear under the gallery's edge
        m.add(L_.pegs(P, 1.45, what, 11+i), hang(q, zg-.42, 1.25), q-TAU/4)
    for i, (q, k) in enumerate(((.75, "red"), (1.30, "teal"), (2.05, "bark"), (2.62, "red"), (3.35, "ochre"))):          # and blankets airing over the rail above
        c_, x_ = W.spin(q)*(T.radius(zg)-1.25)+Z*(zg+.90), W.spin(q+TAU/4)
        wool, band = L_.DYES[k]
        drape.over(m, c_-x_*.42, c_+x_*.42, .62, P.weave, col=wool, seed=i, stripes=[(.44, .48, band), (.51, .54, band)])
    L_.swag(m, P, hang(3.12, zg+.86), hang(3.55, zg+.86), .7, .5, 3)
    m.add(L_.pegs(P, 1.5, ("coil", "net", "coil", "coil"), 4), hang(4.36, zg-.55, 1.17), 4.36-TAU/4)
    for i, (q, d) in enumerate(((.12, 2.55), (.30, 3.05), (.62, 3.15), (2.30, 1.62), (2.80, 1.55))):
        m.add(L_.drum(P, .20, .36, i), W.spin(q)*d, q)
    m.add(L_.rolls(P, 3, 1.1, .09, 3, "mat"), W.spin(-.52)*3.75, -.52-TAU/4)
    r.stores(P, .02, 4.02, 3, 5)
    r.dress("Coils", *L_.wall(T, -.42, 1.45, .14)), r.dress("Coils", *L_.wall(T, -.66, 1.05, .14))
    r.stores(P, 1.12, 4.05, 8, 4)
    for i, (q, d, t, w_, d_) in enumerate(((.95, 2.6, .4, 1.5, 1.0), (2.2, 2.7, 2.3, 1.4, .9))):
        W.torn_mat(m, P, (d*math.cos(q), d*math.sin(q)), t, w_, d_, .020+.004*i, 23+i, (.8, .6, .7, .65)[i])
    r.litter(P, 150, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 4.1*math.sqrt(g.uniform(.12, 1))), 6, .4)
    k_, S = F.counter(P, 1.9, .58, .90, 6)
    r.add((k_, S), spin(4.08) @ np.array([3.25, 0, 0]), 4.08-TAU/4, id="counter")
    for i, (q, d) in enumerate(((.55, 2.35), (2.55, 2.05))):
        r.add(F.low_table(P, w=.92, h=.36, seed=i, round=True), spin(q) @ np.array([d, 0, 0]), 0., id=f"table{i+1}")
    p_, a_ = L_.wall(T, 4.08, 1.95, .16)
    r.add(F.hung_shelf(P, 1.9, .28, .75, 2, .40, 4), (p_[0], p_[1], 2.55), a_, id="bar")
    r.goods("bar0", dict(on="bar.tier0"), "for sale", ITEMS["inn"], "cups, jugs and bowls, to hand", "full")
    r.goods("bar1", dict(on="bar.tier1"), "stores", ITEMS["stores"]+ITEMS["bowls"], "what is poured from", "full")
    for i, b_ in enumerate(("bunk1", "bunk3")):
        r.fur(b_, P, ((.46, .30, .18), (.34, .25, .20))[i], 5+i, h=.40)
    for k_, a_, d_ in (("Jars", .42, 3.92), ("Crate", .66, 3.95), ("Sacks", .16, 3.96)):          # what the house lives on stands dry under the stair
        r.dress(k_, W.spin(a_)*d_, a_-TAU/4)
    b_, a_ = L_.wall(T, .12, 2.0, .26)
    r.add(F.hung_shelf(P, 1.3, .26, .70, 2, .38, 9), (b_[0], b_[1], 2.35), a_, id="bowls")
    r.goods("bowls0", dict(on="bowls.tier0"), "household", ITEMS["bowls"], "bowls for the house", "full")
    r.goods("bowls1", dict(on="bowls.tier1"), "household", ITEMS["inn"], "cups and jugs", "full")
    m.add(TH.cauldron(P, .19), (.98, -.42, 0))
    r.goods("on-counter", dict(on="counter"), "for sale", ITEMS["inn"], "bowls of turtle soup, flat bread, a jug of rice wine", "full")
    r.goods("under-counter", dict(on="counter.under"), "stores", ITEMS["dry"], "rice, dried fish and what she cooks with", "full")
    r.goods("table1-top", dict(on="table1"), "kitchen", ITEMS["supper"], "somebody's supper: a fish and a cup", "full")
    r.goods("table2-top", dict(on="table2"), "papers", ITEMS["charts"][:2]+TITLES["inn"][:2], "a pilot's charts of the fork, a book of soundings", "full")
    r.stand("store1", "murk jar", .98, "water for guests", 4.5, keep=[(0, 0, 1.4)], inner=2.2)
    for i, (n, q, why) in enumerate((("tall jar", 4.02, "lamp oil"), ("wide jar", 4.22, "rice wine"), ("tied sack", 4.42, "rice"), ("small lidded basket", 4.63, "blankets"))):
        r.stand(f"store{i+2}", n, q, why, 4.6, z=zg, inner=3.6)
    for i, (x, y, t_, w_, d_) in enumerate(((.1, -2.35, .1, 1.9, 1.1), (-2.55, -.75, 1.4, 1.7, 1.0))):          # wet feet stop at the one; guests sit on the other with their backs to the light
        W.torn_mat(m, P, (x, y), t_, w_, d_, .026+.005*i, 41+i, (.95, .8)[i])
    for i, (n, q, why) in enumerate((("tied sack", .50, "rice for the pot"), ("small wide basket", 5.62, "a guest's catch, left by the stair"))):
        r.stand(f"store{i+7}", n, q, why, 4.4, keep=[(0, 0, 1.4)], inner=2.2)
    r.stand("store6", "wicker basket", -.02, "a guest's wet boots and nets", 4.4, keep=[(0, 0, 1.4)], inner=2.4)
    r.left = [dict(id="walls", at="zone:A", why="nobody hangs anything on the walls, because Archon's pilots steer by them")]
    r.gives = [dict(kind="service", what="a bunk on the shaded side of the lamp, soup and rice wine", new=True), dict(kind="service", what="boots cut from the lantern's own hide, which turn lightning", new=True)]
    r.people = [dict(who="the pilot's widow", at="counter", side="back", does="serves")]
    r.door("inn-hatch", (1.50, -1.80, .06), .62, "LeafStore", "down to the store in the hull", partner="store-ladder", kind="trap")
    m.add(A.well(P, seed=3, ladder=False, deep=.01, collar=.09), (1.50, -1.80, 0), 0., .84)
    return r


def great_lamp(P):
    """The pilots' lamp: a bowl of old brass on three clay feet, a cage of canes round it, a hood that turns the smoke to the ring."""
    m = mesh.Mesh()
    row = "open" if "open" in P.metal.rows else next(iter(P.metal.rows))
    for a in (.4, .4+TAU/3, .4+2*TAU/3):
        craft.turned(m, W.spin(a)*.42, Z, [(0, .16), (.10, .12), (.24, .13), (.30, .10)], craft.Stock(P.earth, dict(all=(0, 1)), 3.), "all", sides=8)
    craft.turned(m, (0, 0, .28), Z, [(0, .22), (.05, .48), (.16, .60), (.24, .64), (.26, .60), (.20, .54), (.16, .02)], P.metal, row, sides=16)
    from lite import hearth
    hearth.fire(m, (0, 0, .455), .43, P.ember, P.wood, logs=6, seed=3)          # what burns in it
    for i in range(8):
        a = i*TAU/8
        craft.bent(m, [W.spin(a)*.62+Z*.42, W.spin(a)*.80+Z*1.05, W.spin(a)*.58+Z*1.75, W.spin(a)*.30+Z*2.05], .035, .035, P.wood, "beam1", up=(-math.sin(a), math.cos(a), 0), arris=.008, seed=i)
    for z, k in ((.78, .755), (1.35, .745)):
        craft.rope(m, [W.spin(a)*k+Z*z for a in np.linspace(0, TAU, 17)], .018, P.fibre, sides=4, tail=False)
    craft.turned(m, (0, 0, 2.00), Z, [(0, .42), (.03, .46), (.20, .30), (.42, .14), (.46, .15), (.50, .02)], P.metal, row, sides=14)
    m.solid((0, 0, 1.), (1.3, 1.3, 2.))
    return m


def hull_store():
    m = W.run_inside(P, [(-4.2, 0), (4.2, 0)], 5.2, 2.75, sec="loaf", skin="plank", ends=("door", "wall"), age=.55, seed=8, bays=8, ribs="pole", floor="boards")
    r = Room("HullStore", "The store in the hull", m, (3.9, 1.9), 2.4, "the pilot's widow", "store", "spare hides hang here, and something is hidden behind a painted panel", "lantern-inn")
    r.door("store-ladder", (-4.1, 0), math.pi, "LeafAmber", "up the ladder to the inn", partner="inn-hatch")
    r.add(figure_screen(P), (3.55, .55, 0), TAU/4+.06)
    for i, (x, y) in enumerate(((-1.4, 1.35), (.6, 1.35))):
        r.add(F.low_table(P, 1.7, .62, .44, 5+i), (x, y, 0), 0., id=f"shelf{i+1}")
    for i, x in enumerate((-1.15, -.35, .45, 1.25, 1.95)):   # spare hides of the lantern on a rail, each folded over it, its two sides unlike
        def pair(i=i, x=x):                                 # each is two long strips of amber hide sewn down their middle, hung over the rail, cut to a tail
            import woven_skins as K
            from shapely import Polygon
            q_, g_h = mesh.Mesh(), np.random.default_rng(40+i)
            for s in (1, -1):
                w_, l_ = g_h.uniform(.24, .33), g_h.uniform(1.15, 1.62)
                f = lambda px, py, s=s, i=i, x=x, w_=w_: np.array([x+(px-w_)*(1+.10*max(0, 2-py))+.03*math.sin(py*4+i), -.80+s*(.052+.06*max(0, 2-py)+(.045*math.sin(px*13+i*2)+.018*math.sin(px*29+i))*min(1, 2.*max(0, 2-py))), .10+py])
                side = lambda y0: [(0, 2.), (0, 2-l_*.45), (.02+.03*g_h.random(), 2-l_*.8), (w_*.35, 2-l_)]
                a_ = Polygon([*side(0), (w_*.72, 2-l_*.84), (w_-.006, 2-l_*.74), (w_-.006, 2.)])
                b_ = Polygon([(2*w_-p, q) for p, q in a_.exterior.coords])
                t_ = np.array(((.70, .32, .09), (.52, .22, .06), (.80, .42, .14), (.44, .18, .05), (.64, .28, .08))[i])*g_h.uniform(.8, 1.1)
                for d in (s, -s):
                    K.sewn(q_, P, f, lambda px, py, d=d: np.array([0, d, .05]), [a_, b_], [t_*(1 if d == s else .45), t_*(.84 if d == s else .4)], i, .12, .11 if d == s else 0, .55, .010, grow=1.5, thread=1.1, lap=.004, seams=[a_.buffer(.012), b_.buffer(.012)])
            return q_
        r.apart(f"HungHide{i}", pair, (0, 0, 0))
    r.apart("RollsA", lambda: L_.rolls(P, 4, 1.3, .10, 3), (.55, -1.32, 0), .05)
    r.apart("RollsB", lambda: L_.rolls(P, 2, 1.1, .09, 6), (-1.2, -1.42, 0), -.04)
    for i, (x, k) in enumerate(((-2.75, ("coil", "coil", "bag")), (.85, ("coil", "net", "coil")))):
        m.add(L_.pegs(P, 1.2, k, i), (x, 2.02 if i else -2.02, 1.52), 0. if i else math.pi)
    L_.swag(m, P, (2.0, 1.95, 2.0), (3.6, 1.75, 2.0), .8, .5, 4)
    for x in (-1.5, .2, 1.9):                               # poles, a sweep and oars laid up under the deck in brackets cut from a crook
        for e_ in (.68, 1.30):
            craft.bent(m, [(x, e_, 2.52), (x, e_, 2.24), (x, e_+(.05 if e_ < 1 else -.05), 2.12)], .060, .050, P.wood, "beam0", up=(1, 0, 0), arris=.008, seed=int(x*3), col=.62)
        craft.bent(m, [(x, .66, 2.135), (x, .83, 2.085), (x, .99, 2.105), (x, 1.15, 2.080), (x, 1.32, 2.135)], .065, .050, P.wood, "beam1", up=(0, 0, 1), arris=.010, seed=int(x*5), col=.70)
    for i, (y, z) in enumerate(((.80, 2.20), (.92, 2.17), (1.06, 2.15), (1.17, 2.18))):
        works.pole(m, (-1.9+.2*i, y, z), (2.7-.3*(i % 2), y+.02, z+.01), (.030, .026, .034, .025)[i], P.wood, seed=i, sides=8, col=(.62, .80, .46, .72)[i])
        x0_ = -1.9+.2*i
        if i % 2:                                           # an oar: its loom runs into a blade that widens and is worn round at its end
            B_ = [(.30, .030, .024), (.12, .062, .017), (-.10, .088, .013), (-.34, .092, .011), (-.47, .070, .009), (-.52, .020, .005)]
            G_ = np.array([[(x0_+dx, y+w_*c_, z+t_*s_+.02*abs(c_)**2*(w_ > .05)) for c_, s_ in ((-1, 0), (-.5, .8), (0, 1), (.5, .8), (1, 0), (.5, -.8), (0, -1), (-.5, -.8), (-1, 0))] for dx, w_, t_ in B_])
            m.grid(P.wood.mat, G_, np.array([[(dx/2, P.wood.v("board1", .1+.1*j)) for j in range(9)] for dx, _, _ in B_]), np.array([[(.80 if k < 5 else .5)*(1.1-.35*(j in (0, 4, 8))) for j in range(9)] for k in range(6)])[..., None]*np.array([1, .94, .84]), True, flip=bool(np.cross(G_[2, 3]-G_[2, 2], G_[3, 2]-G_[2, 2])[2] < 0))
        elif i == 2:                                        # and a gaff with its hook
            craft.rope(m, [(x0_+.05, y, z), (x0_-.16, y, z), (x0_-.25, y, z-.04), (x0_-.25, y, z-.13), (x0_-.17, y, z-.17), (x0_-.10, y, z-.12)], .010, craft.Stock(P.metal.mat, P.metal.rows, P.metal.metres, "fibre"), "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows)), sides=5, tail=False, col=.6)
            craft.bind(m, (x0_+.03, y, z), (1, 0, 0), .034, 4, P.fibre, .009)
    for x in (-1.3, 1.45):
        for k_, (y, z) in enumerate(((.86, 2.185), (1.115, 2.165))):
            TH.hug(m, P, (x+.05, y, z), (1, 0, 0), ((.06, .015, .032), (-.06, -.015, .030)), .010, 4, seed=k_)
    r.fill(5, 4, (-1.95, -1.52, 0), math.pi), r.fill(1, 5, (2.72, -1.62, 0), math.pi)
    r.dress("Crate", (3.05, 2.02, 0), 0.), r.dress("Coils", (1.75, 2.10, 1.50), 0.), r.dress("Netting", (-1.75, 2.10, 1.85), 0.), r.dress("Coils", (-1.6, -2.12, 1.62), math.pi)
    path_ = W.Path([(-4.2, 0, 0), (4.2, 0, 0)], 5.2-.48, 2.75-.24, bays=5)
    S_, out_ = path_.skin("loaf")
    def sacking():                                          # rags of coarse sacking tarred over the leaks: open in the weave, their threads hanging
        q_, g_ = mesh.Mesh(), np.random.default_rng(5)
        for u, s_, w_, h_ in ((.20, .80, .085, .10), (.44, .86, .075, .08), (.30, .17, .09, .11), (.62, .24, .07, .09), (.33, .70, .10, .09), (.56, .80, .08, .12), (.86, .72, .07, .10)):
            at = lambda a, b, d=0., u=u, s_=s_, w_=w_, h_=h_: np.asarray(S_(u+(a-.5)*w_, s_+(b-.5)*h_), float)-np.asarray(out_(u, s_), float)*(.050+d)
            for way in (0, 1):
                for k_ in range(17):
                    c, e0, e1 = (k_+.5)/17, -g_.uniform(-.10, .14), 1+g_.uniform(-.10, .14)
                    if g_.random() < .10: e1 = g_.uniform(.3, .7)
                    L = [at(*((t, c+.008*math.sin(t*9+k_)) if way else (c+.008*math.sin(t*9+k_), t)), .004*(-1)**(j_+k_)) for j_, t in enumerate(np.linspace(e0, e1, 5))]
                    TH.rod(q_, P, L, .0064, np.array((.95, .80, .56))*g_.uniform(.45, .85), sides=3, new=True)
        return q_
    r.apart("Sacking", sacking, (0, 0, 0))
    m.add(wares.crate("roots", P.wood, P.goods, .92, .64, .56, 3), (-2.75, -1.50, 0), .05, tint=.55)
    m.add(wares.barrel("rice", P.wood, P.goods, P.metal, "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows)), .84, .29, 2), (-3.52, -1.38, 0), .4, tint=.55)
    for i, (x, y) in enumerate(((-.62, -1.52), (.05, -1.62), (-.30, -1.12))):
        m.add(wares.barrel(("rice", "roots", "rice")[i], P.wood, P.goods, P.metal, "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows)), .84, .28, 5+i), (x-1.0, y, 0), i*1.3, tint=.5)
    TH.grime(m, lambda x, y: 0. if abs(y) > 1.75 else -9., .95, (.44, .50, .30))          # green and wet along the strakes
    r.litter(P, 90, lambda g: (float(g.uniform(-3.9, 3.9)), float(g.uniform(-1.9, 1.9))), 6, .35)
    works.pole(m, (-1.7, -.80, 2.05), (2.4, -.80, 2.05), .045, P.wood, seed=3)
    for x in (-1.6, 2.3):
        works.pole(m, (x, -.80, 0), (x, -.80, 2.12), .05, P.wood, seed=4)
        m.solid((x, -.8, 1.), (.12, .12, 2.1))
    m.add(F.creel(P, 1.0, .32, 4), (3.35, -1.25, 0))
    m.add(F.paddles(P, 3, 5), (-3.1, -1.95, 0), math.pi)
    r.goods("stock1", dict(on="shelf1"), "stores", ITEMS["stores"][2:]+ITEMS["dry"], "crocks of oil, dried fish and bread", "full")
    r.goods("stock2", dict(on="shelf2"), "stores", ITEMS["smuggled"], "bottles with no mark, a good bowl and a small red stone", "full")
    for i, (n, x, s, why) in enumerate((("stack of small casks", -2.9, 1, "rice wine"), ("wide barrel stand", 2.55, 1, "lamp oil"), ("tied sack", -2.9, -1, "rice"), ("stack of jars", 3.0, -1, "empty jars"), ("deep basket", -2.05, -1, "dried fish"), ("crate", 1.95, -1, "not hers, and she does not ask"))):
        r.by_wall(f"store{i+1}", n, s*TAU/4, why, start=(x, 0), skip=.2)
    r.lamp(F.lamp(P, "rope", .40, 3, .6), (-.55, 1.05, 2.36), 0., "lamp1")
    r.lamp(F.lamp(P, "rope", .40, 5, .6), (3.0, -.35, 2.30), 0., "lamp2")
    r.lamp(F.lamp(P, "rope", .30, 6, .5), (-1.75, -1.55, 1.78), 0., "lamp3")
    r.left = [dict(id="way", at="zone:A", why="casks are rolled down the middle")]
    r.gives = [dict(kind="treasure", what="smugglers' silver and moon sugar behind the painted heron", new=True)]
    return r
