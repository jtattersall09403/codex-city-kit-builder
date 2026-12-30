"""Courses compacted into the walls of a book slide. Metres, north downhill.

All relief belongs to the building. No separate readable book or other pickup.
Straight runs, bends and forks share the same spring and 2.8 m mouth.
"""
import math

import numpy as np

import bays
import works_ay as W
from lite.mesh import Mesh
from stock import BOOK, DARK, SILT, TRIM, WHITE, CLOTH, slab

# UV islands of the first two rows of sheets_ay.books (from the sheet's foot).
PAGES = ((.003, .127), (.529, .655))
CORDS = ((.132, .258), (.27, .371), (.39, .518), (.762, .882))
SPRING = 2.18


def courses(length, height, stratum="books", seed=0, sides=8):
    """The flat development of the intrados. +Y points into the room.
    Bound sheets have swollen fore-edges, rolls curl in on their axes,
    and the last hard clay is pressed into leaf-shaped seals.
    """
    g = bays.rng(f"under{seed}{stratum}")
    wear = bays.rng(f"parchment{seed}")
    mat = {"clay":SILT,"books":BOOK,"rolls":WHITE}[stratum]
    faces, maps, tones = [], [], []
    def quad(a, b, c, d, uv, col):
        faces.append((a, b, c, d))
        maps.append(uv)
        tones.append(col)

    clay = (.96, .52, .28)
    h = dict(books=.144, rolls=.214, clay=.38)[stratum]
    n = max(1, round(height/h))
    z = np.r_[0., np.cumsum(g.uniform(.85,1.15,n))]
    z *= height/z[-1]
    for row,(bottom,top) in enumerate(zip(z,z[1:])):
        high = top-bottom
        w = dict(books=.46, rolls=.54, clay=.31)[stratum]
        x = 0.
        while x<length-.0001:
            end = min(length, x+g.uniform(.72,1.27)*w)
            if length-end<.45*w:
                end = length
            deep = g.uniform(.045,.146)
            page = stratum=="rolls" or g.random()<.30
            if stratum=="clay":
                uv = [(u/3,v/3) for u,v in ((end,bottom),(x,bottom),(x,top),(end,top))]
                col = np.array(clay)*g.uniform(.65,1.04)
            else:
                a,b = (PAGES if page else CORDS)[g.integers(2 if page else 4)]
                if stratum=="rolls":
                    a,b = PAGES[0]
                uv = [(b,.97),(a,.97),(a,.998),(b,.998)]
                col = np.array((1.,.94,.8) if page else (1.,1.,1.))*g.uniform(.72,1.)
                if stratum=="rolls":
                    col = np.array([1.,.87,.57])*g.uniform(.85,1.)
                    uv = [(u/4,v/4) for u,v in ((end,bottom),(x,bottom),(x,top),(end,top))]
            # The large backing faces meet exactly. Four broken shoulders turn
            # back from each compressed front into the dark seam.
            e = .016 if stratum=="clay" else .005
            j = g.uniform(-e*.7,e*.7)
            back = [(end,-.028,bottom),(x,-.028,bottom),(x,-.028,top),(end,-.028,top)]
            front = [(end-e,deep,bottom+e+j),(x+e,deep,bottom+e-j),(x+e,deep,top-e-j),(end-e,deep,top-e+j)]
            for k in range(4):
                l = (k+1)%4
                quad(back[k],back[l],front[l],front[k],uv,col*(.72 if k==2 else .42))
            if stratum=="rolls" and g.random()<.23:
                quad(*front,uv,col*.13)
                count = max(1,round((end-x)/high))
                for i in range(count):
                    cx = x+(i+.5)*(end-x)/count
                    cz = (top+bottom)/2
                    r = min(high,(end-x)/count)*wear.uniform(.34,.488)
                    phase = wear.uniform(0,math.tau)
                    lip = wear.uniform(.023,.092)
                    skew = wear.uniform(-.22,.24)
                    def curl(a, s, y):
                        a += phase
                        return cx+r*s*math.cos(a), deep+y, cz+r*s*math.sin(a)*(1-abs(skew))
                    # Follow a single torn sheet into its own shadow. The
                    # outside turn overlaps the first and peels off the roll.
                    n = max(10,sides)
                    for j in range(n+3):
                        a,b = j*math.tau/n,(j+1)*math.tau/n
                        u,v = 1.-.49*j/n,1.-.49*(j+1)/n
                        back = -.014 if j<n else .004
                        h = lip*(1.-.42*j/n)
                        t = h+wear.uniform(-.006,.007)
                        quad(curl(a,u,h),curl(b,v,t),curl(b,v,back),curl(a,u,back),uv,col*(.67 if j>=n else 1.))
                        quad(curl(b,v,t),curl(a,u,h),curl(a,u-.102,h-.004),curl(b,v-.102,t-.004),uv,col*1.17)
            elif stratum=="clay":
                quad(*front,uv,col)
                cx,cz = (x+end)/2,(top+bottom)/2
                for k in range(3):
                    p = cz+(k-1)*high*.19
                    for sign in (-1,1):
                        A,B = (cx,deep+.002,p-.026),(cx+sign*(end-x)*.26,deep+.001,p+.057)
                        C,D = (cx+sign*.032,deep+.019,p+.024),(cx+sign*.034,deep+.003,p-.005)
                        quad(*( (A,D,B,C) if sign==1 else (C,B,D,A) ),uv,col*.77)
            else:
                amount = .041 if stratum=="rolls" else (.007 if page else .019)
                a,b,c,d = front
                for t,u in ((0,.5),(.5,1)):
                    def mid(left,right,v):
                        return np.array(left)*(1-v)+np.array(right)*v+[0,amount*math.sin(v*math.pi),0]
                    quad(mid(a,d,t),mid(b,c,t),mid(b,c,u),mid(a,d,u),
                         uv if stratum=="rolls" else [(uv[0][0],.97+.028*t),(uv[1][0],.97+.028*t),(uv[2][0],.97+.028*u),(uv[3][0],.97+.028*u)],col)
                # Close both ends of the cambered face against its two cheeks.
                quad(a,mid(a,d,.5),d,d,uv,col*.58)
                quad(b,c,mid(b,c,.5),b,uv,col*.58)
            x = end
    ix = (0,1,2,0,2,3)
    m = Mesh()
    m.tris(mat,np.asarray(faces)[:,ix],np.asarray(maps)[:,ix],np.repeat(np.asarray(tones)[:,None,:],6,1))
    return m


