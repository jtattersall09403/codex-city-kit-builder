"""Scene 1, the village in the crowns: a hollow trunk with three floors in it, two trees with decks, rope bridges, two rooms that hang, a root led up from the landing."""
import math

import numpy as np

from place import Place, rk
import crown
import decks
import fungus
import hang
import hung
import roots
import trade
import trunk
from lite import craft, hearth as fires, mesh, wares, works, strand

S = math.pi/2
DECK = 4.4
HOUSE, WEST, EAST = (0., 0.), (-12.5, 9.5), (15., 4.5)
WIN = {0: (0, 5), 1: (1, 4, 6), 2: (2, 5, 7)}          # which of the eight sides have a light, floor by floor: the same outside and in


def ground(x, y):
    """Three low islets of root and mud in black water."""
    z = -1.5
    for cx, cy, r, h in ((0, 0, 8.5, .75), (-12.5, 9.5, 5.5, .55), (15, 4.5, 5.5, .5), (5.5, -13.5, 6.6, .62), (-1, -13, 5.5, .5), (0, -7, 5, .55), (-24, -6, 5, .4), (26, 18, 5, .4), (4, 24, 6, .5), (-8, 26, 5, .4), (31, -8, 4.5, .4)):
        d = np.hypot(x-cx, y-cy)/r
        z = np.maximum(z, -1.5+(h+1.5)*np.clip(1.32-d**2.4*.75, 0, 1))
    return z+.05*np.sin(x*.9+np.sin(y*.7))*np.sin(y*.8)


