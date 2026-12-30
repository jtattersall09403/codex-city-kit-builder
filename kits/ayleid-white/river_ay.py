"""The cooks on the old road. Coordinates in metres from the foot of the eating table."""
import math
import numpy as np

import bays
from lite import craft, works
from lite.mesh import Mesh
from stock import BRICK, BRONZE, F, SILT, TRIM, W, PAVE, WHITE, WORN, slab
import works_ay


def plinth(w=1.24, d=1.14, height=.78, colour=.91):
    """A column base turned upside down. The squared stone takes a full setting."""
    m = Mesh()
    h = height-.15
    bays.spun(m,(0,0,0),[(.39,0,"plain"),(.38,.04,"plain"),(.3,.09,"mould"),
        (.29,h-.23,"flutes"),(.32,h-.16,"mould"),(.45,h-.09,"knots"),
        (.46,h-.035,"plain"),(.51,h+.01,"mould")],24,col=colour)
    slab(m,WORN,-w/2,-d/2,w/2,d/2,h,height,.027,colour,under=True)
    m.solid((0,0,h/2),(.68,.68,h))
    m.solid((0,0,h+.075),(w,d,.15))
    return m


def weighing(w=2.35, d=.82, colour=.84):
    """A lintel on two capitals. Its recessed lower board stays clear of high water."""
    m = Mesh()
    for x in (-w*.33,w*.33):
        bays.spun(m,(x,0,0),[(.29,0,"plain"),(.31,.06,"plain"),(.22,.16,"mould"),
            (.19,.53,"flutes"),(.26,.59,"plain"),(.32,.66,"knots"),(.33,.73,"mould")],18,col=colour)
        m.solid((x,0,.36),(.49,.49,.72))
    for i in (-1,1):
        craft.member(m,(-w*.34,i*.135,.19),(w*.34,i*.135,.19),.26,.055,W,"board1",seed=i+2)
    slab(m,TRIM,-w/2,-d/2,w/2,d/2,.72,.875,.018,colour,under=True,row=bays.band("script"))
    slab(m,WORN,-w/2-.02,-d/2-.02,w/2+.02,d/2+.02,.866,.93,.012,colour,under=True)
    m.solid((0,0,.825),(w,d,.21))
    return m


def cook(radius=.53, height=1.94, colour=.78):
    """Fixed masonry, with a three-pole suspension over the bed of ash."""
    m, g = Mesh(), bays.rng("pot-hook")
    for j in range(2):
        for i in range(12):
            a = (i+.5*j)*math.tau/12
            x,y = radius*math.cos(a), radius*math.sin(a)
            bays.block(m,(x,y,.014+.105*j),g,.185,BRICK if i%3 else WHITE,colour*(.7+.2*j))
    m.poly(SILT,[(radius*math.cos(a),radius*math.sin(a),.13) for a in np.arange(18)*math.tau/18],None,.20)
    m.solid((0,0,.115),(1.19,1.19,.23))
    for n in range(3):
        a=math.tau*n/3+math.pi/2
        foot=np.array([(radius+.23)*math.cos(a),(radius+.23)*math.sin(a),-.13])
        works.pole(m,foot,-.13*foot+[0,0,height+.17],.056,W,seed=n,col=.57)
    craft.bind(m,(0,0,height-.08),(0,0,1),.099,5,F,.016)
    craft.chain(m,[(0,0,height-.09),(0,0,.84)],BRONZE,"bar",link=.135,bar=.015,col=.45)
    return m


def windbreak(w=2.48, courses=8):
    m = Mesh()
    for j in range(courses):
        n=5+j%2
        edge=np.linspace(-w/2,w/2,n+1)
        if j%2:
            edge[1:-1]=np.linspace(-.4*w,.4*w,5)
        for i,(a,b) in enumerate(zip(edge,edge[1:])):
            slab(m,BRICK,a,-.20,b,.2,j*.137-.04,(j+1)*.137-.04,.008,.72+.05*((j+i)%4))
    h=courses*.137-.04
    slab(m,TRIM,-w/2-.06,-.28,w/2+.06,.28,h,h+.15,.021,.91,True,bays.band("knots"))
    m.solid((0,0,h/2+.07),(w,.47,h+.16))
    return m


def court(width=7.60, depth=6.2, colour=.82):
    """Reused road slabs. Stagger the joints below the feet of the table."""
    m, g = Mesh(), bays.rng("river apron")
    for j in range(8):
        ends=np.linspace(-width/2,width/2,8+j%2)
        ends[1:-1]+=g.uniform(-.13,.13,len(ends)-2)
        y=depth*(j/8-.5)
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            slab(m,PAVE,a,y,b,y+depth/8,-.23,g.uniform(-.012,0),
                 g.uniform(.01,.026),colour*g.uniform(.76,1.06))
    m.solid((0,0,-.115),(width,depth,.23))
    return m


def yard(p,x,y,z,*,prefix="",owner="the family",shade=True):
    """Allow 7.6 by 6.2 m, counter north, dining approach south, hearth east."""
    from sets import CATALOGUE
    def put(key,make,u,v):
        p.put(key,make,x+u,y+v,z)
    z += .045
    put("AyRiverApron",court,.95,.95)
    if shade:
        put("AyRiverMat",lambda:works.canopy(3.60,2.76,F,"mat",W,F,high=2.88,seed=9),0,0)
    put("AyYardFirePit",cook,3.35,.85)
    p.fires.append(dict(id=prefix+"yard-fire",kind="cook",at=[x+3.35,y+.85,z+.14],
                        width=.79,light=True,fixture="AyYardFirePit"))
    put("AyRiverShield",windbreak,3.35,2.02)
    for i in (-1,1):
        p.thing(prefix+("west" if i<0 else "east"),"AyBench",works_ay.bench,
                x+1.93*i,y,z,i*math.pi/2,role="seat",size=(1.6,.46,.44),
                why="The family share a bench on either side of the old capital.",
                tried="The held seats have timber legs that rot in flood water.",owner=owner)
    for row,make,key,offset,top,size in zip(CATALOGUE["people"]["gideon-frontier"]["rooms"]["yard"]["stations"],
            (plinth,weighing),("AyInvertedCapital","AyRiverCounter"),(0.,3.4),
            ((1.14,1.04,.78),(2.24,.74,.93)),((1.24,1.14,.78),(2.39,.86,.93)),strict=True):
        name=prefix+row["id"]
        p.thing(name,key,make,x,y+offset,z,math.pi if offset else 0.,top=top,size=size,owner=owner,
                why=row["why"],tried="The held tables lack the carved stones of the ruined causeway.")
        p.goods(name,row["items"],row["why"],row["goods"],"some",owner)
    for side,word in (("left","tall jar"),("right","tied sack")):
        p.held(prefix+side,word,"store",{"at":prefix+"weighing","side":side,"gap":.14},
               "Creek water and a sack of chips from the road, for washing salvage.",owner=owner,must=True)
    p.free.append(dict(id=prefix+"stair",at="zone:yard",wall="e",why="Keep the side open where the stair to the old road passes the fire."))
    return p
