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
    a=np.linspace(-span/2,span/2,13)
    groove=g.random((len(z),len(a)))**6
    groove[:,[0,-1]]=0
    rad=radius[:,None]-.012*groove
    P=np.stack([rad*np.cos(a),rad*np.sin(a),z[:,None]-.007*groove],2)
    age=.27+.27*np.sin(149*a+seed)+.27*np.cos(75*a-2*seed)+.22*groove
    tint=tone[:,None,None]*(1-.55*groove[...,None])*(1-age[...,None]*[.66,.52,.81])
    arc=np.r_[0,np.cumsum(np.hypot(np.diff(radius),np.diff(z)))]
    m.grid(FLOOD,P,np.stack(np.meshgrid(a*R/4,arc/4),2),tint,back=True)
    for i in range(5):
        a=np.linspace(span*(i/5-.5)+.00022,span*((i+1)/5-.5)-.00022,5)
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
        run=np.r_[0.,np.cumsum(np.hypot(np.diff(radial),np.diff(z)))]
        m.grid(FLOOD,p,np.stack(np.meshgrid(a*R/4,run/4),2)+g.random(2),c,back=True)
        # A double cut on the inner and outer kerbs follows the paving joints.
        for j,k in ((2,3),(5,6)):
            band=p[[j,k]].copy()
            band[...,2]=1.002
            uv=np.stack(np.meshgrid((a-a[0])*5,bays.band("knots")),2)
            m.grid(TRIM,band,uv,.78,back=True)
        for j in (0,-1):
            m.poly(WORN,p[:,j] if j else p[::-1,j],col=.46)
    # Ribs gather at a rounded point, and each lip turns back into the body.
    for row in (0,1):
        for i in range(6):
            a=span*((i+.25+.5*row)/6-.5)
            u=np.array([math.cos(a),math.sin(a),0])
            v=np.array([-u[1],u[0],0])
            t=np.array([-1.,-.85,-.56,-.31,0.,.31,.56,.85,1.])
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
            # Paired ridges run from the point of the shell into its shoulder.
            for side in (-1,1):
                a=p[2,4]+.01*u
                q=p[4,4+side]+.015*u
                end=p[5,4+2*side]
                pts=np.array([a,q,end])
                crest=pts+.028*u
                w=np.array([.001,.021,.004])[:,None]
                Q=np.stack([pts-w*v,crest,pts+w*v],1)
                m.grid(FLOOD,Q,np.stack(np.meshgrid([.2,.22,.24],[.6,.64,.67]),2),
                       np.broadcast_to([.48,.96,.59],(3,3)),back=True)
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
        z=np.r_[np.linspace(0,height-1.48,6 if lean else 10),height-np.array([1.23,1.09,.87,.75,.48,.22,.02])]
    t=z/top
    flutes=(.5+.5*np.cos(a*12))**1.76
    f=np.interp(z/height,[0,.21,.58,.83,.93,1.],[1.28,1.04,.97,.90,1.,1.72])
    if not broken:
        # Let the heart of the flower close inside the splayed petals.
        # A level drum here would cut a straight line through their keels.
        f[-6:]=[.9,.811,.736,.741,.811,.38]
    rad=r*f[:,None]*(.926+.128*flutes)
    loss=g.random(rad.shape)**8
    loss[:,0]=loss[:,-1]
    rad-=.018*loss
    h=np.broadcast_to(z[:,None],rad.shape).copy()
    if not broken:
        h[-1]+=r*.65
        h[-2]+=.085*np.cos(a*6)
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
        # Hollow tracery. The flutes separate around a lancet beneath each leaf.
        # The lip bends outward over its own shadow before returning to the tip.
        import bloom_ay as bloom
        petals=5+seed%2
        for i in range(petals):
            angle=math.tau*i/petals
            u=roots.direction(angle)
            v=roots.direction(angle+math.pi/2)
            h=g.uniform(.44,.84)
            opening=g.uniform(1.54,1.94)
            for sign in (-1.,1.):
                t=np.linspace(0.,1.,8)
                theta=angle+sign*math.pi/petals*(1.-t**3)**.79
                rad=r*(.92+.17*t+.58*t**2)
                z=height-1.92+1.94*t
                path=np.stack([rad*np.cos(theta),rad*np.sin(theta),z],1)
                bloom.bead(m,path,.067,WHITE,u,.71+.27*t,.41+.59*np.sin(t*2.37),n=5)
                # A second order returns across the opening at half height.
                s=np.linspace(0.,1.,6)
                a=angle+sign*math.pi/petals*(1.-s**2)*.92
                rho=r*(1.08+.24*s+.22*s**2)
                line=np.stack([rho*np.cos(a),rho*np.sin(a),height-.99+.78*s],1)
                bloom.bead(m,line,.03,FLOOD,u,.92,n=4)
            t=np.linspace(0.,1.,7)
            curve=t*t*(3.-2.*t)
            radius=r*(.887+(opening-.887)*curve+.31*t**8)
            high=height-.56+(.71+h)*t-.24*t**6
            path=radius[:,None]*u+high[:,None]*[0,0,1]+g.uniform(-.114,.114)*t[:,None]**2*v
            width=r*(.022+.75*np.sin(math.pi*t)**.81)
            x,d=np.array([[-1,-.12],[-.98,.14],[-.76,.18],[-.68,-.06],[-.33,-.19],
                          [0,.14],[.33,-.19],[.68,-.06],[.76,.18],[.98,.14],[1,-.12],[0,-.48],[-1,-.12]]).T
            leaf=path[:,None]+width[:,None,None]*(x[:,None]*v+d[:,None]*u)
            colour=np.interp(d,[-.48,-.19,.0,.18],[.35,.5,.74,1.])
            m.grid(WHITE,leaf,np.stack(np.meshgrid(x*.067+i*.16,high/4),2),(.72+.28*t[:,None])*colour)
            m.poly(WHITE,leaf[-1,:-1],col=.79)
            for k in (5,):
                bloom.bead(m,leaf[:,k],.02,FLOOD,u,.96,.16+np.sin(t*math.pi),n=4)
            # The inner whorl appears through the raised lips of the outer one.
            axis=roots.direction(angle+math.pi/petals)
            bloom.folio(m,r*.58*axis+[0,0,height-.21],r*1.04*axis+[0,0,height+h],
                        axis,r*.51,.074,.084,WHITE,.97,6,shallow=True)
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
    import well_ay
    Q.put("AySpringJamb", well_ay.jamb, 0,s,0)
    Q.put("AySpringIvy", well_ay.jamb_creepers, 0,s,0)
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
        slab(m,TRIM,x-.37,1.99,x+.37,length-2.27,-.17,.18,.024,row=bays.band("mould"),under=True)
        m.solid((x,(length-.28)/2,-.045),(.74,length-4.26,.25))
        slab(m,TRIM,x-.19,-2.27,x+.29,length-2.27,-.074,.155,.023,row=bays.band("knots"))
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
    """A mangrove grows from the broken parapet. Each root forks on its way down."""
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"arcade tree {seed}")
    at=np.array([(-2.,2.14,-1.6)[seed%3],-.41,-.05])
    u=np.linspace(0.,1.,16)
    h=(2.4,3.13,4.52)[seed%3]
    trunk=at+np.stack([(.4*np.sin(u*4+seed)+(.93,-.38,-.78)[seed%3])*u,.36*u+.23*np.sin((3+seed)*u),h*u],1)
    roots._bark(bays.m_cover(m),trunk,.28*(1.-.89*u),10,2.,.83)
    for j in (3,6,9,12,14):
        a=2.4*j+1.39*seed
        d=roots.direction(a)
        p=trunk[j]+d*(u*g.uniform(1.12,2.41))[:,None]+np.stack([u*0,.09*np.sin(u*3),(1.11+.41*math.sin(a))*u**1.63],1)
        roots._bark(bays.m_cover(m),p,.093*(1.-.96*u),6,a,.82)
        for k in (9,13,15):
            roots._canopy(bays.m_cover(m),g,p[k],g.uniform(1.13,2.31))
    for i in range(7):
        d=g.uniform(-1.,1.)
        # Sweep out from the trunk above the highest parapet. Keep every
        # junction above its coping and carry the same skin over the ledge.
        start=trunk[6+i%2]
        path=start+np.stack([d*u+.13*np.sin(6*u+i)*u,
                          (.32-start[1])*np.minimum(1.,u*3.5)+.074*np.sin(14*u+i)*u,
                          -start[2]*np.minimum(1.,u*2.1)**2-g.uniform(1.37,5.85)*u**2.53+.11*np.sin(u*5)],1)
        roots._root(bays.m_cover(m),path,.16*(1.-.987*u**.69),7,i,.86)
        for j in (5,9,12):
            q=path[j]+np.stack([.32*u*np.cos(4*u+i+j),.11*u,-u*g.uniform(.25,1.5)],1)
            roots._root(bays.m_cover(m),q,.047*(1.-.964*u),4,i,.76)
            if j==5:
                roots._ivy(m,g,path[j],np.array([0.,1.,0]),.42,g.uniform(1.,3.))
    # A second generation threads between parapet joints instead of dropping straight down.
    for j in range(3):
        start=trunk[5+j%2]
        end=(-1 if start[0]>0 else 1)*(1.19+.86*j)
        x=start[0]+(end-start[0])*u
        y=start[1]+(.31-start[1])*np.minimum(1.,u*3.)+.063*u*np.sin(14*u+j)
        z=start[2]-(start[2]+.37)*np.minimum(1.,u*2.2)**2-.28*np.sin(u*9+j)*u-u**5*(.45+j*.68)
        path=np.stack([x,y,z],1)
        roots._root(bays.m_cover(m),path,.106*(1.-.968*u),5,j,.72)
        for k in (7,11,14):
            roots._ivy(m,g,path[k],np.array([0.,1.,0.]),.38,g.uniform(.41,1.51))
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
    z=rise*(1+y/length)+.873
    # Solid returns below the rake, following the step pitch.
    for i in range(6):
        h=rise*(i+.5)/6+.86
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
            f=np.linspace(0,math.pi,13)
            Y=-length+(i+.5)*length/3-.304*np.cos(f)
            Z=(rise*(1+Y/length)+.501)-.32*(1-np.sin(f)**.77)
            P=np.column_stack([np.full(13,x+sign*.143),Y,Z])
            bloom.bead(m,P,.052,WHITE,(sign,0,0),.83,n=6)
            for k in (1,-1):
                # Two lancets split from the spring point and follow the rake.
                d=np.array([sign,0.,0.])
                A=P[6]+[0,0,-.265]+.016*d
                B=P[6+k*4]+.014*d
                bloom.folio(m,A,B,d,.065,.064,.049,FLOOD,.97,7)
                bloom.bead(m,P[::2]+d*.023-[0,0,.072 if k==1 else -.086],
                           .019,WHITE,d,.86,n=4)
            if i in (0,2):
                at=P[2]+[.052*sign,0,.07]
                roots._ivy(m,g,at,d,.21,.31)
        for i in (4,24):
            at=np.array([x+sign*.151,y[i],z[i]-.015])
            roots._canopy(bays.m_cover(m),g,at,.18)
            roots._ivy(m,g,at,np.array([sign,0.,0.]),.14,.31)
    P=np.stack([np.column_stack((x+np.full(len(y),d),y,z-h)) for d,h in
                [(-.202,.054),(-.18,.012),(-.11,0),(.11,0),(.18,.012),(.202,.054)]])
    m.grid(WHITE,P,P[...,:2]/4,.94,back=True)
    for j in (0,-1):
        p=[(x+dx,y[j],Z) for dx,Z in ((-.175,-.28),(.175,-.28),(.175,z[j]),(-.175,z[j]))]
        m.poly(FLOOD,p if j==0 else p[::-1],col=.69)
    at=np.array([x,-.19,rise+.71])
    roots._canopy(bays.m_cover(m),g,at,.41)
    roots._ivy(m,g,at,np.array([side,0.,0.]),.33,.88)
    return m


