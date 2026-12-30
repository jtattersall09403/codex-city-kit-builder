"""The library that its own books burst: half a white dome on a reed island with a hillside of books against it, tunnels down through what is pressed below, and a dead king's halls behind them."""
import math

import numpy as np

import ground
import bays
import sets
import works_ay as W
from halls import Halls, Place

G = .95                                                     # the island's top


def heap(x, y):
    """How high the books lie: to the break in the dome behind, running out to the reeds in front."""
    r = math.hypot(x, y)
    back = 5.0*min(1., max(0., (8.25-r)/.5)) if y > 0 else 0.
    front = 5.2*math.exp(-(max(0., -y+1.)/7.4)**2.1)*math.exp(-(x/(6.2+.55*max(0., -y)))**4)
    h = max(back if r < 8. else 0., front if y <= 0 else front*(r < 8.))
    path = math.exp(-((x-1.6*math.sin(y*.45))/.75)**2)*(y < 1)            # trodden up the slope
    h = h*(1-.10*path)
    m = math.exp(-(((x-6.6)/1.5)**2+((y+6.6)/2.2)**2))                      # where the tunnel goes in
    return max(0., h*(1-m)-.02)


def outside():
    P = Place("Library")
    P.put("AyHalfDome", lambda: W.half_dome(8.6, 3.6), 0, 0, G, math.pi/2)
    P.put("AyBookSlope", lambda: W.book_slope(heap, -15, -19, 15, 8, 420, 2), 0, 0, G)
    for i, a in enumerate((.35, .95, 1.57, 2.2, 2.8)):        # the highest shelves still stand on what is under them
        r = 7.05
        P.put(f"AyBookcase{i % 3}", lambda i=i: W.bookcase(1.8, 2.7, i % 3, .75), r*math.cos(a), r*math.sin(a), G+4.55, a+math.pi/2)
    P.thing("reading-table", "AyTable2", W.table, .6, 3.4, G+4.92, .3, top=(1.9, .8, .86), size=(2., .9, .86), why="the last table where a book can be laid down", tried="stone tables of the game are Nordic")
    P.thing("reading-bench", "AyBench", W.bench, .9, 2.5, G+4.92, .3+math.pi, role="seat", size=(1.6, .46, .44), why="a scholar of Stormhold sat here last spring", tried="held benches are timber")
    P.put("AyLampStand", W.lamp_stand, -2.2, 4.4, G+4.9), P.light((-2.2, 4.4, G+6.7), watts=170, radius=8, why="the reading lamp")
    P.put("AyLampStand", W.lamp_stand, 3.6, 4.6, G+4.9), P.light((3.6, 4.6, G+6.7), watts=170, radius=8, why="the reading lamp")
    P.put("AyTuskDoor", lambda: W.tusk_arch(1.7, 2.9, .42, .9, drop=False), 7.1, -8.0, G-.05, -.55)
    P.put("AyBookDoor", book_door, 7.1, -8.0, G-.05, math.pi-.55)
    for i, (x, y, h, t) in enumerate(((-11.6, -2, 0, .4), (-12.8, -8, 2.4, 1.3), (12.2, 1.5, 3.3, 2.2), (-10.4, 5.2, 1.4, 3.), (11.4, 7.4, 0, .1))):
        P.put(f"AyLibraryColumn{i}", lambda h=h, i=i: W.column(5.6, .36, h, i, .5 if i == 0 else 0), x, y, G-.1, t)
    P.put("AyRubble11", lambda: W.rubble(3., 22, 11, big=.9), -9.6, -11.8, G-.1), P.put("AyDrums3", lambda: W.drums(3, .33), 10.2, -13.5, G-.1, -.5)
    for i, a in enumerate((.25, 1.3, 2.1, 3.0)):
        P.put(f"AyDrape{i % 3}", lambda i=i: W.drape(6, i % 3, (1., 3.), 1.1), 8.7*math.cos(a), 8.7*math.sin(a), G+3.55, a+math.pi/2)
    P.put("AyPages", pages, 0, 0, 0)
    g = bays.rng("library")
    for i in range(22):
        a, r = g.uniform(0, math.tau), g.uniform(12, 34)
        x, y = r*math.cos(a), r*math.sin(a)
        P.plants.append(dict(id=f"isle-{i}", kind=("fern", "leafy", "tree")[i % 3], at=[round(x, 2), round(y, 2), round(float(ground.ground(x, 220+y)), 2)], tall=(.9, 1.1, 9.)[i % 3], wide=(1., 1.1, 6.)[i % 3]))
    P.goods("reading-table", ["Skyrim.esm:01ACB9", "Skyrim.esm:033761"], "the books she was copying, and her notes", "papers", "some")
    P.zones.append(dict(zone="reading floor", lo=[-6., .5, G+4.9], hi=[6., 6.5, G+7.6]))
    P.doors.append(dict(slot="ayleid/library", base="AyBookDoor", at=[7.1, -8.0, G], turn=math.pi-.55, to="BookTunnels", says="into the tunnels"))
    return P


