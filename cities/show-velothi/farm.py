"""The four doors on the hook at Crooked Causeway."""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import requirements
from land import CENTRE
from place import Site, Yard, M, spin
import vs_wall as W
import vs_hide as D
import vs_crook as C
from farm_home import home, cure
from farm_work import calf, barn

s = Site("netch-farm", CENTRE["farm"])
P = math.pi
z = .57
houses = [
    ("home", "FarmHouse", -15.2, -14., P/2, 4.85, 4.5, 1.1),
    ("cure", "CuringHouse", 2.5, -5., -P/2, 4.2, 4.1, 1.1),
    ("calf", "CalfShed", -15.9, 5.8, P/2, 5.25, 5.2, 1.2),
    ("barn", "StoneBarn", 14., .2, P, 4., 4.2, 0.)
]


def hook():
    path = [(-6., -35.)]+[(4+10*math.cos(a),14+10*math.sin(a)) for a in np.linspace(P,0,21)]+[(14.,1.)]
    s.skins = {}
    pads = [LineString(path).buffer(1.68,cap_style=2), box(-5.,-22.,2.,-15.8),
            box(9.39,-4.41,18.61,4.81),box(11.,4.,17.,7.2)]
    foundations = []
    for slot, name, x, y, a, r, h, wall in houses:
        if wall:
            pads.extend([Point(x,y).buffer(r+.58,quad_segs=6),
                         box(min(x,-6.),y-2.25,max(x,-6.),y+2.25)])
            # Stop the slabs just inside the fourteen straight wall faces.
            t = a-P/2-P/14+np.arange(14)*2*P/14
            foundations.append(Polygon(np.c_[np.cos(t),np.sin(t)]*((r-.04)/math.cos(P/14))+[x,y]))
            for k in range(3):
                s.put(name+"OuterSeam"+str(k),lambda r=r,h=h,wall=wall,k=k:D.joins(r,h,wall,k),
                      x,y,a,z)
                s.put(name+"Welt"+str(k),lambda r=r,h=h,wall=wall,k=k:C.welts(r,h,wall,k),
                      x,y,a,z)
            s.put(name+"Mends",lambda r=r,h=h,wall=wall:C.renewals(r,h,wall,round(13*r)),x,y,a,z)
            s.put("FlueCollar",D.flue_collar,x,y,a,z+wall+h)
            for j in range(1,14):
                b=a+j*P/7
                u,v,_=spin(b)@[0,-r,0]+[x,y,z]
                s.put(name+"Foot"+str(j%3),lambda r=r,j=j:C.plinth_bay(2*r*math.tan(P/14),44+j%3),
                      u,v,b,z)
            for j in range(14):
                s.put(name+"Lacing",lambda r=r,h=h,wall=wall:C.stitches(r,h,wall),
                      x,y,a-P-P/14+j*P/7,z)
            u,v,_=spin(a)@[0,-r-1.1,0]+[x,y,z]
            s.put("HouseFlags",C.threshold,u,v,a,z)
            s.put(name+"Hood",lambda r=r:C.hood(2.52,1.32+.27*(r-4),int(r*35)),u,v,a,z)
            s.skins[name+"Cover"] = (r,h,wall)
            s.put(name+"Cover",lambda r=r,h=h,wall=wall:D.hide_dome(r,h,wall),x,y,a,z)
        else:
            foundations.append(box(x-3.84,y-3.84,x+3.84,y+3.84))
            s.put("SquareBarn",lambda:D.barn(8.,8.,4.2,1.5),x,y,a,z)
            for j in range(4):
                b=a+j*P/2
                u,v,_=spin(b)@[0,-3.99,0]+[x,y,z]
                s.put("BarnDrip"+str(j%2),lambda j=j:C.granary_course(71+j%2),u,v,b,z+3.97)
        front = r+(1.1 if wall else 0)
        u,v,_ = spin(a)@[0,-front+.16,0]+[x,y,z]
        s.door("velothi/"+slot,name,u,v,z,a,says={"home":"the Vandrels’ house","cure":"the brine room","calf":"up to the loft","barn":"the locked barn"}[slot])
        # A timber post instead of a bracket in hide.
        u,v,_ = spin(a)@[-1.68 if slot=="home" else 1.68,-front-.19,0]+[x,y,z]
        s.put("MarshSleeve",C.lantern_sleeve,u,v,a,z)
        s.lamp("post-"+slot,"post",u,v,z,a,colour=(1.,.31,.12))
    pad = unary_union(pads)
    assert pad.geom_type=="Polygon" and not pad.interiors
    road = pad.difference(unary_union(foundations))
    s.put("Crook",lambda:W.paving(road,z,thick=1.15,seed=72,gone=0.,cell=1.83),big=True)
    # Straight portions of the old hook. Leave breaks for the three
    # landings and for the washing place, where the bank is open.
    for side,runs in ((-1,[(-34.9,5),(-11.71,4),(8.1,1)]),
                      (1,[(-34.9,3),(-15.69,2),(-2.69,4)])):
        for start,count in runs:
            for j in range(count):
                yy=start+j*3.64
                v=(j+int(start))%6
                s.put("WetKerb"+str(v),lambda v=v:C.verge(57+v),
                      -6+side*1.57,yy+(3.64 if side<0 else 0),side*P/2,z)
    s.put("WetKerb0",lambda:C.verge(57),-4.91,-21.89,0,z)
    for j in range(7):
        s.put("TrackSlabs"+str(j),lambda j=j:C.flags(321+j),-6,-28.8+j*2.72,0.,z)
    return pad


