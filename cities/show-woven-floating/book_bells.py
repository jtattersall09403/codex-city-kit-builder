"""Painted reed towers on rafts, a hall built of dead riders' rafts, and rooms of books in clay bells under the lake. The Agaceph."""
import math

import numpy as np

import afloat as A
import bells as B
import fittings as F
import lived as L_
import things as TH
import paint as PT
import woven as W
from items import ITEMS, TITLES
from lite import cover, craft, works
from place import Room, Scene, Yard, islets, r3, spin
from stock import AGA as P

TAU, RAFT = math.tau, A.RAFT
TOWER = dict(r=2.45, h=8.6, kind="quill")
CONE = dict(r=4.6, h=9.2, kind="cone")
BELL = dict(r=2.5, h=3.2)


def shore(x, y):
    return -8.6+.35*np.sin(x*.16)*np.sin(y*.13)+np.clip((np.hypot(x, y)-40)*.30, 0, 9.4)


def ring(r, h, z=0.):
    return [spin(a) @ np.array([r, 0, z]) for a in np.linspace(0, TAU, h, endpoint=False)]


def build():
    sc = Scene("book-bells", (200, 0), shore=shore)
    sc.put("LeafPaint", W.leaf(P, seed=2), (0, 0, -99), 0., "a painted door", sig="DOOR")
    sc.put("LeafHatch", A.cap(P, seed=3), (0, 0, -99), 0., "a hatch of woven cane", sig="DOOR")
    sc.refs.clear()
    # ---- the reading tower, its raft and its bell
    t = np.array([-7.5, -3.5, 0])
    look = -1.15
    sc.put("RaftRound", A.raft(P, 8.2, 8.2, round=True, floor="boards", seed=1), t, 0., "a round raft of bound reed", big=True)
    sc.put("TowerRead", W.round_(P, **TOWER, skin="painted", planes="sails", doors=(0.,), windows=((1.9, 2.0), (-1.9, 2.0), (.0, 5.2), (2.2, 5.6)), age=.15, seed=3, lean=.7, way=1.2), t+[0, 0, RAFT], look, "a reader's tower of painted hide on bent poles", big=True)
    torn = mesh_()                                          # hides nobody has painted, tied over a tear
    for i, (a_, z_, w_, l_) in enumerate(((1.28, 1.15, .62, 1.0), (-1.30, 1.2, .66, 1.1), (-2.55, 1.05, .6, .95))):
        T_ = W.Turn(TOWER["r"], TOWER["h"], "quill", .7, 1.2)
        R_ = T_.radius(z_)
        L_.pelt(torn, P, lambda x, y, a_=a_, z_=z_, R_=R_: T_.at(a_+x/R_, T_.height(z_+y), .045+.02*math.sin(x*9+y*7)), w_*1.35, l_*1.2, (1.25, 1.08, .86), 5+i, lambda x, y, a_=a_, z_=z_, R_=R_: T_.out(a_+x/R_, T_.height(z_+y)), fur=False)
    for z_ in (1.9, 4.1, 6.3):                              # hoops of cane that hold the hides down to the poles
        T_ = W.Turn(TOWER["r"], TOWER["h"], "quill", .7, 1.2)
        A_ = np.linspace(.42, TAU-.42, 28) if z_ < 2.5 else np.linspace(0, TAU, 31)
        cover.bundle(torn, [T_.at(a_, T_.height(z_+.04*math.sin(a_*4)), .075) for a_ in A_], .030, P.fibre, tie=.5, sides=6, seed=int(z_*3), row="reed", col=P.age(.3)*.95, rope=.009)
    sc.put("TowerPatch", torn, t+[0, 0, RAFT], look, "pale hides tied over the tower's tears", big=True)
    at, _ = W.door_at(TOWER["r"], TOWER["h"], "quill", 0., skin="painted")
    sc.door("read-tower", type("q", (), dict(id="TowerRoom")), spin(look) @ at+t+[0, 0, RAFT], look, "LeafPaint", "TowerRead", "the reader's door")
    sc.put("BellRead", B.bell(P, **BELL, seed=1), t+[.3, .3, -1.9], 0., "a clay bell full of air, hung under the raft", big=True)
    sc.put("Tethers", B.tether(P, (0, 0, .2), (.3, .3, -2.1), .4, 5), t, 0., "the ropes a bell hangs by")
    # ---- two more towers: one tall and thin, one low and stepped
    u, v = np.array([5.0, -9.2, 0]), np.array([10.4, 1.0, 0])
    sc.put("RaftSmall", A.raft(P, 5.8, 5.8, round=True, floor="boards", seed=2), u, 0., "a round raft of bound reed", big=True)
    sc.put("RaftSmall", None, v, 1.1)
    sc.put("TowerTall", tower(P, 1.55, 10.4, "shards", 5, -.6), u+[0, 0, RAFT], .75, "a lookout: a painted shaft with a ladder up its open side", big=True)
    sc.put("TowerLow", tower(P, 1.75, 6.4, "steps", 7, .5), v+[0, 0, RAFT], 2.9, "a lookout, low and stepped in colour", big=True)
    for k, (p, s, d) in enumerate(((u, 2, -3.0), (v, 5, -3.9))):
        sc.put(f"BellSmall{k}", B.bell(P, 1.75, 2.3, s, foot=("shut", "open")[k]), p+[0, 0, d], 0., "a clay bell"+(", open at its foot: something has come up into it" if k else ""), big=True)
        sc.put(f"Tether{k}", B.tether(P, (0, 0, .2), (0, 0, d-.2), k, 4), p, 0., "the ropes a bell hangs by")
    s0, s1 = t+[.3, .3, -4.0], u+[0, 0, -4.4]
    w = (s1-s0)/np.linalg.norm(s1-s0)
    sc.put("Sleeve", B.sleeve(P, s0+w*2.3, s1-w*1.5, .85, 1), (0, 0, 0), 0., "a woven sleeve sealed with sap, from bell to bell", big=True)
    s0, s1 = u+[0, 0, -4.6], v+[0, 0, -5.4]
    w = (s1-s0)/np.linalg.norm(s1-s0)
    sc.put("SleeveTorn", B.sleeve(P, s0+w*1.5, s1-w*1.6, .85, 2, torn=.55), (0, 0, 0), 0., "the sleeve to the last bell, torn open", big=True)
    # ---- the riders' hall
    c = np.array([-1.5, 9.8, 0])
    ca = -1.75
    sc.put("DeckHall", A.raft(P, 12.4, 12.4, round=True, floor="boards", seed=6), c, 0., "the moored deck under the hall", big=True)
    sc.put("RiderHall", riders(P), c+[0, 0, RAFT], ca, "a hall whose skin is the rafts of dead riders, stood on end", big=True)
    sc.door("rider-hall", type("q", (), dict(id="RiderRoom")), c+[0, 0, RAFT]+spin(ca) @ np.array([CONE["r"]+.35-W.SET+.02, 0, 0]), ca, "LeafPaint", "RiderHall", "the riders' door")
    for i, (x, y, a) in enumerate(((-6.6, 6.2, .5), (4.2, 5.2, 2.5), (6.6, 12.0, 1.3))):
        b = PT.blade(P, 3.4, .86, 21+i)                     # moored, with what its rider needs aboard
        craft.member(b, (-.9, .12, .15), (.75, .20, .17), .045, .04, P.wood, "board1", up=(0, 0, 1))
        craft.member(b, (.70, .20, .16), (1.12, .22, .17), .17, .024, P.wood, "board2", up=(0, 0, 1), taper=.8)
        cover.bundle(b, [(-1.15, -.22, .22), (-1.15, .0, .24), (-1.15, .24, .22)], .13, P.fibre, tie=.2, sides=7, seed=i)
        cover.bundle(b, [(-.80, -.20, .19), (-.80, .16, .19)], .085, P.skin, tie=.15, sides=6, row="hide", col=(.42, .30, .20), rope=0, seed=i)
        sc.put(f"Blade{i}", b, (x, y, .02), a, "a living rider's raft, his roll and paddle aboard")
    lean = PT.blade(P, 3.4, .86, 31)
    from stock import mesh
    m = W.tilt(mesh.Mesh(), lean, (0, 0, 1.72), (0, .30, 1), (1, 0, 0))
    m.solid((0, .1, 1.6), (.8, .5, 3.2))
    for x in (-.62, .62):                                   # the rail it is tied to
        works.pole(m, (x, .62, -.1), (x, .60, 1.72), .05, P.wood, seed=int(x*9))
    works.pole(m, (-.78, .55, 1.58), (.78, .55, 1.58), .042, P.wood, seed=4)
    craft.rope(m, [(-.5, .50, 1.58), (-.46, .10, 1.52), (.46, .10, 1.52), (.5, .50, 1.58)], .016, P.fibre)
    craft.member(m, (-.36, -.03, -.01), (.36, -.03, -.01), .30, .09, P.wood, 'beam0', col=.6)
    sc.put("BladeLeant", m, c+[0, 0, RAFT]+spin(ca) @ np.array([CONE["r"]+.55, 1.9, 0]), ca-TAU/4+.15, "a living rider's raft, leant by the door")
    # ---- between the rafts
    for i, (a, b, ra, rb) in enumerate(((t, c, 4.1, 6.2), (c, v, 6.2, 2.9), (t, u, 4.1, 2.9))):
        d = b-a
        L = float(np.hypot(*d[:2]))
        n = d/L
        g = L-ra-rb
        if g > 6:                                           # a small raft midway to rest the planks on
            sc.put("RaftStep", A.raft(P, 2.2, 2.2, seed=4) if "RaftStep" not in sc.models else None, a+n*(ra+g/2), math.atan2(d[1], d[0]), "a raft to step on")
            h = g/2-1.1
            sc.put(f"Plank{i}", A.plank(P, h, .62, seed=i), a+n*ra, math.atan2(d[1], d[0]), "planks from raft to raft")
            sc.put(f"Plank{i}", None, a+n*(ra+g/2+1.1), math.atan2(d[1], d[0]))
        else:
            sc.put(f"Plank{i}", A.plank(P, max(.8, g), .62, seed=i), a+n*ra, math.atan2(d[1], d[0]), "planks from raft to raft")
    sc.put("Screen", PT.panel(P, 2.2, 1.8, 4, "shards"), t+[-2.5, 2.3, RAFT], .8, "a painted screen against the wind")
    sc.put("ScreenLong", PT.panel(P, 3.0, 1.9, 7, "sails"), c+[-4.4, -3.4, RAFT], -.75, "a painted screen")
    sc.put("BookStall", F.counter(P, 2.0, .6, .9, 3)[0], t+[3.0, -1.3, RAFT], 1.15, "a counter for books they have finished with")
    sc.put("StallShade", F.shade(P, 2.6, 1.9, 2.4, 5), t+[3.0, -1.3, RAFT], 1.15, "a mat on four poles")
    sc.put("BellStrings", F.strings(P, 7, 1.3, 1.5, 4, "bell"), c+[3.9, -3.3, RAFT+2.45], .7, "clay bells on cords: they ring before a stranger does")
    sc.put("BellPosts", posts(P, 1.7, 2.45), c+[3.9, -3.3, RAFT], .7, "two poles")
    for i, (x, y) in enumerate(((-13.2, -6.6), (8.6, -12.8), (14.0, 4.2), (-7.4, 14.4))):
        sc.put(f"Moor{i}", A.moor(P, 9.2, 1.2, 10+i, to=((2.0, 1.2), (-1.8, 1.6), (-1.6, -1.6), (1.8, -1.6))[i]+(.4,)), (x, y, 0), 0., "a mooring stake")
    for i in range(3):
        sc.put(f"Basket{i}", A.hung_net(P, 1.2+.5*i, i, "shell" if i % 2 else "jars"), c+spin(1.4*i+2.) @ np.array([4.6, 0, -.35]), 0., "eels and jars kept in the cool under the deck")
    lamps = [F.float_lamp(P, 1), F.lamp(P, "post", seed=2)]
    for i, (x, y) in enumerate(((-2.0, -12.6), (12.6, -5.4), (-13.0, 5.2))):
        sc.lamp("LampAfloat", lamps[0] if i == 0 else (None, lamps[0][1]), (x, y, 0), i*.9, f"lamp-afloat{i}", what="a lamp on a raft a hand wide")
    sc.lamp("LampPost", lamps[1], t+[1.5, 3.2, RAFT], 1.0, "lamp-post", what="a gourd lamp on a post")
    # from tower to tower: washing and bells; what lies about on the rafts
    ENDS = dict(read=(t, look, W.Turn(TOWER["r"], TOWER["h"], "quill", .7, 1.2), 5.3, .05), low=(v, 2.9, W.Turn(1.75, 6.4, "quill", .5, 1.0), 4.9, .05), tall=(u, .75, W.Turn(1.55, 10.4, "quill", -.6, 1.0), 6.6, .05), hall=(c, ca, W.Turn(CONE["r"], CONE["h"], "cone"), 3.7, .42))
    for i, (a, b, k) in enumerate((("read", "low", "bell"), ("hall", "low", "cloth"), ("read", "tall", "bell"))):
        m_ = mesh_()
        a, b = hook(m_, ENDS[a], ENDS[b][0]), hook(m_, ENDS[b], ENDS[a][0])
        sc.put(f"HighLine{i}", L_.line(m_, P, a, b, k, 3+i, drop=.55), (0, 0, 0), 0., "bells on a line from roof to roof" if i == 0 else "washing on a line from roof to roof")
    for i, (p, a) in enumerate(((t+[-3.0, -1.6, RAFT], .4), (t+[-2.5, -2.4, RAFT], 1.7), (c+[4.4, 1.6, RAFT], .9), (c+[-4.6, 1.2, RAFT], 2.2))):
        sc.put("BookCrate", crate(P) if i == 0 else None, p, a, "salvaged books in a crate, a hide tied over them")
    sc.put("CreelRaft", F.creel(P, 1.0, .32, 2, lie=True), t+[-1.1, -3.3, RAFT], .2, "an eel trap")
    sc.put("CreelRaft", None, c+[2.6, -4.7, RAFT], 1.)
    for i, (p, a) in enumerate(((t+[-1.9, -2.9, RAFT], 2.6), (c+[3.9, -2.4, RAFT], .9), (c+[-3.4, 4.0, RAFT], 3.6))):
        sc.dress(("Crate", "Baskets", "Jars", "Sacks")[i % 4], np.asarray(p, float)+spin(a) @ np.array([0, .4, 0]), a)
    sc.put("RollsRaft", L_.rolls(P, 4, 1.4, .10, 3), c+[3.4, 3.9, RAFT], .8, "hides rolled for painting")
    sc.put("BoatReed", A.boat(P, 4.6, 1.1, 4, age=.3), (-12.4, -5.6, 0), 1.9, "a boat of bundled reed")
    sc.stand([(177.2-200, -15.2, 1.4, 34), (174.2-200, -5.2, 1.3, 26), (182.8-200, -16.4, 1.3, 20), (170.-200, -13., 2., 20), (221.5-200, -26.5, 1.3, 26), (229.-200, -18.5, 1.4, 26), (217.-200, -25.5, .9, 12), (-10., -14.5, 1.2, 16)], 5, clear=((-24, -10, 1.7), (24, -22, 1.7)))
    sc.drift([(-19.4, -11.6, .3), (-18.6, -5.8, 1.7), (-14.8, -10.6, .9), (19.0, -19.0, 2.4), (18.4, -14.4, .4), (13.4, -15.6, 2.), (-15., 3.6, 1.)], P, 3)
    sc.frame(((-24, -10), (0, 2)), ((24, -22), (-1, 1)))
    sc.far(islets(14, 44, 62, 9), 9, trees=3.8)
    g = np.random.default_rng(8)
    n = 0
    while n < 60:
        x, y = g.uniform(-60, 60, 2)
        z = float(shore(x, y))
        if -1.6 < z < .1:
            sc.plants.append(dict(id=f"reed{n}", kind="reed", at=[x, y, z], tall=round(float(g.uniform(2.2, 3.1)), 2), turn=0.))
            n += 1
    q = t+[3.0, -1.3, RAFT]
    y = Yard("BookRaft", "The scholar's counter", (float(t[0])+1.9, float(t[1])-1.6, RAFT), (1.9, 1.5), "market", "store", "a scholar sells books that he has finished with", "the scholar of the first tower", (float(t[0])+1.2, float(t[1])-3.6))
    y.top("counter", q, 1.15, [1.9, .5, .7], .90)
    y.top("counter-under", q+spin(1.15) @ np.array([0, .12, 0]), 1.15, [1.8, .22, .42], .40)
    y.goods("books", dict(on="counter"), "for sale", TITLES["stall"][:4]+ITEMS["scholar"][:3], "old mission books, ink, a pen, a candle", "full")
    y.goods("more", dict(on="counter-under"), "stores", TITLES["stall"][4:]+ITEMS["charts"][:1], "what he has not priced yet", "full")
    y.store("jar", "tall jar", (float(t[0])+2.2, float(t[1])+.9), 0., "lamp oil")
    y.store("jar2", "tall jar", (float(t[0])+2.75, float(t[1])+1.05), .8, "drinking water")
    y.store("jar3", "tall jar", (float(t[0])+2.45, float(t[1])+1.5), 2., "ink stock")
    y.left = [dict(id="open", at="zone:A", why="a buyer stands here with his boat behind him")]
    sc.yards = [y]
    sc.rooms = [tower_room(), bell_room(), rider_room()]
    return sc