def book_door():
    """A door made by somebody since: boards off a shelf, hung in the bone of the old one."""
    from lite import craft
    from lite.mesh import Mesh
    from stock import W as OAK
    m = Mesh()
    o = bays.bone(1.66, 2.86, 9)
    for i in range(6):
        x = -.70+i*.28
        z = float(np.interp(abs(x)+.12, o[1:11][::-1, 0], o[1:11][::-1, 1]))
        craft.member(m, (x, 0, .03), (x, 0, z), .27, .05, OAK, f"board{i % 4}", up=(0, 1, 0), col=.75+.06*(i % 3), arris=.004)
    for z in (.5, 1.6):
        for y in (-.045, .045):
            craft.member(m, (-.74+.1*(z > 1), y, z), (.74-.1*(z > 1), y, z), .16, .035, OAK, "board1", up=(0, 0, 1), arris=.003)
    m.solid((0, 0, 1.4), (1.5, .12, 2.8))
    return m


def pages():
    """Wet leaves of paper a long way out in the reeds."""
    from carve import loose_books
    from lite.mesh import Mesh
    from stock import CLOTH
    m, g = Mesh(), bays.rng("pages")
    for i in range(150):
        a, r = g.uniform(-2.9, -.2), 9+18*g.uniform(0, 1)**1.4
        x, y = r*math.cos(a), r*math.sin(a)
        z = max(float(ground.ground(x, 220+y)), 0.)+.02
        t, w, d = g.uniform(0, 6.3), .15, .20
        c, s = math.cos(t), math.sin(t)
        P = [(x+p*w*c-q*d*s, y+p*w*s+q*d*c, z+g.uniform(0, .05)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m.quad(CLOTH, *P, [(.30, .275), (.31, .275), (.31, .28), (.30, .28)], g.uniform(.6, 1.))
        if i % 3 == 0:
            loose_books(m, (x+.4, y, z-.02), 1, (.05, .05), i)
    return m


def inside():
    from carve import Hollow, loose_books
    from lite.mesh import Mesh
    from stock import BOOK
    h = Halls("BookTunnels", mix=dict(plain=3, arch=4, niche=1, begun=0.001), seed=5, ceilings=dict(coffer=10, broken=.4))
    R = Hollow("AyBooks", BOOK, voxel=.34, soft=.4, rough=.09, seed=4, foot=.16)
    R.way([(0, -27, 5.), (0, -22, 5.), (2.4, -17, 3.6), (2.2, -11, 2.0), (0, -6.5, .4), (0, -1.4, 0), (0, -.9, 0)], 1.9, 2.55)
    R.way([(2.2, -11, 2.), (8.5, -9.5, 1.2), (12.5, -12.5, .8)], 1.7, 2.3).vault((14.4, -13.6, .8), (2.7, 2.4), 2.9)
    R.way([(2.4, -17, 3.6), (-3.8, -15.6, 3.4), (-7.6, -11.4, 3.2)], 1.7, 2.3).vault((-9., -9.6, 3.2), (3.4, 2.8), 3.4)
    for k, m in R.pieces(tris=15000, chunk=11., tint=lambda V, N: np.where(N[:, 2:] > .5, .62, 1.)*[[1., .97, .92]], uvscale=1.).items():
        h.put(k, lambda m=m: m, 0, 0)
    litter = Mesh()
    for i, (x, y, z, n) in enumerate(((0, -24, 5., 9), (2.6, -15, 3.1, 10), (1.2, -8.6, 1.1, 10), (13.6, -13, .8, 26), (-9.4, -9, 3.2, 28), (0, -3.4, .1, 8))):
        loose_books(litter, (x, y, z+.02), n, (.6 if n < 20 else 1.4, .9 if n < 20 else 1.1), 40+i)
    h.put("AyBookLitter", lambda: litter, 0, 0)
    h.room(0, 0, 1, 2, name="tomb door").room(-1, 2, 3, 5, high=6., name="finished hall")
    h.hall(0, 7, 1, 1).room(-1, 8, 3, 4, high=6., name="last hall")
    h.hall(2, 4, 1, 1).room(3, 3, 3, 3, name="half-cut hall")
    h.open((0, 1), (0, 2), "wide"), h.open((0, 6), (0, 7), "door"), h.open((0, 7), (0, 8), "door"), h.open((1, 4), (2, 4), "door")
    h.wall((0, 0), "s", "door"), h.wall((0, 11), "n", "arch")
    for i, j in ((3, 3), (4, 3), (5, 3), (3, 5), (4, 5), (5, 5), (5, 4), (3, 4)):
        h.set(i, j, ceil="raw" if i > 3 else "plain")
        for s, on in (("s", j == 3), ("n", j == 5), ("e", i == 5), ("w", i == 3 and j != 4)):
            if on:
                h.wall((i, j), s, "raw" if i == 5 or (i, j) == (4, 5) else "begun")
    h.set(4, 4, ceil="raw"), h.set(5, 4, ceil="raw")
    for j in (3, 5):
        h.wall((-1, j), "w", "niche"), h.wall((1, j), "e", "grate") if j != 4 else None
    h.wall((-1, 10), "w", "niche"), h.wall((1, 10), "e", "niche")
    for c, s in (((0, 0), "e"), ((-1, 2), "s"), ((1, 6), "n"), ((-1, 6), "n"), ((3, 5), "w"), ((-1, 8), "s"), ((1, 8), "s"), ((-1, 11), "n"), ((1, 11), "n")):
        h.lamp(c, s)
    h.finish()
    h.put("AyBookDoor", book_door, 0, -26.6, 5.02, math.pi), h.put("AyTuskDoor", lambda: W.tusk_arch(1.7, 2.9, .42, .9, drop=False), 0, -26.5, 4.98)
    h.doors.append(dict(slot="ayleid/library/in", base="AyBookDoor", at=[0, -26.6, 5.], turn=math.pi, to="outside", says="out to the reeds"))
    h.zones += [dict(zone="book tunnel", lo=[-1.2, -26, 0.], hi=[3.4, -2, 7.]), dict(zone="side burrow", lo=[12., -15.6, .8], hi=[16.8, -11.6, 3.5]), dict(zone="old reading room", lo=[-12., -12, 3.2], hi=[-6., -7.2, 6.4])]
    for i, (x, y, z) in enumerate(((.62, -20.4, 5.), (1.5, -13.4, 2.6), (-.62, -5.4, .3))):
        h.put("AyClusterS", lambda: W.cluster(6, .55), x, y, z), h.light((x*.6, y, z+1.1), (.85, .92, .95), 60, 5, "a chip of welkynd left by a scholar to find the way back")
    h.fires += [dict(id="lamp-burrow", kind="candle", at=[14.9, -14.6, 1.72], light=True, fixture="built in"), dict(id="lamp-room", kind="candle", at=[-9.5, -10.6, 4.12], light=True, fixture="built in")]
    h.thing("stack-b", "AyBookStack", book_stack, 14.9, -14.6, .82, .3, top=None, size=(.6, .5, .84), why="books piled for a table, a candle on them", tried="held tables would not have come down the tunnel")
    h.thing("stack-r", "AyBookStack", book_stack, -9.5, -10.6, 3.22, 1.2, top=None, size=(.6, .5, .84), why="books piled for a table, a candle on them", tried="held tables would not have come down the tunnel")
    for i, (x, y, t, s) in enumerate(((-9.4, -7.35, math.pi, 0), (-11.7, -9.6, -math.pi/2, 1))):
        h.thing(f"case-{i}", f"AyBookcase{s}", lambda s=s: W.bookcase(1.8, 2.7, s, .75), x, y, 3.2, t, role="store", top=(1.5, .4, .62), size=(1.8, .55, 2.7), why="a press the books closed over, still in order", tried="held bookcases are timber")
    h.goods({"against": "e", "in": "zone:side burrow", "along": .5}, ["Skyrim.esm:033761", "Skyrim.esm:01D4EC", "Skyrim.esm:0319E3", "Skyrim.esm:063B46"], "the packs of the three dead brothers: scrolls, a torch, a cup, a cut amethyst", "stores", "some", "the three brothers", wide=1.6)
    h.goods({"against": "s", "in": "zone:old reading room", "along": .5}, ["Skyrim.esm:01ACB9", "Skyrim.esm:04C3C6", "Skyrim.esm:0B9BE0"], "spell tomes that the damp has not touched, a pen and a candle", "papers", "some", wide=1.4)
    h.thing("throne", "AyThrone", W.throne, 0, 33.4, 0, math.pi, role="seat", size=(1.9, 1.7, 2.9), why="the Fenlord sits here", tried="held high seats are timber or Dunmer")
    h.thing("fenlord", "AyCoffer", W.coffer, 1.9, 33.7, 0, math.pi, role="container", size=(1.2, .7, .75), why="glass arms and gold, behind his throne", tried="held ayleid reliquary: a record only")
    for q in (-1, 1):
        h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 10.5), h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 16.5), h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 28.5)
        h.thing(f"tomb-{q}", "AyTomb", W.tomb, q*3.25, 13.5, 0, math.pi/2, role="container", size=(3.1, 1.75, 1.35), why="his captains", tried="the game's stone coffins are Nordic")
    for i, (x, y, t) in enumerate(((-3.6, 25., -math.pi/2), (3.6, 25.4, math.pi/2))):
        h.thing(f"seat-{i}", "AyBench", W.bench, x, y, 0, t, role="seat", size=(1.6, .46, .44), why="a place for a court that never came", tried="held benches are timber", top=(1.4, .4, .44) if i else None)
    h.goods("seat-1", ["Skyrim.esm:0319E3", "Skyrim.esm:063B45"], "a cup and one garnet, set out for a guest", "offerings", "few")
    h.put("AyRubble12", lambda: W.rubble(1.8, 20, 12, big=.7), 15.4, 14.6), h.put("AyRubble13", lambda: W.rubble(1.3, 12, 13, "AyDark", .6), 14.2, 10.)
    h.thing("block", "AyMasonBlock", mason_block, 11.4, 10.6, 0, .3, top=(1.1, .7, .8), size=(1.3, .85, .8), why="the block they are working: the drafted edge is half done", tried="held half-carved block is wood")
    h.goods("block", ["Journey to Baan Malur.esp:04EF1F", "Skyrim.esm:034CDD"], "a chisel, and the dust of the one who held it", "tools", "few")
    h.light((14.4, 12, 2.6), (.9, .95, 1.), 160, 7, "a crystal the masons work by"), h.put("AyClusterB", lambda: W.cluster(2, 1.2), 14.6, 12.6)
    sets.dress(h, "finished hall", "books", .8), sets.dress(h, "last hall", "shrine", .9), sets.dress(h, "half-cut hall", "work", .6)
    h.free += [dict(id="nave", at="zone:finished hall", why="the way to the throne"), dict(id="cut", at="zone:half-cut hall", why="room for the masons to swing")]
    return h


