"""The Chime-Keepers' pool: two of the old leaning pillars with a street hung between them, and at their feet a ring of stone houses mended in new reed,
a round quay, a drowned house and a boat. Argonians live here. Rooms: the relic-smith's shop, its wet cellar, and the guest-house."""
import math

import numpy as np

import ko_deep as Q
import ko_dress as X
import ko_green as L_
import ko_gear as G
import ko_metal as T
import ko_stone as K
from ko_base import (BEAD, CLAY, CLOTH, COPPER, FIELD, GOODS, IRON, METAL, NEW, OLD, PAVE, REED, STONE, TIMBER, WOOD, Mesh, cord, craft, cuboid, heap, skin, stones, tone, wave)
from lite import cover, wares, works
from site_ import D, FOOT, LOW, Scene, Space, piece

RQ = 15.                                                  # the quay's edge: water inside it
LEVEL = 1.15                                              # the quay's top over the water
SHOP = [dict(a=-90, w=1.15, h=2.15), dict(a=-38, w=1.5, h=1.15, z=.98, square=True), dict(a=90, w=.5, h=.7, z=1.35), dict(a=190, w=.5, h=.7, z=1.35)]
GUEST = [dict(a=-90, w=1.15, h=2.15), dict(a=-140, w=.6, h=.8, z=1.2), dict(a=-20, w=.6, h=.8, z=1.2), dict(a=60, w=.5, h=.7, z=1.35)]
HOMES = (("Shop", 4.5, 128, 21.6), ("Guest", 4.5, 66, 21.8), ("Small", 3.3, 98, 26.0), ("Small", 3.3, 164, 22.), ("Small", 3.3, 26, 22.6))


def ground(x, y):
    r = np.hypot(x, y)
    a = np.degrees(np.arctan2(y, x))
    n = wave(np.stack([x, y, 0*x], -1), 5., 7)
    land = LEVEL+np.interp(r, [RQ, 28, 36, 60], [0, 0, .5, .8])+.12*n*np.clip((r-29)/4, 0, 1)-.07*(r < RQ+3.1)
    side = np.clip((np.abs((a-96+180) % 360-180)-88)/16, 0, 1)      # land to the north, open water to the south
    low = -1.9+.15*n
    pool = np.interp(r, [0, 10, RQ-.3], [-2.4, -2.2, -1.7])
    z = np.where(r < RQ+1.3, pool, land*(1-side)+low*side)
    return z


def keepers(r, h, holes, seed, chimney=None, rise=None):
    """A Chime-Keepers' house: the old stone below, limed inside, and a new reed cap; mats on its wall, a roll of cloth over the door."""
    m = K.drum(r, h, holes=holes, side="out", seed=seed, moss=.12)
    m.add(K.mend(r+1.05, h-.08, rise or r*.92, seed))
    q = r+.6+.09
    for q0 in holes:
        if q0.get("z", 0) > .9 and not q0.get("square"):
            a = q0["a"]*D
            p = np.array([math.cos(a), math.sin(a)])
            t = np.array([-p[1], p[0]])
            c = p*(q+.10)
            cover.mat_over(m, [np.r_[c-t*.45, q0["z"]+q0["h"]+.14], np.r_[c+t*.45, q0["z"]+q0["h"]+.14], np.r_[c+t*.45+p*.42, q0["z"]+q0["h"]*.45], np.r_[c-t*.45+p*.42, q0["z"]+q0["h"]*.45]], NEW, out=(*p, .4), sag=.02, fringe=.08)
            for s_ in (-.38, .38):                           # the shade stands on two sticks let into the wall
                w_ = c+t*s_
                craft.member(m, np.r_[w_-p*.24, q0["z"]+q0["h"]*.62], np.r_[w_+p*.36, q0["z"]+q0["h"]*.55], .032, .032, TIMBER, "beam0", arris=.004)
    a = -90*D
    for s in (-1, 1):                                    # a porch of two bent poles and a mat roof
        x = s*.98
        craft.member(m, (x, -q-1.35, -.1), (x*.96, -q-1.2, 2.12), .09, .09, TIMBER, "beam0", arris=.014)
        craft.member(m, (x*.96, -q-1.28, 2.10), (x*.9, -q+.05, 2.42), .07, .07, TIMBER, "beam1", arris=.01)
        craft.turns(m, (x*.96, -q-1.21, 2.06), (0, 0, 1), .09, .09, 4, .012, NEW)
        T.tube(m, (x*.5, -q-1.20, 2.15), .34+.1*(s > 0), .022, seed+s+2)
    craft.member(m, (-1.12, -q-1.2, 2.16), (1.12, -q-1.2, 2.16), .07, .07, TIMBER, "beam0", arris=.01)
    cover.mat_over(m, [(-1.15, -q+.02, 2.50), (1.15, -q+.02, 2.50), (1.15, -q-1.42, 2.18), (-1.15, -q-1.42, 2.18)], NEW, out=(0, -.2, 1), sag=.05, fringe=.14)
    for j, (a, hi, w) in enumerate(((-52+seed % 5*4, 1.9, 1.3), (60, 2.1, 2.2), (150-seed % 3*9, 2.0, 2.0), (-160, 1.7, 1.5))):
        L_.climb(m, q-.02, h, a, min(hi, h-.3), w, seed+j, holes=[(q0["a"]-18, q0.get("z", 0)-.1, q0["a"]+18, q0.get("z", 0)+q0["h"]+.3) for q0 in holes])
    X.hang(m, X.herbs(.8, 3, seed, .34, .78), (1.62, -q-.38+.18, 1.72), .28)
    if chimney:
        c = K.chimney(chimney[1], .36, seed)
        m.add(c, ((r-.1)*math.cos(chimney[0]*D), (r-.1)*math.sin(chimney[0]*D), h-.2))
    return m


def awning(corners, colour, seed=0):
    """A dyed cloth of the Chime-Keepers over four corners."""
    return X.awning(corners, colour, seed)


def models():
    piece("ShopHouse", lambda: keepers(4.5, 2.6, SHOP, 51, (150, 3.6), 3.7), big=True)
    piece("GuestHouse", lambda: keepers(4.5, 2.6, GUEST, 52, (30, 3.6), 3.9), big=True)
    piece("SmallHouse", lambda: keepers(3.3, 2.4, [dict(a=-90, w=1.05, h=2.05), dict(a=-10, w=.45, h=.62, z=1.25), dict(a=190, w=.45, h=.62, z=1.25)], 53, None, 2.9), big=True)
    def openhouse():                                    # a mended house with no leaf in its doorway: a net store, open to whoever passes
        h = [dict(a=-90, w=1.5, h=2.05), dict(a=-10, w=.45, h=.62, z=1.25), dict(a=190, w=.45, h=.62, z=1.25)]
        m = K.drum(3.3, 2.4, holes=h, side="both", seed=57, moss=.12, cap=False, near=(False, False)).add(K.mend(4.35, 2.32, 2.9, 57, fine=False)).add(K.disc(Mesh(), 3.42, .03, seed=5))
        m.shade(lambda P, N: np.where(np.hypot(P[:, 0], P[:, 1]) < 3.36, .40, 1.))          # under its roof it is dim
        return K.bench(m, 3.27, 30, 150, seed=4)
    piece("OpenHouse", openhouse, big=True)
    piece("DoorFlap", lambda: K.leaf(1.15, 2.13, "hide", 2))
    piece("DoorFlapS", lambda: K.leaf(1.05, 2.03, "hide", 3))
    piece("Drowned", lambda: K.drum(3.3, 2.7, holes=[dict(a=-90, w=1.05, h=2.1), dict(a=100, w=.42, h=.6, z=1.3)], top=K.broken(4, 2.7, 1.5, 200, 290), seed=54, wet=2.0, moss=.6, near=(False, False)).add(K.bench(K.disc(Mesh(), 3.4, .02, seed=3), 3.25, 20, 150)).add(G.hearth(cold=True)), big=True)
    piece("Quay", lambda: quay())
    piece("Rubble", lambda: (lambda m: (heap(m, (0, 0, 0), 1.7, .5, 22, np.random.default_rng(3), (.16, .6)), m)[1])(Mesh()))
    piece("QuaySteps", lambda: K.steps(9, 2.4, .22, .34, seed=9, moss=.6))
    l0, l1 = (3.0, 0.), (3.0, 0.)
    piece("PillarStair", lambda: K.pillar(8.6, 1.55, (2.6, 0), True, 200, 1.4, 3)[0], big=True)          # its head comes out a quarter turn from where the street leaves, so that nobody climbs into the deck
    piece("PillarPlain", lambda: K.pillar(8.6, 1.55, (2.6, 0), False, seed=5)[0])
    piece("PillarTop", pillartop)
    piece("Stall", lambda: stall())
    piece("Forge", lambda: G.forge(3))
    piece("Moulds", lambda: G.moulds(8, 2.8, 4))
    piece("Boat", lambda: works.boat(5.4, 1.45, .58, TIMBER, "lapped", NEW))
    for i in range(5):
        piece(f"Line{i}", lambda i=i: lines(i))
    for i in range(3):
        piece(f"Hung{i}", lambda i=i: X.basket_house((1.35, 1.55, 1.25)[i], (2.0, 2.2, 1.9)[i], i*3), big=True)
    for i, w in enumerate(WASH):
        piece(f"Wash{i}", lambda i=i, w=w: X.washing(np.array(w[0])-w[0], np.array(w[1])-w[0], .3, w[2], i+3))
    piece("LampPost", lamppost)
    piece("Menhir0", lambda: K.menhir(3.4, 1.05, .6, 2, (-.12, .1), "tri0"))
    piece("EelPen", eelpen)
    piece("Shrine", shrine)


