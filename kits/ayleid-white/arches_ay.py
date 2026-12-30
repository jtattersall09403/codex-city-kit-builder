"""Domestic repairs and carving for a family occupying three spans of the road."""
import math
import numpy as np

import bays
import works_ay as W
from lite import craft, works, parts, cliff
from lite.mesh import Mesh, Face
from stock import BRICK, BRONZE, F, PANE, PLASTER, TILE, TRIM, WHITE, W as OAK, PAVE, slab, sweep, unit


def oak_leaf():
    """Travel leaves present their outer face to local +Y."""
    return Mesh().add(W.oak_leaf(),yaw=math.pi)


LX, LY, LH = 9.6, 2.75, 2.35                                # half the loft's length and width, and its walls


def loft():
    """Oak frame with ochre plaster and joist ends standing out over the road."""
    m, g = Mesh(), bays.rng("loft")
    ring = [(-LX, -LY), (LX, -LY), (LX, LY), (-LX, LY)]
    wins = {0: (2.4, 5.6, 9.6, 13.4, 16.8), 1: (), 2: (3.4, 7.4, 13.8), 3: (2.75,)}
    for i in range(4):
        a, b = ring[i], ring[(i+1) % 4]
        f = Face((*a, 0), (*b, 0), (*a, LH), (*b, LH))
        f.u0 = i*1.7
        holes = [parts.outline("rect", s, .85, .92, 1.05) for s in wins[i]]
        if i==1:
            holes.append(parts.outline("rect",LY,0.,1.24,2.25))
        parts.walled(m, f, PLASTER, holes, lay=parts.Lay(f, PLASTER, ground=False), sills=[(s-.46, s+.46, .85, .7) for s in wins[i]])
        O = lambda p, q, w=.17, h=.13, r="beam0": craft.member(m, p, q, w, h, OAK, r, up=f.out, col=g.uniform(.75, 1.), seed=int(g.integers(999)), arris=.012)
        for z in (.08, LH-.09):
            if i==1 and z<2.24:
                continue
            O(f.at(0, z, .03), f.at(f.L, z, .03), .22, .16)
        if i==1:
            for s in (LY-.71,LY+.71):
                O(f.at(s,0,.06),f.at(s,LH,.06),.18,.15)
            continue
        O(f.at(0, .74, .03), f.at(f.L, .74, .03), .13, .11, "beam1")
        n = round(f.L/1.62)
        for k in range(n+1):
            s = k*f.L/n
            if all(abs(s-q) > .62 for q in wins[i]):
                O(f.at(s, .16, .03), f.at(s, LH-.16, .03), .18, .14)
            if k < n and (k*7+i) % 3 == 0:
                O(f.at(s+.1, .16, .02), f.at(s+f.L/n-.1, .70, .02), .13, .09, "beam1")
        for s in wins[i]:
            q = [(s-.46, .85), (s+.46, .85), (s+.46, 1.90), (s-.46, 1.90)]
            m.quad(PANE, *[f.at(*p, -.10) for p in q], [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)
            for k in range(4):
                bays.toward(m, PLASTER, [f.at(*q[k]), f.at(*q[(k+1) % 4]), f.at(*q[(k+1) % 4], -.10), f.at(*q[k], -.10)], f.at(s, 1.4, 2), .7)
            for x in (-.52, 0, .52):
                O(f.at(s+x, .80, .0 if x else -.05), f.at(s+x, 1.96, .0 if x else -.05), .11 if x else .06, .12 if x else .06, "edge")
            O(f.at(s-.62, .80, .05), f.at(s+.62, .80, .05), .10, .20, "edge")
    for x in np.arange(-LX+.3, LX, .98):                     # joists over the road's edge, with a brace under every third
        for q in (-1, 1):
            craft.member(m, (x, q*1.6, -.12), (x, q*(LY+.47), -.12), .17, .20, OAK, "beam0", col=g.uniform(.7, .95), arris=.012)
            # The outer joist ends project past even the stone cornice.
            m.solid((x,q*(LY+.235),-.12),(.17,.47,.20))
            if round((x+LX)/.98) % 3 == 1:
                craft.bent(m, [np.array((x, q*2.14, -1.15)), np.array((x, q*2.32, -.55)), np.array((x, q*(LY+.02), -.22))], .13, .14, OAK, "beam1", up=(1, 0, 0), arris=.01)
    m.quad(OAK.mat, (-LX, LY, -.02), (LX, LY, -.02), (LX, -LY, -.02), (-LX, -LY, -.02), [(0, 0), (9, 0), (9, .24), (0, .24)], .4)
    for side in (-1,1):
        m.solid((0,side*(LY-.1),LH/2),(2*LX,.2,LH))
        m.solid((LX-.1,side*(LY+.62)/2,LH/2),(.2,LY-.62,LH))
    m.solid((-LX+.1,0,LH/2),(.2,2*LY,LH))
    return m


def roof():
    """Gables above the old road. Add edge() on either eave for broken courses."""
    m,g = Mesh(),bays.rng("roof")
    ring = [(-LX,-LY),(LX,-LY),(LX,LY),(-LX,LY)]
    sec = lambda d: 1.02*d+.05*max(0, .7-d)
    parts.roof(m, ring, LH, sec, TILE, over=.55, gables=(1, 3), thick=.12, soffit=OAK.mat, wall=PLASTER, tails=.7, lift=.0, verge=(OAK.mat, .02, .13))
    z = LH+sec(LY+.55)
    for k, x in enumerate(np.arange(-LX-.3, LX+.0, .42)):    # ridge tiles
        A = np.linspace(0, math.pi, 6)
        P = np.array([[(x+e, .17*math.cos(a), z-.09+.16*math.sin(a)) for a in A] for e in (0, .45)])
        m.grid(TILE, P, np.stack([P[..., 1]*.8+.1*k, P[..., 0]/4], -1), g.uniform(.8, 1.05), True)
        if m.parts[TILE][-1][3][..., 2].mean() < 0:
            m.parts[TILE].pop()
            m.grid(TILE, P, np.stack([P[..., 1]*.8+.1*k, P[..., 0]/4], -1), g.uniform(.8, 1.05), True, back=True)

    for q in (-1, 1):
        m.hull([(x, y, h) for x in (-LX-.4, LX+.4) for y, h in ((q*(LY+.5), LH-.5), (q*(LY+.5), LH-.4), (0, z-.1), (0, z))])
    return m


def chimney():
    m = Mesh()
    from stock import slab
    for x0, y0, x1, y1, z0, z1 in ((-.75, -.5, .75, .5, 0, 4.6), (-.55, -.42, .55, .42, 4.6, 9.7), (-.66, -.53, .66, .53, 9.7, 9.95), (-.55, -.42, .55, .42, 9.95, 10.2)):
        slab(m, BRICK, x0, y0, x1, y1, z0, z1, .05)
    for q in (-1, 1):
        m.lathe(TILE, (q*.26, 0, 10.18), [(.17, 0), (.14, .1), (.13, .42), (.16, .46), (.11, .46), (.10, .2)], 9, .9)
    m.solid((0, 0, 5.1), (1.4, .95, 10.2))
    return m


def washing():
    m = Mesh()
    from stock import CLOTH
    craft.rope(m, craft.sag((-.8, 0, 1.75), (5.2, 0, 1.75), .16, 8), .012, F, sides=4)
    for x in (-.8, 5.2):
        works.pole(m, (x, 0, -.25), (x, 0, 1.85), .035, OAK, seed=int(x*4)+9)
    g = bays.rng("wash")
    x = .1
    for i in range(5):
        w, h = g.uniform(.55, .95), g.uniform(.6, 1.0)
        X, Z = np.linspace(0, w, 5), np.linspace(0, -h, 4)
        z0 = 1.75-.16*(1-((x+w/2-2.2)/3.)**2)
        P = np.array([[(x+a, .05*math.sin(a*9+i)*(-b/h), z0+b) for a in X] for b in Z])
        v = (.60, .86, .36)[i % 3]
        m.grid(CLOTH, P, np.stack([P[..., 0]/4+i*.2, v-.12*(z0-P[..., 2])/h], -1), .95, True)
        x += w+g.uniform(.12, .35)
    return m


def bridge(seed=0):
    """The road widened to take a house, kept clear at the stair landing."""
    m = W.causeway(road=4.9,state=-1,seed=seed,earthed=False)
    # The standard causeway allows for earth heaped above the road.
    m.boxes[-1][2] -= .10
    m.boxes[-1][5] -= .20
    # Match the two projecting courses of the cornice. A visitor can
    # sidestep onto the lip from the head of the stair.
    over, height = bays.CORNICE[-1]
    for side in (-1, 1):
        m.solid((0, side*(2.8+over/2), 5.55-.42+height-.06),
                (6.3, over, .12))
    return m


def pier():
    """The clustered shafts spread out below the running ornaments."""
    m = Mesh()
    slab(m,WHITE,-.59,-.44,.59,.32,-2.44,-.12,.065,.53)
    m.solid((0,-.06,-1.28),(1.18,.76,2.32))
    for x in (-.34,0.,.34):
        y = -.245 if x==0 else -.13
        bays.spun(m,(x,y,0),[(.21,-.26,"plain"),(.21,.05,"mould"),(.172,.15,"knots"),
                            (.14,.22,"plain"),(.122,2.17,"flutes"),(.154,2.23,"plain"),
                            (.155,2.4,"script"),(.188,2.49,"mould"),(.19,2.55,"plain"),
                            (.145,2.61,"knots"),(.09,4.64 if x==0 else 3.05,"flutes"),
                            (.05,5.36 if x==0 else 3.28,"plain")],n=12)
    m.solid((0,-.13,1.28),(.96,.33,2.56))
    return m


def arch():
    """Two fillets and a running relief break out of each shaft at the spring."""
    m = Mesh()
    pts = bays.bone(5.2,5.8,18,h=-1.2)
    pts = np.vstack((pts[1:],pts[0]))
    path = np.stack((pts[:,0],0*pts[:,0]-.10,pts[:,1]),axis=1)
    t = unit(np.gradient(path,axis=0))
    out = np.stack((t[:,2],t[:,1],-t[:,0]),axis=1)
    for u,r in ((.052,.062),(.345,.051),(.397,.022)):
        a = np.arange(7)*math.tau/7
        sweep(m,WHITE,path+out*u,np.column_stack((r*np.cos(a),r*np.sin(a))),
              up=(0,-1,0),smooth=True,col=.94)
    p = path+.058*out
    q = path+.34*out
    v = np.stack((p,q),axis=1)
    d = np.cumsum(np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1)])/2.4
    m.grid(TRIM,v,np.stack(np.broadcast_arrays(d[:,None],bays.band("knots")),axis=2),.86)
    for i in range(3,len(path)-4):
        mid = .5*(path[i]+path[i+1])+.20*out[i]+(0,-.015,0)
        for sign in (-1,1):
            a,b = mid-.12*t[i],mid+.105*t[i]+.135*sign*out[i]
            c = (a+b)/2
            e = .057*out[i]-.048*sign*t[i]
            for u in (c+e,c-e):
                bays.toward(m,WHITE,[a,u,c+(0,-.045,0)],mid+[0,-1,0],1.)
                bays.toward(m,WHITE,[b,u,c+(0,-.045,0)],mid+[0,-1,0],1.)
    return m