def book_stack():
    from carve import loose_books
    from lite.mesh import Mesh
    m = Mesh()
    for i in range(14):
        a = Mesh()
        loose_books(a, (0, 0, 0), 1, (.02, .02), 300+i)
        lo, hi = a.bounds()
        m.add(a, (0, 0, i*.058-lo[2]*.3))
    from stock import CLOTH
    m.lathe(CLOTH, (0, 0, .83), [(.028, 0), (.028, .10), (.004, .105)], 7, 1.)
    m.solid((0, 0, .42), (.34, .34, .84))
    return m


def mason_block():
    from lite.mesh import Mesh
    from stock import WHITE, slab
    m = Mesh()
    slab(m, WHITE, -.62, -.40, .62, .40, 0, .72, .05, under=False)
    slab(m, WHITE, -.55, -.33, .20, .33, .70, .80, .04)
    m.solid((0, 0, .4), (1.24, .8, .8))
    return m


VIEWS = dict(outside={"the hillside of books": ((-13, -25, 2.7), (.5, -1, 5.0), 26), "up the path": ((1.4, -15.6, 2.9), (0, 3, 6.6), 18), "the shelves that stand": ((-2.4, -1.6, G+6.7), (2.6, 6.4, G+5.9), 15), "the tunnel mouth": ((3.6, -14.6, 2.6), (7.6, -7.2, 2.5), 24), "from behind": ((16, 21, 3.4), (-1, 0, 6), 26)},
             inside={"through the books": ((.2, -23.2, 6.6), (2.4, -15, 4.6), 15), "the old reading room": ((-6.6, -11.2, 4.85), (-11, -8.4, 4.2), 13), "the finished hall": ((.8, 4.9, 1.65), (-.6, 18, 1.7), 15), "the half-cut hall": ((7.9, 13.6, 1.7), (15.6, 11, 1.4), 14), "before the throne": ((-1.6, 23.2, 1.65), (.4, 34, 1.7), 17)})
HOUR = "dawn"
EXPOSURE = dict(outside=.5, inside=1.7)
