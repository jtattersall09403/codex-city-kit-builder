"""Three islands of cut reed, moored: a moot hall, a family's house, an open cook-house, their yards, gardens and boats. The Three Waters Tribe."""
import math

import numpy as np

import afloat as A
import fields as D
import fittings as F
import lived as L_
import things as TH
import woven as W
from place import Room, Scene, Yard, islets, r3, spin
from items import ITEMS
from lite import cover, craft, drape, works
from stock import THREE as P, mesh

Z = np.array([0, 0, 1.])

TAU, DECK = math.tau, A.DECK
HALL = dict(points=[(0, -6), (0, 6)], w=6.0, h=4.6)
HOME = dict(r=3.0, h=3.7, kind="dome")


def shore(x, y):
    """The lake's bed, five metres down, and a shelf that comes up to a reedy bank in the south-west."""
    d = (x+y*.7+50)/1.22                                    # metres out from the bank's line
    z = np.clip(-.18*d, -5.2, .9)+.25*np.sin(x*.21)*np.sin(y*.17)
    for a, b, r in SHOALS:                                  # the beds they cut from: silt banks that the reed still stands on
        z = z+(np.maximum(z, -.62)-z)*np.exp(-(((x-a)**2+(y-b)**2)/r**2)**2)
    return z


SHOALS = ((-19., -13., 6.), (7., -21., 5.), (29., -17., 6.5), (-17., 17., 7.), (3., 21., 5.5), (27., 9., 6.), (-27., 2., 6.))


