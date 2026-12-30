"""The drowned bath-house: a brim-full white basin with its columns leaning in it, three arches of a causeway that a wood has walked out along, and flooded halls below with a dry ledge in each."""
import math

import ground
import bays
import sets
import works_ay as W
from halls import Halls, Place

Y0 = .5


def porch(P, x, y, z, turn, key="AyLeaf"):
    """A stone hood over a stair: one bay square, finished on all sides. Its door looks along +y before it is turned."""
    Q = Place("porch")
    s = bays.B/2+.5
    Q.put("AyWallDoor", lambda: bays.wall("door"), 0, s, 0, 0)
    for t, a, b in ((math.pi/2, -s, 0), (-math.pi/2, s, 0), (math.pi, 0, -s)):
        Q.put("AyWallArch0", lambda: bays.wall("arch"), a, b, 0, t)
    for a, b, t in ((s-.25, s-.25, -math.pi/2+math.pi/2), (-s+.25, s-.25, math.pi/2), (-s+.25, -s+.25, math.pi), (s-.25, -s+.25, -math.pi/2)):
        Q.put("AyPierOut", lambda: bays.pier("out"), a, b, 0, t)
    Q.put("AyPorchRoof", porch_roof, 0, 0, 4.5)
    Q.put("AyLeaf", W.leaf, 0, s-.3, .02)
    P.add(Q, (x, y, z), turn)


def porch_roof():
    from lite.mesh import Mesh
    from stock import TRIM, WHITE, slab
    m = Mesh()
    slab(m, TRIM, -2.3, -2.3, 2.3, 2.3, 0, .30, .05, row=bays.band("wells"), under=True)
    slab(m, WHITE, -1.7, -1.7, 1.7, 1.7, .28, .62, .12)
    slab(m, TRIM, -1.0, -1.0, 1.0, 1.0, .60, .95, .08, row=bays.band("script"))
    m.solid((0, 0, .3), (4.6, 4.6, .6))
    return m


def outside():
    P = Place("Bath")
    for i in range(24):
        k = "broken" if i in (3, 4, 15) else "whole"
        P.put(f"AyRim{k.title()}{i % 2 if k == 'broken' else ''}", lambda k=k, i=i: W.rim(state=k, seed=i % 2), 0, 0, Y0, i*math.pi/12)
    n = 48
    P.water.append(dict(outline=[(12.3*math.cos(a), 12.3*math.sin(a)) for a in [i*math.tau/n for i in range(n)]], at=[0, 0, Y0+.80], what="the basin, brim-full"))
    P.put("AySteps1", lambda: W.steps(3., 1.), 0, -13.62, Y0), P.put("AySteps1", lambda: W.steps(3., 1.), 9.63, 9.63, Y0, math.pi*.75)
    P.put("AyAltarHeap", altar_stand, -14.6, 0, Y0, math.pi/2), P.put("AyAltar", W.altar, -14.9, 0, Y0+1.02, math.pi/2)
    P.put("AyGreatStone", lambda: W.cluster(4, 1.5), -14.9, 0, Y0+2.0), P.light((-14.4, 0, Y0+2.9), (.7, .9, 1.), 260, 9, "the great welkynd stone")
    g = bays.rng("bath")
    for i, (x, y, h, lean) in enumerate(((-7, 5, 0, 1.6), (-3.4, 8.2, 3.2, .4), (1.8, 8.6, 0, .5), (6.4, 5.4, 0, -2.0), (8.4, -1.6, 2.2, .2), (5.0, -7, 0, 1.3), (-2.6, -8.4, 3.8, .9), (-8.2, -3.4, 0, -.6), (0, 1.2, 1.9, .9))):
        P.put(f"AyBathColumn{i}", lambda h=h, i=i, lean=lean: W.column(6.6, .42, h and h+1.6, i, lean), x, y, -1.7, i*.9)
    P.put("AyDrums3b", lambda: W.drums(3, .42, 6), 14.4, 6.6, .5, 1.1), P.put("AyDrums2", lambda: W.drums(2, .42, 8), -9.4, -15.2, .5, .4)
    P.put("AySluice", W.sluice, 0, 15.2, Y0-.4, math.pi), P.put("AySiltGate", lambda: W.silt(-4, 0, 4, 6, lambda x, y: 1.4*math.exp(-((x/2.4)**2+((y-.6)/2.2)**2)), 4), 0, 15.3, Y0-.10)
    porch(P, 11.4, -12.6, Y0-.02, -math.pi/2-.4)
    for i in range(12):                                      # the ward-stakes in the sedge
        a = i*math.tau/12+.25
        r = 19+g.uniform(-1.2, 1.2)
        x, y = r*math.cos(a), r*math.sin(a)
        if y > -8 or x < 4:
            P.put(f"AyStake{i % 4}", lambda i=i: W.stake(2.2+.25*(i % 4), i % 4, i % 4 != 3), x, y, float(ground.ground(440+x, y)), a+math.pi/2)
    for i in range(3):                                       # the causeway that lost its hall
        P.put(f"AyCauseway{i}", lambda i=i: W.causeway(seed=i), 30+6.3*i, 6., .35)
        for s in (-1, 1):
            P.put(f"AyDrape{(i+(s > 0)) % 3+3}", lambda i=i, s=s: W.drape(8, (i+(s > 0)) % 3+3, (1., 3.6), 2.8), 30+6.3*i, 6+s*2.36, 5.95, 0 if s < 0 else math.pi)
        for j in range(3):
            x, y = 28+6.3*i+2.1*j, 6+g.uniform(-1., 1.)
            P.plants.append(dict(id=f"wood-{i}{j}", kind="tree", at=[round(x, 2), round(y, 2), 6.1], tall=round(g.uniform(7, 10), 1), wide=5.))
        P.plants.append(dict(id=f"wood-fern-{i}", kind="fern", at=[29.2+6.3*i, 5., 6.1], tall=.8, wide=1.))
    P.put("AyRubble10", lambda: W.rubble(2.6, 18, 10, big=.8), 50.4, 6, -1.2)
    P.doors.append(dict(slot="ayleid/bath", base="AyLeaf", at=[11.4, -12.6, Y0], turn=-math.pi/2-.4, to="BathHalls", says="down to the bath halls"))
    return P