def members(length=2.8, drop=0., stratum="books", seed=0, fork=0, radius=1.4, bend=0.):
    """North from the foot of the local Y axis. Fork -1 left, +1 right.
    Positive bend turns left. With R = length / bend, join at
    (R*(cos(bend)-1), R*sin(bend), -drop), yaw bend, in local metres.
    Fork on a straight landing so its threshold stays level.
    """
    if fork and (bend or drop):
        raise ValueError("Set the fork on a straight landing")
    # All members take the same origin, so either cheek and the whole
    # flight can be exchanged independently of the two halves of the vault.
    flight = Mesh()
    cheeks = {s:Mesh() for s in (-1,1) if s!=fork}
    crown = {s:Mesh() for s in (-1,1)}
    m = flight
    n = max(1, round(drop/.15) if drop else round(length/.72))
    pitch = length/n
    for i in range(n):
        y,z = pitch*i,-drop*(i+1)/n
        x = (-.28,.34,.02)[(seed+i)%3]
        for lo,hi in ((-radius,x),(x,radius)):
            slab(m,DARK,lo,y,hi,y+pitch,z-.26,z,.013,.92)
        m.solid((0,y+pitch/2,z-.13),(2*radius,pitch,.26))
    # Above a fork the arch continues. Its other leg opens at the spring.
    for sign in (-1,1):
        if sign==fork:
            continue
        m = cheeks[sign]
        for i in range(n):
            y,z = pitch*(i+.5),-drop*(i+.5)/n
            m.solid((sign*(radius+.025),y,z+1.06),(.26,pitch,2.62))
        # A small skirt seals the triangular throat below each tread nose.
        x = sign*(radius+.018)
        P = [(x,0.,-.28),(x,length,-drop-.28),(x,length,.13-drop),(x,0.,.13)]
        bays.toward(m,DARK,P,(0,0,0),.56)
    # Each half barrel springs from its matching cheek and bears at the crown.
    for sign,m in crown.items():
        count = n if drop or bend else 1
        for i in range(count):
            m.solid((sign*radius/2,length*(i+.5)/count,SPRING+radius+.05-drop*(i+.5)/count),
                    (radius,length/count,.28))
    half = radius*math.pi/2
    middle = SPRING+half
    cap = "rolls" if stratum=="clay" else "books"
    panels = [(0,SPRING,stratum,cheeks.get(1)), (SPRING,middle,cap,crown[1]),
              (middle,middle+half,cap,crown[-1]), (middle+half,2*middle,stratum,cheeks.get(-1))]
    for i,(a,b,kind,m) in enumerate(panels):
        if m is None:
            continue
        # New seeds on alternate halves avoid a continuous seam in the page colours.
        panel = courses(length,b-a,kind,seed*3+(0,1,29,2)[i],sides=7 if kind=="rolls" else 8)
        for mat,(P,U,C,_) in panel.merged().items():
            along, deep, s = P[...,0], P[...,1], P[...,2]+a
            theta = np.clip((s-SPRING)/radius,0,math.pi)
            x = (radius-deep)*np.cos(theta)
            z = SPRING+(radius-deep)*np.sin(theta)+np.minimum(0,s-SPRING)-np.maximum(0,s-SPRING-radius*math.pi)
            m.tris(mat,np.stack([x,along,z-drop*along/length],-1),U,C)
    for sign,m in cheeks.items():
        x = sign*(radius+.035)
        bays.toward(m,DARK,[(x,0,-.25),(x,length,-drop-.25),(x,length,SPRING-drop),(x,0,SPRING)],(0,0,0),.18)
    theta = np.linspace(0,math.pi,25)
    arc = np.column_stack(((radius+.035)*np.cos(theta),np.zeros(len(theta)),SPRING+(radius+.035)*np.sin(theta)))
    for i,(a,b) in enumerate(zip(arc,arc[1:])):
        bays.toward(crown[1 if i<12 else -1],DARK,[a,b,b+(0,length,-drop),a+(0,length,-drop)],(0,0,1),.18)
    pieces = {"Flight":flight, "VaultL":crown[-1], "VaultR":crown[1]}
    for sign,m in cheeks.items():
        pieces["SideL" if sign<0 else "SideR"] = m
    if bend:
        # Horizontal curved arc, with the same set of section planes at the joints.
        R = length/bend
        if abs(R)<radius*2:
            raise ValueError("Lengthen a tight bend")

        def follow(P):
            t = P[...,1]/R
            rho = R+P[...,0]
            return np.stack((rho*np.cos(t)-R, rho*np.sin(t), P[...,2]),-1)

        for key,m in pieces.items():
            out = Mesh()
            for mat,(P,U,C,_) in m.merged().items():
                out.tris(mat,follow(P),U,C)
            # The outside end of a tread is longer. Hulls hold both corners.
            corners = np.array(np.meshgrid(*[[-.5,.5]]*3)).reshape(3,-1).T
            for x,y,z,w,d,h,_ in m.boxes:
                out.hull(follow(corners*[w,d,h]+[x,y,z]))
            pieces[key] = out
    return pieces


