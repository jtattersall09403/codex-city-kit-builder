"""Carved limestone for public halls. Metres, front +Y. Arches spring from the same
line as the flutes. Leave the volume behind a screen free for a passage or recess."""
import math
import numpy as np

import bays
from stock import FLOOD, BRONZE, WHITE, TRIM, WELK, SILT, DARK, PAVE, LEAF, FOLIAGE, leaf, sweep, slab, unit
from lite import cliff, climber
from lite.mesh import Mesh

pi = math.pi


def bead(m,path,r=.04,mat=WHITE,normal=(0,1,0),tone=1.,taper=None,n=6,depth=1.):
    a = np.arange(n)*2*pi/n
    section = r*np.column_stack((np.cos(a),np.sin(a)*depth))
    sweep(m,mat,path,section,up=normal,scale=taper,col=tone,smooth=True,
          row=BRONZE.v("worn",[.03,.97]) if mat==BRONZE.mat else None)


def folio(m,base,tip,out,wide,proud,hook=0.,mat=WHITE,tone=1.,n=7,shallow=False):
    """Fold the edges back to make a cupped leaf and turn its tip out."""
    t=np.linspace(0,1,n)
    a,b=np.asarray(base),np.asarray(tip)
    f=unit(out)
    d=unit(np.cross(b-a,f))
    curve=t[:,None]
    spine=a+(b-a)*curve+f*(proud*np.sin(pi*curve)+hook*curve**4)
    w=wide*(.024+np.sin(pi*curve**1.44)**.68)
    edge=np.array([-1.,-.53,0.,.53,1.])
    relief=np.array([0.,.22,.91,.22,0.])
    for s in [1,-1]:
        P=spine[:,None,:]+w[:,:,None]*(edge[:,None]*d+f*relief[:,None]*(.45 if s>0 else -.22))
        uv=np.stack(np.broadcast_arrays(.3+edge[None]*wide/4,t[:,None]*np.linalg.norm(b-a)/4),2)
        if mat==BRONZE.mat:
            uv[...,1]=BRONZE.v("strap",np.broadcast_to(edge*.47+.5,uv.shape[:2]))
        normal=np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])
        # A small relief against its web only needs the ridge on the reverse.
        step=2 if shallow and s<0 else 1
        c=np.broadcast_to(np.array([.68,.8,1.,.86,.69])*tone,(n,5))
        m.grid(mat,P[:,::step],uv[:,::step],c[:,::step],True,back=normal@f*s<0)


def shaft(h=6.,radius=.34,count=12,stone=WHITE,seed=0):
    """Continuous flutes dissolve into two offset whorls with rolled returns."""
    m=Mesh()
    z=np.array([0,.04,.075,.108,.18,.36,.64,.73,.79,.84,.92,.98,1.])*h
    w=np.array([1.57,1.48,1.22,1.11,.97,.89,.84,.86,.9,1.02,1.48,1.74,1.86])*radius
    t=np.linspace(0,2*pi,count*4+1)
    r=w[:,None]*(1+.063*np.cos(t*count))
    P=np.stack([r*np.cos(t),r*np.sin(t),np.broadcast_to(z[:,None],r.shape)],2)
    uv=np.stack(np.broadcast_arrays(t[None]/(2*pi),z[:,None]/4),2)
    tone=(.93+.07*np.cos(t*count))*np.interp(z,[0,.6,h*.85,h],[.44,1.,.96,.65])[:,None]
    stain=np.clip((.24+.081*np.cos(6*t)+.112*np.sin(17*t)-z[:,None]/h)*3.1,0.,1.)
    c=tone[...,None]*(1-stain[...,None]*[.82,.56,.89])
    if h>6:
        drip=np.clip((z[:,None]/h-.54)*1.96+.42*np.sin(15*t+.1*z[:,None]),0,1)
        c*=1-drip[...,None]*[.56,.42,.61]
    m.grid(stone,P,uv,c,True)
    for i in range(count):
        a=2*pi*i/count
        f=np.array([math.cos(a),math.sin(a),0.])
        for start,end,foot,reach,width,hook in [(.70,.97,.80,1.3,.54,.74),(.78,.90,.89,1.12,.42,.48)]:
            folio(m,f*foot*radius+(0,0,h*start),f*radius*reach+(0,0,h*end),
                  f,radius*width,radius*.21,hook*radius,stone,n=5,shallow=h>6)
            f=np.roll(f[:2],1)*[-math.sin(pi/count),math.sin(pi/count)]+f[:2]*math.cos(pi/count)
            f=np.r_[f,0.]
        if i%2==0:
            folio(m,f*1.55*radius+(0,0,.02),f*.83*radius+(0,0,h*.26),
                  f,.57*radius,.08,.06,stone,n=6,shallow=h>6)
    for at,k in [(.05,1.49),(.10,1.18),(.76,.95),(.78,.97)]:
        m.lathe(TRIM,(0,0,0),[(radius*(k+j),h*at+dz) for j,dz in [(-.12,-.055),(.08,0.),(-.12,.055)]],24,.92)
    if h>6:
        # Return of the plinth into the ground, its upper lip polished.
        m.lathe(FLOOD,(0,0,0),[(radius*r,z) for r,z in
                [(1.91,-.04),(1.91,.071),(1.76,.095),(1.69,.147),(1.35,.209)]],
                14,[.29,.44,.68,.46,.72])
        for P,_,C,_ in m.parts[stone]:
            a=np.arctan2(P[...,1],P[...,0])
            wet=np.clip(1.56-.98*P[...,2]+.28*np.sin(14*a)+.19*np.sin(19*a),0,1)
            C*=1-wet[...,None]*[.87,.69,.94]
    m.solid((0,0,h/2),(radius*1.79,radius*1.79,h))
    return m


def outline(rise,radius,spring,y=0.,n=10):
    """Cusp with a vertical tangent at springing and a pointed apex."""
    a=np.linspace(0,pi/2,n)
    half=np.stack([radius*(np.cos(a)**1.16),0*a+y,spring+rise*np.sin(a)],1)
    return np.vstack((half,half[-2::-1]*(-1,1,1)))


def lancet(m,w,h,y,at=0.,r=.095,mat=WHITE):
    for d,k,col in [(0.,.55,.72),(.86,1.,1.),(2.0,.43,.94)]:
        path=outline(h*.32+d*r,w*.5+d*r,h*.68+at,y+.97*r*k)
        p=np.vstack(([path[0,0],path[0,1],at],path,[-path[0,0],path[0,1],at]))
        p[[0,-1],1]=0
        bead(m,p,r*k,mat,tone=col,n=7)


def screen(w=3.,high=6.35,door=False,stone=WHITE,seed=0):
    """Ribbed niche or open threshold. Sill is flush in the open variation."""
    m=Mesh()
    r=w*.362
    h=high*.775
    a=outline(.32*h,r,.68*h)
    border=np.vstack(([r,0,0],a,[-r,0,0]))
    for i,(p,q) in enumerate(zip(border,border[1:])):
        depth = .54 if door else .924
        edge=[p,q,q-(0,depth,0),p-(0,depth,0)]
        bays.toward(m,stone,edge,(0,0,1.4),.72)
        sign=1 if i<len(a)/2 else -1
        x=w/2*sign
        for d in (0.,-depth):
            P,Q=p+(0,d,0),q+(0,d,0)
            bays.toward(m,stone,[P,Q,(x,d,Q[2]),(x,d,P[2])],(0,1 if d==0 else -2,1.),.97)
    slab(m,stone,-w/2,-.54,w/2,0,h,high,.015)
    slab(m,TRIM,-w/2,-.66,w/2,.22,high-.16,high+.08,.06,row=bays.band('mould'))
    # Cut the rolls and the narrow quirks between them in one continuous
    # section. Carry the inner roll back into the reveal behind the grille.
    section=np.array([
        [.012,-.253,.49],[-.031,-.235,.68],[-.041,-.18,.84],[-.005,-.153,.42],
        [-.004,-.048,.57],[-.073,.013,.69],[-.079,.078,.96],[-.044,.127,1.06],
        [.008,.131,.81],[.027,.098,.43],[.045,.152,.78],[.06,.218,.99],
        [.117,.264,1.1],[.174,.241,.95],[.211,.163,.69],[.216,.083,.41],
        [.25,.122,.86],[.29,.119,1.],[.33,-.012,.65]])
    d,y,tone=section.T
    levels=h*np.array([0,.026,.081,.14,.23,.37,.49,.61])
    arcs=[]
    for dx,dy in zip(d,y):
        rise=outline(.32*h+dx,r+dx,.68*h,dy,n=12)
        foot=np.stack([0*levels+r+dx,dy*np.minimum(1.,levels/.64+.25),levels],1)
        arcs.append(np.vstack((foot,rise,foot[::-1]*(-1,1,1))))
    P=np.stack(arcs,1)
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,6],axis=0),axis=1))]
    v=np.r_[0,np.cumsum(np.hypot(np.diff(d),np.diff(y)))]
    uv=np.stack(np.broadcast_arrays(u[:,None],v),2)/4
    x,z=P[...,0],P[...,2]
    # Each groove drains a separate tongue of moss from the spring or cap.
    channel=np.clip(1.33-tone,0,1)
    wet=np.clip(.83*np.exp(-z/.48)+channel*(.39+.16*np.sin(8*x+1.2*z))+
                (.47+.23*np.sin(17*x)+.15*np.cos(39*x))*np.clip((z/h-.46)*2,0,1),0,1)
    # Chip the two projecting rolls where water has opened a seam.
    # Insert the rim and bed into the profile so the damage reads in silhouette.
    g=bays.rng(f"arch-chip{seed}")
    tint=tone[None,:,None]*(1.-wet[...,None]*[.79,.56,.87])
    cut=set(g.choice(np.arange(5,len(P)-6),size=4,replace=False))
    strips=[]
    for j in range(len(P)):
        strips.append((P[j],uv[j],tint[j]))
        if j not in cut:
            continue
        line=g.uniform(.32,.68)+g.uniform(-.115,.115,(len(d),1))
        scar=g.uniform(.2,1.,(len(d),1))
        scar[[0,1,2,3,4,17,18]]=0
        for edge,shade in ((-1.,.7),(0.,.11),(1.,1.17)):
            t=line+edge*(.012+scar*.074)
            def sample(A):
                return A[j]+t*(A[j+1]-A[j])
            chip=sample(P)
            if not edge:
                chip[:,1]-=scar[:,0]*.038
            strips.append((chip,sample(uv),sample(tint)*(1.+scar*(shade-1.))))
    m.grid(stone,*map(np.stack,zip(*strips)),back=True)
    if door:
        # Recessed carved archivolt returning down both jambs.
        back=P[:,0].copy()
        back[:,1]=-depth+.088
        back[:,0]*=.971
        bead(m,back,.065,TRIM,n=6,tone=.97-.59*wet[:,0])
    for j in range(3):
        level=h+.084+j*.332
        for i in range(j+1):
            x=(i-j*.5)*.88
            arch=outline(.441,.44,level,.172,n=6)
            for offset in [0.,.112]:
                rib=arch+(x,.068 if offset else -.044,offset)
                rib[:,1]*=np.sin(np.linspace(0,pi,len(rib)))**.39
                drip=.41+.28*np.sin(18*rib[:,0]+.3*j)+.12*np.sin(37*rib[:,0])
                bead(m,rib,.078,stone,n=5,tone=(.69 if offset else 1.09)*
                     (1.-drip[:,None]*[.78,.51,.92]))
            folio(m,(x,0.,level),(x,.23,level+.404),(0,1,0),.153,.114,.054,stone,n=5)
    if door:
        slab(m,TRIM,-r,-.62,r,.12,-.15,.002,.018,row=bays.band("wells"))
        m.solid((0,-.25,-.08),(2*r,.74,.16))
        for side in [-1,1]:
            m.solid((side*(w/2+r)/2,-.27,h/2),(w/2-r,.54,h))
        m.solid((0,-.27,(high+h*.7)/2),(w,.54,high-h*.7))
    else:
        slab(m,FLOOD,-w/2,-1.044,w/2,-.91,0,h,.01,.19)
        m.solid((0,-.28,high/2),(w,.6,high))
        slab(m,TRIM,-w/2,-.59,w/2,.19,0,.25,.03,row=bays.band("script"))
    return m


