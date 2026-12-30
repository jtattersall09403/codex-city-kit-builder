"""The house in the arches: a family of Gideon's frontier has walled up three arches of an elven causeway with brick, oak and plaster, and set a long tiled loft on top of the road."""
import math

import numpy as np

import ground
import bays
import works_ay as W
from halls import Halls, Place
from lite import craft, cover, parts, wares, works
from lite.mesh import Mesh
from stock import BRICK, BRONZE, F, PANE, PLASTER, TILE, TRIM, WHITE, W as OAK

G = .75
TOP = G+5.55                                                # the old road's level
LX, LY, LH = 9.6, 2.75, 2.35                                # half the loft's length and width, and its walls


def loft():
    """The long room on the road: oak frame, ochre plaster, small panes, a tiled roof with its ends hipped short, and joists that stand out over the arches."""
    m, g = Mesh(), bays.rng("loft")
    ring = [(-LX, -LY), (LX, -LY), (LX, LY), (-LX, LY)]
    wins = {0: (2.4, 5.6, 9.6, 13.4, 16.8), 1: (2.75,), 2: (3.4, 7.4, 13.8), 3: (2.75,)}
    from lite.mesh import Face
    for i in range(4):
        a, b = ring[i], ring[(i+1) % 4]
        f = Face((*a, 0), (*b, 0), (*a, LH), (*b, LH))
        f.u0 = i*1.7
        holes = [parts.outline("rect", s, .85, .92, 1.05) for s in wins[i]]
        parts.walled(m, f, PLASTER, holes, lay=parts.Lay(f, PLASTER, ground=False), sills=[(s-.46, s+.46, .85, .7) for s in wins[i]])
        O = lambda p, q, w=.17, h=.13, r="beam0": craft.member(m, p, q, w, h, OAK, r, up=f.out, col=g.uniform(.75, 1.), seed=int(g.integers(999)), arris=.012)
        for z in (.08, LH-.09):
            O(f.at(0, z, .03), f.at(f.L, z, .03), .22, .16)
        O(f.at(0, .74, .03), f.at(f.L, .74, .03), .13, .11, "beam1")
        n = round(f.L/1.62)
        for k in range(n+1):
            s = k*f.L/n
            if all(abs(s-q) > .62 for q in wins[i]):
                O(f.at(s, .16, .03), f.at(s, LH-.16, .03), .18, .14)
            if k < n and (k*7+i) % 3 == 0:
                O(f.at(s+.1, .16, .02), f.at(s+f.L/n-.1, .70, .02), .13, .09, "beam1")
        for s in wins[i]:
            q = [(s-.46, .85), (s+.46, .85), (s+.46, 1.90), (s-.46, 1.90)]
            m.quad(PANE, *[f.at(*p, -.10) for p in q], [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)
            for k in range(4):
                bays.toward(m, PLASTER, [f.at(*q[k]), f.at(*q[(k+1) % 4]), f.at(*q[(k+1) % 4], -.10), f.at(*q[k], -.10)], f.at(s, 1.4, 2), .7)
            for x in (-.52, 0, .52):
                O(f.at(s+x, .80, .0 if x else -.05), f.at(s+x, 1.96, .0 if x else -.05), .11 if x else .06, .12 if x else .06, "edge")
            O(f.at(s-.62, .80, .05), f.at(s+.62, .80, .05), .10, .20, "edge")
    for x in np.arange(-LX+.3, LX, .98):                     # joists over the road's edge, with a brace under every third
        for q in (-1, 1):
            craft.member(m, (x, q*1.6, -.12), (x, q*(LY+.22), -.12), .17, .20, OAK, "beam0", col=g.uniform(.7, .95), arris=.012)
            if round((x+LX)/.98) % 3 == 1:
                craft.bent(m, [np.array((x, q*2.14, -1.15)), np.array((x, q*2.32, -.55)), np.array((x, q*(LY+.02), -.22))], .13, .14, OAK, "beam1", up=(1, 0, 0), arris=.01)
    m.quad(OAK.mat, (-LX, LY, -.02), (LX, LY, -.02), (LX, -LY, -.02), (-LX, -LY, -.02), [(0, 0), (9, 0), (9, .24), (0, .24)], .4)
    sec = lambda d: 1.02*d+.05*max(0, .7-d)
    parts.roof(m, ring, LH, sec, TILE, over=.55, gables=(1, 3), thick=.12, soffit=OAK.mat, wall=PLASTER, tails=.7, lift=.0, verge=(OAK.mat, .02, .13))
    z = LH+sec(LY+.55)
    for k, x in enumerate(np.arange(-LX-.3, LX+.3, .42)):    # ridge tiles
        A = np.linspace(0, math.pi, 6)
        P = np.array([[(x+e, .17*math.cos(a), z-.09+.16*math.sin(a)) for a in A] for e in (0, .45)])
        m.grid(TILE, P, np.stack([P[..., 1]*.8+.1*k, P[..., 0]/4], -1), g.uniform(.8, 1.05), True)
        if m.parts[TILE][-1][3][..., 2].mean() < 0:
            m.parts[TILE].pop()
            m.grid(TILE, P, np.stack([P[..., 1]*.8+.1*k, P[..., 0]/4], -1), g.uniform(.8, 1.05), True, back=True)
    m.solid((0, -LY+.1, LH/2), (2*LX, .2, LH)), m.solid((0, LY-.1, LH/2), (2*LX, .2, LH)), m.solid((-LX+.1, 0, LH/2), (.2, 2*LY, LH)), m.solid((LX-.1, 0, LH/2), (.2, 2*LY, LH))
    for q in (-1, 1):
        m.hull([(x, y, h) for x in (-LX-.4, LX+.4) for y, h in ((q*(LY+.5), LH-.5), (q*(LY+.5), LH-.4), (0, z-.1), (0, z))])
    return m


def chimney():
    m = Mesh()
    from stock import slab
    for x0, y0, x1, y1, z0, z1 in ((-.75, -.5, .75, .5, 0, 4.6), (-.55, -.42, .55, .42, 4.6, 9.7), (-.66, -.53, .66, .53, 9.7, 9.95), (-.55, -.42, .55, .42, 9.95, 10.2)):
        slab(m, BRICK, x0, y0, x1, y1, z0, z1, .05)
    for q in (-1, 1):
        m.lathe(TILE, (q*.26, 0, 10.18), [(.17, 0), (.14, .1), (.13, .42), (.16, .46), (.11, .46), (.10, .2)], 9, .9)
    m.solid((0, 0, 5.1), (1.4, .95, 10.2))
    return m


def gallery():
    """A narrow deck along the loft's front, carried on poles in the yard, where the washing hangs; a stair comes up to it."""
    m = Mesh()
    cover.boards(m, (-3.2, -LY-1.5), (1, 0), (0, 1), 6.4, 1.45, -.03, OAK, wide=.24, seed=4)
    for x in (-3.05, 0, 3.05):
        works.pole(m, (x, -LY-1.38, -5.7), (x, -LY-1.38, 1.0), .085, OAK, seed=int(x*3)+20)
        craft.member(m, (x, -LY-1.5, -.17), (x, -LY+.1, -.17), .14, .18, OAK, "beam1")
        craft.bind(m, (x, -LY-1.38, -.17), (0, 0, 1), .10, 5, F)
    for z in (.5, .95):
        works.pole(m, (-3.2, -LY-1.38, z), (3.2, -LY-1.38, z), .042, OAK, seed=31)
    m.solid((0, -LY-.78, -.09), (6.4, 1.45, .12)), m.solid((0, -LY-1.42, .5), (6.4, .08, 1.))
    return m


def yard_stair():
    m = Mesh()
    n, H_, run = 25, 5.52, 6.6
    for i in range(n):
        x, z = -run+i*run/n, (i+1)*H_/n
        craft.member(m, (x+.14, -.55, z-.03), (x+.14, .55, z-.03), .30, .05, OAK, f"board{i % 4}", up=(0, 0, 1), col=.8+.05*(i % 3), arris=.004)
    for q in (-1, 1):
        craft.member(m, (-run, q*.52, -.05), (0, q*.52, H_-.12), .08, .26, OAK, "beam0", up=(0, 0, 1))
        works.pole(m, (-run+.1, q*.56, .95), (0, q*.56, H_+.9), .04, OAK, seed=3+q)
        for t in (.02, .34, .67, .985):
            works.pole(m, (-run*(1-t), q*.56, H_*t-.3), (-run*(1-t), q*.56, H_*t+1.0), .05, OAK, seed=int(t*9)+q)
    for t in (.4, .75):
        for q in (-1, 1):
            works.pole(m, (-run*(1-t), q*.5, -.3), (-run*(1-t), q*.5, H_*t-.1), .075, OAK, seed=int(t*20)+q)
    m.hull([(x, y, z) for y in (-.55, .55) for x, z in ((-run-.05, 0), (-run-.05, -.25), (0, H_), (0, H_-.3))])
    return m


def outside():
    P = Place("Arches")
    for i in range(5):
        x = -12.6+6.3*i
        built = i in (1, 2, 3)
        P.put(f"AyCausewayBare{i}" if built else f"AyCauseway{i}", lambda i=i, built=built: causeway_bare(i) if built else W.causeway(seed=i), x, 0, G)
    P.put("AyRubble14", lambda: W.rubble(2.4, 22, 14, big=.95), 16.8, .4, G-.2)
    for i, (k, x) in enumerate((("window", -6.3), ("door", 0), ("window", 6.3))):
        P.put(f"AyInfill{k.title()}{i}", lambda k=k, i=i: W.infill(k, seed=i), x, -1.72, G)
        P.put(f"AyInfillBack{i}", lambda i=i: W.infill("window" if i == 1 else "plain", seed=5+i), x, 1.72, G, math.pi)
    P.put("AyOakLeaf", W.oak_leaf, 0, -1.58, G+.02)
    P.put("AyLoft", loft, 0, 0, TOP+.04), P.put("AyChimney", chimney, 3.15, 3.0, G)
    P.put("AyGallery", gallery, 0, 0, TOP+.04), P.put("AyYardStair", yard_stair, -3.3, -LY-.78, G-.02)
    P.put("AyOakLeaf", W.oak_leaf, -.0, -LY-.02, TOP+.06)
    m, f = wares.lantern("box", "bracket", BRONZE, wares_glass(), F, OAK)
    P.put("AyHouseLamp", lambda: m, 1.05, -1.75, G+.2, math.pi)
    P.fires += [dict(r, kind="lantern") for r in lamp_rows(f, "door-lamp", (1.05, -1.75, G+.2), math.pi)]
    P.put("AyHouseLamp", lambda: m, 1.0, -LY-.05, TOP+.1, math.pi)
    P.fires += [dict(r, kind="lantern") for r in lamp_rows(f, "gallery-lamp", (1.0, -LY-.05, TOP+.1), math.pi)]
    P.fires.append(dict(id="smoke", kind="smoke", at=[3.4, 3.0, G+10.65], light=False, why="the hearth's smoke", fixture="AyChimney"))
    # the yard: a cook's fire under a canopy of matting, a stone taken from the ruin for a table, jars, the washing, a landing on the creek
    P.put("AyYardCanopy", lambda: works.canopy(3.4, 2.8, F, "mat", OAK, F, posts="pole", high=2.9), 5.6, -6.6, G-.05, 0)
    P.thing("drum-table", "AyDrumTable", drum_table, 5.4, -7.0, G-.02, .3, top=(1.0, 1.0, .78), size=(1.2, 1.2, .78), why="a drum of the old colonnade set on end: the family eats off it", tried="a held table is what every other yard has")
    for i, (x, y, t) in enumerate(((4.2, -7.3, math.pi/2), (6.6, -7.2, -math.pi/2))):
        P.thing(f"yard-bench-{i}", "AyBench", W.bench, x, y, G-.02, t, role="seat", size=(1.6, .46, .44), why="dug out of the bank with the drum", tried="the held bench is timber")
    P.put("AyFireRing", fire_ring, 9.0, -6.2, G-.02)
    P.fires.append(dict(id="yard-fire", kind="cook", at=[9.0, -6.2, G+.10], width=.7, light=True, fixture="AyFireRing"))
    P.put("AyKitchenWall", kitchen_wall, 9.0, -4.6, G-.02)
    P.put("AyWattle", fence, 0, 0, 0)
    P.put("AyCreekJetty", lambda: works.jetty([(0, -5.2), (-3.6, -5.2)], 1.5, OAK, F, z=.72, foot=-2.2, start=True), -10.6, 0, 0)
    P.put("AyPunt", lambda: works.boat(4.4, 1.15, .46, OAK, "smooth", F), -13.4, -8.4, .02, 1.4)
    P.put("AyClothesLine", washing, -2.2, -4.15, TOP+.04)
    for i, (x, y, k) in enumerate(((2.5, -2.4, 0), (3.1, -2.5, 1), (-2.4, -2.5, 1), (8.4, -2.7, 0))):
        P.put(f"AyHouseJar{k}", lambda k=k: house_jar(k), x, y, G-.02, i)
    for i, (x, y, z, t) in enumerate(((-12.6, -2.2, TOP-.05, 0), (12.6, -2.2, TOP-.05, 0), (-12.6, 2.2, TOP-.05, math.pi), (6.3, 2.2, TOP-.75, math.pi))):
        P.put(f"AyDrape{i % 3}", lambda i=i: W.drape(6, i % 3, (1., 3.), 2.6), x, y, z, t)
    for i, (x, y) in enumerate(((-9.4, -3.4), (11.6, -4.4), (13.4, 3.4), (-6, 5.2), (8, 6.), (-16.8, 5.), (17.8, -5.6))):
        P.plants.append(dict(id=f"yard-{i}", kind=("leafy", "banana", "shrub")[i % 3], at=[x, y, round(float(ground.ground(440+x, 220+y)), 2)], tall=(1.1, 3.0, 1.5)[i % 3], wide=(1.1, 2.4, 1.5)[i % 3]))
    for i, x in enumerate((-13.8, -11.6, 12., 13.8)):
        P.plants.append(dict(id=f"road-{i}", kind="tree", at=[x, .3*(-1)**i, TOP+.3], tall=7.+i, wide=5.))
    P.goods("drum-table", ["ArgonianLakeHouse.esl:00000C", "Skyrim.esm:0319E3", "Here There Be Monsters - Curse of Cipactli.esp:36F36A"], "a bowl, a cup and turtle soup", "kitchen", "some", "the family")
    P.zones.append(dict(zone="yard", lo=[2.6, -9.2, G], hi=[10.4, -3., G+2.6]))
    P.doors.append(dict(slot="ayleid/arches", base="AyOakLeaf", at=[0, -1.58, G], turn=0., to="ArchHouse", says="into the house in the arches"))
    P.doors.append(dict(slot="ayleid/arches/loft", base="AyOakLeaf", at=[0, -LY-.02, TOP], turn=0., to="ArchHouse", says="into the loft"))
    return P


def wares_glass():
    """The lamps' panes from the house's own window sheet."""
    return craft.Stock(PANE, {"glass": (.05, .45), "pane": (.05, .45), "strap": (.05, .2)}, 1.)


def lamp_rows(f, id, at, yaw):
    return wares.burn(f, id, at, yaw, fixture="AyHouseLamp")


def causeway_bare(seed):
    """An arch of the causeway whose road has been cleared to carry a house: no parapet, no earth."""
    return W.causeway(state=-1, seed=seed, earthed=False)


def drum_table():
    m = Mesh()
    n = 14
    bays.spun(m, (0, 0, 0), [(.58, 0, "flutes"), (.55, .70, "flutes"), (.52, .76, "plain")], n)
    m.poly(WHITE, [(.52*math.cos(a), .52*math.sin(a), .76) for a in np.linspace(0, math.tau, n+1)[:-1]], None, 1.)
    m.solid((0, 0, .38), (.98, .98, .76))
    return m


def fire_ring():
    m, g = Mesh(), bays.rng("ring")
    for i in range(9):
        a = i*math.tau/9
        bays.block(m, (.52*math.cos(a), .52*math.sin(a), 0), g, .27, WHITE if i % 3 else BRICK, .6)
    A = np.linspace(0, math.tau, 13)
    m.poly("AySilt", [(.5*math.cos(a), .5*math.sin(a), .07) for a in A[:-1]], None, .22)
    m.solid((0, 0, .1), (1.1, 1.1, .2))
    return m


def kitchen_wall():
    """A low brick wall with a hood of tile over it: it keeps the wind off the fire and holds the pots."""
    from stock import slab
    m = Mesh()
    slab(m, BRICK, -1.5, -.18, 1.5, .18, -.2, 1.35, .03)
    slab(m, TRIM, -1.6, -.26, 1.6, .26, 1.35, 1.46, .02, row=bays.band("knots"), under=True)
    for q in (-1, 1):
        slab(m, BRICK, *(sorted((q*1.2, q*1.5))[:1]), -.9, max(q*1.2, q*1.5), -.18, -.2, .82, .03)
        m.solid((q*1.35, -.54, .3), (.3, .72, 1.04))
    slab(m, TRIM, -1.5, -.92, -.6, -.18, .82, .92, .02, row=bays.band("script"), under=True)
    m.solid((-1.05, -.55, .87), (.9, .74, .1))
    m.solid((0, 0, .63), (3., .36, 1.66))
    return m


def fence():
    m = Mesh()
    pts = [(-8.6, -9.8), (-4.4, -10.6), (.8, -10.8), (6.2, -10.8), (10.8, -9.8)]
    f = lambda p: float(ground.ground(440+p[0], 220+p[1]))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if i != 1:
            z = min(f(a), f(b))
            cover.reed_wall(m, a, b, z-.1, 1.15, F, seed=i, ragged=.18)
            m.solid(((a[0]+b[0])/2, (a[1]+b[1])/2, z+.5), (math.dist(a, b), .1, 1.2), math.atan2(b[1]-a[1], b[0]-a[0]))
    return m


def washing():
    m = Mesh()
    from stock import CLOTH
    craft.rope(m, craft.sag((-.8, 0, 1.75), (5.2, 0, 1.75), .16, 8), .012, F, sides=4)
    for x in (-.8, 5.2):
        works.pole(m, (x, 0, .3), (x, 0, 1.85), .035, OAK, seed=int(x*4)+9)
    g = bays.rng("wash")
    x = .1
    for i in range(5):
        w, h = g.uniform(.55, .95), g.uniform(.6, 1.0)
        X, Z = np.linspace(0, w, 5), np.linspace(0, -h, 4)
        z0 = 1.62
        P = np.array([[(x+a, .05*math.sin(a*9+i)*(-b/h), z0+b) for a in X] for b in Z])
        v = (.60, .86, .36)[i % 3]
        m.grid(CLOTH, P, np.stack([P[..., 0]/4+i*.2, v-.12*(z0-P[..., 2])/h], -1), .95, True)
        x += w+g.uniform(.12, .35)
    return m


def house_jar(k):
    m = Mesh()
    m.lathe(TILE, (0, 0, 0), [(.14, 0), (.25+.04*k, .22), (.27+.03*k, .42), (.16, .66+.1*k), (.18, .72+.1*k), (.14, .71+.1*k), (.12, .5)], 12, (1., .8)[k])
    m.solid((0, 0, .35), (.45, .45, .7))
    return m


# ---- inside --------------------------------------------------------------------------------------------------------------------------------------------------

IY = 1.60                                                   # half the depth of the rooms under the arches


def vault_bay(k, seed=0, west="open", east="open"):
    """One arch as a room, 6.3 m long: the white bone overhead and down to the floor, the infill closing front and back, and half a pier at each end with a way through or none."""
    m = Mesh()
    L, w, t = 3.15, 5.2, 4.6
    o = bays.bone(w, t, 11)
    P = np.vstack([o[1:], o[:1]])
    # the sides, but for a doorway cut through at each end where rooms join
    n = len(P)
    for i in range(n-1):
        a, b = P[i], P[i+1]
        side = east if a[0]+b[0] > 0 else west
        ys = [-IY-.14, IY+.14]
        low = max(a[1], b[1]) < 2.32
        spans = [(ys[0], -.62), (.62, ys[1])] if side == "open" and low else [tuple(ys)]
        for y0, y1 in spans:
            q = [(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])]
            bays.toward(m, WHITE, q, (0, 0, 1.6), .95)
        if side == "open" and low:
            sg = 1 if a[0]+b[0] > 0 else -1
            for y in (-.62, .62):
                bays.toward(m, WHITE, [(a[0], y, a[1]), (b[0], y, b[1]), (sg*L, y, b[1]), (sg*L, y, a[1])], (sg*2.8, 0, 1.1), .75)
    for sg, side in ((1, east), (-1, west)):
        if side == "open":
            zt = max(q[1] for q in P if q[1] < 2.32)
            xt = float(np.interp(zt, o[1:12][:, 1], o[1:12][:, 0]))
            bays.toward(m, TRIM, [(sg*xt, -.62, zt), (sg*xt, .62, zt), (sg*L, .62, zt), (sg*L, -.62, zt)], (sg*2.9, 0, 0), .5)
            craft.member(m, (sg*(xt-.02), -.8, zt+.06), (sg*(xt-.02), .8, zt+.06), .16, .20, OAK, "beam1")
        for y0, y1 in ([(-IY, -.62), (.62, IY)] if side == "open" else [(-IY, IY)]):
            m.solid((sg*(w/2+.2), (y0+y1)/2, 1.6), (.62, y1-y0, 3.2))
    f, g = W.infill(k, w, t, seed, inner=True), W.infill("window" if k == "door" else "plain", w, t, seed+5, inner=True)
    m.add(f, (0, -IY-.26, 0)), m.add(g, (0, IY+.26, 0), math.pi)
    m.solid((0, -IY-.1, 2.3), (w, .2, 4.6)) if k != "door" else [m.solid((q*(w/4+.31), -IY-.1, 2.3), (w/2-.62, .2, 4.6)) for q in (-1, 1)]
    m.solid((0, IY+.1, 2.3), (w, .2, 4.6))
    A = np.array([[(x, y, 0.) for x in np.linspace(-L, L, 5)] for y in np.linspace(-IY-.14, IY+.14, 3)])
    m.grid("AyPave", A, A[..., :2]/4+seed*.3, .85, False)
    m.solid((0, 0, -.2), (2*L, 2*IY+.3, .4)), m.solid((0, 0, 4.7), (4., 3.2, .3))
    return m