def quay():
    m = K.terrace(RQ, 3.0, 0, 15, t=.8, seed=6, out=False, moss=.35, wet=2.05, near=(False, False))
    g = np.random.default_rng(4)
    f = lambda s, r: np.stack([r*np.cos(s/RQ), r*np.sin(s/RQ), 3.02+0*s], -1)
    from ko_base import box
    skin(m, PAVE, box(0, RQ+.45, 15*D*RQ, RQ+3.2), f, 1.3, flip=True, tint=lambda P, s, z: .86+.12*wave(P, 1.8, 3), near="far")
    m.hull([(q*math.cos(a), q*math.sin(a), z) for a in (0, 7.5*D, 15*D) for q in (RQ, RQ+3.3) for z in (2.2, 3.02)])
    if True:
        craft.member(m, (RQ+.42, .3, 2.7), (RQ+.36, .3, 3.72), .20, .20, TIMBER, "beam0", arris=.03)
        T.tie(m, (RQ+.38, .3, 3.4), (0, 0, 1), .12, 4, .016)
    return m


def pillartop():
    """What the Chime-Keepers have put on a pillar's head: a reed sunshade on poles, cables made fast, chimes at its rim."""
    m = Mesh()
    for a in (45, 135, 225, 315):
        x, y = 1.12*math.cos(a*D), 1.12*math.sin(a*D)
        craft.member(m, (x, y, -.05), (x*1.02, y*1.02, 2.3), .09, .09, TIMBER, "beam0", arris=.014)
        m.solid((x, y, 1.1), (.12, .12, 2.3))
    m.add(K.mend(1.75, 2.18, 1.15, 5))
    for i in range(6):
        a = i*math.pi/3
        T.tube(m, (1.6*math.cos(a), 1.6*math.sin(a), 2.28), .35+.09*(i % 3), .024, i)
    for z in (-.5, -.8):
        T.tie(m, (-.05, 0, z), (0, 0, 1), 1.44, 2, .035)
    return m


def stall():
    m, c = G.stall(2.4, 1.1)
    m.add(awning(c, "red", 2))
    return m


def lines(only):
    """Cables from the pillars' heads to the houses and the quay, with chimes, lamps' hooks and dyed streamers. In the scene's own metres."""
    m = Mesh()
    a, b = np.array(PA)+[0, 0, 9.9-1.6], np.array(PB)+[0, 0, 9.9-1.6]
    ends = [(a, (-13.2, 17.0, 5.4), 1.2), (a, (-20.6, 5.6, 4.9), 1.3), (b, (8.8, 19.8, 5.6), 1.1), (b, (19.4, 10.2, 4.9), 1.2), (a, (-4.2, 26.2, 5.0), 2.2)]
    for i, (p, q, sag) in enumerate(ends):
        if i != only:
            continue
        L = T.span(p, q, sag, 14)
        T.wire(m, L, .026)
        for j in range(2, 13, 2):
            if (i+j) % 3:
                m.add(T.cluster(3, .5+.1*(j % 4), .09, i*5+j), L[j])
            else:
                T.string(m, L[j], L[j]-[0, 0, 1.0+.1*j], 0, .14, i+j, (.03, .05), .008)
    return m


def lamppost():
    m = Mesh()
    P = [np.array([0, 0, -.2]), np.array([.03, 0, 1.2]), np.array([.0, 0, 2.3]), np.array([.25, 0, 2.75]), np.array([.62, 0, 2.8])]
    for p, q in zip(P, P[1:]):
        craft.member(m, p, q, .09, .09, TIMBER, "beam0", arris=.014)
    l, _ = T.lamp(3, .55)
    m.add(l, (.6, 0, 2.77))
    T.tie(m, (0, 0, 2.25), (0, 0, 1), .06, 4, .012)
    m.solid((0, 0, 1.2), (.12, .12, 2.6))
    return m


def eelpen():
    m = Mesh()
    for i in range(4):
        a, b = i*math.pi/2, (i+1)*math.pi/2
        p, q = (1.1*math.cos(a), 1.1*math.sin(a)), (1.1*math.cos(b), 1.1*math.sin(b))
        cover.wattle(m, p, q, -1.3, .45, NEW, TIMBER, gap=.42, seed=i)
    return m


def fishpen():
    """A round pen of woven withies standing in the pool, its stakes of unlike height, bound with cord; a landing net leans in it."""
    m, n = Mesh(), 11
    A = np.linspace(0, math.tau, n+1)
    for i in range(n):
        cover.wattle(m, (1.15*math.cos(A[i]), 1.15*math.sin(A[i])), (1.15*math.cos(A[i+1]), 1.15*math.sin(A[i+1])), -1.3, .40+.05*math.sin(i*2.1), NEW, TIMBER, gap=.32, seed=i)
        if i % 2 == 0: craft.member(m, (1.22*math.cos(A[i]), 1.22*math.sin(A[i]), -1.9), (1.25*math.cos(A[i]), 1.25*math.sin(A[i]), .78+.16*math.sin(i*3.1)), .085, .085, TIMBER, "beam0", arris=.014, seed=i); cord(m, (1.22*math.cos(A[i]), 1.22*math.sin(A[i]), .30), (0, 0, 1), .10, .10, 4, .012)
        craft.rope(m, [(1.17*math.cos(a), 1.17*math.sin(a), .41+.05*math.sin(i*2.1)) for a in np.linspace(A[i], A[i+1], 4)], .022, NEW, sides=5, tail=False)
    return m


def mooring():
    """Posts in the pool, bound with wire, and fish traps hung over the water from a rail between two of them."""
    m = Mesh()
    for i, (x, y) in enumerate(((-9.6, -3.2), (-8.0, -4.4), (8.8, -4.6), (10.2, -3.0), (6.4, -7.2), (-2.2, -9.8))):
        craft.member(m, (x, y, -2.6), (x+.08*math.sin(i), y, .95+.2*(i % 3)), .20, .20, TIMBER, "beam0", arris=.03, seed=i)
        T.tie(m, (x, y, .55), (0, 0, 1), .13, 4, .016)
        m.solid((x, y, -.8), (.22, .22, 3.6))
    for a, b in (((-9.6, -3.2, .85), (-8.0, -4.4, 1.0)), ((8.8, -4.6, 1.0), (10.2, -3.0, .85))):
        craft.member(m, a, b, .08, .08, TIMBER, "beam1", arris=.01)
        for t in (.3, .7):
            p = np.array(a)+(np.array(b)-np.array(a))*t
            T.wire(m, [p, p-[0, 0, .22]], .008, sides=3)
            m.add(X.creel(.62, .14, int(t*10)), p-[0, 0, .46])
    return m


def shrine():
    """The smiths' shrine to Z'en: an old Kothringi stone with an open hand, new beads and a mat before it."""
    m = K.menhir(1.9, .95, .5, 9, (0, .08), "hand")
    for s in (-1, 1):
        craft.member(m, (s*.34, -.10, 1.70), (s*.34, -.36, 1.74), .03, .03, COPPER, "bar", arris=.004)
        T.string(m, (s*.34, -.33, 1.735), (s*.42, -.37, .5), .02, .11, 3+s, (.02, .036))
    stones(m, [cuboid((0, -.62, -.08), (1.1, .5, .40), 0)], STONE, .95, .03, .008)
    m.solid((0, -.62, .1), (1.1, .5, .42))
    return m


WASH = (((-14.5, 13.8, 3.75), (-9.6, 17.6, 3.75), 6), ((9.5, 20.0, 3.9), (15.8, 15.4, 3.8), 6), ((-1.8, 21.6, 3.7), (4.4, 21.2, 3.7), 5), ((-5.5, 7.6, 5.0), (.6, 7.4, 4.6), 4))      # lines of dyed cloth: from, to, how many
PA, PB = (-7.2, 4.6, -1.6), (7.6, 3.8, -1.6)