def build():
    sc = Scene("reed-island", (0, 0), shore=shore)
    main = A.blob(12.2, 10.2, 18, 3, .10, .25)
    home = A.blob(7.0, 6.2, 14, 5, .12)
    cook = A.blob(6.4, 5.4, 14, 8, .12, .1)
    # ---- the great island
    well = (5.6, -5.6)
    sc.put("IslandMoot", A.ground(P, main, wells=[well], horns=[1, 8, 14], age=.22, seed=3, size=2.1), what="an island of cut reed, its edge swept up at three corners", big=True)
    hall = (-2.0, 1.6, DECK)
    ha = .28
    sc.put("MootHall", W.run(P, HALL["points"], HALL["w"], HALL["h"], ends=("door", "lattice"), windows=((.30, 1), (.70, 1), (.50, -1)), hole=.4167, age=.16, seed=4), hall, ha, "the moot hall: bent bundles under thatch", big=True)
    porch = W.run(P, [(0, -7.55), (0, -6.12)], HALL["w"]+.10, HALL["h"]+.08, ends=("open", None), age=.16, seed=14, bays=1)          # its deep porch, under a roof of its own
    for s in (-1, 1):                                       # the barge poles cross over its brow
        works.pole(porch, (-s*.95, -7.66, HALL["h"]-.62), (s*.62, -7.62, HALL["h"]+.88), .07, P.wood, seed=3+s, sides=8, taper=.8)
    craft.lashing(porch, np.array([0, -7.63, HALL["h"]+.22]), np.array([0, 1., 0]), .24, .26, 6, .018, P.fibre)
    for i, (x0, x1, d_) in enumerate(((-1.75, -.05, .55), (.05, 1.75, .50), (-.95, .95, .30))):          # old net in swags under it, and what they hung there for luck
        z0, z1 = (HALL["h"]*math.sqrt(max(0, 1-(x/3.02)**2))-.24 for x in (x0, x1))
        L_.swag(porch, P, (x0, -7.58, z0), (x1, -7.58, z1), d_, .3, 7+i)
    for i, x in enumerate((-1.75, 0., 1.75)):
        porch.add(F.strings(P, 1, (.85, 1.2, .85)[i], .02, 5+i), (x, -7.60, HALL["h"]*math.sqrt(1-(x/3.02)**2)-.26))
    sc.put("MootPorch", porch, hall, ha, "the porch of the moot hall, hung with old net and shell", big=True)
    top = spin(ha) @ np.array([0, 3.6, 0])+hall
    sc.put("Vane", W.vane(P, 5.2, 1.3, 2), top+[0, 0, HALL["h"]-.35], ha+.5, "a leaf of bound reed over the hall, to steer by", big=True)
    sc.put("LeafMat", W.leaf(P, seed=1), (0, 0, -200), 0., "a door of mat in a pole frame", sig="DOOR")
    sc.refs.pop()
    d = spin(ha) @ np.array([0, -6+W.SET-.06, 0])+hall
    sc.put("Mast", F.mast(P, 8.8, 1), (7.4, 3.6, DECK), .5, "the mark the island is steered by", big=True)
    sc.put("RackLong", F.rack(P, 4.6, 2.1, 3, seed=1), (4.6, 5.6, DECK), .25, "a rack of split fish")
    sc.put("RackShort", F.rack(P, 2.5, 1.9, 3, seed=5), (8.0, -.4, DECK), 1.35, "a rack of split fish")
    sc.put("Sheaves", D.sheaves(P, 6, 2.4, 2), (-8.6, -3.0, DECK), 1.1, "reed cut for the next laying")
    sc.put("Stook", D.stook(P, 1.9, 3), (-8.4, .2, DECK), .3, "reed stood up to dry")
    sc.put("Stook", None, (-9.4, 1.9, DECK), 1.6)
    sc.put("NetDry", F.net(P, 2.8, 1.7, 2), (-5.4, -6.6, DECK), .35, "a net hung to dry")
    sc.put("BenchLong", F.bench(P, 2.0, seed=3, near=False)[0], (3.1, -5.9, DECK), .15, "a bench of bundled reed")
    sc.put("BenchLong", None, (6.0, 1.7, DECK), 2.4)
    sc.put("Creel", F.creel(P, 1.05, .34, 1), (6.9, -7.0, DECK), 0., "an eel trap")
    sc.put("CreelLying", F.creel(P, 1.05, .34, 2, lie=True), (7.9, -6.2, DECK), .9, "an eel trap on its side")
    sc.put("Paddles", F.paddles(P, 3, 2), spin(ha) @ np.array([1.75, -6.25, 0])+hall, ha, "paddles against the hall's end")
    sc.put("WellLid", A.cap(P, seed=2), (7.05, -4.55, DECK+.02), .4, "a well's woven lid")
    sc.put("MatRice", F.drying_mat(P, 2.6, 1.7, "rice", 1), (2.9, 1.0, DECK+.004), .5, "saltrice spread on a mat to dry")
    sc.put("MatShell", F.drying_mat(P, 2.2, 1.6, "rice", 2), (6.4, -2.6, DECK+.004), 1.2, "saltrice spread on a mat to dry")
    sc.put("BoatNew", A.boat(P, 4.2, 1.05, 9, age=0., mat=False), (-6.6, 6.3, DECK+.24), -.95, "a boat being bound, up on the reed")
    sc.put("SheavesSmall", D.sheaves(P, 3, 2.0, 5), (-9.0, 4.3, DECK), .9, "reed for the boat")
    k, S = F.counter(P, 2.2, .62, .90, 6)
    sc.put("DartStall", k, (3.8, -8.0, DECK), 2.75, "the dart-maker's counter")
    sc.put("StallShade", F.shade(P, 2.9, 2.2, 2.5, 3), (3.8, -8.0, DECK), 2.75, "a mat on four poles over the counter")
    sc.stall = S
    sc.put("Strings", F.strings(P, 7, 1.2, 1.6, 4), spin(2.75) @ np.array([0, -.95, 2.28])+[3.8, -8.0, DECK], 2.75, "shells on cords under the shade")
    sc.put("Under", A.under(P, main, 5.0, 4, 2, 3), (0, 0, 0), 0., "ropes to the anchors, and what hangs in the cool under the island", big=True)
    # posts along its near edge with a slack rope between them, and what is tied there for the day

    e_ = A._smooth([np.array([*p, 0.]) for p in main], 1) if False else [np.array([*p, 0.]) for p in main]
    e_ = [p*(1-.55/np.hypot(*p[:2])) for p in e_ if p[1] < -2.5]
    e_ = sorted(e_, key=lambda p: math.atan2(p[1], p[0]))
    R_ = mesh.Mesh()
    w_ = np.r_[0, np.cumsum([np.hypot(*(q-p)[:2]) for p, q in zip(e_, e_[1:])])]
    K_ = [np.array([np.interp(t, w_, [p[j] for p in e_]) for j in range(2)]+[0.]) for t in np.linspace(0, w_[-1], max(3, round(w_[-1]/2.3)+1))]
    gap_ = lambda p: any(math.hypot(p[0]-q[0], p[1]-q[1]) < 2.0 for q in ((9.6, -4.6), (3.8, -9.2)))          # where the bridge lands, and before her counter
    for i, p in enumerate(K_):
        if gap_(p): continue
        h_ = 1.02+.10*math.sin(i*2.3)
        works.pole(R_, p+[0, 0, -.5], p+[.03*math.sin(i*3.), .03*math.cos(i*5.), DECK+h_], .068, P.wood, seed=i, sides=8, tide=.1)
        craft.bind(R_, p+[0, 0, DECK+h_-.16], Z, .066, 4, P.fibre, .014, 8)
        TH.weed_post(R_, P, p[:2], .07, .25, i, None, 6)
        R_.solid((*p[:2], DECK+h_/2), (.14, .14, h_))
        if i+1 < len(K_) and not gap_(K_[i+1]):
            q = K_[i+1]
            for z_, s_ in ((h_-.15, .16), (h_-.52, .10)):
                craft.rope(R_, craft.sag(p+[0, 0, DECK+z_], q+[0, 0, DECK+z_], s_, 9), .016, P.fibre, sides=4, tail=False)
    sc.put("EdgeRope", R_, (0, 0, 0), 0., "posts and a slack rope along the island's edge", big=True)
    # ---- the family's island
    ho = np.array([19.6, -7.4, 0])
    sc.put("IslandHome", A.ground(P, home, wells=[(-3.4, -2.9)], horns=[3, 10], age=.35, seed=6, size=1.8, near=False), ho, 0., "an island of cut reed", big=True)
    look = 3.55
    hp = ho+[1.0, .5, DECK]
    sc.put("FamilyHome", W.round_(P, HOME["r"], HOME["h"], HOME["kind"], doors=(0.,), windows=((2.2, 1.5), (-2.0, 1.5)), age=.12, seed=7, hoops=3), hp, look, "a family's house: a dome of thatch", big=True)
    at, _ = W.door_at(HOME["r"], HOME["h"], HOME["kind"], 0., skin="thatch")
    hd = spin(look) @ at+hp
    sc.put("RackHome", F.rack(P, 2.2, 1.6, 3, seed=9), ho+[-1.4, 4.2, DECK], 2.9, "a rack of split fish")
    sc.put("BenchShort", F.bench(P, 1.4, seed=5, near=False)[0], ho+[-2.2, 2.6, DECK], 1.4, "a bench of bundled reed")
    sc.put("Stook", None, ho+[4.9, -2.6, DECK], .8)
    # ---- the cook-house
    co = np.array([13.0, 10.4, 0])
    ca = -.55
    sc.put("IslandCook", A.ground(P, cook, horns=[5, 12], age=.45, seed=9, size=1.7, near=False, bound_edges=True), co, 0., "an island of cut reed", big=True)
    c = co+[-.2, .2, DECK]
    sc.put("CookHouse", W.run(P, [(0, -2.4), (0, 2.4)], 4.4, 3.3, ends=("open", "open"), hole=.5, age=.42, seed=11), c, ca, "the cook-house, open at both ends", big=True)
    sc.put("Hearth", F.hearth(P, .62, 3), c, .4, "a clay hearth in the reed, a pole crane over it")
    sc.fires.append(dict(id="cook", kind="cook", at=r3(c+[0, 0, .24]), width=.74, light=True, fixture="ARGWfHearth"))
    for i, (x, y, a) in enumerate(((-1.42, .1, TAU/4), (1.42, -.3, -TAU/4))):
        sc.put("BenchShort", None, spin(ca) @ np.array([x, y, 0])+c, ca+a)
    sc.put("CookTable", F.low_table(P, 1.5, .7, .40, 4)[0], spin(ca) @ np.array([1.35, 1.75, 0])+c, ca+1.45, "a low table to gut fish on")
    sc.put("RackLow", F.rack(P, 2.2, 1.6, 3, seed=9), co+[-4.0, -1.4, DECK], 1.7, "a rack of split fish")
    straw = mesh.Mesh()                                     # the yard's last lay hangs over its edge, thick, as it was thrown down
    e_s = A._loop(main, 0, .8)
    n_s = [np.array([*(q[:2]/np.hypot(*q[:2])), 0.]) for q in e_s]
    A.tufts(straw, P, [q*[1, 1, 0]+n*.10+[0, 0, DECK+.10] for q, n in zip(e_s, n_s)], n_s, .34, (.20, .46), 9, 13, (1.05, .88, .56), .12)
    sc.put("DeckStraw", straw, (0, 0, 0), 0., "straw that hangs over the island's edge", big=True)
    # ---- bridges, planks, gardens
    link(sc, "BridgeWest", main, (0, 0), home, ho[:2], 21)
    link(sc, "BridgeNorth", main, (0, 0), cook, co[:2], 22)
    link(sc, "BridgeEast", cook, co[:2], home, ho[:2], 23)
    for i, (x, y, a, k) in enumerate(((-15.6, -4.2, 1.42, 0), (-13.0, 7.4, .95, 1), (-18.4, 1.6, 1.36, 0), (24.6, 2.4, .5, 1), (-1.6, -18.4, .12, 0), (-11.4, -16.6, .42, 1))):
        l = (5.0, 3.8)[k]
        sc.put(("BedLong", "BedShort")[k], A.bed(P, l, 2.0, 2+k, greens=True) if i in (0, 1) else None, (x, y, 0), a, "a garden afloat: lake mud in a frame of reed", big=True)
        for r in A.rows(l, 2.0, (x, y, 0), a, f"rice{i}", i, gap=1.15, kind="rice", high=.55, z=.16):
            if k == 1 or i in (0, 4):                       # those a player sees first carry their own shoots
                break
            sc.plants.append(dict(id=r["id"], kind="rice" if k == 0 or i == 1 else "fern", at=r["at"], tall=max(.5, r["high"]) if k == 0 or i == 1 else .5, turn=r["turn"]))
    # ---- boats and their stakes
    for i, (x, y, a) in enumerate(((-7.6, -12.6, .42), (9.6, -12.4, .62), (12.9, -9.4, 1.10))):
        sc.put("BoatNew" if i != 1 else "BoatOld", A.boat(P, 5.4, 1.2, 2) if i == 0 else A.boat(P, 4.6, 1.1, 6, age=.6) if i == 1 else None, (x, y, 0), a, "a boat of bundled reed")
    sc.put("PoleRest", A.pole_rest(P), (-7.6, -12.6, 0), .42, "a pole and a paddle laid in a boat")
    for i, (x, y, tx, ty) in enumerate(((-5.9, -12.0, 2.0, .3), (4.4, -11.8, -1.6, -.6), (12.2, -8.6, -.8, -1.6), (-14.4, 11.2, 1.4, -3), (27.6, -9.6, -2.6, .6), (17.2, 17.6, -.8, -2.4))):
        sc.put(f"Moor{i}", A.moor(P, 4.6, 1.3, i, to=(tx, ty, .5)), (x, y, 0), 0., "a mooring stake and its line")
    lamps = [F.float_lamp(P, 1), F.lamp(P, "post", seed=2)]
    for i, (x, y) in enumerate(((-9.4, -11.4), (7.4, -11.9), (15.4, 2.4), (-15.8, 5.0), (26.4, -13.6))):
        sc.lamp("LampAfloat", lamps[0] if i == 0 else (None, lamps[0][1]), (x, y, 0), i*.9, f"lamp-afloat{i}", light=i not in (1, 2), what="a lamp on a raft a hand wide")
    for i, (x, y, a) in enumerate(((1.8, -7.4, .3), (17.2, -3.9, 2.2))):
        sc.lamp("LampPost", lamps[1] if i == 0 else (None, lamps[1][1]), (x, y, DECK), a, f"lamp-post{i}", what="a gourd lamp on a post")
    # ---- the way in to the houses
    sc.door("moot-hall", type("q", (), dict(id="MootRoom")), d, ha-TAU/4, "LeafMat", "MootHall", "the moot hall's door")
    sc.door("reed-home", type("q", (), dict(id="HomeRoom")), hd, look, "LeafMat", "FamilyHome", "the family's door")
    # what has dropped from every sheaf that was carried over the islands: reeds lying all ways across the lays, thick about the houses and the racks
    from shapely import Point, Polygon
    for name, ring_, o_, n_, spots in (("ReedsMoot", main, np.zeros(3), 620, [hall[:2], (4.6, 5.6), (-8.6, -3.), (3.8, -8.), (6., -1.)]), ("ReedsHome", home, ho, 260, [(1., .5), (-1.4, 4.2)]), ("ReedsCook", cook, co, 300, [(-.2, .2), (-4., -1.4)])):
        in_ = Polygon([np.asarray(p)[:2] for p in ring_]).buffer(-1.0)
        S_ = np.array([np.asarray(p, float)[:2] for p in spots])
        x0, y0, x1, y1 = in_.bounds
        where = lambda g, S_=S_, b_=(x0, y0, x1, y1): tuple(S_[int(g.integers(len(S_)))]+g.normal(0, 2.3, 2)) if g.random() < .6 else (float(g.uniform(b_[0], b_[2])), float(g.uniform(b_[1], b_[3])))
        sc.put(name, L_.litter(mesh.Mesh(), P, n_, where, 5, .74, held=lambda x, y, in_=in_: in_.contains(Point(x, y)), z=lambda x, y: DECK+.004), o_, 0., "loose reed", big=True)
    # ---- what grows
    g = np.random.default_rng(4)
    n = 0
    while n < 210:
        x, y = g.uniform(-46, 36), g.uniform(-40, 34)
        z = float(shore(x, y))
        away = min(math.hypot(x, y)-13.5, math.hypot(x-ho[0], y-ho[1])-8.5, math.hypot(x-co[0], y-co[1])-8, 99)
        if away > 1.2 and -1.4 < z < .1 and not (-22 < x < -11 and -9 < y < 11 and x > -20) and not (-8 < x < 5 and -16 < y < -9):
            sc.plants.append(dict(id=f"reed{n}", kind="reed", at=[x, y, z], tall=round(float(g.uniform(2.2, 3.1)), 2), turn=round(float(g.uniform(0, 6.2)), 2)))
            n += 1
    for j, (cx, cy, rx, ry, k) in enumerate(((-14.5, -20.2, 2.2, 1.6, 26), (3.6, -21.2, 1.8, 1.0, 20), (-17.5, -15.0, 2., 2., 20))):       # the bed they cut from, close about the gardens
        for i in range(k):
            q = np.array([cx, cy])+g.normal(size=2)*(rx, ry)*.55
            sc.plants.append(dict(id=f"near{j}-{i}", kind="reed", at=[*map(float, q), max(float(shore(*q)), -.9)], tall=round(float(g.uniform(1.9, 2.9)), 2), turn=round(float(g.uniform(0, 6.2)), 2)))
    for i, (p, a) in enumerate(((spin(ha) @ np.array([-1.7, -6.5, 0])+hall, ha), (hd+spin(look) @ np.array([.1, 1.5, 0]), look+TAU/4), (np.array([6.9, 5.9, DECK]), .6), (co+[3.4, -2.2, DECK], 2.0))):
        sc.dress(("Baskets", "Jars", "Sacks", "Crate")[i], p*[1, 1, 0]+[0, 0, DECK]+spin(a) @ np.array([-.45, .3, 0]), a), sc.dress(("Jars", "Sacks", "Crate", "Baskets")[i], p*[1, 1, 0]+[0, 0, DECK]+spin(a) @ np.array([.55, .3, 0]), a)
    # the near water: reed up to the eye, lilies, and the marsh's own trees far out
    sc.stand([(-15.5, -25.5, 1.5, 34), (-3.0, -26.5, 1.3, 26), (1.8, -23.0, .9, 12), (-22., -21., 2.4, 26), (-14., 27.5, 1.5, 26), (-2., 27.8, 1.2, 18), (33., 14., 1.6, 26), (32., 2.2, 1.2, 16), (13.5, -17.5, 1.6, 20), (-11.5, 13.5, 1.4, 18)], 5, clear=((-9, -24, 1.5), (-8, 26, 1.5), (36, 8, 1.8)))
    sc.drift([(-7.2, -19.2, .3), (-3.6, -18.4, 1.9), (-10.4, -18.6, 2.6), (-5.0, -21.6, 1.7), (-13.5, 18.6, .9), (-3.2, 21.0, 2.4), (28.6, 5.4, .4), (30.4, 11.4, 2.), (10.6, -16.2, 1.2), (-16.6, 1.0, 1.4)], P, 3)
    for i, (a, b, k) in enumerate((((7.4, 3.6, DECK+2.6), (3.0, 7.4, DECK+2.2), "cloth"), ((15.1, -5.2, DECK+2.1), (17.2, -3.9, DECK+2.3), "bell"))):
        sc.put(f"Line{i}", L_.line(mesh.Mesh(), P, a, b, k, 4+i), (0, 0, 0), 0., "washing on a line" if i == 0 else "clay bells on a line")
    sc.put("LinePost", post(P), (3.0, 7.4, DECK), 0., "a pole for a line")
    sc.put("LinePost", None, (15.1, -5.2, DECK), 1.)
    sc.frame(((-9, -24), (3, 0)), ((-8, 26), (4, 0)), ((36, 8), (8, 1)), n=20)
    # Living clumps beside the eastern beds. Plant proxies repeat one
    # silhouette, so grow each stem independently here.
    rushes = mesh.Mesh()
    roots = [q for q in sc.plants if q["kind"]=="reed" and q["at"][0]>24]
    for q in roots:
        sc.plants.remove(q)
        p = np.array(q["at"])
        across = A.spin(q["turn"])*.24
        D.blades(rushes,P,p-across,p+across,Z,q["tall"],A.spin(q["turn"]+TAU/4),
                 np.array([.86,.76,.34]),g,5)
    sc.put("EastRushes",rushes,what="reed growing beside the east gardens")
    sc.far(islets(13, 46, 64, 4), 4, trees=3.6)
    sc.rooms = [moot_room(), home_room()]
    sc.outlines = dict(main=main, home=home+ho[:2], cook=cook+co[:2])
    sc.yards = [yard(sc)]
    return sc