def threshold(width=3.75):
    """Broken flags over a projecting bed. Plants start between the kerbstones."""
    from stock import FLOOD, PAVE
    import roots_ay as roots
    m,g=Mesh(),bays.rng("fallen landing")
    for i in range(4):
        y=-.71*(i+1)
        x0=width/2-.28
        z=.086-.025*i
        slab(m,FLOOD,-x0-.396,y-.074,x0+.396,y+.738,-1.34,z-.112,.049,.54)
        slab(m,WHITE,-x0-.345,y-.03,x0+.345,y+.712,z-.135,z-.071,.016,.62)
        seams=[-x0]+[u+.18*(-1)**i+g.uniform(-.1,.1) for u in (-.73,.03,.83)]+[x0]
        for j,(a,b) in enumerate(zip(seams,seams[1:])):
            top=z-g.uniform(0,.015)
            slab(m,WHITE,a,y,b,y+.71,-.213,top,g.uniform(.018,.034),g.uniform(.67,.97))
            # Vary the run of the veins from flag to flag, at the real pitch.
            angle=g.uniform(-1.2,1.2)
            c,s=math.cos(angle),math.sin(angle)
            p,uv,_,_=m.parts[WHITE][-1]
            uv[:]=p[...,:2]@np.array([[c,-s],[s,c]])/1.41+g.random(2)
            # The deepest silt follows the chipped bed between courses.
            y1=y+g.uniform(.01,.045)
            for k in range(2):
                u=g.uniform(a+.064,b-.064)
                bays.block(m,(u,y1,top-.031),g,g.uniform(.034,.06),FLOOD,.39)
        for sign in (-1,1):
            x=sign*(x0+.151)
            slab(m,WHITE,x-.15,y,x+.15,y+.71,-.32,z+.019,.034,.82)
            if i>=2 and sign>0:
                continue
            at=np.array([x+.16*sign,y,z-.024])
            if (i,sign) in ((0,1),(1,-1),(3,-1)):
                roots._canopy(bays.m_cover(m),g,at,g.uniform(.37,.56))
                roots._ivy(m,g,at,np.array([sign,0.,0.]),.19,.31)
            for k in range(int(g.integers(3,7))):
                bays.block(m,at+[sign*g.uniform(.07,.31),g.uniform(-.17,.39),-.185],
                           g,g.uniform(.049,.13),FLOOD,.61)
        m.solid((0.,y+.355,-.62-.0125*i),(width,.71,1.39-.025*i))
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
        roots._canopy(bays.m_cover(m),g,at,g.uniform(.29,.54))
        roots._ivy(m,g,at,np.array([0,1.,0]),g.uniform(.17,.42),g.uniform(.32,2.3))
    # Thread the surviving joints with small roots, staining the pier into the water.
    for side in (-1,1):
        for j in range(5):
            t=np.linspace(0.,1.,8)
            x=side*(2.81+.162*np.sin(5*t+j)+.12*np.sin(14*t+j))
            y=.123+.092*np.sin(7*t+side*j)
            z=-.48+g.uniform(.89,2.63)*t
            path=np.stack([x,y,z],1)
            roots._root(bays.m_cover(m),path,.067*(1.-.93*t),4,j,.68)
            for k in (1,3,5):
                roots._ivy(m,g,path[k],np.array([0.,1.,0.]),.28,g.uniform(.33,.64))
    return m


