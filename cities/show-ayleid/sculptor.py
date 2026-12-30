"""The sculptor's house: a tall arch on a mound ringed with ward-stakes, a stair down a shaft open to the sky, and the court where a lord set up his dead slaves on silver rods."""
import math

import ground
import bays
import reach_ay
import sets
import works_ay as W
from works_ay import landing, rods_down, shaft_head
from halls import Halls, Place, ring_room

DEEP = .2                                                    # the well outside is one storey, dug in the mound: below that the marsh's water would stand in it, and the shaft goes on inside


def outside():
    import ward_ay as ward
    P = Place("Sculptor")
    P.add(ring_room("Shaft", 12, 1, {(0, 9): "door"}, ("arch", "plain", "grate", "plain", "niche"), domed=None, mark=True, z=DEEP))
    P.zones.clear()
    for i in range(6):
        a = (i+10)*math.pi/6
        P.put("AySpiralStepWide", lambda: W.spiral_step(wide=1.65), W.SIDES_OF[12]*math.cos(a), W.SIDES_OF[12]*math.sin(a), DEEP+i*.75, a+math.pi/2)
    for i in range(12):
        P.put("AyRimLanding" if i == 4 else "AyWalkRim",
              lambda i=i: ward.lip(i == 4), 0, 0, DEEP+4.52, i*math.pi/6)
    P.put("AyTuskTall", ward.split_arch, -1.2, 11.35, 4.57)
    P.put("AyLeaf", W.leaf, 0, -W.SIDES_OF[12]-.25, DEEP+.02, 0)

    # Use the actual triangles of the local patch, including the steep
    # break above the silt bank. A centre sample of the height function
    # by itself leaves some of the stakes clear of the soil.
    import numpy as np
    ox, oy = ground.AT["sculptor"]
    step = ground.STEP
    coords = np.arange(-35, 36)*step
    field = ground.ground(ox+coords[:,None], oy+coords[None,:])

    def soil(x, y):
        u, v = x/step+35, y/step+35
        i, j = int(u), int(v)
        u, v = u-i, v-j
        return float(field[i:i+2,j:j+2].T.ravel() @ [1-max(u,v), max(0.,u-v), max(0.,v-u), min(u,v)])

    g = bays.rng("stake-ring")
    stakes = [(-4.96, 16.14), (2.4, 16.64), (5.62, 13.8), (-7.45, 13.4)]
    for i in range(28):
        a = (i+1)*math.tau/29+math.pi/2+g.uniform(-.09,.09)
        r = g.uniform(13.2, 15.6)
        x, y = r*math.cos(a), r*math.sin(a)
        if y < 10.5 or abs(x+1.2) > 7.5:
            if all(math.hypot(x-u, y-v) > .88 for u,v in stakes):
                stakes.append((x, y))
    for i, (x, y) in enumerate(stakes):
        k = i % 5
        yaw = math.atan2(y, x)+math.pi/2+g.uniform(-.27,.27)
        P.put(f"AyWard{k}", lambda k=k: ward.ward((2.32,2.15,1.83,2.42,1.65)[k], k != 4, k),
              x, y, soil(x,y), yaw)
    heads = ((20, -14, 1.3, .2), (24, -13.4, 2.3, -.3), (28.2, -14.2, .9, .5), (19.6, -19.4, 5.4, .15), (23.6, -20.6, 1.7, .6), (27.6, -19.6, 3.1, -.5), (31.4, -17.2, 1.1, .1))
    for i, (x, y, h, lean) in enumerate(heads):               # the forecourt: the heads of its pillars, the rest under silt
        P.put(f"AyPillarHead{i}", lambda i=i, lean=lean: W.column(6.4, .42, 0 if i in (0, 1, 3, 5) else 5.6, i, lean), x, y, float(ground.ground(220+x, y))-6.4+h, i*1.1)
    def bank(x, y):
        d = (x-24)**2+(y+17)**2
        breaks = .082*math.cos(2*x+y)+.064*math.sin(1.3*y-x)
        return soil(x,y)-.40+.75*math.exp(-d/40)+.50*math.exp(-d/70)+breaks

    P.put("AySilt", lambda: ward.fan(14, -27, 34, -8, bank), 0, 0, 0)
    # Plant each exposed crystal at a vertex of the rucked silt itself.
    drift = P.PIECES["AySilt"].merged()["AySilt"][0].reshape(-1,3)
    for xy in ((25.7, -16.6),):
        x, y, z = drift[np.linalg.norm(drift[:,:2]-xy, axis=1).argmin()]
        P.put("AyClusterB", lambda: W.cluster(2, 1.2), x, y, z-.04)
        P.light((x, y, z+.48), watts=60, radius=6, why="shining stones the diggers uncovered")
    P.put("AyWelkStand", W.lamp_stand, 2.0, -2.6, DEEP), P.light((2.0, -2.6, DEEP+1.8), watts=90, radius=6, why="a crystal in its cup")
    P.put("AyStrippedStand", lambda: W.lamp_stand(False), -2.2, -4.2, DEEP)
    P.put("AyRubble7", lambda: W.rubble(1.4, 12, 7), -2.2, 2.8, DEEP)
    for i in range(3):
        a = (i+5)*math.pi/6
        P.put(f"AyDrape{i}", lambda i=i: W.drape(5, i, (1., 3.), 1.1),
              5.47*math.cos(a), 5.47*math.sin(a), DEEP+4.51, a-math.pi/2)

    # Only the ward and ankle-high ground leaves stand in front of the
    # arch. Keep tall crowns downhill on the far side of the marsh.
    def plant(name, kind, x, y, h, w):
        x, y = round(x,2), round(y,2)
        z = soil(x,y)
        if z < .04 or (13 < x < 35 and -28 < y < -7):
            return
        P.plants.append(dict(id=name, kind=kind, at=[x,y,round(z,3)], tall=round(h,2), wide=round(w,2)))

    for i in range(365):
        a, r = g.uniform(0., math.tau), g.uniform(26., 55.)
        x, y = r*math.cos(a), r*math.sin(a)
        kind, h, w = (("tree",13,8), ("banana",9,4), ("slim",11,5),
                       ("tallpalm",17,11), ("tree",12,8))[i%5]
        scale = g.uniform(.69, 1.)
        plant(f"bank-{i}", kind, x, y, h*scale, w*scale)
    for i, (a,b) in enumerate(stakes):
        for j in range(3):
            x, y = a+g.uniform(-1.,1.), b+g.uniform(-1.,1.)
            if math.hypot(x-a,y-b) < .36:
                continue
            kind, h, w = (("fern",.48,.85), ("leafy",.84,.9), ("shrub",.69,.66))[j]
            plant(f"clump-{i}-{j}", kind, x, y, h, w)
    for i in range(70):
        a, r = g.uniform(0, math.tau), g.uniform(17, 28)
        x, y = r*math.cos(a), r*math.sin(a)
        if y > 0 and abs(x+1.2) < 3.2:
            continue
        plant(f"mound-{i}", "leafy", x, y, g.uniform(.83,1.52), 1.3)
    for i in range(18):
        a = i*math.tau/18+g.uniform(-.09,.09)
        x, y = 24+8.25*math.cos(a), -17+8.25*math.sin(a)
        P.put(f"AyBankChips{i%4}", lambda i=i: ward.chips(i%4), x, y, soil(x,y), a)
        for j in range(2):
            r = g.uniform(8.8,10.2)
            u = round(24+r*math.cos(a+j*.08), 2)
            v = round(-17+r*math.sin(a+j*.08), 2)
            h = soil(u,v)
            if h > .04 and bank(u,v) < h-.05:
                P.plants.append(dict(id=f"silt-{i}-{j}", kind="leafy" if j else "fern",
                                     at=[u,v,round(h,3)], tall=.87 if j else .54, wide=1.04))
    P.doors.append(dict(slot="ayleid/sculptor", base="AyLeaf", at=[0, -W.SIDES_OF[12]-.25, DEEP], turn=0., to="SculptorsCourt", says="into the court of the dead"))
    dress_foot(P)
    return P


