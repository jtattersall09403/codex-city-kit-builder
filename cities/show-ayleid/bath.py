"""The drowned bath-house: a brim-full white basin with its columns leaning in it, three arches of a causeway that a wood has walked out along, and flooded halls below with a dry ledge in each."""
import math

import ground
import bays
import sets
import works_ay as W
from halls import Halls, Place

Y0 = .5


def outside():
    import numpy as np
    import bath_ay as B
    import ward_ay as ward
    from stock import COVER

    P = Place("Bath")
    for i in range(24):
        k = i%3+1 if i in (1,4,5,8,11,14,15,17,19,22) else 0
        P.put(f"AyRimScale{k}", lambda k=k: B.coping(seed=k, weed=k>0), 0, 0, Y0, i*math.pi/12)
        if i in (1,4,5,8,11,14,15,17,19,22):
            v=i%5
            P.put(f"AyRimCress{v}",lambda:B.rim_mat(v),0,0,Y0,i*math.pi/12)
    n = 48
    P.water.append(dict(outline=[(12.3*math.cos(a), 12.3*math.sin(a)) for a in [i*math.tau/n for i in range(n)]], at=[0, 0, Y0+.80], what="the basin, brim-full"))
    # Stairs are inset into the lip, including the last wet step.
    q = math.sqrt(.5)
    P.put("AySteps1", B.flight, 0,-13.45,Y0)
    P.put("AySteps1", B.flight, 13.45*q,13.45*q,Y0,math.pi*.75)
    P.put("AyBathThreshold",B.threshold,0.,-15.37,Y0)
    P.put("AyBathWetSteps", lambda: W.steps(2.6,1.5,.25,.1875,False),0,-11.94,0.,math.pi)
    west_altar(P)
    P.put("AySpringMoss",B.offerings_bank,-15.12,0,Y0,-math.pi/2)
    g = bays.rng("bath")
    columns = [(-7.,5.,0.,1.6,.38),(-3.4,8.2,4.9,.8,.75),(1.8,8.6,0.,1.18,1.54),
               (6.4,5.4,0.,-2.13,.43),(8.4,-1.6,4.,.72,.96),(5.,-6.2,0.,-2.46,.1),
               (-3.4,-8.2,0.,1.95,.18),(-8.2,-3.4,0.,-1.72,1.24),(0.,1.2,3.55,.9,2.3),
               (2.6,-8.8,3.86,-.85,2.9),(-5.1,.42,4.64,1.2,.29)]
    for i,(x,y,h,lean,yaw) in enumerate(columns):
        height=(7.45,7.,6.73,8.04,7.,6.4,8.32,6.41,7.,7.,7.)[i]
        P.put(f"AyBathCollar{i}", lambda: B.water_collar(height,lean,h,i), x,y,-1.7,yaw)
        P.put(f"AyBathColumn{i}", lambda: B.lily(height,.36,h,lean,3.,i),
              x,y,-1.7,yaw)
    P.put("AyBathDrums3", lambda: B.fallen(3, .42, 6), 14.4, 6.6, .5, 1.1), P.put("AyBathDrums2", lambda: B.fallen(2, .42, 8), -9.4, -15.2, .5, .4)
    P.put("AySluice", W.sluice, 0, 15.2, Y0-.4, math.pi)
    B.porch(P,18.6*q,-18.6*q,.55,math.pi/4)
    P.put("AyHoodFlight", lambda: B.flight(2.4,.95),13.45*q,-13.45*q,.55,math.pi/4)
    for side in (-1,1):
        for i,(x,y,a) in enumerate(((0.,-13.45,0.),(13.45*q,13.45*q,math.pi*.75),(13.45*q,-13.45*q,math.pi/4))):
            w,h=(2.4,.95) if i==2 else (3.,1.)
            P.put(f"AyStairScreen{int(i==2)}{int(side>0)}",lambda:B.stair_screen(side,w,h),x,y,1.5-h,a)
            P.put(f"AyBathCheek{int(i==2)}{int(side>0)}",lambda:B.stair_wall(side,w,h),x,y,1.5-h,a)
    P.doors.append(dict(slot="ayleid/bath",base="AyLeaf",at=[16.9*q,-16.9*q,.55],
                        turn=math.pi/4,to="BathHalls",says="down to the bath halls"))

    soil = ground.sampler("bath")

    def dam(x,y):
        crest = 1.77*math.exp(-((x/2.48)**2+((y-15.73)/2.53)**2))
        torn = .114*math.sin(3*x-y)+.068*math.cos(1.73*x+2*y)
        return soil(x,y)-.42+crest+torn
    P.put("AySiltGate", lambda: ward.fan(-3.35,13.78,3.35,19.6,dam,4,flood=True),0,0)
    for j,(x,y) in enumerate(((-3.4,15.2),(-3.1,16.5),(-2.,17.9),(-.6,18.7),
                               (1.6,18.4),(3.,16.7),(3.24,15.4),(.04,17.22))):
        P.put(f"AyBankChips{j%4}", lambda j=j: ward.chips(j%4),x,y,max(soil(x,y),dam(x,y))-.04,j*.71)

    def plant(key,kind,x,y,tall,wide):
        x,y = round(x,2),round(y,2)
        z = soil(x,y)
        if z < .015 or (x>25 and -10.<y<13.):
            return
        if (y < -13 and -2.4 < x < 5.4) or abs(x-13)+abs(y+13)<5.:
            return
        if (abs(x)<4. and 13.5<y<22) or (x < -13 and x > -18 and abs(y)<3.4):
            return
        if x > 8 and y > 8 and y < 17 and abs(x-y)<3.4:
            return
        P.plants.append(dict(id=key,kind=kind,at=[x,y,round(z,3)],tall=round(tall,2),wide=wide))

    def stake(x,y,k,angle):
        P.put(f"AyWard{k}",lambda: ward.ward((2.32,2.15,1.83,2.42,1.65)[k],k!=4,k),
              x,y,soil(x,y),angle)

    for i in range(17):
        a = i*math.tau/17+.25
        r = 17.8+g.uniform(-1.,1.)
        x,y = r*math.cos(a),r*math.sin(a)
        if abs(x)<3.3 or (y< -7 and x>4) or (x < -13 and abs(y)<3.):
            continue
        stake(x,y,i%5,a+math.pi/2)
    stake(-2.23,-15.41,3,-.34)
    stake(2.56,-14.93,0,.32)
    for i in range(225):
        a,r = g.uniform(0,math.tau),g.uniform(14.1,22.)
        kind,h,w = (("fern",.52,.96),("fern",.87,1.25),("fern",.63,.88))[i%3]
        plant(f"sedge-{i}",kind,r*math.cos(a),r*math.sin(a),h,w)
    for i in range(575):
        a,r = g.uniform(0,math.tau),g.uniform(25.,58.)
        x,y = r*math.cos(a),r*math.sin(a)
        kind,h,w = (("tree",12.8,8.),("slim",11.,5.5),("banana",9.,5.),
                    ("tree",11.,7.),("tallpalm",17.,11.))[i%5]
        plant(f"fen-{i}",kind,x,y,g.uniform(.73,1.)*h,w)

    # The far bank fills the gap behind the sluice. Keep the space
    # below the bridge clear to read the three openings against the sky.
    for i in range(87):
        x, y = g.uniform(-24.,30.),g.uniform(32.,45.)
        kind,h,w = (("tree",12.8,8.),("banana",7.,4.),("slim",10.8,5.5),
                    ("tallpalm",15.,10.),("tree",10.,6.))[i%5]
        plant(f"north-{i}",kind,x,y,g.uniform(.77,1.)*h,w)

    for i in range(3):                                       # the causeway that lost its hall
        cx = 30+6.3*i
        key = f"AyBathCauseway{i}"
        P.put(key,lambda i=i: B.drowned_arch(seed=i),cx,6.,.35)
        P.put(f"AyWetParapet{i}",lambda:B.parapet(i),cx,6.,.35)
        P.put(f"AyArcadeLining{i}",lambda:B.intrados(i),cx,6.,.35)
        if i!=1:
            side=i-1
            P.put(f"AyBankEnd{i}",lambda:B.end_wall(i),cx+3.15*side,6.,.35,-side*math.pi/2)
        for side in (-1,1):
            k = (i+(side>0))%3
            P.put(f"AySpandrel{k}",lambda:B.splays(k),cx,6+side*2.05,.35,0 if side>0 else math.pi)
            P.put(f"AyFloodRoll{k}",lambda:B.arcade_face(k),cx,6+side*2.05,.35,0 if side>0 else math.pi)
            P.put(f"AyBankRoots{k}",lambda k=k: B.tangle(k),
                  cx,6+side*2.11,5.94,math.pi if side<0 else 0)
        # The actual vertices of the earthen tread set the root collars.
        turf = np.unique(P.PIECES[key].merged()[COVER][0].reshape(-1,3),axis=0)
        for j,(u,v,kind,h,w) in enumerate(((-2.3,-.3,"tree",11.,7.),(0.,.9,"tallpalm",14.,8.),
                                          (2.1,-.9,"tree",9.,6.),(-1.5,.9,"banana",6.8,3.6),
                                          (.83,-.3,"shrub",1.8,1.6),(-.69,-1.1,"fern",.88,1.6),
                                          (1.51,.32,"leafy",1.4,1.6))):
            loc = turf[np.linalg.norm(turf[:,:2]-(u,v),axis=1).argmin()]+(cx,6.,.35)
            P.plants.append(dict(id=f"wood-{i}-{j}",kind=kind,at=loc.round(4).tolist(),
                                 tall=round(h*g.uniform(.84,1.),2),wide=w))
    P.put("AyRubble10",lambda: W.rubble(2.6,18,10,big=.8),50.4,6,-1.36)
    return P