def rim_mat(seed=0):
    """Roots run from a blind joint under the lip and spill into the scales."""
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"rim creeper {seed}")
    for j in range((3,5,7,8,5)[seed%5]):
        a=g.uniform(-.126,.126)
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
        roots._canopy(bays.m_cover(m),g,p[4],g.uniform(.18,.37+.09*seed))
    # Small mats trail between clumps at the outer edge of the walking surface.
    for j in range(17):
        a=g.uniform(-.132,.131)
        u=roots.direction(a)
        # Let the ferns emerge between the five flags, clear of the knotwork.
        step=math.pi/60
        seam=(round(a/step-.5)+.5)*step
        p=roots.direction(seam)*g.uniform(13.32,13.55)+[0.,0.,1.003]
        roots._canopy(bays.m_cover(m),g,p,g.uniform(.21,.46),bed=lambda x,y:1.003)
        if j%3==0:
            roots._ivy(m,g,u*13.68+[0,0,.978],u,.32,g.uniform(.32,.73),
                       wall=(u*13.60,u),overhang=.04)
    return m


def water_collar(height, lean, broken, seed, waterline=3., r=.36):
    """The outer leaves spring from just under the water, splitting into paired ribs."""
    import roots_ay as roots
    import bloom_ay as bloom
    from stock import FLOOD
    g=bays.rng(f"splash {seed}")
    m=Mesh()
    wet=waterline
    for i in range(9):
        a=math.tau*i/9
        d=roots.direction(a)
        v=roots.direction(a+math.pi/2)
        span=(broken or height)-wet
        high=min(span-.26,g.uniform(.65,1.57))
        t=np.linspace(0.,1.,8)
        p=(r*(.98-.11*t+.17*np.sin(math.pi*t)))[:,None]*d
        p[:,2]=wet-.19+(high+.19)*t
        tone=.32+.63*t
        bloom.bead(m,p,.061,FLOOD,d,tone,1.-.84*t**2,n=6)
        for side in (-1,1):
            v0=p[1]
            end=p[5]+side*v*.117-d*.034
            bloom.folio(m,v0,end,d,.059,.052,.028,WHITE,g.uniform(.61,.89),6)
        at=p[2]+d*.037
        roots._canopy(bays.m_cover(m),g,at,g.uniform(.21,.39))
        roots._ivy(m,g,at,d,.26,.41)
        for j in range(3):
            ray=at+v*g.uniform(-.085,.085)
            path=ray+d*(.31*t+.046*np.sin(8*t))[:,None]
            path[:,2]-=(ray[2]-wet+.073)*t**1.4
            roots._root(bays.m_cover(m),path,.019*(1.-.88*t),4,a+j,.71)
    for rows in m.parts.values():
        for p,_,_,n in rows:
            p[...,0]+=lean*p[...,2]/height
            n[...,2]-=lean*n[...,0]/height
            n[:]=unit(n)
    return m


