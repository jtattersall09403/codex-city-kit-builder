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
        p.put("AyDrawnShade"+("E" if hand>0 else "W"),
              lambda:shade(hand,drop=1.61+.11*hand,seed=5+hand),hand*1.61,-4.54,z+2.42)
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
    for hand in (-1,1):
        drift=[]
        for j in ((5,6,14,15,24,25) if hand>0 else (7,8,12,18,20,28)):
            drift.append((hand*1.026,-9.25+9.25*(j+.39)/32,
                          5.83*(j+1)/32+.106,.22+.024*(j%4)))
        p.put("AyStairTufts"+("E" if hand>0 else "W"),
              lambda:greens(drift),11.68,-2.8,z)
    # Along the verge of the bend the path flags stand 36–68 mm high.
    verge=[]
    for j in (1,2,4,8,9,11,13):
        d=j*.55
        verge.append((.26*math.sin(.77*d),d+.19,.012,.18+.063*(j%3)))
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


def shade(hand, width=1.12, drop=1.63, draw=.51, seed=7):
    """A reed-dyed rain curtain gathered to a post. Origin at beam centre.

    Face the yard along -Y. Draw is the distance from the centre of
    the open curtain to the tie, positive towards the outer post.
    """
    from stock import CLOTH
    m=Mesh()
    u=np.linspace(-.5,.5,37)
    rows=[]
    for v in np.linspace(0,1,23):
        bunch=min(v/.68,1.)
        gather=bunch*bunch*(3.-2.*bunch)
        flare=max(0,v-.68)/.32
        reach=width*(1.-.84*gather+.17*flare)
        fold=np.sin(36*u+seed+v*1.43)+.27*np.cos(61*u+seed-v)
        x=hand*(draw*gather-.061*flare)+reach*u
        y=-.146+(.048-.021*gather)*fold-.081*np.sin(math.pi*bunch)
        z=-drop*v-.093*flare*(.5-hand*u)+.021*np.sin(16*u+seed)*flare
        rows.append(np.stack((x,y,z),1))
    uv=np.stack(np.meshgrid(.38+width*u/4,np.linspace(.01,.24,len(rows))),2)
    tone=np.tile(.84+.13*np.sin(36*u+seed),(len(rows),1))
    tone[[-5,-3,1]]*=.56
    for back in (True,False):
        m.grid(CLOTH,rows,uv,tone,back=back)
    for j in (0,-1):
        craft.rope(m,[row[j] for row in rows],.009,F,sides=4)
    for j in range(0,len(u),6):
        x,y,z=rows[0][j]
        craft.rope(m,[(x,y,-.025),(x,-.125,.105),(x,.105,.115),
                      (x,.111,-.113),(x,-.118,-.111),(x,y,-.025)],.013,F,sides=5)
    tie=(hand*draw,-.146,-drop*.68)
    craft.lashing(m,tie,(0,0,1),width*.195,.098,4,.012,F,up=(0,1,0))
    for i in range(2):
        x,y,z=tie
        x+=hand*(.046+.034*i)
        craft.rope(m,[(x,y-.044,z),(x+.048,y-.09,z-.07),
                      (x+.026,y-.112,z-.16-i*.15)],.013,F,sides=6)
        craft.bind(m,(x+.026,y-.112,z-.16-i*.15),(0,0,1),.019,3,F,.009,6)
    return m


def wayside(start,end,soil,seed,*,width=.31,rush=.34,density=3.8):
    """Flood wrack along the left of a flagstone run, in local metres."""
    import arches_ay as stone
    import roots_ay as roots
    m=Mesh()
    c=bays.m_cover(m)
    g=bays.rng(f"wrack {seed}")
    a,b=np.asarray(start),np.asarray(end)
    length=np.linalg.norm(b-a)
    along=(b-a)/length
    normal=along[::-1]*[-1.,1.]
    for t in np.linspace(.04,.96,round(length*density)):
        if g.random()<.14:
            continue
        u=t*length
        size=g.uniform(.62,1.51)
        x,y=a+along*(u+g.uniform(-.098,.098))+normal*width*(.43+.5*math.sin(u*2.4)+g.uniform(-.45,.67))
        z=soil(x,y)
        # The outermost plants follow the actual terrain. Tilt the
        # washing stain and grit across the irregular line of paving.
        mat=Mesh()
        stone._wash(mat,g,0,0,.26*size,width*size,3)
        for rows in mat.parts.values():
            for p,_,col,_ in rows:
                p[:,:,2]*=1.57
                col*=[.64,.68,.43]
        m.add(mat,at=(x,y,z),yaw=math.atan2(*along[::-1]))
        foot=np.array([x,y,z+.019])
        if g.random()<.8:
            roots._wash(c,g,foot,np.r_[along,0.],np.r_[normal,0.],size*.63,.105)
        if g.random()<.58:
            roots._rosette(c,g,foot,rush*size*g.uniform(.43,1.04))
    return m