def post(P, h=2.35):
    m = mesh.Mesh()

    works.pole(m, (0, 0, -.3), (.02, 0, h), .05, P.wood, seed=3)
    m.solid((0, 0, h/2), (.12, .12, h))
    return m


def yard(sc):
    y = Yard("ReedYard", "The moot island's yard", (4.6, -4.2, DECK), (3.7, 4.2), "yard", "works", "fish is dried, nets are mended and boats are loaded here; the dart-maker sells from her counter", "the raft-masters", (9.6, 1.2))
    c, a = np.array([3.8, -8.0, DECK]), 2.75
    y.top("counter", c, a, [2.1, .52, .7], .90)
    q = spin(a) @ np.array([0, .12, 0])+c
    y.top("counter-under", q, a, [2.0, .24, .42], .40)
    y.goods("wares", dict(on="counter"), "for sale", ITEMS["trade"], "darts in bundles, two bottles of poison, a knife and a lamp to read the colour by", "full")
    y.goods("wares2", dict(on="counter-under"), "stores", ITEMS["darts"], "what she grinds the poison in", "full")
    for i, (piece, x, y_, why) in enumerate((("wide basket", 1.6, -2.9, "floats of bark, bored"), ("small wide basket", 2.3, -2.5, "stone sinkers"), ("tall jar", 8.0, -3.0, "tar for the ropes"), ("wicker basket", 6.9, .7, "fish that has dried"), ("tied sack", 5.0, -2.4, "salt"), ("tied sack", 5.4, .2, "salt"), ("wide basket", 7.6, -1.9, "split fish, ready for the rack"), ("tall jar", 7.4, -4.6, "oil pressed from the fish"), ("deep basket", 3.45, -6.65, "cane tubes, not yet bored"), ("murk jar", 5.7, -7.9, "lake water for the poison"), ("net basket", 5.0, -5.0, "this morning's shellfish"), ("wicker basket", 4.6, -.6, "rice, gathered off the mat"),
                                             ("wide basket", 3.9, -1.3, "rice, gathered off the mat"), ("fish basket", 6.6, -1.3, "the next lot for the rack"), ("rope coil", 8.0, -4.0, "a mooring line, dry"), ("tied sack", 6.0, .3, "salt for the fish"), ("deep basket", 4.1, .0, "fish that has dried"),
                                             ("rope and net on a post", 7.8, -5.6, "a net in the middle of its mending"), ("small wide basket", 4.6, .2, "net floats"), ("murk jar", .9, -5.6, "drinking water by the hall's door"), ("lidded basket", 3.0, -3.6, "empty jars that go down under the island to cool"))):
        y.store(f"store{i+1}", piece, (x, y_, DECK-.018), i*1.3, why)
    y.left = [dict(id="open", at="zone:A", why="nets are laid out here and boats are carried over it")]
    y.people = [dict(who="the dart-maker", at="counter", side="back", does="sells")]
    y.gives = [dict(kind="service", what="blowguns, darts and three poisons for them", new=True)]
    return y


