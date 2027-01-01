"""The cooks on the old road. Coordinates in metres from the foot of the eating table."""
import math
import numpy as np

import bays
from lite import craft, wares, works
from lite.mesh import Mesh
from stock import BRICK, BRONZE, F, SILT, TRIM, W, PAVE, WHITE, WORN, slab
import works_ay


def _calyx(m, x, z, root, lip, height, n, colour):
    """Each rib of the salvaged bell opens into a curled leaf under its rim."""
    for i in range(n):
        a = math.tau*i/n
        fan = []
        for h, r, bulge, width in ((0,root-.015,0,.18),(.36,root,.05,.76),
                                   (.70,lip-.072,.11,.95),(.92,lip-.034,.071,.61),
                                   (1,lip-.02,0,.16)):
            t = a+np.array([-.97, .06, 1])*width*math.pi/n
            radius = r+np.array([0,bulge,0])
            fan.append(np.stack([x+radius*np.cos(t), radius*np.sin(t),
                                 np.full(3,z+height*h)], -1))
        v = np.linspace(*bays.band("plain"),5)
        u = i*.125+np.array([0,.026,.054])
        uv = np.stack(np.broadcast_arrays(u,v[:,None]), -1)
        for j in range(2):
            m.grid(TRIM,np.array(fan)[:,j:j+2],uv[:,j:j+2],
                   colour*np.tile([.68,1.13,.72],(5,1))[:,j:j+2])


def _till(m, half, colour):
    """Two shallow drawers carried on the shelf. The weighing stone faces +y."""
    for side in (-1,1):
        x = side*(half-.023)
        for i in (-1,1):
            craft.member(m,(x,.126*i,.206),(x,.126*i,.607),.246,.046,W,"board1",
                         up=(1,0,0),seed=i+7,col=colour*.83)
        # Bronze shoes bolt the shelf to each stone at the inner edge of the flute.
        craft.bent(m,[(side*(half+.16),.026,.38),(side*(half+.156),.026,.184),
                      (side*(half+.12),.026,.163),(side*(half-.14),.026,.163)],
                   .042,.016,BRONZE,"strap",up=(1,0,0),col=.69)
    craft.member(m,(-half,0,.624),(half,0,.624),.51,.05,W,"board0",col=colour)
    for z in (.221,.406):
        craft.member(m,(-half+.034,0,z),(half-.034,0,z),.473,.022,W,
                     "board1",seed=3,col=.58)
    for j,z in enumerate((.312,.501)):
        for y in (-.241,.253):
            craft.member(m,(-half+.044,y,z),(half-.044,y,z),.041,.18,W,
                         f"board{j}",seed=j,col=colour*(1-.16*j))
        for side in (-1,1):
            x = side*(half-.11)
            craft.member(m,(x,.278,z-.089),(x,.278,z+.089),.052,.015,BRONZE,
                         "strap",end="bar",up=(0,1,0),col=.79)
            for dz in (-.058,.058):
                craft.pin(m,(x,.26,z+dz),(x,.29,z+dz),.008,BRONZE,"worn")
        craft.turned(m,(0,.27,z),(0,1,0),[(0,.071),(.012,.067),(.02,.031),
                      (.044,.021),(.056,.041),(.068,.036)],BRONZE,"plate",12)
        craft.bent(m,[(x,y,z+dz) for x,y,dz in
                      ((-.023,.308,.008),(-.056,.322,-.009),(-.054,.348,-.047),
                       (0,.353,-.068),(.054,.348,-.047),(.056,.322,-.009),(.023,.308,.008))],
                   .016,.017,BRONZE,"worn",up=(0,0,1))


def _fire_course(m, radius, colour, g):
    """Bed both courses into a dark continuous core. Canted lips face the coals."""
    m.lathe(BRICK,(0,0,0),[(radius+.032,-.03),(radius+.032,.216),
            (radius-.051,.216),(radius-.051,.12)],32,col=.26,smooth=False)
    for j in range(2):
        for i in range(14):
            a = (i+.5*j)*math.tau/14
            r = radius+g.uniform(.063,.093)
            z = .104+.137*j+g.uniform(-.008,.009)
            low = -.03 if j==0 else .103
            inside = radius-.096
            # Each paired bevel retreats at the joint as well as at the lip.
            profile = [(inside+.015,low),(r-.02,low),(r,low+.015),
                       (r,z-.022),(r-.025,z),(inside+.022,z-.006),
                       (inside,z-.032),(inside+.005,low+.013)]
            material = BRICK if (i+2*j)%4 else WHITE
            side = np.array([(d*math.cos(t),d*math.sin(t),h)
                             for d,h in profile
                             for t in (a-.218,a+.218)]).reshape(-1,2,3)
            c = colour*g.uniform(.69,1.)
            for k,tint in enumerate((.5,.71,1.,1.14,.86,.57,.39,.35)):
                u,v = side[k-1]
                p,q = side[k]
                m.quad(material,u,v,q,p,None,c*tint)
            for pts in (side[:,0],side[::-1,1]):
                for k in range(1,len(pts)-1):
                    tri = pts[[0,k,k+1]]
                    uv = np.column_stack([np.linalg.norm(tri[:,:2],axis=1),tri[:,2]])/4
                    m.tris(material,tri,uv,c*.58)