def tree(w=3.,high=6.35,metal=BRONZE.mat):
    """Leaf sprays cast into one continuous stem, socketed under the arch."""
    m=Mesh()
    r,h=w*.362,high*.775
    a=outline(h*.32,r,h*.68)
    g=bays.rng("branch-casting")
    plate=BRONZE.v("plate",[.036,.96])
    levels=np.linspace(.25,h*.78,10)
    z=np.r_[.19,levels[1:]-.08,levels[-1]+.28,h-.14,h+.028]
    stem=np.stack([z*0,z*0-.086,z],1)
    angle=np.arange(9)*2*pi/9
    section=np.stack([.056*np.cos(angle),.052*np.sin(angle)],1)
    sweep(m,metal,stem,section,up=(0,1,0),row=plate,smooth=True,
          scale=[1.6,1.29,.94,1.12,1.,1.03,.97,1.06,.99,1.08,.89,.72,1.45],
          col=[.75,.86,1.63,1.11,1.75,1.41,1.3,1.65,1.48,1.72,1.29,1.78,.72])
    for side in (-1,1):
        for j,z in enumerate(levels):
            dz=min(h-.14-z,.92)
            x=np.interp(z+dz,a[:10,2],a[:10,0])*side
            t=np.linspace(0,1,8)
            line=np.stack((x*(1-np.cos(t*pi/2)),.035*np.sin(t*pi)-.086,z+dz*np.sin(t*pi*.5)),1)
            line[-1,0]+=side*.054
            line=np.insert(line,-1,line[-1]-(side*.101,0,.003),axis=0)
            # Vary the oxidised seams along the casting. The first section
            # lies inside the stem, the flared end inside the stone.
            patina=g.uniform(.04,.92,len(line))
            patina[[0,1,-1]]=.94
            tone=1.94*(1.-patina[:,None]**2*[.92,.38,.46])
            angle=np.arange(5)*2*pi/5
            sweep(m,metal,line,.036*np.stack([np.cos(angle),np.sin(angle)],1),
                  up=(0,1,0),row=plate,smooth=True,col=tone,uv0=g.random(),
                  scale=np.r_[1.-.48*t[:-1],1.44,1.88])
            for k in (3,5):
                base=line[k]
                reach=min(r-abs(base[0])-.045,g.uniform(.066,.28))
                length=g.uniform(.17,.31) if k==3 else g.uniform(.12,.243)
                tip=base+(side*reach,.04,length)
                out=(side*g.uniform(-.92,.62),1.,0.)
                folio(m,base,tip,out,g.uniform(.031,.067),.088,g.uniform(-.035,.055),
                      metal,g.uniform(1.23,2.06),3 if k==5 else 4)
    return m


def feather(height=3.72,width=.49,seed=4):
    """Split quill, twisting in opposite directions about a flared socket."""
    m=Mesh()
    g=bays.rng(f"seams{seed}")
    def point(t,u,q,front):
        x=width*(.92*t**3-.38*np.sin(pi*t))
        w=width*(.018+.83*(1-t)**.57*(.74+.72*np.sin(pi*t))+.29*np.exp(-16*t))
        # Carry the same scar across the spine face and its return.
        chip=sum(depth*math.exp(-((t-level)/.022)**2)
                 for level,depth in ((.31+.043*q,.067),(.54,.025),(.72-.043*q,.042)))
        w*=1.-chip*u**4
        gap=width*.113*np.sin(pi*t**1.25)**.71
        y=front*w*(.035+.32*(1-u)) + q*.21*(t-.3)*np.sin(pi*t)+q*w*u*.47*(.64-t)
        return np.array([x+q*(gap+u*w),y,t*height])
    U=[0.,.16,.61,1.]
    h=np.linspace(0,1,23)
    for q in (-1,1):
        for sign in (-1,1):
            P=np.array([[point(t,u,q,sign) for u in U] for t in h])
            tint=np.interp(h,[0,.13,.29,1],[.32,.61,.93,1.])[:,None]*[.81,1.,.94,.75]
            waterline=np.clip(.59+.22*np.sin(16*P[...,0])-P[...,2]*.64,0.,.47)
            stain=tint[...,None]*(1.-waterline[...,None]*[1.93,1.37,2.03])
            stain[:,-1]*=(.52+.48*np.abs(np.sin(h*83+q)))[:,None]
            m.grid(WHITE,P,P[...,[0,2]]/4,stain,True,back=q*sign>0)
            for t in np.linspace(.062,.948,17):
                slope=g.uniform(.091,.181)
                path=[point(t+min(slope,.91*(1-t))*u**.78,u,q,sign)
                      +(0.,sign*.009*math.sin(pi*u),0.) for u in (.015,.16,.42,.61,.98)]
                bead(m,path,g.uniform(.016,.026),TRIM,tone=.72,taper=[.52,1.,.92,.74,.05],n=4)
            bead(m,P[:,0],.027,BRONZE.mat,tone=1.55,taper=1.-h*.86,n=5)
        for u in [0.,1.]:
            for a,b in zip(h,h[1:]):
                bays.toward(m,WHITE,[point(a,u,q,1),point(b,u,q,1),point(b,u,q,-1),point(a,u,q,-1)],
                            (q*(u-.5)*4,0,a*height),.86)
        for j in range(4):
            a=(j+.5)*pi/4
            out=np.array([q*math.sin(a),math.cos(a),0.])
            folio(m,out*.38,out*.23+(0,0,g.uniform(.34,.92)),out,.134,.079,.041,WHITE,.65,n=4)
    m.lathe(FLOOD,(0,0,0),[(.54,0),(.49,.074),(.45,.11),(.405,.112)],32,.63)
    from roots_ay import _wash
    cover=bays.m_cover(m)
    for a in g.uniform(0.,2*pi,7):
        out=np.array([math.cos(a),math.sin(a),0.])
        _wash(cover,g,.43*out+(.0,.0,.012),np.array([-out[1],out[0],0.]),
              -out,g.uniform(.19,.49),g.uniform(.11,.32))
    for mat in (WHITE,TRIM,FLOOD):
        for P,_,C,_ in m.parts[mat]:
            x,y,z=P.transpose(2,0,1)
            tide=np.clip(1.14-z*1.53+.41*np.sin(21*x+.84*z)+.21*np.sin(y*38+2*z),0.,1.)
            C*=1.-tide[...,None]*[.86,.77,.91]
    # Fine growth in the central split and between the folded basal leaves.
    from stock import LOCKS
    from lite import cover as growth
    for side in (-1,1):
        stems=[point(t,u,q,side) for t,u,q in
               ((.138,.055,1),(.106,.18,-1),(.162,.047,-1),(.08,.36,1))]
        growth.moss(m,stems,LOCKS,seed=seed+side,long=(.19,.28),wide=(.062,.155))
        hair=[point(t+.016*side,u,q,side)+(0.,.012*side,0.)
              for t,u,q in ((.211,.08,-1),(.247,.06,-1),(.275,.035,-1),
                            (.18,.18,1),(.208,.22,1))]
        growth.moss(m,hair,LOCKS,seed=seed+11+side,long=(.12,.31),wide=(.048,.12))
        # Trace each streak on the same planes as the vane, turning the
        # corner where the central bead rolls out towards the margin.
        from stock import WASH
        from sheets import stains
        for j,q in ((2,1),(3,-1),(5,-1)):
            u,v,U,V=stains.cells()['run-blue']
            limits=(.16,.61) if j==2 else (0.,.16)
            a,b,c,d=[point(h[k],x,q,side)+(0,side*.003,0.) for k in (j,j+1) for x in limits]
            m.quad(WASH,a,b,d,c,[(u,v),(U,v),(U,V),(u,V)],.78)
    m.solid((-.08,0,height*.43),(.55,.43,height*.86))
    m.solid((0,0,.08),(.93,.72,.16))
    return m


def hanging(seed=0,w=3.,drop=2.4):
    m=Mesh()
    g=bays.rng('curtain'+str(seed))
    front=bays.face(w=w,z0=-drop-.45,z1=0.)
    green=climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF,stem=TRIM,full=.84+.11*seed,flower=.085,size=1.15)
    climber.spill(m,front,.02,w-.03,green,drop=drop,over=.31,seed=seed+55)
    # Loose trailers project beyond the outer roll and turn back under it.
    for i in range(3):
        x=g.uniform(-w*.45,w*.45)
        t=np.linspace(0,1,11)
        long=drop*g.uniform(.35,1.23)
        p=np.stack([x+.088*np.sin(t*8+i),.205+.14*(1-t)**5,-long*t+.03],1)
        p[0,1]=-.16
        bays.root(m,p,g.uniform(.012,.026),.92,5)
        climber._trail(m,green,p[1:],g.uniform(.13,.26),np.array([-1.,0.,0.]),1.,i%2)
    from lite import cover
    from stock import LOCKS
    # Grey moss hangs in loose tails under the cornice.
    ledge=g.uniform(-.73,.73)
    cover.moss(m,[(ledge+g.normal(0,.22),g.uniform(.168,.255),-.009) for _ in range(5)],
               LOCKS,seed=seed+19,long=(.26,drop*.54),wide=(.14,.41))
    return m


def moss(seed=0,span=pi/12,rows=10):
    m=Mesh()
    g=bays.rng('seams'+str(seed))
    for i in range(rows):
        z=i*.42
        for j in range(6):
            r=7.5+.8*i
            a=g.uniform(-span/2,span/2)
            X=np.array([math.cos(a),math.sin(a),0])
            Y=np.array([-X[1],X[0],0])
            foot=X*(r-.08)+(0,0,z+.015)
            w=g.uniform(.10,.48)*Y
            cliff.card(bays.m_cover(m),foot-w,foot+w,-X*g.uniform(.09,.4)+(0,0,.028),
                       'moss',slide=a,N=(0,0,1))
            if g.random()<.29:
                tip=foot+(0,0,g.uniform(.18,.56))-.2*X
                cliff.card(bays.m_cover(m),tip-w,tip+w,foot-tip,'fern',N=-X)
    return m


def tendril(h=6.3,seed=2):
    from roots_ay import lock
    m=Mesh()
    g=bays.rng(f"pier-root-{seed}")
    for i in range(5):
        a=g.uniform(.33,pi-.33)
        z=np.linspace(h,0,26)
        r=.33+.28*(z/h)**8+.25*(1-z/h)**8
        q=a+.24*np.sin(z*1.6+i)+z*.11
        xy=np.stack([np.cos(q),np.sin(q)],1)*r[:,None]
        p=np.column_stack((xy,z))
        v=np.array([math.cos(a),math.sin(a),0])
        foot=p[-1]
        bays.root(m,np.vstack((p,foot+v*.28,foot+v*g.uniform(.6,1.3)-(0,0,.03))),g.uniform(.019,.047),.89,5)
        # Lace adjacent root stations together. Stagger the locks so that
        # the growth does not all start at the same courses on every root.
        for j in g.choice(np.arange(1,24),14,replace=False):
            f=np.array([math.cos(q[j]),math.sin(q[j]),0.])
            lateral=np.array([-f[1],f[0],g.uniform(-.28,.28)])*g.uniform(.024,.118)
            start=p[j]+(p[j+1]-p[j])*g.random()+f*.008
            lock(bays.m_cover(m),start-lateral,start+lateral,
                       p[j+1]-p[j]+f*.033-(0,0,g.uniform(.02,.42)),
                       "beard",col=g.uniform(.75,1.49),bow=.026,N=f)
            lock(bays.m_cover(m),start-lateral,start+lateral,
                       p[j+1]-p[j]+f*.012,"moss",col=.93,N=f)
    return m