def build():
    models()
    S = Scene("pool", (0, 200), ground, title="The Chime-Keepers' pool", hour="late afternoon")
    S.water = 0.
    for a in range(0, 195, 15):
        if a == 90:
            continue
        S.put("Quay", 0, 0, LEVEL-3.02, a*D, "the round quay")
    S.put("Quay", 0, 0, LEVEL-3.02, 90*D, "the round quay")
    for a in (-2, 197): S.put("Rubble", (RQ+1.)*math.cos(a*D), (RQ+1.)*math.sin(a*D), -1.9, a, "the quay's broken end")
    S.put("Rubble", 4.6, 13.1, -1.95, .4, "stones fallen from the quay, under water"); S.put("QuaySteps", (RQ-3.1)*math.cos(80*D), (RQ-3.1)*math.sin(80*D), LEVEL-9*.22+.01, 80*D-math.pi/2, "steps into the pool")
    for (n, r, a, q), key, leaf in zip(HOMES, ("ShopHouse", "GuestHouse", "SmallHouse", "SmallHouse", "SmallHouse"), ("DoorFlap", "DoorFlap", "DoorFlapS", "DoorFlapS", "DoorFlapS")):
        x, y, yaw = q*math.cos(a*D), q*math.sin(a*D), a*D-math.pi/2+(.0 if n != "Small" else .15)
        S.put(key, x, y, LEVEL, yaw, "a mended house")
        w = 1.15 if n != "Small" else 1.05
        d = np.array([math.sin(yaw), -math.cos(yaw)])
        c = np.array([math.cos(yaw), math.sin(yaw)])
        p = np.array([x, y])+d*(r+.34)-c*w/2
        if n != "Small":
            S.put(leaf, *p, LEVEL, yaw, "a door", door=f"pool/{n.lower()}/out")
            S.doors.append(dict(id=n.lower(), slot=f"pool/{n.lower()}/out", building=key, key=leaf, to=dict(Shop="RelicSmith", Guest="GuestHouse")[n], at=[*(p+c*w/2), LEVEL], turn=yaw, arrival=[*(p+c*w/2+d*1.3), LEVEL], w=w, h=2.13))
        else:
            mine = a == 98
            if mine:
                S.put(leaf, *p, LEVEL, yaw, "the rope-weaver's door", door="pool/neighbour/out")
            else:
                next(q for q in reversed(S._refs) if q["key"] == "SmallHouse")["key"] = "OpenHouse"
                store(S, x, y, yaw, a)
            if mine:
                S.doors.append(dict(id="neighbour", slot="pool/neighbour/out", building=key, key=leaf, to="NeighbourHouse", at=[*(p+c*w/2), LEVEL], turn=yaw, arrival=[*(p+c*w/2+d*1.3), LEVEL], w=w, h=2.03))
    S.put("Drowned", -3.8, 9.6, -2.0, 2.4, "a drowned house, now a cellar"); piece("FishPen", fishpen); S.put("FishPen", 3.4, 9.2, -.0, .3, "a pen of eels")
    for (x, y, z), k, lean in ((PA, "PillarStair", math.pi), (PB, "PillarStair", 0.)):
        S.put(k, x, y, z-.6, lean+(.25 if lean else -.2), "an old leaning pillar")
    top = lambda P, a: np.array([P[0]+2.6*math.cos(a), P[1]+2.6*math.sin(a), P[2]-.6+8.6])
    ta, tb = top(PA, math.pi+.25), top(PB, -.2)
    for t, a in ((ta, .3), (tb, 0)):
        S.put("PillarTop", *t, a, "a sunshade on the pillar's head")
    mid, d = (ta+tb)/2, tb-ta
    yaw = math.atan2(d[1], d[0])
    n = max(1, round((np.hypot(*d[:2])-2.4)/8.6))
    span_ = float(np.hypot(*d[:2]))
    def streetdeck():                                        # the street, with what hangs on it between the houses
        q, lamp = X.street(span_-2.5, 2.0, .55, 4, 8, [(t-.5)*span_ for t in (.09, .36, .40, .64, .675, .93)])
        S.lantern = lamp
        return T.deck(span_-2.5, 2.0, .55, 3, hung=1.9).add(q)
    piece("StreetDeck", streetdeck, big=True)
    S.put("StreetDeck", *(mid+[0, 0, .03]), yaw, "the hung street")
    for i, t in enumerate((.27, .745)):                                     # houses hung under the street, each by its own cable from the deck's
        q, r = ta+(tb-ta)*t, (1.35, 1.55, 1.25)[i]
        z = q[2]-4*.55*t*(1-t)-.42-1.9*r
        S.put(f"Hung{i}", q[0], q[1], z, (.25, -.2, .1)[i], "a hung house of reed")
        S.fire(f"hung{i}", "candle", (q[0], q[1], z-.3), None, f"Hung{i}", what="a lamp in a hung house's window")
    for i, w in enumerate(WASH):
        S.put(f"Wash{i}", *w[0], 0, "dyed cloth drying on a line")
    for i in range(5):
        S.put(f"Line{i}", 0, 0, 0, 0, "cables and chimes")
    S.put("Stall", 12.6*math.cos(112*D)*1.42, 12.6*math.sin(112*D)*1.42-.4, LEVEL, 112*D-math.pi/2+.3, "a bead-seller's stall")
    S.put("Forge", -19.6, 11.9, LEVEL, 2.2, "the smith's forge"); S.put("Moulds", -21.4, 14.2, LEVEL+.02, .6, "moulds for new tubes")
    S.fire("forge", "forge", (-19.6, 11.9, LEVEL+.80), .8, "Forge", what="the relic-smith's fire")
    for i, (x, y, a) in enumerate(((-9.6, 14.4, 2.2), (1.6, 17.6, 1.4), (12.6, 11.2, .8), (-16.4, 5.4, 2.8), (17.6, 2.7, .0))):
        S.put("LampPost", x, y, LEVEL, a, "a lamp")
        S.fire(f"lamp{i}", "candle", (x+.6*math.cos(a), y+.6*math.sin(a), LEVEL+2.77-.50), None, "LampPost", what="an oil lamp")
    for i, t in enumerate((ta, tb)):
        S.fire(f"top{i}", "candle", (t[0], t[1], t[2]+1.9), None, "PillarTop", what="a lamp under the sunshade")
    piece("SunkRing", lambda: K.drum(2.5, 2.25, .72, top=K.broken(4, 2.25, .8, 30, 170), seed=14, moss=.7, wet=1.7, near=("afar", "afar"))); S.put("SunkRing", -3.9, -8.9, -1.62, 1.1, "the ring of a drowned house")
    piece("Mooring", mooring, big=True); S.put("Mooring", 0, 0, 0, 0, "mooring posts and what is tied to them")
    S.put("Boat", 8.7, 9.6, 0, -.72, "a boat"); S.put("Boat", -12.2, .8, 0, 1.9, "a boat")
    S.put("Shrine", 4.6, 27.6, None, 0, "the smiths' shrine"); S.put("Menhir0", -13.8, 26, None, .5, "a standing stone")
    S.views = {"from the water": ((3.5, -19, 1.9), (0, 10, 4.2), 24), "on the quay": ((13.6, 12.6, 2.95), (-6, 17, 3.2), 22), "on the hung street": ((ta[0]+2.5, ta[1]-.1, ta[2]+1.45), (tb[0], tb[1]+1.4, tb[2]+.6), 20), "at the smith's": ((-12.6, 9.4, 2.95), (-19.5, 13.6, 2.2), 20), "under the pillars": ((-1.5, -3.5, 1.7), (-8, 9, 5.0), 20), "from the air": ((26, -18, 21), (0, 12, 2), 28), "from the land": ((-9.5, 31, 4.6), (3, 12, 4.2), 22)}
    clear = [(22.*math.cos(a*D), 22.*math.sin(a*D), 5.4) for a in (128, 66)]+[(26*math.cos(98*D), 26*math.sin(98*D), 4.4), (22*math.cos(164*D), 22*math.sin(164*D), 4.4), (22.6*math.cos(26*D), 22.6*math.sin(26*D), 4.4), (26, -18, 8), (-9.5, 31, 3)]+[(16.6*math.cos(a*D), 16.6*math.sin(a*D), 2.0) for a in range(0, 190, 6)]
    S.grow(FOOT, [(q*math.cos(a*D), q*math.sin(a*D)) for a in range(8, 184, 4) for q in (19.4, 25.2, 28.4)], 3, [(x, y, r-.9) for x, y, r in clear])
    S.grow((("reed", 1.4, 2.4), ("reed", 1.0, 2.0), ("lily", .2, .4)), [(q*math.cos(a*D)+.6*math.sin(a*3), q*math.sin(a*D)+.5*math.cos(a*5)) for a in (*range(-38, 8, 5), *range(182, 226, 5)) for q in (15.5, 17.2, 19.)], 12, clear)
    S.grow((("lily", .2, .4), ("lily", .15, .3)), [(-7.5+.9*math.sin(i*2.3)*2, -11.+1.1*(i % 4)) for i in range(12)]+[(7.5+1.6*math.sin(i*1.9), -10.+1.2*(i % 4)) for i in range(10)], 13)
    S.grow(LOW, [((29+3*(i % 3))*math.cos(a*D), (29+3*(i % 3))*math.sin(a*D)) for i, a in enumerate(range(4, 190, 4))], 5, clear)
    S.grow((("tree", 12., 13.), ("tree", 11.5, 13.), ("tallpalm", 11., 15.)), [((29.6+2.4*(i % 2))*math.cos(a*D), (29.6+2.4*(i % 2))*math.sin(a*D)) for i, a in enumerate(range(6, 186, 6))], 9, [(-9.5, 31, 3.4), (26, -18, 8)])
    S.forest(29, 66, 130, 51, gaps=[(192, 348)], clear=clear)
    for i, (k, x, y, h) in enumerate((("fern", -9, 26.5, .8), ("fern", 13, 26.4, .8), ("shrub", -25, 16, 1.4), ("leafy", 20.5, 18, 1.4), ("banana", -18.5, 25.8, 5.5), ("tree", 14, 33, 11), ("tree", -22, 30, 12), ("tallpalm", 27, 18, 13), ("fern", 7.8, 26, .7), ("flowering", 2.4, 27.8, 1.2))):
        S.plants.append(dict(id=f"pool/p{i}", kind=k, at=[x, y, S.g(x, y)], tall=h))
    yards(S)
    shop(S)
    cellar(S)
    guest(S)
    neighbour(S)
    return S


