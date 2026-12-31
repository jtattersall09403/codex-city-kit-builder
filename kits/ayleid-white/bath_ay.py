"""The high-water mark on bath columns, a scale coping and a hood for a descent.

Metres. Sit columns on the flooded floor with waterline measured up from
that floor. Set the rim at its footing, the porch at its dry threshold.
"""
import math

import numpy as np

import bays
import works_ay as W
from halls import Place
from lite import cliff
from lite.mesh import Mesh
from stock import TRIM, WHITE, slab, unit


def _weed(m, p, d, width, drop, g):
    """Crests of torn weed folded over stone, damp ends below."""
    t = np.array([-d[1], d[0], 0.])
    a = np.array(p)+.045*d
    cover = bays.m_cover(m)
    for _ in range(5):
        centre = a+t*g.uniform(-.52, .52)*width
        side = width*g.uniform(.19, .43)*t
        cliff.card(cover, centre-side, centre+side, d*.073-(0.,0.,g.uniform(.48,1.)*drop),
                   "moss", bow=.03, N=unit(d+(0.,0.,.73)))
        cliff.card(cover, centre-side, centre+side, -.46*width*d, "moss", N=(0.,0.,1.))


def coping(r=12., wide=1.5, seed=0, weed=False):
    """Two courses of overlapped shell scales on a fifteen degree return."""
    from stock import FLOOD, WORN
    import roots_ay as roots
    m=Mesh()
    R=r+wide
    g=bays.rng(f"basin coping {seed}")
    span=math.pi/12
    m.solid((r+wide/2,0,-.8),(wide+.14,2*R*math.tan(span/2),3.6))
    # From the submerged inner face out around the arrises to the lower bed.
    section=[(r,-2.6,.28),(r,.57,.34),(r,.77,.73),(r-.056,.793,.42),
             (r-.089,.852,.62),(r-.085,.905,.78),(r-.074,.948,.87),
             (R+.065,.948,.82),(R+.085,.897,.89),(R+.077,.866,.42),
             (R+.105,.851,.95),(R+.102,.823,.67),(R+.024,.802,.39),
             (R+.014,.148,.38),(R+.11,.107,.76),(R+.128,.071,.41),
             (R+.169,.048,.34),(R+.19,-.04,.43),(R+.19,-.97,.27)]
    radius,z,tone=np.array(section).T
    a=np.linspace(-span/2,span/2,37)
    groove=g.random((len(z),len(a)))**6
    groove[:,[0,-1]]=0
    rad=radius[:,None]-.012*groove
    P=np.stack([rad*np.cos(a),rad*np.sin(a),z[:,None]-.007*groove],2)
    age=.27+.27*np.sin(149*a+seed)+.27*np.cos(75*a-2*seed)+.22*groove
    tint=tone[:,None,None]*(1-.55*groove[...,None])*(1-age[...,None]*[.66,.52,.81])
    arc=np.r_[0,np.cumsum(np.hypot(np.diff(radius),np.diff(z)))]
    m.grid(FLOOD,P,np.stack(np.meshgrid(a*R/4,arc/4),2),tint,back=True)
    for i in range(5):
        a=np.linspace(span*(i/5-.5)+.00022,span*((i+1)/5-.5)-.00022,7)
        radial=np.array([r-.071,r-.075,r-.05,r+.116,r+wide*.49,R-.14,R+.064,R+.082,R+.078])
        z=np.array([.92,.978,1.,1.,1.,1.,1.,.98,.924])
        damage=g.random((len(z),len(a)))**5
        damage[2:-2,1:-1]*=.17
        h=z[:,None]-.032*damage
        x=radial[:,None]*np.cos(a)
        y=radial[:,None]*np.sin(a)
        p=np.stack([x,y,h],2)
        vals=np.array([.51,.89,.91,.69,.81,.66,.93,1.,.53])
        c=vals[:,None,None]*(1-.56*damage[...,None])*g.uniform(.78,1.13)*[1,.96,.83]
        m.grid(FLOOD,p,p[...,:2]/4+g.random(2),c,back=True)
        for j in (0,-1):
            m.poly(WORN,p[:,j] if j else p[::-1,j],col=.46)
    # Ribs gather at a rounded point, and each lip turns back into the body.
    for row in (0,1):
        for i in range(6):
            a=span*((i+.25+.5*row)/6-.5)
            u=np.array([math.cos(a),math.sin(a),0])
            v=np.array([-u[1],u[0],0])
            t=np.linspace(-1,1,13)
            b=np.array([0.,.016,.032,.056,.082,.22,.31])[:,None]
            x=t*.301
            rise=.211*(1.-np.sqrt(1.-.993*t*t))
            edge=g.uniform(.001,.022,(len(b),len(t)))**1.1
            nose=np.array([-.006,.104,.135,.124,.091,.075,-.006])[:,None]
            y=R+nose+.037*(1-t*t)+.013*np.cos(4*math.pi*t)-edge
            z=.218+row*.265+b+rise*(1-b/.34)-edge
            p=u*y[...,None]+v*x[:,None]+z[...,None]*[0,0,1]
            band=np.array([.31,.64,1.09,.88,.59,.77,.39])[:,None]
            c=(band*(.97-.29*t*t)*(1-11*edge)*g.uniform(.78,1.1))[...,None]*[1.,.91,.76]
            m.grid(WHITE,p,np.stack([p@v,p[...,2]],2)/4+g.random(2),c)
    if weed:
        for x,sign in ((R+.085,1.),(r-.084,-1.)):
            for j in range(2):
                y=g.uniform(-1.38,1.38)
                at=np.array((x-y*y/(2*x),y,1.004))
                d=np.array([sign,0.,0.])
                roots._ivy(m,g,at,d,g.uniform(.23,.43),g.uniform(.42,1.04))
                if j==0:
                    roots._canopy(bays.m_cover(m),g,at,.38)
                for i in range(5):
                    mid=at+np.array([0,g.uniform(-.32,.32),0])
                    v=np.array([0,.17,0])
                    roots.lock(bays.m_cover(m),mid-v,mid+v,-d*g.uniform(.14,.46),'moss',N=(0,0,1))
    return m