def witness(height=4.38,stone=WHITE,hand=1,upper=False):
    """Body and hooded head with crystal. Fit witness_hands at the same origin."""
    from scipy.interpolate import CubicSpline
    import works_ay as W
    m=Mesh()

    def curve(rows,n):
        return CubicSpline(np.linspace(0.,1.,len(rows)),rows)(np.linspace(0.,1.,n))

    def finish():
        return Mesh().add(m,scale=(.79,.84,height/4.38))

    if upper:
        # Hollow the eyes either side of a continuous bridge. The brow, cheek,
        # chin and lip are changes of depth, never painted bands around the head.
        z=np.array([3.47,3.491,3.519,3.548,3.568,3.584,3.598,3.612,3.638,3.655,
                    3.669,3.686,3.71,3.739,3.758,3.771,3.791,3.812,3.838,3.875,
                    3.935,4.,4.059,4.106,4.126])[:,None]
        a=np.array([-pi,-2.33,-1.77,-1.31,-1.06,-.868,-.705,-.55,-.428,-.316,
                    -.213,-.117,0.,.117,.213,.316,.428,.55,.705,.868,1.06,1.31,1.77,2.33,pi])[None]
        shape=CubicSpline([3.47,3.509,3.574,3.724,3.83,3.978,4.074,4.126],
                          [.032,.092,.135,.182,.187,.171,.113,.014])(z)
        x=-shape*np.sin(a)
        y=.096+shape*np.cos(a)+.043*np.exp(-((z-3.546)/.09)**2)
        def relief(u,v,w,d):
            return np.exp(-((abs(x)-u)/w)**2-((z-v)/d)**2)*np.maximum(0.,np.cos(a))
        y+=.091*relief(0.,3.682,.032,.082)+.033*relief(.032,3.671,.022,.019)
        y-=.043*relief(.083,3.778,.059,.045)
        y+=.017*relief(.082,3.765,.051,.015)+.026*relief(.081,3.826,.071,.022)
        y+=.018*relief(.103,3.715,.051,.033)
        y+=.017*relief(.017,3.61,.048,.012)+.019*relief(0.,3.584,.058,.012)
        y-=.017*relief(.019,3.598,.041,.008)
        tone=.98-.14*relief(.085,3.778,.066,.046)-.27*relief(.071,3.772,.052,.011)-.31*relief(.015,3.598,.047,.008)
        # The shaded undercuts remain in the stone even under a frontal lamp.
        tone-=.51*relief(.029,3.655,.022,.013)+.42*relief(.073,3.758,.057,.012)
        tone-=.34*relief(.022,3.598,.05,.009)+.27*relief(.104,3.81,.055,.015)
        tone-=.25*relief(.048,3.699,.018,.047)+.19*relief(0.,3.565,.064,.017)
        P=np.stack((x,y+.224*(z-3.71),z-.224*(y-.11)),2)
        face=P
        m.grid(stone,P,np.stack(np.broadcast_arrays(.57+a*.043,z/4),2),tone,True)
        for q in (-1,1):
            # A fine raised edge traces the closed upper lid.
            for k,h in [(16,.006),(18,.011)]:
                # Follow the actual sculpted surface, including the bowed outer canthus.
                arc=face[k,13:20].copy()
                arc[:,0]*=-q
                arc[:,1]+=.002
                arc[:,2]-=np.sin(np.linspace(0,pi,len(arc)))*(.009 if k==16 else -.008)
                bead(m,arc,h,stone,tone=.54 if k==16 else .72,
                     taper=np.sin(np.linspace(.09,3.05,len(arc))),n=5)
            # French curve at the crown, rolled towards the chin on its return.
            line=curve([[0.,.339,4.326],[q*.112,.352,4.295],[q*.213,.368,4.188],
                        [q*.269,.367,4.028],[q*.267,.325,3.813],[q*.25,.277,3.651],
                        [q*.305,.266,3.419],[q*.419,.218,3.211],[q*.472,.177,3.056]],23)
            bead(m,line,.039,stone,taper=np.linspace(1.,1.22,len(line)),n=7,depth=1.39)
            bead(m,line+(-q*.019,.039,-.018),.011,BRONZE.mat,n=5)
            a=np.linspace(0,pi*.651,13)[None,:]
            f=np.linspace(0,1,len(line))[:,None]
            x=line[:,0:1]*(np.cos(a)+.545*np.sin(a))+.024*q*np.sin(a*11+3*f)*np.minimum(1.,f*4)
            y=line[:,1:2]-.626*np.sin(a*.76)
            z=line[:,2:]-.132*np.sin(a*.75)*(1.-f)
            m.grid(stone,np.stack((x,y,z),2),np.stack(np.broadcast_arrays(a/5,f/2),2),
                   .81+.088*np.sin(a*11+3*f),True,back=q<0)
            # Locks sweep out from the centre part, then fall behind the jaw.
            for j in range(3):
                d=.026*j
                hair=curve([(0,.298-d,3.989+d),(q*.096,.267-d,3.968+d),
                            (q*(.169+d),.201-d,3.86+d),(q*(.191+d),.131-d,3.67),
                            (q*(.17+d),.099-d,3.51),(q*(.214+d),.113-d,3.343),
                            (q*(.29+d),.111-d,3.203)],13)
                bead(m,hair,.036,stone,tone=.74-.085*j,n=6,
                     taper=[.7,.98,1.,1.1,.96,.84,1.,1.16,1.19,1.32,1.36,1.2,.8])
        # Return the inside of the hood from the rolled hem into a pleated
        # backing. Keep the top tucked into the roll and the foot in the robe.
        u=np.linspace(-1.,1.,17)[None,:]
        x=line[1:,0:1]*u
        z=np.broadcast_to(line[1:,2:],x.shape)
        depth=np.interp(z,[3.05,3.45,3.72,3.88,4.,4.16,4.33],
                        [.08,.015,.052,.128,.251,.249,.335])
        pleat=np.cos(6*pi*u+np.sin(8*z))
        y=depth+(line[1:,1:2]-depth)*u**4+.014*pleat*(1.-u**4)
        m.grid(stone,np.stack((x,y,z),2),np.stack((x/4,z/4),2),
               .58+.087*pleat-.12*u**2,True)
        W.crystal(m,(0,.572,2.844),.312,.081,seed=9)
        return finish()

    slab(m,stone,-.54,-.43,.54,.43,0,.23,.047,.83)
    m.lathe(stone,(0,0,.2),[(.514,0),(.501,.055),(.449,.12),(.002,.12)],20,.96,.82)
    # Several fine, deep channels on the front gather at the girdle. Wider
    # returns at the back let the carved tunic bear against the niche.
    t=np.linspace(0,1,18)[:,None]
    a=np.r_[np.linspace(-pi,-1.36,4)[:-1],np.linspace(-1.36,1.36,27),
            np.linspace(1.36,pi,4)[1:]][None,:]
    r=CubicSpline([0,.16,.45,.60,.67,.74,.80,.879,.94,1],
                  [.448,.375,.324,.314,.268,.307,.39,.363,.161,.135])(t)
    phase=a*13+hand*(1.74*np.sin(t*7)+1.7*t)
    w=r+.056*np.cos(phase)*np.interp(t,[0,.59,.71,.94],[1.,.91,.51,.11])
    x=-w*np.sin(a)+.035*hand*np.sin(2*pi*t)
    y=w*np.cos(a)*.89+.023*np.cos(t*pi)+.038*np.exp(-((t-.8)/.055)**2)
    z=.298+t*3.34-.16*np.cos(a)**2*np.exp(-((t-.72)/.21)**2)
    uv=np.stack(np.broadcast_arrays(a/(2*pi),z/4),2)
    m.grid(stone,np.stack([x,y,z],2),uv,.799+.174*np.cos(phase),True)
    for q in (-1,1):
        # Fine nested V folds wind over the sternum into the waistband.
        for i in range(3):
            path=curve([(q*(.159+.071*i),.092,3.456-.083*i),
                        (q*(.171+.065*i),.208,3.302-.087*i),
                        (q*(.105+.061*i),.312,3.118-.107*i),
                        (q*(.012+.056*i),.331,2.964-.127*i),
                        (-q*.103,.247,2.774-.136*i)],9)
            bead(m,path,.034,stone,taper=np.sin(np.linspace(.27,2.82,9)),n=5)
        rows=curve([[.396,.14,.294,.15,3.345],[.524,.244,.292,.225,3.063],
                    [.573,.281,.262,.349,2.804],[.577,.263,.205,.433,2.714],
                    [.557,.23,.208,.407,2.505],[.529,.195,.275,.325,2.192],
                    [.473,.184,.235,.308,1.842],[.371,.239,.089,.352,1.498],
                    [.255,.321,-.055,.39,1.172],[.197,.359,-.126,.406,.911],
                    [.251,.323,-.093,.411,.646],[.409,.189,.167,.409,.302]],23)
        xo,yo,xi,yi,z=rows.T[:,:,None]
        t=np.linspace(0,1,15)[None,:]
        phase=6*pi*t+1.47*np.sin(3.3*z)*np.sin(pi*t)
        d=.029*np.cos(phase)+.059*np.sin(pi*t)
        x=q*(xo+(xi-xo)*t+.43*d)
        y=yo+(yi-yo)*t+d+.039*q*hand*np.exp(-((z-.907)/.348)**2)
        z=z-.141*np.sin(pi*t)*np.exp(-((z-2.64)/.38)**2)
        m.grid(stone,np.stack((x,y,z),2),np.stack(np.broadcast_arrays(t*.16,z/4),2),
               .808+.165*np.cos(phase),True,back=q>0)
        u=np.linspace(0,pi/2,7)[None,:]
        flank=np.stack((x[:,0:1]*np.cos(u),y[:,0:1]-.46*np.sin(u),
                        np.broadcast_to(z[:,0:1],(len(z),7))),2)
        m.grid(stone,flank,np.stack(np.broadcast_arrays(u/4,z[:,0:1]/4),2),.78,True,back=q<0)
        bead(m,np.stack((x[:,-1],y[:,-1],z[:,-1]),1),.022,stone,n=5)
    m.solid((0,0,.13),(1.08,.86,.26))
    m.solid((0,0,2.14),(.78,.62,4.28))
    return finish()


