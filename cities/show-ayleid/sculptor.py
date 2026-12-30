"""The sculptor's house: a tall arch on a mound ringed with ward-stakes, a stair down a shaft open to the sky, and the court where a lord set up his dead slaves on silver rods."""
import math

import ground
import bays
import sets
import works_ay as W
from halls import Halls, Place, ring_room

DEEP = .2                                                    # the well outside is one storey, dug in the mound: below that the marsh's water would stand in it, and the shaft goes on inside


def outside():
    P = Place("Sculptor")
    P.add(ring_room("Shaft", 12, 1, {(0, 9): "door"}, ("arch", "plain", "grate", "plain", "niche"), domed=None, mark=True, z=DEEP))
    P.zones.clear()
    for i in range(6):
        a = (i+10)*math.pi/6
        P.put("AySpiralStep", W.spiral_step, W.SIDES_OF[12]*math.cos(a), W.SIDES_OF[12]*math.sin(a), DEEP+i*.75, a+math.pi/2)
    for i in range(24):
        P.put("AyWalkRim", lambda: W.walk(5.55, 8.7, post=False), 0, 0, DEEP+4.52, i*math.pi/12)
    P.put("AyTuskTall", lambda: W.tusk_arch(3., 9.2, .78, .95), 10.2, 5.6, 4.6, .55)
    P.put("AyLeaf", W.leaf, 0, -W.SIDES_OF[12]-.25, DEEP+.02, 0)
    g = bays.rng("sculptor")
    for i in range(16):                                      # the stakes lean in, their faces to the arch
        a = i*math.tau/16+g.uniform(-.1, .1)
        if abs(math.sin(a/2)) < .2:
            continue
        r = 14.5+g.uniform(-1, 1)
        x, y = r*math.cos(a), r*math.sin(a)
        P.put(f"AyStake{i % 4}", lambda i=i: W.stake(2.2+.25*(i % 4), i % 4, i % 4 != 3), x, y, float(ground.ground(220+x, y)), a+math.pi/2)
    heads = ((20, -14, 1.3, .2), (24, -13.4, 2.3, -.3), (28.2, -14.2, .9, .5), (19.6, -19.4, 5.4, .15), (23.6, -20.6, 1.7, .6), (27.6, -19.6, 3.1, -.5), (31.4, -17.2, 1.1, .1))
    for i, (x, y, h, lean) in enumerate(heads):               # the forecourt: the heads of its pillars, the rest under silt
        P.put(f"AyPillarHead{i}", lambda i=i, lean=lean: W.column(6.4, .42, 0 if i in (0, 1, 3, 5) else 5.6, i, lean), x, y, float(ground.ground(220+x, y))-6.4+h, i*1.1)
    P.put("AySilt", lambda: W.silt(14, -27, 34, -8, lambda x, y: float(ground.ground(220+x, y))+.10+.75*math.exp(-((x-24)**2+(y+17)**2)/40)-.5*(1-math.exp(-((x-24)**2+(y+17)**2)/70)), 1, -9), 0, 0, 0)
    for x, y in ((25.7, -16.6), (21.2, -16.4)):
        P.put("AyClusterB", lambda: W.cluster(2, 1.2), x, y, float(ground.ground(220+x, y))+.6), P.light((x, y, 3.2), watts=60, radius=6, why="shining stones the diggers uncovered")
    P.put("AyLampStand", W.lamp_stand, 2.2, -4.2, DEEP), P.light((2.2, -4.2, DEEP+1.8), watts=90, radius=7, why="a crystal in its cup")
    P.put("AyLampStand", W.lamp_stand, -2.2, -4.2, DEEP), P.light((-2.2, -4.2, DEEP+1.8), watts=90, radius=7, why="a crystal in its cup")
    P.put("AyRubble7", lambda: W.rubble(1.4, 12, 7), -2.2, 2.8, DEEP)
    for i in range(5):
        a = (.7, 1.9, 3.0, 4.2, 5.6)[i]
        P.put(f"AyDrape{i % 3}", lambda i=i: W.drape(5, i % 3, (1., 3.), 1.1), 5.62*math.cos(a), 5.62*math.sin(a), DEEP+4.44, a-math.pi/2)
    for i in range(18):
        a, r = g.uniform(0, math.tau), g.uniform(17, 40)
        x, y = r*math.cos(a), r*math.sin(a)
        P.plants.append(dict(id=f"mound-{i}", kind=("fern", "leafy", "tree")[i % 3], at=[round(x, 2), round(y, 2), round(float(ground.ground(220+x, y)), 2)], tall=(.8, 1., 9.)[i % 3], wide=(1., 1., 6.)[i % 3]))
    P.doors.append(dict(slot="ayleid/sculptor", base="AyLeaf", at=[0, -W.SIDES_OF[12]-.25, DEEP], turn=0., to="SculptorsCourt", says="into the court of the dead"))
    return P


