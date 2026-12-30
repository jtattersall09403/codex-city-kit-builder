"""The singers' theatre: half circles of white seats cut into a hilltop, a stage wall of ten bones, and the stair behind it that goes down to the hall of keystones."""
import math

import ground
import bays
import sets
import works_ay as W
from halls import Halls, Place

Z = 4.6                                                     # the stage lies this high; the hilltop is 4.5 m over it
WAY = 7.5                                                   # the bay whose bronze door lies broken


def outside():
    P = Place("Theatre")
    for i in range(12):
        a = math.pi/24+i*math.pi/12
        s = ("whole", "worn", "worn", "broken", "whole", "worn", "whole", "worn", "broken", "worn", "whole", "broken")[i]
        P.put(f"AySeats{s.title()}{i % 3}{'Aisle' if i in (2, 9) else ''}", lambda s=s, i=i: W.seats(state=s, seed=i % 3, aisle=i in (2, 9)), 0, 0, Z, a)
        P.put("AyWalk", W.walk, 0, 0, Z+4.2, a)
        h = (0, 0, 2.6, 0, 0, 0, 0, 1.7, 0, 0, 3.4, 0)[i]
        P.put(f"AyColumn{h or 'Ring'}", lambda h=h: W.column(4.5, .30, h, 1), 17.4*math.cos(a), 17.4*math.sin(a), Z+4.34, a)
        if i in (0, 3, 4, 5, 8):
            P.put("AyLintel", W.lintel, 0, 0, Z+8.84, a+math.pi/24)
    P.put("AyStage", W.disc, 0, 0, Z+.015)
    for i in range(10):                                      # the floor between stage and wall, and the wall
        x = -13.5+3*i
        k = "way" if abs(x-WAY) < .1 else "grate"
        vine = (3, 2, 0, 1, 0, 2, 4, 1, 0, 3)[i]
        P.put(f"AyStageBay{k.title()}{vine}", lambda: W.stage_bay(k, vine), x, -8.4, Z)
        P.put("AyWingFoot", lambda: W.coping(rise=.25), x, -8.55, Z-.25)
        for j in range(3):
            y = -6.9+3*j
            if math.hypot(x, y) > 5.0 and y < 1:
                P.put(f"AyFloor{'Crack' if (i*7+j*3) % 5 == 0 else 'Slab'}{(i+j) % 3}", lambda i=i, j=j: bays.floor("crack" if (i*7+j*3) % 5 == 0 else "slab", (i+j) % 3), x, y, Z-.03, math.pi/2*((i+j) % 4))
        if k == "way":
            P.put("AyPassageCrown", lambda: W.coping(3., 3.1, .22), x, -10.45, Z+4.30)
        else:
            P.put("AyRetaining", W.backfill, x, -10.4, Z+4.52)
        if abs(x-WAY) < 3.5:
            P.put("AyRetaining", W.backfill, x, -13.4, Z+4.52)
        if i < 9:
            P.put("AyPierHalf", bays.pier, x+1.5, -8.4, Z), P.put("AyPierUpHalf", bays.pier_up, x+1.5, -8.4, Z+4.5)
    for q in (-1, 1):                                        # the wings that hold the hill back
        P.put("AySeatEnd", W.seat_end, q*7.5, 0, Z, 0 if q > 0 else math.pi)
        for j in range(3):
            k = ("arch", "broken", "plain")[(j+(q > 0)) % 3]
            P.put(f"AyWall{k.title()}0", lambda k=k: bays.wall(k, 0), q*15.3, -6.9+3*j, Z, q*math.pi/2)
            P.put("AyWingFoot", lambda: W.coping(rise=.25), q*15.37, -6.9+3*j, Z-.25, q*math.pi/2)
            P.put("AyWingCoping", W.coping, q*15.37, -6.9+3*j, Z+4.5, q*math.pi/2)
            P.put("AyRetaining", W.backfill, q*17., -6.9+3*j, Z+4.45, 0.)
        for j in range(2):
            P.put("AyPierHalf", bays.pier, q*15.3, -5.4+3*j, Z, q*math.pi/2)
        P.put("AyPierIn", lambda: bays.pier("in"), q*15.0, -8.4, Z, 0 if q < 0 else math.pi/2)
    floor = Z+.015
    P.zones.append(dict(zone="stage", lo=[-5., -5., floor], hi=[5., 5., floor+6.]))
    P.thing("upright", "AyKeystoneDead", lambda: W.keystone(False), 0, .4, floor,
            role="dressing", size=(1.24, 1.24, 2.5), why="The singers faced this cracked stone.",
            tried="The held altar has no upright or split for a keystone.")
    for q in (-1, 1):
        name = "singers" if q < 0 else "players"
        P.thing(name, "AyBench", W.bench, 4.35*q, -2.7, floor, q*math.pi/2,
                role="seat", size=(1.6, .46, .44), top=(1.4, .4, .44),
                why="A stone rest beside the dancing floor.", tried="Timber seating would rot here.")
        P.thing(name+"-oil", "AyUrn", sets.urn, 4.35*q, -4.1, floor, role="store",
                size=(.7,.7,1.), why="The performers washed their hands in oil before the dance.",
                tried="A timber barrel would not match the carved oil vessels in the vault.")
    P.goods("singers", [sets.GARNET, sets.AMETHYST], "Two stones from a singer’s circlet.", "offerings", "few")
    P.goods("players", ["Skyrim.esm:105177", "Skyrim.esm:0319E3"], "A flute and cup on the other bench.", "household", "few")
    P.put("AyLeafBent", lambda: W.leaf(bent=True), WAY-1.5, -6.4, Z+.10, .5)      # lies thrown down before its way
    P.refs[-1] = ("AyLeafDown", WAY-2.1, -5.4, Z+.05, .5)
    Place.PIECES["AyLeafDown"] = laid(W.leaf(bent=True))
    # The load door ends the passage. The hill resumes behind its threshold.
    P.put("AyFloorSlab0", lambda: bays.floor("slab", 0), WAY, -10.4, Z-.02)
    for q in (-1, 1):
        P.put("AyWallPlain1", lambda: bays.wall("plain", 1), WAY+q*1.5, -10.4, Z, q*math.pi/2)
    P.put("AyCeilPlain0", lambda: bays.ceiling("plain"), WAY, -10.4, Z+4.5)
    P.put("AyWallDoor", lambda: bays.wall("door"), WAY, -11.4, Z, 0)
    P.put("AyLeaf", W.leaf, WAY, -11.65, Z+.02, 0)
    P.light((WAY-1.08, -10., Z+2.7), watts=50, why="a crystal in the way")
    P.put("AyWelkWall", W.lamp_wall, WAY-1.5, -10.0, Z+2.3, -math.pi/2)
    for x, y, h, t in ((-10.5, -3.6, 3.1, .3), (11.2, -3.8, 1.5, 2.)):
        P.put(f"AyColumn{h}", lambda h=h: W.column(4.5, .32, h), x, y, Z, t)
    P.put("AyDrums3", lambda: W.drums(3, .33), -9.6, -5.2, Z, .3)
    for x, y, s in ((13.2, -1.6, 1), (-13.4, -6.8, 2), (3.2, -7.2, 3)):
        P.put(f"AyRubble{s}", lambda s=s: W.rubble(seed=s), x, y, Z)
    for a, k in ((.18, 0), (math.pi-.16, 1)):                # two tall arches on the hill's shoulders, one fallen: the sign from the fens
        P.put(f"AyTusk{k}", lambda k=k: W.tusk_arch(3.4, 7.4, .8, .9, (1., 1.) if k == 0 else (1., .45)), 20.5*math.cos(a), 20.5*math.sin(a), 9.0, a+math.pi/2)
    for x, y in ((4.4, 1.6), (-4.3, 2.2)):
        P.put("AyClusterA", lambda: W.cluster(1), x, y, Z), P.light((x, y, Z+.8), watts=40, radius=5, why="welkynd grown through the stage")
    g = bays.rng("theatre plants")
    for i in range(26):
        a, r = g.uniform(0, math.tau), g.uniform(19, 44)
        x, y = r*math.cos(a), r*math.sin(a)
        P.plants.append(dict(id=f"hill-{i}", kind=("fern", "leafy", "shrub", "tree")[i % 4], at=[round(x, 2), round(y, 2), round(float(ground.ground(x, y)), 2)], tall=[.8, 1., 1.5, 8.][i % 4], wide=[1.1, 1.1, 1.6, 6.][i % 4]))
    P.doors.append(dict(slot="ayleid/theatre", base="AyLeaf", at=[WAY, -11.65, Z], turn=0., to="KeystoneHall", says="down to the hall of keystones"))
    return P


