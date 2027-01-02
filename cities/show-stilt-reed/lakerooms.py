"""Three trades on the stairs and five merchant households on the street."""
import math

import base
from base import inside, gear, COAST, frame
import finery
import hang
import lake
import lodge
import dress
import lakefront as block
from room import Room

STOCK = [
    ("salt factor", "salt and iron", ["ingot silver","bowl","certificate","hinge","nail","coin"]),
    ("copyist","maps of the shallows",["chart","ink","pen","book","candle","certificate"]),
    ("sailmaker","oilskins and sail repairs",["leather strips","blade","soap","hinge","coin","nail"]),
    ("herbalist","reeds gathered at the lake bed",["mortar","bowl","beaker","claw","soap","bottle"]),
    ("pearl buyer","pearls and shell work",["gem sapphire","beaker","coin","lockpick","gem sapphire","candle"]),
    ("winch keeper","a ledger of unclaimed cargo",["certificate","book","ink","pen","lockpick"]),
    ("innkeeper","rice, fish stew and ale",["ale","murkmire stew","bowl","bread","candle","crab","ale"])
]


def make(k):
    from rooms import leaves,W,H,A,O
    h = block.HOUSES[k]
    i = list(block.HOUSES).index(k)
    owner,wares,items = STOCK[i]
    shop,inn = i<5,i==6
    r = Room(k,"lake/"+k,"The "+owner+"’s "+("shop" if shop else "taproom" if inn else "crane"),owner,
             kind="home" if shop else "inn" if inn else "works",about=owner.capitalize()+" on the lake, dealing in "+wares+".",
             people=[dict(who=owner,at="counter",side="back",does="sells" if i!=5 else "checks bills")],
             gives=[dict(kind="trade" if i!=5 else "treasure",what=wares)])
    r.shell("In"+k,lambda:inside(h))
    r.shell("Plates"+k,lambda:lake.lintels(h))
    leaves(r,h,0,"lake/"+k,"LeafLake",block.panel,out=.9 if i==5 else 1.18)
    w,d = h.plan[2]
    r.zone("A",(-w+.1,-d+.1,0),(w-.1,d-.1,h.high-.15))
    r.windows(h)
    if shop:
        r.shell("LakeTread",lake.shop_stair,(1.42,-.14,0),math.pi/2)
        if i in (3,4):
            r.shell("StepTrim"+str(i),lambda:lake.stair_iron(i),(1.42,-.14,0),math.pi/2)
            r.shell("Pins"+str(i),lambda:lake.loft_pins(i==3))
        r.zone("B",(-2.,-2.6,2.6),(2.,2.6,5.3))
        r.held("bed","saxhleel bed","bed",W("w",.68,"B"),"above the stock",user=owner,must=True)
        r.held("strong","small chest","container",W("e",.81 if i in (0,1) else .67,"B"),"the day's takings",contents="valuables",lock=3,owner=owner)
        r.held("drawers","chest of drawers","container",W("n",.78,"B"),"ceremonial clothes",contents="clothes",owner=owner)
        r.held("desk","square table","table",W("s",.45 if i==0 else .61 if i==1 else .23,"B"),"private workbench")
        r.held("chair","stool","seat",A("desk","front",.06,slide=.38 if i==1 else .18),"for writing",user=owner)
        r.held("cloth","small hanging","dressing",H("n",.18,1.78,"B"),"the family weave")
        r.held("sign","small hanging","dressing",H("e",.78,1.78),"a pledge from the boat guild")
        r.goods("private",dict(on="desk"),"household",["ink","pen","book","candle",items[0]],"a tally of the trade")
        r.goods("wash",dict(on="drawers"),"household",["soap","bowl","ewer"],"washing things")
        r.free("stair","zone:A","the stair foot",wall="e")
        r.free("rise","zone:B","the stair head",wall="e")
        r.free("chart","zone:A","a fixed lake chart and the tools on their lath",wall="w")
        r.free("shelf","zone:B","a fixed shelf above the washstand",wall="w")
        r.held("case","narrow tall book shelves","store",W("n",.15),"the old bills")
        r.goods("records",dict(on="case"),"papers",["book","chart","ink","pen","certificate","book"],"debts and contracts")
        r.held("stool","stool","seat",A("counter","back",.12,slide=-.5),"the seller's",user=owner)
        r.held("jar","painted urn","store",W("n",.79),"drinking water")
        r.view("door",(.15,-2.33,1.66),(-.32,1.27,1.18),14)
        r.view("counter",(-1.4,2.13,1.66),(.66,-1.86,1.02),14)
        r.view("above",(1.45,-2.24,4.3),(-1.4,1.1,3.42),14)
        r.view("desk",(-1.55,2.05,4.18),(.07,-1.95,3.67),15)
        length,pos,yaw = 1.7,(-.75,.55,0),0.
    elif inn:
        length,pos,yaw = 3.2,(.86,.93,0),0.
        for side,reason in (("n","fixed chart and shelf above the kegs"),("s","two wide openings over the water")):
            r.free(side,"zone:A",reason,wall=side)
        r.free("entry","zone:A","the door opens here between the hanging and ferry chart",wall="e")
        r.held("poster","small hanging","dressing",H("e",.11,1.75),"colours of the ferry")
        r.held("bills","small wall map","dressing",H("e",.82,1.66),"a route to the back landings")
        r.held("ale","wide barrel stand","store",W("n",.51),"first tapping")
        r.held("reserve","narrow barrel stand","store",W("n",.85),"dark ale")
        r.held("cupboard","saxhleel low cupboard","container",W("s",.72),"food for the late boats",contents="food",owner=owner)
        r.goods("plates",dict(on="cupboard"),"kitchen",["bowl","ewer","bread","bowl","ale"],"ready for supper")
        r.built("table","top","LakeTalk",lambda:gear.table(1.48,.76,.76,COAST),(-2.15,-1.14,0),0,(1.48,.76,.76))
        for j,y in enumerate((-1.93,-.35)):
            r.built("seat"+str(j),"seat","LakeSettle",lambda:gear.seat(1.6,.42,.45,COAST,"plank"),(-2.15,y,0),j*math.pi,(1.6,.42,.45))
        r.goods("talk",dict(on="table"),"kitchen",["ale","ale","bread","bowl","coin","candle"],"two drinks and the stake")
        r.held("stool","stool","seat",A("counter","front",.1,slide=.3),"waiting for the ferry",user="a guest")
        r.held("shelves","narrow shop shelves","store",W("w",.82),"spare dishes")
        r.goods("dishes",dict(on="shelves"),"kitchen",["ale","bowl","ale","bowl","bread","candle"],"cups and bowls")
        r.view("door",(3.03,.06,1.65),(-1.32,.12,1.16),16)
        r.view("snug",(-3.09,-1.85,1.58),(1.05,.97,1.25),15)
    else:
        length,pos,yaw = 1.35,(-1.53,-.34,0),math.pi/2
        r.rec["water"] = -6.
        r.free("sling","zone:A","the door and clear swing for loads through the hatch",wall="s")
        r.shell("HatchFrame",lambda:lake.hatch_frame(h.hatch))
        r.shell("HatchGuard",lambda:lake.hatch_guard(h.hatch))
        r.shell("Bumpers",lake.lifting_room_trim)
        r.shell("LakeTackle",lambda:finery.beamhoist(4.2,2.,belay=(-1.93,1.1,-1.42)),(0,.64,2.86))
        r.held("safe","small chest","container",W("n",.88),"uncalled pledges",contents="valuables",lock=3,owner=owner)
        r.held("tools","rope coils on a rail","dressing",H("e",.8,1.56),"spare falls")
        r.held("box","crate","store",W("w",.85),"the next lift")
        r.held("rope","rope coil","store",W("e",.25),"a short line")
        r.view("door",(.02,-1.83,1.65),(-.1,.86,1.15),13)
        r.view("gear",(1.45,1.56,1.65),(-.68,-.62,.95),14)
    r.built("counter","top","LakeBar"+str(i),lambda:lake.shop_counter(i) if shop else gear.counter(length,.62,COAST,i,("mat","shell","plank")[i%3]),pos,yaw,(length,.62,.95))
    r.goods("wares",dict(on="counter"),"kitchen" if inn else "for sale",items,wares,amount="full")
    return r