def loft_room():
    """The loft from within: plaster between the posts, boards underfoot, rafters and the backs of the tiles, a post and a tie every three metres."""
    m, g = Mesh(), bays.rng("loft in")
    X, Y, Hh = LX-.22, LY-.22, LH
    from lite.mesh import Face
    wins = {0: [LX-v for v in (2.4, 5.6, 9.6, 13.4, 16.8)], 1: (0,), 2: [LX-v for v in (3.4, 7.4, 13.8)], 3: (0,)}
    ring = [(X, -Y), (-X, -Y), (-X, Y), (X, Y)]              # seen from within: each face turned to the room
    order = [(0, 0), (1, 3), (2, 2), (3, 1)]
    for i, w in order:
        a, b = ring[i], ring[(i+1) % 4]
        f = Face((*a, 0), (*b, 0), (*a, Hh), (*b, Hh))
        at = [X+v for v in wins[w]] if w == 0 else [X-v for v in ([-q for q in wins[w]])] if w == 2 else [Y]
        holes = [parts.outline("rect", s, .85, .92, 1.05) for s in at]
        door = [parts.outline("rect", X, 0, 1.2, 2.22)] if w == 0 else []
        at = [s for s in at if not door or abs(s-X) > 1.2]
        holes = [parts.outline("rect", s, .85, .92, 1.05) for s in at]+door
        parts.walled(m, f, PLASTER, holes, lay=parts.Lay(f, PLASTER, ground=False))
        O = lambda p, q, ww=.16, h=.10, r="beam0": craft.member(m, p, q, ww, h, OAK, r, up=f.out, col=g.uniform(.6, .85), seed=int(g.integers(999)), arris=.01)
        O(f.at(0, Hh-.10, .03), f.at(f.L, Hh-.10, .03), .20, .14)
        n = round(f.L/3.05)
        for k in range(n+1):
            s = min(max(k*f.L/n, .08), f.L-.08)
            if all(abs(s-q) > .6 for q in at) and not (door and abs(s-X) < .8):
                O(f.at(s, 0, .03), f.at(s, Hh, .03), .19, .14)
        for s in at:
            q = [(s-.46, .85), (s+.46, .85), (s+.46, 1.90), (s-.46, 1.90)]
            m.quad(PANE, *[f.at(*p, -.12) for p in q], [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)
            for k in range(4):
                bays.toward(m, PLASTER, [f.at(*q[k]), f.at(*q[(k+1) % 4]), f.at(*q[(k+1) % 4], -.12), f.at(*q[k], -.12)], f.at(s, 1.4, 2), .75)
            for x in (-.51, .51):
                O(f.at(s+x, .74, .02), f.at(s+x, 2.0, .02), .11, .10, "edge")
            O(f.at(s-.6, 1.95, .02), f.at(s+.6, 1.95, .02), .11, .10, "edge")
            O(f.at(s-.6, .81, .06), f.at(s+.6, .81, .06), .07, .20, "edge")
        for d in door:
            for x in (-.68, .68):
                O(f.at(X+x, 0, .02), f.at(X+x, 2.3, .02), .16, .14)
            O(f.at(X-.8, 2.32, .03), f.at(X+.8, 2.32, .03), .18, .16)
    hole = (4.05, 5.35, -2.4, 1.2)                           # the stair's
    for x0, x1, y0, y1 in ((-X, hole[0], -Y, Y), (hole[1], X, -Y, Y), (hole[0], hole[1], hole[3], Y)):
        cover.boards(m, (x0, y0), (0, 1), (1, 0), y1-y0, x1-x0, 0., OAK, wide=.26, seed=int(x0*3)+30, col=.8)
        m.solid(((x0+x1)/2, (y0+y1)/2, -.12), (x1-x0, y1-y0, .24))
    slope = lambda y: Hh+1.02*(LY-abs(y))-.10
    for q in (-1, 1):
        A = [(-X-.1, q*LY, slope(LY)), (X+.1, q*LY, slope(LY)), (X+.1, 0, slope(0)), (-X-.1, 0, slope(0))]
        bays.toward(m, OAK.mat, A, (0, 0, 1), .42)
        m.hull([(x, y, h) for x in (-X, X) for y, h in ((q*LY, slope(LY)), (q*LY, slope(LY)+.3), (0, slope(0)), (0, slope(0)+.3))])
        for x in np.arange(-X+.2, X, .76):
            craft.member(m, (x, q*(Y+.1), slope(Y+.1)-.07), (x, 0, slope(0)-.07), .10, .13, OAK, "beam1", col=g.uniform(.5, .75), arris=0.)
        craft.member(m, (-X, q*1.35, slope(1.35)-.2), (X, q*1.35, slope(1.35)-.2), .16, .18, OAK, "beam0", col=.65)
    for s in (-1, 1):
        bays.toward(m, PLASTER, [(s*X, -Y, Hh), (s*X, Y, Hh), (s*X, 0, slope(0))], (0, 0, Hh), .85)
    for k in range(1, 6):
        x = -X+k*2*X/6
        craft.member(m, (x, -Y, Hh-.08), (x, Y, Hh-.08), .20, .24, OAK, "beam0", col=.7)
        craft.member(m, (x, 0, Hh), (x, 0, slope(0)-.1), .15, .15, OAK, "beam1", col=.7)
    craft.member(m, (-X, 0, slope(0)-.1), (X, 0, slope(0)-.1), .14, .20, OAK, "beam0", col=.6)
    for q, w in ((-1, 0), (1, 0)):
        m.solid((0, q*(Y+.1), Hh/2), (2*X, .2, Hh)) if q > 0 else [m.solid((s*(X/2+.3), q*(Y+.1), Hh/2), (X-.6, .2, Hh)) for s in (-1, 1)]
    m.solid((X+.1, 0, 1.6), (.2, 2*Y, 3.2)), m.solid((-X-.1, 0, 1.6), (.2, 2*Y, 3.2))
    for x, y in ((hole[0], hole[3]), (hole[1], hole[3]), (hole[0], hole[2]+.5)):
        works.pole(m, (x, y, 0), (x, y, 1.0), .05, OAK, seed=int(x*7))
    works.pole(m, (hole[0], hole[2]+.5, .95), (hole[0], hole[3], .95), .035, OAK, seed=8), works.pole(m, (hole[0], hole[3], .95), (hole[1], hole[3], .95), .035, OAK, seed=9)
    m.solid((hole[0], (hole[2]+hole[3])/2, .5), (.06, hole[3]-hole[2], 1.))
    return m


def hearth():
    from stock import slab
    m = Mesh()
    slab(m, TRIM, -1.05, -.05, 1.05, .95, 0, .16, .02, row=bays.band("mould"))
    for q in (-1, 1):
        slab(m, BRICK, *(sorted((q*.72, q*1.02))[:1]), 0, max(q*.72, q*1.02), .72, .16, 1.42, .02)
        m.solid((q*.87, .36, .8), (.3, .72, 1.6))
    m.quad(BRICK, (.72, .02, .16), (-.72, .02, .16), (-.72, .02, 1.42), (.72, .02, 1.42), None, .22)
    slab(m, TRIM, -1.12, 0, 1.12, .84, 1.42, 1.60, .02, row=bays.band("wells"), under=True)
    P = [(-1.0, .70, 1.60), (1.0, .70, 1.60), (.6, .42, 3.1), (-.6, .42, 3.1)]
    m.quad(PLASTER, *P[::1], None, .8) if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] > 0 else m.quad(PLASTER, *P[::-1], None, .8)
    for q in (-1, 1):
        bays.toward(m, PLASTER, [(q*1.0, .0, 1.6), (q*1.0, .70, 1.6), (q*.6, .42, 3.1), (q*.6, 0, 3.1)], (q*9, .3, 2), .7)
    m.solid((0, .4, 1.51), (2.2, .8, .18)), m.solid((0, .4, .08), (2.1, 1., .16)), m.solid((0, .25, 2.3), (1.6, .5, 1.5))
    craft.member(m, (-.7, .5, 1.05), (.7, .5, 1.05), .03, .03, BRONZE, "bar", arris=0.)
    return m