def hook(m, end, to):
    """A peg driven through a tower's skin on the side that looks to `to`, and the point on it where a line is tied."""
    from lite import works
    base, yaw, T, z, off = end
    d = np.asarray(to, float)[:2]-np.asarray(base, float)[:2]
    a, t = math.atan2(d[1], d[0])-yaw, T.height(z)
    p, q = (spin(yaw) @ T.at(a, t, o)+base+[0, 0, RAFT] for o in (-.10, off+.20))
    q = q+[0, 0, .06]
    works.pole(m, p, q, .034, P.wood, seed=3, sides=6)
    return p+(q-p)*.82+[0, 0, .03]


def mesh_():
    from stock import mesh
    return mesh.Mesh()


def crate(P):
    """Books saved from the wet: a crate of split boards, a painted hide roped down over it."""
    from stock import BASE
    from lite import wares
    m = wares.crate("roots", P.wood, BASE["goods"], .86, .58, .46, 3)
    S = lambda x, y: np.array([x, y, .52+.05*math.sin(x*7)*math.cos(y*5)-.9*max(0, abs(x)-.44)-.9*max(0, abs(y)-.30)])
    L_.pelt(m, P, S, 1.25, 1.0, (.62, .44, .30), 4, lambda x, y: np.array([.6*np.sign(x)*(abs(x) > .4), .6*np.sign(y)*(abs(y) > .28), 1.]))
    for x in (-.22, .24):
        craft.rope(m, [(x, -.33, .10), (x, -.32, .50), (x, 0, .585), (x, .32, .50), (x, .33, .10)], .012, P.fibre, sides=4)
    m.solid((0, 0, .27), (.9, .62, .54))
    return m


