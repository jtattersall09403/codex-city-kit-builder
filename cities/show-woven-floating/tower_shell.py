"""A straw tower for the flood season, a basket hall over a fish trap, shell domes that jewellers enter from under water, and lanes cut in standing sedge."""
import math

import numpy as np

import afloat as A
import fields as D
import fittings as F
import lived as L_
import things as TH
import woven as W
from items import ITEMS
from place import Room, Scene, islets, r3, spin
from stock import THREE as P, mesh
from lite import cover, craft, netting, wares, works

TAU, DECK = math.tau, A.DECK
Z = np.array([0, 0, 1.])
TOWER = dict(r=4.2, h=11.0, kind="cone")
BASKET = dict(r=3.3, h=5.4, kind="basket")
SHELL = dict(r=3.4, h=4.6, kind="dome")


def shore(x, y):
    """A low island of silt in the middle and the west; the ford south of it, a lagoon to the east."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    a = np.hypot((x+9)/15.5, (y-5)/12.5)
    return np.clip(.62-2.5*np.maximum(0, a-.78), -2.7, .62)+.06*np.sin(x*.8)*np.sin(y*.7)*(a < 1.2)


def g_(sc, x, y): return float(sc.ground(x, y))


def build():
    sc = Scene("tower-and-shell", (200, 200), shore=shore)
    sc.put("LeafMat", W.leaf(P, seed=1), (0, 0, -99), 0., "a door of mat in a pole frame", sig="DOOR")
    sc.refs.clear()
    # ---- the straw tower
    t = np.array([-9.0, 5.5, .58])
    look = -.95
    sc.put("StrawTower", tower(P), t, look, "a tower of straw, dry when the river is up", big=True)
    sc.door("straw-tower", type("q", (), dict(id="TowerHall")), t+spin(look) @ W.door_at(TOWER["r"], TOWER["h"], "cone", 0., skin="thatch")[0], look, "LeafMat", "StrawTower", "the tower's door")
    # ---- the basket hall on its legs, over the ford
    b = np.array([4.6, -9.0, 0])
    zb = 1.05
    lb = 2.05
    sc.put("BasketHall", W.round_(P, **BASKET, skin="wicker", doors=(0.,), windows=((2.0, 1.6), (-2.0, 1.6), (3.14, 3.4)), age=.30, seed=6, bays=10), b+[0, 0, zb], lb, "a hall in the shape of an upturned creel, woven in two tones", big=True)
    sc.put("BasketFloor", platform(P, 3.75), b+[0, 0, zb], 0., "the hall's floor on its legs", big=True)
    sc.door("basket-hall", type("q", (), dict(id="BasketRoom")), b+[0, 0, zb]+spin(lb) @ W.door_at(BASKET["r"], BASKET["h"], "basket", 0., skin="wicker")[0], lb, "LeafMat", "BasketHall", "the hall's door")
    e = b+spin(lb) @ np.array([4.2, 0, 0])
    gear = mesh.Mesh()                                      # what a trapper hangs under the edge of his floor, in the cool: a net to mend, creels, a coil
    for i, (q0, q1) in enumerate(((-2.05, -1.72), (-1.10, -.74))):
        netting.slung(gear, [W.spin(q)*3.72+Z*-.16 for q in np.linspace(q0, q1, 3)], P.net, .62, P.fibre, slack=1.3, seed=5+i, corks=P.wood, cell=.10)
    for i, q in enumerate((-1.58, -1.30, -.55)):
        craft.rope(gear, [W.spin(q)*3.66+Z*-.12, W.spin(q)*3.68+Z*-.36], .012, P.fibre, sides=4)
        gear.add(F.creel(P, .46, .17, 3+i), W.spin(q)*3.68+Z*-.86, i*1.3)
    for i in range(16):
        q = i*TAU/16
        TH.barnacles(gear, P, W.spin(q)*3.49+Z*(-.96+.05*math.sin(i*3)), W.spin(q), 9, .09, i)
    sc.put("BasketGear", gear, b+[0, 0, zb], 0., "nets and creels hung under the hall's edge", big=True)
    sc.put("Staging", A.raft(P, 2.4, 1.3, seed=8, age=.5), b+[1.2, -4.9, 0], .2, "a staging to work the trap from")
    sc.put("StagingCreel", F.creel(P, 1.0, .32, 4), b+[.7, -4.8, A.RAFT], 0., "a creel on the staging")
    sc.put("StagingLying", F.creel(P, .9, .28, 5, lie=True), b+[1.7, -5.1, A.RAFT], .5, "a creel on its side")
    s_ = np.array([-2.4, -1.6, 0])
    sc.put("Walk", works.jetty([tuple(e[:2]), tuple((e+(s_-e)*.55)[:2]), tuple(s_[:2])], 1.5, P.wood, P.fibre, z=zb, water=0., foot=-2.2, start=True, end=False, seed=3), (0, 0, 0), 0., "a plank walk to the hall", big=True)
    sc.put("WalkSteps", steps(P, zb-.55), s_+[*(spin(math.atan2(*(s_-e)[1::-1])) @ np.array([.05, 0, 0]))[:2], 0], math.atan2(*(s_-e)[1::-1]), "steps down to the silt")
    for i, k in enumerate((-1, 1)):
        q = [(b+spin(-1.35+k*(.34+.10*j)) @ np.array([3.2+2.6*j, 0, 0]))[:2] for j in range(6)]
        sc.put(f"Arm{i}", D.weir(P, q, -2.3, (.95, .45), 5+i, walk=False, broken=.12, gap=.55), (0, 0, 0), 0., "one arm of the trap", big=True)
    q = [(13.6, -17.6), (14.5, -15.4), (14.9, -13.2), (14.6, -11.2)]          # an outer fence of the trap, old, with weed on it
    w_ = D.weir(P, q, -2.4, .55, 8, broken=.15, gap=.5)
    Q_ = np.array(q, float)                                 # an old net thrown over it to dry, and shell grown on its stakes
    at_ = lambda f: np.array([np.interp(f, [0, 1, 2, 3], Q_[:, 0]), np.interp(f, [0, 1, 2, 3], Q_[:, 1]), .60])
    for f0, f1, k_ in ((.55, 1.45, 3), (2.05, 2.75, 5)):
        d_ = at_(f1)-at_(f0)
        o_ = np.array([-d_[1], d_[0], 0])/np.hypot(*d_[:2])
        for s_ in (-1, 1):
            netting.slung(w_, [at_(f)+o_*s_*.07 for f in np.linspace(f0, f1, 5)], P.net, .52, P.fibre if s_ > 0 else None, slack=1.25, seed=k_+s_, corks=P.wood if s_ > 0 else None, cell=.10, wall=(at_((f0+f1)/2)+o_*s_*.06, o_*s_))
    for f in (0, 1, 2, 3):
        for s_ in range(3):
            TH.barnacles(w_, P, at_(f)*[1, 1, 0]+W.spin(s_*2.1+f)*.062+Z*.13, W.spin(s_*2.1+f), 12, .07, f*5+s_)
    sc.put("TrapLeant", F.creel(P, 1.15, .34, 7), at_(1.62)*[1, 1, 0]+o_*.55+[0, 0, -.42], .6, "a trap stood against the fence")
    sc.put("OuterFence", w_, (0, 0, 0), 0., "an outer fence of the trap", big=True)
    sc.put("RingWall", D.weir(P, [(b+spin(a) @ np.array([2.5, 0, 0]))[:2] for a in np.linspace(-1.35+.34, -1.35-.34+TAU, 11)], -2.3, .55, 9, gap=.6), (0, 0, 0), 0., "the pound under the hall", big=True)
    # ---- the shell domes in the lagoon
    d = np.array([12.4, 4.4, 0])
    ld = math.pi+.12
    sc.put("ShellDome", W.round_(P, **SHELL, skin="shell", doors=(0.,), windows=((2.3, 1.7), (-2.3, 1.7)), age=.15, seed=2, bays=9), d+[0, 0, DECK], ld, "a dome scaled with waste shell", big=True)
    grown = mesh.Mesh()                                     # no two shells alike: great ones, broken ones, and what the damp has grown between them
    T_, g_s = W.Turn(SHELL["r"], SHELL["h"], "dome"), np.random.default_rng(12)
    for i in range(133):
        a_, z_ = g_s.uniform(0, TAU), g_s.uniform(.25, 3.7)
        if abs(math.remainder(a_, TAU)) < .34 or min(abs(math.remainder(a_-q, TAU)) for q in (2.3, -2.3)) < .42 and .7 < z_ < 2.8:
            continue
        t_ = T_.height(z_)
        o_ = T_.out(a_, t_)
        TH.valve(grown, P, T_.at(a_, t_, .08), o_, (T_.at(a_, max(.0, t_-.03))-T_.at(a_, t_))*(1+t_)+W.spin(a_+TAU/4)*g_s.uniform(-.07, .07), g_s.uniform(.08, .16), i, np.array((.92, .80, .68))*g_s.uniform(.40, 1.05))
    for i in range(26):
        q_ = g_s.uniform(.4, TAU-.4)
        TH.barnacles(grown, P, T_.at(q_, .012, .20), T_.out(q_, .02), 10, .09, i)
    TH.moss_on(grown, P, [T_.at(q, .02, .26) for q in np.linspace(.4, TAU-.4, 45)], 102, 4, (.15, .44))
    TH.moss_on(grown, P, [T_.at(q, T_.height(1.1+.5*math.sin(q*5)), .26) for q in np.linspace(.5, TAU-.5, 30)], 34, 8, (.10, .26))
    sc.put("ShellGrown", grown, d+[0, 0, DECK], ld, "great shells and moss on the dome", big=True)
    sc.put("ShellSkirt", skirt(P, SHELL["r"], DECK+.05, -2.5), d, .3, "the dome's wall, going down under the water", big=True)
    sc.door("shell-dome", type("q", (), dict(id="ShellRoom")), d+[0, 0, DECK]+spin(ld) @ W.door_at(SHELL["r"], SHELL["h"], "dome", 0., skin="shell")[0], ld, "LeafMat", "ShellDome", "the small door strangers use")
    k = np.array([19.4, -5.2, 0])
    sc.put("ShellBroken", broken(P), k, .7, "a dome begun or fallen: its frame, and shell half way up", big=True)
    a = d+spin(ld) @ np.array([3.9, 0, 0])
    sc.put("ShellPlank", works.jetty([tuple(a[:2]), (3.6, 4.0)], 1.65, P.wood, P.fibre, z=DECK, water=0., foot=-2.2, start=True, end=False, seed=8), (0, 0, 0), 0., "a narrow plank out to the dome", big=True)
    # ---- lanes in the sedge
    S = [[(-22, -3.2), (-17.4, -3.8), (-13.6, -3.2)], [(-11.4, -2.9), (-8.6, -2.7), (-6.8, -1.2)], [(-13.6, -3.0), (-13.9, .2), (-15.2, 3.0)], [(-19.4, 0.4), (-20.2, 5.0), (-18.6, 9.8), (-15.4, 13.4)]]
    for i, q in enumerate(S):
        sc.put(f"Sedge{i}", D.sedge(P, [(x, y, g_(sc, x, y)-.12) for x, y in dense(q)], (3.3, 2.9, 3.4, 3.2)[i], 1.1, .3, i), (0, 0, 0), 0., "a wall of sedge nobody has cut", big=True)
    sc.put("SedgeLeant", D.stook(P, 2.5, 7, .2), (-12.5, -3.1, .55), .4, "bundles leant across a gap in the sedge")
    sc.put("RoofMat", F.shade(P, 3.2, 2.6, 2.5, 5), (-16.8, -.4, .56), .15, "mats on poles: a room in the sedge with no walls of its own")
    sc.put("BedRush", F.berth(P, 1.9, .9, .24, 4)[0], (-17.3, .1, .56), .2, "a low bed of cut rushes")
    sc.put("SedgeTable", F.low_table(P, 1.4, .66, .36, 6)[0], (-15.6, -1.0, .56), .5, "a low table for cutting and tying")
    sc.dress("Baskets", (-16.05, .46, .56), 2.6), sc.dress("Jars", (-15.49, .74, .56), 2.6)
    loom = mesh.Mesh()                                      # a mat half made, pegged out on the ground where its makers sit
    W.torn_mat(loom, P, (0, 0), 0., 1.7, 1.0, .02, 4, 1.05)
    for i in range(26):
        x = -.82+.0656*i
        cover.bundle(loom, [(x, .40, .03), (x+.01, .85, .035), (x+.03*math.sin(i*2), 1.25+.12*math.sin(i*5), .02)], [.011, .010, .004], P.fibre, tie=9, sides=4, rope=0, col=P.age(.1)*(.8+.3*(i % 3)/2), seed=i)
    for x in (-1.0, 1.0):
        works.pole(loom, (x, -.62, .04), (x, 1.05, .05), .030, P.wood, seed=3, sides=6)
    works.pole(loom, (-1.08, .46, .06), (1.08, .46, .06), .026, P.wood, seed=5, sides=6)
    sc.put("MatOnGround", loom, (-16.3, -.75, .56), .15, "a mat half woven, its warp still loose")
    rail = mesh.Mesh()
    rail.add(L_.pegs(P, 1.6, ("coil", "bag", "net", "gourd"), 6), (0, 0, 1.45))
    for x in (-.85, .85):
        works.pole(rail, (x, .06, -.2), (x, .04, 1.75), .040, P.wood, seed=4, sides=6)
    sc.put("SedgeRail", rail, (-17.55, 1.05, .56), .15, "their tools on a rail")
    sc.put("SedgeCreel", F.creel(P, 1.0, .32, 3), (-18.0, -1.5, .56), 0., "a creel of marsh birds")
    sc.put("SheavesSmall", D.sheaves(P, 3, 2.0, 5), (-15.8, 1.98, .56), 1.4, "sedge tied for the mat-makers")
    sc.put("Stook", D.stook(P, 1.9, 3), (-3.6, 8.4, .52), .2, "reed stood up to dry")
    sc.put("Stook", None, (-2.6, 9.9, .45), 1.1)
    sc.put("Sheaves", D.sheaves(P, 6, 2.4, 2), (-13.4, 11.2, .55), .6, "reed cut for the tower's next coat")
    sc.put("RackLong", F.rack(P, 4.6, 2.1, 3, seed=1), (-.6, 7.4, g_(sc, -.6, 7.4)), 1.2, "a rack of split fish")
    sc.put("MatRice", F.drying_mat(P, 2.6, 1.7, "rice", 1), (-5.6, .6, .60), .35, "saltrice spread on a mat to dry")
    sc.put("BenchLong", F.bench(P, 2.0, seed=3)[0], (-12.9, .6, .56), -1.2, "a bench of bundled reed")
    sc.put("BedLong", A.bed(P, 5.0, 2.0, 2), (-9.0, -9.6, 0), .25, "a garden afloat: lake mud in a frame of reed", big=True)
    for r in A.rows(5.0, 2.0, (-9.0, -9.6, 0), .25, "rice", 1, gap=.42, z=.16):
        sc.plants.append(dict(id=r["id"], kind="rice", at=r["at"], tall=max(.5, r["high"]), turn=r["turn"]))
    sc.put("BoatNew", A.boat(P, 5.4, 1.2, 2), (-1.2, -6.6, 0), .5, "a boat of bundled reed")
    # Come alongside, clear of the tall mooring pile. Board over the low
    # gunwale amidships, between the bents, instead of climbing the prow.
    sc.put("BoatNew", None, (6.94, 1.78, 0), -.015)
    sc.put("ShellBoard", A.plank(P, 1.40, 1.02, DECK, .39, 8),
           (7.04, 3.50, 0), -TAU/4, "a boarding plank over the gunwale")
    sc.put("ClamNet", A.hung_net(P, .9, 3, "shell"), d+[2.2, -3.4, .2], 0., "clams kept wet in a net")
    for i, (x, y, tx, ty) in enumerate(((1.6, -4.6, -1.0, -.8), (9.6, .8, -.61, .95), (15.2, 1.0, -.4, .9))):
        sc.put(f"Moor{i}", A.moor(P, 2.9, 1.3, 40+i, to=(tx, ty, .42)), (x, y, 0), 0., "a mooring stake and its line")
    lamps = [F.float_lamp(P, 1), F.lamp(P, "post", seed=2)]
    for i, (x, y) in enumerate(((10.6, -5.4), (17.6, 8.0), (-3.6, -11.6))):
        sc.lamp("LampAfloat", lamps[0] if i == 0 else (None, lamps[0][1]), (x, y, 0), i*.9, f"lamp-afloat{i}", light=i != 0, what="a lamp on a raft a hand wide")
    for i, (x, y, a_) in enumerate(((-4.2, -1.9, .4), (3.0, 5.0, 2.0))):
        sc.lamp("LampPost", lamps[1] if i == 0 else (None, lamps[1][1]), (x, y, g_(sc, x, y)-.05), a_, f"lamp-post{i}", what="a gourd lamp on a post")
    # the light of the dome's own water comes out under its wall
    sc.fires.append(dict(id="under-dome", kind="lantern", at=r3(d+[-2.4, -3.2, -.7]), light=True, fixture="ARGWfShellSkirt"))
    # the fishers' gear at the hall's foot and the water's own growth
    for i, (x, y, a) in enumerate(((1.4, -5.6, .3), (7.6, -5.4, 2.2))):
        q0, q1 = np.array([x, y, 1.15]), np.array([x+2.0*math.cos(a), y+2.0*math.sin(a), 1.15])
        n_ = mesh.Mesh()
        L_.swag(n_, P, q0, q1, .75, .5, 3+i)
        for p in (q0, q1):
            works.pole(n_, (*p[:2], -2.3), p+[0, 0, .25], .055, P.wood, seed=i+int(p[0]*3), tide=.1)
        TH.tides(n_, P, seed=i)
        sc.put(f"NetStakes{i}", n_, (0, 0, 0), 0., "a net hung between two stakes")
    for i, a in enumerate((.6, 2.0, 2.72, 4.9)):
        sc.put("ClamRope", L_.clams(P, 1.3, 2, 3) if i == 0 else None, d+W.spin(a)*3.85+[0, 0, .1], a, "clams kept wet in baskets")
    sc.put("ShellHeap", L_.shell_heap(P, .9, .42, 40, 3), (3.4, 6.0, g_(sc, 3.4, 6.0)-.03), 0., "waste shell from the jewellers' ledges")
    for i, (x, y, a) in enumerate(((-1.7, .3, .5), (-1.2, 1.2, 1.9))):
        sc.put("CreelStack", creels(P) if i == 0 else None, (x, y, g_(sc, x, y)-.02), a, "eel traps, stacked")
    sc.stand([(20.6, -17.0, 1.3, 30), (24.2, -14.6, 1.4, 26), (17.0, -18.6, 1.4, 22), (-25., -11.4, 1.4, 22), (-24.4, -17.2, 1.4, 22), (9.8, -14.2, .9, 12), (19.8, 1.6, 1.2, 18), (7.6, 7.4, 1.0, 14)], 5, clear=((22, -16, 1.7), (-27, -14, 1.7)))
    sc.drift([(16.2, -12.2, .3), (12.4, -8.0, 1.7), (18.8, -10.8, .9), (8.4, -3.0, 2.4), (-18.8, -11.0, .4), (-14.4, -12.6, 2.), (4.6, 1.2, 1.)], P, 3)
    sc.frame(((22, -16), (2, 0)), ((-27, -14), (-5, 2)))
    sc.far(islets(14, 44, 62, 8), 8, trees=3.8)
    g = np.random.default_rng(31)
    n = t_ = 0
    while n < 90 and t_ < 9000:
        t_ += 1
        x, y = g.uniform(-34, 30), g.uniform(-26, 28)
        z = float(shore(x, y))
        if -1.2 < z < .3 and not (-10 < x < 20 and -16 < y < 9):
            sc.plants.append(dict(id=f"reed{n}", kind="reed", at=[x, y, z], tall=round(float(g.uniform(2.2, 3.1)), 2), turn=0.))
            n += 1
    sc.rooms = [tower_hall(), basket_room(), shell_room()]
    return sc


def creels(P):
    m = mesh.Mesh()
    for i, (x, y, z, l) in enumerate(((0, 0, 0, False), (.72, .10, 0, False), (.32, .95, 0, True), (1.35, .70, 0, True))):
        m.add(F.creel(P, 1.0, .32, i, lie=l), (x, y, z), i*.4)
    return m


def dense(q):
    q = np.array(q, float)
    t = np.linspace(0, len(q)-1, 4*len(q)-3)
    return np.column_stack([np.interp(t, np.arange(len(q)), q[:, k]) for k in (0, 1)])


def tower(P):
    """The cone, the stair that winds round it, a railed stand near its top, and rings to moor by when the river is up to them."""
    m = W.round_(P, **TOWER, doors=(0.,), windows=((2.4, 2.4), (-1.6, 4.3), (1.2, 5.4)), age=.30, seed=5, hoops=5)
    T = W.Turn(TOWER["r"], TOWER["h"], "cone")
    rad = lambda z: T.radius(z)+.24
    zt = 6.2
    st, a = F.round_stair(P, 4.4, .92, zt, .55, 3.9, 3, radius=rad, inside=False)
    m.add(st)
    r = T.radius(zt)
    n = 14
    A_ = np.linspace(a, a+4.2, n+1)
    for i, (p, q) in enumerate(zip(A_, A_[1:])):            # the stand
        c = (p+q)/2
        w = 1.15
        craft.member(m, W.spin(c)*(r+.10)+Z*(zt-.04), W.spin(c)*(r+.1+w)+Z*(zt-.04), 2*(r+.6)*math.sin((q-p)/2)*1.12, .07, P.wood, f"board{i % 4}", seed=i, col=.9)
        m.solid(W.spin(c)*(r+.1+w/2)+Z*(zt-.08), (2*(r+1.2)*math.sin((q-p)/2), w, .14), c+TAU/4)
        works.pole(m, W.spin(p)*(T.radius(zt-1.3)+.02)+Z*(zt-1.3), W.spin(p)*(r+w-.08)+Z*(zt-.10), .05, P.wood, seed=i, sides=6)
        works.pole(m, W.spin(p)*(r+w)+Z*(zt-.2), W.spin(p)*(r+w)+Z*(zt+1.02), .04, P.wood, seed=i+30, sides=6)
        for h in (.95, .5):
            works.pole(m, W.spin(p)*(r+w)+Z*(zt+h), W.spin(q)*(r+w)+Z*(zt+h), .030, P.wood, seed=i+60, sides=5, caps=(False, False))
    for i, a_ in enumerate((-.62, 5.0, 5.6)):               # mooring rings of bent withy, a man's height up
        p = T.at(a_, T.height(1.55), .26)
        x = np.array([-math.sin(a_), math.cos(a_), 0])
        craft.rope(m, [p+x*.17*math.cos(q)+Z*(.17*math.sin(q)-.1) for q in np.linspace(0, TAU, 15)], .030, P.fibre, sides=6, tail=False)
    return m


def platform(P, R):
    """A round floor of canes on eight legs, its foot in the ford."""
    m = mesh.Mesh()
    n = 24
    for s, k in ((1, .8), (-1, .35)):
        z = -.02 if s > 0 else -.16
        cover.skin(m, lambda u, t: np.array([(2*u-1)*math.sqrt(max(0, R*R-((2*t-1)*R)**2)), (2*t-1)*R, z]), P.fibre, "reed", (0, 0, s), wide=1.5, high=.19, col=P.age(.4)*k, seed=3)
    cover.bundle(m, [W.spin(a)*R-Z*.10 for a in np.linspace(0, TAU, n+1)], .15, P.fibre, tie=.7, sides=7, col=P.age(.3), rope=.018)
    disc = [W.spin(a)*R-Z*.02 for a in np.linspace(0, TAU, 16, endpoint=False)]
    m.hull(np.array([*disc, *[p-Z*.25 for p in disc]]))
    m.add(W.stakes(P, [W.spin(a)*(R-.35) for a in np.linspace(0, TAU, 16, endpoint=False)], -3.4, -.24, .10, .13, 2.6, 4, tide=-.95))
    for i in range(3):
        a = i*TAU/6
        works.pole(m, W.spin(a)*(R-.1)-Z*.26, -W.spin(a)*(R-.1)-Z*.26, .09, P.wood, seed=i, sides=7)
    return m


def steps(P, h):
    m = mesh.Mesh()
    n = max(2, round(h/.2)+1)
    for i in range(n):
        x, z = .15+.30*i, .55+h*(1-(i+1)/(n+.0))
        craft.member(m, (x, -.7, z-.03), (x, .7, z-.03), .30, .07, P.wood, f"board{i % 4}", seed=i, col=.9)
        m.solid((x, 0, z-.12), (.32, 1.4, .26))
    for y in (-.6, .6):
        works.pole(m, (0, y, .5+h), (.30*n+.1, y, .38), .06, P.wood, seed=int(y*5))
    return m


def skirt(P, r, z1, z0):
    m = mesh.Mesh()
    S = lambda u, t: W.spin(u*TAU)*(r+.06-.10*t+.22*(1-t)**2)+Z*(z0+(z1-z0)*t)
    g = np.random.default_rng(4)
    q = [(float(u), float(z)) for u, z in zip(g.uniform(0, TAU, 60), g.normal(.12, .10, 60))]
    [TH.lock(m, P, W.spin(u+d)*(r+.12)+Z*z, W.spin(u+TAU/4), W.spin(u), .05, .10+.25*float(g.random()), TH.WEED*float(g.uniform(.5, 1.1)), g) for u, z in q for d in (-.03, 0, .03)]
    cover.scales(m, S, P.skin, size=.52, seed=5, out=lambda u, t: W.spin(u*TAU)+Z*.1, col=(.70, .78, .70), under=.26)
    for i in range(12):                                     # close stakes round its foot
        a = i*TAU/12+.1
        works.pole(m, W.spin(a)*(r+.42)+Z*(z0-.4), W.spin(a)*(r+.24)+Z*(z1-.05*(i % 3)), .075, P.wood, seed=i, sides=6, tide=.1)
        a0, a1 = i*TAU/12, (i+1)*TAU/12
        m.hull(np.array([W.spin(q)*(r+d)+Z*z for q in (a0, a1) for z in (z0, z1-.05) for d in (-.12, .12)]))
    return m


def broken(P):
    """The same dome at another state: ribs and hoops to the top, shell only at the foot."""
    m = mesh.Mesh()
    T = W.Turn(2.6, 4.4, "dome")
    S, out = T.surface(0, TAU, 0, .30)
    cover.skin(m, lambda u, t: S(u, t*(.72+.28*math.sin(u*TAU*2+1)*math.sin(u*TAU*5))), P.fibre, "mat", out, wide=.5, high=.3, col=P.age(.8)*.30, both=True)
    g = np.random.default_rng(21)                           # great shells among the small, some turned, some broken off short; and what grows in the wet between them
    edge = lambda a_: T.height(1.42)*(.72+.28*math.sin(a_*2+1)*math.sin(a_*5))
    for j in range(7):                                      # course over course from the foot up, each shell set by hand: its own size, lean and colour
        z_ = .16+.19*j
        k_ = round(TAU*T.radius(z_)/.265)
        for i in range(k_):
            a_ = TAU*(i+.5*(j % 2)+g.uniform(-.14, .14))/k_
            t_ = T.height(z_+g.uniform(-.03, .03))
            if t_ > edge(a_): continue
            TH.valve(m, P, T.at(a_, t_, .07+.02*g.random()), T.out(a_, t_)+np.array([0, 0, .12]), (T.at(a_, max(.0, t_-.03))-T.at(a_, t_))+W.spin(a_+TAU/4)*g.uniform(-.06, .06), g.uniform(.085, .118), i*9+j, np.array((.86, .76, .66))*g.uniform(.45, 1.05), steps=11, back=False)
    for i in range(28):                                     # shell grown on the ring, and weed in it
        q_, e_ = i*TAU/28+g.uniform(-.06, .06), g.uniform(-.3, .9)
        TH.barnacles(m, P, W.spin(q_)*(2.78+.17*math.cos(e_))+Z*(.38+.17*math.sin(e_)), W.spin(q_)*math.cos(e_)+Z*math.sin(e_), 13, .12, i, (.010, .028))
    TH.moss_on(m, P, [W.spin(q)*2.95+Z*.44 for q in np.linspace(0, TAU, 30)], 44, 4, (.10, .30))
    TH.moss_on(m, P, [T.at(q, T.height(1.0+.6*math.sin(q*4)), .26) for q in np.linspace(0, TAU, 40)], 26, 8, (.10, .30))
    for i in range(10):
        a = i*TAU/10
        W.rib(m, P, [T.at(a, t*.985, .19-.15*t) for t in np.linspace(0, 1, 11)], .075, "pole", i, .6)
    for z, a1 in ((.40, TAU), (.62, TAU), (.82, TAU)):
        cover.bundle(m, [T.at(a, T.height(z*4.4), .19-.15*T.height(z*4.4)) for a in np.linspace(.2, .2+a1, 19)], .045, P.fibre, tie=.6, sides=5, col=P.age(.6), rope=.012)
    cover.bundle(m, [W.spin(a)*2.78+Z*.38 for a in np.linspace(0, TAU, 25)], .17, P.fibre, tie=.7, sides=7, col=P.age(.5), rope=.018)
    m2 = mesh.Mesh().add(m, (0, 0, -.35))
    for i in range(10):
        a0, a1 = i*TAU/10, (i+1)*TAU/10
        m2.hull(np.array([W.spin(q)*(2.6+d)+Z*z for q in (a0, a1) for z in (-.5, .7) for d in (-.12, .1)]))
        works.pole(m2, W.spin(a0)*2.62-Z*3.2, W.spin(a0)*2.55-Z*.1, .08, P.wood, seed=i, sides=6)
    return m2


# ---------------------------------------------------------------------------------------------- rooms
def tower_hall():
    R, H = TOWER["r"], TOWER["h"]
    m, ends = W.round_inside(P, **TOWER, doors=(-TAU/4,), windows=((2.4-TAU/4, 2.4), (-1.6-TAU/4, 4.3), (1.2-TAU/4, 5.4)), age=.95, seed=5, hoops=5, bays=12, floor="mat", flood=1.25)
    T = W.Turn(R-.24, H-.24, "cone")
    r = Room("TowerHall", "The straw tower", m, (2.7, 2.7), 8.0, "the five families of the rice fields", "hall", "five families keep their seed rice here, and live on its shelves when the river is up", "tower-and-shell")
    r.door("straw-tower", *ends[0], "LeafMat", "out to the silt")
    r.add(F.hearth(P, .70, 5), (0, 0, 0), .4)
    r.fires.append(dict(id="hearth", kind="hearth", at=[0, 0, .22], width=.88, light=True, fixture="built in"))
    z1, z2 = 2.30, 5.1
    s1, a1 = F.round_stair(P, 3.7, .98, z1, -1.02, 1.75, 2, radius=lambda z: T.radius(z+1.75)-.08)          # a pace clear of the wall, which leans in over whoever climbs
    m.add(s1)
    m.add(F.ring_shelf(P, T.radius(z1), z1, 1.55, a1+.02, a1+.52, 4, posts=True, rail=0, bays=1))
    m.add(F.ring_shelf(P, T.radius(z1), z1, 1.55, a1+.52, a1+4.25, 5, posts=True, rail=.9, bays=7))
    # the stair's head: a landing of boards out over the floor, where one stands clear of the straw that leans in
    ri, ro, L0, L1 = T.radius(z1)-2.35, T.radius(z1)-1.30, a1-.06, a1+.50
    from shapely import Polygon
    from lite import cover
    cover.boards_over(m, Polygon([(W.spin(a)*q)[:2] for q, A_ in ((ri, np.linspace(L0, L1, 6)), (ro, np.linspace(L1, L0, 6))) for a in A_]), tuple(W.spin((L0+L1)/2+TAU/4)[:2]), z1+.01, P.wood, w=.22, seed=6)
    m.hull(np.array([W.spin(a)*q+Z*(z1-e) for a in np.linspace(L0, L1, 4) for q in (ri, ro) for e in (0, .10)]))
    for a in (L0+.06, L1-.04):
        works.pole(m, W.spin(a)*(ri-.06)+Z*(z1-.10), W.spin(a)*(ro+.5)+Z*(z1-.10), .052, P.wood, seed=int(a*9), sides=7)
    for a in (L1-.02,):
        works.pole(m, W.spin(a)*(ri+.06), W.spin(a)*(ri+.06)+Z*(z1+.98), .050, P.wood, seed=8, sides=7)
        m.solid(W.spin(a)*(ri+.06)+Z*(z1+.9)/2, (.12, .12, z1+.9))
        craft.bind(m, W.spin(a)*(ri+.06)+Z*(z1-.10), Z, .055, 4, P.fibre, .013)
    for h_ in (.45, .88):
        craft.rope(m, craft.sag(W.spin(L1-.02)*(ri+.06)+Z*(z1+h_), W.spin(a1+.52)*(T.radius(z1)-1.55)+Z*(z1+h_), .02, 4), .016, P.fibre, sides=4, tail=False)
    # A tie under each new course of thatch. The worn lower ends fan over it.
    for j,z in enumerate((.75,1.32,1.96,2.63,3.16,3.82,4.38,5.05,5.86,6.65,7.4)):
        gap = .29 if z<2.5 else 0.
        path = [T.at(a,T.height(z+.035*math.sin(5*a+j)),-.046)
                for a in np.linspace(-TAU/4+gap,3*TAU/4-gap,55)]
        craft.rope(m,path,.022,P.fibre,sides=5,tail=False,col=.72)
        if j in (2,3,4,5,6,7,9):
            A.tufts(m,P,path,[-W.spin(a) for a in np.linspace(-TAU/4,3*TAU/4,55)],
                    .16,(.13,.34),j+21,10,(.57,.41,.23),.015)
    a2 = a1+4.25                                            # the high ring holds seed rice alone: under this roof nobody could stand on it, so no stair goes up
    m.add(F.ring_shelf(P, T.radius(z2), z2, .95, a2+.02, a2+4.3, 7, posts=False, rail=.45, bays=7, brace=.42))
    for dz in (-.11,-.04):
        craft.rope(m,[W.spin(q)*(T.radius(z2)-.95)+Z*(z2+dz)
                      for q in np.linspace(a2+.02,a2+4.3,36)],.045,P.fibre,sides=7,tail=False)
    for i in range(5):                                      # one shelf's length to each family
        a = a1+.86+i*.58 if i < 4 else a1+3.72
        r.add(F.berth(P, 1.45, .70, .16, i), W.spin(a)*(T.radius(z1)-.62)+Z*z1, a-TAU/4, id=f"shelf-bed{i+1}")
    for i in range(5):
        r.bed(f"shelf-bed{i+1}", P, ("red", "teal", "bark", "ochre", "teal")[i], 1.45, .70, .16, 3+i, long=.62, over=.15)
    g = np.random.default_rng(17)
    under = lambda a, z, d: W.spin(a)*(T.radius(z)-d)+Z*z
    for i in range(6):                                      # over each family's part hangs its token, and what it dries for the flood
        a = a1+.25+i*.66
        if abs(math.remainder(a+TAU/4+.2, TAU)) < 1.0:      # not in the face of whoever comes in
            continue
        m.add(L_.pegs(P, .9, (("shell", "coil"), ("bag", "shell"), ("shell", "gourd"), ("net", "shell"), ("shell", "red"), ("teal", "shell"))[i], i), under(a, z1-.55, 1.02), a-TAU/4)
        r.hold(*[under(a, z1-.55, 1.02)+W.spin(a+TAU/4)*e_-Z*0 for e_ in (-.36, .36)])          # its rail hangs from the gallery's edge by two cords
        if i > 1:                                           # none where one steps off the stair
            L_.line(m, P, under(a-.24, z1+2.02, .50), under(a+.26, z1+2.02, .50), ("herb", "fish", "herb", "both", "herb", "fish")[i], 7+i)
    for i, (a_, z) in enumerate(((.9, 5.75), (2.0, 5.0), (3.1, 4.7), (4.3, 5.0), (5.4, 4.7))):          # seed rice in the ear, by the sheaf
        p = under(a_, z, .75)
        craft.rope(m, [p+Z*.5, p], .010, P.fibre, sides=4)
        r.hold(p+Z*.5)
        TH.hang(m, "HungRice", p, float(i))
    for i, (a_, z, k_) in enumerate(((a1+.9, 3.55, "Coils"), (a1+1.55, 3.75, "Netting"), (a1+2.3, 3.6, "Mats"), (a1+2.95, 3.8, "Coils"), (a1+3.6, 3.7, "Netting"), (a1-1.0, 3.35, "Mats"), (a1-1.55, 2.6, "Coils"))):          # the wall over the gallery and the stair carries what each family owns
        r.dress(k_, *L_.wall(T, a_, z, .18))
    for i, (a0_, a9_, z, k_) in enumerate(((a1+.7, a1+1.5, 4.35, "herb"), (a1+1.7, a1+2.5, 4.45, "both"), (a1+2.7, a1+3.5, 4.35, "fish"), (a1-1.5, a1-.6, 4.3, "herb"))):
        L_.line(m, P, under(a0_, z, .30), under(a9_, z, .30), k_, 21+i)
    L_.swag(m, P, under(1.75, 4.95, .55), under(2.45, 4.95, .55), .45, .5, 5, on=.5)          # over the beds, never over a stair's head
    fr_ = mesh.Mesh()                                       # the gallery's mat hangs its ends over the edge, and shells hang under it
    A_ = np.linspace(a1+.54, a1+4.2, 26)
    A.tufts(fr_, P, [W.spin(a_)*(T.radius(z1)-1.58)+Z*(z1-.10) for a_ in A_], [-W.spin(a_) for a_ in A_], .17, (.16, .34), 4, 14, (.74, .58, .36), .05)
    r.apart("GalleryFringe", lambda: fr_, (0, 0, 0))
    for i, a_ in enumerate((a1+1.05, a1+1.85, a1+2.55)):
        m.add(F.strings(P, 4, .9, .6, 30+i, "shell" if i % 2 else "bone"), W.spin(a_)*(T.radius(z1)-1.50)+Z*(z1-.18), a_-TAU/4)
    boat_, p0 = A.boat(P, 2.5, .56, 5, age=.45), np.array([-1.15, 1.15, 3.95])
    # Replaceable wear runners and paired bale ties under a suspended punt.
    for side in (-1,1):
        for j in range(3):
            y = side*(.065+.074*j)
            run = [np.array([x,y*(1-.27*abs(x)**3),-.125+.083*x*x+.018*(j==2)])
                   for x in np.linspace(-.93,.93,11)]
            cover.bundle(boat_,run,.042,P.fibre,tie=.55,sides=6,row="reed",
                         seed=17+j,col=P.age(.28+j*.12),rope=0)
    # A tight turn bears on the outermost reed at every change of direction.
    # Slice the complete punt, runners included, before adding any cord.
    from shapely import MultiPoint
    tri = np.concatenate([part[0] for part in boat_.merged().values()])
    start, end = tri.reshape(-1,3), np.roll(tri,1,axis=1).reshape(-1,3)
    for station in np.linspace(-.82,.82,6):
        for x in (station-.019,station+.019):
            hit = (start[:,0] < x) != (end[:,0] < x)
            a, d = start[hit], end[hit]-start[hit]
            yz = a[:,1:] + d[:,1:]*((x-a[:,0])/d[:,0])[:,None]
            rim = MultiPoint(yz).convex_hull.buffer(.015,quad_segs=4)
            craft.rope(boat_,[(x,y,z) for y,z in rim.exterior.coords],
                       .018,P.fibre,sides=6,col=.57,tail=False)
    m.add(boat_, p0, .55)
    for e in (-.95, .95):
        q0 = p0+W.spin(.55)*e
        for s in (-1, 1):
            craft.rope(m, [q0+W.spin(.55+TAU/4)*s*.30+Z*.12, q0+W.spin(.55+TAU/4)*s*.12+Z*1.35], .014, P.fibre, sides=4)
            r.hold(q0+W.spin(.55+TAU/4)*s*.12+Z*1.35)
        n_ = W.spin(.55+TAU/4)                             # a sling under each end, as thick as a thumb, its knot over the rail
        craft.rope(m, [q0+n_*.12+Z*1.35, q0+n_*.30+Z*.34, q0+n_*.36+Z*.10, q0+n_*.24-Z*.10, q0-Z*.16, q0-n_*.24-Z*.10, q0-n_*.36+Z*.10, q0-n_*.30+Z*.34, q0-n_*.12+Z*1.35], .021, P.fibre, sides=6)
        for s in (-1, 1): craft.bind(m, q0+n_*s*.30+Z*.36, n_*-s*.35+Z, .024, 5, P.fibre, .010, 8)
    for i, (a_, z0_) in enumerate(((a1+1.35, 0), (a1+3.0, 0))):          # ladders from the floor to a family's part
        m.add(F.ladder(P, z1), W.spin(a_)*(T.radius(z1)-1.60)+Z*z0_, a_-TAU/4)
    for i, (a_, z) in enumerate(((.15, 5.35), (.45, 5.6), (.80, 5.3), (2.35, 4.4), (2.9, 5.3), (3.5, 4.5), (4.9, 5.3), (5.7, 4.6), (6.1, 5.4))):          # what the marsh gives, drying in armfuls where the smoke goes by
        p = under(a_, z, .62)
        craft.rope(m, [p+W.spin(a_)*.62+Z*.12, p], .009, P.fibre, sides=3, tail=False)
        TH.hang(m, "HungHerb4", p, i*1.3)
    W.mud_foot(m, P, T, .95, 3, gap=(-TAU/4-.36, -TAU/4+.36))
    r.add(F.round_shelf(P, R-.24, .92, 1.62, (.50, .98, 1.46), .40, 4, radius=lambda z: T.radius(z)-.20), id="stores")
    lots_ = [q["id"] for q in r.reserves if q["id"].startswith("stores.")]
    for i, k in enumerate(lots_):
        r.goods("on-"+k.replace(".", "-"), dict(on=k), "stores", ITEMS[("stores", "bowls", "dry", "stores")[i % 4]], "crocks, bowls and dry food, a shelf to a family", "full")
    r.smoke("hearth-smoke", (0, 0, .9))
    for i, (a, n_) in enumerate(((2.10, 5), (2.62, 4), (3.35, 6), (4.0, 4))):
        r.stores(P, a, 3.45, 3+i, n_)
    for i, a in enumerate((a1+1.16, a1+1.75, a1+2.33, a1+3.2)):
        r.stores(P, a, T.radius(z1)-.42, 9+i, 3, z1)
    for i, (q, d, t, w_, d_) in enumerate(((.9, 2.2, .4, 1.5, 1.0), (1.75, 1.5, 2.3, 1.2, .8), (4.4, 2.1, 1.4, 1.5, 1.0))):
        W.torn_mat(m, P, (d*math.cos(q), d*math.sin(q)), t, w_, d_, .020+.004*i, 33+i, (.7, .55, .62)[i])
    for i, (q, n_) in enumerate(()):       # sacks and baskets against the mud under the stair
        r.stores(P, q, 3.45, 21+i*4, n_)
    m.add(L_.rolls(P, 5, 1.5, .11, 6, "mat"), W.spin(.30)*2.75, .30-TAU/4)
    for q, d, a_ in ((1.0, 1.9, .3), (4.1, 1.7, 1.4)):
        r.dress("Rugs", W.spin(q)*d, a_)
    for i, k in enumerate(("Coils", "Netting", "Mats")):
        a_ = a1+(.95, 2.0, 2.75)[i]
        r.dress(k, under(a_, z1-.45, 1.0), a_-TAU/4)
    r.litter(P, 260, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 3.6*math.sqrt(g.uniform(.08, 1))), 6, .5)
    for i, q in enumerate((1.62, 2.38, 3.14)):
        r.add(F.bench(P, 1.7, .46, .40, 4+i, .9), W.spin(q)*1.72, q-TAU/4, id=f"bench{i+1}")
    for i, q in enumerate((3.95, 1.98)):
        r.add(F.low_table(P, 1.4, .62, .42, 5+i), W.spin(q)*(3.18, 3.35)[i], q-TAU/4, id=f"board{i+1}")
    r.goods("bread", dict(on="board1"), "for sale", ITEMS["dry"]+ITEMS["bowls"][:2], "rice cakes, dried fish and crocks of marsh beer", "full")
    r.goods("tools", dict(on="board2"), "tools", ITEMS["cord"], "resin, a tusk to split reed with and a cup", "full")
    for i, (n, q, why) in enumerate((("tied sack", 2.72, "seed rice of the first family"), ("wicker basket", 2.95, "seed rice of the second"), ("deep basket", 3.19, "seed rice of the third"), ("tied sack", 3.43, "seed rice of the fourth"), ("murk jar", 1.45, "water from before the flood"), ("tall jar", -2.75, "marsh beer"), ("lidded basket", 2.42, "blankets"), ("rope coil", -1.08, "the boats' lines, for the rings outside"))):
        r.stand(f"store{i+1}", n, q, why, 3.95, keep=[(0, 0, 1.2)], inner=2.1)
    for i, (a, z) in enumerate(((2.6, 2.35), (4.6, 4.9), (.4, 6.6))):
        r.lamp(F.lamp(P, "rope", .5, i), W.spin(a)*(T.radius(z+.4)-1.25)+Z*(z+.3), i*1., f"lamp{i+1}")
    r.day("window", (1.6, 1.6, 2.4), 5., .7)
    r.day("window-high", (-.6, -1.6, 5.0), 5., .7)
    r.left = [dict(id="floor", at="zone:A", why="boats are carried in here when the water comes up to the door")]
    r.gives = [dict(kind="service", what="a mat by the hearth, rice cakes, and a marsh beer that makes the drinker strong and a little clumsy", new=True), dict(kind="knowledge", what="from the stand outside, one stake in the rice is seen to be out of its row", new=True)]
    return r


def basket_room():
    m, ends = W.round_inside(P, **BASKET, skin="woven", doors=(-TAU/4,), windows=((2.0-TAU/4, 1.6), (-2.0-TAU/4, 1.6), (3.14-TAU/4, 3.4)), age=.22, seed=6, bays=10, floor=None, hoops=4)
    w = (.75, .35)
    A.round_floor(m, P, BASKET["r"]-.24, [w], .3, 6, mat=((-1.15, -.1), .95))
    r = Room("BasketRoom", "The basket hall", m, (2.2, 2.2), 4.4, "a grandmother and her sons", "home", "a fishing family lives over its own trap and goes down to it by a well", "tower-and-shell")
    r.door("basket-hall", *ends[0], "LeafMat", "out to the plank walk")
    for i, q in enumerate((.45, 2.70, 1.62)):
        r.add(F.berth(P, 1.8, .80, .36, i+2), W.spin(q)*(2.52, 2.52, 2.56)[i], q-TAU/4, id=f"bed{i+1}")
    r.add(F.low_table(P, w=.84, h=.36, seed=2, round=True), (-1.15, -.1, 0), 0., id="table")
    r.add(F.hung_shelf(P, 1.1, .30, .95, 2, .42, 3), (-2.05, -1.35, 2.45), 2.15, id="shelf")
    m.add(F.creel(P, 1.0, .32, 4), (1.95, -1.30, 0))
    T = W.Turn(BASKET["r"]-.24, BASKET["h"]-.24, "basket")
    r.bed("bed3", P, "red", 1.8, .80, .36, 4, long=.55)
    for i, t in enumerate(((.50, .36, .24), (.36, .26, .20))):
        r.bed(f"bed{i+1}", P, ("teal", "ochre")[i % 2], 1.8, .80, .36, 7+i, long=.60)
        r.fur(f"bed{i+1}", P, t, i+2, .80, 1.0, h=.354, along=.25, over=.42)
    m.add(L_.smoker(P, 3), W.spin(2.18)*2.45, 2.18-TAU/4)
    r.fires.append(dict(id="smoker-fire", kind="cook", at=r3((W.spin(2.18)*2.45+[0, 0, .16]).tolist()), width=.22, light=True, fixture="built in"))
    r.smoke("smoker", (W.spin(2.18)*2.45+[0, 0, .3]).tolist())
    L_.on_wall(m, P, T, 2.44, 1.80, .94, 1.30, (.62, .44, .28), 3, -.29)
    for i, (a, what) in enumerate(((3.66, ("gourd", "coil", "bag")), (3.22, ("coil", "net", "shell")))):
        m.add(L_.pegs(P, 1.2 if len(what) == 3 else .8, what, i), *L_.wall(T, a, 1.78, .20))
    m.add(L_.pegs(P, 1.1, ("shell", "gourd", "teeth"), 12), *L_.wall(T, 1.91, 2.28, .20))
    L_.across(m, P, T, 1.9, 1.2, 2.75, "herb", 5, .42)
    r.dress("Jars", *L_.wall(T, 1.07, .0, .12))
    for i, a in enumerate(()):              # the long cane shafts of their gaffs, heads stored elsewhere
        works.pole(m, W.spin(a)*2.62+Z*.02, T.at(a+.02, T.height(2.25), -.22), .018, P.wood, seed=i, sides=5)
    r.stores(P, 3.20, 2.62, 2, 4)
    # Keep the repair basket at the door, apart from the smoking rack.
    r.stores(P, -1.02, 2.52, 6, 2)
    runner = mesh.Mesh()
    W.round_mat(runner, P, .63, .017, .54, 17)
    m.add(runner, (.10, 1.60, .0), .72)
    r.litter(P, 95, lambda g: (lambda a, d: None if math.hypot(d*math.cos(a)-w[0], d*math.sin(a)-w[1]) < .85 else (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 2.8*math.sqrt(g.uniform(.05, 1))), 6, .5)
    r.glow("well-glow", [*w, -.55], (.30, .95, .62), 1.6, .3, "the day that comes up through the ford")
    L_.swag(m, P, T.at(.60, T.height(3.25), -.30), T.at(1.28, T.height(3.05), -.30), .40, .5, 6, on=.34)          # the casting net, hung where the heat of the smoker reaches it
    L_.across(m, P, T, 3.75, 2.95, 2.75, "both", 9, .42)
    b_, a_ = L_.wall(T, 1.06, 1.95, .24)
    r.add(F.hung_shelf(P, 1.0, .28, .85, 2, .40, 8), (b_[0], b_[1], 2.30), a_, id="shelf2")
    r.goods("shelf2-0", dict(on="shelf2.tier0"), "household", ITEMS["bowls"], "bowls for whoever eats there", "full")
    r.goods("shelf2-1", dict(on="shelf2.tier1"), "stores", ITEMS["dry"], "dried fish, rice, a crock of oil", "full")
    r.waters.append(dict(id="ford", at=[*w, -.62], radius=A.WELL, colour=[.10, .40, .32], what="river water, a crocodile's length down"))
    r.lamp(F.lamp(P, "rope", 1.3, 3), (-1.15, .55, 4.2), 0., "lamp1")
    r.lamp(F.lamp(P, "rope", .5, 4), (1.45, .25, 3.35), 0., "lamp2")
    r.day("window-a", (2.2, 1.0, 1.7), 4.5, .7)
    r.day("window-b", (-2.2, 1.0, 1.7), 4.5, .7)
    r.goods("supper", dict(on="table"), "kitchen", ITEMS["fish"][1:]+ITEMS["bowls"][:2], "a red snapper on its side, a knife, a bowl", "full")
    r.goods("shelf0", dict(on="shelf.tier0"), "for sale", ITEMS["trade"], "river herbs in bottles for a buyer", "full")
    r.goods("shelf1", dict(on="shelf.tier1"), "household", ITEMS["home"], "a flute, a toy turtle, a shell", "full")
    for i, (n, q, why) in enumerate((("murk jar", 3.28, "drinking water"), ("fish basket", 3.68, "the day's catch"), ("tied sack", 4.02, "salt"), ("wicker basket", -.10, "fish skins, for boots"), ("small lidded basket", -.38, "hooks and gut"), ("rope coil", 1.03, "the trap's lines"))):
        r.stand(f"store{i+1}", n, q, why, 2.88, keep=[(*w, .95), (-1.15, -.1, .7)], inner=1.7)
    r.left = [dict(id="floor", at="zone:A", why="they climb out of the well here with a full creel")]
    r.gives = [dict(kind="service", what="quiet boots of fish skin, and the grandmother teaches how to go unheard", new=True)]
    return r


def shell_room():
    m, ends = W.round_inside(P, **SHELL, skin="shell", doors=(-TAU/4,), windows=((2.3-TAU/4, 1.7), (-2.3-TAU/4, 1.7)), age=.15, seed=2, bays=9, floor=None, hoops=3)
    R, w = SHELL["r"]-.24, 1.45
    m.add(F.ledge(P, R, w, 0., 3))
    # what is under the ledge: the wall going down, and the bed with its clams in rows
    m.lathe(P.earth, (0, 0, 0), [(R*.98, -2.7), (R*1.02, -1.4), (R*1.02, -.12)], n=42, col=(.34, .49, .35))
    low = m.parts[P.earth][-1]
    m.parts[P.earth][-1] = tuple(q[:, ::-1]*(-1 if j == 3 else 1) for j, q in enumerate(low))
    n = 16                                                  # its bed, with the light that the ripples throw on it
    X, Y = np.meshgrid(np.linspace(-R, R, n+1), np.linspace(-R, R, n+1))
    k = np.abs(np.sin(X*3.1+1.3*np.sin(Y*2.3))+np.sin(Y*3.7+1.1*np.sin(X*2.9)))
    m.grid(P.earth, np.stack([X, Y, -2.65+.05*np.sin(X*2)*np.sin(Y*3)], -1), np.stack([X/3, Y/3], -1), (.45+1.3*np.exp(-(k/.22)**2))[..., None]*np.array([.12, .74, .56]), True)
    m.solid((0, 0, -2.85), (2*R, 2*R, .4))
    g = np.random.default_rng(4)
    for y in (-.85, -.3, .25, .8):
        for x in np.arange(-1.0, 1.01, .30):
            if math.hypot(x, y) < 1.35:
                k, a = g.uniform(.10, .15), g.uniform(0, TAU)
                for s in (-1, 1):                           # a clam: two shells, a little open
                    m.lathe(P.skin.mat, (x+.03*s, y, -2.64), [(k, 0), (k*.75, k*.5), (.01, k*.7)], n=6, col=(.62, .66, .60), squash=.7, phase=a)
    r = Room("ShellRoom", "A jeweller's dome", m, (2.3, 2.3), 3.8, "the eldest jeweller", "shop", "a jeweller cuts pearl on a dry ledge round open water, over her own clams", "tower-and-shell")
    r.door("shell-dome", *ends[0], "LeafMat", "out to the plank")
    T = W.Turn(R, SHELL["h"]-.24, "dome")
    import dress
    dress.DRESS["PearlBand"] = lambda P: L_.pearled(mesh.Mesh(), P, W.Turn(R, SHELL["h"]-.24, "dome"), 1.04, 1.26, 5, n=66)
    dress.DRESS["PearlBandB"] = lambda P: L_.pearled(mesh.Mesh(), P, W.Turn(R, SHELL["h"]-.24, "dome"), 1.04, 1.26, 9, n=54, clay=False)
    TH.hang(m, "DressPearlBand", (0, 0, 0), 0.), TH.hang(m, "DressPearlBandB", (0, 0, 0), 0.)
    for i, a_ in enumerate((2.62, .74)):                    # what is strung and waits for a buyer, over each bench
        p_, t_ = L_.wall(T, a_, 1.50, .10)
        for s in (-1,1):
            start = p_+spin(t_) @ np.array([.38*s,.015,0])
            works.pole(m,start-W.spin(a_)*.035,start+W.spin(a_)*.21,.024,P.wood,seed=i)
        r.apart(f"Pearls{i}", lambda i=i: L_.strands(P, 5, .85, 3+i), p_, t_)
    for i, (q, y_, w_, d_) in enumerate(((2.45, .3, 1.2, .8), (1.15, 1.2, 1.0, .7), (3.75, .9, 1.1, .7), (-.35, .2, .9, .7))):
        W.torn_mat(m, P, W.spin(q)[:2]*(R-.85), q+y_, w_, d_, .014+.002*i, 71+i, (.85, .65, .75, .6)[i])
    for i, (q, t_, w_, d_) in enumerate(((2.95, .5, 1.1, .7), (.35, 1.9, 1.0, .7))):
        W.torn_mat(m, P, W.spin(q)[:2]*(R-.95), q+t_, w_, d_, .024, 51+i, (.8, .6)[i])
    for i in range(26):                                     # the pool's own wall: stakes driven side by side into the clay with withies through them, open on the lagoon's side for whoever swims in
        q_ = -1.05+i*(TAU-1.0)/25
        works.pole(m, W.spin(q_)*(w+.16)-Z*2.66, W.spin(q_)*(w+.13)-Z*.14, .052+.012*math.sin(i*2.), P.wood, seed=i, sides=6, col=np.array((.32, .31, .21))*(.64+.35*math.sin(i*3.71)))
    for j in range(11):
        A_ = np.linspace(-1.08, TAU-2.02, 40)
        TH.rod(m, P, [W.spin(a_)*(w+.15+.055*(-1)**(k_+j))-Z*(.30+.21*j+.02*math.sin(a_*3+j)) for k_, a_ in enumerate(A_)], .030, np.array((.22, .27, .16))*(.75+.3*(j % 3)/2), sides=3)
    # The tide stains the stake heads and collects weed along the lower binding.
    rim = [W.spin(q)*(w+.025)-Z*.08 for q in np.linspace(-1.08,TAU-2.02,55)]
    growth = mesh.Mesh()
    TH.moss_on(growth,P,rim,46,42,(.11,.36),(.09,.20),.87)
    for i in range(18):
        q_ = -.96+i*.30
        for z_ in (.08, .30): TH.lock(growth, P, W.spin(q_+z_*.2)*(w+.10)-Z*z_, W.spin(q_+TAU/4), -W.spin(q_), .12, .55, TH.WEED*float(g.uniform(.7, 1.5)), g)
    r.apart("Tideweed", lambda: growth, (0,0,0))
    for i, (a, k) in enumerate(((.6, 2), (1.3, 2))):
        r.dress("Clams", W.spin(a)*(w-.14)+Z*-.16, a)
    r.dress("Shells", *L_.wall(T, 3.18, .02, .10)), r.dress("Shells", *L_.wall(T, .20, .02, .10))
    for z_, n_, s_ in ((-.16, 7, 3),):          # what grows on the wall of the pool
        TH.moss_on(m, P, [W.spin(q)*R*1.005+Z*z_ for q in np.linspace(0, TAU, 30)], n_, s_, (.25, .70), (.30, .70), 1.3)
    for i, (a, what) in enumerate(((1.06, ("shell", "shell", "shell")), (2.32, ("shell", "bag", "coil")), (.15, ("shell", "net")))):
        p_, a_ = L_.wall(T, a, 1.86, .20)
        r.apart(f"Pegs{i}", lambda what=what, i=i: L_.pegs(P, 1.0 if len(what) == 3 else .7, what, 3+i), p_, a_)
    for i, (a, z) in enumerate(((1.18, 2.7),)):
        r.apart("Catch", lambda i=i: F.catch(P, .30+.1*(i % 2), 3+i), T.at(a, T.height(z), -.42), a)
        p_, q_ = np.asarray(T.at(a, T.height(z), -.42), float), np.asarray(T.at(a, T.height(z+.16), .03), float)
        craft.rope(m, [p_-Z*.06, p_+Z*.02, (p_+q_)/2+Z*.05, q_], .016, P.fibre, sides=5)          # made fast to the wall behind it
    r.stores(P, 3.62, 2.62, 2, 3)
    r.dress("Netting", *L_.wall(T, 1.72, 2.25, .06)), r.dress("Coils", *L_.wall(T, 3.05, 1.72, .16)), r.dress("Baskets", *L_.wall(T, 1.02, .02, .10))
    ladder = L_.rope_ladder(P,2.0)
    for x in (-.18,.18):
        works.pole(ladder,(x,.29,-.15),(x,.29,.19),.036,P.wood,seed=3,sides=7)
        craft.rope(ladder,[(x,0,.092),(x,.035,.12),(x,.17,.088),(x,.29,.067)],.018,P.fibre,sides=6,tail=False)
        craft.bind(ladder,np.array([x,.29,.065]),Z,.039,4,P.fibre,.013,sides=6)
    m.add(ladder, W.spin(2.02)*(w-.10)+Z*.06, 2.02-TAU/4)
    for i, (a_, k_) in enumerate(((2.86, 'shell'), (.55, 'shell'))):          # waste and wet shell in baskets under the benches
        r.dress("WetShell", W.spin(a_)*(R-.46), i*2.)
    r.litter(P, 6, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), g.uniform(1.7, R-.1)), 6, .4)
    for i, a in enumerate((.9, 3.6)):
        r.glow(f"pool-glow{i}", W.spin(a)*.7-Z*.35, (.30, .95, .74), 3.6, 1., "the lagoon's own light, thrown up on the wall")
    r.waters.append(dict(id="lagoon", at=[0, 0, -.92], radius=R, colour=[.10, .52, .41], what="the lagoon, clear and lit by the lamps, open under the wall to a swimmer"))
    m.add(F.ladder(P, 2.3, .46, .13, .35), W.spin(.0)*(w-.02)-Z*2.3, TAU/4)
    for i, (q, l) in enumerate(((2.75, 1.5), (.62, 1.5))):
        r.add(F.low_table(P, l, .56, .66, 3+i), W.spin(q)*(R-.52), q-TAU/4, id=f"bench{i+1}")
    r.add(F.berth(P, 1.8, .74, .34, 6), W.spin(1.68)*(R-.62), 1.68-TAU/4, id="bed")
    r.bed("bed", P, "teal", 1.8, .74, .34, 6, long=.55)
    m.add(F.strings(P, 7, 1.4, 1.8, 6, "shell"), (0, .2, 3.35), .4)
    r.hold(*[np.array([0, .2, 3.37])+spin(.4) @ np.array([x, 0, 0]) for x in (-.8, .8)])
    r.lamp(F.lamp(P, "rope", 1.2, 3), (0, 0, 3.9), 0., "lamp1")
    r.lamp(F.lamp(P, "rope", .4, 4), W.spin(2.75)*1.9+Z*2.55, 0., "lamp2")
    r.day("window-a", (2.0, 1.2, 1.7), 4.5, .7)
    r.day("window-b", (-2.0, 1.2, 1.7), 4.5, .7)
    r.goods("pearls", dict(on="bench1"), "for sale", ITEMS["pearl"], "a bowl of pearl shell, clams to open, a small knife", "full")
    r.goods("work", dict(on="bench2"), "tools", ITEMS["curios"][:3]+ITEMS["cord"][1:3], "a turtle shell she is cutting, a cup, teeth for a clasp", "full")
    for i, (n, q, why) in enumerate((("fish basket", 3.52, "clams, wet"), ("murk jar", -.95, "clean water for the drill"), ("small wide basket", -.42, "waste shell for the wall"), ("small lidded basket", 3.90, "cord"))):
        r.stand(f"store{i+1}", n, q, why, 3.1, inner=1.75)
    r.zones = [dict(zone="A", lo=[-2.6, -2.6, 0.], hi=[2.6, 2.6, 3.4], floor=20., headroom=3.)]
    r.left = [dict(id="water", at="zone:A", why="the middle of the room is the lagoon: she comes in by it")]
    r.gives = [dict(kind="service", what="rings and collars of river pearl, a few enchanted for divers", new=True)]
    r.people = [dict(who="the eldest jeweller", at="bench1", side="front", does="drills pearl")]
    return r