def apron(w=5.32):
    m = Mesh()
    for width,d,z in ((w,2.44,.28),(2.86,2.82,.14)):
        lo = -d
        y = -.02 if z>.2 else -2.44
        for i in range(4):
            x = -width/2+i*width/4
            slab(m,PAVE,x,lo,x+width/4,y,-.22,z,.024,.85+.05*(i%3))
        m.solid((0,(y+lo)/2,(z-.22)/2),(width,y-lo,z+.22))
    return m


def stair(rise=5.83, run=9.25, w=1.72):
    """A flight of salvaged stone, laid up solid to the two cheeks."""
    m,g = Mesh(),bays.rng("loft stair")
    n = 32
    for i in range(n):
        z,y = rise*(i+1)/n, -run+run*i/n
        slab(m,PAVE,-w/2,y,w/2,y+run/n,-.28,z,.017,g.uniform(.73,1.))
        m.solid((0,y+.5*run/n,(z-.28)/2),(w,run/n,z+.28))
        for sign in (-1,1):
            x = sign*(w/2+.13)
            slab(m,WHITE,x-.135,y,x+.135,y+run/n,-.33,z+.14,.023,.77)
            m.solid((x,y+.5*run/n,(z-.19)/2),(.27,run/n,z+.47))
    return m


def porch():
    """Slope of patched tile braced from two oak posts."""
    m,g = Mesh(),bays.rng("yard porch")
    for x in (-2.38,2.38):
        craft.member(m,(x,-1.89,0),(x,-1.89,2.45),.18,.18,OAK,"beam0",up=(0,-1,0))
        craft.member(m,(x,-1.89,1.74),(x,-1.16,2.59),.12,.12,OAK,"beam1")
        craft.member(m,(x,-1.89,1.88),(x*.79,-1.89,2.42),.12,.12,OAK,"beam1")
        m.solid((x,-1.89,1.2),(.2,.2,2.4))
    craft.member(m,(-2.7,-1.89,2.42),(2.7,-1.89,2.42),.19,.18,OAK,"beam0")
    for x in np.linspace(-2.58,2.58,11):
        craft.member(m,(x,-2.55,2.35),(x,.02,3.01),.108,.13,OAK,"beam1")
    craft.member(m,(-2.69,-2.43,2.35),(2.69,-2.43,2.35),.16,.21,OAK,"beam1")
    for i in range(7):
        y = -.36*(i+1)
        z = 3.07+y*.26
        for j in range(16):
            x = -2.72+.34*j
            d = g.uniform(-.054,.04)
            craft.member(m,(x+.17,y+d,z),(x+.17,y+.45,z+.148),.348,.074,
                         craft.Stock(TILE,{"clay":(.14,.25),"end":(.01,.03)},4.),"clay",
                         col=g.uniform(.68,1.21),arris=.009)
    m.hull([(x,y,z) for x in (-2.72,2.72) for y in (-2.52,0)
            for z in (2.96+y*.26,3.19+y*.26)])
    return m