def altar_stand():
    from lite.mesh import Mesh
    from stock import TRIM, slab
    m = Mesh()
    slab(m, TRIM, -2.4, -1.5, 2.4, 1.6, -.6, 1.02, .04, row=bays.band("wells"))
    m.solid((0, .05, .2), (4.8, 3.1, 1.64))
    return m


LEVEL = -3.35


def inside():
    h = Halls("BathHalls", mix=dict(plain=4, arch=4, niche=.8, broken=.5), seed=11, ceilings=dict(coffer=10, broken=.8))
    h.room(0, 0, 1, 1, name="stair head").stair(0, 1, "s", -1.5), h.stair(0, 2, "s", -3.)
    h.room(-2, 3, 5, 1, -3., 6., name="robing gallery").room(-2, 4, 5, 3, -7.5, 10.5)
    h.hall(0, 7, 1, 2, -9.)
    h.room(-2, 9, 5, 3, -7.5, 10.5).room(-2, 12, 5, 1, -3., 6., name="warm hall ledge")
    h.hall(3, 10, 1, 1, -9.), h.hall(4, 10, 1, 1, -9.)
    h.room(5, 9, 3, 3, -7.5, 10.5).room(5, 12, 3, 1, -3., 6., name="sluice ledge")
    h.open((0, 2), (0, 3), "door"), h.open((0, 6), (0, 7), "wide"), h.open((0, 8), (0, 9), "wide"), h.open((2, 10), (3, 10), "wide"), h.open((4, 10), (5, 10), "wide")
    h.wall((0, 0), "s", "door")
    for i in range(-2, 3):
        h.wall((i, 12), "n", ("niche", "arch", "niche", "arch", "niche")[i+2])
    h.wall((-2, 3), "w", "niche"), h.wall((2, 3), "e", "arch"), h.wall((-1, 3), "s", "arch"), h.wall((1, 3), "s", "niche"), h.wall((2, 3), "s", "arch"), h.wall((-2, 3), "s", "plain")
    h.wall((7, 10), "e", ("AySluiceBay", sluice_bay))
    h.set(0, 5, ceil="broken"), h.set(0, 10, ceil="open"), h.set(6, 10, ceil="broken")
    for c, s, *a in (((0, 0), "e"), ((-2, 3), "w"), ((2, 3), "e"), ((-2, 12), "w"), ((2, 12), "e"), ((5, 12), "w"), ((7, 12), "e")):
        h.lamp(c, s, along=.75)
    h.finish()
    h.put("AyLeaf", W.leaf, 0, -1.75, .02)
    h.doors.append(dict(slot="ayleid/bath/in", base="AyLeaf", at=[0, -1.75, 0.], turn=0., to="outside", says="up to the basin"))
    box = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    for o, w in ((box(-7.5, 10.5, 7.5, 19.5), "robing hall"), (box(-7.5, 25.5, 7.5, 34.5), "warm hall"), (box(13.5, 25.5, 22.5, 34.5), "sluice chamber")):
        h.water.append(dict(outline=o, at=[0, 0, LEVEL], what=w))
    for x, y in ((-4, 13.), (4, 17.), (0, 21.6), (-4.4, 28), (4, 31), (0, 25.6), (10.5, 30), (16, 28), (20, 32)):
        h.put(f"AyCluster{(int(x)+9) % 3}", lambda x=x: W.cluster((int(x)+9) % 3, 1.3), x, y, -7.5 if not (abs(x) < 2 and 19 < y < 25 or 8 < x < 13) else -9.)
        h.light((x, y, -6.2), (.45, .95, .85), 120, 7, "crystal under the water")
    h.light((0, 30, 4.9), (.80, .95, .9), 2600, 13, "day through the fallen roof", True, .7)
    for i, (x, y, b, l) in enumerate(((-3.2, 15.2, 0, .5), (3.2, 15.2, 6.4, .7), (-3.2, 29.4, 5.2, -.6), (3.2, 29.4, 0, -.4))):
        h.put(f"AyDeepColumn{i}", lambda b=b, i=i, l=l: W.column(10.5, .40, b, i, l), x, y, -7.5, i)
    for i, (x, y, t) in enumerate(((-5.4, 7.86, 0), (3., 7.86, 0), (-1.5, 37.1, math.pi), (4.6, 37.1, math.pi))):
        h.thing(f"bench-{i}", "AyBench", W.bench, x, y, -3., t, role="seat", size=(1.6, .46, .44), why="where bathers left their robes" if i < 2 else "where they lay down hot from the water", tried="held benches are timber", top=(1.4, .4, .44) if i in (0, 2) else None)
    h.goods("bench-0", ["Skyrim.esm:06C1D8", "Skyrim.esm:0319E3"], "a drowned visitor's clothes, folded, and his cup", "household", "few")
    h.goods("bench-2", ["ccBGSSSE037-Curios.esl:00081E", "ArgonianLakeHouse.esl:00000C"], "a cake of soap gone hard and an oil bowl", "household", "few")
    h.thing("oil-press", "AyCabinet", W.cabinet, 6.9, 9.9, -3., math.pi/2, role="store", top=(1.5, .4, .62), size=(1.8, .55, 2.1), why="oils and combs by the shelf", tried="held shelves are timber")
    h.goods("oil-press", ["ArgonianLakeHouse.esl:00000B", "ArgonianLakeHouse.esl:00000C", "King of the Murkmire.esp:080CB0"], "beakers, bowls and a lump of scented resin", "household", "some")
    h.thing("mistress", "AyCoffer", W.coffer, 21.4, 36.9, -3., math.pi, role="container", size=(1.2, .7, .75), why="the bath-mistress's chest: oils, rings and elven silver", tried="held ayleid reliquary: a record only")
    h.thing("slab", "AyTable2", W.table, -5.2, 36.7, -3., 0, top=(1.9, .8, .86), size=(2., .9, .86), why="the slab for rubbing down", tried="stone tables of the game are Nordic")
    h.goods("slab", ["Skyrim.esm:034CD6", "ArgonianLakeHouse.esl:00000C"], "linen that has not quite rotted, an oil bowl", "household", "some")
    h.thing("sluice-seat", "AyBench", W.bench, 15.4, 37.1, -3., math.pi, role="seat", size=(1.6, .46, .44), why="the gate-keeper's seat", tried="held benches are timber")
    h.goods({"against": "n", "in": "zone:sluice ledge", "along": .5}, ["Skyrim.esm:05ACE3", "Skyrim.esm:0319E3"], "what the floods brought and left", "stores", "some", wide=1.4)
    h.goods({"against": "n", "in": "zone:warm hall ledge", "along": .36}, ["Skyrim.esm:034CD6", "ArgonianLakeHouse.esl:00000B"], "washed up along the ledge", "stores", "few", wide=1.2)
    sets.dress(h, "robing gallery", "bath", .8), sets.dress(h, "warm hall ledge", "bath", .8), sets.dress(h, "sluice ledge", "bath", .9)
    h.free += [dict(id="g", at="zone:robing gallery", why="a swimmer hauls out here and needs the floor"), dict(id="w", at="zone:warm hall ledge", why="the way along the ledge")]
    return h