def witness_hands(height=4.38,stone=WHITE):
    """Paired arms of the witness, fitted around the lower welkynd facets."""
    from scipy.interpolate import CubicSpline
    m=Mesh()
    for q in (-1,1):
        # The palm turns from the upturned forearm into a near vertical fan
        # of knuckles. The last two stations round off the heel of the hand.
        rows=np.array([
            [.324,.073,3.123,.109,.107],[.389,.133,2.881,.129,.111],
            [.449,.211,2.688,.114,.107],[.393,.382,2.651,.091,.094],
            [.305,.483,2.705,.075,.079],[.234,.535,2.746,.059,.062],
            [.186,.568,2.789,.066,.087],[.145,.587,2.83,.061,.099],
            [.115,.596,2.856,.046,.083],[.099,.60,2.869,.013,.042]])
        rows=CubicSpline(np.arange(len(rows)),rows)(np.linspace(0,9,28))
        path=rows[:,:3]*[q,1,1]
        normal=unit(np.gradient(path,axis=0))
        side=unit(np.cross(normal,[0.,0.,1.]))
        up=unit(np.cross(normal,side))
        a=np.linspace(0,2*pi,15)[None,:]
        P=path[:,None,:]+side[:,None,:]*(rows[:,3:4]*np.cos(a))[...,None]
        P+=up[:,None,:]*(rows[:,4:]*np.sin(a))[...,None]
        length=np.cumsum(np.linalg.norm(np.gradient(path,axis=0),axis=1))
        m.grid(stone,P,np.stack(np.broadcast_arrays(a/47,length[:,None]/4),2),.94,True)
        m.poly(stone,P[-1,:-1],col=.81)

        # Bell cuff with a recessed bronze binding between the rolled stone lips.
        axis=normal[13]
        origin=path[13]
        for mat,profile in [
                (stone,[(-.064,.075),(-.055,.102),(-.043,.109),(-.032,.102),
                        (-.028,.089),(.018,.086),(.025,.098),(.039,.099),
                        (.048,.09),(.051,.053)]),
                (BRONZE.mat,[(-.024,.088),(-.018,.095),(.009,.092),(.016,.085)])]:
            d,r=np.array(profile).T
            sweep(m,mat,origin+axis*d[:,None],np.column_stack((np.cos(a[0,:-1]),np.sin(a[0,:-1]))),
                  scale=r,smooth=True,row=BRONZE.v("worn",[.04,.96]) if mat==BRONZE.mat else None)

        # Each finger bends twice, with a wide first knuckle and rounded pad.
        # The tips clasp the front facets and step down beneath the crystal.
        for i,(z,tip,y,r) in enumerate([(2.89,2.971,.651,.024),(2.85,2.923,.653,.025),
                                        (2.81,2.876,.638,.023),(2.776,2.835,.617,.021)]):
            x=.153-.008*i
            b=.019+.005*i
            joints=np.array([(x+.012,.58,z),(x,.62,z+.009),
                             (x-.017,.648,z+.019),(.086,.671-.009*i,tip-.035),
                             (.049,.665-.011*i,tip-.014),(b,y,tip)])
            points=CubicSpline(np.arange(6),joints)(np.linspace(0,5,11))
            points*= [q,1,1]
            angles=np.arange(8)*pi/4
            sweep(m,stone,points,r*np.column_stack((np.cos(angles),np.sin(angles))),
                  up=(0,0,1),scale=[1.22,1.21,1.18,1.05,1.12,1.,.91,.98,.84,.73,.36],
                  col=[.73,.86,.93,.85,.98,.94,.78,.96,.97,.95,.89],smooth=True,caps=(False,True))
        thumb=np.array([(.213,.545,2.761),(.189,.513,2.815),(.157,.495,2.871),
                        (.113,.49,2.909),(.084,.502,2.94),(.058,.524,2.953)])
        points=CubicSpline(np.arange(6),thumb)(np.linspace(0,5,11))*[q,1,1]
        sweep(m,stone,points,.031*np.column_stack((np.cos(angles),np.sin(angles))),
              up=(0,1,0),scale=[1.24,1.42,1.39,1.22,1.,.94,1.,.89,.85,.73,.32],
              col=.91,smooth=True,caps=(False,True))
    return Mesh().add(m,scale=(.79,.84,height/4.38))


def vault(width=5.10,run=3.,rise=1.97,stone=WHITE,wall=False):
    """Fan webs turn up over the aisle openings. Adjacent vaults share the
    same longitudinal spring curve, even at different heights and spans."""
    m=Mesh()
    aisle=width<=2
    reach=width*.5
    half=run*.5
    def web(u,v):
        a=np.sin(u)
        throat=np.maximum(0.,1-(v/half)**2)**.55
        return (rise*(.81*a+.19*(1-np.cos(u)))
                -.16*np.cos(v*pi/run)**2*a+.27*run*throat*(1-a)**1.32)
    for q in (-1,1):
        t=np.linspace(0,pi/2,11 if aisle else 13)[:,None]
        y=half*np.cos(np.linspace(pi,0,17))
        P=np.stack(np.broadcast_arrays(q*reach*np.cos(t),y,web(t,y)),2)
        m.grid(stone,P,np.stack(np.broadcast_arrays(t/2,y/4),2),.84,True,back=q==1)
        # Deep roll beneath the meeting line. The paired fillets sit just
        # inside their respective webs, picking up the flutes of each capital.
        edge_z=web(0.,y)
        for inset,r,lower in [(.061,.087,.035),(.151,.046,.053)]:
            path=np.stack((np.full_like(y,q*(reach-inset)),y,edge_z-lower),1)
            bead(m,path,r,stone,normal=(q,0,0),n=6,taper=1.+.34*(y/half)**4)
        for edge in (-1,1):
            count=4 if aisle or wall else 5
            u=np.linspace(0,pi/2,13 if aisle or wall else 15)
            for j in range(count):
                k=(j/(count-1))**1.32
                v=edge*(half-.062-k*(half-.062)*np.sin(u)**1.72)
                x=q*reach*np.cos(u)
                z=web(u,v)-.062
                if aisle:
                    x-=q*.174*np.cos(u)**4
                    z-=.612*np.cos(u)**6
                else:
                    z-=.242*np.cos(u)**8
                path=np.stack((x,v,z),1)
                bead(m,path,.079 if j==0 else .052,stone,n=6,
                     taper=1.67-.79*np.sin(u))
    if wall:
        # On the blind (+X) side a palmette grows out of the script band.
        # Leave the matching open side of the vault clear over the aisle.
        for j in range(-4,5):
            a=j*.31
            folio(m,(reach-.031,.039*j,-.149*run),
                  (reach-.011,.33*run*math.sin(a),run*(.292*math.cos(a)-.081)),
                  (-1,0,0),run*.041,.071,.043,stone,n=6)
        for q in (-1,1):
            t=np.linspace(0.,1.,13)
            path=np.stack((reach-.053-.037*np.sin(pi*t),
                           q*run*(.035+.365*t),run*(.165*t-.146-.033*np.sin(2*pi*t))),1)
            bead(m,path,.037,stone,normal=(-1,0,0),n=6,taper=1.45-.93*t)
            for j in range(3):
                folio(m,(reach-.018,q*run*(.12+.069*j),-.139*run),
                      (reach-.01,q*run*(.256+.061*j),(-.103+.027*j)*run),
                      (-1,0,0),run*.025,.043,.015,stone,n=5)
    return m


def corbel(width=.33, drop=.74,stone=WHITE):
    """A hanging bud opens into the four branches of the aisle vault."""
    m=Mesh()
    profile=[(.015,-1.),(.22,-.91),(.27,-.78),(.23,-.72),(.58,-.47),
             (.8,-.25),(.94,-.14),(.84,-.08),(.88,.05),(1.05,.21),(1.19,.56)]
    m.lathe(stone,(0,0,0),[(width*r,drop*z) for r,z in profile],24,.9)
    for j in range(12):
        a=math.tau*j/12
        f=np.array([math.cos(a),math.sin(a),0.])
        folio(m,f*width*.11-(0,0,drop*.93),f*width*.8-(0,0,drop*(.16+.08*(j%2))),
              f,width*.295,width*.198,width*.12,stone,n=7)
        folio(m,f*width*.78-(0,0,.12*drop),f*width*1.01+(0,0,drop*(.58-.22*(j%2))),
              f,width*.37,width*.19,width*.28,stone,n=6)
    for z,r in [(-.13,.89),(-.032,.95),(-.76,.255)]:
        m.lathe(TRIM,(0,0,z*drop),[(width*(r+j),dz*width)
                                   for j,dz in [(-.14,-.12),(.09,-.04),(.09,.04),(-.14,.12)]],20,.95)
    return m


def canopy(width=1.53,h=5.16,stone=WHITE):
    """Cut a deep apse behind the keeper. The reveals roll into the crown."""
    m=Mesh()
    r=width*.5
    slab(m,stone,-r,-.34,r,-.243,0,h+.29,.028,.63)
    # Stepped intrados with a dark joint between the two lobes.
    # A continuous curve from jamb to crown, with a vertical tangent where
    # it leaves the jamb. The paired fillets run the full length of the arch.
    a=np.linspace(0,pi/2,22)
    half=np.stack(((r-.178)*np.cos(a),0*a,h*(.67+.273*np.sin(a)+.028*(1-np.cos(a)))),1)
    base=np.vstack((half,half[-2::-1]*(-1,1,1)))
    base=np.vstack(([base[0,0],0.,0.],base,[-base[0,0],0.,0.]))
    for d,y,tone in [(-.024,.081,.96),(.021,.061,.79),(.079,.062,.97),(.142,.015,1.)]:
        edge=base.copy()
        edge[:,0]*=1.+d/(r-.178)
        edge[:,1]+=y
        edge[:,2]+=d*np.maximum(edge[:,2]-h*.67,0)/(h*.301)
        bead(m,edge,.018 if d<.05 else .044,stone,tone=tone,n=6)
    arc=base[:,None,:]
    off=np.array([-.023,-.042,-.054,-.068,-.061,.028,.042,.081,.121,.186])[None,:]
    y=np.array([-.255,-.184,-.089,.019,.082,.075,-.007,.081,.027,-.071])[None,:]
    x=arc[...,0]*(1+off/(r-.178))
    z=arc[...,2]+off*np.maximum(arc[...,2]-h*.67,0)/(h*.301)
    P=np.stack((x,np.broadcast_to(y,x.shape),z),2)
    uv=np.stack((z/4,np.broadcast_to(y/4,x.shape)),2)
    tone=np.array([.43,.52,.64,.83,1.,.83,.53,.94,.81,.61])
    m.grid(stone,P,uv,np.broadcast_to(tone,x.shape),True,back=True)

    for side in (-1,1):
        for j in range(3):
            folio(m,(side*(r-.125),.065,.09),(side*(r-.15+.084*(j-1)),.096,.56+.33*j),
                  (0,1,0),.08,.066,.02,stone)
        for j in range(4):
            folio(m,(0.,.008,h+.25),(side*(.22+.152*j),.012,h-.12-.188*j),
                  (0,1,0),.109,.071,.03,stone)
        for j in range(4):
            folio(m,(side*.02,-.213,h-.72),
                  (side*(.051+.115*j),-.214,h-.209-.038*j**2),(0,1,0),
                  .075,.052,.011,stone,.77)
    return Mesh().add(m,scale=(.88,1.,1.))


def _press_oak():
    """Fine straight stock for hand tools and their splintered edges."""
    from dataclasses import replace
    from stock import W
    return replace(W,metres=1.16)