def footing(w=1.1,d=5.6):
    m = Mesh()
    slab(m,WHITE,-w/2,-d/2,w/2,d/2,-2.44,-.15,.031,.59)
    m.solid((0,0,-1.295),(w,d,2.29))
    return m


def lane(w=2.1,d=5.,seed=0):
    m,g = Mesh(),bays.rng(f"path{seed}")
    n = max(2,round(d/.55))
    for i in range(n):
        joints = np.r_[0,np.arange(.36+.36*(i%2),w-.15,.78),w]
        for a,b in zip(joints[:-1],joints[1:]):
            slab(m,PAVE,a+.004,i*d/n,b-.004,(i+1)*d/n,-.11,g.uniform(.029,.064),.021,g.uniform(.68,1.))
    m.solid((w/2,d/2,-.032),(w,d,.15))
    return m


def banks(P,soil):
    from lite.plants import KINDS
    g = bays.rng("road edge")
    for i in range(880):
        x,y = g.uniform(-35,34),g.uniform(-28,32)
        if -16.9<x<16.4 and -20<y<5 or -1<y<12 and 1<x<15:
            continue
        z = soil(x,y)
        if z<.01:
            continue
        kind = ("tree","slim","tree","banana","tallpalm","fern","leafy","shrub")[i%8]
        if y<0 and x<-16. or y<-16.:
            kind = ("fern","leafy","shrub","tree","fern")[i%5]
        t = KINDS[kind]
        h = round(g.uniform(t["least"],t["most"]),2)
        P.plants.append(dict(id=f"shore-{i}",kind=kind,tall=h,wide=round(h*t["spread"],2),at=[x,y,z]))