def posts(P, w, h):
    from lite import works
    from stock import mesh
    m = mesh.Mesh()
    for x in (-w/2, w/2):
        works.pole(m, (x, 0, -.2), (x, 0, h+.12), .045, P.wood, seed=int(x*9))
        m.solid((x, 0, h/2), (.12, .12, h))
    return m


def tower(P, r, h, pattern, seed, lean):
    """A lookout anybody can climb: a painted shaft open down one side, a ladder in it, a floor under its lip."""
    from lite import works
    from stock import mesh
    m = mesh.Mesh()
    T = W.Turn(r, h, "quill", lean, 1.0)
    gap = .62
    S, out = T.surface(gap, TAU-gap, 0, 1)
    W.lay(m, S, out, P, "painted", .15, seed, bays=5, planes=pattern)
    from lite import cover
    cover.skin(m, S, P.fibre, "reed", lambda u, t: -out(u, t), wide=.5, high=1., along="t", col=P.age(.3)*.5, off=.03, both=True)
    for i in range(6):
        a = gap+(TAU-2*gap)*i/5
        W.rib(m, P, [T.at(a, t, .045) for t in np.linspace(0, .84, 9)], .062, None, seed+i)
    S2, o2 = T.surface(-gap, gap, .84, 1)
    W.lay(m, S2, o2, P, "painted", .15, seed+1, bays=1, planes=pattern)
    top = T.at(0, .84)
    cover.bundle(m, [T.at(a, .84, .03) for a in np.linspace(0, TAU, 25)], .10, P.fibre, tie=.34, sides=8, col=P.age(.2), rope=.014)
    W.finial(m, P, T.mid(1)+[0, 0, T.height(1)*0+W.profile("quill", 1.)[1]*h-.1], 1.5, .12, seed)
    z = h*.60
    q = T.mid(z/h)
    k = T.radius(z)-.05
    from shapely import Polygon
    x_ = T.at(0, z/h)[0]
    cover.boards_over(m, Polygon([(q+W.spin(a)*k)[:2] for a in np.linspace(gap*1.3, TAU-gap*1.3, 12)]).union(Polygon([(q[0], -.62), (x_+.55, -.62), (x_+.55, .62), (q[0], .62)])), (1, 0), z, P.wood, w=.24, seed=seed)
    m.solid(q+[-.25, 0, z-.05], (k*1.4, k*1.7, .10))
    m.add(works.ladder(z, P.wood, P.fibre), (x_+.42, 0, 0), TAU/4)
    m.solid((x_+.1, 0, z-.05), (.9, 1.2, .10))
    for y in (-.55, .55):
        works.pole(m, (x_+.45, y, z-.1), (x_-.35, y, z-1.0), .045, P.wood, seed=int(y*9))
    for i in range(1, 9):
        a0, a1 = gap+(TAU-2*gap)*(i-1)/8, gap+(TAU-2*gap)*i/8
        for z0, z1 in ((0, .34), (.34, .7), (.7, .98)):
            m.hull(np.array([T.at(a, T.height(b*h*.84), d) for a in (a0, a1) for b in (z0, z1) for d in (-.08, .06)]))
    del top
    return m