def lily(height=7.4,r=.40,broken=0.,lean=1.,waterline=3.,seed=0):
    """A gathered flute swept out of the water into a double whorl."""
    from stock import FLOOD
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"lily {seed}")
    top=broken or height
    a=np.linspace(0,math.tau,49)
    if broken:
        z=np.r_[np.linspace(0,top-.24,10),top-.16,top-.095,top-.046,top]
    else:
        z=np.r_[np.linspace(0,height-1.48,10),height-np.array([1.23,1.09,.87,.75,.48,.22,.02])]
    t=z/top
    flutes=(.5+.5*np.cos(a*12))**1.76
    f=np.interp(z/height,[0,.21,.58,.83,.93,1.],[1.28,1.04,.97,.90,1.,1.72])
    rad=r*f[:,None]*(.926+.128*flutes)
    loss=g.random(rad.shape)**8
    loss[:,0]=loss[:,-1]
    rad-=.018*loss
    h=np.broadcast_to(z[:,None],rad.shape).copy()
    if broken:
        fault=.19*np.cos(a+seed)+.09*np.sin(3*a+seed)+.054*np.cos(7*a)+.043*loss[-1]
        h+=np.exp((z[:,None]-top)*2.5)*fault
        rad[-2:]-=np.maximum(.0,.037*np.sin(3*a+seed))+.041*loss[-2:]
    P=np.stack([rad*np.cos(a),rad*np.sin(a),h],2)
    damp=np.clip(.9-(h-waterline)*.97+.19*np.sin(a*5+.48*h)+.23*np.cos(12*a)-.1*loss,0,1)
    c=(.62+.37*flutes)[None,:,None]*(1-damp[...,None]*[.76,.58,.89])*(1-.51*loss[...,None])
    m.grid(WHITE,P,np.stack([a*r/4+0*h,h/4],2),c)
    if broken:
        end=P[-1].copy()
        rock=np.array([0,0,top-.081])
        for k in (.85,.67,.35,.01):
            ring=rock+k*(P[-1]-rock)
            ring[:,2]+=g.uniform(-.062,.044,len(a))*min(1.,3*k)
            ring[-1]=ring[0]
            p=np.stack([end,ring])
            m.grid(FLOOD,p,p[...,:2]/4,.56+.28*k,False)
            end=ring
        m.poly(FLOOD,end[:-1],col=.5)
    else:
        m.poly(FLOOD,P[-1,:-1],col=.62)
        # Each blade has a rolled margin and two scooped faces about its keel.
        for i in range(12):
            angle=math.tau*(i+.5)/12
            u=np.array([math.cos(angle),math.sin(angle),0.])
            v=np.array([-u[1],u[0],0.])
            t=np.linspace(0,1,9)
            reach=g.uniform(1.52,1.86) if i%2 else g.uniform(1.92,2.24)
            spine=r*(.81+1.32*t+.77*t**5-(1.95 if not i%2 else .45)*t**3)
            z=height-1.12+reach*t-(.21 if i%2 else 0)*t**9
            x,d=np.array([[-1,-.14],[-.98,.06],[-.85,.09],[-.71,.01],[-.31,-.08],
                          [0,.08],[.31,-.08],[.71,.01],[.85,.09],[.98,.06],[1,-.14],[0,-.26],[-1,-.14]]).T
            width=r*(.072+.57*np.sin(math.pi*t)**.78)
            base=spine[:,None]*u+z[:,None]*[0,0,1]
            p=base[:,None]+width[:,None,None]*(x[:,None]*v+1.72*d[:,None]*u)
            color=np.interp(d,[-.26,-.08,.01,.08],[.4,.63,.76,1.05])
            uv=np.stack(np.meshgrid(x*.055+.073*i,z/4),2)
            m.grid(WHITE,p,uv,(.56+.48*t[:,None])*color,True)
            m.poly(WHITE,p[-1,:-1],col=.72)
        m.lathe(TRIM,(0,0,height-1.13),[(r*s,h) for s,h in
                [(.83,-.12),(1.08,-.081),(1.08,-.04),(.96,-.015),(1.12,.023),(1.14,.064),(.85,.103)]],
                36,[.39,.67,.99,.45,.74,1.,.62])
    for j in range(9):
        a=math.tau*(j+g.random())/9
        d=roots.direction(a)
        h=min(top-.34,waterline+g.uniform(.11,.44))
        at=d*r+[0,0,h]
        roots._ivy(m,g,at,d,g.uniform(.1,.24),g.uniform(.35,.84))
    for rows in m.parts.values():
        for p,_,_,n in rows:
            p[...,0]+=lean*p[...,2]/height
            n[...,2]-=lean*n[...,0]/height
            n[:]=unit(n)
    m.hull(np.array([(z*lean/height+x*r,y*r,z) for z in (0.,top)
                     for x,y in ((1,1),(1,-1),(-1,-1),(-1,1))]))
    return m