def dress_foot(P):
    """The carriers divide the silver here before taking it up the spiral."""
    P.zones.append(dict(zone="foot", lo=[-3.25,-3.25,DEEP], hi=[3.25,3.25,DEEP+4.5]))
    P.thing("sort", "AyBench", W.bench, -2.7,-.35,DEEP,-math.pi/2,role="seat",
            size=(1.6,.46,.44),top=(1.4,.4,.44),
            why="A porter can set a load down facing the last stair.",
            tried="The held timber benches warp under the open well.")
    P.goods("sort",[sets.SILVER,sets.GARNET],"The first silver taken up and a stone prised from a collar.","tools","few")
    for i, y in enumerate((-1.9,-2.68)):
        P.thing(f"wash-{i}", "AyUrnBroken" if i else "AyUrn", (lambda: sets.urn(1,True)) if i else sets.urn,
                -2.57,y,DEEP,role="store",size=(.7,.7,1.),why="Rain collected to rinse the finds, one vessel split.",
                tried="The stone vessels have matching broken halves and a grip at the lip.")
    P.free.append(dict(id="turning",at="zone:foot",why="Carriers turn a long rod around before starting up."))


def inside():
    import court_ay as C
    h = Halls("SculptorsCourt", mix=dict(plain=4, arch=4, niche=1, broken=.5), seed=7)
    h.hall(2, 1, 1, 2, name="way in")
    S = ring_room("shaft", 12, 2, {(0, 3): "door", (1, 9): "door"}, ("arch", "plain", "niche", "plain"), domed=None, z=0., seed=1)
    for i in range(5):
        a = (i+4)*math.pi/6
        S.put("AySpiralCourt", lambda: W.spiral_step(rise=.9, n=6, wide=1.65), W.SIDES_OF[12]*math.cos(a), W.SIDES_OF[12]*math.sin(a), i*.90, a+math.pi/2)
    S.put("AyShaftHead", shaft_head, 0, 0, 9.)
    S.put("AyLanding", landing, 0, -W.SIDES_OF[12], 4.5)
    S.put("AyRubble7", lambda: W.rubble(1.4, 12, 7), -1.8, 1.4), S.put("AyClusterB", lambda: W.cluster(2, 1.2), 2.4, 1.6), S.light((2.4, 1.6, .9), watts=120, why="crystal grown at the shaft's foot")
    S.light((0, 0, 10.2), (.80, .92, 1.), 740, 13, "the day in the shaft", True, 1.04, id="shaft-day"), S.light((0, 0, 3.), (.8, .9, 1.), 110, 9, "the day thrown back by white stone")
    S.put("AyLeaf", W.leaf, 0, -W.SIDES_OF[12]-.25, 4.52)
    AX = (6., 1.5-W.SIDES_OF[12], 0.)
    h.room(0, 3, 5, 5, high=6., name="court")
    h.room(-2, 3, 2, 5, name="west gallery").room(5, 3, 2, 5, name="east gallery")
    h.hall(2, 8, 1, 1).room(1, 9, 3, 3, name="workroom")
    h.stair(7, 5, "w", -1.5).room(8, 4, 3, 3, -1.5, 6., name="tomb")
    h.open((2, 2), (2, 3), "wide"), h.open((2, 7), (2, 8), "door"), h.open((2, 8), (2, 9), "door"), h.open((6, 5), (7, 5), "door")
    for j in range(3, 8):
        h.open((0, j), (-1, j), "wide"), h.open((4, j), (5, j), "wide")
    for i in (1,2,3):
        for j in (4,5,6):
            h.set(i, j, ceil="none", slab="none" if (i,j)==(2,5) else "slab")
    h.put("AyCourtOculus", C.oculus, 6,15,6)
    h.put("AyCatchDrain", C.throat, 6,15)
    h.put("AyLotusInlay", C.inlay, 6,15)
    h.wall((2, 1), "s", None)
    for j in range(3, 8):
        h.wall((-2, j), "w", "arch"), h.wall((6, j), "e", "arch") if j != 5 else None
    h.wall((1, 10), "w", "niche"), h.wall((3, 10), "e", "niche"), h.wall((2, 11), "n", "arch"), h.wall((9, 6), "n", "niche"), h.wall((10, 5), "e", "arch"), h.wall((0, 7), "n", "broken"), h.wall((4, 3), "s", "plain")
    for c, s in (((2, 1), "e"), ((-2, 3), "s"), ((-2, 7), "n"), ((6, 3), "s"), ((6, 7), "n"), ((1, 11), "n"), ((3, 11), "n"), ((3, 9), "s"), ((8, 6), "n"), ((10, 4), "s"), ((0, 3), "s"), ((4, 7), "n")):
        h.lamp(c, s)
    h.finish()
    h.add(S, AX)
    h.doors.append(dict(slot="ayleid/sculptor/in", base="AyLeaf", at=[6, 1.5-2*W.SIDES_OF[12]-.25, 4.5], turn=0., to="outside", says="up the shaft"))
    h.bearing((2,1), (2,2), *[(i,j) for i,j,_ in h.cells if 3 <= j <= 11])
    h.light((6, 15, 7.4), (.81,.92,1.), 1650, 9, "day through the open ring", True, 1.35, id="day")
    h.light((6,15,6.95), (.76,.86,1.), 430, 4.6, "diffuse daylight on the throat of the oculus")
    h.light((6, 15, 3.2), (.73,.89,1.), 285, 8., "the day thrown up by the wet floor")
    for q in (-1,1):
        for y in (10.5,13.5,16.5,19.5):
            h.put("AyCourtColumn", lambda: W.column(6., .37), 6+q*5.35, y, 0.)
        x = 6+q*1.88
        h.thing(f"lamp-{q}", "AyWelkStand", W.lamp_stand, x, 21.78, 0, role="light",
                size=(.52,.52,1.85), why="Two cups of crystal mark the way to the workshop.",
                tried="The held welkynd chain hangs too low for this arch.")
        h.light((x,21.6,1.75), (.36,.68,1.), 86, 4., "crystal beside the arch")
    # The ranks on either side stop where a visitor crosses to the tomb.
    for side,q in (("west",-1),("east",1)):
        for rank,offset in (("court",4.27),("gallery",11.4)):
            for j,y in enumerate((9.15,11.,12.85,15.,17.15,19.,20.85)):
                if j==3 and (rank=="court" or q>0):
                    continue
                state = "standing"
                if (q,j,rank) == (1,1,"court"):
                    state = "fallen"
                if (q,j,rank) in ((-1,4,"court"),(1,5,"gallery")):
                    state = "empty"
                h.thing(f"{side}-{rank}-{j}", "AyMount"+state.title(), lambda: C.mount(state=state),
                        6+q*offset, y, 0, q*math.pi/2, role="dressing", size=(.9,.9,2.44),
                        why={"standing":"Silver pins for a posed captive, supplied at the place.",
                             "empty":"The hunters have prised both rods from the sockets.",
                             "fallen":"The unbolted block fell forward with its irons still in it."}[state],
                        tried="The held pedestal has no pin holes or ankle bands.")
    h.put("AyRubble8", lambda: W.rubble(1.5, 12, 8), .05, 21.0, 0)
    h.thing("bench", "AyTable26", lambda: W.table(2.6, 1., .9), 6, 32.2, 0, math.pi, top=(2.4, .85, .9), size=(2.6, 1., .9), why="the workbench: the Sculptor's Knife lies on it", tried="held work tables are Saxhleel timber")
    h.goods("bench", ["Skyrim.esm:0139A6", "Skyrim.esm:05ACE3", "Journey to Baan Malur.esp:04EF1F", "Skyrim.esm:063B45", "Skyrim.esm:034CDD"], "a glass knife beside silver, his chisel, a garnet eye and bone meal", "tools", "some")
    for i, (x, t) in enumerate(((3.08, 0), (8.91, 0))):
        h.thing(f"press-{i}", "AyCabinet", W.cabinet, x, 34.10, 0, math.pi, role="store", top=(1.48, .4, .595), size=(1.8, .55, 2.1), why="silver rods by length, chisels, garnets for eyes", tried="held shelves are timber")
        h.goods(f"press-{i}", [["Skyrim.esm:05ACE3", "Skyrim.esm:063B45", "Journey to Baan Malur.esp:04EF1F"], ["Skyrim.esm:034CDD", "Skyrim.esm:05AD9F", "ArgonianLakeHouse.esl:00000B"]][i], "rods, garnets and a chisel" if i == 0 else "ground bone, a bar of moonstone, a beaker", "tools", "some")
    h.held("bed-0", "sleeping pallet", "bed", {"against": "w", "in": "zone:workroom", "along": .2}, "a relic-hunter sleeps in the lord's workroom", user="a relic-hunter", owner="the relic-hunters")
    h.held("bed-1", "sleeping pallet", "bed", {"against": "e", "in": "zone:workroom", "along": .8}, "and another, as far from the bones as he can get", user="a relic-hunter", owner="the relic-hunters")
    h.goods({"against": "s", "in": "zone:workroom", "along": .1}, ["Skyrim.esm:01D4EC", "Skyrim.esm:0319E3", "Skyrim.esm:00000A"], "torches, a cup and lockpicks: what they came with", "stores", "some", "the relic-hunters", wide=1.2)
    h.thing("tomb", "AyTombOpen", lambda: W.tomb(True, 1), 28.2, 15, -1.5, math.pi/2, role="container", size=(3.1, 1.75, 1.0), why="the lord, buried among his sculptures; the hunters have had the lid off", tried="the game's stone coffins are Nordic")
    h.thing("lords-chest", "AyCoffer", W.coffer, 30.5, 18.6, -1.5, math.pi/2, role="container", size=(1.2, .7, .75), why="elven arms and a silver circlet", tried="held ayleid reliquary: a record only")
    # These bays are full of work abandoned during the stripping of the rods.
    def place(word, x, y, why, angle=0., z=0.):
        key, make, _, role, top, size, tried = sets.PIECES[word]
        label = f"{word}-{len(h.things)}"
        h.thing(label, key, make, x, y, z, angle, role=role, top=top, size=size, why=why, tried=tried)
        return label

    for x in (-3.14, 15.14):
        for y,t in ((8.15,0),(21.83,math.pi)):
            place("seat",x,y,"The master's visitors sat facing down the row.",t)
    for x in (-6.7,18.7):
        for j,y in enumerate((9.,10.,12.,13.,17.,18.,20.,21.)):
            if j in (2, 5):
                place("bowl", x, y, "A stone bowl beneath the arch received water from the mounts.")
            elif j == 3:
                place("lamp", x, y, "A small crystal shines on the wet silver.")
                h.light((x,y,1.8), (.5,.82,1.), 64, 4., "crystal in a carved cup")
            else:
                place("urn" if j%3 else "shard", x, y, "Cuttings and plaster swept from the mounts fill the jars at the wall.")
    for x,y in ((3.,8.17),(9.,8.17),(3.85,8.21),(8.15,8.21),(3.,21.83),(9.,21.83)):
        if y > 21:
            place("bowl",x,y,"A bowl for the water used to polish the silver.")
        else:
            place("urn",x,y,"Oil for polishing the metal stands where the silver line begins.")
    for x,y in ((3.98, 27.1), (7.99,27.1), (3.75,32.2), (8.25,32.2)):
        if y < 30:
            place("urn", x, y, "The sculptor mixed the ground bone and paste in tall jars.")
        else:
            place("bowl", x, y, "Wet abrasive for polishing the mounts.")
    h.held("chisels", "mason's tool board", "dressing",
           {"hung":"w", "in":"zone:workroom", "along":.85, "height":1.62},
           "The hunters keep the picks and tools within reach of the missing rods.")
    for x,y,t in ((24.7,11.22,0),(27.,11.22,0),(24.7,18.69,math.pi),(28.38,18.69,math.pi),
                  (30.86,12.,math.pi/2),(30.86,15.,math.pi/2)):
        place("bearer",x,y,"The lord is watched by a ring of veiled figures.", t, -1.5)
        h.light((x-.41*math.sin(t),y+.41*math.cos(t),-.12), (.55,.76,1.), 22, 2., "the bearer's crystal")
    for x,y in ((26.,11.22),(28.5,11.22),(26.,18.69),(27.25,18.69),(30.7,13.8)):
        place("urn", x, y, "The funerary urns still stand between the sentries.", z=-1.5)
    h.thing("tomb-mount", "AyMountStanding", C.mount, 30.72, 17.32, -1.5, math.pi/2,
            role="dressing", size=(.9,.9,2.44), why="The last set of silver rods stands beside the chest.",
            tried="The held stone pedestal has no metalwork.")
    place("seat", 24.25, 13., "A stone seat for the watcher at the foot of the stair.",-math.pi/2,-1.5)
    for x,y,t in ((-2.7,11.,-math.pi/2),(-2.7,19.,-math.pi/2),(14.7,11.,math.pi/2),(14.7,19.,math.pi/2)):
        stand = place("plinth",x,y,"The hunters lay the stripped fittings on a low table.",-t)
        h.goods(stand,[sets.SILVER,sets.CHISEL],"A silver ingot and the chisel used to prise it out.","tools","few")
    for x,y in ((5.,3.),(7.,5.85)):
        place("urn",x,y,"Wash jars flank the bend into the court.")
    for x,y in ((7.6,-7.3),(8.7,-6.6),(4.1,-6.4),(3.3,-4.7)):
        place("urn", x, y, "Jars at the shaft foot catch the trickle from the stairs.")
    place("bowl", 9.1, -5.7, "A basin catches water from the shaft.")
    h.free += [dict(id="court-floor", at="zone:court", why="The drain and its stone petals catch the rain between the two ranks.")]
    return reach_ay.fit(h)


VIEWS = dict(outside={"over the stakes": ((-1.2, 21.5, 6.27), (-1.2, 11.35, 8.94), 20), "the pillar heads": ((33, -26, 3.4), (20, -10, 3.2), 24), "into the well": ((-5.4, 6.6, 6.5), (1.6, -3.4, 1.2), 18), "at the foot": ((.6, 4.2, DEEP+1.65), (0, -5.4, DEEP+2.0), 16), "from the marsh": ((-15, 20, 5.9), (0, 6, 8.7), 23)},
             inside={"down the shaft": ((5.4, -8.6, 6.15), (6, 0.5, 1.2), 14), "into the court": ((6., 7.65, 1.65), (6., 16., 1.79), 12), "along the gallery": ((-3.8, 9.0, 1.65), (-4.6, 22, 1.3), 17), "the workroom": ((8.6, 27., 1.7), (4, 34, 1.1), 15), "the tomb": ((23.2, 13.4, .3), (30, 16.6, -.8), 15)})
HOUR = "day"
EXPOSURE = dict(outside=.1, inside=.35)