def sluice_bay():
    m = bays.wall("plain", 1)
    m.add(W.sluice(.1), (0, .32, 3.2))
    m.add(W.silt(-3, 0, 3, 3, lambda x, y: 1.1*math.exp(-((x/1.3)**2+(y/1.1)**2)), 5), (0, .1, 0))
    return m


VIEWS = dict(outside={"over the basin": ((3.4, -19.5, 4.6), (-1.5, 3, 1.2), 20), "at the altar": ((-9.2, -10.6, 3.2), (-14.2, .6, 2.6), 26), "the wood on arches": ((22, -9, 2.0), (38, 6, 4.4), 24), "under the last arch": ((49.5, -3.5, 1.7), (32, 6.6, 3.2), 24), "the silted gate": ((-7.5, 22.5, 2.2), (1.5, 14.5, 2.2), 26)},
             inside={"from the gallery": ((-5.6, 8.4, -1.35), (3, 19, -4.2), 14), "across the warm hall": ((5.6, 25.9, -2.5), (-3, 36.6, -2.4), 14), "on the warm ledge": ((6.6, 35.1, -1.35), (-5, 36.4, -2.1), 17), "the sluice": ((14.3, 35.1, -1.3), (21.6, 30, -4.2), 14)})
HOUR = "dusk"
EXPOSURE = dict(outside=.4, inside=1.35)