def run(length=2.8, drop=0., stratum="books", seed=0, fork=0, radius=1.4, bend=0.):
    """Join the flight, cheeks and vault for a single preview or walk test."""
    m = Mesh()
    for part in members(length,drop,stratum,seed,fork,radius,bend).values():
        m.add(part)
    return m


def wall(length=3., height=3.6, stratum="books", seed=0):
    m = courses(length,height,stratum,seed,sides=7)
    m.quad(DARK, (length,-.034,0), (0,-.034,0), (0,-.034,height), (length,-.034,height), None, .18)
    m.solid((length/2,-.045,height/2),(length,.25,height))
    return m


def landing(width=6., high=3.6):
    m = Mesh()
    for i in range(4):
        for j in range(4):
            a,b = width*(i/4-.5),width*(j/4-.5)
            slab(m,DARK,a,b,a+width/4,b+width/4,-.28,0,.009,.85)
    slab(m,DARK,-width/2,-width/2,width/2,width/2,high,high+.25,.01,.65,under=True)
    for z in (-.125,high+.125):
        m.solid((0,0,z),(width,width,.25))
    return m


def stack(width=.72, depth=.52, high=.82):
    """A clump compressed into a pier, with a slate bearing for lost goods."""
    m = Mesh()
    for i,(x,y,t,s) in enumerate(((-1,1,0,width),(1,-1,math.pi,width),(1,1,-math.pi/2,depth),(-1,-1,math.pi/2,depth))):
        m.add(courses(s-.12,high-.08,"books",i),(x*(width/2-.06),y*(depth/2-.06),0),t)
    slab(m,DARK,-width/2,-depth/2,width/2,depth/2,high-.08,high,.012,under=True)
    m.solid((0,0,high/2),(width,depth,high))
    return m