def outside():
    P = Place("crown-village", (0, 0), ground)
    g = P.g
    # the house
    t = trunk.Trunk(4.1, 16.2, 4, flare=2.1, foot=2.9, clear=(-S,), lobes=9, jag=4.4, taper=.30, flute=.21, around=112)
    t.deep = 1.9          # one walks up to this one: its bark is cleft a hand deep
    d = t.door(-S, DECK, w=1.32, h=2.26)
    for l, W in WIN.items():
        for k in W:
            t.window((k*rk.EIGHTH+math.pi) % (2*math.pi)-math.pi+(.02 if k == 4 else 0) if k != 4 else math.pi-.25, DECK+l*3.2+1.12, .78, .98, frame=.17)
    t.build()
    t.roots(1.0, .52, ground=lambda x, y: float(g(x, y)), sides=8)
    t.wrap(5, .4, DECK-.5, .13)
    crown.climb(t.M, t, 60, .3, 15., 4)
    crown.mossed(t.M, t, 30, -.2, 15., 8, side=-2.2)
    for i, (a_, z_, w_) in enumerate(((-2.35, 1.1, .8), (-2.2, 1.75, .7), (-2.42, 2.4, .62), (-2.25, 3.0, .5), (-.75, 9.6, .7), (-.62, 10.3, .55), (-.82, 11.0, .45), (-1.95, 5.2, .9), (-1.8, 5.9, .75), (-2.05, 6.6, .6), (-1.2, 7.9, .8), (-1.05, 8.6, .6), (-2.6, 9.4, .7), (-1.5, 11.6, .6), (2.75, 5.6, .7), (2.9, 6.3, .55), (.75, 2.0, .7), (.9, 2.7, .55), (-1.0, 12.8, .5))):          # brackets that live on the dead wood
        fungus.shelf(t.M, t.point(a_, z_, -.05), a_, w_, w_*1.5, 300+i, thick=.10)
    hang.mossy(t.M, .8, low=0., seed=4, foot=2.6)
    PD = mesh.Mesh()          # moss in cushions at its foot and up its weather side
    hang.cushions(t.M, 120, (.12, .42), up=.15, low=0., foot=1.5, seed=4, into=PD, keep=lambda p: p[2] < 4. or p[0] < -1.)
    P.put("HouseMoss", 0, 0, 0, 0, "moss on the hollow cypress", PD, True)
    P.put("House", 0, 0, 0, 0, "the hollow cypress", t.M, True)
    P.door("TrunkHouse", d, what="the hunters' door, a round-headed leaf of split board")
    r = decks.ring(t, DECK, 2.3, 0, 8, gaps=[(-S-.62, 1.7), (2.42, 1.5), (.36, 1.5)], seed=3)
    P.put("HouseDeck", 0, 0, 0, 0, "the deck round the house", r, True)
    LIMBS = []
    # two living trees
    for key, (x, y), a, z, seed, rr, h, rows, gaps, deck in (
            ("West", WEST, 0, 6.4, 11, 2.1, 19., [(-2.7, 12.5, 9, 3.), (-.9, 11.2, 8, 2.), (.5, 13.5, 8.5, 3), (1.7, 12.6, 9, 2.5), (2.7, 15, 7, 3), (-1.7, 16, 7, 3.5), (.1, 18, 4, 5)], [(-.72, 1.5), (-2.0, 2.1)], (0, 8)),
            ("East", EAST, 0, 4.9, 23, 1.9, 17.5, [(-2.2, 11.6, 8.5, 2.6), (-.7, 12.4, 8, 3.), (.6, 11.4, 8.5, 2.2), (2., 13.2, 8, 2.8), (3., 11, 7.5, 2.4), (-1.4, 15, 6, 3.5), (1.2, 16.4, 5, 4)], [(math.pi-.15, 1.5), (-1.22, 2.3)], (0, 8))):
        q = trunk.Trunk(rr, h, seed, flare=1.25, foot=2.0, top="bough", taper=.42, lobes=7)
        q.build()
        q.roots(1.7, .36, ground=lambda u, v, x=x, y=y: float(g(x+u, y+v)))
        q.wrap(4, .5, 9., .09)
        crown.climb(q.M, q, 46, .3, 12., seed)
        crown.mossed(q.M, q, 120, -.2, 11., seed+3)
        e = crown.boughs(q, rows, seed=seed)
        hang.mossy(q.M, .9, low=0., seed=seed, foot=3.)
        P.put(key+"Trunk", x, y, 0, 0, "a living cypress", q.M, True)
        LIMBS.append([np.asarray(p)+(x, y, 0) for p, _ in e])
        L = mesh.Mesh()
        crown.leaves(L, e, "flat", 2.5, 14, seed, (.92, 1., .80))
        crown.moss(L, e, 1)
        crown.beards(L, q, rows, 7, seed)
        crown.moss(L, [(np.asarray(p)*(.7, .7, 1)-(0, 0, .35), 0) for p, _ in e[::2]], 1, seed+1)
        P.put(key+"Crown", x, y, 0, 0, "its crown", L, True)
        P.put(key+"Deck", x, y, 0, 0, "a deck round it", decks.ring(q, z, 1.75, *deck, gaps=gaps, seed=seed), True)
    # ways
    rim = lambda c, r_, a, z: np.array([c[0]+r_*math.cos(a), c[1]+r_*math.sin(a), z])
    br = lambda k, a, b, w, **q: P.put(k, *((np.asarray(a)+b)/2*(1, 1, 0)), 0, "a bridge" and what(k), m=recentre(decks.bridge(a, b, **q), (np.asarray(a)+b)/2*(1, 1, 0)))
    what = lambda k: 0.
    a, b = rim(HOUSE, 6.35, 2.42, DECK), rim(WEST, 4.15, -.72, 6.4)
    P.put("BridgeWest", *mid(a, b), 0, 0, "a rope bridge", recentre(decks.bridge(a, b, seed=2), mid(a, b)))
    a, b = rim(HOUSE, 6.35, .36, DECK), rim(EAST, 3.95, math.pi-.15, 4.9)
    P.put("BridgeEast", *mid(a, b), 0, 0, "a rope bridge", recentre(decks.bridge(a, b, seed=5), mid(a, b)))
    a, b = np.array([-3.2, -15.6, .55]), rim(HOUSE, 6.30, -S-.62, DECK)
    RY = hang.mossy(recentre(roots.ramp(a, b, .72, 1.35, seed=3, arched=1), mid(a, b)), .95, seed=9)
    PD = mesh.Mesh()
    hang.cushions(RY, 110, (.08, .30), up=.25, seed=9, into=PD, keep=lambda p: p[2] > 3.2 or p[2] < 1.)
    P.put("RootWayMoss", *mid(a, b), 0, 0, "moss on the root that leads up", PD, True)
    P.put("RootWay", *mid(a, b), 0, 0, "a root led up to the deck, its back pared to steps", RY, True)
    # hung rooms
    for key, room, (x, y), z, top, yaw, seed in (("HungWest", "HungGuest", (-15.6, 2.7), 6.4, (-15.1, 2.4, 14.2), math.pi-.30, 1), ("HungEast", "HungFamily", (15.9, -2.25), 4.9, (15.8, -2.4, 13.6), math.pi-.1, 2)):
        b = hung.Basket(seed=seed, hides=(1, 3, 6, 9, 12, 14) if seed == 1 else (2, 5, 7, 10, 13), wick=((.70, .71, .57), (.88, .74, .63))[seed-1])
        c, q = math.cos(-yaw), math.sin(-yaw)
        v = np.array(top)-(x, y, z)
        P.put(key, x, y, z, yaw, "a room that hangs in the tree", b.outside(to=(c*v[0]-q*v[1], q*v[0]+c*v[1], v[2])), True)
        w = -b.prof(b.fz)
        P.door(room, dict(at=(0, w-.05, z), angle=-S, w=1.15, h=1.95), x, y, yaw, "the round mouth of the hanging room, a hide drawn aside", leaf=None)
    M = mesh.Mesh()          # what hangs under the decks and between the trees
    g_ = rk.rng(77)
    P_ = [np.array([r_*math.cos(a), r_*math.sin(a), z]) for (cx, cy), z, r_ in (((0, 0), DECK-.12, 6.0),) for a in np.linspace(0, 6.28, 26)[:-1]]
    P_ += [np.array([cx+r_*math.cos(a), cy+r_*math.sin(a), z]) for (cx, cy), z, r_ in ((WEST, 6.3, 3.9), (EAST, 4.8, 3.7)) for a in np.linspace(.2, 6.4, 13)[:-1]]
    from lite import cover
    cover.moss(M, [p for i, p in enumerate(P_) if i % 3], rk.MOSS, 5, (.4, 1.5), (.35, .7))
    crown.vines(M, P_, 4, 2.2, 12)
    for A_, B_ in ((rim(HOUSE, 6.35, 2.42, DECK), rim(WEST, 4.15, -.72, 6.4)), (rim(HOUSE, 6.35, .36, DECK), rim(EAST, 3.95, math.pi-.15, 4.9))):          # and from the bridges
        q_ = np.linspace(.06, .94, 11)
        s_ = np.array([-(B_-A_)[1], (B_-A_)[0], 0])/np.linalg.norm((B_-A_)[:2])*.6
        for sd in (-1, 1):
            crown.vines(M, [A_+(B_-A_)*t_+s_*sd-(0, 0, .12+.55*math.sin(t_*math.pi)) for t_ in q_], 1, .9, 13+sd)
    for a_, x0 in ((2.6, 0), (-.5, 4)):          # creepers slung from tree to tree
        rk.wand(M, rk.spline([(-11.2, 9.0, 11.5-a_), (-6., 4.5, 8.6-a_), (-1.5, 2.8, 12.2-a_)], 15), [.035, .02, .035], row="bark", sides=4, col=.6)
        rk.wand(M, rk.spline([(3.2, 1.2, 13.-a_), (8.2, 2.6, 8.9-a_), (13.4, 4.0, 11.8-a_)], 15), [.035, .02, .035], row="bark", sides=4, col=.6)
    hang.hair(M, np.array([[-5, -4, 4.3], [0, -5.9, 4.3], [5, -4, 4.3]]), .1, 1, .4)
    P.put("Beards", 0, 0, 0, 0, "grey moss under the decks", M)
    M = mesh.Mesh()
    hang.charms(M, (-2.5, -5.82, DECK+.98), (.2, -6.33, DECK+.98), 11, .5, 3)
    hang.hammock(M, (-5.6, -2.6, DECK+1.25), (-4.4, -4.6, DECK+1.25), .85, .5, 5, "straw", "red")
    hang.hanks(M, (3.9, -4.98, DECK+.98), (5.42, -3.27, DECK+.98), 7, .45, 6)
    P.put("DeckStrings", 0, 0, 0, 0, "shells, dyed weft and a hammock along the rail", M, True)
    # the landing and the smoking floor
    j = works.jetty([(0, 0), (6.4, 0)], 2.0, rk.WOOD, rk.FIBRE, z=.75, start=True, seed=3)
    P.put("Jetty", 8.6, -17.0, 0, -.9, "the landing", j)
    P.put("Boat", 14.6, -20.2, -.20, .4, "a boat of one log's boards", works.boat(5.2, 1.3, .5, rk.WOOD, "smooth", rk.FIBRE, seed=4))
    c = trade.awning(3.6, 3., 3)
    P.put("Shade", 7.6, -11.4, None, .5, "hides laced over the smoking floor", c)
    for k_, m_ in zip(("Reeds", "Sward"), hang.margin(g, (-12, -19, 14, 4), 1500, 91, keep=lambda x, y: math.hypot(x-4.2, y+13.2) > 2.2 and abs(x-1.5) > .8 and not (abs((x-8.6)*.62-(y+17.)*-.78) < 1.6 and y < -15))):
        P.put(k_, 0, 0, 0, 0, "what grows at the water's edge", m_, True)
    P.put("Hearth", 4.2, -13.2, None, .2, "a ring of clay and root for the fire", hearth())
    P.stand("pot", "Skyrim.esm:0318FA", "a cooking pot", (4.2, -13.2, float(g(4.2, -13.2))+.55), .3, "it hangs from the bar over the fire, black with use")
    P.fire("smoke", "cook", (4.2, -13.2, float(g(4.2, -13.2))+.13), .9, own_logs=True)
    for i, (x, y, z) in enumerate(((-2.9, -5.6, DECK+2.25), (3.3, -5.5, DECK+2.25), (12.6, 1.8, 7.0), (-14.6, 5.9, 8.4), (8.0, -16.2, 2.9))):
        P.put("LampArm", x, y, z, [2.6, .5, -2.4, -1.9, .7][i], "a bent withy for a lamp", lamp_arm() if i == 0 else None)
        q = [2.6, .5, -2.4, -1.9, .7][i]
        P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    lit, used, lash_ = 0, [], []
    for E, at in ((LIMBS[0], (-7.5, 14.)), (LIMBS[1], (20., 9.)), (LIMBS[1], (9.5, 9.5)), (LIMBS[0], (-4.5, 6.)), (LIMBS[0], (-17., 4.)), (LIMBS[1], (12., -2.)), (LIMBS[1], (21., 0.))):          # lights hung out on the limbs, each on a cord from the end of a bough
        p = min((q for q in E if 10 < q[2] < 15 and all(np.linalg.norm(q-u) > 2. for u in used)), key=lambda q: math.hypot(q[0]-at[0], q[1]-at[1]))
        z = p[2]-3.1-.9*(lit % 3 == 1)
        used.append(p)
        lash_.append(p); P.put("BasketLamp", p[0], p[1], z, lit*1.3, "a basket hung out with a light in it", basket_lamp() if lit == 0 else None)
        P.fire(f"far{lit}", "lantern", (float(p[0]), float(p[1]), float(z)), .12)
        lit += 1
    RM = mesh.Mesh()          # how each is made fast, and the lines they are hauled up by, slack from bough to bough
    for p_ in lash_:
        hang.bound(RM, np.asarray(p_)-(0, 0, .03), (1., .2, 0), .115, 7, .019, .9, 10)
        rk.wand(RM, [np.asarray(p_)-(0, 0, .05), np.asarray(p_)-(0, 0, .6)], .030, row="rope", sides=6, col=.8)
    for E in LIMBS:
        E_ = sorted((q for q in E if 8 < q[2] < 15), key=lambda q: math.atan2(*(q-np.mean(E, 0))[[1, 0]]))
        for a_, b_ in zip(E_, E_[1:]):
            d_ = np.linalg.norm(b_-a_)
            if 1.5 < d_ < 9:
                rk.wand(RM, rk.spline([a_, (a_+b_)/2-(0, 0, .22*d_), b_], 13), .026, row="rope", sides=5, col=.78)
                hang.bound(RM, a_, b_-a_+(0, 0, .2), .11, 4, .018, .85, 8)
    from lite import cover as cover_
    cover_.moss(RM, [q-(0, 0, .05) for E in LIMBS for q in E if q[2] < 16], rk.MOSS, 15, (.5, 1.7), (.35, .7))
    P.put("Rigging", 0, 0, 0, 0, "lines and lashings in the boughs", RM, True)
    # the forest that closes it in
    far(P, ((-25, -7, .3), (27, 18, 1.9), (4, 25, 4.), (-9, 27, 5.2), (32, -9, 2.6), (-27, 16, 1.1), (19, 27, .6)), ring=6)
    M = mesh.Mesh()
    hang.undergrowth(M, g, ((-4.5, -4.5, 3.5, 34), (4.8, -4.6, 3., 30), (-12.5, 5.2, 4.2, 40), (15, .5, 4., 40), (-4.4, -13.6, 2.6, 26), (8.6, -9.0, 2.6, 24), (0, 6, 5, 30)), 41, keep=lambda x, y: math.hypot(x-4.2, y+13.2) > 2.2 and abs(x-1.2) > .8)
    P.put("Undergrowth", 0, 0, 0, 0, "moss, fern and creeper on the islets", M)
    M = mesh.Mesh()
    G_ = lambda x, y: float(g(x, y))
    for x, y, a_, w_, h_ in ((6.2, -14.8, 2.0, .9, 1.35), (2.5, -14.9, .9, .8, 1.2)):
        trade.stretched(M, (x, y, G_(x, y)+.1), (math.cos(a_), math.sin(a_), 0), w_, h_, int(x*3), lean=-.2)
    for x, y, r_, h_, f_ in ((2.1, -13.2, .24, .5, "withies"), (6.6, -13.9, .22, .4, "none"), (8.6, -15.6, .24, .6, "staves")):
        trade.creel(M, (x, y, G_(x, y)-.02), r_, h_, f_, int(x*7))
    hang.billets(M, (1.0, -11.9, G_(1.0, -11.9)), (1, .3, 0), (4, 3, 2), .75, .075, 6)
    P.put("SmokeYard", 0, 0, 0, 0, "skins laced wet, creels and split wood round the smoking fire", M, True)
    P.put("Skins", 9.8, -14.6, None, 2.2, "skins of the hunters' catch drying on a line", skins(3.4))
    P.start = (1.2, -15.6, .55, 340)
    return P