def riders(P):
    """The cone of rafts: three tiers of blades lashed to a frame, each tier over the feet of the one above it, and gaps the light comes in by."""
    from lite import cover, craft
    from stock import mesh
    m = mesh.Mesh()
    T = W.Turn(CONE["r"], CONE["h"], "cone")
    S, out = T.surface(0, TAU, 0, .97)
    cover.skin(m, S, P.fibre, "reed", out, wide=.8, high=1.4, along="t", col=P.age(.6)*.32, off=.05)
    S_, o_ = T.surface(0, TAU, .26, .97)
    cover.skin(m, S_, P.fibre, "reed", o_, wide=.8, high=1.4, along="t", col=P.age(.6)*.26, off=.15)          # a mat behind the upper blades, so that no day shows past them
    V = [PT.blade(P, 3.5, .92, 40+i) for i in range(9)]
    g = np.random.default_rng(5)
    for tier, (z, n, off) in enumerate(((.02, 22, .13), (.30, 18, .19), (.57, 12, .24))):
        for i in range(n):
            a = TAU*(i+.5*(tier % 2)+g.uniform(-.12, .12))/n
            if tier == 0 and abs(math.remainder(a, TAU)) < .24:
                continue
            t0, t1 = T.height(z*CONE["h"]+g.uniform(-.1, .1)), T.height((z+.34)*CONE["h"])
            p, q = T.at(a, t0, off), T.at(a, t1, off+.05)
            up = q-p
            up = up/np.linalg.norm(up)
            W.tilt(m, V[int(g.integers(9))], p+up*1.76, up, np.cross(out(a/TAU, .3), up)*1.)
    for z in (.10, .27, .46, .63, .80):
        cover.bundle(m, [T.at(a, T.height(z*CONE["h"]), .46-.05*(z < .3)) for a in np.linspace(.17 if z < .2 else 0, TAU-.17 if z < .2 else TAU, 25)], .045, P.fibre, tie=.6, sides=5, col=P.age(.4), rope=.012)
    for i in range(7):                                      # the frame's poles cross above it
        a = i*TAU/7
        craft.bent(m, [T.at(a, .90), T.at(0, 1)*[0, 0, 1]+[0, 0, .3], T.at(0, 1)*[0, 0, 1]-W.spin(a)*.55+[0, 0, 1.6]], .08, .08, P.wood, "beam0", up=(0, 0, 1), arris=.02, taper=.6, seed=i, col=.85)
    craft.bind(m, (0, 0, CONE["h"]+.25), (0, 0, 1), .20, 6, P.fibre, .022)
    m.add(W.mouth(P, 1.7, skin="thatch", age=.3, seed=3), W.spin(0)*(CONE["r"]+.35), W.facing(0.))
    for i in range(14):
        a0, a1 = i*TAU/14, (i+1)*TAU/14
        for z0, z1 in ((0,.14),(.14,.28),(.28,.46),(.46,.65),(.65,.83),(.83,.98)):
            m.hull(np.array([T.at(a, T.height(b*CONE["h"]), d) for a in (a0, a1) for b in (z0, z1) for d in (.01, .115)]))
    return m


