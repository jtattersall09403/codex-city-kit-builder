"""The empty barn and Saveri's bed over the calf pen."""
import math

from place import Room
import vs_farm as F
import vs_hide as H
import vs_home as V

P = math.pi
family = "the Vandrels"


def barn(s):
    r = Room("StoneBarn", "The stone barn", s, "store", family, "a dry floor for threshing, swept clean for the next crop",
             dict(who=family, before="the last harvest", use="store", open="locked", lock="key", gives=[]),
             ambient=(.31,.30,.26))
    r.put("BarnRoom", F.barn_room, big=True)
    # The worn floor carries both wheel beds to the doors. A narrow
    # rebated lip continues them beneath the moving leaf.
    r.put("BarnLip",F.barn_lip,0,-3.59)
    r.put("BarnWear",lambda:F.worn_floor(17),big=True)
    r.put("LanternShoe",F.bolt_trim,3.56,-2.13,-P/2,2.63)
    r.put("BarnTiles",F.ceiling,big=True)
    for i in range(4):
        a=-i*P/2
        x,y=3.58*math.sin(a),-3.58*math.cos(a)
        r.put(f"BarnDado{i}",lambda i=i:F.barn_dado(door=i==0,seed=372+i),x,y,a+P)
        r.put(f"BarnShoe{i}",lambda i=i:F.barn_pier(23+i),
              x*.954+3.415*math.cos(a),y*.954+3.415*math.sin(a))
        if i:
            for j in (-1,0,1):
                r.put(f"BarnLight{j+1}",lambda j=j:F.vent(227+j),
                      x+2.4*j*math.cos(a),y+2.4*j*math.sin(a),a+P,3.55)
    for y in (-3.42,-1.2888,1.2888,3.42):
        j=round(y*10)
        r.put(f"TieChecks{j+40}",lambda j=j:F.seasoning(65+j),0,y,0,3.11)
        peak=4.2+1.5*min(1,(3.58-abs(y))/(.85*3.58))-.09
        r.put("KingPost"+str(abs(j)),lambda peak=peak:F.brace_saddle(peak),0,y,0,3.11)
        r.put("TieShoes",F.tie_shoes,0,y,0,3.11)
        r.put("BraceSeats",F.corbels,0,y,0,3.11)
    r.door("velothi/barn/in",0,-3.74,0,P,"back to the bend", "velothi/barn")
    r.zone("A",(-3.58,-3.58,0),(3.58,3.58,5.7))
    r.no_loose = "Crooked Causeway calls for a bare, lockable barn. The threshing floor has been swept and the last crop carried out."
    r.free("thresh","room to turn a flail, all grain carried out, only the rails on the walls remain")
    # Three slits in each wall share a single pool of light.
    for wall, x, y in [("west",-3.29,0), ("east",3.29,0), ("north",0,3.29)]:
        r.day("vents-"+wall,x,y,3.55,reach=4.67,strength=2.65,colour=(1.,.88,.59))
        r.lights[-1]["openings"] = [[x if x else off, y if y else off, 3.55] for off in (-2.4,0,2.4)]
    r.lamp("bolt","bracket",3.56,-2.13,2.63,-P/2)
    for i,(wall,along,piece,height,why) in enumerate([
        ("s",.21,"broom, bucket and basket on a board",1.41,"the broom goes back on its peg when the grain is out"),
        ("s",.78,"rope coils on a rail",1.71,"a line to haul the doors shut"),
        ("w",.19,"short cloak pegs",1.64,"the workers leave their wet cloaks here"),
        ("w",.53,"short cloak pegs",1.82,"hang the ties for the hurdle"),
        ("w",.82,"short cloak pegs",1.67,"to hang a flail on"),
        ("e",.49,"short cloak pegs",1.61,"to hang the winnowing fans"),
        ("e",.83,"rope coils on a rail",1.84,"lashings for the sacks"),
        ("n",.19,"short cloak pegs",1.67,"to keep the long rakes clear of the floor"),
        ("n",.5,"rope coils on a rail",1.73,"the long haul rope"),
        ("n",.83,"short cloak pegs",1.67,"to keep the long rakes clear of the floor")]):
        r.thing(f"rail-{i}",piece,"dressing",why,hung=wall,along=along,height=height,**{"in":"zone:A"})
    r.views={"a season between harvests":((.36,-2.02,1.66),(0,2.55,1.87),15)}
    return r


