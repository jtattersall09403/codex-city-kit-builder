"""The library that its own books burst: half a white dome on a reed island with a hillside of books against it, tunnels down through what is pressed below, and a dead king's halls behind them."""
import math

import numpy as np

import ground
import bays
import sets
import works_ay as W
import library_ay as L
from library_ay import book_door
from halls import Halls, Place

G = .95                                                     # the island's top


def reading(P, G):
    P.add(sets.reading(), at=(0, 0, G+5.))


def heap(x, y):
    """Compressed floor, slide and side cut. Heights are relative to G."""
    def ease(t):
        t = min(max(0.,t),1.)
        return t*t*(3.-2.*t)

    if y >= 0.:
        return 5.*(1.-ease((math.hypot(x,y)-8.18)/.54))
    front = ease(1.+y/16.75)
    width = 8.18-.23*y
    fade = 1.-ease((abs(x)-width)/(.54-.22*y))
    shoulder = ease(abs(x-L.trail(y))/1.43)
    wave = .23+.086*math.sin(2.23*x-y)+.13*math.cos(.85*y+.51*x)
    level = 5.*front+wave*shoulder*math.sin(math.pi*front)
    side, out = L.passage(x,y)
    # The channel is a little wider than the doorway so that even the
    # corners of the adjacent facets stay below the entrance threshold.
    cut = ease((abs(side)-1.39)/1.32)
    return level*fade*(1.-ease((out+1.32)/1.06)*(1.-cut))


