"""One block of a town on a table, looked at from the ferry."""
import base
from base import (COAST, WOOD, Site, leaf, outside, frame,
                  gear, water, works, DYES, REED, math, np)
import lake
import handworn
import lodge
import finery
import fittings
import shore
import hang

STREET, TURN, PIER = 6., 3.3, .6
SHOPS = ["SaltHouse","InkHouse","SailHouse","ReedHouse","PearlHouse"]
HOUSES = {k:lake.narrow(i,seed=84+i) for i,k in enumerate(SHOPS)}
HOUSES["CraneHouse"] = lake.crane_house()
HOUSES["AleHouse"] = lake.taproom()
AT = {k:((i-2)*4.8,10.2,STREET,0) for i,k in enumerate(SHOPS)}
AT.update(CraneHouse=(12.,-2.4,STREET,math.pi),AleHouse=(-9.6,-3.6,TURN,0))


def ground(x,y):
    margin = np.maximum(np.abs(x)*.9,y)
    return -2.78+.12*np.sin(.44*x+.27*y)+np.interp(margin+np.cos(x*.53+y*.3),[18,26,32,42],[0,3.2,4.4,6.])


def panel():
    return lake.panel()


def build():
    s = Site("lake")
    def put(k,make,x,y,z,a=0,**opts):
        s.put("Lake"+k,make,(x,y,z),a,k,**opts)
    for i in range(-3,3):
        for j in range(3):
            if (i,j)==(-1,0):
                continue
            edges = ("w" if i==-3 else "e" if i==2 else "")+("n" if j==2 else "")
            seed = (i+j)%3
            put(f"Bay{seed}{edges}",lambda:lake.bay(seed=seed,edges=edges),4.8*i+2.4,4.8*j+2.4,STREET)
    def tree(x,y,h,i):
        state = "wormed" if i==2 else "sound"
        rear = y > 14
        put(f"Leg{int(h*10)}x{i}"+("Back" if rear else ""),
            lambda:lake.trunk(top=h-.55,state=state,seed=i,buttressed=rear),x,y,0,(.53*x if rear else 0))
        if i!=3:
            put("Lantern",lambda:gear.lamp(COAST,"bracket"),x,y-.47,h-1.24)
    for i in range(-3,4):
        for j in range(4):
            if (i,j)!=(-1,0):
                tree(i*4.8,j*4.8,STREET,(i+j*3)%4)
    for x,y,z,a in [(2,12,-1.18,-.31),(-13,9,-.82,-.2)]:
        put("Broken",lambda:lake.trunk(4,-2,.45,"fallen",3),x,y,z,a)
    def deck(k,x,y,w,d,z,**kw):
        put(k,lambda:frame.deck(w,d,who=COAST,seed=81,**kw),x,y,z)
    deck("Landing",-2.4,-4.8,4.8,2.4,PIER)
    deck("Turn",-2.4,1.2,2.4,2.4,TURN)
    deck("Gallery",-4.8,-1.2,2.4,7.2,TURN)
    deck("TapDeck",-9.6,-3.6,7.2,5.4,TURN)
    deck("CraneDeck",12,-2.4,4.8,4.8,STREET,hole=tuple(-v for v in HOUSES["CraneHouse"].hatch[2:]+HOUSES["CraneHouse"].hatch[:2]))
    for y in (-6.03,-1.18):
        put("TapBearer",lambda:lake.bearer(6.55),-9.625,y,TURN)
    put("LiftBearer",lambda:lake.bearer(4.8),12,-4.73,STREET)
    for x in (-12.9,-6.35):
        for y in (-6.03,-1.18):
            tree(x,y,TURN,0)
    for x in (9.6,14.4):
        tree(x,-4.8,STREET,1)
    for k,pts,z in [("Dock",[(x,y) for x in (-4.6,-.2) for y in (-5.8,-3.8)],PIER),
                    ("Mid",[(x,y) for x in (-5.8,-3.79) for y in (-3.36,-1.8,2.18)]+[(-1.43,.21),(-1.43,2.16)],TURN)]:
        put(k,lambda:frame.piles(pts,-3.,COAST,water=0.,r=.16,top=z-.21,brace=False),0,0,0)
    for k,y,z,run in (("FromBoat",-3.6,PIER,3.6),("ToStreet",2.4,TURN,2.4)):
        put(k,lambda:frame.stair(2.7,run,1.82,COAST,nosing=True,wharf=True),-2.4,y,z,math.pi/2)
    for k,h in HOUSES.items():
        x,y,z,a = AT[k]
        put(k,lambda:outside(h,floor=False),x,y,z+.01,a,kind="building")
        _,p = h.doors()[0]
        s.door("lake/"+k,k,"LeafLake",panel,s.to((x,y,z+.01),a,p[:3]),p[3]+a,k+" door",out=1.14)
        if k in SHOPS:
            put("Shell"+k,lambda:lake.fan((2.44,1.61,2.95,1.86,2.21)[SHOPS.index(k)],SHOPS.index(k)),x,y-2.79,z+2.37)
            for j,(win,(a_,b_,c_,_)) in enumerate(h.windows()):
                if win.floor==1 and win.edge in (0,2):
                    put(f"Shutter{k}{j}",lambda:lake.shutters(win.wide,win.high,.28+.11*(j%4),seed=j),
                        x+a_,y+b_,z+c_,0 if not win.edge else math.pi)
            if k in ("SaltHouse","PearlHouse"):
                put("Rack",lambda:lodge.hanks(1.22,seed=4),x+1.17,y+2.81,z+1.79,math.pi)
            if k in SHOPS[1::2]:
                put("Awning",lambda:works.canopy(3.2,1.5,DYES,"rose",WOOD,REED,high=2.42,bury=.05),x,y-3.52,z)
    put("Lift",lake.jib,14.2,-4.48,STREET,-.68)
    for x in (-11.4,-7.8):
        put("ServeLamp",lambda:gear.lamp(COAST,"rope",drop=.12),x,-5.99,TURN+2.10)
        put("TapFan",lambda:lake.fan(3.18),x,-6.39,TURN+.39)
        put("TapLeaf",lambda:lake.shutters(2.1,1.1,.14),x,-6.3,TURN+1.)
    put("TapLamp",lambda:gear.lamp(COAST,"bracket"),-9.6,-6.42,TURN+1.85)
    put("Parcel",lambda:hang.bale(.69,.55,.52,seed=18),10.18,1.13,STREET,.12)
    put("Cargo",lambda:finery.crate(.79,.56,.41,seed=23),10.21,1.93,STREET,-.11)
    put("NetDry",lambda:gear.netwall(1.28,1.47,seed=33),-6.23,12.97,STREET,math.pi)
    put("NetPack",lambda:finery.netted(seed=19),7.82,1.37,STREET,.47)
    put("BaleShop",lambda:hang.bale(.87,.69,.58,seed=11),8.88,2.15,STREET,.09)
    put("MarketShade",lambda:handworn.awning(3.35,2.23,2.86,seed=30,col=(.86,.52,.32)),4.78,1.38,STREET,math.pi)
    put("MarketPots",lambda:finery.crate(.77,.53,.34,seed=44),6.22,.77,STREET+.86)
    put("MarketNet",lambda:fittings.netheap(1.47,.78,.35,seed=23),2.07,.73,STREET+.86)
    put("Barter",lambda:finery.scales(laden=True),-7.93,.8,STREET+.86)
    put("Line",lambda:handworn.clothes(3.1,seed=6),2.4,13.01,STREET+1.94,math.pi)
    put("Hook",lambda:finery.beamhoist(8.,1.32,straps=1.5),-1.02,.85,STREET-.26)
    def rails():
        m = base.Mesh()
        for a,b in [((-14.26,.11),(-4.84,.11)),((.05,.11),(9.44,.11)),
                    ((-.11,.12),(-.11,4.68)),((-4.68,.12),(-4.68,4.68))]:
            frame.rail(m,[a,b],COAST,seed=43)
        return m
    put("FrontRail",rails,0,0,STREET)
    put("PierRail",lambda:frame.deck(2.4,4.8,who=COAST,edges="n"),2.4,6.,PIER)
    put("PierFeet",lambda:frame.piles([(x,y) for x in (1.43,3.37) for y in (3.83,8.17)],-3.,COAST,0.,False,.13,PIER-.21),0,0,0)
    put("Catch",lambda:finery.crate(seed=4),2.69,7.61,PIER)
    put("Moor",lambda:frame.mooring(1.14,0,COAST),1.47,4.07,PIER)
    put("Skiff",lambda:water.boat(4.4,1.08,.48,WOOD,"lapped",seed=6),2.44,-4.81,0,.12)
    def painter():
        m = base.Mesh()
        base.craft.rope(m,[base.V(-.32,-5.72,1.21),base.V(-.06,-5.44,.78),
                           base.V(.18,-5.19,.56),base.V(.32,-5.07,.53)],.019,REED)
        return m
    put("Painter",painter,0,0,0)
    for x,y in ((-4.46,-5.72),(-.32,-5.72),(-.32,-3.88)):
        put("Bollard",lambda:frame.mooring(1.,0,COAST),x,y,PIER)
    for i,(x,y) in enumerate(((-8,-8),(-12,-11),(4,-7),(10,-9),(6,2),(-14,-5))):
        put("Lily"+str(i%2),lambda:shore.pads(2.,seed=i%2),x,y,.014,i)
    for i,x in enumerate((-8.4,1.6,5.8)):
        put("Stall",lambda:gear.table(2.4,.83,.86,COAST),x,.68,STREET)
        put("Bale",lambda:fittings.case(.68,.48,.38),x-.6,.7,STREET+.86,.08*i)
    put("CraneCoil",hang.hung_coil,11.2,-4.65,STREET+1.35)
    base.green(s,ground,(-39,-15,39,39),450,84,trees=.46,tall=((10,19),(.55,1.65)))
    return s
