"""The singers' theatre: half circles of white seats cut into a hilltop, a stage wall of ten bones, and the stair behind it that goes down to the hall of keystones."""
import math

import ground
import bays
import bloom_ay as bloom
import roots_ay
import reach_ay
import verge_ay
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
        seat = f"AySeats{s.title()}{i % 3}{'Aisle' if i in (2, 9) else ''}"
        P.put(seat, lambda s=s, i=i: roots_ay.patina(W.seats(state=s, seed=i % 3, aisle=i in (2, 9)),seed=i%3), 0, 0, Z, a)
        if s == "broken":
            # Short roots enter from the bank above the last broken rows.
            # Keep the lower tiers clear, where the singers' audience sat.
            rows=4 if i==3 else 5
            P.put(f"AySeatRunner{i%3}", lambda: W.cascade(i%3, rows=rows,
                  r0=7.5+.8*(10-rows),host=P.PIECES[seat]),0,0,Z+.42*(10-rows),a)
        P.put(f"AyWalk{i%3}", lambda i=i: verge_ay.walk(i%3), 0, 0, Z+4.2, a)
        h = (0, 0, 2.6, 0, 0, 0, 0, 1.7, 0, 0, 3.4, 0)[i]
        P.put(f"AyColumn{h or 'Ring'}Rim{i%3}", lambda h=h, i=i: verge_ay.column(h, i%3), 17.4*math.cos(a), 17.4*math.sin(a), Z+4.34, a)
        if i in (0, 3, 4, 5, 8):
            P.put("AyLintel", W.lintel, 0, 0, Z+8.84, a+math.pi/24)
    roots_ay.dress(P,Z)
    P.put("AyStage",lambda:W.disc(n=84,separate=True),0,0,Z+.015)
    for j in range(3):
        P.put(f"AyChased{j}",lambda:W.chased(j),0,0,Z+.015)
    for i in range(10):                                      # the floor between stage and wall, and the wall
        x = -13.5+3*i
        k = "way" if abs(x-WAY) < .1 else "grate"
        vine = (3, 2, 0, 1, 0, 2, 4, 1, 0, 3)[i]
        panel="Way" if k=="way" else ("Grate","Grate1","Grate2")[i%3]
        P.put(f"AyStagePanel{panel}",lambda:bloom.screen(door=k=="way",seed=i%3),x,-8.4,Z)
        if k!="way":
            P.put(f"AyScaleApron{i%3}",lambda:bloom.apron(seed=i%3),x,-8.4,Z)
            P.put("AyBranchGrille",bloom.tree,x,-8.4,Z)
            P.put(f"AyBower{vine}",lambda:bloom.overgrowth(vine),x,-8.4,Z)
            P.put(f"AyParapet{vine}",lambda:bloom.parapet(vine),x,-8.4,Z)
        P.put("AyFanScales",bloom.spandrel,x,-8.4,Z)
        P.put(f"AyCanopy{vine}",lambda:bloom.hanging(vine,3.,1.25+.63*vine),x,-8.4,Z+6.42)
        P.put("AyWingFoot", lambda: W.coping(rise=.25), x, -8.55, Z-.25)
        for j in range(3):
            y = -6.9+3*j
            if k=="way" and j==0:
                P.put("AyProcessionOut",lambda:W.choir_paving(16),x,y,Z-.03)
            elif math.hypot(x, y) > 5.0 and y < 1:
                P.put(f"AyFloor{'Crack' if (i*7+j*3) % 5 == 0 else 'Slab'}{(i+j) % 3}", lambda i=i, j=j: bays.floor("crack" if (i*7+j*3) % 5 == 0 else "slab", (i+j) % 3), x, y, Z-.03, math.pi/2*((i+j) % 4))
        if k == "way":
            P.put("AyPassageCrown", lambda: W.coping(3., 3.1, .22), x, -10.45, Z+4.30)
        else:
            P.put(f"AyStageBacking{i%3}", lambda i=i: verge_ay.backing(i%3, True), x, -10.91, Z+4.52)
        if abs(x-WAY) < 3.5:
            P.put(f"AyBank{i%3}", lambda i=i: verge_ay.backing(i%3), x, -13.4, Z+4.52)
        if i < 9:
            P.put("AyStageFlower",lambda:bloom.shaft(6.36,.303),x+1.5,-8.28,Z)
            P.put("AyBlueFork",bloom.fork,x+1.5,-8.28,Z)
            if abs(x+1.5-WAY)<1.6:
                P.put("AyThresholdFoot",bloom.threshold_foot,x+1.5,-8.28,Z)
            if i in (0,4,6,8):
                P.put(f"AyTangle{i%3}",lambda:bloom.tendril(seed=i%3),x+1.5,-8.28,Z)
    for q in (-1, 1):                                        # the wings that hold the hill back
        P.put("AySeatEnd", verge_ay.seat_end, q*7.5, 0, Z, 0 if q > 0 else math.pi)
        for j in range(3):
            k = ("arch", "broken", "plain")[(j+(q > 0)) % 3]
            P.put(f"AyWall{k.title()}0", lambda k=k: bays.wall(k, 0), q*15.3, -6.9+3*j, Z, q*math.pi/2)
            P.put("AyWingFoot", lambda: W.coping(rise=.25), q*15.37, -6.9+3*j, Z-.25, q*math.pi/2)
            P.put("AyWingCoping", W.coping, q*15.37, -6.9+3*j, Z+4.5, q*math.pi/2)
            P.put("AyRetaining", W.backfill, q*17., -6.9+3*j, Z+4.45, 0.)
        for j in range(2):
            P.put("AyPierHalf", bays.pier, q*15.3, -5.4+3*j, Z, q*math.pi/2)
        P.put("AyRetaining", W.backfill, q*16.5, -9.9, Z+4.48)
        P.put("AyPierIn", lambda: bays.pier("in"), q*15.0, -8.4, Z, 0 if q < 0 else math.pi/2)
    floor = Z+.015
    P.zones.append(dict(zone="stage", lo=[-5., -5., floor], hi=[5., 5., floor+6.]))
    P.thing("upright", "AyFeather", bloom.feather, 0, .04, floor, .89,
            role="dressing", size=(1.4, .78, 3.72), why="The singers faced this cracked stone.",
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
    P.put("AyLeafDown", lambda: W.laid(bloom.fallen_gate()), WAY-2.65, -4.95, Z+.071, .72)
    # The load door ends the passage. The hill resumes behind its threshold.
    P.put("AyProcessionIn",lambda:W.choir_paving(19,run=3.5),WAY,-10.15,Z-.02)
    for q in (-1, 1):
        P.put("AyPassageSide", bloom.passage_wall, WAY+q*1.5, -10.4, Z, q*math.pi/2)
    P.put("AyCeilPlain0", lambda: bays.ceiling("plain"), WAY, -10.4, Z+4.5)
    for y in (-9.02,-10.76):
        P.put("AyReceding",bloom.throat,WAY,y,Z)
    P.put("AyPassageEnd", lambda: bloom.passage_wall(door=True), WAY, -11.4, Z, 0)
    P.put("AySongDoor", bloom.song_door, WAY, -11.65, Z+.02, 0)
    P.put("AyJambClimber", bloom.jamb_growth, WAY, -11.4, Z)
    for q in (-1,1):
        P.plants.append(dict(id=f"song-door-{q}",kind="fern",
                             at=[WAY+q*1.12,-11.17,Z-.02],tall=.46,wide=.96,fixture="joint",
                             why="Drips from the door jamb collect in the flag joint."))
    P.light((WAY-1.08, -10., Z+2.7), colour=(.14,.55,1.), watts=330, why="a crystal in the way")
    P.put("AyWelkScroll", lambda: W.lamp_wall(curled=True), WAY-1.5, -10.0, Z+2.3, -math.pi/2)
    for x, y, h, t in ((-10.5, -3.6, 3.1, .3), (11.2, -3.8, 1.5, 2.)):
        P.put(f"AyColumn{h}", lambda h=h: W.column(4.5, .32, h), x, y, Z, t)
    P.put("AyDrums3", lambda: W.drums(3, .33), -9.6, -5.2, Z, .3)
    for x, y, s in ((13.2, -1.6, 1), (-13.4, -6.24, 2), (3.2, -6.24, 3)):
        P.put(f"AyWetRubble{s}",lambda s=s:verge_ay.spill(s), x, y, Z-.03)
    for a, k in ((.18, 0), (math.pi-.16, 1)):                # two tall arches on the hill's shoulders, one fallen: the sign from the fens
        P.put(f"AyTusk{k}", lambda k=k: W.tusk_arch(3.4, 7.4, .8, .9, (1., 1.) if k == 0 else (1., .45)), 20.5*math.cos(a), 20.5*math.sin(a), 9.0, a+math.pi/2)
    for x, y in ((4.4, 1.6), (-4.3, 2.2)):
        P.put("AyClusterA", lambda: W.cluster(1), x, y, Z), P.light((x, y, Z+.8), watts=40, radius=5, why="welkynd grown through the stage")
    g = bays.rng("theatre plants")
    for i in range(26):
        a, r = g.uniform(0, math.tau), g.uniform(19, 44)
        x, y = r*math.cos(a), r*math.sin(a)
        P.plants.append(dict(id=f"hill-{i}", kind=("fern", "leafy", "shrub", "tree")[i % 4], at=[round(x, 2), round(y, 2), round(float(ground.ground(x, y)), 2)], tall=[.8, 1., 1.5, 8.][i % 4], wide=[1.1, 1.1, 1.6, 6.][i % 4]))
    # Layers of canopy on the downhill side, with a shorter fringe near the wall.
    for i in range(90):
        x = g.uniform(-30, 37)
        y = g.uniform(-34, -17) if i < 60 else g.uniform(-16, 20)
        if i >= 60:
            x = g.uniform(24, 40)
        kind, height, width = (("tree",13,8), ("banana",9,4), ("slim",11,5),
                               ("tallpalm",18,12), ("tree",12,7))[i % 5]
        k = g.uniform(.79,1.)
        P.plants.append(dict(id=f"grove-{i}", kind=kind,
                             at=[round(x,2), round(y,2), round(float(ground.ground(x,y)),2)],
                             tall=round(height*k,2), wide=round(width*k,2)))
    P.doors.append(dict(slot="ayleid/theatre", base="AySongDoor", at=[WAY, -11.65, Z], turn=0., to="KeystoneHall", says="down to the hall of keystones"))
    return P


def inside():
    import processional_ay as nave
    import guard_ay as guard
    h = Halls("KeystoneHall", mix=dict(plain=4, arch=5, niche=1.2, broken=.8), seed=4)
    h.room(0, 0, 1, 1, name="head").stair(0, 1, "s", -1.5)
    h.room(0, 2, 1, 1, -1.5).stair(0, 3, "s", -3.)
    h.room(0, 4, 1, 1, -3., name="turn").stair(1, 4, "w", -4.5), h.stair(2, 4, "w", -6.)
    h.room(3, 4, 1, 1, -6., name="landing").hall(4, 4, 1, 1, -6.)
    h.hall(3, 5, 1, 1, -6.)
    h.room(1, 6, 5, 4, -6., 7.5, name="guard")
    h.stair(3, 10, "s", -7.5).stair(3, 11, "s", -9., 6.)
    h.room(2, 12, 3, 7, -7.5, 9., name="keystones")
    h.stair(3, 12, "n", -9., 9.)
    h.stair(3, 19, "n", -7.5, 7.5)
    h.room(2, 20, 3, 2, -6., 7.5, name="tomb")
    # The room face runs flush between the two jamb piers at each end.
    h.open((3, 6), (3, 5), "door"), h.open((3, 9), (3, 10), "door")
    h.wall((4, 4), "e", ("AyCaveMouth", W.cave_mouth))
    h.wall((0, 0), "s", "door")
    for i in (2, 4):
        h.wall((i, 21), "n", "niche"), h.wall((i, 18), "n", "arch")
    h.wall((3, 21), "n", "arch")
    for j in (13, 15, 17):
        h.wall((2, j), "w", "grate"), h.wall((4, j), "e", "grate")
    h.wall((1, 7), "w", "niche"), h.wall((5, 8), "e", "niche"), h.wall((1, 9), "n", "broken")
    h.set(3, 7, ceil="broken"), h.set(4, 8, slab="drain")
    for c, s, *a in (((0, 0), "e"), ((0, 2), "w"), ((0, 4), "w"), ((3, 4), "s"), ((1, 6), "s"), ((5, 6), "s"), ((1, 9), "w"), ((5, 9), "n"), ((2, 12), "s"), ((4, 12), "s"), ((2, 18), "w"), ((4, 18), "e"), ((2, 20), "w"), ((4, 20), "e")):
        h.lamp(c, s, z=2.3)
    for cell in [(1, 6), (5, 9), (2, 17), (4, 17), (2, 21)]:
        h.set(*cell, slab="slab")
    h.finish()
    h.refs=[r for r in h.refs if not (r[0]=="AyStair" and r[2]==36.)]
    course={"AyStair":("AyStairWorn",lambda:bays.stair(worn=True)),
            "AyWallPlain0":("AyWallBraid",lambda:bays.wall(carved=True))}
    for name,x,y,z,t in list(h.refs):
        if name in course:
            h.refs.remove((name,x,y,z,t))
            h.put(*course[name],x,y,z,t)
    h.put("AyStairChoir",nave.steps,9.,36.,-9.)
    h.put("AyStairDetritus",nave.stair_detritus,9.,36.,-9.)
    h.put("AyHallScree",nave.scree,11.97,37.61,-7.5)
    h.put("AyNarthexArch",nave.bridge,9.,40.19,-3.685)
    for q in (-1,1):
        x=9+q*4.5
        h.put("AyArcadedEdge",nave.arcaded_edge,9+q*1.5,36.,-9.,q*math.pi/2)
        for j in (12,13,14):
            h.put("AyCopperWash"+str(j),lambda:nave.tide(seed=j),x,3*j,-7.5,q*math.pi/2)
        for y in (37.5,40.5):
            h.refs=[r for r in h.refs if not (r[0] in ("AyPierHalf","AyPierUpHalf") and r[1:3]==(x,y) and r[3]<-2.)]
            h.put("AyLotusPier",nave.fluted_pier,x,y,-7.5,q*math.pi/2)
            h.put("AyWelkPlait",nave.braid,x,y,-7.5,q*math.pi/2)
            h.put("AyLotusCrown",nave.lotus,x,y,-7.5,q*math.pi/2)
            h.light((x-q*.74,y+.046,-3.735),(.51,.73,1.),5,4.8,"the forked wall crystal")
    for q in (-1,1):
        h.put("AyWelkWall",W.lamp_wall,9+q*1.42,34.17,-5.78,q*math.pi/2)
        h.light((9+q*1.002,34.17,-5.44),(.93,.91,.79),69,6.5,"crystal over the lower stair")
    # The arcade behind the press holds the metal dies.
    h.refs=[r for r in h.refs if not (r[0]=="AyWallGrate0" and r[1:3]==(4.5,39.))]
    h.put("AyWallArch0",lambda:bays.wall("arch"),4.5,39.,-7.5,-math.pi/2)
    h.put("AyLapidaryAlcove",nave.alcove,4.712,39.,-7.5,-math.pi/2)
    h.put("AyDrumScatter",nave.scatter,12.07,38.,-7.5)
    # Keep sound stones beneath fittings without changing the lottery in other bays.
    h.bearing((3,21), (5,9), (1,9), (4,20), (4,21), (2,20), (4,6), (5,6), (1,7))
    for j in (14, 16, 17):
        x=6.45 if j==16 else 11.55
        h.put("AyWelkWall",W.lamp_wall,x,3*j+1.29,-5.19,math.pi)
        h.light((x, 3*j+1.04, -4.81), colour=(.23, .59, 1.), watts=19, radius=5.8, why="the flower of glass on the column")
    for i in (6, 9, 12):                                      # guard hall: four columns, one down
        for j in (20.0, 25.0):
            if i != 9:
                n = 3.4 if (i, j) == (12, 25.) else 0
                h.put(f"AyColumnHall{n}", lambda n=n: guard.column(7.5, .34, n), i, j, -6.)
    h.put("AyDrums4", guard.drums, 12.96, 24.8, -6., -1.55)
    h.put("AyGuardSpalls",guard.splinters,12.96,24.8,-6.,-1.55)
    for key,x,y,z,t in h.refs[:]:
        if key in ("AyPierOut","AyPierUpOut") and x in (7.5,10.5) and y in (16.5,28.5):
            # With the door flush, the hall sees a straight wall at each
            # jamb, not the three-quarter outside corner of an open stair.
            h.refs.remove((key,x,y,z,t))
            maker = bays.pier if key=="AyPierOut" else bays.pier_up
            h.put(key[:-3]+"Half",maker,x,y,z,0. if y==16.5 else math.pi)
        elif key=="AyWallDoor" and (x,y)==(9.,28.5):
            h.refs.remove((key,x,y,z,t))
            h.put("AyGuardStairDoor",guard.stair_door,x,y,z,t)
        elif key.startswith("AyWallBroken") and (x,y)==(16.5,21.):
            h.refs.remove((key,x,y,z,t))
            h.put("AyGuardBreach",lambda:guard.breach(int(key[-1])),x,y,z,t)
    # Stagger the stones to leave a clear aisle down the centre.
    # Six consecutive canopies, plus the return above the top step.
    for j in range(7):
        y=36.+3*j
        if j>=2:
            h.put("AyNaveFan",bloom.vault,9.,y,-2.48)
            h.put("AyFanPendant",bloom.palm,9.,y-1.5,-.51)
        else:
            for col in range(-2,3):
                for k in range(-1,2):
                    if col==1 and j==1 and k==-1:
                        h.put("AyBreach",nave.breach,9.+col,y+k,-2.16)
                    else:
                        h.put("AyPetalCoffer",bloom.relief,9.+col,y+k,-2.16,math.pi)
        if j:
            h.put("AyChoirLines",bloom.choir_lines,9,y,-7.5)
        for q in (-1,1):
            if j>=2:
                h.put("AyNaveFlower",lambda:bloom.shaft(5.02,.29),9+q*2.55,y+1.5,-7.5)
            h.put("AySideFan",lambda:bloom.vault(1.95,3.,1.39,wall=True),9+q*3.525,y,-2.48,math.pi if q<0 else 0.)
    for q in (-1,1):
        for y in (34.5,37.5,40.5):
            for span in (2.67,4.35):
                h.put("AyReturnBracket",bloom.corbel,9+q*span,y,-2.91)
        h.put("AyWitnessNiche",bloom.canopy,9+q*2.97,40.42,-7.5,math.pi)
        h.put("AyNaveFlower",lambda:bloom.shaft(5.02,.29),9+q*2.55,34.16,-7.5)
    h.light((10.08,38.12,-2.39),(.71,.83,.93),9.,2.18,"daylight from the broken coffer")
    h.thing("visor-seat","AyBench",W.bench,5.30,38.83,-7.5,-math.pi/2,
            role="seat",size=(1.6,.46,.44),top=(1.4,.40,.44),why="The lapidary waited here for the bronze to cool.",
            tried="The held benches are wooden.")
    h.goods("visor-seat",[sets.SILVER,sets.MOON,sets.SILVER],"Silver and moonstone to cast the pins.", "tools","some")
    h.put("AyHallStump",nave.stump,11.97,37.61,-7.5)
    h.put("AyHallDrums",nave.drums,12.91,37.41,-7.5,math.pi/2)
    for i, y in enumerate((38.5, 41.5, 44.5, 47.5, 50., 53.)):
        live = i == 5
        key = "AyOvalLive" if live else f"AyOvalSpent{i % 3}"
        h.thing(f"keystone-{i}", key, lambda: W.keystone(live, oval=True, chip=i % 3),
                (7.36,10.94,6.98,10.85,7.78,10.27)[i], y, -7.5, math.pi+.055*math.sin(i*2), role="dressing", size=(1.22, .96, 2.91),
                why="The last keystone still gives its power." if live else "The point snapped when the stone gave up its power.",
                tried="The held Welkynd holder has no pierced bronze frame or suspension pin.")
    h.light((10.27, 52.63, -5.53), (.038, .43, 1.), 294, 7.4, "the last keystone")
    h.bearing(*[(i,j) for i in (2,3,4) for j in range(12,19)])
    for q in (-1, 1):
        x = 9+q*2.97
        h.put("AyVigilHands",bloom.witness_hands,x,39.94,-7.5,math.pi)
        h.put("AyVigilHead",lambda:bloom.witness(upper=True),x,39.94,-7.5,math.pi)
        h.thing("procession-east" if q > 0 else "procession-west", "AyWitness"+("East" if q>0 else "West"), lambda:bloom.witness(hand=q), x, 39.94,-7.5, math.pi,
                role="dressing", size=(1.01,.89,4.36), why="A veiled witness on either side of the captive stones.",
                tried="The held statues have no sockets for the blue glass.")
        h.things[-1]["fittings"] = ["AyVigilHands", "AyVigilHead"]
        h.light((x, 38.63, -4.26), (.60,.82,1.), 26, 4.6, "welkynd in cupped hands")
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
    for i,(_,x,y,z,t) in enumerate([r for r in h.refs if r[0]=="AyCabinet" and 16<r[2]<29]):
        hand = (-1)**i
        h.put("AyGuardLocks"+("L" if hand<0 else "R"),lambda:guard.fittings(hand=hand),x,y,z,t)
    h.put("AyViseBed",bloom.press_wear,6.01,36.63,-7.5,.69)
    h.thing("stone-clamp","AyStoneVise",bloom.press,6.01,36.63,-7.5,.69,
            role="dressing",size=(1.28,.84,1.91),why="The screw holds a pendant while the pin is driven in.",
            tried="A smith's bench has no vertical screw.")
    h.things[-1]["fittings"] = ["AyViseBed"]
    h.thing("stone-oil","AyUrn",sets.urn,5.39,37.55,-7.5,role="store",size=(.7,.7,1.),
            why="Polishing oil for the bronze.",tried="The held barrel has no sealing lip.")
    # The two cups beside the upper flight are local lights. A full hall
    # radius would wash out the last stone and overlap eight emitters here.
    for light in h.lights:
        if light["fixture"] == "a crystal in its cup":
            light.update(radius=2.55, watts=38)
    for t in h.things:
        if t["key"] == "AyBearer" and "-bearer-" in t["id"]:
            x, y, z = t["at"]
            a = t["turn"]
            h.light((x-.4*math.sin(a), y+.4*math.cos(a), z+1.4), watts=18, radius=1.7,
                    why="stone in the bearer's hands")
    for zone, wall, reason in [
        ("turn","w","The crystal bracket lights the inside of the turn above the descending tread."),
        ("landing","s","The lamp over the fallen press marks the fork for the singers."),
        ("tomb","e","The Enchanter needs clear reach above the work surface under the crystal bracket.")]:
        h.free.append(dict(id=zone+"-lamp", at="zone:"+zone, wall=wall, why=reason))
    h.free += [dict(id="nave", at="zone:keystones", why="the way between the keystones is left as they left it"), dict(id="muster", at="zone:guard", why="the knights stood here in ranks")]
    # The border flags remain dry where the columns shelter them. The
    # polished centre catches the blue of the one stone that still burns.
    for key,x,y,z,a in h.refs[:]:
        if key.startswith("AyFloorSlab") and x==9 and 39<=y<=54 and z==-7.5:
            h.refs.remove((key,x,y,z,a))
            seed=int(y//3)%3
            h.put(f"AyChoirPaving{seed}",lambda:W.choir_paving(seed),x,y,z)
    # Water follows the outer stair and the two end chambers.
    for index,(key,x,y,z,t) in enumerate(h.refs[:]):
        if 28.5 < y < 58.5:
            continue
        seed = (round(x/1.5)+round(y/1.5)+round(z/1.5))%3
        if key.startswith("AyPier"):
            upper = key.startswith("AyPierUp")
            arc = key[8 if upper else 6:].lower()
            make = lambda arc=arc,seed=seed,upper=upper: guard.pier(arc,seed,upper)
        elif key.startswith("AyWallPlain") or key in ("AyWallBraid","AyStripTop","AyStripMid"):
            make = lambda key=key,seed=seed: guard.lining(key,seed)
        else:
            continue
        h.put(f"AyWet{key[2:]}_{seed}",make,x,y,z,t)
        h.refs[index] = h.refs.pop()
    return reach_ay.fit(h)


VIEWS = dict(outside={"from the fens": ((-18, -14, 18.9), (1, 1, 7.4), 21), "from the top row": ((-10.46, 8.41, 9.64), (1., -.92, 6.4), 24), "from the stage": ((-2.5, -5.2, Z+1.65), (3, 9, Z+2.6), 18), "at the broken door": ((6.41, -2.7, Z+1.95), (7.34, -9.4, Z+1.74), 20), "from behind": ((18, 14, 10.7), (-4, 0, 8.5), 22)},
             inside={"before the witnesses": ((8.46,35.13,-6.28),(5.91,37.90,-5.72),18),
                     "down the stair": ((0, .6, 1.65), (0, 9, -1.6), 16), "in the guard hall": ((9., 18.2, -4.35), (13.8, 26.1, -4.3), 19), "among the keystones": ((8.71, 34.03, -6.47), (9.25, 42.6, -4.96), 14.9), "at the tomb": ((9., 59.5, -4.35), (8., 63.1, -4.9), 15)})
CLOSE = {"inside":{"across the break": ((10.3,35.56,-6.04),(12.25,37.56,-6.54),28),"at the fallen pier": ((10.88,35.95,-6.19),(9.74,40.6,-5.87),16)}}
HOUR = "morning"
EXPOSURE = dict(outside=-.32, inside=.86)
CLOSE["outside"] = {
    "at the socket": ((-2.47,3.88,Z+1.43),(.18,-.22,Z+1.71),24),
    "under the roots": ((5.13,-1.8,Z+1.46),(11.59,1.85,Z+2.29),24),
    "at the bronze": ((-4.19,-3.39,Z+2.18),(-1.66,-8.3,Z+3.46),18),
}
CLOSE["outside"]["along the seats"] = ((-2.,10.15,Z+2.69),(2.3,10.86,Z+1.81),23)

CLOSE["inside"].update({
    "at the vise": ((7.68,34.91,-6.12),(5.99,36.68,-6.56),22),
    "hands of the witness": ((11.48,37.63,-4.13),(11.97,39.72,-4.12),22),
})
CLOSE["inside"]["at the last stone"] = ((9.02,51.01,-6.05),(10.27,53.,-5.78),24)

CLOSE["outside"]["in the fork"] = ((6.84,3.65,Z+1.76),(10.4,1.86,Z+2.06),26)
CLOSE["inside"]["under the vault"] = ((9.2,37.77,-5.03),(7.04,40.46,-3.61),19)
CLOSE["outside"]["inside the throat"] = ((7.64,-6.61,Z+1.59),(7.36,-10.1,Z+1.88),17)
CLOSE["outside"]["behind the quill"] = ((2.76,-2.27,Z+1.61),(-.25,.26,Z+1.62),21)
CLOSE["inside"]["below the breach"] = ((9.72,35.44,-5.71),(10.,38.,-2.4),25)
CLOSE["inside"]["ascending the stair"] = ((9.47,35.21,-7.19),(9.15,37.84,-7.63),22)
CLOSE["outside"]["at the crown"] = ((10.54,2.94,Z+3.32),(13.29,1.29,Z+4.37),23)
CLOSE["inside"]["on the scree"] = ((10.28,35.61,-6.56),(12.06,37.55,-7.24),27)
CLOSE["inside"]["above the break"] = ((10.49,36.19,-5.08),(11.97,37.61,-5.89),25)
CLOSE["outside"]["at the pier foot"] = ((-4.72,-4.2,Z+1.28),(-2.69,-8.07,Z+.81),25)
CLOSE["inside"]["the split yoke"] = ((7.15,35.53,-5.97),(6.02,36.62,-6.07),33)
CLOSE["inside"]["in the empty ring"] = ((8.06,36.44,-5.79),(7.36,38.5,-5.66),34)