def store(S, x, y, yaw, a):
    """A mended house with an open doorway: nets, jars and rope for the boats."""
    n = "NetStore" if a == 164 else "ReedStore"
    R = Space(S, n, "An open store", "a mended house with no door, where the town keeps "+("its nets and jars" if a == 164 else "its reed and rope"), "store", "the town", by="Chime-Keepers", outdoors=(x, y, LEVEL+.03), zone=(-2.7, -2.7, 2.7, 2.7), tall=2.3)
    d = np.array([math.sin(yaw), -math.cos(yaw)])
    R.arrival = [*(d*2.4), 0, math.atan2(d[0], -d[1])]
    P = (("fish basket", "tall jar", "wide jar", "wide jar", "rope coil", "store barrel"), ("wicker basket", "rope coil", "short firewood", "tied sack", "murk jar", "crate"))[a != 164]
    for i, (p, w) in enumerate(zip(P, (60, 100, 122, 144, -20, 178))):
        b = w+math.degrees(yaw)
        role = "container" if p == "store barrel" else "store"
        q = 2.05 if 25 < w < 155 else 2.75
        R.stand(f"n{i}", p, role, q*math.cos(b*D), q*math.sin(b*D), b+180, ("for the morning's catch", "pitch for the boats", "salt", "sap", "wire rope, spliced", "water")[i], **(dict(owner="the town", contents="stores", lock=0) if role == "container" else {}))
    b = 90+math.degrees(yaw)
    R.spot("bench", "top", 3.05*math.cos(b*D), 3.05*math.sin(b*D), .44, b*D+math.pi/2, (1.8, .36, .9), True)
    R.goods("tools", "bench", "tools", "a hammer, a cracked bowl and a candle", "hammer|bowl|candle", "few")
    R.left += [dict(id="open", at="zone:A", why="room to spread a net")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="old stone") for q in "nesw"]


def yards(S):
    Y = Space(S, "SmithYard", "The relic-smith's yard", "an open forge on the quay, where old Kothringi iron is cleaned and new chimes are cast", "works", "the relic-smith", by="Chime-Keepers", outdoors=(-19.0, 11.0, LEVEL), zone=(-4.2, -3.2, 3.4, 4.4), tall=3.5)
    Y.arrival = [2.6, .4, 0, 1.4]
    for i, (p, r, x, y, a, why, k) in enumerate((("anvil", "station", 1.0, 2.1, -20, "within a step of the fire", dict(user="the relic-smith", must=True)), ("grindstone", "station", 1.9, -1.2, 160, "to take off five hundred years of rust", dict(user="the relic-smith")), ("wide jar", "store", -2.9, 1.4, 0, "charcoal", {}), ("crate", "store", 2.5, 3.4, 180, "relics as the divers bring them", {}), ("rope coil", "store", -1.6, -2.4, 0, "wire, drawn and coiled", {}), ("store barrel", "container", -2.7, .2, 0, "water for the quench", dict(owner="the relic-smith", contents="stores", lock=0)), ("stool", "seat", .4, -2.1, 90, "for whoever waits", {}), ("tied sack", "store", 1.7, 3.6, 180, "clay for the moulds", {}), ("fish basket", "store", 2.5, -2.4, 180, "her supper", {}))):
        Y.stand(f"y{i}", p, r, x, y, a, why, **k)
    Y.goods("mended", "y5", "tools", "a hammer and tongs on the lid", "hammer|tong", "few")
    Y.left += [dict(id="work", at="zone:A", why="room to swing a hammer, and the quay's own way")]
    B = Space(S, "BeadStall", "The bead-seller's stall", "rings and strings of beads under a red cloth, by the steps into the pool", "works", "the bead-seller", by="Chime-Keepers", outdoors=(12.6*math.cos(112*D)*1.42, 12.6*math.sin(112*D)*1.42-.4, LEVEL), zone=(-2.6, -2.2, 2.6, 2.2), tall=2.6)
    B.arrival = [.4, -2.0, 0, 0]
    t = 112*D-math.pi/2+.3
    B.spot("counter", "top", -.0-.2*math.sin(t)*-1, -.2*math.cos(t), .92, t+math.pi, (2.2, .55, .9), True)
    B.goods("wares", "counter", "for sale", "silver and glass on a cloth: necklaces, rings, garnets", "silver jeweled necklace|bronze emerald necklace|gem garnet|gem amethyst|silver garnet ring|glazed bowl", "full")
    for i, (p, r, u, v, a, why, k) in enumerate((("stool", "seat", .2, 1.0, 0, "she sits to string", {}), ("small chest", "container", 1.0, .75, 0, "her silver", dict(owner="the bead-seller", contents="stock", lock=3)), ("wicker basket", "store", -1.0, .8, 0, "beads by the measure", {}), ("rush rug", "dressing", .0, 1.75, 0, "to kneel on", {}))):
        x, y = u*math.cos(t)-v*math.sin(t), u*math.sin(t)+v*math.cos(t)
        B.stand(f"b{i}", p, r, x, y, a+math.degrees(t)-90, why, **k)
    B.left += [dict(id="way", at="zone:A", why="the quay's way runs past")]


def inner(name, r, holes, seed, rise, glass=()):
    piece(name+"In", lambda: K.drum(r, 2.6, holes=holes, side="in", seed=seed, moss=0, lime=1.95, glass=glass).add(K.disc(Mesh(), r+.12, 0, seed=seed, near="body")), big=True)
    piece(name+"Roof", lambda: K.dome(r+1.05, 2.52, rise, seed=seed, stock=NEW, knot=False, beam=r+.02), big=True)


def shop(S):
    inner("Shop", 4.5, SHOP, 51, 3.7)
    R = Space(S, "RelicSmith", "The relic-smith's shop", "a limed round room where old Kothringi arms are mended, hung and sold, with the smith's bed behind a mat", "works", "the relic-smith", by="Chime-Keepers", ambient=.075, tall=3.2)
    R.put("ShopIn"); R.put("ShopRoof"); piece("ShopDress", shopdress, big=True); R.put("ShopDress"); R.lights.append(dict(id="roof", kind="glow", at=[0, 0, 3.0], radius=6.5, strength=.55, colour=[1., .78, .50], shadow=False, fixture="lamplight thrown back by the reed"))
    piece("Counter", lambda: counter()); piece("RackS", lambda: G.rack(1.7, 1.75, 2)); piece("WorkBench", lambda: G.workbench(1.9)); piece("Screen", lambda: works.screen(2.2, 1.9, NEW, TIMBER, "weave", broken=.03)); piece("HatchRim", hatch); piece("CurShelf", lambda: G.curved_shelf(4.5, -17, 17, (.9, 1.4)))
    R.door("shop/in", 0, -4.8, 0, 90, 1.15, 2.13, "pool", "out to the quay", leaf="DoorFlap", partner="pool/shop/out")
    R.put("Counter", .35, -.55, 0, 0, "the counter"); R.spot("counter", "top", .35, -.55, .94, math.pi, (2.5, .55, .8), True)
    R.round("RackS", 4.42, 160, 0); R.by_wall("blades", "weapon rack", "store", 4.42, 16, "restored blades and harpoons, racked for a buyer to try"); R.goods("onrack", "blades", "for sale", "blades and shields he has cleaned", "kothringi heavy shield|iron dagger|kothringi wheel shield|iron dagger", "full"); R.put("CurShelf", 0, 0, 0, 52*D)
    R.spot("shelfA", "top", 4.31*math.cos(52*D), 4.31*math.sin(52*D), .90, 52*D+math.pi/2, (2.2, .30, .44), True); R.spot("shelfB", "top", 4.31*math.cos(52*D), 4.31*math.sin(52*D), 1.40, 52*D+math.pi/2, (2.2, .30, .44), True)
    R.round("WorkBench", 4.30, 91, 0, "his bench"); R.spot("bench", "top", 0, 3.93, .88, math.pi, (1.7, .6, .8), True)
    R.put("Screen", -2.55, .75, 0, 1.05, "a screen of reed before the bed")
    piece("ScreenLow", lambda: works.screen(1.5, 1.35, NEW, TIMBER, "weave", broken=.02, seed=4).add(X.hanging_cloth(1.2, .95, "red", 31), (0, -.03, 1.36))); R.put("ScreenLow", 3.0, -.55, 0, -1.25, "a screen with a red cloth on it, between the shop's front and the racks")
    for i, a in ((1, 160),):
        R.spot(f"rackf{i}", "top", 4.22*math.cos(a*D), 4.22*math.sin(a*D), .10, a*D+math.pi/2, (1.5, .26, 1.3), True)
        R.goods(f"arms{i}", f"rackf{i}", "for sale", "restored shields, stood on their rims" if i == 0 else "corroded blades still to be cleaned, and a wheel shield", "kothringi wheel shield|kothringi heavy shield|kothringi bone shield" if i == 0 else "corroded sword blade|kothringi wheel shield|corroded sword hilt|kothringi heavy shield|corroded sword blade", "full")
    R.put("HatchRim", 2.3, -2.55, 0, .5-math.pi/2, "the way down to the wet cellar")
    R.door("shop/hatch", 2.3, -2.55, 0, 150, .9, .9, "WetCellar", "down to the wet cellar", kind="trap", partner="pool/cellar/up")
    R.by_wall("bed", "sleeping pallet", "bed", 4.4, 196, "behind the screen, out of the customers' sight", user="the relic-smith", must=True) if False else R.stand("bed", "sleeping pallet", "bed", -3.15, -.75, 20, "behind the screen, out of the customers' sight", user="the relic-smith", must=True)
    R.by_wall("chest", "household chest", "container", 4.4, 128, "the takings and the best pieces", owner="the relic-smith", contents="stock", lock=4, must=True)
    R.stand("stool", "stool", "seat", .2, .55, -90, "behind the counter", user="the relic-smith"); R.stand("stool2", "stool", "seat", -.2, 2.8, 90, "at the bench", user="the apprentice"); R.stand("rug", "woven rug", "dressing", -.1, -2.35, 90, "red, for the shop's front")
    for i, (p, a, why) in enumerate((("tall jar", 224, "oil for the blades"), ("wide jar", 236, "sand to scour with"), ("crate", -4, "ingots of tin and copper"), ("wicker basket", 73, "rags"), ("tied sack", 111, "charcoal"), ("murk jar", 248, "wax"), ("wicker basket", 210, "blades still to be cleaned"), ("small lidded basket", 218, "beads by colour"))):
        R.by_wall(f"st{i}", p, "store", 4.42, a, why)
    R.stand("lamp", "saxhleel lantern", "light", 9, 9, 0, "x") if False else None
    piece("LampR", lambda: T.lamp(4, .9)[0]); R.put("LampR", .3, -.6, 3.3); R.put("LampR", -.2, 3.0, 3.35); R.put("LampR", -3.1, -.5, 3.0)
    for i, (x, y, z) in enumerate(((.3, -.6, 3.3), (-.2, 3.0, 3.35), (-3.1, -.5, 3.0))):
        R.fires.append(dict(id=f"l{i}", kind="lantern" if i < 2 else "candle", fixture="ARGKoLampR", at=[x, y, z-.85], light=True, why="a copper bowl of oil"))
    R.lights += [dict(id="win", kind="daylight", at=[4.2*math.cos(-38*D), 4.2*math.sin(-38*D), 1.7], radius=6., strength=1., colour=[1., .84, .62], shadow=True, fixture="the shop's open window"), dict(id="win2", kind="daylight", at=[0, 4.2, 1.8], radius=3.5, strength=.5, colour=[.85, .92, 1.], shadow=False, fixture="the window")]
    R.goods("sale", "counter", "for sale", "burial masks, daggers, an axe and rings on a cloth, a bowl for the coin", "kothringi burial mask|iron dagger|axe|silver garnet ring|kothringi burial mask|bowl|iron dagger|coin|silver jeweled necklace|candle", "full")
    R.goods("tools", "bench", "tools", "hammer, tongs, a chisel and a half-cleaned mask", "hammer|tong|chisel|kothringi burial mask|bowl|nail|candle|hammer|ingot silver|crock|book: Heavy Armor Forging", "full")
    R.goods("lower", "shelfA", "for sale", "ingots of silver and corundum, pots of wax", "crock|pot|ingot silver|bowl|glazed pot|ingot corundum|crock|ingot silver|bowl|pot", "full"); R.goods("upper", "shelfB", "for sale", "glazed bowls and pots from the drowned houses, a mask between them", "glazed pot|glazed bowl|kothringi burial mask|bottle|crock|ewer|glazed pot|glazed bowl|bottle|beaker", "full")
    R.gives = [dict(kind="service", what="buys and sells restored Kothringi arms; teaches smithing"), dict(kind="treasure", what="the locked chest")]
    R.people = [dict(who="the relic-smith", at="counter", side="back", does="sells")]
    R.left += [dict(id="front", at="zone:A", why="room for customers before the counter")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="racks, shelves and windows fill it") for q in "nesw"]
    R.view("from the door", (.55, -4.1, 1.75), (-.5, 1.8, 1.25), 16); R.view("behind the counter", (-1.3, 2.6, 1.8), (1.9, -2.2, .95), 16); R.view("the arms", (-.9, -1.9, 1.7), (3.8, 1.9, 1.0), 19)