def knees(w=3.60,d=2.76,high=2.88,fall=.35):
    """Socket the canopy uprights in salvaged capitals and brace both rails."""
    m = Mesh()
    for sx in (-1,1):
        # The west side screens the late sun. Cut the east fringe short by the smoke.
        q = sx*(w/2-.074)
        a,b = -d/2+.25,d/2-.25
        z = high-.12-.25*fall/d
        low = 2.11+.09*sx
        m.add(wares.mat([(q,a,high-fall-.12+.25*fall/d),(q,b,z),
                         (q+.055*sx,b-.034,low+.095),(q+.033*sx,a+.02,low)],
                        F,sag=.04,fringe=.093,out=(sx,0,0),seed=11+sx))
        for sy in (-1,1):
            x,y = sx*w/2,sy*d/2
            h = high-(fall if sy<0 else 0)
            foot=(x+.024*sx,y+.024*sy,0)
            bays.spun(m,foot,[(.145,-.035,"plain"),(.142,.072,"plain"),
                      (.112,.105,"mould"),(.097,.21,"flutes"),(.115,.25,"knots"),
                      (.11,.28,"mould"),(.038,.28,"plain")],12,col=.78)
            craft.turned(m,(*foot[:2],.267),(0,0,1),
                         [(0,.081),(.039,.066),(.062,.069)],BRONZE,"strap",10,col=.73)
            for axis,end in enumerate(((x-.57*sx,y-.104*sy,h),
                                       (x-.104*sx,y-.58*sy,h-.12-.58*sy*fall/d))):
                start = np.array([x,y,h-.49-.09*axis])
                works.pole(m,start,end,.041,W,col=.85,seed=axis+4)
                craft.bind(m,start*.2+np.array(end)*.8,end-start,.04,3,F,.01)
            craft.bind(m,(x,y,h-.51),(0,0,1),.073,5,F,.012)
    return m


def plinth(w=1.24, d=1.14, height=.78, colour=.91):
    """A column base turned upside down. The squared stone takes a full setting."""
    m = Mesh()
    h = height-.15
    bays.spun(m,(0,0,0),[(.39,-.026,"plain"),(.38,.04,"plain"),(.3,.09,"mould"),
        (.29,h-.23,"flutes"),(.32,h-.16,"mould"),(.45,h-.09,"knots"),
        (.46,h-.035,"plain"),(.51,h+.01,"mould")],24,col=colour)
    _calyx(m,0,h-.27,.293,.46,.235,16,colour)
    slab(m,WORN,-w/2,-d/2,w/2,d/2,h,height,.027,colour,under=True)
    m.solid((0,0,h/2),(.68,.68,h))
    m.solid((0,0,h+.075),(w,d,.15))
    return m


def weighing(w=2.35, d=.82, colour=.84):
    """A lintel on two capitals. Its recessed lower board stays clear of high water."""
    m = Mesh()
    for x in (-w*.33,w*.33):
        bays.spun(m,(x,0,0),[(.29,-.04,"plain"),(.31,.06,"plain"),(.22,.16,"mould"),
            (.19,.53,"flutes"),(.26,.59,"plain"),(.32,.66,"knots"),(.33,.73,"mould")],18,col=colour)
        _calyx(m,x,.46,.203,.322,.224,12,colour)
        m.solid((x,0,.36),(.49,.49,.72))
    for i in (-1,1):
        craft.member(m,(-w*.34,i*.135,.19),(w*.34,i*.135,.19),.26,.055,W,"board1",seed=i+2)
    _till(m,w*.33-.348,colour)
    slab(m,TRIM,-w/2,-d/2,w/2,d/2,.72,.875,.018,colour,under=True,row=bays.band("script"))
    slab(m,WORN,-w/2-.02,-d/2-.02,w/2+.02,d/2+.02,.866,.93,.012,colour,under=True)
    m.solid((0,0,.825),(w,d,.21))
    return m


