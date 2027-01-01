"""One block of a town on a table, looked at from the ferry."""
import base
from base import (COAST, WOOD, House, Door, Win, Site, square, leaf, outside, frame,
                  gear, water, works, DYES, REED, math, np)
import lake
import finery
import fittings
import shore
import hang

STREET, TURN, PIER = 6., 3.3, .6
SHOPS = ["SaltHouse","InkHouse","SailHouse","ReedHouse","PearlHouse"]
HOUSES = {k:lake.narrow(i,seed=84+i) for i,k in enumerate(SHOPS)}
HOUSES["CraneHouse"] = House(COAST,square(4.2,4.2),[Door(0,2.1),Win(1,1.),Win(2,2.1,wide=1.6),Win(3,2.)],
                             high=2.85,roof="striped",wall="plank",over=.42,hatch=(-.78,-.18,.78,1.44),seed=100)
HOUSES["AleHouse"] = House(COAST,square(7.2,5.4),[Door(1,2.7),Win(0,1.8,wide=2.1,high=1.1),
                            Win(0,5.4,wide=2.1,high=1.1),Win(3,2.7,wide=1.4),Win(2,1.6)],
                           roof="tile",pitch=.58,high=2.75,over=.48,wall="plaster",seed=102)
AT = {k:((i-2)*4.8,10.2,STREET,0) for i,k in enumerate(SHOPS)}
AT.update(CraneHouse=(12.,-2.4,STREET,math.pi),AleHouse=(-9.6,-3.6,TURN,0))


def ground(x,y):
    margin = np.maximum(np.abs(x)*.9,y)
    return -2.78+.12*np.sin(.44*x+.27*y)+np.interp(margin+np.cos(x*.53+y*.3),[18,26,32,42],[0,3.2,4.4,6.])


def panel():
    return leaf(COAST,1.1,2.05,"plank",84)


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
        put(f"Leg{int(h*10)}x{i}",lambda:lake.trunk(top=h-.55,state=state,seed=i),x,y,0)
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
    deck("CraneDeck",12,-2.4,4.8,4.8,STREET,hole=(-.78,-1.44,.78,.18))
    for x in (-12.9,-6.35):
        for y in (-6.03,-1.18):
            tree(x,y,TURN,0)
    for x in (9.6,14.4):
        tree(x,-4.8,STREET,1)
    for k,pts,z in [("Dock",[(x,y) for x in (-4.6,-.2) for y in (-5.8,-3.8)],PIER),
                    ("Mid",[(x,y) for x in (-5.8,-3.79) for y in (-4.52,-1.8,2.18)]+[(-1.43,.21),(-1.43,2.16)],TURN)]:
        put(k,lambda:frame.piles(pts,-3.,COAST,water=0.,r=.16,top=z-.21,brace=False),0,0,0)
    for k,y,z,run in (("FromBoat",-3.6,PIER,3.6),("ToStreet",2.4,TURN,2.4)):
        put(k,lambda:frame.stair(2.7,run,1.82,COAST,nosing=True),-2.4,y,z,math.pi/2)
    for k,h in HOUSES.items():
        x,y,z,a = AT[k]
        put(k,lambda:outside(h,floor=False),x,y,z+.01,a,kind="building")
        _,p = h.doors()[0]
        s.door("lake/"+k,k,"LeafLake",panel,s.to((x,y,z+.01),a,p[:3]),p[3]+a,k+" door",out=1.14)
        if k in SHOPS:
            put("Shell",lake.fan,x,y-2.85,z+2.37)
            if k in SHOPS[1::2]:
                put("Awning",lambda:works.canopy(3.2,1.5,DYES,"rose",WOOD,REED,high=2.42,bury=.05),x,y-3.52,z)
    put("Lift",lake.jib,14.2,-4.48,STREET,-1.)
    put("Hook",lambda:finery.beamhoist(5.2,1.18),-2.4,.85,STREET-.26)
    put("Skiff",lambda:water.boat(4.4,1.08,.48,WOOD,"lapped",seed=6),1.22,-5.1,0,math.pi/2)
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