def counter():
    """A counter on two old carved stones, a plank top at .94, a mat hung on its front."""
    m = Mesh()
    stones(m, [cuboid((s*.98, 0, 0), (.36, .52, .88), 0, top=.95) for s in (-1, 1)], STONE, .95, .03, .008)
    for s in (-1, 1):
        K.disc_cut(m, (s*.98, -.275, .48), (0, -1, 0), .33, "tri0" if s < 0 else "hand")
    cover.boards(m, (-1.35, -.33), (1, 0), (0, 1), 2.7, .66, .94, TIMBER, wide=.22, thick=.055)
    cover.mat_over(m, [(-.78, -.26, .86), (.78, -.26, .86), (.78, -.27, .12), (-.78, -.27, .12)], NEW, out=(0, -1, 0), fringe=.08)
    m.solid((0, 0, .47), (2.7, .66, .94))
    return m


def hatch():
    """A ring of old stone round a square way down, its lid of reed on a frame stood open."""
    m, g = Mesh(), np.random.default_rng(3)
    C = [cuboid((x, y, -.02), s, 0) for x, y, s in ((0, -.62, (1.5, .24, .14)), (0, .62, (1.5, .24, .14)), (-.63, 0, (.24, 1.0, .14)), (.63, 0, (.24, 1.0, .14)))]
    stones(m, C, STONE, None, .02, .005, g)
    m.quad(FIELD, (-.5, -.5, .012), (.5, -.5, .012), (.5, .5, .012), (-.5, .5, .012), None, .03)
    works_ = works.ladder(1.3, TIMBER, NEW)
    m.add(works_, (0, .30, -.15))
    for y in (.50,):
        craft.member(m, (-.55, y+.08, .08), (-.55, y+.30, 1.02), .05, .05, TIMBER, "beam0", arris=.006); craft.member(m, (.55, y+.08, .08), (.55, y+.30, 1.02), .05, .05, TIMBER, "beam0", arris=.006)
        cover.mat_over(m, [(-.53, y+.27, 1.02), (.53, y+.27, 1.02), (.53, y+.06, .10), (-.53, y+.06, .10)], NEW, out=(0, -1, .2), fringe=0)
    for x, y, w, d in ((0, -.62, 1.5, .24), (0, .62, 1.5, .24), (-.63, 0, .24, 1.0), (.63, 0, .24, 1.0)):
        m.solid((x, y, .05), (w, d, .14))
    m.solid((0, .70, .5), (1.1, .1, 1.))
    return m


def cellar(S):
    piece("CellarIn", lambda: K.drum(3.3, 1.6, holes=[dict(a=160, w=.9, h=1.0, z=.3), dict(a=100, w=.9, h=1.0, z=.45), dict(a=40, w=.9, h=1.0, z=.45)], side="in", seed=61, wet=.75, moss=.3).add(K.corbel(3.3, 1.6, 1.9, 9, side="in", seed=6)).add(K.string(3.3, 1.62, 7)).add(K.string(3.3*math.sqrt(1-(.42*.985)**2.1)+.02, 1.6+1.9*.42, 8, high=.13)).add(K.string(3.3*math.sqrt(1-(.72*.985)**2.1)+.02, 1.6+1.9*.72, 9, high=.12)).add(K.disc(Mesh(), 3.42, 0, seed=9)), big=True)
    piece("NicheBack", lambda: K.drum(3.85, 1.7, .1, side="in", seed=62, a0=0, a1=190, moss=.2, foot=False, cap=False))
    piece("CellarStage", stage); piece("LadderC", lambda: works.ladder(3.0, TIMBER, NEW)); piece("ShelfW", lambda: G.curved_shelf(3.3, -26, 26, (.85, 1.3)))
    R = Space(S, "WetCellar", "The wet cellar", "a drowned house under the shop: a dry stage of planks, jars in rows, and eels in the black water", "store", "the relic-smith", by="Chime-Keepers", ambient=.05, tone=(.75, .92, 1.), tall=2.6, exposure=.9, zone=(-3.0, -3.0, 3.0, 3.0))
    R.put("CellarIn"); piece("CellarDress", cellardress, big=True); R.put("CellarDress"); R.put("NicheBack"); R.put("CellarStage"); R.put("LadderC", 1.5, -2.05, .78, .6); R.put("ShelfW", 0, 0, .1, -20*D); R.put("EelPen", -1.35, 1.2, .62, .4, "a pen of eels")
    R.water = [-3.6, -3.6, 3.6, 3.6, .62]
    R.door("cellar/up", 1.5, -2.05, .78, 140, .9, 2., "RelicSmith", "up to the shop", kind="trap", partner="pool/shop/hatch")
    R.arrival = [.75, -1.35, .78, .9]
    for i, (p, x, y, a, why) in enumerate((("tall jar", 2.25, .95, 200, "sap-wine"), ("tall jar", -.5, -2.55, 90, "oil"), ("wide jar", -1.05, -2.35, 80, "pickled eel"), ("wide jar", 1.7, 1.45, 210, "rice"), ("store barrel", -2.1, -1.35, 30, "ale"), ("fish basket", .75, .75, 180, "to lift the eels"), ("crate", .15, -2.5, 90, "Kothringi pots, found down here"), ("murk jar", 2.45, .35, 190, "honey"), ("murk jar", 2.05, .45, 200, "honey"), ("rope coil", -1.75, -.45, 0, "for the pen"), ("fish basket", -2.45, -.6, 20, "for the small ones"))):
        R.stand(f"c{i}", p, "container" if p == "store barrel" else "store", x, y, a, why, z=.78, **(dict(owner="the relic-smith", contents="food", lock=0) if p == "store barrel" else {}))
    R.stand("chest", "strongbox", "container", 1.0, 1.5, 200, "what he does not show the customers", z=.78, owner="the relic-smith", contents="treasure", lock=4)
    for i, a in enumerate((40, 100, 160)):
        R.spot(f"n{i}", "top", 3.55*math.cos(a*D), 3.55*math.sin(a*D), (.45, .45, .3)[i], a*D+math.pi/2, (.75, .4, .8), True)
    R.spot("shelf", "top", 3.12*math.cos(-20*D), 3.12*math.sin(-20*D), .95, -20*D+math.pi/2, (2.2, .28, .40), True); R.spot("shelf2", "top", 3.12*math.cos(-20*D), 3.12*math.sin(-20*D), 1.4, -20*D+math.pi/2, (2.2, .28, .40), True)
    R.goods("n0", "n0", "stores", "glazed pots, sealed", "glazed pot|crock|crock", "some"); R.goods("n1", "n1", "stores", "a skull the finders put back, with a candle", "skull|candle", "few"); R.goods("n2", "n2", "stores", "salt jars, the lids tied down", "crock|glazed pot|crock", "some"); R.goods("jars", "shelf", "stores", "crocks and bottles in a row", "crock|bottle|glazed pot|crock|bottle|glazed pot|crock|bottle", "full"); R.goods("jars2", "shelf2", "stores", "honey, wine and salt", "honey|bottle|crock|honey|bottle|crock", "full")
    R.fires.append(dict(id="l", kind="candle", fixture="ARGKoLampR", at=[.4, -.6, 2.15], light=True, why="a copper bowl of oil")); R.put("LampR", .4, -.6, 3.0)
    R.lights += [dict(id="door", kind="glow", at=[-.45, 2.6, .8], radius=3.6, strength=.7, colour=[.50, .92, .80], shadow=False, fixture="day through the drowned door"), dict(id="hatch", kind="daylight", at=[1.5, -1.9, 2.9], radius=4., strength=.8, colour=[1., .85, .62], shadow=True, fixture="the open hatch"), dict(id="water", kind="glow", at=[-1.4, 1.2, .5], radius=3., strength=.4, colour=[.3, .75, .7], shadow=False, fixture="the water")]
    R.gives = [dict(kind="treasure", what="the hidden strongbox"), dict(kind="goods", what="eels and wine")]
    R.left += [dict(id="water", at="zone:A", why="half the floor is water")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="wet stone with niches in it") for q in "nesw"]
    R.view("from the ladder", (1.35, -1.75, 2.35), (-1.2, 1.4, .9), 15); R.view("across the water", (-1.9, -1.0, 2.2), (2.4, .9, 1.1), 16)