def laid(m):
    """A thing thrown on its back."""
    from lite.mesh import Mesh
    out = Mesh()
    for k, rows in m.parts.items():
        for p, u, c, n in rows:
            s = lambda v: v[..., [0, 2, 1]]*(1, -1, 1)
            out._put(k, s(p), u, c, s(n))
    out.solid((0, -1.4, .0), (1.4, 2.8, .16))
    return out


def inside():
    h = Halls("KeystoneHall", mix=dict(plain=4, arch=5, niche=1.2, broken=.8), seed=4)
    h.room(0, 0, 1, 1, name="head").stair(0, 1, "s", -1.5)
    h.room(0, 2, 1, 1, -1.5).stair(0, 3, "s", -3.)
    h.room(0, 4, 1, 1, -3., name="turn").stair(1, 4, "w", -4.5), h.stair(2, 4, "w", -6.)
    h.room(3, 4, 1, 1, -6., name="landing").hall(4, 4, 1, 1, -6.)
    h.hall(3, 5, 1, 1, -6.)
    h.room(1, 6, 5, 4, -6., 7.5, name="guard")
    h.hall(3, 10, 1, 1, -6.).stair(3, 11, "s", -7.5)
    h.room(2, 12, 3, 7, -7.5, 9., name="keystones")
    h.stair(3, 19, "n", -7.5, 7.5)
    h.room(2, 20, 3, 2, -6., 7.5, name="tomb")
    h.open((3, 5), (3, 6), "door"), h.open((3, 10), (3, 9), "door"), h.open((3, 11), (3, 12), "wide")
    h.wall((4, 4), "e", ("AyCaveMouth", cave_mouth))
    h.wall((0, 0), "s", "door")
    for i in (2, 4):
        h.wall((i, 21), "n", "niche"), h.wall((i, 18), "n", "arch")
    h.wall((3, 21), "n", "arch")
    for j in (13, 15, 17):
        h.wall((2, j), "w", "grate"), h.wall((4, j), "e", "grate")
    h.wall((1, 7), "w", "niche"), h.wall((5, 8), "e", "niche"), h.wall((1, 9), "n", "broken")
    h.set(3, 15, slab="glow"), h.set(3, 13, slab="glow"), h.set(3, 17, slab="glow"), h.set(3, 7, ceil="broken"), h.set(4, 8, slab="drain")
    for c, s, *a in (((0, 0), "e"), ((0, 2), "w"), ((0, 4), "w"), ((3, 4), "s"), ((1, 6), "s"), ((5, 6), "s"), ((1, 9), "w"), ((5, 9), "n"), ((2, 12), "s"), ((4, 12), "s"), ((2, 18), "w"), ((4, 18), "e"), ((2, 20), "w"), ((4, 20), "e")):
        h.lamp(c, s, z=2.3)
    for cell in [(1, 6), (5, 9), (2, 17), (4, 17), (2, 21)]:
        h.set(*cell, slab="slab")
    h.finish()
    # Keep sound stones beneath fittings without changing the lottery in other bays.
    h.bearing((1,9), (4,20), (4,21), (2,20), (4,6), (5,6), (1,7))
    for j in (13, 15, 17):
        h.light((9, 3*j, -7.0), watts=55, radius=6, why="the ring of crystal in the floor")
    for i in (6, 9, 12):                                      # guard hall: four columns, one down
        for j in (20.0, 25.0):
            if i != 9:
                n = 3.4 if (i, j) == (12, 25.) else 0
                h.put(f"AyColumnHall{n}", lambda n=n: W.column(7.5, .34, n, 3), i, j, -6.)
    h.put("AyDrums4", lambda: W.drums(4, .34, 2), 12.7, 24.4, -6., .5)
    for j in range(6):
        for q in (-1, 1):
            if (j, q) != (4, 1):
                h.put("AyColumnTall", lambda: W.column(9., .36), 9+q*2.55, 37.5+3*j, -7.5)
    for j in range(3):                                       # the keystones: all cracked but the last
        for q in (-1, 1):
            live = (j, q) == (2, -1)
            k = "Live" if live else "Dead"
            h.thing(f"keystone-{j}{'e' if q > 0 else 'w'}", f"AyKeystone{k}", lambda live=live: W.keystone(live), 9+q*3.55, 39+6*j, -7.5, q*math.pi/2, role="dressing", size=(1.24, 1.24, 2.5), why="the last keystone that still has its power: it teaches it once" if live else "cracked: what a mage drew from it is gone", tried="no held piece is a keystone; the game's Ayleid pieces have none")
    h.light((5.45, 51, -5.6), (.55, .9, 1.), 150, 7, "the last keystone")
    h.thing("lord", "AyTomb", W.tomb, 9, 63.2, -6., math.pi, role="container", size=(3.1, 1.75, 1.35), why="the lord lies at the head of what he took", tried="the game's stone coffins are Nordic")
    h.thing("lords-chest", "AyCoffer", W.coffer, 6.05, 63.5, -6., math.pi-.0, role="container", size=(1.2, .7, .75), lock=5, why="glass arms and gold; its lock is a master's", tried="held ayleid reliquary: a record only, and grey")
    h.thing("enchanter", "AyTable2", W.table, 12.6, 61.8, -6., math.pi/2, top=(1.9, .8, .86), size=(2., .9, .86), why="the Enchanter's own table: silver and ground bone remain on it", tried="stone tables of the game are Nordic")
    h.goods("enchanter", ["Skyrim.esm:063B45", "Skyrim.esm:063B46", "Skyrim.esm:034CDD", "Skyrim.esm:05ACE3"], "a garnet, an amethyst, bone meal and a bar of silver: what he bound the knights with", "tools", "some")
    for i, (x, y, t) in enumerate(((3.6, 17.65, 0), (14.4, 21., math.pi/2), (4.9, 27.55, math.pi), (3.6, 22.2, -math.pi/2))):
        h.thing(f"bench-{i}", "AyBench", W.bench, x, y, -6., t, role="seat", size=(1.6, .46, .44), why="where the knights waited for an order that did not come", tried="held benches are timber", top=(1.4, .4, .44) if i == 1 else None)
    h.goods("bench-1", ["Skyrim.esm:0319E3", "Skyrim.esm:01397E"], "a cup and a looter's iron dagger", "household", "few")
    for i, (x, y, t) in enumerate(((7.0, 27.92, math.pi), (16.4, 27.0, math.pi/2))):
        h.thing(f"arms-{i}", "AyCabinet", W.cabinet, x if i == 0 else 16.42, y if i == 0 else 24., -6., t, role="store", top=(1.5, .4, .62), size=(1.8, .55, 2.1), why="the knights' arms, on the shelves they were laid on", tried="held weapon racks are timber")
        h.goods(f"arms-{i}", (["Skyrim.esm:05AD9F", "Skyrim.esm:01397E", "Skyrim.esm:0800E4"], ["Skyrim.esm:05AD9F", "Skyrim.esm:05ACE3", "Skyrim.esm:0319E3"])[i], "moonstone bars and what is left of the straps", "tools", "some")
    h.goods({"against": "w", "in": "zone:guard", "along": .36}, ["Skyrim.esm:034CD6", "Skyrim.esm:034CDD", "Skyrim.esm:03ADA4"], "a nest of rags and bones: the lamias sleep here", "stores", "some", wide=1.2)
    for x, y, s in ((4., 26.4, 4), (10.9, 25.7, 5), (11.9, 46.3, 6)):
        h.put(f"AyRubble{s}", lambda s=s: W.rubble(1.3, 11, s), x, y, -6. if y < 32 else -7.5)
    h.doors.append(dict(slot="ayleid/theatre/in", base="AyLeaf", at=[0, -1.75, 0.], turn=0., to="outside", says="up to the stage"))
    h.put("AyLeaf", W.leaf, 0, -1.75, .02, 0.)
    for i,(x,y,z,t) in enumerate([(5.23,61.3,-6.,-math.pi/2), (14.8,17.4,-6.,0.)]):
        h.thing(f"watch-{i}", "AyBearer", sets.bearer, x,y,z,t, role="dressing",
                size=(1.04,.95,2.54), why="Veiled figures watch the way into the guardroom and the tomb.",
                tried="The held standing figures lack the crystal in cupped hands.")
        h.light((x-.4*math.sin(t),y+.4*math.cos(t),z+1.4), watts=24, radius=2.5, why="stone in the bearer's hands")
    for i,(x,y) in enumerate([(14.9,19.), (13.6,17.6)]):
        h.thing(f"guard-pot-{i}", "AyUrn" if i else "AyUrnBroken", sets.urn if i else lambda: sets.urn(1,True),
                x,y,-6., role="store", size=(.7,.7,1.), why="Oil pots gathered by the entrance, one split open.",
                tried="The held jar has no paired broken state.")
    sets.dress(h, "guard", "arms", .75), sets.dress(h, "keystones", "shrine", .9), sets.dress(h, "tomb", "tomb", .8), sets.dress(h, "landing", "camp", .9, most=1)
    for zone, wall, reason in [
        ("turn","w","The crystal bracket lights the inside of the turn above the descending tread."),
        ("landing","s","The lamp over the fallen press marks the fork for the singers."),
        ("tomb","e","The Enchanter needs clear reach above the work surface under the crystal bracket.")]:
        h.free.append(dict(id=zone+"-lamp", at="zone:"+zone, wall=wall, why=reason))
    h.free += [dict(id="nave", at="zone:keystones", why="the way between the keystones is left as they left it"), dict(id="muster", at="zone:guard", why="the knights stood here in ranks")]
    return h