def shutter(m,x,z,w=.56,h=1.18,sign=1,angle=.43,depth=.044):
    """Three half-lapped boards, a brace and two hinged straps."""
    along = np.array((sign*math.cos(angle),-math.sin(angle),0.))
    normal = np.array((-sign*math.sin(angle),-math.cos(angle),0.))
    at = lambda u,v,d: np.array([x,-depth,z+v])+along*u+normal*d
    for j in range(3):
        p = (j+.5)*w/3
        craft.member(m,at(p,0,0),at(p,h,0),w/3-.007,.05,OAK,f"board{j}",up=normal,
                     arris=.005,col=.84+j*.065)
    craft.member(m,at(.056,.18,.033),at(w-.045,h-.18,.033),.066,.035,OAK,"board3",up=normal,arris=0.)
    for y in (.149,h-.149):
        craft.member(m,at(-.03,y,.054),at(w-.018,y,.054),.063,.019,BRONZE,"strap",up=normal,arris=0.)
        craft.member(m,at(-.096,y,-.019),at(.029,y,.043),.063,.03,BRONZE,"strap",up=(0,0,1),arris=0.)
        craft.pin(m,at(0,y-.066,.05),at(0,y+.066,.05),.021,BRONZE,"worn",6)
        for u in (.106,w-.091):
            craft.pin(m,at(u,y,.059),at(u,y,.076),.013,BRONZE,"worn",5,(False,True))