def inside():
    h = Halls("SculptorsCourt", mix=dict(plain=4, arch=4, niche=1, broken=.5), seed=7)
    h.hall(2, 1, 1, 2, name="way in")
    S = ring_room("shaft", 12, 2, {(0, 3): "door", (1, 9): "door"}, ("arch", "plain", "niche", "plain"), domed=None, z=0., seed=1)
    for i in range(6):
        a = (i+4)*math.pi/6
        S.put("AySpiralStep", W.spiral_step, W.SIDES_OF[12]*math.cos(a), W.SIDES_OF[12]*math.sin(a), i*.75, a+math.pi/2)
    S.put("AyShaftHead", shaft_head, 0, 0, 9.)
    S.put("AyLanding", landing, 0, -W.SIDES_OF[12], 4.5)
    S.put("AyRubble7", lambda: W.rubble(1.4, 12, 7), -1.8, 1.4), S.put("AyClusterB", lambda: W.cluster(2, 1.2), 2.4, 1.6), S.light((2.4, 1.6, .9), watts=120, why="crystal grown at the shaft's foot")
    S.light((0, 0, 15.), (.80, .92, 1.), 1500, 18, "the day in the shaft", True, .72, id="shaft-day"), S.light((0, 0, 3.), (.8, .9, 1.), 110, 9, "the day thrown back by white stone")
    S.put("AyLeaf", W.leaf, 0, -W.SIDES_OF[12]-.25, 4.52)
    AX = (6., 1.5-W.SIDES_OF[12], 0.)
    h.room(0, 3, 5, 5, high=9., name="court")
    h.room(-2, 3, 2, 5, name="west gallery").room(5, 3, 2, 5, name="east gallery")
    h.hall(2, 8, 1, 1).room(1, 9, 3, 3, name="workroom")
    h.stair(7, 5, "w", -1.5).room(8, 4, 3, 3, -1.5, 6., name="tomb")
    h.open((2, 2), (2, 3), "wide"), h.open((2, 7), (2, 8), "door"), h.open((2, 8), (2, 9), "door"), h.open((6, 5), (7, 5), "door")
    for j in range(3, 8):
        h.open((0, j), (-1, j), "wide"), h.open((4, j), (5, j), "wide")
    h.set(2, 5, ceil="open", slab="drain")
    for i, j in ((1, 4), (3, 4), (1, 6), (3, 6)):
        h.set(i, j, ceil="coffer")
    h.wall((2, 1), "s", None)
    for j in range(3, 8):
        h.wall((-2, j), "w", "arch"), h.wall((6, j), "e", "arch") if j != 5 else None
    h.wall((1, 10), "w", "niche"), h.wall((3, 10), "e", "niche"), h.wall((2, 11), "n", "arch"), h.wall((9, 6), "n", "niche"), h.wall((10, 5), "e", "arch"), h.wall((0, 7), "n", "broken"), h.wall((4, 3), "s", "plain")
    for c, s in (((2, 1), "e"), ((-2, 3), "s"), ((-2, 7), "n"), ((6, 3), "s"), ((6, 7), "n"), ((1, 11), "n"), ((3, 11), "n"), ((3, 9), "s"), ((8, 6), "n"), ((10, 4), "s"), ((0, 3), "s"), ((4, 7), "n")):
        h.lamp(c, s)
    h.finish()
    h.add(S, AX)
    h.doors.append(dict(slot="ayleid/sculptor/in", base="AyLeaf", at=[6, 1.5-2*W.SIDES_OF[12]-.25, 4.5], turn=0., to="outside", says="up the shaft"))
    h.light((6, 15, 11.4), (.80, .92, 1.), 7000, 16, "day that falls down the shaft", True, .55, id="day")
    h.light((6, 15, 3.2), (.80, .90, 1.), 600, 12, "the day thrown up by the wet floor")
    for j in range(3, 8):                                     # the rows of the dead, faces to the court
        for x, t in ((-5.1, -math.pi/2), (17.1, math.pi/2)):
            if (j, x > 0) == (5, True):
                continue
            h.thing(f"stand-{j}{'e' if x > 0 else 'w'}", "AyPlinthRods", lambda: W.plinth(rods=True), x, 3*j, 0, t, role="dressing", size=(.96, .96, 2.2), why="one of the lord's slaves stands here on silver rods: the game's skeleton is posed on it", tried="no held stand has rods")
    for i, j in ((0, 4), (4, 4), (0, 6), (4, 6)):
        h.thing(f"court-{i}{j}", "AyPlinthLow", lambda: W.plinth(1.1, .5, True, "script"), 3*i+(.55 if i == 0 else -.55), 3*j, 0, -math.pi/2 if i == 0 else math.pi/2, role="dressing", size=(1.26, 1.26, 1.8), why="the finest of them, with swords in their hands", tried="no held stand has rods")
    h.put("AyColumnHall0", lambda: W.column(9., .36), 3.9, 21.2, 0), h.put("AyColumnStub", lambda: W.column(9., .36, 2.2, 5), 8.1, 21.2, 0)
    h.put("AyRubble8", lambda: W.rubble(1.5, 12, 8), 1.2, 21.0, 0), h.put("AyRodsDown", rods_down, 9.4, 11.4, 0)
    h.thing("bench", "AyTable26", lambda: W.table(2.6, 1., .9), 6, 32.2, 0, 0, top=(2.4, .85, .9), size=(2.6, 1., .9), why="the workbench: the Sculptor's Knife lies on it", tried="held work tables are Saxhleel timber")
    h.goods("bench", ["Skyrim.esm:05ACE3", "Journey to Baan Malur.esp:04EF1F", "Skyrim.esm:063B45", "Skyrim.esm:034CDD"], "silver, his chisel, a garnet eye and bone meal", "tools", "some")
    for i, (x, t) in enumerate(((2.35, 0), (9.65, 0))):
        h.thing(f"press-{i}", "AyCabinet", W.cabinet, x, 34.42, 0, math.pi, role="store", top=(1.5, .4, .62), size=(1.8, .55, 2.1), why="silver rods by length, chisels, garnets for eyes", tried="held shelves are timber")
        h.goods(f"press-{i}", [["Skyrim.esm:05ACE3", "Skyrim.esm:063B45", "Journey to Baan Malur.esp:04EF1F"], ["Skyrim.esm:034CDD", "Skyrim.esm:03ADA4", "ArgonianLakeHouse.esl:00000B"]][i], "rods, garnets and a chisel" if i == 0 else "ground bone, a great bone not yet used, a beaker", "tools", "some")
    h.held("bed-0", "sleeping pallet", "bed", {"against": "w", "in": "zone:workroom", "along": .2}, "a relic-hunter sleeps in the lord's workroom", user="a relic-hunter", owner="the relic-hunters")
    h.held("bed-1", "sleeping pallet", "bed", {"against": "e", "in": "zone:workroom", "along": .8}, "and another, as far from the bones as he can get", user="a relic-hunter", owner="the relic-hunters")
    h.goods({"against": "s", "in": "zone:workroom", "along": .1}, ["Skyrim.esm:01D4EC", "Skyrim.esm:0319E3", "Skyrim.esm:00000A"], "torches, a cup and lockpicks: what they came with", "stores", "some", "the relic-hunters", wide=1.2)
    h.thing("tomb", "AyTombOpen", lambda: W.tomb(True, 1), 28.2, 15, -1.5, math.pi/2, role="container", size=(3.1, 1.75, 1.0), why="the lord, buried among his sculptures; the hunters have had the lid off", tried="the game's stone coffins are Nordic")
    h.thing("lords-chest", "AyCoffer", W.coffer, 30.5, 18.6, -1.5, math.pi/2, role="container", size=(1.2, .7, .75), why="elven arms and a silver circlet", tried="held ayleid reliquary: a record only")
    for i, (x, y, t) in enumerate(((-2.0, 7.75, 0), (12.4, 25.0-1.9, 0), (24.6, 10.9, 0))):
        h.thing(f"seat-{i}", "AyBench", W.bench, x, y if i != 1 else 7.9, 0 if i < 2 else -1.5, t, role="seat", size=(1.6, .46, .44), why="where the lord's guests sat to look", tried="held benches are timber")
    h.goods({"against": "s", "in": "zone:tomb", "along": .75}, ["Skyrim.esm:034CD6", "Skyrim.esm:05ACE3"], "rods they have pulled up, rolled in linen", "stores", "some", "the relic-hunters", wide=1.4)
    sets.dress(h, "court", "shrine", .8), sets.dress(h, "workroom", "work", .9), sets.dress(h, "tomb", "tomb", .85), sets.dress(h, "east gallery", "camp", .9, most=2), sets.dress(h, "west gallery", "tomb", .9, most=1)
    h.free += [dict(id="court-floor", at="zone:court", why="the floor under the light is empty so that each of them is seen")]
    return h