def intrados(seed):
    """Wedge-shaped blocks bedded against the actual nineteen-point opening."""
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"voussoir {seed}")
    o=bays.bone(5.2,5.8,n=18,h=-1.2)
    line=np.vstack((o[1:],o[0]))
    p=[]
    for a,b in zip(line,line[1:]):
        p.extend(np.linspace(a,b,math.ceil(np.linalg.norm(b-a)/.6),endpoint=False))
    p=np.array([*p,line[-1]])
    N=unit(np.gradient(p,axis=0)[:,::-1]*[-1,1])
    # An uninterrupted dark stone bed lies behind the dressed face. Both
    # long edges continue beneath the rolled mouldings on the two banks.
    xz=p+.051*N
    bed=np.stack([np.column_stack([xz[:,0],np.full(len(p),y),xz[:,1]]) for y in (-2.176,2.176)])
    uv=np.stack(np.meshgrid(np.linspace(0.,3.2,len(p)),[0,1.]),2)
    m.grid(WHITE,bed,uv,.46)
    m.grid(WHITE,bed,uv,.39,back=True)
    for i in range(len(p)-1):
        for j in range(4):
            t=np.array([0.,.081,.92,1.])
            a=p[i]+t[:,None]*(p[i+1]-p[i])
            b=N[i]+t[:,None]*(N[i+1]-N[i])
            y=np.array([-2.104,-2.034,-1.122,-1.052])+j*1.052
            h=g.uniform(.068,.105)+.035*(j in (0,3))
            loss=g.uniform(.0,.021,(4,4))
            # Both edges of each joint share the same witness line, including
            # the return into the archivolt at the outside of the well.
            depth=np.full((4,4),.096)
            depth[1:3,1:3]+=.175*h-.32*loss[1:3,1:3]
            if j==0:
                depth[0]=.084
            if j==3:
                depth[-1]=.084
            q=a+b*depth[...,None]
            P=np.stack([q[...,0],y[:,None]+0*q[...,0],q[...,1]],2)
            damp=np.clip(.48-.72*P[...,2]+.16*np.sin(P[...,1]*7+i),0,1)
            c=np.outer([.45,.98,.92,.48],[.61,.93,.96,.52])*g.uniform(.71,1.)
            uv=np.stack([P[...,1]/2.2,.17*i+.18*t+0*P[...,1]],2)
            angle=g.uniform(-.89,.89)
            ca,sa=math.cos(angle),math.sin(angle)
            uv=uv@np.array([[ca,sa],[-sa,ca]])+g.random(2)
            m.grid(WHITE if g.random()<.54 else FLOOD,P,uv,
                   c[...,None]*(1.-damp[...,None]*[.73,.57,.82]))
    return m