def press(w=1.16,deep=.82,high=1.68):
    """Pin vise on a stone bed. Four splayed braces carry the screw's load."""
    from lite import craft
    from dataclasses import replace
    from sheets import metal
    oak=_press_oak()
    bronze=replace(BRONZE,metres=metal.METRES)
    m=Mesh()
    for q in (-1,1):
        x=q*(w/2-.094)
        craft.member(m,(x,0,.121),(x,0,high),.158,.214,oak,"beam1",up=(0,1,0),arris=.013)
        for j in (-1,1):
            craft.member(m,(x,j*.081,.74),(x,j*(deep/2-.053),.123),.095,.135,oak,"beam0",arris=.007)
        for z in (.605,high-.334):
            craft.hoop(m,(x,0,z+.0335),(0,0,1),.158,.214,.067,bronze,"strap",up=(0,1,0),col=1.31)
            craft.pin(m,(x,-.117,z+.0335),(x,.117,z+.0335),.011,bronze,"plate",8,col=1.33)
        # Bury the low toe of each angled tenon above the yoke soffit
        # (high-.217), keeping the inner corner clear of the spindle.
        craft.member(m,(x,0,high-.519),(x*.39,0,high-.155),.106,.132,oak,"beam0",
                     up=(0,1,0),arris=.009)
        for face in (-1,1):
            # Seated washer with a rolled rim and peened pin through both leaves.
            craft.turned(m,(x,face*.124,high-.106),(0,face,0),
                         [(0,.058),(.013,.061),(.020,.057),(.023,.052),(.022,.032)],
                         bronze,"bar",12,col=np.broadcast_to(
                             np.array([.52,.90,1.78,1.29,.56])[:,None],(5,13)),cap=False)
        craft.pin(m,(x,-.146,high-.106),(x,.146,high-.106),.023,bronze,"plate",10,col=1.42)
        for j in (-1,1):
            craft.pin(m,(x-.056,j*.278,.211),(x+.056,j*.278,.211),.021,BRONZE,"bar",6)
        # The end hoops arrest the split running out from each pin.
        craft.hoop(m,(q*w*.49,0,high-.111),(1,0,0),.269,.212,.038,bronze,"bar",col=1.37)
        craft.pin(m,(q*w*.49,-.146,high-.158),(q*w*.49,.146,high-.158),.009,bronze,"bar",7)
        craft.turned(m,(x,0,high-.011),(0,0,1),[(0,.063),(.016,.063),(.023,.051),
                     (.043,.047),(.048,.04)],bronze,"bar",7)
    # Thrust bearing below the crossbar and socket in the hammer.
    for z,scale in ((.74,1.),(high-.257,.82)):
        craft.turned(m,(0,0,z),(0,0,1),[(t,r*scale) for t,r in
                     [(0,.143),(.012,.143),(.018,.117),(.033,.112),(.043,.112)]],
                     bronze,"strap",11,col=1.02)
    g=bays.rng("clamp")
    # The later repair plates cross the mortises and wrap onto the feet.
    for q in (-1,1):
        x=q*(w/2-.094)
        for j in [-1,1]:
            y=j*(deep*.5-.069)
            craft.member(m,(x-.107,y,.145),(x+.107,y,.145),.056,.013,BRONZE,"strap",arris=.002)
            # A dog driven down through both leaves of the runner.
            a=x+j*q*.051
            craft.member(m,(a,y,.145),(a,j*(deep*.5+.009),.145),.042,.014,BRONZE,"strap",arris=.002)
            craft.member(m,(a,y,.007),(a,j*(deep*.5+.009),.007),
                         .042,.014,BRONZE,"strap",arris=.002)
            craft.member(m,(a,j*(deep*.5+.002),0.),(a,j*(deep*.5+.002),.152),
                         .042,.014,BRONZE,"strap",up=(0,1,0),arris=.003)
            for z in (.043,.112):
                craft.pin(m,(a,y,z),(a,j*(deep*.5+.009),z),.009,BRONZE,"bar",7,heads=(False,True))
            for side in [-1,1]:
                a=x+side*.074
                craft.pin(m,(a,y,.139),(a,y,.158),.011,BRONZE,"bar",6,heads=(False,True))
        for side in [-1,1]:
            for j in range(4):
                x0=x+g.uniform(-.061,.061)
                v=side*.108
                bead(m,[(x0,v,.114),(x0+.006,v,.19),
                        (x0-.002,v,.31),(x0+.002,v,g.uniform(.36,.66))],
                     .0043,DARK,n=3,tone=.48,taper=[1.34,.86,.54,.07])
                if j%2:
                    craft.member(m,(x0,side*.098,.344),
                                 (x0+q*.024,side*.136,.148),
                                 .017,.015,oak,"edge",arris=0,taper=.07)
    for rows in m.parts.values():
        for pos,uv,c,norm in rows:
            x,y,z=pos.transpose(2,0,1)
            damp=np.clip(.94-z*3.85+.12*np.sin(66*x)+.17*np.sin(45*y),0,1)
            c*=1.-damp[...,None]*np.array([.27,.21,.34])
            if rows is m.parts[oak.mat]:
                c*=1.61
    # Both ends of the spindle are buried in the bearings. Sink the
    # roots of each flank into it and spend the hidden faces on the arc.
    craft.turned(m,(0,0,.74),(0,0,1),[(0,.078),(high-.83,.078)],
                 BRONZE,"plate",24,col=.73,cap=False)
    a=np.linspace(0,pi*26,13*24+1)
    z=.749+(high-.983)*a/a[-1]
    radius=np.tile([.075,.098,.075],(len(a),1))
    # Run out inside the tapered top bearing, clear of its shoulder.
    radius[-6:,1]=np.linspace(.098,.084,6)
    thread=np.stack((np.cos(a)[:,None]*radius,np.sin(a)[:,None]*radius,
                     z[:,None]+[-.017,0.,.017]),2)
    uv=np.stack(np.broadcast_arrays((.09*a/bronze.metres)[:,None],
                                     bronze.v("worn",[.04,.5,.96])),2)
    # Oxide survives in the roots. The nut polishes only the crest.
    colour=np.column_stack((.54+0*a,1.68+.23*np.sin(2.3*a),.65+0*a))
    m.grid(bronze.mat,thread,uv,colour,back=True)
    # Rolled lips and a pair of recessed seats around the handle.
    # Use the whole edged row between the seats, with a rubbed return.
    for profile,row,tints in [
            ([(0,.077),(.111,.077),(.119,.095),(.131,.095),(.138,.079)],
             "worn",[.52,.76,1.47,1.59,.59]),
            ([(.138,.079),(.148,.083),(.158,.081),(.292,.081),(.301,.079)],
             "strap",[.59,1.45,.82,1.19,.59]),
            ([(.301,.079),(.307,.081),(.322,.087),(.332,.066)],
             "worn",[.59,.93,1.61,.87])]:
        craft.turned(m,(0,0,high-.102),(0,0,1),profile,bronze,row,18,
                     col=np.broadcast_to(np.array(tints)[:,None],(len(tints),19)),
                     cap=False)
    # Close just the exposed end in the same frame as craft.turned.
    a=np.linspace(0,2*pi,18,endpoint=False)
    rim=.066*np.stack((np.sin(a),np.cos(a)),1)[::-1]
    m.poly(bronze.mat,np.column_stack((rim,np.full(len(a),high+.230))),
           rim+[.5,bronze.v("plate",.5)],.89)
    centre=np.array([0.,0.,high+.153])
    axis=unit((.39,.10,0.))
    stop=[(.17,.031),(.331,.033),(.359,.032),(.37,.041),
          (.387,.042),(.399,.036),(.403,.028)]
    craft.turned(m,centre,axis,[(-d,r) for d,r in reversed(stop)]+stop,
                 oak,"beam0",10,col=1.82)
    for q in (-1,1):
        craft.turned(m,centre,q*axis,[(.334,.032),(.337,.036),(.352,.036),(.355,.031)],
                     bronze,"bar",10,col=1.19,cap=False)
    m.solid((0,0,.38),(w,deep,.76))
    m.solid((0,0,high*.5+.35),(w,.35,high-.59))
    return m


def press_wear(w=1.16,deep=.82,high=1.68,seed=7):
    """Cut bed, runners and yoke. Shares the spindle datum and collision of press()."""
    oak=_press_oak()
    from lite import craft
    m=Mesh()
    g=bays.rng(f"wedges{seed}")

    def cleft(at,axis,length,b,h,n):
        # Follow one wandering check through the end grain and both faces.
        along=np.array(axis)
        side=np.cross((0,0,1),along)
        u=np.linspace(-.5,.5,n)
        u[1:-1]+=g.uniform(-.32,.32,n-2)/n
        seam=.008*np.sin(14*u+g.random()*5)+g.uniform(-.004,.004,n)
        gap=.002+.014*(2*u)**6+g.uniform(0,.004,n)
        for half in (-1,1):
            loops=[]
            for t,mid,open_ in zip(u,seam,gap):
                z=mid+half*open_
                outside=h*half - (g.uniform(0,.012) if half>0 and abs(t)>.4 else 0.)
                y=b-g.uniform(0,.004)
                a,c,d,e=g.uniform(.005,.016,4)
                if g.random()<.32:
                    c+=.012
                if g.random()<.24:
                    a+=.011
                # Leave a strip of intact cheek even at the widest check.
                limit=.44*abs(outside-z)
                a,c,d,e=np.minimum([a,c,d,e],limit)
                # In the local (side, vertical) plane the upper leaf runs CCW.
                loop=[(-y+a,z),(y-d,z),(y,z+half*d),(y,outside-half*e),
                      (y-e,outside),(-y+c,outside),(-y,outside-half*c),(-y,z+half*a)]
                loops.append(loop if half>0 else loop[1::-1]+loop[:1:-1])
            v,z=np.asarray(loops).transpose(2,0,1)
            run=length*u[:,None]+np.zeros_like(v)
            run[[0,-1]]+=g.uniform(-.015,.015,(2,1))
            P=at+run[...,None]*along+v[...,None]*side+z[...,None]*[0,0,1]
            for i in range(8):
                pair=[i,(i+1)%8]
                row="edge" if i%2 else ("beam1" if half>0 else "beam0")
                # A changing bevel width must not bend the fibres at the
                # arris. Run the edge strip straight along the two rails.
                V=np.broadcast_to([0.,1.],(n,2)) if i%2 else (
                    z[:,pair] if i in (2,6) else v[:,pair])
                uv=np.stack((g.random()+run[:,pair]/oak.metres,
                             oak.v(row,.05+.90*(V-V.min())/max(.02,np.ptp(V)))),2)
                tone=.12 if i==0 else (1. if i%2 else g.uniform(.87,1.13))
                m.grid(oak.mat,P[:,pair],uv,tone*1.53,smooth=False)
            offset=g.integers(0,8)
            for end,order in [(0,slice(None,None,-1)),(-1,slice(None))]:
                uv=np.stack(((offset+.5+.48*v[end]/b)/8,oak.v("end",.5+.48*z[end]/h)),1)
                m.poly(oak.mat,P[end,order],uv[order])
    cleft(np.array([0,0,high-.111]),(1,0,0),1.1*w,.1345,.106,22)
    for q in (-1,1):
        x=q*(w/2-.094)
        cleft(np.array([x,0,.073]),(0,1,0),deep,.103,.073,12)
        # Tangled fibres still joined to the outside of each crushed toe.
        for j in (-1,1):
            for i in range(5):
                y=j*(deep*.5-g.uniform(.042,.2))
                z=g.uniform(.011,.068)
                craft.member(m,(x+q*.089,y,z),(x+q*g.uniform(.115,.167),y+j*g.uniform(.07,.165),
                             g.uniform(.003,.024)),g.uniform(.014,.032),.012,oak,"edge",
                             arris=0,taper=.17)

    # Strips torn free where each pin wedges the yoke open. A few still
    # hang over the cheek of the beam, inside the end hoop.
    fibres=bays.rng("yoke fibres")
    for q in (-1,1):
        for j in (-1,1):
            for i in range(5):
                z=high-.111+fibres.choice([-1,1])*fibres.uniform(.027,.083)
                x=q*w*fibres.uniform(.19,.44)
                craft.member(m,(x,j*.12,z),(x-q*fibres.uniform(.109,.262),
                             j*fibres.uniform(.146,.165),z+fibres.uniform(-.023,.017)),
                             .019,fibres.uniform(.012,.028),oak,"edge",arris=0,taper=.05)
            for i in range(4):
                craft.member(m,(q*w*.52,j*fibres.uniform(.035,.106),high-.072),
                             (q*(w*.55+fibres.uniform(.015,.068)),j*fibres.uniform(.048,.127),
                              high-fibres.uniform(.08,.121)),
                             .026,.017,oak,"edge",arris=0,taper=.11)

    # Chipped rings. Tight groups of three stations fold a fracture into
    # the side and both rims. Keep the inner bearing surfaces level.
    for k,(z,r,h,aspect) in enumerate([(0,.426,.176,.86),(.175,.408,.167,.86),
                                       (.341,.390,.168,.86),(.508,.216,.238,1.)]):
        a=np.linspace(0,2*pi,36,endpoint=False)+g.uniform(-.031,.031,36)
        breaks=np.array([7,15,22,28,33])+g.integers(-1,2,5)
        # Split two checks into forks, opening into the lip.
        branches=breaks[[0,2]]
        a=np.sort(np.r_[a,a[breaks]-.028,a[breaks]+.028,
                         a[branches]+.052,a[branches]+.078])
        n=len(a)
        dark=np.ones(n)
        cracks=breaks+2*np.arange(5)+1+[0,2,2,4,4]
        dark[cracks]=g.uniform(.13,.33,len(cracks))
        loss=g.uniform(.021,.052,n)*(1-dark)
        chip=g.uniform(.002,.032,n)**2/.032
        R=r-g.uniform(.0,.007,n)-loss
        A=np.broadcast_to(a,(8,n)).copy()
        drift=.018*np.sin(4*a+k)+.009*np.cos(8*a)
        # Bend whole sections together to keep the fracture flanks apart.
        A[1:7]+=(np.arange(6)[:,None]-2)*drift
        A[1:7]+=np.sin(3*a+k)*np.array([-.06,-.044,.046,-.033,.017,.038])[:,None]
        rad=np.array([0*R,R-.029,R-.004,R,R,R-.006,R-.022-chip,0*R])
        Z=z+np.array([0*R,0*R,.016+chip*.45,h*.48+g.uniform(-.016,.015,n),
                      h-.023-chip-loss*.53,h-.008-chip*.45,h+0*R,h+0*R])
        for rift in cracks[[0,2]]:
            fork=rift+2
            rad[3:7,fork]-=[.005,.019,.034,.047]
            Z[4:6,fork]-=[.029,.02]
        # Split a circular bruise out of just one side of each fracture.
        for j,rift in enumerate(cracks):
            q=rift+(-1)**j
            k=2+j%3
            rad[k:k+2,q]-=g.uniform(.012,.029,2)
            Z[k,q]-=g.uniform(.004,.015)
            dark[q]=g.uniform(.46,.83)
            A[k:k+2,rift]+=g.uniform(-.014,.014,2)
        P=np.stack((rad*np.cos(A),aspect*rad*np.sin(A),Z),2)
        C=np.array([.5,.44,.64,.9,.96,.98,.93,.59])[:,None]*dark
        C[3:7,cracks[[0,2]]+2]=np.array([.65,.18,.12,.09])[:,None]
        C[[0,7]]=.64
        C*=g.uniform(.84,1.06,(8,n))
        for lo,hi in [(0,1),(1,6),(6,7)]:
            pts=P[lo:hi+1]
            uv=pts[:,:,:2]/4 if lo!=1 else np.stack((A[1:7]*r/4,Z[1:7]/4),2)
            idx=np.r_[np.arange(n),0]
            tex=uv[:,idx]
            if lo==1:
                tex[:,-1,0]+=2*pi*r/4
            m.grid(WHITE,pts[:,idx],tex+[.23*k,.16*k],C[lo:hi+1,idx],smooth=False)
        # Flints still caught in the opening of the main check.
        # Each starts below the face and tears out across the grain.
        from processional_ay import _chips
        for j in cracks:
            d=np.array([math.cos(a[j]),math.sin(a[j])*aspect,0.])
            t=g.integers(2,5)
            _chips(m,g,P[t,j]+d*.013,(.024,.017,.015),g.uniform(.66,1.04),4)
    # Fallen flakes caught between the runners, concentrated beneath
    # the front breaks. Embed their roots in the pavement.
    for j in (-1,1):
        for i in range(23):
            x=g.uniform(-.36,.36)
            y=j*(.377-.21*x*x+min(.12,g.exponential(.037)))
            size=g.uniform(.014,.055)
            if i%3:
                a=g.uniform(-pi,pi)
                craft.member(m,(x,y,.002),(x+size*2*math.cos(a),y+size*2*math.sin(a),.008),
                             size*.56,size*.44,oak,"edge",arris=0,taper=.06)
            else:
                a=np.linspace(0,2*pi,5,endpoint=False)+g.random()
                ring=np.stack((x+size*np.cos(a),y+size*.61*np.sin(a),a*0-.009),1)
                tip=[x+size*.33,y,size*.81]
                for u,v in zip(ring,np.roll(ring,-1,0)):
                    m.poly(WHITE,[u,v,tip],col=g.uniform(.64,1.))
                m.poly(WHITE,ring[::-1])
    return m