# ---------------------------------------------------------------------------------------------- rooms
def tower_room():
    m, ends = W.round_inside(P, TOWER["r"], 5.0, "dome", "thatch", doors=(-TAU/4,), windows=((1.9-TAU/4, 2.0), (-1.9-TAU/4, 2.0)), age=.1, seed=3, bays=6, hoops=3)
    r = Room("TowerRoom", "A reader's tower", m, (1.6, 1.6), 4.2, "the scholar of the first tower", "shop", "one scholar receives guests here, and keeps the way down to the books", "book-bells")
    r.door("read-tower", *ends[0], "LeafPaint", "out to the raft")
    r.door("tower-hatch", (.95, .72, .06), .67, "LeafHatch", "down to the bell", partner="bell-sleeve", kind="trap")
    m.add(A.well(P, seed=3, ladder=False, deep=.01, collar=.10), (.95, .72, .0), 0., .84)
    r.add(PT.panel(P, 1.5, 1.7, 5, "sails"), (-1.38, .55, 0), 1.25)
    r.add(F.round_shelf(P, TOWER["r"]-.24, 2.45, 3.45, (.36, .72, 1.08), .37, 3, radius=lambda z: 2.17-.10*z), (0, 0, 0), 0., id="shelf")
    r.add(F.berth(P, 1.75, .74, .34, 6), (-.35, 1.52, 0), .12, id="bed")
    r.add(F.round_desk(P, 5, .92, .46, .62), (1.58, -.36, 0), -.24-TAU/4, id="table")
    T = W.Turn(TOWER["r"]-.24, 4.76, "dome")
    p, a = L_.wall(T, 1.72, 2.0, .34)
    r.add(F.hung_shelf(P, 1.45, .27, .55, 1, .4, 3), (p[0], p[1], 2.25), a, id="high")
    r.bed("bed", P, "teal", 1.75, .74, .34, 6, long=.5)
    L_.across(m, P, T, .10, -1.02, 2.10, "leaves", 3, .34)
    L_.across(m, P, T, 2.65, 3.75, 2.55, "herb", 3)
    m.add(L_.rolls(P, 3, .85, .07, 4), (1.02, -1.42, 0), .55)          # hides rolled up, still to be painted
    r.litter(P, 60, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 2.0*math.sqrt(g.uniform(.3, 1))), 6, .4)
    r.lamp(F.lamp(P, "rope", 1.35, 3), (-.1, 0, 4.4), 0., "lamp1")
    r.add(F.strings(P, 5, .8, .9, 5, "bell"), (.75, -.65, 2.75), .7+TAU/4)
    for x in (-.4, .4):                                     # its two cords go up to the wall where the dome closes
        q_ = np.array([.75, -.65, 2.77])+spin(.7+TAU/4) @ np.array([x, 0, 0])
        b_ = math.atan2(q_[1], q_[0])
        craft.rope(m, [q_, T.at(b_, T.height(3.55), -.02)], .010, P.fibre, sides=4, tail=False)
        craft.bind(m, q_, (0, 0, 1), .020, 3, P.fibre, .009)
    p_, a_ = L_.wall(T, .62, 1.72, .10)
    m.add(L_.pegs(P, 1.05, ("bag", "coil", "teeth"), 5), p_, a_)          # his own things on the long wall by the desk
    r.apart("Scrolls", lambda: L_.scrolls(P, .15, .34, 9, 3), (1.18, -.98, 0), .4)
    p_, a_ = L_.wall(T, -.62, 1.30, .05)
    L_.rag(m, P, lambda a, b: T.at(-.62+(a-.5)*.42, T.height(1.02+.66*b), -.05), lambda a, b: -T.out(-.62, .3), 77, .62, off=.02)          # a worn place in the wall, patched
    r.day("window-a", (1.45, .7, 2.0), 4., .7)
    r.day("window-b", (-1.45, .7, 2.0), 4., .7)
    lots(r, "shelf", TITLES["tower"], "mission books they have finished with, some with a lesson in them", "for sale")
    r.goods("high-books", dict(on="high.tier0"), "household", TITLES["tower"][:5]+ITEMS["books"][-1:]+ITEMS["curios"][:2]+ITEMS["scholar"][1:3], "books he will not sell, shells, ink and a candle end", "full")
    r.goods("tea", dict(on="table"), "household", ITEMS["scholar"], "a pen, ink, an open book and a cup gone cold", "full")
    r.stand("chest", "small lidded basket", -.42, "scrolls of calm and of fear, written while the buyer waits", 2.2, keep=[(.95, .72, 1.0)], inner=1.2)
    r.stand("jar", "tall jar", -2.66, "lamp oil", 2.2, keep=[(.95, .72, 1.0)], inner=1.2)
    r.left = [dict(id="floor", at="zone:A", why="a guest who comes in wet stands here and is turned back")]
    r.gives = [dict(kind="service", what="old books, some of which teach a skill, and scrolls written out while the buyer waits", new=True)]
    r.people = [dict(who="the scholar", at="table", side="back", does="reads")]
    return r


