"""The house in the arches: a family of Gideon's frontier has walled up three arches of an elven causeway with brick, oak and plaster, and set a long tiled loft on top of the road."""
import math

import ground
import works_ay as W
from halls import Halls, Place
from lite import craft, wares, works
from stock import BRONZE, F, PANE, W as OAK

G = .75
TOP = G+5.83                                                # the old road's level


def outside():
    import arches_ay as A
    import reach_ay
    P = Place("Arches")
    base = G+.28
    for i in range(5):
        x = -12.6+6.3*i
        P.put("AyRoadSpan",A.bridge,x,0,base)
        P.put("AyRoadBand",A.arch,x,-2.8,base)
    for i in range(6):
        x = -15.75+6.3*i
        P.put("AyRoadPier",A.pier,x,-2.8,base)
        P.put("AyRoadFoot",A.footing,x,0,base)
    P.put("AyRubble14",lambda: W.rubble(2.4,22,14,big=.95),16.8,.4,G-.2)
    for i,x in enumerate((-6.3,0,6.3)):
        P.put(f"AyFrontBay{i}",lambda i=i: A.front(i==1,i),x,-2.65,base)
        P.put(f"AyRearBay{i}",lambda i=i: W.infill("window" if i==1 else "plain",seed=5+i),x,2.65,base,math.pi)
        P.put("AyWallShoe",lambda: A.footing(5.2,5.3),x,0,base+.16)
    P.put("AyOakLeaf",A.oak_leaf,0,-2.53,base,math.pi)
    P.put("AyLoft",A.loft,0,0,TOP)
    P.put("AyLoftRoof",A.roof,0,0,TOP)
    P.put("AyLoftShutters",A.upper,0,-2.75,TOP)
    for i in range(2):
        P.put(f"AyLoftTiles{i}",lambda i=i: A.edge(i),0,(-1 if i==0 else 1)*3.3,TOP+2.35,i*math.pi)
    P.put("AyChimney",A.chimney,5.,1.72,G)
    P.put("AyLoftStair",A.stair,11.68,-2.8,G)
    P.put("AyOakLeaf",A.oak_leaf,9.62,0,TOP,-math.pi/2)
    P.put("AyPorchSteps",A.apron,0,-2.38,G)
    P.put("AyTiledPorch",A.porch,0,-2.65,base)
    m,f = wares.lantern("box","bracket",BRONZE,wares_glass(),F,OAK)
    craft.member(m,(0,.063,-.36),(0,.063,.15),.15,.13,OAK,"beam1",up=(0,-1,0))
    for i,x in enumerate((-1.02,1.02)):
        at = (x,-2.73,base+2.26)
        P.put("AyHouseLamp",lambda: m,*at)
        P.fires += [dict(r,kind="lantern") for r in lamp_rows(f,f"door-lamp-{i}",at,0.)]
    P.fires.append(dict(id="smoke",kind="smoke",at=[5.26,1.72,G+10.65],light=False,why="the hearth's smoke",fixture="AyChimney"))
    for i,(x,y,w,d) in enumerate(((-1.24,-10.65,2.48,5.42),(-1.24,-15.9,2.48,5.2),(-9.12,-6.21,7.84,1.94),
                                 (1.26,-10.76,9.04,1.52),(9.41,-13.51,3.58,1.42))):
        P.put(f"AyYardWay{i}",lambda i=i,w=w,d=d: A.lane(w,d,i),x,y,G)
    P.put("AyCreekWay",A.bend,-6.19,-15.91,G,-.47)
    P.put("AyQuayWay",lambda: A.lane(2.1,5.69,77),-9.16,-11.94,G)
    import river_ay
    river_ay.yard(P,5.65,-7.05,G)
    P.put("AyCreekJetty",lambda: works.jetty([(0,0),(-5.8,0)],1.7,OAK,F,z=G,foot=-2.2,start=True),-9.,-5.2)
    P.put("AyPunt",lambda: works.boat(4.4,1.15,.46,OAK,"smooth",F),-13.41,-8.5,.02,1.53)
    P.put("AyPuntLine",A.mooring,-13.32,-6.28)
    P.put("AyClothesLine",A.washing,-2.2,4.44,G)
    for i,x in enumerate((-12.6,-6.3,0,6.3)):
        P.put(f"AyRoadMoss{i%2}",lambda i=i: A.verge(i%2),x,-2.94,TOP-.08)
        P.put(f"AyRoadRoots{i%2}",lambda i=i: W.drape(5,i%2,(.66,1.88),2.97),x,-2.98,TOP-.18)
    A.banks(P,ground.sampler("arches"))
    A.riverside(P,ground.sampler("arches"))
    P.zones.append(dict(zone="yard", lo=[2.8, -9.2, G+.045], hi=[10.4, -3., G+2.6]))
    P.doors.append(dict(slot="ayleid/arches", base="AyOakLeaf", at=[0,-2.53,base], turn=math.pi, to="ArchHouse", says="into the house in the arches"))
    P.doors.append(dict(slot="ayleid/arches/loft", base="AyOakLeaf", at=[9.62,0,TOP], turn=-math.pi/2, to="ArchHouse", says="into the loft"))
    # Paired panes share the pool below the eaves. The two lanterns at the
    # entrance have their own flames, which also count against local reach.
    for i,(x,y,z,r) in enumerate(((-4.,-4.5,TOP+1.31,4.37),(4.,-4.5,TOP+1.31,4.37),
                                 (-6.3,-3.06,base+1.88,2.39),(6.3,-3.06,base+1.88,2.39),
                                 (0.,3.,base+1.98,2.1))):
        P.light((x,y,z),(1.,.53,.21),83 if i<2 else 33,r,"light through leaded glass",id=f"arch-pane-{i}")
    return reach_ay.fit(P,outdoor=True)