def end_wall(seed):
    """Stone courses and two reinforcing ribs at a severed end of the road."""
    from stock import FLOOD
    import roots_ay as roots
    import bloom_ay as bloom
    m=Mesh()
    g=bays.rng(f"abutment {seed}")
    for i in range(11):
        z=-.83+i*.58
        seams=[-2.05]+[x+.49*(i%2)+g.uniform(-.15,.15) for x in (-1.3,-.29,.82)]+[2.05]
        for a,b in zip(seams,seams[1:]):
            slab(m,FLOOD,a,-.1,b,g.uniform(.083,.154),z,z+.58,g.uniform(.022,.053),g.uniform(.63,.92))
    for side in (-1,1):
        for i in range(3):
            u=np.linspace(0.,1.,12)
            x=side*(1.41+.12*i-(.47*i+.21)*u**4)
            p=np.stack([x,.16+.14*u**5,5.51*u-.14],1)
            bloom.bead(m,p,.087,WHITE,n=7)
        at=np.array([1.21*side,.18,5.49])
        roots._canopy(bays.m_cover(m),g,at,.67)
        roots._ivy(m,g,at,np.array([0,1.,0]),.53,3.24)
    m.shade(lambda p,n: np.interp(p[:,2],[-.5,.12,1.31],[.32,.66,1.])[:,None])
    return m