def cook(radius=.53, height=1.94, colour=.78):
    """Fixed masonry, with a three-pole suspension over the bed of ash."""
    m, g = Mesh(), bays.rng("pot-hook")
    _fire_course(m,radius,colour,g)
    m.poly(SILT,[(radius*math.cos(a),radius*math.sin(a),.13) for a in np.arange(18)*math.tau/18],None,.20)
    m.solid((0,0,.115),(1.19,1.19,.23))
    for n in range(3):
        a=math.tau*n/3+math.pi/2
        foot=np.array([(radius+.23)*math.cos(a),(radius+.23)*math.sin(a),-.13])
        works.pole(m,foot,-.13*foot+[0,0,height+.17],.056,W,seed=n,col=.57)
        axis = -.13*foot+[0,0,height+.17]-foot
        craft.turned(m,foot+.09*axis,axis,[(0,.062),(.025,.069),(.113,.058),
                     (.13,.064),(.152,.061)],BRONZE,"strap",10,col=.55)
    craft.bind(m,(0,0,height-.08),(0,0,1),.099,5,F,.016)
    craft.chain(m,[(0,0,height-.09),(0,0,.84)],BRONZE,"bar",link=.135,bar=.015,col=.45)
    craft.bent(m,[(x,0,z) for x,z in ((.012,.813),(.034,.854),(.02,.879),
               (-.015,.88),(-.036,.854),(-.03,.814),(.027,.755),(.044,.701),
               (.032,.664),(-.009,.648),(-.054,.664),(-.066,.71))],
               .024,.03,BRONZE,"bar",up=(1,0,0),taper=.62,col=.64)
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
    # Darken the inner joints and flare the heel against a kick from the fire.
    m.shade(lambda p,n: 1-.64*np.exp(-((p[:,0]/.69)**2+(p[:,2]/.86)**2))*(p[:,1]<0))
    for side in (-1,1):
        x = side*(w/2-.123)
        for y,depth,z,t,row in ((-.116,.30,-.031,.18,"plain"),
                                (-.094,.266,.17,h-.15,"flutes"),
                                (-.103,.322,h-.16,h+.009,"knots")):
            slab(m,TRIM,x-depth/2,y-depth/2,x+depth/2,y+depth/2,z,t,.014,.76,
                 under=True,row=bays.band(row))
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
            from stock import FLOOD
            mat=FLOOD if (2*i+3*j)%7 in (1,2,4) else PAVE
            slab(m,mat,a,y,b,y+depth/8,-.23,g.uniform(-.012,0),
                 g.uniform(.01,.026),colour*g.uniform(.43,1.06))
    m.solid((0,0,-.115),(width,depth,.23))
    return m


def seat():
    """Granite seats reused beside the cook fire, blackened below the lip."""
    from stock import FLOOD
    m=works_ay.bench()
    for p,uv,c,n in m.parts[WHITE]:
        x,y,z=p.transpose(2,0,1)
        wear=np.clip(.27+.44*(z>.41)+.23*np.sin(x*8+1.2*y)+.19*np.sin(x*25-10*y),.17,1.)
        c*=wear[...,None]*[1.,.93,.82]
    m.parts[FLOOD]=m.parts.pop(WHITE)
    return m


def yard(p,x,y,z,*,prefix="",owner="the family",shade=True):
    """Allow 7.6 by 6.2 m, counter north, dining approach south, hearth east."""
    from sets import CATALOGUE
    def put(key,make,u,v):
        p.put(key,make,x+u,y+v,z)
    z += .045
    put("AyRiverApron",court,.95,.95)
    if shade:
        put("AyRiverKnees",knees,0,0)
        put("AyRiverMat",lambda:works.canopy(3.60,2.76,F,"mat",W,F,high=2.88,seed=9),0,0)
    put("AyYardFirePit",cook,3.35,.85)
    p.fires.append(dict(id=prefix+"yard-fire",kind="cook",at=[x+3.35,y+.85,z+.14],
                        width=.79,light=True,fixture="AyYardFirePit"))
    put("AyRiverShield",windbreak,3.35,2.02)
    for i in (-1,1):
        p.thing(prefix+("west" if i<0 else "east"),"AySmokeBench",seat,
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