def mason_block(width=1.3, depth=.86, high=.80):
    m = Mesh()
    a,b = width/2,depth/2
    slab(m,WHITE,-a,-b,a,b,0,high-.12,.042)
    slab(m,WHITE,-a+.025,-b+.025,a-.025,b-.025,high-.14,high,.028)
    for i in range(6):
        x = -.51+i*.086
        slab(m,TRIM,x,-b-.024,x+.067,-b+.03,.05,.63-i*.04,.008,row=bays.band('flutes'))
    # Expose the interrupted moulding on the aisle side of the work.
    for i in range(9):
        x = -a+.045+i*.081
        slab(m,TRIM,x,b-.014,x+.061,b+.044,.06,.64-.018*i,.009,row=bays.band("flutes"))
    for i in range(5):
        z = .09+i*.082
        slab(m,TRIM,-a-.036,-b+.04,-a+.02,b-.03,z,z+.038,.007,row=bays.band("mould"))
    m.solid((0,0,high/2),(width,depth,high))
    return m


def sill(width=1.64):
    m = Mesh()
    slab(m, WHITE, -width/2, 0, width/2, .5, -.24, 0, .01)
    # A sunken stone course continues under both floor joints and the jambs.
    slab(m, DARK, -1.54, -.14, 1.54, .66, -.29, -.022, .01, .58)
    m.solid((0,.25,-.12),(width,.5,.24))
    return m


def wax_socket():
    m = Mesh()
    bays.spun(m,(0,0,0),[(.1,0,'plain'),(.095,.038,'mould'),(.04,.05,'mould'),(.035,.077,'plain')],10)
    return m


def amber():
    """A chip set inside a bronze flower, fitted by mortal scholars."""
    from stock import BRONZE
    from lite import craft
    m = Mesh()
    for s in (-1,1):
        craft.bent(m,[(s*.05,-.12,-.18),(s*.10,.24,-.09),(s*.14,.43,.06),(s*.085,.43,.23)],
                   .045,.035,BRONZE,"bar",arris=.004,up=(1,0,0))
    bays.spun(m,(0,.43,.04),[(.08,0,'plain'),(.14,.06,'mould'),(.14,.11,'plain')],10)
    W.crystal(m,(0,.43,.10),.30,.085,(.11,.14))
    m.shade(lambda p,n: np.ones(len(p))[:,None]*[1.,.65,.18])
    return m


def lintel_gem():
    """A captive crystal between the two rising bronze ribs beside the tomb door."""
    from stock import BRONZE
    from lite import craft
    m = Mesh()
    for s in (-1,1):
        path = [(s*x,y,z) for x,y,z in ((1.13,0,0),(1.09,.10,1.26),(.91,.12,2.25),(.49,.12,2.87),(.15,.12,3.13),(0,.11,3.5))]
        craft.bent(m,path,.065,.062,BRONZE,"strap",up=(0,1,0),arris=.005)
        for x,z in ((.96,1.87),(.77,2.49),(.5,2.86)):
            craft.bent(m,[(s*x,.11,z),(s*(x+.24),.1,z+.23),(s*(x+.34),0,z+.55)],
                       .04,.053,BRONZE,"bar",up=(0,1,0),arris=.005)
    W.crystal(m,(0,.12,2.98),.44,.113)
    return m


def transom(length=2.8,height=1.42):
    """The transverse cut beneath the larger vault is seen from both sides."""
    m = wall(length,height,"books",13)
    m.add(courses(length,height,"books",17),(length,-.035,0),math.pi)
    return m