def apron(w=3.,d=1.53,h=.55,seed=0):
    """A skirt of overlapping scales. Open ends return under the moulding."""
    m=Mesh()
    slab(m,WHITE,-w/2,-.25,w/2,d,-.072,h-.099,.021,.79)
    slab(m,TRIM,-w/2,-.25,w/2,d+.057,h-.124,h,.019,row=bays.band('mould'))
    for j in range(3):
        for i in range(3):
            r=w/6-j*.063
            path=outline(.375-j*.057,r,.008,d+.007,n=6)
            bead(m,path+((i-1)*w/3,0,0),.028,FLOOD,n=5)
    g=bays.rng(f'apron{seed}')
    cover=bays.m_cover(m)
    # Replace the square, uniformly lit cap with wet flags. The channel
    # sinks towards the middle of each stone and spills past the outer edge.
    del m.parts[PAVE]
    xx=np.linspace(-w/2+.019,w/2-.019,28)
    yy=np.array([-.231,.22,.64,1.,d-.12,d+.038])[:,None]
    X,Y=np.broadcast_arrays(xx,yy)
    damp=np.clip(.28+.67*np.exp(-(w/2-abs(X))*2.4)+.15*np.sin(13*X+Y)
                 +.21*np.sin(27*X+2*Y+seed)+.24*np.cos(6*X-3*Y+seed),0.,1.)
    H=h-.004*damp*np.sin((Y+.231)*pi/(d+.269))
    m.grid(FLOOD,np.stack((X,Y,H),2),np.stack((X,Y),2)/4+seed*.27,
           .73-damp[...,None]*[.67,.56,.69])
    # Replace the long unbroken front bevel with individual worn edges.
    del m.parts[TRIM][4:6]
    rim=np.linspace(-w*.5,w*.5,43)
    tongue=np.clip(.36+.19*np.sin(rim*8+seed)+.27*np.cos(23*rim)+.26*np.sin(49*rim+seed),0.,1.)
    face=d+.057
    z=np.array([h-.124,h-.019,h])[:,None]-.013*tongue**2*np.array([[0.],[1.],[0.]])
    X,Y=np.broadcast_arrays(rim,np.array([face,face,face-.019])[:,None])
    lip=np.stack([X,Y,z],2)
    lip[-1,:,0]*=(w-.038)/w
    shade=np.array([.34,.78,.69])[:,None,None]*(1.-tongue[None,:,None]*[.91,.76,.96])
    m.grid(FLOOD,lip,np.stack((X/4,(z-Y)/4),2),shade,back=True)
    # A dark tide line on the stone. Joint stains run down from the coping.
    x=np.linspace(-w/2,w/2,58)
    z=np.array([0.,.036,.104,.22,.31,.41,.445])[:,None]
    X,Z=np.broadcast_arrays(x,z)
    damp=.48+.23*np.sin(4*x+seed)+.154*np.sin(17*x)+.18*g.uniform(-1,1,len(x))
    # Use the same drainage pattern on the ribs, the wall and the plants.
    source=g.uniform(-.74,.74)
    mouths=np.clip(np.r_[source+g.normal(0,.43,4),g.uniform(-w/2+.14,w/2-.14,2)],
                   -w/2+.14,w/2-.14)
    for a in mouths:
        damp+=.39*np.exp(-abs(x-a)/.12)
    wet=np.clip((.43+1.45*np.exp(-Z*11)+.85*(Z/.45)**3)*damp+.14*g.random(X.shape),0,1)
    for P,_,C,_ in m.parts[WHITE]+m.parts[FLOOD][:-2]:
        x0,y0,z0=P.transpose(2,0,1)
        stain=np.interp(x0,x,damp)*(.45+1.21*np.exp(-z0*10)+.61*(z0/h)**2)
        C*=1.-np.clip(stain,0,.95)[...,None]*[.95,.81,.98]
    m.grid(FLOOD,np.stack([X,0*Z+d+.002,Z],2),np.stack([X,Z],2)/4,
           .67-wet[...,None]*[.64,.603,.65],back=True)
    from roots_ay import _wash, _ivy, lock
    for a in mouths:
        size=g.uniform(.13,.36)
        _wash(cover,g,np.array([a,d+.044,.006]),np.array([1.,0,0]),
              np.array([0.,-1.,0]),size*1.52,size)
        _ivy(m,g,np.array((a,d+.067,h-.012)),np.array([0.,1.,0.]),size*.52,size*1.43)
        for j in range(4):
            x=a+g.uniform(-.14,.14)
            q=g.uniform(.009,.037)
            length=size*g.uniform(.34,1.35)*(1-abs(x-a)*4)
            crest=h+g.uniform(-.013,-.005)
            lock(cover,np.array([x-q,d+.042,crest]),np.array([x+q,d+.042,crest+.006]),
                       (g.uniform(-.04,.04),.056,-length),'beard',
                       N=(0,1,0),bow=-.019,col=1.12)
            cliff.card(cover,(x-q,d+.055,h+.003),(x+q,d+.055,h+.003),
                       (0,-length,.002),'moss',N=(0,0,1),col=1.28)
    # Moss follows the short returns from the column base along the
    # joint. Keep it below the lip and clear of the passage centre.
    for sign in (-1,1):
        for y in (.44,.81):
            foot=np.array([sign*w/2,d*(y+g.uniform(-.05,.05)),.005])
            _wash(cover,g,foot,np.array([0.,1.,0.]),np.array([-sign,0.,0.]),
                  g.uniform(.37,.72),g.uniform(.11,.31))
    from stock import LOCKS, WASH, SHED
    from sheets import stains, strewn
    cells=stains.cells()
    for i,a in enumerate(mouths):
        rad=g.uniform(.086,.22)
        u,v,U,V=cells['run-red' if i%2 else 'run-blue']
        length=g.uniform(.23,.56)
        eps=.0012+i*.00031
        y=d+.002+eps
        m.quad(WASH,(a-rad,y,h-.124),(a+rad,y,h-.124),(a+rad*.36,y,h-length),
               (a-rad*.42,y,h-length),[(u,V),(U,V),(U,v),(u,v)],1.36)
        u,v,U,V=cells['moss-2']
        m.quad(WASH,(a-rad,d-.31,h+eps),(a+rad,d-.31,h+eps),
               (a+rad,d+.032,h+eps),(a-rad,d+.032,h+eps),
               [(u,v),(U,v),(U,V),(u,V)],g.uniform(.94,1.52))
    # Curl the tops over the rim, bow out under the overhang, then divide
    # into fine tails. No straight edge is left hanging clear of the stone.
    for a in rim[1:-1][tongue[1:-1]>.54]:
        # Grow from the damp patches. Pull isolated drips into the outer
        # edge of the nearest patch before turning over the rolled lip.
        source=mouths[np.argmin(abs(mouths-a))]
        a=source+np.clip(a-source,-.103,.103)
        for j in range(2):
            length=g.uniform(.12,.53)*(1.-j*.48)
            r=g.uniform(.014,.058)
            x=a+g.uniform(-.046,.046)
            t=np.array([0.,.19,.46,1.])[:,None]
            width=r*np.array([.83,1.12,.87,.033])[:,None]
            X=x+g.uniform(-.047,.047)*t+width*[-1,1]
            Y=d+np.array([.013,.068,.082,.067])[:,None]+.11*width*[-1,1]
            Z=h-length*np.array([0.,0.,.24,1.])[:,None]+width*[-.33,.46]
            Z[0]=h-.009
            Z[1]=h+.006+width[1]*[-.08,.19]
            cell=g.integers(8)
            u,v=.004+cell%4*.25,.996-cell//4*.5
            uv=np.stack(np.broadcast_arrays([u,u+.242],v-.49*t),2)
            m.grid(LOCKS,np.stack((X,Y,Z),2),uv,g.uniform(.73,1.41))
    strewn.lay(m,SHED,[(a,d-.19,h) for a in mouths],size=.38,z=.004,seed=seed+4)
    m.solid((0,(d-.22)/2,h/2-.047),(w,d+.29,h+.094))
    return m