def porch(P, x, y, z, turn, key="AyLeaf"):
    """Square stair house, vault carried forward to cover the landing on +Y."""
    Q = Place("porch")
    s = bays.B/2+.5
    Q.put("AyWallDoor", lambda: bays.wall("door"), 0, s, 0)
    for t, a, b in ((math.pi/2,-s,0),(-math.pi/2,s,0),(math.pi,0,-s)):
        Q.put("AyWallArch0", lambda: bays.wall("arch"), a,b,0,t)
    for a,b,t in ((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,-math.pi/2)):
        Q.put("AyPierOut", lambda: bays.pier("out"), a*(s-.25), b*(s-.25), 0,t)
    Q.put("AyPorchRoof", porch_roof, 0,0,bays.H)
    for side in (-1,1):
        Q.put(f"AyBathHood{int(side>0)}",lambda:hood_return(side),0,0,bays.H)
    Q.put("AyPorchFoot", porch_foot,0,0)
    Q.put(key, W.leaf, 0,s-.3,.02)
    P.add(Q,(x,y,z),turn)


def porch_foot():
    """Foundation, landing and fluted supports at the forward corners."""
    m = Mesh()
    slab(m,TRIM,-2.15,-2.15,2.15,3.32,-1.48,0.,.025,row=bays.band("plain"))
    m.solid((0.,.585,-.74),(4.3,5.47,1.48))
    for s in (-1,1):
        m.add(W.column(4.35,.224), (s*1.61,2.96,0.))
    return m