def link(sc, name, a, ca, b, cb, seed):
    """An arched bridge between the nearest edges of two islands."""
    from shapely import Polygon
    from shapely.ops import nearest_points
    q, r = Polygon(np.asarray(a)+ca).buffer(-.75), Polygon(np.asarray(b)+cb).buffer(-.75)
    p, s = (np.array(v.coords[0]) for v in nearest_points(q, r))
    v = s-p
    sc.put(name, A.bridge(P, float(np.hypot(*v)), 1.35, .62, seed), (*p, 0), math.atan2(v[1], v[0]), "an arched bridge of bound reed", big=True)


# ---------------------------------------------------------------------------------------------- the moot hall
def moot_room():
    w = (0, 2.7)
    m = W.run_inside(P, HALL["points"], HALL["w"], HALL["h"], skin="woven", ends=("door", "lattice"), windows=((.30, 1), (.70, 1), (.50, -1)), hole=.4167, age=.16, seed=4, wells=[w])
    r = Room("MootRoom", "The moot hall", m, (2.70, 5.9), 4.3, "the raft-masters", "hall", "the tribe meets here round one hearth and one well; the oldest raft-master sits at the far end", "reed-island")
    r.door("moot-hall", (0, -5.90), -TAU/4, "LeafMat", "out to the island")
    hy = -12*(.5-.4167)
    r.add(F.hearth(P, .74, 5, stones=15), (0, hy, 0), .5)
    r.fires.append(dict(id="hearth", kind="cook", at=[0, r3([hy])[0], .22], width=.90, light=True, fixture="built in"))
    for i, (x, y, l) in enumerate(((-1.86, -2.4, 2.2), (-1.86, .5, 2.2), (1.86, -2.4, 2.2), (1.86, .5, 2.2))):
        r.add(F.log_seat(P, l, .21, 11+i), (x, y, 0), TAU/4 if x > 0 else -TAU/4, id=f"bench{i+1}")
    r.add(F.low_table(P, 1.5, .62, .34, 3), (-1.12, -4.35, 0), .12, id="fish-table")
    r.add(F.berth(P, 1.7, .9, .30, 4), (0, 5.05, 0), 0., id="high-seat")                 # the oldest one's place: a low dais of canes with a mat
    r.reserves[-1].update(role="top", extent=[1.6, .8, 1.])
    r.reserves[-1]["position"][2] = .36
    r.spots.pop()
    for i, (x, y) in enumerate(((-1.95, -3.6), (1.95, -1.2), (-1.95, 1.2), (1.95, 3.6))):
        m.add(F.catch(P, .55, 3+i), (x, y+.1, 3.05), i*1.9)
        r.hold((x, y+.1, 3.05))
    for i, (x, y) in enumerate(((-2.12, 4.55), (2.12, 4.0))):
        r.fill(5+i, 4, (x, y-(.25 if i < 2 else 0), 0), -TAU/4 if x > 0 else TAU/4)
    r.litter(P, 420, lambda g: (lambda x, y: None if math.hypot(x, y-hy) < .95 or math.hypot(x-w[0], y-w[1]) < .9 else (x, y))(float(g.uniform(-2.6, 2.6)), float(g.uniform(-5.6, 5.4))), 3, .42)
    for i, (y0, y1, x) in enumerate(((-4.7, -2.7, -1), (-2.3, -.3, 1), (.1, 2.1, -1), (2.5, 4.5, 1))):
        L_.line(m, P, (x*2.15, y0, 2.45), (x*2.15, y1, 2.45), ("fish", "herb", "both", "fish")[i], 3+i)
    L_.swag(m, P, (-1.6, -4.75, 3.35), (1.6, -4.75, 3.35), .75, .8, 3)
    r.smoke("hearth-smoke", (0, hy, 1.0))
    g = np.random.default_rng(12)
    for i in range(46):                                     # loose reed on the floor, thick along the walls and round the hearth
        x = float(g.choice((-1, 1))*g.uniform(1.0, 2.35)) if i % 3 else float(g.uniform(-1.3, 1.3))
        y = float(g.uniform(-5.2, 4.6))
        if math.hypot(x, y-hy) < 1.05 or math.hypot(x-w[0], y-w[1]) < 1.25:
            continue
        d, l = W.spin(float(g.normal(TAU/4, .5)))*.5, float(g.uniform(.35, 1.0))
        p, k = np.array([x, y, .022]), float(g.uniform(.45, .95))
        cover.bundle(m, [p-d*l, p-d*l*.4+[.02, 0, .01], p+d*l*.4, p+d*l], float(g.uniform(.018, .030)), P.fibre, tie=9, sides=4, col=P.age(.5)*k, rope=0, brush=(True, True), seed=i)
    for x, y, a in ((-.55, -3.3, .12), (.45, .95, -.2), (-.1, 4.3, .05), (.95, -1.9, 1.7)):
        r.dress("Rugs", (x, y, 0), a)
    for k, x, y, z in (("Mats", -1, -1.0, 1.35), ("Coils", 1, -2.6, 1.75), ("Netting", -1, 2.2, 1.9)):
        r.dress(k, (x*2.44, y, z), TAU/4 if x < 0 else -TAU/4)
    r.day("lattice", (0, 5.3, 1.9), 7., 1.1, what="the day through the lattice of the end wall")
    for i, (x, y, a) in enumerate(((-1.9, 3.3, TAU/4), (1.9, 3.3, TAU/4))):
        r.add(F.hung_shelf(P, 1.5, .34, 1.15, 2, .46, i), (x*.94, y, 2.35), a, id=f"shelf{i+1}")
    r.add(F.strings(P, 9, 1.0, 1.9, 6), (0, 1.0, 3.50), .0)
    r.hold((-.9, 1.0, 3.52), (.9, 1.0, 3.52))
    r.add(F.creel(P, 1.0, .32, 9), (2.0, -5.35, 0))
    for i, (x, y, z) in enumerate(((0, -2.7, 3.72), (-1.1, 3.5, 3.45), (1.1, 3.5, 3.45))):
        r.lamp(F.lamp(P, "rope", 1.05, i), (x, y, z), i*.7, f"lamp{i+1}")
    r.day("smoke-hole", (0, hy, 3.7), 5., .8, what="the day in the smoke hole")
    r.waters.append(dict(id="well", at=[w[0], w[1], -DECK], radius=A.WELL, what="the lake, dark green, still, seen down the well"))
    r.fur("high-seat", P, (.42, .31, .21), 7, h=.16)
    r.goods("fish", dict(on="fish-table"), "kitchen", ITEMS["fish"], "a trodh and a red snapper on their sides, a knife, a bowl of clams", "full")
    r.goods("dais", dict(on="high-seat"), "household", ITEMS["elder"], "the oldest raft-master's drum, her shell cup and a turtle shell she keeps darts in", "few")
    r.goods("cords", dict(on="shelf1.tier0"), "for sale", ITEMS["darts"], "darts tied in bundles and the poison to dip them in", "full")
    r.goods("cords2", dict(on="shelf1.tier1"), "tools", ITEMS["cord"], "resin for a hull, teeth to set in a club", "full")
    r.goods("bowls", dict(on="shelf2.tier0"), "household", ITEMS["bowls"], "bowls for whoever comes to the moot", "full")
    r.goods("bowls2", dict(on="shelf2.tier1"), "stores", ITEMS["dry"], "saltrice, dried fish and a pot of sap", "full")
    r.goods("west", {"against": "w", "in": "zone:A", "along": .04}, "stores", ITEMS["stores"], "rice in baskets and jars, brought by each family for the moot", "full", wide=1.4)
    r.goods("east", {"against": "e", "in": "zone:A", "along": .93}, "tools", ITEMS["cord"], "reed knives, a coil of rope and a wet basket", "some", wide=1.2)
    r.piece("jar1", "murk jar", {"against": "w", "in": "zone:A", "along": .93}, "store", "drinking water, with a lid against the smoke")
    r.piece("jar2", "deep basket", {"against": "e", "in": "zone:A", "along": .10}, "store", "shellfish for tonight")
    r.piece("bask", "wide basket", {"against": "e", "in": "zone:A", "along": .62}, "store", "shell counters: one from each family is a vote")
    for i, (k, n, u) in enumerate((("w", "flat basket", .30), ("e", "net and snare rail", .30), ("w", "woven star", .56), ("e", "rope coils on a rail", .82))):
        r.piece(f"wall{i+1}", n, {"hung": k, "in": "zone:A", "along": u, "height": 1.35}, "dressing", "each family hangs its own work where it sits")
    r.left = [dict(id="floor", at="zone:A", why="the moot stands and dances round the hearth, and swimmers come up through the well")]
    r.gives = [dict(kind="service", what="the raft-masters sell passage by channels that no officer watches", new=True), dict(kind="treasure", what="a bundle of poisoned darts on the hung shelf", new=True, at=["cords"])]
    r.people = [dict(who="the oldest raft-master", at="high-seat", side="front", does="hears whoever comes")]
    r.views = dict(door=[[.2, -5.2, 1.7], [0, 3, 1.5], 18], elder=[[-.7, 4.5, 1.75], [.4, -4, 1.2], 18], well=[[1.5, .6, 1.8], [-.5, 3.4, .5], 20])
    return r