def lots(r, shelf, titles, why, goods="household", skip=()):
    """The bays of a round shelf. Most of it is old books past reading, corded in rows or piled, which are part of the shelf; in every other bay a real one, chosen by its
    title, stands clear of them where a hand would reach; a few bays hold a shell, a skull, rolled charts."""
    g, n = np.random.default_rng(len(shelf)*7+len(r.reserves)), 0
    for q in [q for q in r.reserves if q["id"].startswith(shelf+".")]:
        k, i = map(int, q["id"].split(".")[1].split("-"))
        if (k, i) in skip:
            r.left.append(dict(id=q["id"], at=q["id"], why="its books are out"))
            continue
        (x, y, z, a), (w, d, h) = q["position"], q["extent"]
        kind = g.random()
        if kind < .92:
            l = w*(g.uniform(.86, .96) if (k+i) % 2 else g.uniform(.50, .62))
            s = 1 if g.random() < .5 else -1
            c = spin(a) @ np.array([s*(w-l)/2, .04, 0])
            stacked, seed = g.random() < .34, int(g.integers(999))
            # Separate cases often have identical bay counts. Give the
            # bindings their own dyes without changing the loose stock.
            offset = sum(ord(ch)*(j+1) for j,ch in enumerate(shelf))
            height = min(.29,h-.05)*(.68+.08*((offset+k+3*i)%5))
            books = (F.laid_books if stacked else F.old_books)(P,l,height,.20,seed+offset)
            r.mesh.add(books, (x+c[0], y+c[1], z), a, tint=.48+.09*((seed+offset)%4))
            c = spin(a) @ np.array([-s*l/2, 0, 0])
            q["position"][:2], q["extent"][0] = r3([x+c[0], y+c[1]]), round(w-l-.02, 3)
            if q["extent"][0] < .24:
                r.left.append(dict(id=q["id"], at=q["id"], why="old books fill it from end to end"))
                continue
            items = [titles[n % len(titles)]]
            n += 1
        else:
            items = ITEMS["curios" if g.random() < .5 else "charts"]
        r.goods("on-"+q["id"].replace(".", "-"), dict(on=q["id"]), goods, items, why, "full" if len(items) == 1 else "some")