def front(door=False,seed=0):
    """Brick under a broken skin of lime. The studs were salvaged for the loft."""
    import underroad_ay as U
    m,g = Mesh(),bays.rng(f"spalling{seed}")
    f = Face((-2.6,0,0),(2.6,0,0),(-2.6,0,4.65),(2.6,0,4.65))
    if door:
        holes = [parts.outline("rect",2.6,0,1.24,2.25)]
        parts.opening(m,f,holes[0],.24,WHITE,back=False)
        for s in (-1,1):
            for j in range(6):
                a = s*.749
                slab(m,WHITE,a-.123,-.132,a+.123,.04,j*.343,(j+1)*.343-.009,.013,
                     g.uniform(.68,1.01))
            m.solid((s*1.61,.1,2.31),(1.98,.2,4.62))
        m.solid((0,.1,3.425),(1.24,.2,2.35))
        for j in range(11):
            a = np.linspace(math.pi*j/11+.005,math.pi*(j+1)/11-.005,3)
            r = .94 if j==5 else .87
            x,z = np.concatenate((r*np.cos(a),.622*np.cos(a[::-1]))),np.concatenate((.66*np.sin(a),.435*np.sin(a[::-1])))
            q = np.column_stack((x,x*0-.16,z+2.0))
            m.poly(WHITE,q,col=.83+j%3*.07)
            for p,b in zip(q,np.roll(q,-1,axis=0)):
                m.quad(WHITE,b,p,p+[0,.22,0],b+[0,.22,0],col=.67)
        holes.append(U.lightscreen(m,f,2.6,3.31,1.1,.92))
        for s in (-1,1):
            shutter(m,.696*s,3.3,.44,.82,s,.24)
    else:
        holes=[U.lightscreen(m,f,2.6,1.03,1.16,1.6)]
        m.solid((0,.1,2.31),(5.2,.2,4.62))
        for s in (-1,1):
            shutter(m,.71*s,1.04,.61,1.36,s,g.uniform(.22,.81))
    bare = []
    for x,z,r in ((.47,.6,.81),(4.55,.57,.93),(.98,2.56,.78),(3.78,3.66,.91),(2.35,.26,.37)):
        bare.append([(x+math.cos(a)*b,z+math.sin(a)*b)
                     for a,b in zip(np.arange(0,6.24,.23),r*g.uniform(.56,1.22,28))])
    parts.walled(m,f,PLASTER,holes,bare=bare,under=BRICK,deep=.034,cuts=(.31,.94,2.8,3.4),
                 tint=lambda p: np.interp(p[:,2],[0.,.82,3.88,4.63],[.52,1.,1.,.54])[:,None]*[1.,1.,.98])
    return m


def upper():
    """Windows in the frame over the road have a diagonal lattice under their shutters."""
    m = Mesh()
    for j,x in enumerate((-7.2,-4.,0.,3.8,7.2)):
        for sign in (-1,1):
            shutter(m,x+.56*sign,.86,.455,1.04,sign,.22+.32*((j+sign)%3),.125)
            for i in range(-3,4):
                y = i*.315
                a,b = max(-.457,(-.51-y)/1.33),min(.457,(.51-y)/1.33)
                if b-a<.06:
                    continue
                craft.member(m,(x+sign*a,.066,1.38+y+1.33*a),(x+sign*b,.066,1.38+y+1.33*b),
                             .022,.021,BRONZE,"bar",up=(0,-1,0),arris=0.,col=.44)
    return m