def fields(pad):
    s.plants = []
    rng=np.random.default_rng(105)
    def plant(kind,x,y,h):
        s.plants.append(dict(id=f"paddy-{len(s.plants)}",kind=kind,at=[70*(x+260),70*(y+260),70*s.g(x,y)],turn=rng.uniform(-3,3),tall=h))
    for i,x in enumerate(np.arange(-23,23,1.37)):
        for j,y in enumerate(np.arange(-29,14,.71)):
            if i%8==5 or j%10==4 or rng.random()<.11:
                continue
            u,v=x+rng.uniform(-.054,.054),y+rng.uniform(-.061,.061)
            if -30<v< -19 and -13.42<u<.88:
                continue
            if pad.distance(Point(u,v))>.87:
                plant("rice",u,v,rng.uniform(.78,1.09))
    # The nearest beds have just been transplanted. Leave open water
    # between their short rows and the taller crop farther out.
    for x in (-12.7,-10.82,-8.94,-3.19,-1.31,.57):
        for j in range(4):
            y=-29.46+2.91*j
            if pad.distance(LineString([(x,y),(x,y+2.91)]))<.56:
                continue
            s.put("BedStake"+str(j%2),lambda j=j:C.paddy_mark(47+j%2),x,y-.08,0.,s.g(x,y))
            # The first length falls with the bank. Leave a sluice gap
            # before the next length and keep the channel by the road clear.
            edge=x+(-.58 if x< -6 else .58)
            if pad.distance(LineString([(edge,y),(edge,y+2.68)]))>.31:
                s.put("RiceWattle"+str(j==0),lambda j=j:C.bed_edge(min(j,1)),
                      edge,y,0.,s.g(edge,y))
            # Three distinct hills of transplanted seedlings between
            # markers. Preserve an open channel alongside every row.
            for k in range(3):
                for dx,dy in ((-.105,0.),(.091,-.103),(.017,.16)):
                    plant("rice",x+dx,y+.32+k*.96+dy,rng.uniform(.87,1.1))
    for side in (-1,1):
        for y in np.arange(-28.,13.,1.38):
            x=-6+side*rng.uniform(2.89,3.14)
            if pad.distance(Point(x,y))>.74:
                plant("leafy",x,y,rng.uniform(.75,1.17))
    for j in range(185):
        a=rng.uniform(0,2*P)
        d=rng.uniform(27,36)
        x,y=d*math.cos(a),d*math.sin(a)
        if pad.distance(Point(x,y))>3:
            k,lo,hi=[("tallpalm",6,11),("banana",4.2,9),("tree",9,13),("fern",.56,1.3),("flowering",1,3.4)][j%5]
            plant(k,x,y,rng.uniform(lo,hi))
    for j in range(65):
        q=pad.exterior.interpolate(rng.uniform(0,pad.length))
        x,y=q.x+rng.uniform(-1.9,1.9),q.y+rng.uniform(-1.9,1.9)
        if pad.distance(Point(x,y))>.65:
            plant("reed",x,y,rng.uniform(1.,2.1))