def bell_room():
    m, rad, ends = B.bell_inside(P, **BELL, seed=1, door=-TAU/4)
    r = Room("BellRoom", "A bell of books", m, (1.7, 1.7), 2.7, "the scholar of the first tower", "shop", "a dry round room six metres under the lake, with books from floor to crown", "book-bells")
    r.door("bell-sleeve", *ends[0], "LeafPaint", "up the ladder to the tower", partner="tower-hatch")
    m.add(B.stopped(P, .56, 3), W.spin(2.62)*(rad(.98)-.02)+[0, 0, .98], 2.62-TAU/4)
    for i, (a0, a1) in enumerate(((-.62, .95), (1.18, 1.98), (3.04, 3.92))):
        r.add(F.round_shelf(P, BELL["r"]-.14, a0, a1, (.16, .52, .88, 1.24, 1.60) if i != 1 else (1.10, 1.46), .39, i, radius=rad), id=f"case{i}")
        lots(r, f"case{i}", TITLES["bell"][i*5:]+TITLES["bell"][:i*5], "the missionaries' books, dried and mended; a shell or a skull holds a row up", skip=((1, 1),) if i == 0 else ())
    r.add(F.round_desk(P, 3, 1.05, .52, .68), (0, 1.52, 0), 0., id="desk")
    r.goods("open-book", dict(on="desk"), "papers", TITLES["bell"][6:7]+ITEMS["scholar"][:3], "a book half copied, a pen, ink and a cup", "full")
    r.store("chair", "woven chair", .05, .80, "one chair: a bell has one reader", TAU/2, (.8, .8, 1.2), "seat", user="the scholar")
    r.lamp(F.lamp(P, "rope", .62, 5), (0, .1, 2.86), 0., "lamp1")
    m.add(F.strings(P, 4, .5, .6, 6, "bell"), (.75, -1.0, 2.35), .5)
    r.lamp(F.lamp(P, "rope", .30, 6, .6), (-.9, -.75, 2.35), 0., "lamp2")
    r.lamp(F.lamp(P, "rope", .30, 6, .6), (.95, .35, 2.45), 0., "lamp3")
    r.store("basket", "wide basket", 1.05, -1.0, "pages too wet to mend, for the glue pot")
    r.store("jar", "small wide basket", -1.10, -1.05, "sap rubber and a brush, for the seams", size=(.7, .7, 1.))
    r.left += [dict(id="floor", at="zone:A", why="a reader turns his chair to whichever shelf he wants")]
    r.gives = [dict(kind="treasure", what="a tome of Invisibility lies in the next bell, past the torn sleeve", new=True), dict(kind="knowledge", what="the books here say what the missionaries brought and where", new=False)]
    return r