def stage():
    """A stage of planks over the wet half of a cellar, on short posts, its edge lashed."""
    from shapely.geometry import Point, box
    m = Mesh()
    pool = Point(-1.75, 1.45).buffer(1.98, quad_segs=5) | box(-4, .6, -1.6, 4)
    g = Point(0, 0).buffer(3.24, quad_segs=9)-pool
    E = [p for p in np.array(pool.exterior.coords) if math.hypot(*p) < 3.2]
    cover.boards_over(m, g, (math.cos(.5), math.sin(.5)), .78, TIMBER, w=.26, thick=.06, seed=5)
    for a, b in zip(E, E[1:]):                                # the edge: a beam that follows the water, lashed at its joints
        if math.hypot(*(b-a)) < 1.2:
            craft.member(m, (*a, .76), (*b, .76), .13, .11, TIMBER, "beam1", arris=.02)
            cord(m, (*a, .76), (*(b-a), 0), .15, .13, 3, .012, col=(.9, .85, .7))
    for x, y in ((-2.4, -.6), (-.9, -.6), (.35, -.2), (.4, 1.4), (.4, 2.8), (2.4, 0), (0, -2.4)):
        craft.member(m, (x, y, 0), (x, y, .74), .14, .14, TIMBER, "beam0", arris=.02)
    m.hull([(x, y, z) for x, y in ((-3.1, -.38), (3.2, -.38), (2.4, -2.1), (0, -3.2), (-2.4, -2.1)) for z in (.5, .78)])
    m.hull([(x, y, z) for x, y in ((.22, -.4), (.22, 3.2), (2.2, 2.3), (3.2, 0), (3.2, -.4)) for z in (.5, .78)])
    return m


def guest(S):
    inner("Guest", 4.5, GUEST, 52, 3.9, [(-78, -40, 2.06, 2.42, 26, 6)])
    R = Space(S, "GuestHouse", "The guest-house", "a round room of mats and red cloth round one fire, where a traveller gets eel stew, sap-wine and a bed", "inn", "the guest-house keeper", by="Chime-Keepers", ambient=.075, tall=3.2)
    R.put("GuestIn"); R.put("GuestRoof"); piece("HearthG", lambda: G.hearth(.72, 7, True)); piece("BenchG", lambda: K.bench(Mesh(), 4.46, 96, 150, seed=9)); piece("ShelfG", lambda: G.curved_shelf(4.5, -13, 13, (.9, 1.4)))
    R.door("guest/in", 0, -4.8, 0, 90, 1.15, 2.13, "pool", "out to the quay", leaf="DoorFlap", partner="pool/guest/out")
    piece("ScreenTwo", lambda: works.screen(1.25, 1.55, NEW, TIMBER, "cane", seed=6).add(works.screen(1.25, 1.55, NEW, TIMBER, "cane", seed=7), (1.15, -.42, 0), -.72)); R.put("ScreenTwo", -3.55, -.35, 0, .25, "a folding screen that stands between two guests' mats")
    R.put("HearthG", 0, .1, 0, .5); R.put("BenchG"); R.put("ShelfG", 0, 0, 0, 20*D)
    R.fires.append(dict(id="hearth", kind="hearth", own_logs=True, fixture="ARGKoHearthG", at=[0, .1, .12], width=.62, light=True, why="stew all day"))
    R.it("pot", "cooking pot", "station", "eel stew", user="the guest-house keeper", on="hearth") if False else None
    R.spot("shelfA", "top", 4.31*math.cos(20*D), 4.31*math.sin(20*D), .90, 20*D+math.pi/2, (1.7, .30, .44), True); R.spot("shelfB", "top", 4.31*math.cos(20*D), 4.31*math.sin(20*D), 1.40, 20*D+math.pi/2, (1.7, .30, .44), True)
    R.spot("benchtop", "top", 4.2*math.cos(136*D), 4.2*math.sin(136*D), .44, 136*D+math.pi/2, (1.5, .4, .9), True)
    for i, (x, y, a) in enumerate(((-3.1, -1.5, 108), (2.55, -2.35, 45), (2.3, 2.75, -40))):
        R.stand(f"bed{i}", "sleeping pallet", "bed", x, y, a, ("a guest's mat", "a guest's mat, by the door", "the keeper's own, by the shelf")[i], user=("a guest", "a guest", "the guest-house keeper")[i], must=True)
    R.stand("table", "saxhleel square table", "table", -1.15, 2.3, -90, "where everyone eats", must=True) if False else R.stand("table", "round table", "table", -1.75, 1.95, 0, "where guests eat", must=True)
    R.stand("s1", "stool", "seat", -.75, 2.1, 180, "at the table", user="a guest"); R.stand("s2", "stool", "seat", -2.0, 1.0, 80, "at the table", user="a guest"); R.stand("s3", "stool", "seat", 1.35, .1, 180, "by the fire", user="the guest-house keeper")
    R.by_wall("chest", "household chest", "container", 4.4, 164, "bedding and the week's coin", owner="the guest-house keeper", contents="household", lock=2, must=True)
    for i, (p, a, why, role) in enumerate((("store barrel", -3, "sap-wine", "container"), ("tall jar", 41, "water", "store"), ("wide jar", 52, "rice", "store"), ("fish basket", -40, "today's eels", "store"), ("wicker basket", -62, "a guest's boots", "store"), ("tied sack", 84, "meal", "store"))):
        R.by_wall(f"st{i}", p, role, 4.42, a, why, **(dict(owner="the guest-house keeper", contents="food", lock=0) if role == "container" else {}))
    R.stand("rug", "round rug", "dressing", .0, -2.3, 90, "yellow and blue, before the fire"); R.stand("rug2", "rush rug", "dressing", -2.05, -.35, 20, "beside a guest's bed"); R.stand("rug3", "woven rug", "dressing", 1.75, 1.45, 60, "by the shelf"); R.put("LampR", -1.6, 1.9, 3.1); R.put("LampR", 2.4, -1.4, 3.1)
    for i, (x, y) in enumerate(((-1.6, 1.9), (2.4, -1.4))):
        R.fires.append(dict(id=f"l{i}", kind="candle", fixture="ARGKoLampR", at=[x, y, 2.25], light=True, why="a copper bowl of oil"))
    piece("Hangings", hangings, big=True); R.put("Hangings"); R.lights.append(dict(id="roof", kind="glow", at=[0, 0, 3.0], radius=6.5, strength=.55, colour=[1., .74, .46], shadow=False, fixture="firelight thrown back by the reed"))
    R.lights += [dict(id=f"w{i}", kind="daylight", at=[4.2*math.cos(a*D), 4.2*math.sin(a*D), 1.7], radius=5., strength=s, colour=c, shadow=s > .7, fixture="a window") for i, (a, s, c) in enumerate(((-140, .8, [1., .84, .62]), (-20, .5, [1., .9, .75]), (60, .35, [.85, .92, 1.])))]
    R.goods("meal", "table", "kitchen", "stew in bowls, flat bread, sap-wine", "fat sleeper stew|saltrice flatbread|bowl|beaker|jeel sa|apple", "full"); R.goods("sA", "shelfA", "kitchen", "bowls, crocks and a jug", "bowl|crock|dish|ewer|pot|glazed bowl", "full"); R.goods("sB", "shelfB", "kitchen", "bottles of sap-wine and a drum", "bottle|bottle|drum|honey|book: The Lusty Argonian Maid, v1|book: The Seasons of Argonia", "full"); R.goods("bn", "benchtop", "household", "a flute, a cushion and a folded cloak", "saxhleel bone flute|cushion|cloak", "few")
    R.gives = [dict(kind="service", what="a bed for the night, food and drink"), dict(kind="treasure", what="the keeper's chest")]
    R.people = [dict(who="the guest-house keeper", at="s3", side="front", does="stirs the pot")]
    R.left += [dict(id="mid", at="zone:A", why="the floor round the fire is for sitting and for music")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="hangings, shelves and windows") for q in "nesw"]
    R.view("from the door", (.6, -4.0, 1.75), (-.6, 1.8, 1.2), 16); R.view("from the bench", (-2.6, 3.0, 1.7), (1.8, -2.0, .95), 16); R.view("by the shelf", (-1.9, -2.4, 1.7), (3.0, 1.5, 1.1), 18)