# ---------------------------------------------------------------------------------------------- the family's house
def home_room():
    m, ends = W.round_inside(P, HOME["r"], HOME["h"], HOME["kind"], doors=(-TAU/4,), windows=((2.2-TAU/4, 1.5), (-2.0-TAU/4, 1.5)), age=.12, seed=7, floor="mat")
    r = Room("HomeRoom", "A house of reed", m, (2.0, 2.0), 3.2, "the raft family", "home", "a mother, a father and a child sleep, eat and mend nets in one round room", "reed-island")
    at, a = ends[0]
    r.door("reed-home", at, a, "LeafMat", "out to the island")
    R = 2.70
    # beds follow the wall
    for i, (q, l) in enumerate(((.35, 1.95), (2.79, 1.95), (TAU/4, 1.5))):
        d = R-.70 if i < 2 else R-.62
        r.add(F.berth(P, l, .86 if i < 2 else .74, .36, 3+i), spin(q) @ np.array([d, 0, 0]), q-TAU/4, id=f"bed{i+1}")
    r.add(F.low_table(P, w=.86, h=.34, seed=2, round=True), (0, .10, 0), 0., id="table")
    T = W.Turn(R+.06, HOME["h"]-.24, "dome")
    r.add(F.hung_shelf(P, 1.15, .28, .55, 1, .4, 3), (.62, 2.02, 2.32), -.30, id="shelf")
    for i, (k, q) in enumerate((("teal", .60), ("red", .55), ("bark", .62))):
        r.bed(f"bed{i+1}", P, k, (1.95, 1.95, 1.5)[i], (.86, .86, .74)[i], .36, 3+i, long=q)
    m.add(L_.pegs(P, 1.25, ("coil", "net", "gourd"), 3), *L_.wall(T, 2.22, 1.62, .20))
    m.add(L_.pegs(P, .8, ("shell", "bag"), 5), *L_.wall(T, .98, 1.62, .20))
    L_.across(m, P, T, 1.05, .25, 2.35, "herb", 3)
    L_.across(m, P, T, 2.95, 2.05, 2.35, "fish", 5)
    L_.across(m, P, T, -2.5, 2.85, 2.40, "both", 8)
    p, a = L_.wall(T, 1.95, .05, .34)
    cover.bundle(m, [p, p+[0, 0, .8], T.at(1.95, T.height(1.75), -.24)], .11, P.fibre, tie=.5, sides=8, col=P.age(0)*1.15, brush=(False, True), seed=4)      # reed for the next mending, this year's
    m.add(L_.rolls(P, 3, .85, .085, 4, "mat"), (1.86, -.98, 0), 1.0)
    def beam():                                             # two posts as thick as a thigh and the beam lashed over them, which carries the shelf, the nets and the night's cloths
        q = mesh.Mesh()
        for s in (-1, 1):
            cover.bundle(q, [(s*.98, 2.06, 0), (s*.97, 2.03, 1.0), (s*.95, 1.98, 2.02)], .092, P.fibre, tie=.50, sides=9, seed=6+s, col=P.age(.22)*.82, rope=.014, turns=4, row="reed")
            craft.lashing(q, np.array([s*.95, 1.90, 2.04]), np.array([0, 0, 1.]), .24, .26, 6, .016, P.fibre)
            works.pole(q, (s*.90, 1.97, 2.05), (s*.62, 1.30, 2.62), .036, P.wood, seed=int(s*5))
        works.pole(q, (-1.22, 1.93, 2.07), (1.22, 1.93, 2.07), .062, P.wood, seed=3, sides=9)
        for i, (x, k, w_) in enumerate(((-.58, "ochre", .44), (-.12, "teal", .30))):          # cloths airing over it, one over the other
            wool, band = L_.DYES[k]
            drape.over(q, (x-w_/2, 1.93, 2.08), (x+w_/2, 1.93, 2.08), .46+.10*i, P.weave, col=wool, seed=i+2, r=.066, stripes=[(.40, .45, band), (.50, .53, band)])
        return q
    r.apart("Beam", beam, (0, 0, 0))
    TH.grime(m, lambda x, y: 0. if math.hypot(x, y) > 2.38 else -9., 1.05, (.15, .115, .08))          # soot and wet drawn up the wall's foot
    r.apart("Battens", lambda: W.battens(mesh.Mesh(), P, W.Turn(HOME["r"]-.24, HOME["h"]-.24, "dome"), 2.25, 3.25, 6, .10, 4), (0, 0, 0))
    r.stores(P, 2.18, 2.22, 1, 4)
    r.stores(P, .96, 2.24, 4, 3)
    r.litter(P, 130, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 2.6*math.sqrt(g.uniform(.12, 1))), 6)
    r.lamp(F.lamp(P, "rope", .95, 3), (0, .1, 3.15), 0., "lamp1")
    r.add(F.strings(P, 5, .7, .9, 8, "shell"), (.9, -.9, 2.45), .8)
    r.hold(*[np.array([.9, -.9, 2.47])+spin(.8) @ np.array([x, 0, 0]) for x in (-.4, .4)])
    r.day("window-a", (1.7, .9, 1.6), 4., .6)
    r.day("window-b", (-1.7, 1.0, 1.6), 4., .6)
    r.fur("bed3", P, (.46, .33, .22), 5, .85, 1.1)
    r.dress("Rugs", (-.55, -.85, 0), .4), r.dress("Rugs", (.75, .75, 0), 2.2)
    for q in (.62, 2.35):                                     # under each window, the night's mat rolled up on its pole
        r.dress("Mats", *L_.wall(T, q-.02, .98, .16))
    r.goods("supper", dict(on="table"), "kitchen", ITEMS["supper"], "saltrice in a bowl, a cooked fish and two cups", "full")
    r.goods("shelf-top", dict(on="shelf.tier0"), "household", ITEMS["home"], "a turtle doll, a bone flute and a pot of salve", "full")
    r.goods("left", {"against": "w", "in": "zone:A", "along": .1}, "household", ITEMS["stores"], "their clothes and rice, in baskets they wove", "some", wide=1.0)
    r.reserves.append(dict(role="store", id="chest-spot", position=[1.35, -1.62, 0., .7], extent=[.8, .8, 1.2], built=False))
    r.piece("chest", "wicker basket", dict(fills="chest-spot"), "store", "the family's spare clothes")
    r.stand("jar", "murk jar", 1.18, "lake water, settled", 2.62, keep=[(0, .1, .9)], inner=1.2)
    r.left = [dict(id="floor", at="zone:A", why="they sit on the mat to eat and to mend")]
    r.gives = [dict(kind="service", what="a mat for the night, ten gold", new=True, at=["bed3"])]
    r.views = dict(door=[[.1, -1.75, 1.65], [0, 1.2, .9], 16], bed=[[-1.2, 1.2, 1.7], [1.3, -.9, .7], 16])
    return r