def outside():
    P = Place("Library")
    P.put("AyHalfDome",L.shell,0,0,G)
    deck,grid = L.slope(heap)
    P.put("AyBookSlope",lambda: deck,0,0,G)
    for side in (-1,1):
        P.put("AySlideEast" if side>0 else "AySlideWest",lambda side=side: L.bindings(grid,side),0,0,G)
    for i in range(3):
        P.put(f"AySleepingSpines{i}",lambda i=i: L.spill(grid,-15.4+4*i,-11.4+4*i,i),0,0,G)
    for i,a in enumerate((.35,.95,math.pi/2,2.2,2.8)):
        x,y = 7.*math.cos(a),7.*math.sin(a)
        P.put("AyShelfCrown",L.crown,x,y,G+5.,a+math.pi/2)
        if i != 2:
            P.put(f"AyHighStacks{i}",lambda i=i: L.stack(seed=i),x,y,G+5.,a+math.pi/2)
    # Stray volumes at the two shoulders and the foot of the slide.
    P.shelf_tops = []
    for i,(y,side,item) in enumerate([(-13.,1,"Skyrim.esm:108160"),(-9.,-1,sets.BOOK),(-4.,1,"Skyrim.esm:0FF7D1")]):
        x = L.trail(y)+1.36*side
        z = G+L.height_at(grid,x,y)-.185
        key = f"shelf-slide-{i}"
        P.put("AyShelfEnd",L.shelf_end,x,y,z)
        P.shelf_tops.append(dict(id=key,role="top",position=[x,y,z,0.],
                                 extent=[.64,.5,.56],top=.56,built=True))
        P.goods(key,[item],"A salvageable leaf or volume on the exposed stone.","papers","few")
    reading(P,G)
    P.stands = {"reading": (0., 1., G+5.)}
    P.put("AyBrokenShoulder",L.return_wall,0,0,G)
    for i,(x,y,w,t) in enumerate(((-5.66,-4.42,2.18,.21),(-7.39,-7.27,1.53,1.03),
                                  (-4.01,-10.4,.735,-.16),(-8.91,-1.34,1.48,.7))):
        P.put(f"AyShellFall{i}",lambda i=i,w=w: L.shell_shard(w,i),x,y,
              G+L.height_at(grid,x,y)-.19,t)
    turn = math.pi-.55
    P.put("AyPaperGate",L.throat,7.1,-8.,G,turn)
    P.put("AyBookDoor",book_door,7.1,-8.,G+.02,turn)
    P.doors.append(dict(slot="ayleid/library",base="AyBookDoor",at=[7.1,-8.,G],turn=turn,
                        to="BookTunnels",says="into the tunnels"))
    soil = ground.sampler("library")

    # Remains of an outlying walk. The western break is low enough to
    # read the silhouette of the shell behind it from the island shore.
    for i,(x,y,h,t) in enumerate(((-11.6,1.4,3.1,.4),(-12.8,-5.3,1.65,1.3),
                                  (12.2,1.5,3.3,2.2),(-10.4,5.2,1.4,3.),(11.4,7.4,0.,.1))):
        P.put(f"AyLibraryColumn{i}",lambda h=h,i=i: W.column(5.6,.36,h,i,.5 if i==0 else 0),
              x,y,soil(x,y)-.11,t)
    for i,a in enumerate((.054,.86,1.98,3.01)):
        P.put(f"AyLibraryRoot{i}",lambda i=i: W.drape(5,i,(2.6,6.5),.85),
              8.66*math.cos(a),8.66*math.sin(a),G+6.64,a+math.pi/2)
    P.put("AyPages",lambda: L.pages(soil,grid),0,0,0)
    P.put("AyDrums3",lambda: W.drums(3,.33),10.2,-13.5,soil(10.2,-13.5)-.08,-.5)
    P.put("AyRubble11",lambda: W.rubble(2.7,16,11,big=.83),-11.5,-.2,soil(-11.5,-.2)-.09)

    g = bays.rng("library-planting")
    def plant(key,kind,x,y,h,w):
        x,y = round(x,2),round(y,2)
        z = soil(x,y)
        if z < .026 or math.hypot(x,y)<9.6:
            return
        if y < -6 and abs(x)<2.85 or abs(x-7.1)<2.8 and -13.<y< -6.:
            return
        if y< -8 and abs(x-5.7-.54*(y+10.4))<1.7:
            return
        if y < -7. and h>2.3 and abs(x)<23.:
            return
        if L.height_at(grid,x,y)>.025:
            return
        P.plants.append(dict(id=key,kind=kind,at=[x,y,round(z,3)],tall=round(h,2),wide=w))

    # Ferns root between wet courses on the low banks. Use the actual
    # facet height, below the protruding bindings and clear of the path.
    for i in range(52):
        y = g.uniform(-15.6,-6.4)
        x = L.trail(y)+(-1 if i%2 else 1)*g.uniform(1.62,5.5)
        side,out = L.passage(x,y)
        if abs(side)<2.45 and out> -1.9:
            continue
        h = L.height_at(grid,x,y)
        if h < .055:
            continue
        P.plants.append(dict(id=f"slide-{i}",kind="fern",at=[x,y,G+h],
                             tall=round(g.uniform(.51,.91),2),wide=1.36,
                             fixture="joint",why="Wet silt between the pressed ledgers catches spores."))
    for i in range(355):
        a,r = g.uniform(.05,math.pi),g.uniform(24.,53.)
        x,y = r*math.cos(a),r*math.sin(a)
        kind,h,w = (("tree",12.6,8.),("slim",10.,5.),("banana",8.,4.),
                    ("tree",11.,7.),("tallpalm",16.,11.))[i%5]
        plant(f"grove-{i}",kind,x,y,h*g.uniform(.74,1.),w)
    for i in range(300):
        a,r = g.uniform(0.,math.tau),g.uniform(10.,23.)
        kind,h,w = (("fern",.58,1.1),("leafy",1.17,1.),("shrub",1.43,1.27))[i%3]
        plant(f"reed-{i}",kind,r*math.cos(a),r*math.sin(a),h,w)
    return P