def inside():
    h = Halls("ArchHouse", mix=dict(plain=4, arch=4, niche=2), seed=3)
    D = 5.55                                                  # the loft's floor over the rooms under the arches
    h.put("AyVaultBayA", lambda: vault_bay("window", 0, west="shut"), -6.3, 0), h.put("AyVaultBayB", lambda: vault_bay("door", 1), 0, 0), h.put("AyVaultBayC", lambda: vault_bay("window", 2, east="shut"), 6.3, 0)
    h.put("AyLoftRoom", loft_room, 0, 0, D)
    h.put("AyHouseSteps", lambda: straight_stair(5.55, 3.9, 1.05), 4.7, -.1, 0)
    h.put("AyStairWell", stairwell, 4.7, 0, 0)
    h.put("AyOakLeaf", W.oak_leaf, 0, -IY-.13, .02), h.put("AyOakLeaf", W.oak_leaf, 0, -LY+.24, D+.02)
    h.doors += [dict(slot="ayleid/arches/in", base="AyOakLeaf", at=[0, -IY-.13, 0.], turn=0., to="outside", says="out to the yard"), dict(slot="ayleid/arches/loft/in", base="AyOakLeaf", at=[0, -LY+.24, D], turn=0., to="outside", says="out to the gallery")]
    h.zones += [dict(zone="kitchen", lo=[-8.3, -1.55, 0], hi=[-4.3, 1.55, 3.4]), dict(zone="common room", lo=[-2.2, -1.55, 0], hi=[2.2, 1.55, 3.4]), dict(zone="store", lo=[5.5, -1.55, 0], hi=[8.3, 1.55, 3.4]), dict(zone="sleeping loft", lo=[-9.3, -2.4, D], hi=[-3.2, 2.4, D+2.3]), dict(zone="loft landing", lo=[-3.2, -2.4, D], hi=[3.9, 2.4, D+2.3]), dict(zone="lodgers' end", lo=[5.5, -2.4, D], hi=[9.3, 2.4, D+2.3])]
    # the cellar: the hall the arches were built to reach, down a stair in the store
    C = Halls("cellar", mix=dict(plain=4, arch=4, niche=2, broken=.6), seed=6)
    C.stair(0, 0, "s", -1.5, ceil="none").stair(0, 1, "s", -3.), C.hall(0, 2, 1, 1, -3.)
    C.room(-1, 3, 3, 3, -3., name="cellar")
    C.open((0, 2), (0, 3), "wide"), C.wall((0, 0), "s", None)
    C.wall((-1, 4), "w", "niche"), C.wall((1, 4), "e", "niche"), C.wall((0, 5), "n", "grate"), C.wall((-1, 5), "n", "arch"), C.wall((1, 5), "n", "broken")
    C.lamp((-1, 3), "s"), C.lamp((1, 5), "e"), C.finish()
    h.add(C, (7.2, 3.36, 0.))
    h.put("AyCellarWay", cellar_way, 7.2, 1.86, 0)
    # the hearth and what the house is furnished with
    h.put("AyHearth", hearth, -8.35, 0, 0, -math.pi/2)
    h.fires += [dict(id="hearth", kind="hearth", at=[-7.95, 0, .17], width=.95, light=True, light_at=[-7.1, 0, .9], shadow=True, fixture="built in")]
    m, f = wares.lantern("box", "rope", BRONZE, wares_glass(), F, OAK, drop=1.0)
    for i, (x, y, z) in enumerate(((0, .2, 3.35), (6.9, .3, 3.3), (-6.4, .0, D+3.1), (1.6, 0, D+3.1), (7.4, 0, D+3.1))):
        h.put("AyHangLamp", lambda: m, x, y, z)
        h.fires += wares.burn(f, f"lamp-{i}", (x, y, z), 0., fixture="AyHangLamp", kind="lantern")
    for i, (x, y, z) in enumerate(((-6.3, -1.3, 1.95), (6.3, -1.3, 1.95), (-7.2, -2.2, D+1.4), (4., -2.2, D+1.4), (-6.2, 2.2, D+1.4), (9., 0, D+1.4))):
        h.light((x, y, z), (1., .93, .80), 70, 5.5, "daylight at a window", id=f"window-{i}")
    F_ = "the family"
    h.held("table", "square table", "table", {"middle": "zone:common room", "faces": "n"}, "they eat here when it rains", must=True)
    h.held("chair-1", "chair", "seat", {"at": "table", "side": "left"}, "his", user="the father")
    h.held("chair-2", "woven chair", "seat", {"at": "table", "side": "right"}, "hers: she is Saxhleel and will not sit on boards", user="the mother")
    h.held("cupboard", "narrow low cupboard", "shelf", {"against": "n", "in": "zone:common room", "along": .12}, "dishes", owner=F_)
    h.held("pegs", "short cloak pegs", "dressing", {"hung": "s", "in": "zone:common room", "along": .9, "height": 1.7}, "by the door")
    h.held("cooktable", "narrow table", "table", {"against": "n", "in": "zone:kitchen", "along": .5}, "for cutting and kneading", user="the mother")
    h.held("jar-1", "tall jar", "store", {"against": "s", "in": "zone:kitchen", "along": .92}, "water from the creek, settled", owner=F_)
    h.held("wood", "short firewood", "store", {"against": "s", "in": "zone:kitchen", "along": .15}, "for the hearth", owner=F_)
    h.held("casks", "stack of small casks", "store", {"against": "s", "in": "zone:store", "along": .5}, "beer for travellers on the old road", owner=F_)
    h.held("crates", "stack of crates", "store", {"against": "e", "in": "zone:store", "along": .8}, "white stone chips, packed for a mason in Gideon", owner=F_)
    h.held("bed-1", "wide bed", "bed", {"against": "w", "in": "zone:sleeping loft", "along": .5}, "the parents'", user="the father", owner=F_)
    h.held("cradle", "cradle", "bed", {"against": "n", "in": "zone:sleeping loft", "along": .62}, "the last egg to hatch slept here", user="the child", owner=F_)
    h.held("chest", "household chest", "container", {"against": "s", "in": "zone:sleeping loft", "along": .62}, "clothes and the family's money", owner=F_, contents="household", lock=1)
    h.held("drawers", "narrow chest of drawers", "shelf", {"against": "n", "in": "zone:sleeping loft", "along": .88}, "linen", owner=F_)
    h.held("rug", "rush rug", "dressing", {"middle": "zone:loft landing", "faces": "n"}, "her mother's work")
    h.held("bench", "short street bench", "seat", {"against": "n", "in": "zone:loft landing", "along": .5}, "for whoever waits for a bed")
    h.held("shelf", "narrow tall book shelves", "shelf", {"against": "n", "in": "zone:loft landing", "along": .16}, "things dug out of the bank", owner=F_)
    h.held("cot-1", "sleeping pallet", "bed", {"against": "n", "in": "zone:lodgers' end", "along": .8}, "a bed to let: the player's for a night", user="a traveller", owner="free")
    h.held("cot-2", "sleeping pallet", "bed", {"against": "s", "in": "zone:lodgers' end", "along": .8}, "the other bed to let", user="a traveller", owner="free")
    h.held("night", "narrow night table", "table", {"against": "e", "in": "zone:lodgers' end", "along": .5}, "between the two beds", owner="free")
    h.goods("table", ["ArgonianLakeHouse.esl:000009", "Skyrim.esm:0319E3", "ArgonianLakeHouse.esl:00000C"], "dishes and a cup, left from the morning", "kitchen", "some", F_)
    h.goods("cupboard", ["ArgonianLakeHouse.esl:00000C", "ArgonianLakeHouse.esl:000009", "HearthFires.esm:00353C"], "bowls, a dish, butter under a cloth", "kitchen", "some", F_)
    h.goods("cooktable", ["HearthFires.esm:003538", "Here There Be Monsters - Curse of Cipactli.esp:0BDB9E", "Journey to Baan Malur.esp:0A91A4", "HearthFires.esm:003534"], "dough, a cut of crocodile, a mortar and milk", "kitchen", "some", F_)
    h.goods("drawers", ["HearthFires.esm:00C1DE", "Skyrim.esm:0B9BE0"], "a doll and a candle", "household", "few", F_)
    h.goods("shelf", ["Skyrim.esm:05AD9F", "Skyrim.esm:063B45", "Skyrim.esm:01ACB9", "ArgonianLakeHouse.esl:00000B"], "moonstone, a garnet, a book nobody here can read and a glass beaker: elven things the family sells to those who ask", "for sale", "some", F_)
    h.goods("night", ["Skyrim.esm:0B9BE0", "Skyrim.esm:0319E3"], "a candle and a cup", "household", "few", "free")
    h.thing("rack", "AyCabinet", W.cabinet, 5.7, 14.35-.98, -3., -math.pi/2, role="store", top=(1.5, .4, .62), size=(1.8, .55, 2.1), why="the elves' own press: cheeses on it now", tried="it came with the cellar")
    h.goods("rack", ["HearthFires.esm:00353C", "ArgonianLakeHouse.esl:00000C", "HearthFires.esm:003043"], "butter, covered bowls, a crock of clay", "stores", "some", F_)
    h.held("barrels", "wide barrel stand", "store", {"against": "e", "in": "zone:cellar", "along": .25}, "beer, kept cold by the stone", owner=F_)
    h.held("roots", "stack of jars", "store", {"against": "s", "in": "zone:cellar", "along": .12}, "pickled roots", owner=F_)
    h.held("sacks", "tied sack", "store", {"against": "n", "in": "zone:cellar", "along": .5}, "saltrice, off the floor of the wet end", owner=F_)
    h.goods({"against": "w", "in": "zone:cellar", "along": .8}, ["Skyrim.esm:034CD6", "Skyrim.esm:0319E3"], "old linen and a cracked cup", "stores", "few", F_, wide=1.2)
    h.free += [dict(id="loft-mid", at="zone:loft landing", why="the way from the gallery to the stair"), dict(id="yard-way", at="zone:common room", why="the way in from the door")]
    h.kind = "home"
    return h