def porch_roof(span=4.7, length=5.9, rise=1.49):
    """Six fluted stone shells meet at a high point over the stair."""
    import bloom_ay as bloom
    from stock import FLOOD
    m=Mesh()
    g=bays.rng("shell stair")
    # The core over the stair-house is closed. Let the canopy hollow out
    # beyond the door and bring its rolls to the forward pair of columns.
    slab(m,TRIM,-span/2,-2.27,span/2,2.03,-.17,.08,.04,
         row=bays.band("wells"),under=True)
    m.solid((0,-.12,-.045),(span,4.3,.25))
    for sign in (-1,1):
        x=sign*(span/2-.37)
        slab(m,TRIM,x-.37,1.99,x+.37,length-2.27,-.17,.08,.024,row=bays.band("mould"),under=True)
        m.solid((x,(length-.28)/2,-.045),(.74,length-4.26,.25))
        u=np.linspace(0.,1.,11)
        x=sign*span*.5*np.sin(u*math.pi/2)
        h=rise*np.cos(u*math.pi/2)**1.52*(1-.43*u)
        for j in range(6):
            a=length*j/6-2.27
            v=np.linspace(0,1,5)[:,None]
            y=a+v*length/6
            z=.085+h+.147*np.sin(v*math.pi)*(1.-u)**.52
            p=np.stack(np.broadcast_arrays(x,y,z),2)
            uv=np.stack(np.broadcast_arrays(u*.79,y/4),2)
            weather=np.clip(.87*u+.28*np.cos(7*u+j)+.32*np.cos(2*math.pi*v),0,1)
            c=(1-weather[...,None]*[.63,.53,.76])*g.uniform(.76,1.05)
            m.grid(WHITE,p,uv,c,back=sign<0)
            m.grid(FLOOD,p-[0,0,.192],uv,.53*c,back=sign>0)
            if j<5:
                bloom.bead(m,p[-1],.062,FLOOD,(0,0,1),.83,n=6)
            if j==0 or j==5:
                d=-1 if j==0 else 1
                line=p[0 if j==0 else -1]
                q=np.stack([line-[0,0,.192],line])
                m.grid(TRIM,q,np.stack(np.meshgrid(u*.77,bays.band('knots')),2),.74,back=d==sign)
                for b,rad in ((-.01,.087),(-.181,.056)):
                    bloom.bead(m,line+[0,.018*d,b],rad,WHITE,(0,d,0),.98,n=8)
    return m


