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
            s.skins[name+"Cover"] = (r,h,wall)
            s.put(name+"Cover",lambda r=r,h=h,wall=wall:D.hide_dome(r,h,wall),x,y,a,z)
        else:
            foundations.append(box(x-3.84,y-3.84,x+3.84,y+3.84))
            s.put("SquareBarn",lambda:D.barn(8.,8.,4.2,1.5),x,y,a,z)
        front = r+(1.1 if wall else 0)
        u,v,_ = spin(a)@[0,-front+.16,0]+[x,y,z]
        s.door("velothi/"+slot,name,u,v,z,a,says={"home":"the Vandrels’ house","cure":"the brine room","calf":"up to the loft","barn":"the locked barn"}[slot])
        # A timber post instead of a bracket in hide.
        u,v,_ = spin(a)@[-1.68 if slot=="home" else 1.68,-front-.19,0]+[x,y,z]
        s.lamp("post-"+slot,"post",u,v,z,a,colour=(1.,.31,.12))
    pad = unary_union(pads)
    assert pad.geom_type=="Polygon" and not pad.interiors
    road = pad.difference(unary_union(foundations))
    s.put("Crook",lambda:W.paving(road,z,thick=1.15,seed=72,gone=0.,cell=1.83),big=True)
    return pad


def fields(pad):
    s.plants = []
    rng=np.random.default_rng(105)
    def plant(kind,x,y,h):
        s.plants.append(dict(id=f"paddy-{len(s.plants)}",kind=kind,at=[70*(x+260),70*(y+260),70*s.g(x,y)],turn=rng.uniform(-3,3),tall=h))
    for i,x in enumerate(np.arange(-23,23,1.12)):
        for j,y in enumerate(np.arange(-29,14,1.02)):
            if i%8==5 or j%10==4 or rng.random()<.11:
                continue
            u,v=x+rng.uniform(-.15,.15),y+rng.uniform(-.14,.14)
            if pad.distance(Point(u,v))>.87:
                plant("rice",u,v,rng.uniform(.72,1.10))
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
    s.put("DryHide",lambda:M.hide_rack(2.42,2.19,2,28),.97,-17.74,P/2+.08,z)
    s.put("Jelly",lambda:M.vat(.71,.94,.83),-.78,-16.86,0,z)
    s.put("Brine",lambda:M.vat(.59,.78,.55),-2.43,-16.76,0,z)
    yard=Yard(s,"RiceBank","The washing place","the Vandrels","a place to scrape the hide and salt it by the ditch",
              (-4.35,-21.86,1.86,-15.94),(-4.18,-19.26,0,z),"room for a carrying pole from the brine to the road",z=z,ground=False)
    for i,k,x,y,a,why in [
        ("picking","ashlander basket",-3.66,-21.31,.4,"saltrice from the ditch"),
        ("bench","stool",-2.62,-21.27,.3,"the farmer’s mother sits to work"),
        ("water","tall jar",1.34,-19.62,1.57,"ditch water"),
        ("salt","tied sack",-3.83,-16.51,.32,"coarse salt"),
        ("barrel","store barrel",1.17,-21.29,1.57,"the first of the spring jelly"),
        ("basket","woven urn",-.01,-18.77,0.,"shredded bark")]:
        yard.stand(i,k,x,y,a,why=why,z=z)
    yard.stand("table","small table",-.75,-21.,0,"table","the sorting board",z=z)
    yard.goods("knife","tools","a knife, a binding and a midday meal","iron dagger|leather strips|saltrice flatbread|beaker",on="table",amount="full")
    yard.hold("skins","Dragonborn.esm:01CD7C",.38,-19.54,z+.09,.64,"the dropped hide waiting to be bundled")


s.info=dict(title="Crooked Causeway",peoples=["velothi"],review=True,radius=38,start=(-6.,-26.,z,0),
            line="The Vandrels cure netch hides over flooded rice. Follow the hook of the old road to their locked barn.",
            stands_for=["farm-m1-m64"],covers=[q[0] for q in requirements.R if len(q)>1 and "farm" in q[3].split()])
s.hour="dusk"
s.hours={"the washing place":"day","around the hook":"day"}
s.views={"the three skins":((-6.87,-25.44,2.28),(-4.,-5.,2.85),17),
         "the washing place":((-4.,-20.74,2.18),(.37,-17.47,1.56),17),
         "around the hook":((9.8,22.,2.18),(12.,3.,2.4),22),
         "back across the rice":((13.74,8.32,2.18),(-10.,-4.,3.06),22)}
fields(hook())
bank()

home(s)
cure(s)
calf(s)
barn(s)