def edge(seed=0):
    """Split pan tiles project beyond the fascia in two uneven courses."""
    m,g = Mesh(),bays.rng(f"eaves{seed}")
    for j in range(2):
        for i in range(67):
            if g.random() < .072:
                continue
            x,y = -9.96+.298*i-.099*j,.32*j+g.uniform(-.13,-.02)
            p = np.arange(6)*math.pi/5
            cols = g.uniform(.63,1.18)
            a = np.array([[x+.148+.151*math.cos(k),y+t,
                           .079+1.02*(y+t)+.067*math.sin(k)-.026*t/.44]
                          for t in (0.,.44) for k in p]).reshape(2,6,3)
            m.grid(TILE,a,np.stack((a[...,0],a[...,1]),axis=2)/4,cols,back=True)
            if not j:
                b = np.stack((a[0]-[0,.006,.042],a[0]),axis=0)
                m.grid(TILE,b,np.stack((b[...,0],b[...,2]),axis=2)/4,.66,back=True)
    return m


def verge(seed=0):
    """Tufts and curtains of hanging growth rooted along a single span."""
    m,g = Mesh(),bays.rng(f"road moss{seed}")
    c = bays.m_cover(m)
    for i in range(34):
        x = g.uniform(-3.18,3.18)
        w = g.uniform(.14,.44)
        q = np.array([x-w,-.084,.022])
        r = q+[w*2,0,0]
        cliff.card(c,q,r,(0,.29,-.035),"moss",N=(0,-.21,.98))
        cliff.card(c,r,q,(g.uniform(-.09,.09),-.117,-g.uniform(.25,1.51)),
                   "beard" if i%3 else "moss",bow=.066,N=(0,-.82,.57))
        if i%2:
            cliff.card(c,q,r,(.147,-.275,g.uniform(.23,.51)),
                       "fern" if i%3 else "fern2",N=(0,-.83,.56))
    return m


def bend(seed=1):
    """The path from the creek turns across the traveller's line of sight."""
    m,g = Mesh(),bays.rng(f"curve {seed}")
    # Eight metre dogleg at the end of the approach.
    for j in range(16):
        d = j*.55
        x = .26*math.sin(.77*d)
        joints = np.r_[0,np.arange(.54+(j%2)*.36,3.22,.9),3.48]
        for k,(a,b) in enumerate(zip(joints[:-1],joints[1:])):
            if k==0 or k==len(joints)-2:
                if g.random()<.22:
                    continue
            lo,hi = d+g.uniform(.01,.039),d+.54
            slab(m,PAVE,x+a,lo,x+b-.015,hi,-.36,g.uniform(.032,.071),
                 min(.032,.18*(b-a)),g.uniform(.55,.96))
        m.solid((x+1.74,d+.275,-.16),(3.,.54,.37))
    return m


def mooring():
    m = Mesh()
    craft.rope(m,craft.sag((0.,0.,.59),(-1.23,.08,.98),.21,12),.019,F,sides=6)
    craft.bind(m,(-1.23,.08,.98),(0,0,1),.153,3,F)
    return m


def riverside(P,soil):
    from lite.plants import KINDS
    g = bays.rng("garden river")
    for i in range(164):
        if i<88:
            x,y = g.uniform(-27.,25.),g.uniform(5.7,20.)
            kind = ("tree","tallpalm","slim")[i%3]
        elif i<118:
            x,y = g.uniform(-10.5,-7.),g.uniform(-14.,-6.42)
            if x>-9. and y>-11.:
                continue
            kind = ("fern","leafy")[i%2]
        elif i<143:
            x,y = g.uniform(-8.75,-3.2),g.uniform(-4.13,-3.24)
            kind = ("fern","leafy")[i%2]
        else:
            x,y = g.uniform(13.09,15.43),g.uniform(-11.,-3.5)
            kind = ("fern","leafy","shrub","tree")[i%4]
        z = soil(x,y)
        if z<.012:
            continue
        t = KINDS[kind]
        h = round(g.uniform(.82,1.)*t["most"] if i<88 else g.uniform(t["least"],1.25 if kind!="tree" else 12.),2)
        P.plants.append(dict(id=f"gardens-{i}",kind=kind,tall=h,wide=round(h*t["spread"],2),at=[x,y,z]))