SEED = 9


def neighbour(S):
    """A home furnished by the kit's furnishing set alone: what a hundred others will be."""
    import ko_furnish as F
    SMALL = [dict(a=-90, w=1.05, h=2.05), dict(a=-10, w=.45, h=.62, z=1.25), dict(a=190, w=.45, h=.62, z=1.25)]
    inner("Small", 3.3, SMALL, 53, 2.9)
    R = Space(S, "NeighbourHouse", "A rope-weaver's house", "one limed round room with its fire in the middle, where a weaver of metal rope lives", "home", "the rope-weaver", by="Chime-Keepers", ambient=.075, tall=2.9)
    R.put("SmallIn"); R.put("SmallRoof"); piece("WeaverDress", weaverdress, big=True); R.put("WeaverDress"); R.lights.append(dict(id="roof", kind="glow", at=[0, 0, 2.7], radius=5., strength=.5, colour=[1., .74, .46], shadow=False, fixture="firelight thrown back by the reed"))
    piece("HearthS", lambda: G.hearth(.5, 9, True)); R.put("HearthS", 0, .2, 0, .8); piece("ShelfN", lambda: G.curved_shelf(3.3, -17, 17, (.95, 1.42))); R.put("ShelfN", 0, 0, 0, 90*D)
    R.door("neighbour/in", 0, -3.6, 0, 90, 1.05, 2.03, "pool", "out to the lane", leaf="DoorFlapS", partner="pool/neighbour/out")
    rows, tops = F.dress("home", "chime-keepers", SEED)
    F.stand_round(R, rows, 3.3, [(-90, 30), (90, 20)], SEED, "the rope-weaver", (0, .2))
    for j, z in enumerate((.95, 1.42)):
        R.spot(f"shelf{j}", "top", 0, 3.12, z, math.pi, (1.6, .30, .40), True)
        R.goods(f"s{j}", f"shelf{j}", "household", ("clay pots, bowls and a jug", "glazed jars, and a flute between them")[j], ("pot|bowl|crock|ewer|bowl|beaker", "glazed pot|bottle|saxhleel bone flute|glazed bowl|crock")[j], "full")
    on = [q["id"] for q in rows if q.get("id") and (q["role"] == "table" or q["piece"] == "household chest")]
    for j, i in enumerate(on):
        R.goods(f"t{j}", i, tops[2+j]["goods"], tops[2+j]["why"], tops[2+j]["items"], "some")
    p = X.bracket_lamp(Mesh(), 3.3, 205, 1.5)
    R.fires.append(dict(id="lamp", kind="candle", fixture="built in", at=[round(float(v), 3) for v in p], width=.03, high=.07, light=True, why="on its stone by the bed"))
    R.fires.append(dict(id="hearth", kind="hearth", own_logs=True, fixture="ARGKoHearthS", at=[0, .2, .12], width=.62, light=True, why="supper"))
    R.lights += [dict(id=f"w{i}", kind="daylight", at=[3.0*math.cos(a*D), 3.0*math.sin(a*D), 1.7], radius=4.5, strength=s, colour=c, shadow=i == 0, fixture="a window") for i, (a, s, c) in enumerate(((190, .8, [1., .84, .62]), (-10, .5, [.9, .95, 1.])))]
    R.gives = [dict(kind="goods", what="metal rope; the chest under the window")]
    R.left += [dict(id=f"w{q}", at="zone:A", wall=q, why="limed, with stores along its foot") for q in "nesw"]
    R.view("from the door", (.2, -2.7, 1.7), (-.2, 1.6, 1.0), 16); R.view("from the shelf", (.9, 2.3, 1.7), (-.7, -1.8, .8), 16)


def around(m, q, r, a, z=0.):
    """A flat thing made against y = 0, set on a round wall of radius r at `a` degrees, looking to the middle."""
    w = float(max(abs(q.bounds()[0][0]), abs(q.bounds()[1][0])))
    d = math.sqrt(max(r*r-w*w, .1))
    m.add(q, (d*math.cos(a*D), d*math.sin(a*D), z), a*D-math.pi/2)


def shutters(m, r, holes):
    """A plank shutter stood open beside each small window."""
    for i, q in enumerate(holes):
        if q.get("z", 0) > .5 and q["w"] < 1.:
            a = q["a"]*D+(q["w"]/2+.09)/r
            X.shutter(m, ((r-.05)*math.cos(a), (r-.05)*math.sin(a), q["z"]), a+math.pi/2+.55, q["w"]*.95, q["h"]*.98, i)


def lampwires(m, spots, roof):
    """The wire each lamp hangs by, from its ring to the roof over it."""
    for x, y, z in spots:
        T.wire(m, [(x, y, z-.02), (x, y, roof(x, y))], .009, sides=4)
        T.tie(m, (x, y, roof(x, y)-.03), (1, .3, 0), .05, 2, .010)


def shopdress():
    """The relic-smith's walls: coils of wire on pegs, a red cloth over his bed, a drawn curtain, straps and strings of beads for sale, chimes under the roof."""
    m = Mesh()
    lampwires(m, ((.3, -.6, 3.3), (-.2, 3.0, 3.35), (-3.1, -.5, 3.0)), lambda x, y: K.under(5.55, 2.52, 3.7, x, y))
    shutters(m, 4.5, SHOP)
    around(m, X.pegs(.62, 2, 3, .9), 4.45, 112, 1.95); around(m, X.pegs(.62, 2, 5, .9), 4.45, 121.5, 1.95)          # two short boards: a long one stands off a round wall
    around(m, X.drape(1.5, 1.75, "blue", 2, 7, .6), 4.44, 215, 2.05)
    X.hang(m, X.herbs(1.1, 5, 6, .36, K.under(5.55, 2.52, 3.7, -2.4, 2.2)-2.95), (-2.4, 2.2, 2.95), .8)
    for a, c, w in ((-12, "red", 1.1), (236, "yellow", 1.0)):
        q = X.hanging_cloth(w, 1.2, c, abs(int(a))+9)
        around(m, q, 4.44, a, 2.15)
    for i, (x, y) in enumerate(((2.0, 1.4), (-1.6, -1.9))):
        X.hung(m, T.cluster(5, .5, .13, i+13), (x, y, 3.6), K.under(5.55, 2.52, 3.7, x, y))
    around(m, T.curtain(1.0, .62, 7, 5, .1), 4.40, -62, 2.10)
    return m