def cave_mouth():
    """Where the white hall ends and the lamias' caverns begin: a wide bone broken through to green rock, shut by its own fall. The cavern is another kit's."""
    m = bays.wall("wide")
    m.add(W.rubble(1.5, 18, 9, big=.8), (0, -1.0, 0))
    m.poly("AyDark", [(1.5, -2.2, 0), (-1.5, -2.2, 0), (-1.5, -2.2, 4.2), (1.5, -2.2, 4.2)], None, .35)
    for q in (-1, 1):
        P = [(q*1.5, -2.2, 0), (q*1.5, -.5, 0), (q*1.5, -.5, 4.2), (q*1.5, -2.2, 4.2)]
        m.poly("AyDark", P if q > 0 else P[::-1], None, .4)
    return m


VIEWS = dict(outside={"from the fens": ((-18, -14, 10.75), (11, 3, 9.6), 22), "from the top row": ((-12.5, 9.5, 10.4), (4, -6, 5.5), 20), "from the stage": ((-2.5, -5.2, Z+1.65), (3, 9, Z+2.6), 18), "at the broken door": ((3.4, -1.6, Z+1.7), (7.8, -9.4, Z+1.7), 24), "from behind": ((18, 14, 10.7), (-4, 0, 8.5), 22)},
             inside={"down the stair": ((0, .6, 1.65), (0, 9, -1.6), 16), "in the guard hall": ((9., 18.2, -4.35), (13.8, 26.1, -4.3), 19), "among the keystones": ((10.4, 49.7, -5.85), (5.45, 51.1, -6.0), 20), "at the tomb": ((9., 59.5, -4.35), (8., 63.1, -4.9), 15)})
HOUR = "dusk"
EXPOSURE = dict(outside=.4, inside=.18)