def fallen(n=2,r=.42,seed=8):
    """A pair of shattered sections showing the flutes in cross-section."""
    from stock import FLOOD, jag
    import roots_ay as roots
    m,g=Mesh(),bays.rng(f"drums{seed}")
    x=0.
    for i in range(n):
        length=(1.29,.66,.85)[i%3]
        a,y=(.49,-.68,.15)[i%3],g.uniform(-.25,.25)
        axis=roots.direction(a)
        side=roots.direction(a+math.pi/2)
        at=np.array([x+length/2,y,r*.67])
        t=np.linspace(0.,math.tau,61)
        u=np.array([-.5,-.45,-.39,-.16,.14,.34,.45,.5])[:,None]
        v=side*np.cos(t)[:,None]+np.sin(t)[:,None]*np.array([0.,0.,1.])
        loss=g.uniform(0,1,(len(u),len(t)))**5
        loss[:,-1]=loss[:,0]
        wear=(2*u)**10
        rad=r*(.88+.14*(.5+.5*np.cos(12*t))**1.5)-loss*(.017+.079*wear)
        run=u*length+wear*((.041+.062*(i%2))*np.cos((5+i)*t+i)-.055*loss)
        P=at+run[...,None]*axis+rad[...,None]*v
        tone=(.41+.49*np.clip(P[...,2]*2.,0.,1.))*(1.-.48*loss)
        m.grid(FLOOD,P,np.stack([np.broadcast_to(t,rad.shape)*r/4,run/4],2),tone,True)
        jag(m,WHITE,P[-1,:-1],axis,g,.16)
        jag(m,WHITE,P[0,:-1][::-1],-axis,g,.13)
        m.solid(at,(length,r*1.7,r*1.8),a)
        if i%2:
            roots._canopy(bays.m_cover(m),g,at+side*.29,.58)
        else:
            roots._ivy(m,g,at+[0,0,r-.03],side,.36,.61)
        x+=length+g.uniform(.15,.6)
    return m