def west_altar(P):
    """The smooth front of the apron stays clear for hands reaching the stone."""
    import spring_ay
    z = Y0+1.
    P.put("AyAltarApron", spring_ay.apron, -15.12, 0, Y0, -math.pi/2)
    P.zones.append(dict(zone="spring",lo=[-16.99,-2.98,z],hi=[-13.25,2.98,z+5.]))
    P.thing("restore", "AySpringFlower", spring_ay.flower, -15.88, 0, z, -math.pi/2,
            role="light",size=(2.7,1.55,2.48),why="The great Welkynd stone restores magic at a touch.",
            tried="The loose stones have no matching opening in the flower.")
    P.light((-15.42,0,z+1.88), (.34,.81,1.), 265, 8, "great stone above the spring")
    P.thing("libation", "AyUrnBroken", lambda: sets.urn(1,True), -16.19,2.3,z,
            role="store",size=(.7,.7,1.),why="The libation jar split in a flood.",
            tried="The drain jars have the same raised glaze and carved foot.")
    P.thing("offering", "AyPlinthPlain", lambda: W.plinth(.7,.95), -16.19,-2.3,z,-math.pi/2,
            top=(.6,.6,.95),size=(.86,.86,.95),why="A hand-high stone takes a gift.",
            tried="The held pedestals carry Nordic carvings.")
    P.goods("offering", [sets.GARNET,sets.SILVER],
            "A red stone and a strip of silver, payment for a cure.","tools","few")
    P.free.append(dict(id="touch", at="zone:spring",why="Kneel on the front stones to reach the flower."))