def bank():
    s.put("SortingHurdle",C.hurdle,-.78,-21.88,0.,z)
    s.put("DryHide",lambda:M.hide_rack(2.42,2.19,2,28,wet=True),.97,-17.74,P/2+.08,z,big=True)
    for i,(x,y,r,h) in enumerate(((-.78,-16.86,.71,.94),(-2.43,-16.76,.59,.78))):
        s.put(f"StoneTank{i}",lambda r=r,h=h,i=i:C.cistern(r,h,813+i*40),x,y,0,z)
        s.put(f"CooperBand{i}",lambda r=r,h=h:C.hoop(r,h),x,y,0,z)
    s.put("Jelly",lambda:M.vat(.71,.94,.83),-.78,-16.86,0,z)
    s.put("Brine",lambda:M.vat(.59,.78,.55),-2.43,-16.76,0,z)
    yard=Yard(s,"RiceBank","The washing place","the Vandrels","a place to scrape the hide and salt it by the ditch",
              (-4.35,-21.86,1.86,-15.94),(-4.18,-19.26,0,z),"room for a carrying pole from the brine to the road",z=z,ground=False)
    for i,k,x,y,a,why in [
        ("picking","ashlander basket",-3.66,-21.31,.4,"saltrice from the ditch"),
        ("bench","stool",-2.62,-21.27,.3,"the farmer’s mother sits to work"),
        ("water","tall jar",1.34,-19.62,1.57,"ditch water"),
        ("rush","ashlander basket",-2.93,-18.91,.34,"rushes for the vat lids"),
        ("skinsack","tied sack",-1.94,-18.53,.37,"the calf skins kept dry"),
        ("tray","small crate",-3.74,-17.49,.26,"rubbing stones"),
        ("salt","tied sack",-3.83,-16.51,.32,"coarse salt"),
        ("barrel","store barrel",1.17,-21.29,1.57,"the first of the spring jelly"),
        ("basket","woven urn",-.01,-18.77,0.,"shredded bark")]:
        yard.stand(i,k,x,y,a,why=why,z=z)
    yard.stand("table","small table",-.75,-21.,0,"table","the sorting board",z=z)
    yard.goods("knife","tools","a knife, a binding and a midday meal","iron dagger|leather strips|saltrice flatbread|beaker",on="table",amount="full")
    yard.hold("skins","Dragonborn.esm:01CD7C",-1.84,-20.06,z+.09,.64,"the dropped hide waiting to be bundled")


s.info=dict(title="Crooked Causeway",peoples=["velothi"],review=True,water=.04,radius=38,start=(-6.,-26.,z,0),
            line="The Vandrels cure netch hides over flooded rice. Follow the hook of the old road to their locked barn.",
            stands_for=["farm-m1-m64"],covers=[q[0] for q in requirements.R if len(q)>1 and "farm" in q[3].split()])
s.hour="dusk"
s.hours={"the washing place":"day","around the hook":"day"}
s.views={"the three skins":((-6.,-31.,3.37),(-5.2,-5.,3.32),19),
         "the washing place":((-4.,-20.74,2.18),(.37,-17.47,1.56),17),
         "around the hook":((9.8,22.,2.18),(12.,3.,2.4),22),
         "back across the rice":((13.74,8.32,2.18),(-10.,-4.,3.06),22)}
fields(hook())
bank()

home(s)
cure(s)
calf(s)
barn(s)