def hood_return(side):
    """Cupped folios hold the rim of the shell above the side of the stair."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"hood lip {side}")
    for i in range(5):
        a=side*(.25+.385*i)
        h=1.58*(1-abs(a/2.35)**1.32)**.84-.22*abs(a)
        bloom.folio(m,(side*1.83,3.57,-.135),(a,3.55,max(.025,h-.03)),(0,1,0),
                    .166,.098,.065,WHITE,.95,11)
    for j in range(5):
        x=side*g.uniform(1.91,2.32)
        y=g.uniform(2.8,3.66)
        p=np.array([x,y,.10])
        roots._canopy(bays.m_cover(m),g,p,.42)
        roots._ivy(m,g,p,np.array([side*.48,.87,0]),.43,g.uniform(.59,1.57))
    return m


def drowned_arch(seed=0, sink=2.05):
    """An earthed arch with its foot below the flooded roadbed.

    Seat at +.35 above water, 6.3 metres on centre. The stems splay into
    the spandrel. Their wet sides wear a darker stain under the flood line.
    """
    m = W.causeway(seed=seed)
    for sign in (-1.,1.):
        x = sign*3.15
        xa,xb = sorted((x,x-sign*.74))
        slab(m,TRIM,xa,-2.23,xb,2.23,-sink,-.66,.054,.52,row=bays.band("mould"))
        m.solid(((xa+xb)/2,0.,-(sink+.66)/2),(.74,4.46,sink-.66))
        for out in (-1.,1.):
            d = np.array((0.,out,0.))
            for i in range(3):
                # A fork of stone divides above the joint between two bays.
                w = (.19,.72,1.38)[i]
                path = [(x-sign*u,2.028*out,z) for u,z in
                        ((.14,-.84),(.11,.45),(.126,2.7),(.16,3.51),
                         (.19+.25*w,4.22),(w,5.19))]
                W._rib(m,path,d,.184,.185,stone=True)
    m.shade(lambda p,n: np.interp(p[:,2],[-1.2,-.21,.14,.96],[.45,.61,.74,1.])[:,None])
    return m


def tangle(seed=0):
    """A reach of root descending from the earthen crown towards the marsh."""
    from lite import climber
    from lite.mesh import Face
    from stock import FOLIAGE, LEAF, leaf
    m = W.drape(4,seed+3,(1.3,5.7),2.83)
    look = climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF,stem=TRIM,
                        full=.67,flower=.11,size=1.45)
    face = Face((-3.15,0,-5.8),(3.15,0,-5.8),(-3.15,0,0),(3.15,0,0))
    start = (.14,2.3,1.05)[seed%3]
    climber.spill(m,face,start,start+3.68,look,drop=3.9,over=.24,seed=10+seed)
    return m


def flight(w=3., rise=1.):
    """Staggered marble treads. Pair with stair_wall for the rolled parapets."""
    import processional_ay as carved
    n=round(rise/.166)
    run=n*.32
    return Mesh().add(carved.steps(run,rise,w,n,seed=61),(0,-run/2,0))


def stair_wall(side,width=3.,rise=1.):
    from stock import FLOOD
    import bloom_ay as bloom
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"raking cheek {side}")
    length=round(rise/.166)*.32
    x=side*(width/2+.181)
    y=np.linspace(-length-.05,.06,27)
    z=rise*(1+y/length)+.399
    # Solid returns below the rake, following the step pitch.
    for i in range(6):
        h=rise*(i+.5)/6+.39
        m.solid((x,-length+(i+.5)*length/6,h/2),(.36,length/6,h))
    for sign in (-1,1):
        r,h=np.array([[.182,-.026],[.211,-.042],[.22,-.072],[.202,-.095],
                      [.17,-.114],[.153,-.141],[.146,-.25],[.169,-.276],[.159,-.319],
                      [.132,-.33],[.132,-.85]]).T
        loss=g.random((len(h),len(y)))**7
        H=h[:,None]+z-loss*.019
        H[-1]=-.28
        p=np.stack([x+sign*(r[:,None]-.023*loss),np.broadcast_to(y,H.shape),H],2)
        tone=np.array([1.,.92,.78,.41,.53,.83,.67,.94,.54,.78,.59])
        c=(tone[:,None]*(1-.61*loss))[...,None]*[1.,.92,.75]
        uv=p[...,1:]/4
        m.grid(FLOOD,p,uv,c,back=sign>0)
        for i in range(3):
            f=np.linspace(0,math.pi,17)
            Y=-length+(i+.5)*length/3-.304*np.cos(f)
            Z=(rise*(1+Y/length)+.009)-.34*(1-np.sin(f)**.77)
            P=np.column_stack([np.full(17,x+sign*.143),Y,Z])
            bloom.bead(m,P,.044,WHITE,(sign,0,0),.83,n=7)
    P=np.stack([np.column_stack((x+np.full(len(y),d),y,z-h)) for d,h in
                [(-.202,.054),(-.18,.012),(-.11,0),(.11,0),(.18,.012),(.202,.054)]])
    m.grid(WHITE,P,P[...,:2]/4,.94,back=True)
    for j in (0,-1):
        p=[(x+dx,y[j],Z) for dx,Z in ((-.175,-.28),(.175,-.28),(.175,z[j]),(-.175,z[j]))]
        m.poly(FLOOD,p if j==0 else p[::-1],col=.69)
    at=np.array([x,-.19,rise+.31])
    roots._canopy(bays.m_cover(m),g,at,.41)
    roots._ivy(m,g,at,np.array([side,0.,0.]),.33,.88)
    return m


def threshold(width=3.75):
    """Staggered flags set into the soil below the lowest step."""
    m = Mesh()
    for i in range(3):
        y = -.91*(i+1)
        for j in range(3):
            x = width*(j/3-.5)
            slab(m,WHITE,x,y,x+width/3,y+.91,-.28,.09-.025*i,.017,.82)
        m.solid((0.,y+.455,-.095-.0125*i),(width,.91,.37-.025*i))
    return m


def arcade_face(seed=0):
    """Undercut returns wrap the wet underside of a single causeway arch."""
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"viaduct {seed}")
    # Start at the joint in the pier, carry the same pitch to the keystone.
    p=bays.bone(5.2,5.8,n=26,h=-1.2)
    p=np.vstack((p[1:],p[0]))
    edge=unit(np.gradient(p,axis=0)[:,::-1]*[1,-1])
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    d,y,c=np.array([[-.041,-.25,.42],[-.044,-.06,.57],[-.069,.021,.67],
                   [-.064,.102,.94],[-.009,.164,1.], [.04,.157,.57],
                   [.061,.108,.43],[.092,.116,.61],[.119,.161,1.],
                   [.134,.138,.68],[.168,.113,.51],[.215,.106,.69],
                   [.229,.169,.97],[.248,.178,.86],[.264,.144,.57],
                   [.31,.129,.72],[.337,.112,.81],[.35,-.028,.31]]).T
    xz=p+d[:,None,None]*edge
    loss=g.random(xz.shape[:2])**8
    damp=np.clip(.62-.28*xz[...,1]+.29*np.sin(run*8)+.17*loss+.29*np.sin(run*23),0,1)
    P=np.stack([xz[...,0],y[:,None]+.006-.027*loss,xz[...,1]],2)
    uv=np.stack(np.meshgrid(run/4,np.r_[0,np.cumsum(np.hypot(np.diff(d),np.diff(y)))]/4),2)
    tint=c[:,None,None]*(1.-.63*loss[...,None])*(1.-damp[...,None]*[.79,.62,.91])
    m.grid(FLOOD,P,uv,tint)
    for i in (6,13,19,24,30,36,43,48):
        u=np.array([0.,1.,0.])
        at=P[12,i]
        roots._ivy(m,g,at,u,g.uniform(.19,.41),g.uniform(.29,1.48))
    for j in range(8):
        a=g.uniform(-3.1,3.1)
        at=np.array([a,.127,5.51])
        roots._canopy(bays.m_cover(m),g,at,g.uniform(.39,.88))
        roots._ivy(m,g,at,np.array([0,1.,0]),g.uniform(.17,.42),g.uniform(.32,2.3))
    return m


def rim_mat(seed=0):
    """Roots run from a blind joint under the lip and spill into the scales."""
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"rim creeper {seed}")
    for j in range(6):
        a=g.uniform(-.09,.09)
        angle=np.linspace(a,a+g.uniform(-.03,.03),12)
        r=np.array([13.17,13.26,13.35,13.41,13.46,13.54,13.59,13.66,13.71,13.73,13.72,13.74])
        z=np.array([.98,1.,1.013,1.019,1.02,1.016,.988,.91,.85,.62,.39,.21])
        p=np.stack([r*np.cos(angle),r*np.sin(angle),z],1)
        bays.root(m,p,g.uniform(.012,.029),.76,5)
        u=roots.direction(a)
        v=roots.direction(a+math.pi/2)
        for k in (2,3,5,8,9):
            w=v*g.uniform(.08,.19)
            roots.lock(bays.m_cover(m),p[k]-w,p[k]+w,p[k+2]-p[k],"moss",
                       N=unit(u+[0,0,float(k<5)]),bow=.038)
        roots._ivy(m,g,p[7],u,.28,g.uniform(.36,1.21))
        roots._canopy(bays.m_cover(m),g,p[4],g.uniform(.26,.54))
    return m