def dress_room(r):
    i = list(block.HOUSES).index(r.id)
    d = dress.D(r)
    h = block.HOUSES[r.id]
    # One hanging point per tie beam. The lower rim stays over the counter.
    def light(label,x,y,z,drop):
        d.light(label,lambda:finery.cage(.42,.14,drop,i),(x,y,z-.22),below=.49)
    if i<5:
        light("Lower",-.71,1.242,2.6,.26)
        light("Upper",.02,-1.242,5.2,.34)
    elif i==6:
        light("Bar",.93,1.242,2.75,.33)
        light("Snug",-2.11,-1.242,2.75,.24)
        d("Pantry",lambda:hang.line(1.42,("herb","onion","fish"),6,seed=27),(1.88,2.51,2.28))
        d("Net",lambda:lodge.hanks(1.16,n=6,seed=25),(-3.42,1.42,2.02),math.pi/2)
    else:
        light("Clerk",-1.41,-.966,2.85,.36)
    if i<5:
        runner = lambda: lodge.rug(1.36,1.96,i) if i%2==0 else lodge.canemat(1.08,1.74,i,cane=.012)
        d("Mat",runner,(-.09,-.88,.015))
        west = math.pi/2
        if i==0:
            d("Tools",lambda:hang.tools(1.18,i,tied=True),(-1.98,1.63,1.74),west)
            d("Tally",lambda:hang.tally(.86,.89,1.25,2),(-1.98,-.56,0),west)
        elif i==1:
            d("Chart",lambda:lodge.chart(1.42,up=1.43,seed=i),(-1.98,-.51,0),west)
            def back_chart():
                # Pin the hide to battens outboard of the projecting sill.
                m = lodge.chart(1.19,up=1.34,seed=9)
                for z in (.975,1.714):
                    base.craft.member(m,(-.74,.023,z),(.74,.023,z),.073,.063,base.WOOD,"beam0")
                    for x in (-.69,.69):
                        base.craft.member(m,(x,.04,z),(x,.209,z),.054,.061,base.WOOD,"beam1")
                return m
            d("ChartBack",back_chart,(-.07,2.45,0))
        elif i==2:
            d("Sail",lambda:finery.curtain(1.68,1.53,drawn=.64,seed=14),(-1.97,-.48,2.23),west)
            d("Rig",lambda:lodge.hanks(1.64,n=6,seed=6,sinkers=2),(-.08,2.54,1.92))
            d("Tools",lambda:hang.tools(1.18,i,tied=True),(-1.98,1.63,1.74),west)
        elif i==3:
            d("Bundles",lambda:hang.line(1.74,("herb","onion","herb"),7,seed=5),(-1.92,-.51,1.94),west)
            d("Harvest",lambda:hang.line(1.35,("herb","herb","onion"),6,seed=6),(-.14,2.49,2.16))
        else:
            d("Shells",lambda:hang.line(1.65,"shell",11,seed=14),(-1.93,-.56,1.9),west)
            d("Pearls",lambda:lodge.hanks(1.68,n=5,seed=2,segments=14,sinkers=2),(-.15,2.52,1.9))
            d("Fan",lambda:lake.fan(1.42,4),(-.15,2.56,1.94))
        d("Curtain",lambda:finery.curtain(1.66,1.34,seed=i),(0,-2.51,4.78),math.pi)
        d("MatTop",lambda:lodge.canemat(1.12,1.93,i),(.12,.16,2.615))
        if i in (3,4):
            d("WallFan",lambda:lake.fan(1.91,i),(1.97,.07,4.32),-math.pi/2)
            d("Weave",lambda:hang.hanging(1.04,1.19,"indigo",seed=9*i),(1.97,.58,4.18),-math.pi/2)
            if i==3:
                d("Dry",lambda:hang.line(1.27,("herb","onion","herb"),5,seed=12),(1.97,-.96,4.09),-math.pi/2)
            else:
                d("Beads",lambda:lodge.hanks(1.23,n=4,seed=2,segments=22,sinkers=3),(1.97,-1.02,4.11),-math.pi/2)
        d("Shelf",lambda:hang.shelf(1.14,i,COAST),(-1.97,-.39,4.12),math.pi/2)
        d("Hanks",lambda:lodge.hanks(n=4,seed=i,segments=23,sinkers=1,long=(.35,.72)),(1.97,-1.07,1.85),-math.pi/2)
    elif i==6:
        d("Mat",lambda:lodge.rug(2.42,1.18,21),(.44,-.53,.015))
        d("Chart",lambda:lodge.chart(1.42,seed=31),(0,2.57,0))
        d("Shelf",lambda:hang.shelf(1.68,25,COAST),(1.98,2.54,1.77))
        d("Curtain",lambda:finery.curtain(1.48,1.3,drawn=.72),(-3.43,0,2.25),math.pi/2)
    else:
        d("Tools",lambda:hang.tools(1.38,28,tied=True),(-1.97,.86,1.89),math.pi/2)
        d("Fan",lambda:lake.fan(1.78),(0,1.94,2.11))
        d("Panel",lambda:hang.hanging(1.14,1.38,"indigo",seed=28),(1.19,-1.95,2.04),math.pi)
        d("Net",lambda:gear.netwall(1.04,1.13,seed=52),(2.061,.24,.09),-math.pi/2)
        d("Mat",lambda:lodge.rug(.85,1.92,seed=6),(-1.27,.67,.014))
        d("Cords",lambda:lodge.hanks(1.14,n=4,seed=73,long=(.35,.82),sinkers=2),
          (1.96,-.99,2.23),-math.pi/2)
        d("Curtain",lambda:finery.curtain(1.91,1.13,drawn=.72,seed=17),(0,1.78,2.08))
        d("Tally",lambda:hang.shelf(.88,31,COAST,things=("jar","stack")),(1.46,2.064,1.12))
        d("Chart",lambda:lodge.chart(.78,seed=14),(-1.31,-1.97,0),math.pi)