def straight_stair(H_, run, w):
    """A steep boarded stair rising towards -y, its foot at +y... it stands along the pier between two rooms."""
    m = Mesh()
    n = 24
    for i in range(n):
        y, z = 1.35-(i+1)*run/n*.98, (i+1)*H_/n
        craft.member(m, (-w/2, y, z-.025), (w/2, y, z-.025), .24, .05, OAK, f"board{i % 4}", up=(0, 0, 1), col=.75+.05*(i % 3), arris=.004)
        if i % 2 == 0:
            m.solid((0, y-.04, z-.03), (w, .33, .22))
    for q in (-1, 1):
        craft.member(m, (q*w/2, 1.35, .0), (q*w/2, 1.35-run*.98, H_-.1), .06, .26, OAK, "beam0", up=(0, 0, 1))
    return m


def stairwell():
    """The shaft cut through the old road for the stair: its four white sides from the vault to the loft's boards."""
    m = Mesh()
    x, y0, y1, z0, z1 = .66, -2.42, 1.22, 3.0, 5.56
    P = [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    for i in range(4):
        a, b = P[i], P[(i+1) % 4]
        bays.toward(m, WHITE, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (0, -.6, 4.2), .7)
    return m


def cellar_way():
    """Where the store's back wall was broken through to the elves' stair: a low arch of rough brick."""
    m = Mesh()
    o = bays.bone(1.5, 2.25, 8)
    for i in range(1, len(o)-1):
        a, b = o[i], o[i+1]
        for y in (-.32,):
            c = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            n = np.array((c[0], c[1]-.9))
            n = n/np.linalg.norm(n)*.26
            bays.toward(m, BRICK, [(a[0], y, a[1]), (b[0], y, b[1]), (b[0]+n[0], y, b[1]+n[1]), (a[0]+n[0], y, a[1]+n[1])], (c[0], -9, c[1]), .9)
        bays.toward(m, BRICK, [(a[0], -.32, a[1]), (b[0], -.32, b[1]), (b[0], .1, b[1]), (a[0], .1, a[1])], (0, 0, 1.), .7)
    m.poly("AyDark", [(p[0], .0, p[1]) for p in o], None, .05)
    return m


VIEWS = dict(outside={"from the yard": ((9.5, -16.5, 3.0), (-1, 0, 4.6), 22), "from the creek": ((-21, -13, 2.0), (-3, 0, 4.6), 24), "at the door": ((3.6, -8.6, 2.4), (-.6, -1, 3.0), 18), "at the yard fire": ((3.4, -9.6, 2.3), (8.8, -4.6, 1.5), 22), "from behind": ((15, 15.5, 3.2), (0, 0, 5), 22)},
             inside={"the common room": ((2.3, -1.2, 1.7), (-3, .8, 1.3), 13), "the kitchen": ((-4.1, -1.2, 1.7), (-8.4, .5, 1.1), 13), "the loft": ((3.4, 1.9, 7.2), (-7, -.8, 6.4), 14), "the beds to let": ((5.8, -1.9, 7.25), (9.2, 1., 6.1), 13), "the elves' cellar": ((9.6, 12.2, -1.35), (4.8, 19., -2.0), 14)})
HOUR = "dusk"
EXPOSURE = dict(outside=.5, inside=1.5)
