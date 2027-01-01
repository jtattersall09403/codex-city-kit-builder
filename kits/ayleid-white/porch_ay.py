"""Mending the creek nets under the eaves of the occupied causeway."""
import math

import numpy as np

import bays
from lite import craft
from lite.mesh import Mesh
from stock import W, F


def line(hand):
    """A rail pegged to the post and let into the brick, with drying cord."""
    m=Mesh()
    x=hand*2.38
    craft.member(m,(x,-1.88,1.97),(x,.065,1.97),.098,.091,W,"beam1")
    for y in (-1.88,-.03):
        craft.member(m,(x-.144,y,1.98),(x+.144,y,1.98),.039,.048,W,"edge")
    for z in (1.84,2.05,.32):
        craft.lashing(m,(x,-1.89,z),(0,0,1),.18,.18,3,.013,F,up=(0,1,0))
    g=bays.rng(f"drying line {hand}")
    for i in range(3 if hand<0 else 1):
        y=-.39-i*.39
        drop=g.uniform(.46,.87)
        # A loop passes across the top of the rail and hangs on either
        # side. Slightly unequal lengths keep the lower bights separate.
        for j in range(3):
            a=y+.034*j
            radius=.078+j*.015
            length=drop+j*.029
            pts=[]
            for t in np.linspace(0.,math.tau,17):
                u=math.sin(t)
                h=.5-.5*math.cos(t)
                pts.append((x+radius*math.copysign(abs(u)**.48,u),
                            a+.068*h+.028*math.sin(2*t),2.043-length*h))
            craft.rope(m,pts,.015,F,sides=5,col=g.uniform(.54,.97),tail=False)
        craft.lashing(m,(x,y+.048,1.79),(0,0,1),.224,.128,2,.013,F,up=(0,1,0))
    return m


def fit(p,z):
    """A seated repair place west of the door, dry fuel on the east."""
    for hand in (-1,1):
        p.put("AyHanks"+("E" if hand>0 else "W"),lambda:line(hand),0,-2.65,z)
    for name,word,role,x,y,w,d,why in (
            ("mender","short street bench","seat",-1.98,-3.54,.8,1.39,"A dry seat to splice the broken nets."),
            ("kindling","short firewood","store",1.96,-3.32,.8,.96,"Split oak kept dry for the hearth."),
            ("twigs","unfinished basket","store",1.63,-4.19,.7,.72,"The children fill the basket with shavings.")):
        # Use the centres of the three dry bays. There are no side walls
        # here, and looking for one would lead as far as the yard hearth.
        zone="porch-"+name
        p.zones.append(dict(zone=zone,lo=[x-w/2,y-d/2,z],hi=[x+w/2,y+d/2,z+2.24]))
        p.held(name,word,role,{"middle":"zone:"+zone,"faces":"e" if x<0 else "w"},why,owner="the family")


def greens(at):
    """Little beds of sword fern in silt caught by broken paving."""
    import roots_ay as roots
    import arches_ay as stone
    m=Mesh()
    g=bays.rng("paving silt")
    for x,y,z,size in at:
        soil=Mesh()
        stone._wash(soil,g,0.,0.,size*1.81,size*.76,7)
        for material,rows in soil.parts.items():
            for p,uv,c,n in rows:
                p[:,:,2]*=2.25
                m.tris(material,p+[x,y,z],uv+[x*.27,y*.27],c*[.67,.73,.51])
        for i in range(3):
            root=np.array([x+size*.47*(i-1),y,z+.026])
            roots._rosette(bays.m_cover(m),g,root,size*g.uniform(.48,1.23))
    return m


def footing(p,z):
    """Windblown silt gathers on the sheltered side of each riser."""
    steps=[]
    for j in (4,9,10,16,19,21,22,27,30):
        x=.99*(-1 if j%3 else 1)
        steps.append((x,-9.25+9.25*(j+.65)/32,5.83*(j+1)/32+.105,.098+.023*(j%4)))
    p.put("AyStairBrake",lambda:greens(steps),11.68,-2.8,z)
    # Along the verge of the bend the path flags stand 36–68 mm high.
    verge=[]
    for j in (1,2,4,8,9,11,13):
        d=j*.55
        verge.append((.26*math.sin(.77*d),d+.19,.012,.24+.12*(j%3)))
        if j%2:
            verge.append((.26*math.sin(.77*d)+.54+.36*(j%2),d,.019,.15))
    p.put("AyBendBrake",lambda:greens(verge),-6.19,-15.91,z,-.47)


def threshold():
    """Scuffed step and iron boot scrape at the loft door."""
    import arches_ay as stone
    from stock import BRONZE, FLOOD, slab
    m,g=Mesh(),bays.rng("step in from the rain")
    for j in range(3):
        x=.69*j
        edges=[-1.11,-.58,.23,1.08] if j%2==0 else [-.94,-.21,.51,1.12]
        for a,b in zip(edges,edges[1:]):
            stone._flag(m,g,x+.012,x+.683,a+.009,b-.009,-.018,True)
        for y in (edges[0],edges[-1]):
            stone._wash(m,g,x+.33,y,.29,.19,9)
    for y in (-1.33,1.33):
        slab(m,FLOOD,.032,y-.18,.48,y+.18,-.08,.19,.03,.61)
        for x in (.11,.38):
            craft.member(m,(x,y,.166),(x,y,.345),.034,.048,BRONZE,"bar",up=(1,0,0))
        craft.member(m,(.089,y,.324),(.41,y,.324),.054,.051,BRONZE,"bar")
    return m
