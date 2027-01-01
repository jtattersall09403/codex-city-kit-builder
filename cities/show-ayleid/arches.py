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
    for hand in (-1,1):
        P.put("AyNewPans"+("N" if hand>0 else "S"),lambda:A.repairs(hand),0,0,TOP)
    P.put("AyLoftShutters",A.upper,0,-2.75,TOP)
    for i in range(2):
        P.put(f"AyLoftTiles{i}",lambda i=i: A.edge(i),0,(-1 if i==0 else 1)*3.3,TOP+2.35,i*math.pi)
    P.put("AyChimney",A.chimney,5.,1.72,G)
    P.put("AyLoftStair",A.stair,11.68,-2.8,G)
    P.put("AyOakLeaf",A.oak_leaf,9.62,0,TOP,-math.pi/2)
    P.put("AyPorchSteps",A.apron,0,-2.38,G)
    P.put("AyTiledPorch",A.porch,0,-2.65,base)
    import porch_ay
    porch_ay.fit(P,base)
    porch_ay.footing(P,G)
    P.put("AyBootScrape",porch_ay.threshold,9.6,0,TOP)
    P.put("AyDoorBrake",lambda:porch_ay.greens([(.09,-1.94,-.006,.38),(.23,1.78,-.006,.31),(.37,1.99,-.006,.44),(.08,-2.43,-.006,.21)]),9.6,0,TOP)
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
    # Walk the margins with the grass on the left, leaving breaks
    # opposite the landing and the two approaches to the market.
    soil=ground.sampler("arches")
    for i,(a,b,rush) in enumerate((
            ((-6.84,-11.61),(-6.84,-6.28),.48),
            ((-1.42,-6.23),(-6.93,-6.23),.34),
            ((-1.26,-10.33),(-1.26,-7.28),.27),
            ((-6.08,-15.87),(-3.97,-11.53),.25),
            ((-3.97,-11.53),(-2.31,-8.13),.16),
            ((1.24,-5.37),(1.24,-10.44),.27),
            ((2.88,-9.13),(2.88,-5.09),.21),
            ((-7.08,-10.85),(-5.09,-10.85),.34))):
        P.put(f"AyPathWrack{i}",lambda i=i:porch_ay.wayside(a,b,soil,i,rush=rush),0,0)
    P.put("AyQuayWay",lambda: A.lane(2.1,5.69,77),-9.16,-11.94,G)
    import river_ay
    river_ay.yard(P,5.65,-7.05,G)
    P.put("AyCreekJetty",lambda: works.jetty([(0,0),(-5.8,0)],1.7,OAK,F,z=G,foot=-2.2,start=True),-9.,-5.2)
    P.put("AyPunt",lambda: works.boat(4.4,1.15,.46,OAK,"smooth",F),-13.41,-8.5,.02,1.53)
    P.put("AyPuntLine",A.mooring,-13.32,-6.28)
    import dock_ay
    dock_ay.fit(P)
    P.put("AyClothesLine",A.washing,-2.2,4.44,G)
    over,height = A.bays.CORNICE[-1]
    lip = (-2.8-over,TOP-.42+height)
    for i,x in enumerate((-12.6,-6.3,0,6.3)):
        P.put(f"AyRoadMoss{i}",lambda i=i: A.verge(i),x,*lip)
        P.put(f"AyRoadRoots{i}",lambda i=i: A.verge_roots(i),x,*lip)
    import arbor_ay
    arbor_ay.fit(P,base)
    A.banks(P,ground.sampler("arches"))
    A.riverside(P,ground.sampler("arches"))
    import spans_ay
    spans_ay.fit(P,base)
    P.zones.append(dict(zone="yard", lo=[2.8, -9.75, G+.045], hi=[10.4, -3., G+2.6]))
    P.doors.append(dict(slot="ayleid/arches", base="AyOakLeaf", at=[0,-2.53,base], turn=math.pi, to="ArchHouse", says="into the house in the arches"))
    P.doors.append(dict(slot="ayleid/arches/loft", base="AyOakLeaf", at=[9.62,0,TOP], turn=-math.pi/2, to="ArchHouse", says="into the loft"))
    # One pool at the porch serves the two wicks. The lit panes on
    # either face share their spill, and the cook fire lights the east bay.
    P.fires[0].update(light_at=[0.,-3.13,base+1.94])
    P.fires[1].update(light=False,why="Shares the pool between the porch wicks.")
    for side,at in (("creek",(-7.32,-3.95,TOP+1.44)),("back",(5.8,3.64,TOP+1.36))):
        P.light(at,(1.,.53,.21),108,6.2,"light through leaded glass",id="arch-pane-"+side)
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
    h.add(U.lay_cellar(C.finish()),(8.05,4.05,0.))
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
    "from the creek": ((-9.16,-12.76,2.39),(-12.91,-6.21,1.63),19),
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