def parapet(seed):
    """Broken courses fit the tops and lengths of the surviving parapet blocks."""
    from stock import FLOOD
    import roots_ay as roots
    rolls=Mesh()
    g=bays.rng(f"stone parapet {seed}")
    for x,y,z,w,d,h,_ in W.causeway(seed=seed).boxes:
        if z<=5.55:
            continue
        top=z+h*.5
        slab(rolls,TRIM,x-w/2,y-.18,x+w/2,y+.18,top-.09,top+.024,.025,.86,row=bays.band('knots'))
        slab(rolls,FLOOD,x-w/2,y-.206,x+w/2,y+.206,top+.018,top+.109,.028,.92)
        sign=math.copysign(1.,y)
        for i in (0,1):
            a=x+(-1)**i*(w*.5-.095)
            u=np.array([a,y+.149*sign,top-.093])
            for j in range(3):
                bays.block(rolls,u+[g.uniform(-.09,.087),0,-.084*j],g,.061,FLOOD,.74)
            roots._ivy(rolls,g,u,np.array([0.,sign,0.]),.18,g.uniform(.34,.81))
        for offset in np.linspace(-.45,.45,max(2,round(w/.28))):
            foot=np.array([x+offset*w,y+.099*sign,top+.07])
            roots._canopy(bays.m_cover(rolls),g,foot,g.uniform(.34,.62))
            roots._ivy(rolls,g,foot,np.array([0.,sign,0.]),.36,g.uniform(.46,1.77))
    return rolls