def shaft_head():
    """The top of a shaft inside: a white kerb, and the sky's light over it."""
    from lite.mesh import Mesh
    from stock import TRIM, WHITE
    m, r = Mesh(), W.SIDES_OF[12]/math.cos(math.pi/12)
    W.ringband(m, WHITE, r, 0, r, 1.6, 0, math.tau, 12, None, .9)
    W.ringband(m, TRIM, r-.12, 1.35, r-.12, 1.6, 0, math.tau, 12, bays.band("mould"), 1.)
    n = 12
    P = [(r*1.02*math.cos(-i*math.tau/n), r*1.02*math.sin(-i*math.tau/n), 1.6) for i in range(n)]
    m.poly("AyWelk", P, None, 1.)
    return m


def landing():
    """The step before the upper door of a shaft: one bay of the stair laid level."""
    from lite.mesh import Mesh
    from stock import TRIM, slab
    m = Mesh()
    slab(m, TRIM, -1.5, 0, 1.5, 1.45, -.34, 0., .02, row=bays.band("mould"), under=True)
    m.solid((0, .72, -.17), (3., 1.45, .34))
    return m


def rods_down():
    """Two silver rods pulled up and thrown on the floor, bent."""
    from lite import craft
    from lite.mesh import Mesh
    from stock import SILVER
    m = Mesh()
    craft.bent(m, [(-.7, 0, .02), (0, .08, .02), (.6, .02, .02)], .026, .026, SILVER, "bar", arris=0.)
    craft.bent(m, [(-.5, .3, .02), (.1, .22, .05), (.6, .4, .02)], .026, .026, SILVER, "bar", arris=0.)
    return m


VIEWS = dict(outside={"over the stakes": ((19, -6, 5.9), (0, 3, 6.0), 22), "the pillar heads": ((33, -26, 3.4), (20, -10, 3.2), 24), "into the well": ((-5.4, 6.6, 6.5), (1.6, -3.4, 1.2), 18), "at the foot": ((.6, 4.2, DEEP+1.65), (0, -5.4, DEEP+2.0), 16), "from the marsh": ((-32, 24, 3.6), (4, 0, 6.6), 28)},
             inside={"down the shaft": ((4.6, -8.6, 7.4), (6, 0.5, 1.2), 14), "into the court": ((6, 6.2, 1.65), (5.6, 16, 2.2), 15), "along the gallery": ((-2.6, 8.0, 1.65), (-4.6, 22, 1.3), 17), "the workroom": ((8.6, 27., 1.7), (4, 34, 1.1), 15), "the tomb": ((23.2, 13.4, .3), (30, 16.6, -.8), 15)})
HOUR = "day"
EXPOSURE = dict(outside=.1, inside=1.7)