def choir_lines(run=3.,w=1.43):
    """Slender stems spring in pairs from a shared central root."""
    m=Mesh()
    for q in (-1,1):
        t=np.linspace(0,1,20)
        y=t*run-run/2
        x=q*(.025+w*.415*t**2)
        bead(m,np.stack((x,y,.002-.009*(2*t-1)**12),1),.009,BRONZE.mat,
             (0,0,1),tone=1.54,n=5,taper=.27+.73*np.sin(pi*t)**.54)
        for j in [3,8,12]:
            u=np.linspace(0,1,11)
            X=x[j]+q*(.34*u+.18*u**2)
            Y=y[j]+(run/2-y[j])*(.92*u-.38*u**2)
            bead(m,np.stack((X,Y,.002-.006*u**8),1),.008,BRONZE.mat,(0,0,1),tone=1.48,n=5,
                 taper=1.-.75*u)
            folio(m,(X[-3],Y[-3],.001),(X[-1]+q*.097,Y[-1],-.003),(0,0,1),
                  .017,.001,.001,BRONZE.mat,n=4)
        bead(m,[(q*(w+.049),-run/2,.001),(q*(w+.049),run/2,.001)],.009,BRONZE.mat,(0,0,1))
    return m


def threshold_foot(r=.76,high=.59,seed=0):
    """A whole plinth below the half roll where the raised apron stops."""
    from lite import cover
    from stock import LOCKS
    m=Mesh()
    t=np.linspace(0,2*pi,33)
    z=high*np.array([-.14,.065,.143,.22,.29,.64,.83,.9,1.])[:,None]
    wet=np.clip(1.28*np.exp(-5*(z+.05))+.21+.14*np.cos(t*9+z)+
                .23*np.sin(15*t+seed)+.18*np.cos(4*t-1.6*z),0,1)
    width=r*np.array([1.04,1.04,.979,.995,.953,.925,.94,.969,.895])[:,None]
    rad=width*(1.+.043*np.cos(t*12)-.024*wet)
    Z=z-.009*wet**3
    P=np.stack([rad*np.cos(t),rad*np.sin(t)-.013,Z],2)
    tone=np.array([.22,.51,.89,.73,.93,.78,.63,.95,.53])[:,None,None]
    m.grid(FLOOD,P,np.stack(np.broadcast_arrays(t*.183,Z*.25),2),
           tone*(1.-wet[...,None]*[.89,.78,.95]))
    m.poly(FLOOD,P[-1,:-1],col=.48)
    g=bays.rng(f'jamb-{seed}')
    cover.moss(m,P[-2,g.choice(16,9)]+(0,.011,0),LOCKS,seed=seed,
               long=(.16,.47),wide=(.095,.19))
    for a in np.arange(4)*pi/4:
        m.solid((0,0,high*.45),(r*1.88,r*.73,high*1.12),a)
    return m


def fork(high=6.35,span=3.,stone=WHITE):
    """Flared buttress. The bronze mitre receives the blue glass like a setting."""
    m=Mesh()
    for q in (-1,1):
        for j in range(4):
            t=np.linspace(0,1,13)
            x=q*(.09+.048*j+(.24+.18*j)*(1-np.cos(pi*t/2)))
            y=.297+.11*np.sin(pi*t)-.242*t**4-.18*(1-t)**4
            z=high*(1-(.54-.06*j)*(1-t))
            # The two inside ribs run to ground beside the glass. The other
            # pair sinks into the carved shaft just below the spring.
            radius=.82+.48*t
            if j<2:
                low=np.array([0,.034,.075,.112,.169,.245,.34,.41])*high
                x=np.r_[q*(.105+j*.096+.084*np.exp(-low/.78)+.033*np.sin(low*2.3)),x]
                y=np.r_[np.array([.437,.409,.315,.312,.343,.312,.29,.299])-.055*j,y]
                z=np.r_[low,z]
                radius=np.r_[[1.29,1.56,.94,1.21,1.04,.72,.61,.89],radius]
                y[8:11]=np.maximum(y[8:11],[.319,.333,.344])-.035*j
            drip=.43+.15*np.sin(11*x+z)+.165*np.cos(21*x+2*j)
            damp=np.clip(.98*np.exp(-z/.59)+drip*(.37+.76*(z/high)**3),0,1)
            bead(m,np.stack((x,y,z),1),.066,stone,n=5 if j>=2 else 6,taper=radius,
                 tone=1.05-damp[:,None]*[.83,.54,.91])
        for a,b,k in [(.43,.61,.112),(.80,.995,.168)]:
            lean=.224 if a>.7 else .025
            path=[(0,.335,a*high),(q*k,.343,high*(a+.054)),(q*k*.41,.395,high*(b-.043)),(0,.515,b*high)]
            bead(m,np.array(path)+(0,lean,0),.032,BRONZE.mat,n=6,tone=1.44)
            if q>0:
                folio(m,(0,.367+lean,a*high),(0,.527+lean,b*high),(0,1,0),k*.86,.035,.011,WELK,.48)
            bead(m,np.array(path)+(0,lean+.051,0),.012,TRIM,n=5)
            for j in range(4):
                t=np.linspace(0.,1.,6)
                p=np.stack([q*k*(.24+.77*np.sin(pi*t)),lean+.4+.089*t,
                    high*a+.143+j*.102+.211*t],1)
                bead(m,p,.018,BRONZE.mat,n=5,tone=1.22+.59*np.sin(t*pi),taper=.09+1.17*np.sin(t*pi)**.5)
            folio(m,(0,.341,a*high),(q*.214,.375,(a+.11)*high),(0,1,0),.054,.047,.03,BRONZE.mat,1.36)
    # The broad lip sits on top of the raised stage, not beneath its cap.
    # Alternating lobes grow out of the flutes and split around the grille.
    z=np.array([.503,.631,.689,.714,.786,.835,.907,1.05,1.31,1.54,1.96])[:,None]
    r=np.array([.686,.701,.642,.569,.62,.618,.526,.48,.411,.343,.24])[:,None]
    t=np.linspace(-.27,pi+.27,25)
    stain=np.clip(.84*np.exp(-2.65*(z-.55))+.23*np.cos(t*9+.36*z)+
                  .28*np.sin(19*t)+.14*np.cos(6*t-1.6*z),0.,1.)
    R=r*(1.+.058*np.cos(t*12)-.026*stain)
    Z=z-.011*stain**3
    P=np.stack([R*np.cos(t),R*np.sin(t)-.013,Z],2)
    tone=np.array([.24,.33,.78,.39,.79,.92,.6,.47,.74,.87,1.])[:,None,None]
    m.grid(FLOOD,P,np.stack(np.broadcast_arrays(t*.17,Z*.25),2),
           tone*(1.-stain[...,None]*[.91,.68,.94]),True)
    # Follow the undulation of each roll. A cast tongue runs along
    # each arris without cutting through the mouldings on its way down.
    for side in (-1,1):
        for j in range(3):
            t=np.linspace(0.,1.,len(P))
            angle=pi/2-side*(.24+.39*j-.21*t)
            X,Y,H=np.array([[np.interp(a,np.linspace(-.27,pi+.27,25),axis)
                             for axis in ring.T] for ring,a in zip(P,angle)]).T
            out=np.array([-.049,.029,.039,.072,.043,.029,.035,.028,.026,.021,-.11])
            path=np.stack((X+out*np.cos(angle),Y+out*np.sin(angle),H),1)
            bead(m,path,.031,BRONZE.mat,n=4,tone=1.33+.44*np.sin(pi*t),
                 taper=.14+1.22*(1.-t**2))
    return m


def palm(width=5.1,drop=1.54,stone=WHITE,rise=1.97):
    """A two-faced pendant. The rib returns into the two niche shoulders."""
    m=Mesh()
    for side in [-1,1]:
        for j in range(-6,7):
            a=j*pi/15
            t=drop*(1.-.26*abs(a))
            x=width*.26*math.sin(a)
            folio(m,(.035*x,side*.026,-drop),(x,side*.012,-drop+t*math.cos(a)**.41),
                  (0,side,0),.145,.123,.041,stone,n=7)
        u=np.linspace(-pi/2,pi/2,39)
        path=np.stack((width*.5*np.sin(u),0*u+side*.112,-.045-rise*(1-np.cos(u))),1)
        for r,off,mat in [(.105,.0,stone),(.046,.132,TRIM)]:
            curve=path.copy()
            curve[:,0]-=off*np.sin(u)
            curve[:,2]-=off*np.cos(u)
            bead(m,curve,r,mat,taper=.91+.47*np.sin(u)**6)
        for q in [-1,1]:
            for j in range(3):
                folio(m,(q*width*.492,side*.105,-rise-.176),
                      (q*(width*.5-.4+.18*j),side*.112,-rise+.63+.165*j),
                      (0,side,0),.127,.145,.077,stone,n=6)
    m.lathe(TRIM,(0,0,0),[(.014,-drop-.21),(.089,-drop-.11),(.071,-drop-.064),
                           (.151,-drop+.018),(.113,-drop+.065),(.137,-drop+.17)],16,.96)
    return m


def relief(span=1.0,stone=WHITE):
    """A shallow square ceiling coffer with a carved spray."""
    m=Mesh()
    d=span/2
    slab(m,stone,-d,-d,d,d,0,.22,.037,.71,under=True)
    for j,r in enumerate([d-.054,d-.105]):
        bead(m,[(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0),(-r,-r,0)],
             .049-j*.022,stone,(0,0,1),n=8)
    for j in range(-2,3):
        a=j*.508
        folio(m,(0,-d*.66,0),(d*.71*math.sin(a),d*(1.14*math.cos(a)-.48),-.017),
              (0,0,-1),d*.189,.073,.028,stone,n=7)
        vein=np.linspace(0.,1.,7)
        path=np.stack((d*.71*math.sin(a)*vein,d*(-.66+(1.14*math.cos(a)+.18)*vein),
                       -.022-.028*vein-.105*np.sin(pi*vein)),1)
        bead(m,path,.018,TRIM,normal=(0,0,1),n=5,taper=1.25-vein)
    return m


def fallen_gate(width=1.93,h=3.27,metal=BRONZE.mat):
    """The lower fork still holds. Broken spring tips writhe across the flags."""
    m=Mesh()
    for q in [-1,1]:
        r=width*.47
        bead(m,[(q*.027,0,0),(q*.031,0,h-.43),(q*.131,.094,h-.14),(q*.082,.145,h-.033)],.043,metal,taper=[1.,1.,.71,.076],tone=1.28)
        bead(m,[(q*r,0,0),(q*r,0,h*.43),(q*(r+.124),.05,h*.55),(q*(r+.19),-.012,h*.576)],.051,metal,taper=[1.,1.,.63,.09],tone=1.27)
        for j in range(7):
            a=np.linspace(0,1,13)
            x=q*r*(1.-np.cos(a*pi*.57))*(1.21 if j>=3 else .86)
            z=.11+j*.357+(.59+.198*math.sin(j))*np.sin(a*2.2)
            y=.062*np.sin(a*6+j)*a
            line=np.stack((x,y,z),1)
            bead(m,line,.041,metal,n=6,taper=1.-.47*a)
            for k in (6,10):
                folio(m,line[k],line[k]+(q*.146,.014,.17),(0,1,0),.059,.036,.01,metal,1.3,5)
            if j>=3:
                b=np.linspace(0,pi*1.37,10)
                bead(m,line[-1]+np.stack([q*.099*np.sin(b),b*.016,.114*(np.cos(b)-1)],1),
                     .024,metal,n=5,taper=1.-b*.19)
    bead(m,[(-width/2,0,.11),(width/2,0,.11)],.061,metal)
    return m