# Follow the yard and both banks, then the three levels of the occupied arches.
CLOSE = dict(outside={
    "under the porch": ((.18,-5.63,2.16),(0,-2.68,2.38),18),
    "over the porch tiles": ((-.64,-8.31,6.38),(0,-3.52,4.66),23),
    "at the west shutters": ((-5.47,-7.34,3.12),(-6.36,-2.85,3.14),21),
    "at the spring": ((-10.48,-6.13,4.26),(-9.5,-2.99,4.23),21),
    "along the loft eaves": ((-5.31,-7.54,8.03),(-5.68,-2.98,7.82),24),
    "west gable": ((-16.36,-.83,9.14),(-9.81,0,9.23),20),
    "above the chimney": ((6.21,5.46,14.38),(4.88,1.43,10.94),22),
    "behind the loft": ((.44,5.56,7.31),(1.04,2.77,7.29),14),
    "at the washing line": ((.36,8.38,3.39),(0,3.91,2.42),20),
    "the rear infill": ((5.91,7.78,3.43),(6.14,2.76,3.59),16),
    "at the loft landing": ((14.96,-1.08,8.21),(9.68,0,8.02),22),
    "up the flight": ((11.72,-16.16,2.41),(11.68,-8.32,2.79),20),
    "at the broken road end": ((21.12,4.16,3.46),(16.06,.52,2.95),17),
    "under the mat": ((5.58,-9.87,2.34),(5.65,-7.04,1.44),19),
    "at the weighing bench": ((5.65,-6.26,2.48),(5.65,-3.65,1.63),21),
    "at the pot hook": ((9.54,-9.06,2.35),(8.97,-6.06,1.79),21),
    "beside the punt": ((-16.57,-8.16,2.35),(-13.49,-8.11,.63),19),
    "through the creek arch": ((-12.46,-6.97,1.68),(-12.71,-1.24,3.15),16),
    "on the creek bend": ((-5.84,-16.51,3.03),(-2.76,-11.91,.77),23),
}, inside={
    "at the fire irons": ((.42,-1.17,1.14),(.69,1.87,1.37),18),
    "the breakfast benches": ((-.44,.14,1.17),(-1.79,-1.48,.81),20),
    "the yard latch": ((.19,1.17,1.46),(-.07,-2.55,1.42),20),
    "through the high pier": ((-.58,-.48,1.59),(3.15,.06,1.7),20),
    "the kneading board": ((-6.92,-1.32,1.4),(-6.27,1.89,1.38),21),
    "the dish rails": ((-6.19,1.11,1.47),(-6.32,-2.55,1.23),19),
    "the kitchen arch": ((-7.06,.53,1.69),(-3.15,-.03,1.72),21),
    "the cellar threshold": ((7.57,-1.58,1.46),(8.03,2.55,1.59),22),
    "the store wall": ((6.92,-.25,1.38),(9.43,.02,1.18),16),
    "the upper flight": ((6.32,2.07,4.24),(6.41,-.95,5.31),17),
    "the gallery door": ((5.04,-.41,7.18),(9.38,.04,6.84),22),
    "the loft truss": ((-3.87,-.38,6.84),(.13,.13,8.56),22),
    "beneath the west light": ((-5.16,.19,7.09),(-8.62,-.02,6.57),20),
    "the cradle wall": ((-5.43,-1.32,7.01),(-5.55,2.53,6.67),20),
    "the wedding star": ((-5.33,1.38,6.94),(-5.49,-2.43,6.65),21),
    "the landing shelf": ((-1.21,-1.07,6.99),(-1.47,2.22,6.65),22),
    "the blanket chest": ((-.13,1.09,6.94),(.01,-2.38,6.61),18),
    "the stone descent": ((8.31,3.19,1.24),(7.76,7.92,-1.67),22),
    "the cellar arch": ((8.05,8.64,-1.43),(8.05,11.55,-.94),16),
    "the cheese press": ((7.53,16.47,-1.69),(4.51,15.38,-1.89),23),
    "the cellar grate": ((8.22,15.89,-1.39),(8.06,20.55,-1.14),19),
    "the east coffers": ((9.21,16.79,-1.29),(12.06,18.21,.32),21),
    "the cask wall": ((8.34,16.88,-1.47),(8.02,11.55,-1.19),20),
    "the east niche": ((8.03,15.75,-1.47),(12.55,16.03,-1.26),18)
})