def splays(seed):
    """Fan ribs and small weathered joints on the spandrels of an arch."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"ribs {seed}")
    # Separate blocks bear on the face of the older continuous cornice.
    for j in range(6):
        a=-3.15+1.05*j
        z=5.37+g.uniform(-.03,.014)
        slab(m,FLOOD,a,-.018,a+1.045,g.uniform(.183,.226),5.12,z,.042,g.uniform(.56,.86))
        slab(m,TRIM,a,.039,a+1.045,.245,z-.031,z+.093,.022,.88,row=bays.band("mould"))
        roots._ivy(m,g,np.array([a+.068,.193,z+.067]),np.array([0.,1.,0.]),.26,g.uniform(.41,1.64))
    for j in range(2):
        a=-3.15
        while a<3.14:
            b=min(3.15,a+g.uniform(.76,1.28))
            z=4.914+.284*j
            slab(m,FLOOD,a,-.035,b,g.uniform(.054,.098),z,z+.281,.019,g.uniform(.56,.89))
            a=b
    for side in (-1,1):
        for j in range(7):
            x=side*(.14+.441*j)
            at=np.array([x,.046,5.528])
            roots._canopy(bays.m_cover(m),g,at,g.uniform(.38,1.11))
            roots._ivy(m,g,at,np.array([0.,1.,0]),.43,g.uniform(.37,2.1))
        for i in range(5):
            a=side*(.49+i*.48)
            t=np.linspace(0.,1.,11)
            u=1.-t
            x=side*2.935*u**1.2+a*(1-u**1.2)
            h=3.01+2.11*(1.-u**(3.7-.38*i))
            y=.087+.087*np.sin(math.pi*t)
            p=np.stack([x,y,h],1)
            bloom.bead(m,p,.061,FLOOD,n=6,taper=.83+.24*t)
            bloom.folio(m,p[-6],(a,.153,5.13),(0,1,0),.087,.06,.045,WHITE,.97)
        for i in range(7):
            x=side*(.29+i*.43)
            at=np.array([x,.052,5.31])
            if g.random()<.79:
                roots._ivy(m,g,at,np.array([0.,1.,0]),.27,g.uniform(.48,2.03))
            if not i%2:
                roots._canopy(bays.m_cover(m),g,at+[0,.04,.14],.58)
    return m


def stair_screen(side,width=3.,rise=1.):
    """A second order of folded leaves divides the inclined panels."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD, LEAF
    m=Mesh()
    length=round(rise/.166)*.32
    x=side*(width/2+.181)

    def cap(u,v):
        return rise*(1+v/length)+.873

    g=bays.rng(f"trefoil {side}")
    for sign in (-1,1):
        d=np.array([sign,0.,0.])
        for i in range(3):
            y=-length+(i+.5)*length/3
            z=rise*(1+y/length)+.49
            for k in (-1,1):
                t=np.linspace(0.,1.,7)
                v=y+k*(.309-.308*t**2.63)
                h=rise*(1+v/length)+.034+.571*t
                p=np.stack([x+sign*(.195+.044*np.sin(t*math.pi)),v,h],1)
                bloom.bead(m,p,.042,FLOOD,d,.91,n=6)
                q=np.stack([p[:,0]-.032*sign,p[:,1],p[:,2]+.067],1)
                bloom.bead(m,q,.022,WHITE,d,.86,n=5)
                # Join the paired leaves at the head beneath the roll.
                bloom.folio(m,p[-4],(x+sign*.149,y+k*.142,z+.197),d,
                            .038,.063,.012,FLOOD,.88,5)
                bloom.folio(m,p[2],(x+sign*.19,y+.086*k,z+.106),d,.046,.041,.026,WHITE,.96)
                bloom.folio(m,p[0],(x+sign*.201,y+k*.214,z-.091+.108*k),d,.058,.052,.027,WHITE,.83)
            if (i+side*sign)%3:
                # Follow the stair cheek's raking cap. The mat hugs the roll
                # and the hanging shoot clears the projecting ribs below.
                v=y+.31
                at=np.array([x,v,cap(x,v)])
                roots._canopy(bays.m_cover(m),g,at+.11*d,.227,bed=cap)
                lip=at+.22*d-[0,0,.072]
                start=len(m.parts[LEAF])
                roots._ivy(m,g,lip+.025*d,d,.192,.49,wall=(lip,d),overhang=.035)
                # The lowest corners can splay sideways over a raised leaf.
                # Keep the narrow throat clear, following the ribs beside it.
                for xyz,*_ in m.parts[LEAF][start:]:
                    u,t,h=xyz.transpose(2,0,1)
                    across=abs(t-v)
                    low=h<cap(u,t)-.22
                    u+=sign*np.where(low & (across>.09),np.maximum(.282-abs(u-x),0.),0.)
    return m


def offerings_bank():
    """Moss at the two ends of the spring apron leaves the kneeling place free."""
    import roots_ay as roots
    m=Mesh()
    g=bays.rng("altar margin")
    for side in (-1,1):
        d=np.array([side,0.,0.])
        for j in range(13):
            at=np.array([side*g.uniform(2.965,3.004),g.uniform(-.41,1.86),.988])
            roots._canopy(bays.m_cover(m),g,at,g.uniform(.18,.42))
            roots._ivy(m,g,at,d,.38,g.uniform(.4,1.43))
    return m