def wares_glass():
    """The lamps' panes from the house's own window sheet."""
    return craft.Stock(PANE, {"glass": (.05, .45), "pane": (.05, .45), "strap": (.05, .2)}, 1.)


def lamp_rows(f, id, at, yaw):
    return wares.burn(f, id, at, yaw, fixture="AyHouseLamp")


def vault_bay():
    """Access from the east span into the hall beneath the road."""
    import arches_ay as A
    import underroad_ay as U
    h = Halls("ArchHouse", seed=3)
    U.rooms(h)
    for suffix,x,y,z,t,says in (("",0,-2.55,0,0,"out to the yard"),("/loft",9.38,0,5.55,math.pi/2,"out to the gallery")):
        h.put("AyOakLeaf",A.oak_leaf,x,y,z,t)
        h.doors.append(dict(slot=f"ayleid/arches{suffix}/in",base="AyOakLeaf",at=[x,y,z],turn=t,to="outside",says=says))
    C = Halls("cellar", mix=dict(plain=4, arch=4, niche=2), seed=6)
    C.stair(0,0,"s",-1.5).stair(0,1,"s",-3.)
    C.hall(0,2,1,1,-3.)
    C.room(-1,3,3,3,-3.,name="cellar",ceil="coffer")
    C.open((0,2),(0,3),"wide")
    C.wall((0,0),"s",None)
    C.wall((-1,4),"w","niche")
    C.wall((1,4),"e","niche")
    C.wall((0,5),"n","grate")
    C.lamp((-1,3),"s")
    C.lamp((1,5),"e")
    C.lamp((0,1),"w",z=3.1,watts=80.)
    h.add(C.finish(),(8.05,4.05,0.))
    h.kind="home"
    return h


def inside():
    import underroad_ay as U
    h=vault_bay()
    for room,x,y,z in (("common",0,0,0),("kitchen",-6.3,0,0),("store",8.32,0,0),
                       ("family",-6.2,0,5.55),("landing",-1.12,0,5.55),("lodgers",1.56,0,5.55),
                       ("cellar",8.05,16.05,-3)):
        U.furnish(h,room,x,y,z)
    return U.lights(h,wares_glass())


VIEWS = dict(outside={
    "from the yard": ((-5.47,-17.52,2.43),(-1.65,-1.,4.),21),
    "from the creek": ((-14.08,-5.2,2.39),(-4.2,-1.4,3.97),18),
    "at the door": ((-3.14,-9.56,2.38),(0,-2.6,2.55),22),
    "at the yard fire": ((2.38,-10.64,2.4),(7.26,-5.55,1.83),20),
    "from the stair": ((11.68,-4.46,7.47),(3.54,-6.24,2.05),19)},
             inside={"the common room": ((1.13,-2.29,1.49),(-1.51,.38,1.11),14),
                     "the kitchen": ((-3.61,-.83,1.6),(-6.74,.87,1.13),16),
                     "the stair": ((8.67,-2.15,1.63),(5.79,1.09,2.32),13),
                     "the loft": ((-.08,1.47,7.1),(-7,-.68,6.81),15),
                     "the beds to let": ((-.52,-1.35,7.07),(2.4,.77,6.53),14),
                     "the elves' cellar": ((9.57,12.24,-1.35),(5.47,18.76,-1.92),16)})
HOUR = "dawn"
EXPOSURE = dict(outside=.5, inside=1.08)