def cellardress():
    """Nets on pegs, traps hung from the vault, floats, wax and roots; what the flood has left on the wall."""
    m, g = Mesh(), np.random.default_rng(5)
    lampwires(m, ((.4, -.6, 3.0),), lambda x, y: K.under_corbel(3.3, 1.6, 1.9, x, y))
    around(m, X.pegs(1.3, 4, 8, .2), 3.22, 215, 2.05)
    f = lambda s, z: np.stack([3.78*np.cos(100*D-s/3.78), 3.78*np.sin(100*D-s/3.78), z], -1)
    around(m, X.net(1.5, 1.0, 4), 3.24, 128, 2.02)
    around(m, X.net(1.1, .8, 6), 3.24, 62, 1.98)
    for i, (x, y, z) in enumerate(((-1.6, 1.9, 2.25), (-1.15, 2.15, 2.1), (1.15, 1.75, 2.2))):      # traps hung to dry from the vault
        m.add(X.creel(.85+.1*i, .15, i), (x, y, z), i)
        T.wire(m, [(x, y, z+.26), (x, y, K.under_corbel(3.3, 1.6, 1.9, x, y))], .008, sides=3)
    for i, a in enumerate((205, 232, 262, 330, 352, 14)):
        X.sprout(m, (3.16*math.cos(a*D), 3.16*math.sin(a*D), .78), .28, i, (-math.cos(a*D), -math.sin(a*D)))
    X.coil(m, (-.9, -1.2, .79), .30, 6, False, 3, True); X.coil(m, (-2.35, -.95, .79), .22, 5, False, 4, True)
    for z0, r0 in ((1.60, 3.12), (2.32, 2.92), (2.92, 2.28)):      # roots that have found the joints under each course, and hang there
        for i in range(6 if z0 > 1.7 else 7):
            a = i*(60 if z0 > 1.7 else 51)+z0*50
            L_.mass(m, L_.Round(r0+.06, z0-.08, a, 2., batter=-.10 if z0 > 1.7 else 0., inner=True), 1., (.7, 1.0, .55)[i % 3], i+int(z0*9), (.050, .026, .036)[i % 3])
    o, t = np.array([math.cos(.5), math.sin(.5)]), np.array([-math.sin(.5), math.cos(.5)])          # moss in the joints of the boards, where the wet stands
    for i in range(26):
        y, x, l = g.integers(-11, 9)*.26+.13, g.uniform(-2.6, 1.6), g.uniform(.3, 1.5)
        q = [o*(x+l*v)+t*y for v in (0, .5, 1)]
        if all(math.hypot(*p) < 3.05 and (math.hypot(p[0]+1.75, p[1]-1.45) > 2.05) and not (p[0] < -1.6 and p[1] > .6) for p in q):
            X.mossy(m, [(*p, .782) for p in q], i, round(12*l), .040, .055, (.17, .20, .08))
    for a0, z0 in ((72, 1.55), (131, 1.5), (22, 1.5)):       # salt that the wet has drawn out of a joint and let run down the stone
        for j in range(9):
            a, L0, q = (a0+g.normal(0, 2.2))*D, g.uniform(.15, .75), g.uniform(.007, .017)
            p = lambda t: np.array([3.235*math.cos(a+.006*math.sin(t*7+j)), 3.235*math.sin(a+.006*math.sin(t*7+j)), z0-L0*t])
            craft.rope(m, [p(t) for t in (0, .3, .65, 1.)], q, X.CLAY_, sides=5, tail=False, col=np.array([1.05, 1.08, 1.0])*g.uniform(.62, .95))
    for i in range(3):                                       # slime and moss where the water stands against the stone
        b = np.linspace(95+i*40, 130+i*40, 9)*D
        X.mossy(m, np.column_stack((3.22*np.cos(b), 3.22*np.sin(b), np.full(9, .66))), i+50, 46, .05, .06, (.34, .48, .22))
    for x, y, a in ((-1.5, 1.35, .4), (-1.1, 1.0, 1.1), (-1.75, .85, 2.)):          # the pen's hatch of split cane, and gourd floats on its lines
        m.lathe(CLAY, (x, y, .60), [(.0, 0), (.055, .015), (.070, .055), (.045, .10), (.016, .125), (.020, .15), (.0, .152)], 9, (.86, .52, .26))
    for i in range(9):
        craft.member(m, (-1.75+.065*i, 1.45, .74), (-1.60+.065*i, 1.95, .76), .045, .018, TIMBER, f"board{i % 4}", arris=0, seed=i)
    for v in (.1, .4):
        craft.member(m, (-1.78+.1*v, 1.45+v, .722), (-1.17+.1*v, 1.45+v, .728), .05, .03, TIMBER, "beam1", arris=.004)
    X.lattice(m, lambda s, z: f(s, z)*[.93, .93, 1], .92, 1.0, 0., .42, 3)
    X.day(m, f, .92, 1.05, 0., .42)                         # the old house's own door, drowned to its lintel: the day comes in under water
    for i, (x, y, z) in enumerate(((2.95, -.7, .98), (-2.75, 1.15, .33))):
        X.wax(m, (x, y, z), 4, i+40, .10)
    return m


def weaverdress():
    """A rope-weaver's walls: coils on pegs, a frame with half a rope on it, drying reed, a red cloth over the bed."""
    m, g = Mesh(), np.random.default_rng(3)
    h = [dict(a=-10, w=.45, h=.62, z=1.25), dict(a=190, w=.45, h=.62, z=1.25)]
    shutters(m, 3.3, h)
    around(m, X.pegs(1.35, 5, 2, .35), 3.23, 38, 1.98); around(m, X.pegs(1.2, 5, 5, .2), 3.23, 148, 1.98); around(m, X.pegs(1.0, 4, 9, .1), 3.23, -48, 1.98)
    for (a, b), n_, sd in ((((-2.7, .7, 2.55), (-.2, 2.75, 2.55)), 7, 1), (((.6, 2.7, 2.55), (2.75, .4, 2.55)), 7, 2)):           # lines from wall to wall with fibre drying on them
        m.add(X.hanks(a, b, n_, sd))
        for p in (a, b):                                     # each end is tied to a stick let into the wall
            r_ = math.hypot(*p[:2])
            craft.member(m, (p[0]*.985, p[1]*.985, p[2]-.01), (p[0]/r_*3.42, p[1]/r_*3.42, p[2]+.03), .035, .035, TIMBER, "beam0", arris=.004)
    around(m, X.hanging_cloth(.95, 1.0, "red", 4), 3.23, 172, 2.05)
    X.bracket_lamp(m, 3.3, 205, 1.5)
    X.coil(m, (1.6, -1.2, .01), .26, 6, False, 3, True); X.coil(m, (1.9, -.75, .01), .20, 5, False, 8, True); X.straw(m, (1.5, .9, .015), 1.1, 1.1, 80, 5)
    q = Mesh()                                                # the frame: two posts, two bars, wires and gut strung between, a hook with the twist begun
    for x in (-.55, .55):
        craft.member(q, (x, -.07, .5), (x, -.07, 2.0), .06, .06, TIMBER, "beam0", arris=.008)
    for z in (.62, 1.9):
        craft.member(q, (-.66, -.09, z), (.66, -.09, z), .055, .07, TIMBER, "beam1", arris=.008)
    for i in range(11):
        x = -.45+.09*i
        (T.wire(q, [(x, -.13, .62), (x+.01, -.14, 1.3), (x, -.13, 1.9)], .007, sides=3) if i % 3 else craft.rope(q, [(x, -.13, .62), (x, -.14, 1.9)], .008, NEW, sides=3, tail=False))
    T.wire(q, [(-.45, -.16, 1.1), (0, -.18, 1.14), (.45, -.16, 1.1)], .016, strands=True)
    around(m, q, 3.24, 146)
    for i, (x, y, z, a) in enumerate(((-1.2, 1.1, 2.9, .4), (1.3, -.6, 2.9, 1.9))):
        X.hang(m, X.herbs(1.1, 5, i+11, .44, K.under(4.35, 2.52, 2.9, x, y)-z), (x, y, z), a)
    q = Mesh().add(X.hanging_cloth(1.1, 1.0, "red", 5), (0, 0, 2.05))
    around(m, q, 3.24, 222)
    X.hung(m, T.belltree(seed=21), (.9, 1.5, 3.3), K.under(4.35, 2.52, 2.9, .9, 1.5))
    for a, h, r, k in ((62, 1.45, .12, 3), (57, 1.15, .10, 4), (52, 1.3, .09, 5)):           # canes and withies stood by the bench for the next creel
        X.sheaf(m, (3.02*math.cos(a*D), 3.02*math.sin(a*D), 0), 15, h, r, k, (.15*math.cos(a*D), .15*math.sin(a*D)))
    for a in (46, 67):                                                                      # and herbs on the wall beside the shelves
        for i in range(4): X.bunch(m, (3.20*math.cos((a+3.4*i)*D), 3.20*math.sin((a+3.4*i)*D), 1.98-.03*(i % 2)), .36, .2, a+i, .7)
        craft.member(m, (3.235*math.cos((a-2)*D), 3.235*math.sin((a-2)*D), 2.03), (3.235*math.cos((a+12)*D), 3.235*math.sin((a+12)*D), 2.03), .035, .035, TIMBER, "beam0", arris=.005)
    return m


def hangings():
    """What the Chime-Keepers hang on limed walls: a dyed cloth over the bench, a mat beside it, chimes from the roof."""
    m = Mesh()
    for a, c, w in ((122, "red", 1.7), (-164, "blue", 1.2), (-62, "yellow", 1.0)):
        q = 4.40-(4.5-math.sqrt(4.5**2-(w/2)**2))
        d, t = np.array([math.cos(a*D), math.sin(a*D)]), np.array([-math.sin(a*D), math.cos(a*D)])
        around(m, X.hanging_cloth(w, 1.2, c, int(abs(a))), 4.44, a, 2.2)
    for i, (x, y) in enumerate(((1.9, .9), (-.6, -1.6), (-2.4, .2))):
        X.hung(m, T.cluster(5, .55, .13, i+3), (x, y, 3.7), K.under(5.55, 2.52, 3.9, x, y))
    K.frieze(m, 4.41, 2.24, .20)
    X.hang(m, X.herbs(1.5, 7, 9, .4, K.under(5.55, 2.52, 3.9, 3.72, 1.35)-2.30), (3.72, 1.35, 2.30), 1.92)
    lampwires(m, ((-1.6, 1.9, 3.1), (2.4, -1.4, 3.1)), lambda x, y: K.under(5.55, 2.52, 3.9, x, y))
    shutters(m, 4.5, GUEST)
    for x, y, z, a, n, s in ((2.2, 1.9, 3.0, -.7, 6, 2), (-1.9, -1.9, 3.05, .8, 5, 4), (-.2, 3.0, 3.0, .0, 6, 7)):
        X.hang(m, X.herbs(1.3, n, s, .42, K.under(5.55, 2.52, 3.9, x, y)-z), (x, y, z), a)
    return m