def inside():
    import deposits_ay as D
    import reach_ay
    h = Halls("BookTunnels", mix=dict(plain=3, arch=4, niche=1, begun=.001), seed=5, ceilings=dict(coffer=10, broken=.4))
    pi = math.pi
    # Each run finishes on the level landing before the next stratum.
    for i,(y,z,d,dz,layer,branch) in enumerate((
            (-27.,5.,2.5,0.,"books",0),(-24.5,5.,2.5,0.,"books",0),
            (-22.,5.,2.1,.9,"books",0),(-19.9,4.1,2.8,0.,"books",-1),
            (-17.1,4.1,3.1,1.35,"rolls",0),(-14.,2.75,3.1,1.35,"rolls",0),
            (-10.9,1.4,2.8,0.,"rolls",1),(-8.1,1.4,3.2,1.4,"clay",0),(-4.9,0.,2.9,0.,"clay",0))):
        for word,part in D.members(d,dz,layer,i,branch).items():
            h.put(f"AyDeposit{i}{word}",lambda part=part:part,0,y,z)
    h.put("AyTombSill",D.sill,0,-2.)
    h.put("AyGateLily",D.lintel_gem,0,-2.,0.,pi)
    h.light((0,-2.36,3.13),(.32,.8,1.),74,5.2,"crystal over the tomb gate")
    h.put("AyUnderSlide",lambda:D.wall(2.8,3.6),-1.4,-27.,5.)
    h.put("AyBookDoor",book_door,0,-26.6,5.02)
    h.put("AyTuskDoor",lambda:W.tusk_arch(1.7,2.9,.42,.9,drop=False),0,-26.5,4.98)
    h.doors.append(dict(slot="ayleid/library/in",base="AyBookDoor",at=[0,-26.6,5.],turn=0.,to="outside",says="out to the reeds"))

    for s,y,z,layer,name in ((-1,-18.5,4.1,"books","old reading room"),(1,-9.5,1.4,"rolls","side burrow")):
        x = s*9.4
        tag = layer.title()
        h.zones.append(dict(zone=name,lo=[x-2.76,y-2.76,z],hi=[x+2.76,y+2.76,z+3.6]))
        h.put("AyReadingFloor",D.landing,x,y,z)
        for k in range(2):
            for word,part in D.members(2.5,0.,layer,7+k).items():
                h.put(f"AyArm{tag}{k}{word}",lambda part=part:part,s*(1.4+k*2.5),y,z,-s*pi/2)
        for a in (-1,1):
            h.put("AyReadingLintel",D.transom,s*(3.9+a*2.5),y-1.4*a*s,z+D.SPRING,a*s*pi/2)
        for k,(u,v,angle) in enumerate(((-3.,-3.,0.),(3.,3.,pi),(3.*s,-3.*s,s*pi/2))):
            for j in (0,1):
                h.put(f"AyEnd{tag}{k}{j}",lambda:D.wall(3.,3.6,layer,k+6*j),x+u+j*3*math.cos(angle),y+v+j*3*math.sin(angle),z,angle)
        for j in (-1,1):
            h.put("AyShort"+tag,lambda:D.wall(1.6,3.6,layer,7),x-s*3,y+s*(3. if j>0 else -1.4),z,-s*pi/2)

    # Two scholars left their lamps burning. Their pinched stacks carry a slate cap.
    for name,x,y,z in (("room",-10.46,-20.02,4.1),("burrow",9.,-11.48,1.4)):
        h.thing("stack-"+name,"AyPressedPier",D.stack,x,y,z,role="dressing",size=(.72,.52,.82),
                why="slate over a compressed stack for a reader's light",tried="held piles of loose books leave no bearing for slate")
        h.put("AySlateCandle",D.wax_socket,x,y,z+.82)
        h.fires.append(dict(id="lamp-"+name,kind="candle",at=[x,y,z+.897],light=True,fixture="built in"))
    for i,(x,y,t) in enumerate(((-9.4,-15.78,pi),(-12.15,-18.5,-pi/2))):
        h.thing(f"case-{i}","AyCabinet",W.cabinet,x,y,4.1,t,role="store",top=(1.5,.4,.62),size=(1.8,.55,2.1),
                why="a press uncovered by scholars, its lowest board still dry",tried="held shelves are timber")
        h.goods(f"case-{i}",[sets.BOOK,sets.NOTE if i else sets.CUP],"a spell tome kept above the wet flagstones","papers","few")
    h.thing("wall-slot","AyPressedPier",D.stack,.875,-23.35,5.,pi/2,top=(.64,.42,.82),size=(.72,.52,.82),
            why="a small shelf caught in the sliding wall",tried="held shelves have no compressed side")
    h.goods("wall-slot",[sets.BOOK],"the Adept Alteration tome half out of the wall, its blue cover still good","papers","few")
    for i,(a,w) in enumerate(((.34,"scrolls"),(.5,"soul gems"),(.66,"gold"))):
        h.held(f"brother-{i}","tied sack","store",dict(against="e",**{"in":"zone:side burrow"},along=a),
               "a brother's abandoned pack of "+w,owner="the three brothers",must=True)
    h.goods({"against":"n","in":"zone:side burrow","along":.73},[sets.NOTE,sets.GOLD,sets.AMETHYST],
            "the fallen scroll, gold and amethyst from the packs","stores","some","the three brothers",wide=1.8)
    h.goods({"against":"s","in":"zone:old reading room","along":.8},[sets.BOOK,"Skyrim.esm:04C3C6",sets.CANDLE],
            "the damp has spared one spell tome and the reader's pen","stores","some",wide=1.4)
    h.thing("reader","AyBench",W.bench,-8.42,-20.93,4.1,role="seat",size=(1.6,.46,.44),why="a seat for scholars",tried="timber seats rot under the slide")
    h.thing("lost-press","AyBookcase1",lambda:W.bookcase(1.8,2.7,1,.75),8.39,-6.84,1.4,pi,role="store",size=(1.8,.55,2.7),
            why="a press buried during the slide",tried="held bookshelves lack carved white columns")

    h.thing("buried-side","AyBookcase1",lambda:W.bookcase(1.8,2.7,1,.75),10.72,-12.2,1.4,0.,role="store",size=(1.8,.55,2.7),
            why="another buried shelf at the end of the gallery",tried="no held press fits this stone library")
    for i,(x,y,z,t) in enumerate(((-1.3,-22.42,6.52,-pi/2),(-1.3,-16.76,5.64,-pi/2),(-1.3,-13.81,4.26,-pi/2),
                                  (-1.3,-9.5,3.03,-pi/2),(1.3,-4.14,1.66,pi/2),(-4.75,-17.19,5.74,pi),
                                  (5.5,-10.8,3.07,0.),(-11.12,-15.61,6.05,pi),(12.31,-9.5,3.24,pi/2))):
        if i<3:
            h.put("AyAmberSocket",D.amber,x,y,z,t)
            h.light((x+.68,y,z+.27),(1.,.49,.16),49,5.5,"amber glow in the scholars' bronze fitting")
            continue
        h.put("AyWelkWall",W.lamp_wall,x,y,z,t)
        h.light((x-.52*math.sin(t),y+.52*math.cos(t),z+.26),(.58,.87,1.),24 if i<5 else 44,5.2,"welkynd over the compressed strata")
    h.light((0,-26.28,7.15),(1.,.61,.27),105,6.5,"day coming through the slatted door",True)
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
    h.bearing(*[(i,j) for i,j,f in h.cells])
    h.thing("throne", "AyThrone", W.throne, 0, 31.32, 0, math.pi, role="seat", size=(1.9, 1.7, 2.9), why="the Fenlord sits here", tried="held high seats are timber or Dunmer")
    h.light((0,31.35,2.51),(.38,.77,1.),10,5.2,"crystal in the Fenlord's throne")
    h.thing("fenlord", "AyCoffer", W.coffer, 0, 33.7, 0, math.pi, role="container", size=(1.2, .7, .75), why="glass arms and gold, behind his throne", tried="held ayleid reliquary: a record only")
    for q in (-1, 1):
        h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 10.5), h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 16.5), h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 28.5)
        h.thing(f"tomb-{q}", "AyTomb", W.tomb, q*3.25, 14.25 if q>0 else 13.5, 0, q*math.pi/2, role="container", size=(3.1, 1.75, 1.35), why="his captains", tried="the game's stone coffins are Nordic")
    for i, (x, y, t) in enumerate(((-3.6, 25., -math.pi/2), (3.6, 25.4, math.pi/2))):
        h.thing(f"seat-{i}", "AyBench", W.bench, x, y, 0, t, role="seat", size=(1.6, .46, .44), why="a place for a court that never came", tried="held benches are timber", top=(1.4, .4, .44) if i else None)
    h.goods("seat-1", ["Skyrim.esm:0319E3", "Skyrim.esm:063B45"], "a cup and one garnet, set out for a guest", "offerings", "few")
    h.put("AyRubble12", lambda: W.rubble(1.8, 20, 12, big=.7), 15.4, 14.6), h.put("AyRubble13", lambda: W.rubble(1.3, 12, 13, "AyDark", .6), 14.2, 10.)
    h.thing("block", "AyMasonBlock", D.mason_block, 11.4, 10.6, 0, .3, top=(1.1, .7, .8), size=(1.3, .85, .8), why="the block they are working: the drafted edge is half done", tried="held half-carved block is wood")
    h.goods("block", ["Journey to Baan Malur.esp:04EF1F", "Skyrim.esm:034CDD"], "a chisel, and the dust of the one who held it", "tools", "few")
    h.light((14.4, 12, 2.6), (.9, .95, 1.), 160, 7, "a crystal the masons work by"), h.put("AyClusterB", lambda: W.cluster(2, 1.2), 14.6, 12.6)
    for sign in (-1,1):
        for j in range(2):
            h.thing(f"burial-{sign}-{j}","AyUrn",sets.urn,sign*3.74,28.8+j*2.44,0,sign*pi/2,role="store",size=(.7,.7,1.),why="the remains of the Fenlord's court",tried="held clay urns have no carved white collars")
        h.thing(f"veil-{sign}","AyBearer",sets.bearer,sign*3.72,30.,0.,sign*pi/2,role="dressing",
                size=(1.04,.95,2.54),why="a veiled watcher over the ashes",tried="held mortuary statues depict the Nine")
        h.light((sign*3.08,30.,1.54),(.5,.81,1.),38,4.6,"a light cradled by the watcher")
    sets.dress(h, "finished hall", "books", .8,most=4), sets.dress(h, "last hall", "shrine", .9), sets.dress(h, "half-cut hall", "work", .6,most=1)
    h.free += [dict(id="nave", at="zone:finished hall", why="the way to the throne"), dict(id="cut", at="zone:half-cut hall", why="room for the masons to swing")]
    for i,(zone,side,why) in enumerate((("last hall","e","a bare wall behind the court's stone seat, opposite the veiled figure"),
                                         ("last hall","w","a bare wall behind the court's stone seat, opposite the offering stand"),
                                         ("old reading room","s","the dry bench beneath a hanging face of books"),
                                         ("side burrow","n","the spill from the packs lies under this cut"),
                                         ("side burrow","e","the three packs must be reachable"),
                                         ("side burrow","s","the stacks stop at the reader's light"))):
        h.free.append(dict(id=f"pressed-{i}",at="zone:"+zone,wall=side,why=why))
    return reach_ay.fit(h)


VIEWS = dict(outside={"the hillside of books": ((2.05,-18.75,2.46),(-.52,-3.4,5.83),19),
                      "up the path": ((1.4,-15.6,2.7),(0.,3.,6.6),18),
                      "the shelves that stand": ((-2.4,-1.6,G+6.7),(2.6,6.4,G+6.52),15),
                      "the tunnel mouth": ((3.6,-14.6,2.6),(7.6,-7.2,2.8),24)},
             inside={"through the books": ((-.34,-12.84,3.88),(.21,-3.85,1.34),17),
                     "the old reading room": ((-6.75,-19.72,5.75),(-10.35,-17.17,5.3),15),
                     "the packs": ((6.86,-10.18,3.05),(11.65,-9.42,2.38),17),
                     "the finished hall": ((.8,4.9,1.65),(-.6,18,1.7),15,-.88),
                     "the half-cut hall": ((7.9,13.6,1.7),(15.6,11,1.4),14,-.75),
                     "before the throne": ((2.89,29.34,1.65),(-.15,31.8,1.53),16,-1.37)})
HOUR = "dawn"
EXPOSURE = dict(outside=.39, inside=1.7)