def mid(a, b):
    m = (np.asarray(a, float)+np.asarray(b, float))/2
    return float(m[0]), float(m[1])


def recentre(m, c):
    """The same model about its own middle: it is placed there again."""
    return mesh.Mesh().add(m, (-c[0], -c[1], 0))


def far(P, rows, key="FarTrunk", ring=9):
    """Plain trees of the swamp, two shapes of them, turned and turned about: those asked for, and `ring` more behind them that close the view in, never between the eye that arrives and the place."""
    g = rk.rng(sum(map(ord, P.scene)))
    rows = list(rows)
    for i in range(200):
        if ring <= 0:
            break
        a, r = g.uniform(-.35, math.pi+.35), g.uniform(31, 41)
        x, y = r*math.cos(a), r*math.sin(a)
        if all(math.hypot(x-u, y-v) > 7.5 for u, v, _ in rows):
            rows.append((x, y, g.uniform(0, 6.28)))
            ring -= 1
    for i, (x, y, a) in enumerate(rows):
        k = f"{key}{i % 2}"
        if k not in P.P:
            t = trunk.Trunk(1.5-.2*(i % 2), 18+i*2, 40+i, flare=1.1, foot=1.8, top="bough", taper=.5, lobes=6, around=15)
            t.build()
            t.roots(1.9, .30, sides=5)
            crown.mossed(t.M, t, 20, -.2, 8., 70+i)
            crown.climb(t.M, t, 11, .3, 7., 71+i)
            R_ = [(-2.4, 12, 7, 2.6), (-.6, 13, 7, 2.4), (.9, 11.5, 7, 2.), (2.3, 14, 6, 3), (-1.5, 16.5, 5, 3)]
            e = crown.boughs(t, R_, fork=1, seed=50+i, sides=5)
            crown.beards(t.M, t, R_, 3, 60+i, 2.4)
            crown.leaves(t.M, e, "flat", 2.9, 7, 60+i, (.80, .92, .72))
            crown.moss(t.M, e, 1)
            hang.mossy(t.M, .8, low=0., seed=60+i, foot=2.4)
            P.add(k, t.M, True)
        P.put(k, x, y, None, a, "a swamp cypress")