def rider_room():
    R, H = CONE["r"], CONE["h"]
    m, ends = W.round_inside(P, R, H, "cone", "none", doors=(-TAU/4,), age=.35, seed=4, bays=9, hoops=4, floor="mat")
    from lite import cover
    T = W.Turn(R-.24, H-.24, "cone")
    S, out = T.surface(0, TAU, 0, .96)
    cover.skin(m, S, P.fibre, "reed", lambda u, t: -out(u, t), wide=.6, high=1.1, along="t", col=lambda u, t: P.age(.5)*(.46-.20*t), seed=4)
    V = [PT.blade(P, 3.5, .92, 40+i) for i in range(9)]     # the rafts' own backs and edges between the poles, where the paint shows through
    g = np.random.default_rng(5)
    for z, n_, o_ in ((.0, 13, -.07), (.31, 10, -.13), (.60, 9, -.18)):          # side by side and lapping, as they stand outside
        for i in range(n_):
            a = (i+.5*(n_ == 10)+float(g.uniform(-.14, .14)))*TAU/n_
            if z == 0 and (abs(math.remainder(a+TAU/4, TAU)) < .34 or .42 < a % TAU < 1.36):
                continue
            t0, t1 = T.height(z*H), T.height(min(.97, z+.36)*H)
            p, q = T.at(a, t0, o_-.03*(i % 2)), T.at(a, t1, o_-.03*(i % 2))
            up = (q-p)/np.linalg.norm(q-p)
            W.tilt(m, V[int(g.integers(9))], p+up*1.76, up, np.cross(-out(a/TAU, .3), up))
    r = Room("RiderRoom", "The riders' hall", m, (2.9, 2.9), 7.0, "the eldest of the riders", "hall", "the living sleep and paint inside the rafts of their dead", "book-bells")
    r.door("rider-hall", *ends[0], "LeafPaint", "out to the deck")
    zl = 3.30
    rl = T.radius(zl)
    st, a1 = F.round_stair(P, 3.6, 1.04, zl, .10, 2.15, 2, radius=lambda z: T.radius(z+1.65)-.13)
    m.add(st)
    r.add((F.ring_shelf(P, rl, zl, 2.12, a1-.01, a1+3.5, 5, posts=False, rail=.9, splints=True), []), id="loft")
    r.add(F.hearth(P, .62, 5, stones=14), (0, .75, 0))
    r.fires.append(dict(id="hearth", kind="cook", at=[0, .75, .22], width=.76, light=True, fixture="built in"))
    for i, q in enumerate((2.75, 3.65)):
        r.add(F.berth(P, 1.95, .84, .36, i), spin(q) @ np.array([3.45, 0, 0]), q-TAU/4, id=f"bed{i+1}")
    r.add(F.bench(P, 1.7, .46, .40, 4), spin(-.62) @ np.array([3.3, 0, 0]), -.62-TAU/4, id="bench1")
    r.add(PT.panel(P, 1.9, 1.7, 9, "steps"), spin(4.02) @ np.array([2.75, 0, 0]), 4.02+.35)
    r.stores(P, 1.12, 3.35, 8, 5)
    r.stores(P, 3.20, 3.70, 2, 5)
    r.dress("Crate", *L_.wall(T, .62, .02, .12)), r.dress("Rugs", W.spin(1.9)*2.1, .5)
    m.add(L_.rolls(P, 5, 1.5, .11, 9), spin(-.10) @ np.array([2.75, 0, 0]), -.10-TAU/4+.2)
    r.stores(P, -.34, 3.72, 5, 4)
    r.add(L_.trestle(P, 2.7, .62, 34), spin(2.02) @ np.array([2.95, 0, 0]), 2.02-TAU/4+.12)
    r.reserves.append(dict(role="top", id="paint-table", position=r3([*(spin(2.02) @ np.array([2.95, 0, 0])+spin(2.02-TAU/4) @ np.array([-.85, .05, 0]))[:2], .74, 2.02-TAU/4+.12]), extent=[.7, .5, .7], built=True, top=0.))
    for i, k in enumerate(("red", "teal")):
        r.bed(f"bed{i+1}", P, k, 1.95, .84, .36, 8+i, long=.55)
    for i, a in enumerate((.62, .78, .94, 1.10, 1.26, 1.42)):          # the faces they carve, over the heads of whoever climbs
        z = 3.3*(a-.10)/2.15+2.35+.42*(i % 2)
        t = T.height(z)
        o_ = -T.out(a, t)
        TH.hang(m, f"Face{i}", T.at(a, t, -.19), W.facing(math.atan2(o_[1], o_[0])))
    for i, (a, k) in enumerate(((2.55, ("coil", "bag", "red")), (3.95, ("net", "gourd", "shell")))):
        t = T.height(1.75)
        W.set_in(m, L_.pegs(P, 1.2, k, i), T.at(a, t, -.30), (-T.out(a, t))*[1, 1, .3])
    L_.line(m, P, T.at(2.3, T.height(3.0), -.6), T.at(3.6, T.height(3.0), -.6), "leaves", 9)
    m.add(L_.rolls(P, 3, 1.0, .09, 5, "mat"), spin(.18) @ np.array([3.2, 0, 0]), .18-TAU/4)
    r.smoke("hearth-smoke", (0, .75, .7))
    r.litter(P, 150, lambda g: (lambda a, d: (d*math.cos(a), d*math.sin(a)))(g.uniform(0, TAU), 3.9*math.sqrt(g.uniform(.08, 1))), 6, .45)
    r.lamp(F.lamp(P, "rope", 2.2, 3), (0, 0, 7.4), 0., "lamp1")
    r.lamp(F.lamp(P, "rope", .5, 6), spin(a1+1.9) @ np.array([rl-1.0, 0, 0])+[0, 0, zl+2.3], 0., "lamp2")
    r.add(F.strings(P, 9, 1.5, 1.9, 5, "bell"), (0, .2, 5.2), .6)
    r.hold(*[np.array([0, .2, 5.22])+spin(.6) @ np.array([x, 0, 0]) for x in (-.9, .9)])
    r.fur("bed1", P, (.44, .30, .20), 3)
    m.add(TH.cauldron(P, .24), (1.05, .45, 0))
    r.goods("paint", dict(on="paint-table"), "tools", ITEMS["scholar"][:1]+ITEMS["bowls"], "bowls of colour, ink and beakers of oil", "full")
    r.stand("jar1", "tall jar", -2.33, "red, ground in oil", 4.3, keep=[(0, 0, 1.2)], inner=2.)
    r.stand("jar2", "wide jar", -2.02, "blue, ground in oil", 4.3, keep=[(0, 0, 1.2)], inner=2.)
    r.stand("basket", "deep basket", -.78, "eels for tonight", 4.3, keep=[(0, 0, 1.2)], inner=2.)
    r.stand("masks", "wicker basket", -1.10, "wooden faces for the riders and the dancers", 4.3, keep=[(0, 0, 1.2)], inner=2.)
    r.stand("jar3", "murk jar", 2.30, "rain water: paint wants no lake in it", 4.3, keep=[(0, 0, 1.2)], inner=2.)
    r.day("stripes", (0, 1.2, 4.6), 6.5, .8, what="the day between the rafts")
    r.left = [dict(id="floor", at="zone:A", why="rafts are carried in here and stood round the fire while their paint dries")]
    r.gives = [dict(kind="service", what="painted masks, a few with a charm against fear or poison", new=True), dict(kind="treasure", what="the painter's hood, given for finding the dead rider's raft", new=True)]
    r.people = [dict(who="a painter", at="paint-table", side="front", does="paints a mask")]
    return r