def spandrel(w=3.,high=6.35,stone=WHITE):
    """Overlapping scales set between the rib and the lip of the parapet."""
    m=Mesh()
    for q in (-1,1):
        for j in range(3):
            half=.314+.038*j
            x=q*(.69+j*.16)
            level=high-1.21-.164*j
            for k in range(3):
                arch=outline(.43+.104*k,half+.082*k,level,.172+.063*k,(5,7,6)[k])
                arch[:,1]*=np.sin(np.linspace(0,pi,len(arch)))**.33
                at=arch[:,0]+x
                rain=.43+.23*np.sin(18*at)+.18*np.cos(41*at)+.1*np.cos(93*at)
                bead(m,arch+(x,0,0),(.053,.097,.048)[k],stone,
                     tone=(.52,1.08,.71)[k]*(1.-rain[:,None]*[.85,.54,.92]),n=4)
            for d in (-1,0,1):
                folio(m,(x,.008,level+.035),(x+d*.192,.224,level+.48-abs(d)*.127),
                      (0,1,0),.078,.073,.039,stone,n=3 if d else 4,shallow=True)
        t=np.linspace(0,pi/2,15)
        path=np.stack((q*1.38*np.cos(t),.15-.16*(1-np.sin(t))**6,high-2.27+2.16*np.sin(t)),1)
        bead(m,path,.113,stone,n=5)
        bead(m,path+(0,.052,-.155),.056,TRIM,n=4)
    return m


def overgrowth(seed=0,w=3.,high=6.35):
    """Fern crowns lean out above the cap, ground ivy thrives behind the grille."""
    from roots_ay import _rosette
    m=Mesh()
    green=bays.m_cover(m)
    g=bays.rng(f"green{seed}")
    for j in range(20):
        x=g.uniform(-.96,.96)
        z=g.uniform(.25,4.44-.54*abs(x))
        _rosette(green,g,np.array((x,-.898,z)),g.uniform(.55,1.12))
        a=np.linspace(0,1,4)
        path=np.stack((x+.117*np.sin(6*a+j),-.909+.039*np.sin(pi*a),
                       z+(min(4.43-z,.68))*a),1)
        bays.root(m,path,.018,.62,4)
    for j in range(11):
        x=g.choice([-1,1])*g.uniform(.78,1.39)
        _rosette(green,g,np.array((x,g.uniform(.07,.63),.544)),g.uniform(.11,.55))
    return m


def parapet(seed=0,w=3.,high=6.35):
    """A high row of wet fern roots, separable from the understorey."""
    from roots_ay import _rosette
    m=Mesh()
    green=bays.m_cover(m)
    g=bays.rng(f"parapet{seed}")
    # Let a few of the carved heads show between the banks of fern.
    nest=g.uniform(-.29,.29)*w
    for j in range(10+seed*3):
        x=g.uniform(-w/2,w/2) if j%3==0 else np.clip(g.normal(nest,.16*w),-.48*w,.48*w)
        spread=.44+.42*math.exp(-((x-nest)/.44)**2)
        _rosette(green,g,np.array((x,g.uniform(-.4,.17),high+.034)),g.uniform(.18,.62+seed*.32)*spread)
    return m


def bank_stones(seed=0):
    """Flooded fall from a freestanding screen. Retain the collision of the dry spill."""
    import works_ay
    m=works_ay.rubble(seed=seed,mat=FLOOD)
    for p,_,c,_ in m.parts[FLOOD]:
        x,y,z=p.transpose(2,0,1)
        soaked=np.clip(.93-.99*z+.12*np.sin(11*x+2*y)+.19*np.cos(y*7),0,1)
        c*=1.-soaked[...,None]*[.89,.78,.93]
    return m


def song_door(w=1.59,h=2.93):
    """The shut bronze door at the end of the singers' corridor."""
    import works_ay
    m=Mesh()
    # Web of verdigris behind two scales of bronze. The rim is rolled
    # around the web on both sides where it seats in the reveal.
    g=bays.rng('harp')
    profile=bays.bone(w,h,18)
    for side in (1,-1):
        y=.044*side
        p=[(x,y,z) for x,z in profile]
        works_ay.toward_poly(m,DARK,p,side,[(x/3,z/3) for x,y,z in p],.64)
        bead(m,p[1:]+[p[0]],.039,BRONZE.mat,n=5,tone=1.29)
    for a,b in zip(profile,np.roll(profile,-1,axis=0)):
        x,z=a
        X,Z=b
        m.quad(DARK,(x,-.044,z),(x,.044,z),(X,.044,Z),(X,-.044,Z),col=.52)
    for j,z in enumerate(np.linspace(.06,h*.78,8)):
        reach=np.interp(z+.49,profile[1:20,1],profile[1:20,0])
        for side in (-1,1):
            t=np.linspace(0,1,8)
            path=np.stack([side*reach*np.sin(t*pi/2),.067+.078*np.sin(t*pi),
                           z+.49*(1.-np.cos(t*pi/2))],1)
            age=.92+.71*t+g.uniform(.06,.43)
            bead(m,path,.027,BRONZE.mat,n=5,tone=age,taper=1.26-.65*t)
            folio(m,path[2],path[5]+[-.095*side,.028,.11],(0,1,0),.062,.041,.023,
                  BRONZE.mat,1.57,n=4)
    p=np.array([[0.,.084,z] for z in (0.,.34,.7,1.1,1.7,2.41,h-.08)])
    bead(m,p,.051,BRONZE.mat,taper=[1.47,.93,.83,1.2,.9,.67,.14],tone=1.85)
    hub=np.array([0.,.142,h*.437])
    for a in np.arange(8)*pi/4:
        d=np.array([math.cos(a),0.,math.sin(a)])
        folio(m,hub,hub+d*.244,(0,1,0),.054,.035,.011,BRONZE.mat,2.,n=4)
    t=np.linspace(0,2*pi,19)
    bead(m,hub+np.stack([.129*np.cos(t),.09-.028*np.sin(t),.132*np.sin(t)-.123],1),
         .018,BRONZE.mat,n=6,tone=1.87)
    bead(m,[hub-(0,.089,0),hub+(0,.118,0)],.039,BRONZE.mat,n=8)
    m.solid((0,0,h/2),(w*.9,.12,h))
    return m


def jamb_growth(w=1.62,seed=33):
    """Climbing strands on the door surround. Ground ferns are plant rows."""
    from roots_ay import _ivy
    m=Mesh()
    g=bays.rng(f"jamb-growth-{seed}")
    for q in (-1.,1.):
        for j in range(12):
            x=q*(w*.5+g.uniform(.08,.56))
            z=g.uniform(.32,1.58)+.27*math.sin(x*17)
            _ivy(m,g,np.array([x,.091,z]),unit(np.array([q*.49,1.,0.])),g.uniform(.16,.36),z*.94)
    return m


def throat(w=2.58,h=4.24,seed=7):
    """The ribs turn down behind the proscenium and step into the passage."""
    m=Mesh()
    slab(m,WHITE,-1.48,-.41,1.48,0,h-.03,h+1.32,.04,.66,under=True)
    # A solid web fills the haunches between the crown and the wall.
    inner=outline(.32*(h-.23),w/2,.68*(h-.23))
    for a,b in zip(inner,inner[1:]):
        bays.toward(m,WHITE,[a,b,(b[0],0,h),(a[0],0,h)],(0,1,h),.66)
        bays.toward(m,TRIM,[a,b,b-(0,.41,0),a-(0,.41,0)],(0,0,1.4),.71)
    for q in (-1,1):
        x0,x1=sorted((q*w/2,q*1.51))
        slab(m,WHITE,x0,-.42,x1,.038,0,h,.019,.73)
    lancet(m,w,h-.23,.057,r=.085)
    for side in (-1,1):
        for i in range(3):
            x=side*(w/2-.048*i)
            z=np.array([0.,.08,.22,.345,.48,.72,1.14,2.93,3.66])
            rib=np.stack([np.interp(z,[0.,2.93,3.66],[x,x,side*.92]),
                          np.interp(z,[0.,2.93,3.66],[0.,.052,0.]),z],1)
            tide=np.clip(.98*np.exp(-z/.58)+.22*np.sin(i*3+9*z+side),0.,1.)
            bead(m,rib,.061,FLOOD,tone=.83-tide[:,None]*[.78,.63,.81],
                 taper=[1.66,1.64,1.46,1.24,1.33,1.,1.,1.,.67])
            folio(m,(x,.053,2.62),(side*(1.05-.1*i),.05,3.81),(0,1,0),
                  .102,.053,.09,WHITE)
        for i in range(3):
            x=side*(.165+i*.23)
            folio(m,(x,.04,h-.04),(side*(.41+i*.41),.067,h+.56),(0,1,0),.156,.089,.044)
    from roots_ay import _wash, _ivy
    from processional_ay import _chips
    cover=bays.m_cover(m)
    g=bays.rng(f'threshold{seed}')
    for q in (-1,1):
        toward=np.array([float(q),0.,0.])
        for j in range(4):
            x=q*(w*.5-g.uniform(.013,.124))
            z=g.uniform(.49,1.67)
            _ivy(m,g,np.array([x,.098,z]),-toward,g.uniform(.14,.27),z*.89)
        for i in range(4):
            y=g.uniform(-.45,.56)
            _wash(cover,g,np.array([q*1.19,y,-.019]),np.array([0.,1.,0.]),
                  toward,g.uniform(.24,.83),g.uniform(.16,.42))
            if i%2:
                _ivy(m,g,np.array([q*1.24,.078+i*.025,.24]),-toward,.26,.26)
            for j in range(5):
                r=g.uniform(.022,.108)*(.62 if j else 1.)
                _chips(m,g,(q*g.uniform(.85,1.23),y+g.uniform(-.24,.24),-.02),
                       (r,r*.61,r*.72),n=5)
    from stock import LOCKS, SHED, WASH
    from lite import cover as growth
    from sheets import stains, strewn
    for q in (-1,1):
        for _ in range(7):
            root=np.array([q*g.uniform(1.14,1.22),.081,g.uniform(.6,2.48)])
            _ivy(m,g,root,np.array([-float(q),0.,0.]),g.uniform(.17,.35),g.uniform(.38,.98))
        y=g.uniform(-.2,.27)
        growth.moss(m,[(q*1.16,.095,.24+g.uniform(0,.67)) for _ in range(7)],
                    LOCKS,seed+q,long=(.17,.38),wide=(.09,.23))
        strewn.lay(m,SHED,[(q*g.uniform(.94,1.23),y+g.uniform(-.42,.51),-.02)
                            for _ in range(8)],size=.56,z=.005,seed=seed+q)
        for k in range(10):
            u,v,U,V=stains.cells()[g.choice(['moss','moss-2','dry'])]
            x=q*g.uniform(.75,1.06)
            y=g.uniform(-.68,.74)
            r=g.uniform(.074,.29)
            z=-.016+.0006*k
            m.quad(WASH,(x-r,y-r,z),(x+r,y-r,z),(x+r,y+r,z),(x-r,y+r,z),
                   [(u,v),(U,v),(U,V),(u,V)],.81)
    return m

def passage_wall(door=False):
    """Damp accumulates below the lettering and around the load-door jambs."""
    m=bays.wall("door") if door else bays.wall("plain",1)
    for mat in (WHITE,TRIM):
        for p,_,c,_ in m.parts[mat]:
            # Set the lining proud of the adjoining stage backing at x=±1.5.
            if not door:
                p[...,1]+=.006
            x,y,z=p.transpose(2,0,1)
            damp=np.clip(.16+.82*np.exp(-z/.64)+.47*np.exp(-abs(z-3.62)/.48)
                         +.24*np.sin(x*18+z*.69)+.17*np.cos(33*x-z),0,1)
            c*=1.-damp[...,None]*[.89,.67,.82]
    return m