def calf(s):
    r = Room("CalfShed", "The calf shed", s, "works", family, "Saveri sleeps above the young netch",
             dict(who="Saveri", before="the farmer and his wife", use="works", open="always", lock="none",
                  gives=[dict(kind="bed",what="the bed over the pen",new=False,at=["bed"])]),["Saveri"],
             ambient=(.43,.39,.32))
    for k in range(3):
        r.put("CalfInsideSeam"+str(k),lambda k=k:H.joins(5.,5.,1.2,k,True))
    r.put("CalfShell",lambda:H.hide_room(5.,5.,1.2),big=True)
    for j in range(14):
        r.put("CalfSinew",lambda:V.seams(5.,5.,1.2),0.,0.,-P-P/14+j*P/7)
        if j:
            for k in (1,3,6):
                r.put(f"CalfHem{k}Fold{j%3}",lambda k=k,j=j:V.hem(5.,5.,1.2,k,gather=j%3),0.,0.,-P+j*P/7)
    r.put("CalfCrown",F.crown_socket,0,0,0,6.2)
    for j in range(-2,3):
        r.put("CalfSill",F.calf_sill,0.,0.,j*P/7)
        r.put("WindowLoad",F.hood_stones,0.,0.,j*P/7)
        r.put("CalfLight",F.calf_light,0.,0.,j*P/7)
    for j in range(-3,3):
        r.put("WatchPier"+str(j%3),lambda j=j:F.window_pier(92+j%3),0.,0.,(j+.5)*P/7)
    for j in range(-5,6):
        a=j*P/7
        r.put("CalfSkirt"+str(j%3),lambda j=j:F.sill_skirt(43+j%3),0.,0.,a)
        r.put("WatchDado"+str(j%3),lambda j=j:F.barn_dado(2.26,seed=67+j%3),
              -4.94*math.sin(a),4.94*math.cos(a),a)
    r.put("WatchThrow",F.watch_throw)
    r.put("CalfLoft",F.loft)
    r.put("LandingWhips",F.rail_ends,big=True)
    r.put("LandingWear",F.tread_guards,big=True)
    r.put("StairRepairs",F.stringer_repairs,big=True)
    r.put("WatchRail",F.watch_rail,big=True)
    r.lamp("bed-light","cage",-1.28,2.19,4.16,drop=.81,colour=(1.,.45,.21))
    r.lamp("west-pen","cage",-2.82,1.51,2.12,drop=.69,light=False,why="the north light falls across the west pen")
    r.put("LandingSplices",F.newel_ends,big=True)
    r.put("StairLitter",lambda:F.chaff(51),-1.39,-3.04)
    r.put("LoftStraps",F.landing_joints,big=True)
    r.put("FoldLatch",F.calf_lock,3.31,-1.86,big=True)
    r.put("FoldLatch",F.calf_lock,-2.57,.43,big=True)
    r.put("CalfPen",lambda:F.calf_pen(3.28),3.31,-1.86)
    r.put("CalfFold",lambda:F.calf_pen(1.92),-2.57,.43)
    r.put("CalfTrough",F.manger,1.89,-1.21)
    r.put("CalfTrough",F.manger,-1.16,1.37)
    r.door("velothi/calf/in",0,-6.16,0,P,"back to the paddock","velothi/calf",inn=1.55)
    r.zone("A",(-5.,-6.,0),(5.,5.,6.2))
    r.zone("loft",(-2.92,-.24,F.LEVEL),(2.08,2.86,5.1))
    for name,x,y in [("lick",1.89,-1.21),("lick-west",-1.16,1.37)]:
        r.put("RushMat"+name,lambda i=int(x):F.bedding(17+i),x,y,big=True)
        r.put("Fodder"+name,lambda i=int(x):F.fodder(32+i),x,y,big=True)
        r.put("Chaff"+name,lambda i=int(x):F.chaff(17+i),x,y)
        r.top(name,x,y,.268,0,(.38,.61,.44),"salt|salt|salt|salt","stores","salt for the calves",family,"full")
    r.free("feed","the way from the door to the feed gates")
    r.stand("bed","dunmer bed",-.33,.84,P/2,"bed","Saveri keeps watch by night",z=F.LEVEL,head="right",must=True,user="Saveri")
    r.stand("chest","dunmer box",1.42,2.16,P/2,why="the clothes he keeps up out of reach",z=F.LEVEL)
    r.stand("basket","small wide basket",1.52,.54,why="spare twine",z=F.LEVEL)
    r.stand("spare","tied sack",-2.56,-.72,.38,why="a refill for the morning under the stair")
    r.stand("carry","ashlander basket",-2.05,-1.38,.28,why="carry the grain out to the calves")
    r.stand("linen","small crate",-2.06,2.14,-.12,why="a folded change for the night watch",z=F.LEVEL)
    r.stand("night","saxhleel small table",-1.29,2.24,-P/2,why="a bedside drink for the night watch",z=F.LEVEL)
    r.goods("late","kitchen","tea and the last of the flatbread","beaker|saltrice flatbread|bowl|glazed pot",on="night",amount="full")
    for i,(piece,x,y) in enumerate([
        ("tied sack",-3.5,-1.36),("small crate",-2.14,3.48),("tied sack",-1.51,3.47),
        ("ashlander basket",-1.,3.95),("tall jar",.84,3.92),("tied sack",1.5,3.68),
        ("ashlander basket",2.27,3.21),("tied sack",2.78,-2.66),("tied sack",2.21,-3.04),
        ("ashlander basket",1.61,-3.52),("tall jar",.86,-3.99),("small crate",3.32,-2.43)]):
        r.stand(f"grain-{i}",piece,x,y,.39*i,why="a day's feed and the baskets to carry it")
    r.day("north",.42,4.28,1.85,reach=5.5,strength=3.3,colour=(1.,.90,.68))
    r.lamp("watch","cage",0,0,5.96,drop=1.36)
    r.lamp("pens","cage",1.64,-.14,2.23,drop=.75)
    r.views={"the night watch":((.12,-5.29,1.48),(.14,.95,1.87),16)}
    return r