def hearth(bar=True):
    """A ring of river stones set in clay, live coals in it. bar: two forked poles and a rail over it for a pot; without, the place stands three poles of its own."""
    import trade
    M = mesh.Mesh()
    a = np.linspace(0, 2*math.pi, 33)
    q, z = np.array([1.36, 1.22, 1.08, .96, .84, .70, .55, .0]), np.array([-.10, .035, .095, .12, .10, .045, .02, .02])
    w = 1+.05*np.sin(3*a+1)+.035*np.sin(7*a)
    X = np.stack([q[:, None]*.78*w*np.cos(a), q[:, None]*.78*w*np.sin(a), np.broadcast_to(z[:, None], (8, 33))+.022*np.sin(5*a+q[:, None]*9)*(z[:, None] > .03)], -1)
    N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))
    N = rk.unit(np.where(N[..., 2:] < 0, -N, N)+(0, 0, 1e-6))
    rk.sheet(M, rk.MUD, X, X[..., :2]/1.6, N, np.array([.6, .85, 1., .8, .45, .25, .18, .15])[:, None]*np.array([1.1, .95, .8]))
    fires.ring(M, (0, 0, .05), .70, rk.EMBER, rk.WOOD, trade.STONE, size=.17, seed=12, logs=5)
    g = rk.rng(12)
    for i in range(9):          # and some that have rolled from it
        t, r_ = g.uniform(0, 6.28), g.uniform(.95, 1.25)
        trade.stone(M, (r_*math.cos(t), r_*math.sin(t), .03), g.uniform(.05, .10), g, np.array([.95, .92, .88])*g.uniform(.6, 1.))
    if bar:          # two forked poles and the bar a pot hangs from
        for k in (-1, 1):
            decks.pole(M, (k*1.06, 0, -.5), (k*.98, .01*k, 1.50), .052, .7, 7)
            for e, l in ((.15, .30), (-.13, .24)):
                rk.tube(M, [(k*.985, 0, 1.40), (k*.985, e*.6, 1.53), (k*.99, e, 1.50+l)], [.044, .034, .022], 7, rk.STRAND, rk.LIVE*.7)
            decks.lash(M, (k*.985, 0, 1.53), (0, 0, 1.), .058, 4)
        decks.pole(M, (-1.24, .01, 1.575), (1.22, -.01, 1.60), .036, .6, 7)
        rk.wand(M, [(0, 0, 1.60), (.01, 0, 1.20), (0, 0, .84)], .013, row="rope", sides=5, col=.7)
        decks.lash(M, (0, 0, 1.585), (1., 0, 0), .042, 4)
    M.hull(np.array([(.90*math.cos(t), .90*math.sin(t), v) for t in np.arange(8)*rk.EIGHTH for v in (0, .2)]))
    return M