LEVEL = -3.35


def inside():
    import bathhall_ay as B
    import reach_ay
    pi = math.pi
    h = Halls("BathHalls", mix=dict(plain=4, arch=4, niche=.8, broken=.5), seed=11, ceilings=dict(coffer=10, broken=.55))
    h.room(0, 0, 1, 1, name="stair head").stair(0, 1, "s", -1.5)
    h.stair(0, 2, "s", -3.)
    h.wall((0, 0), "s", "door")
    h.open((0, 2), (0, 3), "door")
    h.lamp((0, 0), "e", along=.75, watts=57.)

    def water(x, y, xx, yy, name):
        h.water.append(dict(outline=[(x, y), (xx, y), (xx, yy), (x, yy)], at=[0, 0, LEVEL], what=name))

    for i, j, n, name in ((0, 5, 5, "robing gallery"), (0, 10, 5, "warm hall ledge"), (6, 10, 3, "cold hall ledge"), (11, 10, 3, "sluice ledge")):
        x, y = i*3, j*3
        row = 3 if j == 5 else 12
        side = "s" if j == 5 else "n"
        angle = 0 if j == 5 else pi
        lip = 10.5 if j == 5 else 34.5
        h.room(i-n//2, j-1, n, 3, -7.5, 9.)
        h.room(i-n//2, row, n, 1, -3., 4.5, name=name)
        water(x-n*1.5, y-4.5, x+n*1.5, y+4.5, name.split()[0]+" pool")
        h.put("AyBathFlight", B.flight, x, lip, -3., angle)
        h.put("AyBathLanding", B.stair_lip,x,lip,-3.,angle)
        h.put("AyPoolFoundation",B.landing,x,lip,-3.,angle)
        for k in range(-n//2+1, n//2+1):
            if k:
                h.wall((i+k, row), side, ("AyLilyWall", B.lily_wall) if abs(k)==1 or (j==10 and k==2) else "plain")
                h.put(f"AyCrust{k%3}", lambda v=k%3:B.scallops(v), x+3*k, lip, -3., angle)
                h.put(f"AyFossilBand{k%3}",lambda v=k%3:B.crust_band(v),x+3*k,lip,LEVEL,angle)
                h.put(f"AyLimpetFrieze{k%3}",lambda v=k%3:B.limpet_frieze(v),x+3*k,lip,-3.,angle)
            if k and k<n//2:
                h.put("AyLedgeLily", B.ledge_lily, x+3*k+1.5, lip, -7.5)
                h.put("AyTideBase", B.water_base, x+3*k+1.5,lip,-7.5, k*.6)
                h.put("AyBathCurls",B.capital_collar,x+3*k+1.5,lip,-7.5,k*.6)
        if j==10:
            h.wall((i, row), "n", "plain")
            if i:
                h.put("AyWetPanel",B.wet_panel,x,37.5,-3.,pi)
            else:
                h.put("AyWarmCanopy",B.warm_canopy,x,37.5,-3.,pi)
        gx = i+(j==10 and i==0)
        gy = j+int(name.startswith("warm"))
        h.set(gx, gy, ceil="none")
        h.put("AyLightWheel", B.grille, gx*3, gy*3, 1.5, angle)
        h.put("AyWellTrails", B.well_growth, gx*3,gy*3,1.5,angle)
        tint = (1., .95, .54) if name.startswith("warm") else (.67, 1., .82)
        h.light((gx*3-.13, gy*3+.25, 3.36), tint, 2260, 10.6, "day through bronze leaves", True, 1.2)
        if name.startswith("warm"):
            h.light((3., 33.38, 1.22), (.89, 1., .5), 286, 6.7, "day reflected from the broken well")
    # Each high opening tapers into a three metre dive under the next ceiling.
    h.hall(0, 7, 1, 1, -9., 7.5).hall(0, 8, 1, 1, -9.)
    h.set(0, 8, ceil="coffer")
    h.put("AyBathMouth", B.throat, 0, 19.5, -7.5, pi)
    h.open((0, 8), (0, 9), "wide")
    h.put("AyLedge", bays.ledge, 0, 25.5, -9., pi)
    h.lamp((0, 7), "w", along=.51, z=5.5, watts=52.)
    water(-1.5, 19.5, 1.5, 25.5, "beneath the robing arch")
    for i, name in ((3, "warm"), (8, "cold")):
        h.hall(i, 10, 1, 1, -9., 7.5).hall(i+1, 10, 1, 1, -9.)
        h.put("AyBathMouth", B.throat, i*3-1.5, 30, -7.5, pi/2)
        h.open((i+1, 10), (i+2, 10), "wide")
        h.put("AyLedge", bays.ledge, i*3+4.5, 30, -9., pi/2)
        h.lamp((i, 10), "s", along=-.46, z=5.52, watts=62.)
        water(i*3-1.5, 28.5, i*3+4.5, 31.5, "beneath the "+name+" arch")
    h.wall((12, 10), "e", ("AySluiceBay", B.sluice_bay))
    for c, s in (((-2, 3), "w"), ((2, 3), "e"), ((-2, 12), "w"), ((2, 12), "e"), ((5, 12), "w"), ((7, 12), "e"), ((10, 12), "w"), ((12, 12), "e")):
        h.wall(c, s, "plain")
    h.lamp((-2, 3), "w", along=.85, watts=75.)
    h.lamp((7, 12), "e", along=.58, watts=60.)
    h.lamp((12, 12), "e", along=-.71, watts=54.)
    h.finish()
    for key,x,y,z,a in list(h.refs):
        if key.startswith("AyCeilCoffer") and z>1.4 and y>=30:
            h.put("AyCofferRose", B.coffer_rose,x,y,z,a)
        if key=="AyBathMouth":
            h.put("AyDiveFrame", B.dive_frame,x,y,z,a)
            h.put("AySecondOrder",B.inner_portal,x,y,z,a)
    for x,y,a in ((0.,22.44,pi),(10.44,30.,pi/2),(25.44,30.,pi/2)):
        h.put("AyPlungeSign",B.plunge_marker,x,y,-3.64,a)
        h.light((x-.34*math.sin(a),y+.34*math.cos(a),-3.05),
                (.17,.68,.85),9,3.7,"a blue point over the submerged lintel")
    for key,x,y,z,a in list(h.refs):
        if key=="AyPierUpOut" and z==-4.5:
            h.put("AySpringColony",lambda:B.spring_crust(True),x,y,LEVEL,a)
        if key=="AyPierHalf" and z==-7.5:
            h.put("AySideColony",B.spring_crust,x,y,LEVEL,a)
        if key=="AyPierHalf" and z==-3. and y>7.:
            h.put("AyGalleryCrown", B.gallery_crown, x,y,z,a)
            h.put("AyGalleryVolutes",B.folded_scrolls,x,y,z,a)
        if key=="AyTideBase":
            h.put("AyTideColony",B.tidal_colony,x,y,LEVEL,a)
            h.put("AyBathReef",B.reef,x,y,LEVEL,a)
    h.bearing(*[(i, j) for i, j, f in h.cells])
    h.put("AyLeaf", W.leaf, 0, -1.75, .02)
    h.doors.append(dict(slot="ayleid/bath/in", base="AyLeaf", at=[0, -1.75, 0.], turn=0., to="outside", says="up to the basin"))
    for k, (x, y, z) in enumerate(((-4, 13., -7.5), (4, 17., -7.5), (-.99, 21.45, -9.), (-4.4, 28, -7.5), (3, 32, -7.5),
                                (9.5, 30.97, -9.), (16, 28, -7.5), (20, 32, -7.5), (24.55, 29, -9.), (32, 28, -7.5), (35, 32, -7.5))):
        h.put(f"AyPoolCrystal{k%3}", lambda v=k%3: W.cluster(v, 1.3), x, y, z)
        h.light((x, y, z+.8), (.35, .89, .98), 195 if z==-9. else 115, 6.6, "crystal under the water")
    for k, (x, y, b, l) in enumerate(((-4.4, 15, 0, 0), (3.8, 15., 6.4, .7), (-4.35, 30.1, 0, 0), (4.5, 26.9, 4.3, -.4),
                                 (15.8, 32.7, 5.7, -.5), (34.9, 27, 0, 0))):
        h.put(f"AyBathPier{k}", lambda b=b, k=k, l=l: W.column(9., .35, b, k, l), x, y, -7.5, k)
    for k, (x, y) in enumerate(((-5., 18.), (5., 27.3), (15., 27.), (34., 33.))):
        h.put(f"AyBathFall{k}", lambda k=k:W.rubble(1.26, 13, k), x, y, -7.5)

    soap, wax = "ccBGSSSE037-Curios.esl:00081E", "ccBGSSSE037-Curios.esl:000827"
    shell = "King of the Murkmire.esp:0B7A9B"
    def place(id, word, x, y, why, items=(), turn=pi):
        key, make, _, role, top, size, tried = sets.PIECES[word]
        h.thing(id, key, make, x, y, -3., turn, role=role, top=top, size=size, why=why, tried=tried)
        if items:
            h.goods(id, list(items), why, "stores" if word=="press" else "household", "some")
        if word=="lamp":
            h.light((x, y, -1.37), (.61, .85, 1.), 65, 5.8, "welkynd stand")

    place("change", "seat", -5.85, 8.08, "sit down to unlace sandals", turn=0.)
    place("sandals", "bench", -2.9, 8.08, "a stiffened strap and tin cup left on a seat", (sets.STRAPS, sets.CUP), 0.)
    place("oil-press", "press", 7.31, 9.08, "oil beakers, hard soap and wax", (sets.BEAKER, soap, wax), pi/2)
    place("robes", "table", 3., 8.23, "unrolled linen and a basin for pins", (sets.LINEN, sets.BOWL, sets.GARNET), 0.)
    place("entry-jar", "urn", 5.63, 8.21, "fresh water for rinsing the feet", turn=0.)
    place("entry-lamp", "lamp", 5.76, 9.89, "the last light before the water", turn=0.)
    for x in (-6., -5.45):
        h.put("AyBathPeg", lambda:B.hook(False), x, 7.5, -1.31)
    # Reach through the blind arch to its recessed stone, keeping the cords clear of the lily.
    h.put("AyBathPegLily", lambda: B.hook(False, recess=.20), -3.17, 7.5, -1.31)

    place("slab", "table", -5.93, 36.7, "slab for rubbing down with linen, oil and soap", (sets.LINEN, sets.BOWL, soap))
    place("warm-press", "press", -3., 37.34, "the perfumer's shelf of shells, oil cups and wax", (sets.BEAKER, shell, wax))
    place("heat", "lamp", -4.43, 36.91, "a crystal over the slab")
    h.thing("ring-seat", "AyBathSeat", B.rest, 2.84, 36.93, -3., pi, role="seat", size=(1.6, .53, 1.08), why="sit below the hook while the oils dry", tried="held benches are timber")
    h.put("AyRingHook", lambda:B.hook(projection=B.EYE_PROJECTION), .977, 37.49, -1.5, pi)
    h.goods({"hung":"n","in":"zone:warm hall ledge","along":.56667,"height":1.67},
            ["Skyrim.esm:0877AB"],"The Bather’s Ring on its silver eye above the warm ledge. A single silver garnet ring to receive faster healing in the game plugin.",
            "clothes","few",wide=.32)
    h.thing("night-light", "AyWelkyndCup", B.cup, .977, 36.34, -3., pi, role="light", size=(.61, .61, .88), why="a low crystal picks out the Bather's Ring", tried="held standing lamps are tall iron")
    h.light((.62, 35.98, -2.18), (.22, .66, 1.), 17, 3.75, "welkynd in a flower cup")
    for k, (x, y, s) in enumerate(((6.48, 35.5, 1.23), (5.66, 35.19, .92), (5., 35.63, .69))):
        h.thing("oil-"+str(k), "AyBathOil"+str(k), lambda s=s, pattern=("spiral","lily","flute")[k]:B.oil_jar(s, pattern), x, y, -3., pi, role="dressing", size=(.86*s, .86*s, .8*s),
                why = "three graduated vessels for scenting the hot pool", tried="held clay urns lack silver lips")
    place("cool", "seat", 15., 36.96, "rest between immersions")
    place("cold-press", "press", 21., 37.32, "cups for cold water and a rinsing shell", (sets.CUP, shell, sets.BEAKER))
    place("cold-bowl", "bowl", 18.96, 36.75, "rinse the face after the plunge")
    place("cold-jar", "urn", 16.21, 36.77, "last stoppered vessel of cold water")
    place("shards", "shard", 21.71, 35.51, "a jar burst in a flood")
    place("mistress", "chest", 36., 36.88, "the bath-mistress's chest of oils, rings and elven silver")
    place("keeper", "seat", 30., 36.92, "the gate keeper's seat")
    place("valves", "table", 33., 36.72, "a last payment and the keeper's cup", (sets.SILVER, sets.MOON, sets.CUP, sets.GARNET))
    place("gate-jar", "urn", 34.8, 36.82, "silt washed up in the mistress's last jar")
    place("gate-lamp", "lamp", 30., 35.11, "the mark for a swimmer coming out by the gate")
    for zone in ("robing gallery", "warm hall ledge", "cold hall ledge", "sluice ledge"):
        h.free.append(dict(id=zone.split()[0], at="zone:"+zone, why="a swimmer hauls out here and needs the floor along the rim"))
    for side in ("w", "e"):
        h.free.append(dict(id="landing-"+side, at="zone:stair head", wall=side, why="the door opens onto the landing and the first descending step must remain in view"))
    B.mineral_line(h,LEVEL)
    return reach_ay.fit(h)


VIEWS = dict(outside={"over the basin": ((-6.62,-19.71,4.54),(-1.06,-1.72,2.41),14), "at the altar": ((-8.1, -9.85, 3.15), (-14.2, .6, 2.6), 26), "under the hood": ((6.8,-10.43,3.15),(12.7,-12.5,2.5),16), "the wood on arches": ((33, -7, 1.85), (36, 6, 5.), 19), "the silted gate": ((-7.5, 22.5, 2.2), (1.5, 14.5, 2.2), 26)},
             inside={"from the gallery": ((-3.25, 9.28, -1.35), (2.4, 10.97, -2.39), 15),
                     "across the warm hall": ((5.85,29.74,-2.94),(2.36,35.25,-1.26),15,-1.21),
                     "on the warm ledge": ((-1.22, 34.97, -1.42), (2.74, 36.98, -1.99), 19, -1.25),
                     "the cold bath": ((14.83, 27.29, -2.59), (18.45, 34., -2.16), 16),
                     "the sluice": ((30.64, 29.92, -2.74), (34., 35.5, -1.83), 17)})
HOUR = "dusk"
EXPOSURE = dict(outside=.4, inside=1.35)

CLOSE = dict(outside={
    "the-high-bank": ((-10.3,-19.8,4.44),(1.64,-3.46,2.33),17),
    "the-wet-ribs": ((28.43,-2.79,2.68),(31.42,4.,4.17),25),
    "through-the-reeds": ((-8.12,-16.96,3.62),(1.3,-2.9,2.49),15),
    "the-well-house": ((6.26,-6.51,4.87),(12.21,-12.33,3.82),27),
    "carved-waterline": ((3.93,-14.41,2.01),(3.51,-12.91,1.27),37),
    "over-the-scales": ((4.52,-15.12,1.87),(4.1,-12.74,1.32),35),
    "a-drowned-knee": ((-6.76,-10.,2.04),(-2.67,-8.22,1.79),37),
    "the-leaning-bud": ((-6.,-10.9,4.79),(-1.67,-7.92,6.34),41),
    "the-split-column": ((4.5,-11.3,3.71),(2.99,-8.95,2.01),34),
    "from-the-bank": ((-5.55,-21.87,4.66),(1.75,-2.66,2.35),17),
    "a-shell-over-stone": ((6.2,-9.,3.87),(13.1,-12.8,3.07),23),
    "beside-the-stairs": ((2.55,-17.22,1.77),(.52,-13.75,1.24),25),
    "the-rim-path": ((-5.26,-11.38,2.85),(4.82,-12.36,1.52),23),
    "the-magic-stone": ((-12.71,.51,3.),(-15.8,.05,2.75),30),
})
CLOSE["inside"]={
    "under-the-wheel": ((1.85,30.7,-2.84),(3.42,35.5,-1.07),14,-1.31),
    "from-the-flight": ((-1.03,31.07,-2.94),(3.36,35.15,-1.3),14,-1.24),
    "the-three-oils": ((2.4,32.3,-2.57),(5.21,35.7,-1.83),22),
    "the-silver-eye": ((1.24,36.44,-1.51),(.98,37.43,-1.62),49),
    "the-pool-order": ((-.81,30.18,-2.48),(3.6,33.4,.08),17),
    "from-the-east": ((6.62,30.55,-2.78),(2.51,35.46,-1.36),15,-1.2),
}
CLOSE["inside"].update({
    "from-the-shallows": ((6.17,31.56,-2.96),(2.54,35.19,-1.14),14,-1.38),
    "along-the-bench": ((6.75,32.9,-2.75),(2.81,36.35,-1.84),19),
    "the-ledge-at-water": ((5.85,29.74,-2.94),(2.36,35.25,-1.26),15,-1.21),
    "oil-and-silver": ((5.72,32.98,-2.26),(5.69,35.5,-2.52),29),
})
CLOSE["outside"].update({
    "drowned-flutes": ((-4.82,-10.35,2.24),(-2.66,-8.02,1.72),37),
    "under-a-rib": ((33.31,-2.,1.27),(35.71,6.1,3.53),24),
    "over-the-spring": ((-20.12,-12.31,4.82),(1.64,-2.21,2.83),18),
    "from-the-dry-stair": ((-10.48,-16.32,3.23),(.7,-2.89,2.63),15),
    "the-broken-pier": ((22.,1.31,2.31),(29.,6.,3.41),22),
})
CLOSE["outside"].update({
    "springing-stone": ((3.51,-15.17,1.48),(1.61,-14.51,1.22),31),
    "the-stair-joint": ((-.77,-14.52,1.64),(-1.67,-14.14,1.01),31),
    "the-hooded-stair": ((6.41,-8.23,3.66),(12.14,-11.76,2.61),20),
    "beneath-the-blades": ((-4.61,-11.18,5.23),(-1.63,-7.96,6.41),45),
    "trunk-over-water": ((31.,-1.17,2.65),(33.64,4.,5.97),24),
})
CLOSE["inside"].update({
    "the-arched-dive": ((2.98,31.78,-2.91),(7.49,30.,-2.06),23),
    "the-cold-current": ((4.82,29.7,-3.04),(7.61,30.,-2.83),25),
    "below-the-steps": ((1.55,30.32,-3.52),(-.21,33.92,-4.29),21),
    "at-the-tide": ((2.83,32.96,-2.92),(4.5,34.5,-3.03),33),
    "to-the-oils": ((1.33,31.95,-2.73),(4.76,35.83,-1.73),21),
})
CLOSE["inside"].update({
    "at-the-seat": ((2.14,35.23,-2.34),(2.97,36.81,-2.36),29),
    "the-blue-flower": ((.03,34.88,-2.18),(.93,36.35,-2.58),32),
    "over-the-ledge": ((1.18,32.53,-2.45),(3.22,34.04,1.34),23),
    "the-wheel": ((4.66,31.68,-2.42),(3.23,33.24,1.46),24),
    "carved-and-drowned": ((5.4,31.4,-2.83),(2.8,36.,-1.39),17),
})
CLOSE["outside"].update({
    "the-south-approach": ((-.72,-22.18,4.68),(1.62,-1.31,2.84),16),
    "from-the-sedges": ((-3.32,-20.31,4.03),(.75,-.79,2.78),15),
    "the-three-arches": ((-15.09,-13.64,4.16),(.09,-2.11,2.96),14),
    "the-spring-bank": ((-14.26,-16.22,4.2),(-.38,-1.66,2.76),14),
    "a-carved-rake": ((-3.1,-15.1,1.35),(-1.66,-14.24,1.26),33),
    "the-inner-return": ((.35,-15.1,1.6),(1.67,-14.3,1.18),31),
})
CLOSE["inside"].update({
    "the-bathers-seat": ((1.37,34.98,-1.93),(2.81,36.91,-2.37),31),
    "a-hall-of-water": ((.33,29.39,-2.89),(3.81,33.72,-1.38),15,-1.25),
    "the-immersion": ((1.21,30.07,-2.91),(3.9,34.1,-1.52),14,-1.1),
    "the-deep-well": ((-1.41,30.57,-2.93),(3.66,34.67,-1.28),16,-1.22),
    "the-dark-passage": ((5.48,30.46,-3.12),(7.42,29.93,-2.57),19),
    "the-wall-lilies": ((2.44,35.1,-1.6),(3.44,37.4,-.76),22),
    "the-foot-of-the-flight": ((.08,30.3,-3.97),(.34,33.3,-4.12),21),
})
CLOSE["outside"].update({
    "over-the-wet-stair": ((-6.62,-19.71,4.54),(-1.06,-1.72,2.41),14),
    "from-the-broken-reed": ((-9.24,-16.31,4.29),(-2.32,-2.17,2.53),13),
    "the-leaf-stair": ((-2.56,-17.63,1.95),(.34,-14.33,1.37),23),
    "on-the-inner-step": ((.35,-15.12,1.71),(1.62,-14.17,1.42),29),
    "the-rising-ribs": ((-3.33,-14.61,1.31),(-1.65,-14.32,1.46),31),
    "a-gift-of-silver": ((-11.58,-4.59,2.54),(-15.74,-1.14,2.33),24),
    "the-arch-through-stone": ((-14.91,-12.1,3.87),(-1.9,-1.54,2.39),13),
})
CLOSE["outside"].update({
    "the-western-shore": ((-19.88,-14.11,5.37),(-4.23,-1.16,2.47),17),
    "side-of-the-spring": ((-16.24,-13.76,4.52),(-4.07,-.45,2.74),14),
    "through-the-columns": ((-21.8,-9.6,4.31),(-3.6,.55,2.98),18),
    "from-the-old-path": ((-12.4,-16.63,4.07),(-3.46,-2.43,2.4),13),
})
CLOSE["inside"].update({
    "the-sunk-shelf": ((-.934,29.31,-3.81),(.27,32.43,-4.52),24),
    "from-underwater": ((1.84,29.68,-3.68),(.17,32.81,-4.18),23),
    "worked-silver": ((4.31,34.82,-2.31),(5.92,35.61,-2.61),30),
})
CLOSE["outside"].update({
    "beside-the-ring": ((-1.14,-16.94,3.17),(-.29,-1.87,2.72),14),
    "the-brim": ((-5.06,-15.3,3.36),(2.3,-1.8,2.74),14),
})
CLOSE["inside"].update({
    "the-silver-eye": ((.41,36.43,-1.44),(.825,37.42,-1.8),31),
    "the-pin": ((1.42,36.49,-1.47),(.823,37.41,-1.65),44),
})
CLOSE["inside"].update({
    "high-on-the-eye": ((.66,36.07,-1.12),(.88,37.49,-1.78),32),
    "by-the-last-step": ((5.65,29.28,-2.98),(.86,35.12,-1.33),14,-1.13),
    "look-down-the-arch": ((4.97,29.81,-3.05),(8.42,30.,-2.61),21),
})
CLOSE["inside"].update({
    "the-west-channel": ((-3.35,28.17,-2.92),(3.51,34.1,-1.38),15,-1.2),
    "over-the-third-step": ((-.82,29.67,-2.94),(4.33,33.4,-1.39),14,-1.21),
    "from-the-robing-arch": ((.18,26.24,-2.89),(3.79,33.86,-1.39),14,-1.19),
    "at-the-falling-light": ((3.71,32.13,-2.86),(2.98,36.,-1.61),14,-1.08),
})
CLOSE["inside"].update({
    "above-the-pin": ((.27,34.91,-1.15),(1.51,37.25,.87),38),
    "old-water": ((3.97,33.19,-2.97),(4.55,34.49,-3.1),32),
    "along-the-ribs": ((3.59,35.22,-1.55),(1.31,37.51,-.11),26),
})
CLOSE["inside"].update({
    "under-the-curl": ((2.79,35.06,-.17),(1.48,37.23,1.04),44),
    "across-the-ledge": ((-.92,29.83,-2.92),(3.67,34.24,-1.33),15,-1.12),
    "rolled-silver": ((5.87,33.31,-2.1),(5.76,35.61,-2.55),26),
})