def lamp_arm():
    """A withy bent out from what it is bound to: its lamp hangs .72 out along x."""
    M = mesh.Mesh()
    rk.tube(M, rk.spline([(-.12, 0, -.95), (-.05, 0, -.45), (.10, 0, .02), (.42, 0, .17), (.72, 0, .06), (.76, 0, -.01)], 12), [.045, .036, .020], 5, rk.STRAND, rk.LIVE*.8)
    decks.pole(M, (-.12, 0, -4.4), (-.12, 0, -.25), .055, .75, 6)
    decks.lash(M, (-.10, 0, -.72), (0, 0, 1.), .062, 5)
    return M


def skins(L=3.2, seed=3, high=1.95, poles=True):
    """Skins laced on a line between two poles, each one of the cloth sheet's four hides."""
    from lite import mesh as m_
    M, g = m_.Mesh(), rk.rng(seed)
    for k in (-1, 1) if poles else ():
        decks.pole(M, (k*L/2, 0, -.5), (k*L/2, 0, high+.15), .055, .7, 6)
    rk.wand(M, rk.spline([(-L/2, 0, high), (0, 0, high-.07), (L/2, 0, high)], 7), .014, row="rope", sides=4)
    n = max(1, round(L/1.05))
    v0, v1 = strand.rise(rk.DYES, "hide")
    for i in range(n):
        x = -L/2+L*(i+.5)/n
        w, h, k = .98, g.uniform(1.25, 1.5), (i+seed) % 4
        u, v = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 5))
        X = np.stack([x+(u-.5)*w*(1-.06*np.sin(v*3)), .05*np.sin(v*4+i)+.05*np.sin(u*5+i)*v, high-.06-v*h-.05*np.sin(u*math.pi)], -1)
        for q in (1, -1):
            rk.sheet(M, rk.CLOTH, X+(0, q*.004, 0), np.stack([.25*(k+u), 1-(v0+(v1-v0)*v)], -1), np.broadcast_to((0, float(q), 0), X.shape), g.uniform(.8, 1.05))
    return M


def basket_lamp(r=.85, seed=5):
    """A ball of withies as big as a child, patched with scraped hide, a light in it: the hanging room's own form, small. Its hook is 3.2 over its middle's foot."""
    b = hung.Basket(r, r*2.05, ribs=6, hides=(0, 2, 4), floor=r, seed=seed, wick=(.92, .80, .62))
    b.sew = 3.4
    M = mesh.Mesh()
    old, hung.BAND = hung.BAND, r*.42
    try:
        b.skin(M, door=False)
    finally:
        hung.BAND = old
    m = mesh.Mesh().add(M, (0, 0, 1.0))
    top = np.array([0, 0, 1.0+r*1.05])
    for k in range(5):
        a = k*1.257
        p = b.at(a, b.h*.86)+(0, 0, 1.0)
        rk.wand(m, [p, (p+top)/2+(.03*math.cos(a), .03*math.sin(a), .12), top+(0, 0, .42)], .012, row="rope", sides=3, col=.7)
    rk.wand(m, [top+(0, 0, .38), (.02, 0, 2.5), (0, 0, 3.3)], .022, row="rope", sides=5, col=.75)
    hang.bound(m, top+(0, 0, .42), (0, 0, 1.), .035, 4, .012, .6, 8)
    return m
