"""Carved limestone for public halls. Metres, front +Y. Arches spring from the same
line as the flutes. Leave the volume behind a screen free for a passage or recess."""
import math
import numpy as np

import bays
from stock import BRONZE, WHITE, TRIM, WELK, SILT, DARK, LEAF, FOLIAGE, leaf, sweep, slab, unit
from lite import cliff, climber
from lite.mesh import Mesh

pi = math.pi


def bead(m,path,r=.04,mat=WHITE,normal=(0,1,0),tone=1.,taper=None,n=6,depth=1.):
    a = np.arange(n)*2*pi/n
    section = r*np.column_stack((np.cos(a),np.sin(a)*depth))
    sweep(m,mat,path,section,up=normal,scale=taper,col=tone,smooth=True,
          row=BRONZE.v("worn",[.03,.97]) if mat==BRONZE.mat else None)


def folio(m,base,tip,out,wide,proud,hook=0.,mat=WHITE,tone=1.,n=7):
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
        m.grid(mat,P,uv,np.broadcast_to(np.array([.68,.8,1.,.86,.69])*tone,(n,5)),True,back=normal@f*s<0)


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
    m.grid(stone,P,uv,tone,True)
    for i in range(count):
        a=2*pi*i/count
        f=np.array([math.cos(a),math.sin(a),0.])
        for start,end,foot,reach,width,hook in [(.70,.97,.80,1.3,.54,.74),(.78,.90,.89,1.12,.42,.48)]:
            folio(m,f*foot*radius+(0,0,h*start),f*radius*reach+(0,0,h*end),
                  f,radius*width,radius*.21,hook*radius,stone,n=6)
            f=np.roll(f[:2],1)*[-math.sin(pi/count),math.sin(pi/count)]+f[:2]*math.cos(pi/count)
            f=np.r_[f,0.]
        if i%2==0:
            folio(m,f*1.55*radius+(0,0,.02),f*.83*radius+(0,0,h*.26),
                  f,.57*radius,.08,.06,stone,n=6)
    for at,k in [(.05,1.49),(.10,1.18),(.76,.95),(.78,.97)]:
        m.lathe(TRIM,(0,0,0),[(radius*(k+j),h*at+dz) for j,dz in [(-.12,-.055),(.08,0.),(-.12,.055)]],24,.92)
    m.solid((0,0,h/2),(radius*1.79,radius*1.79,h))
    return m


def outline(rise,radius,spring,y=0.,n=10):
    """Cusp with a vertical tangent at springing and a pointed apex."""
    a=np.linspace(0,pi/2,n)
    half=np.stack([radius*(np.cos(a)**1.16),0*a+y,spring+rise*np.sin(a)],1)
    return np.vstack((half,half[-2::-1]*(-1,1,1)))


def lancet(m,w,h,y,at=0.,r=.095,mat=WHITE):
    for d,k,col in [(0.,.55,.72),(.86,1.,1.),(2.0,.43,.94)]:
        path=outline(h*.32+d*r,w*.5+d*r,h*.68+at,y+.55*r*k)
        p=np.vstack(([path[0,0],path[0,1],at],path,[-path[0,0],path[0,1],at]))
        bead(m,p,r*k,mat,tone=col,n=7)


def screen(w=3.,high=6.35,door=False,stone=WHITE):
    """Ribbed niche or open threshold. Sill is flush in the open variation."""
    m=Mesh()
    r=w*.362
    h=high*.775
    a=outline(.32*h,r,.68*h)
    border=np.vstack(([r,0,0],a,[-r,0,0]))
    for i,(p,q) in enumerate(zip(border,border[1:])):
        edge=[p,q,q-(0,.54,0),p-(0,.54,0)]
        bays.toward(m,stone,edge,(0,0,1.4),.72)
        sign=1 if i<len(a)/2 else -1
        x=w/2*sign
        for d in (0.,-.54):
            P,Q=p+(0,d,0),q+(0,d,0)
            bays.toward(m,stone,[P,Q,(x,d,Q[2]),(x,d,P[2])],(0,1 if d==0 else -2,1.),.97)
    slab(m,stone,-w/2,-.54,w/2,0,h,high,.015)
    slab(m,TRIM,-w/2,-.66,w/2,.22,high-.16,high+.08,.06,row=bays.band('mould'))
    lancet(m,2*r,h,0)
    for j in range(3):
        level=h+.084+j*.332
        for i in range(j+1):
            x=(i-j*.5)*.88
            arch=outline(.441,.44,level,.081,n=7)
            for offset in [0.,.112]:
                bead(m,arch+(x,0,offset),.055,stone)
            folio(m,(x,.08,level),(x,.08,level+.404),(0,1,0),.153,.071,.023,stone,n=5)
    if door:
        slab(m,TRIM,-r,-.62,r,.12,-.15,.002,.018,row=bays.band("wells"))
        m.solid((0,-.25,-.08),(2*r,.74,.16))
        for side in [-1,1]:
            m.solid((side*(w/2+r)/2,-.27,h/2),(w/2-r,.54,h))
        m.solid((0,-.27,(high+h*.7)/2),(w,.54,high-h*.7))
    else:
        slab(m,DARK,-w/2,-.69,w/2,-.53,0,h,.01,.46)
        m.solid((0,-.28,high/2),(w,.6,high))
        slab(m,TRIM,-w/2,-.59,w/2,.19,0,.25,.03,row=bays.band("script"))
    return m


def tree(w=3.,high=6.35,metal=BRONZE.mat):
    """Cupped bronze leaflets on a double stem, tapering to the intrados."""
    m=Mesh()
    r,h=w*.362,high*.775
    a=outline(h*.32,r,h*.68)
    for side in (-1,1):
        bead(m,[(side*.044,-.08,.19),(side*.025,-.08,h)],.033,metal,tone=2.1)
        for j,z in enumerate(np.linspace(.25,h*.78,10)):
            dz=min(h-.14-z,.92)
            x=np.interp(z+dz,a[:10,2],a[:10,0])*side
            t=np.linspace(0,1,9)
            line=np.stack((x*(1-np.cos(t*pi/2)),.035*np.sin(t*pi)-.086,z+dz*np.sin(t*pi*.5)),1)
            bead(m,line,.036,metal,tone=2.1,taper=1.-.46*t)
            for k in (4,6):
                base=line[k]
                tip=base+(side*.17,.026,.235)
                folio(m,base,tip,(0,1,0),.039,.031,.014,metal,2.1,5)
    return m


def feather(height=3.72,width=.49,seed=4):
    """Split quill, twisting in opposite directions about a flared socket."""
    m=Mesh()
    g=bays.rng(f"seams{seed}")
    def point(t,u,q,front):
        x=width*(.92*t**3-.38*np.sin(pi*t))
        w=width*(.018+.83*(1-t)**.57*(.74+.72*np.sin(pi*t))+.29*np.exp(-16*t))
        gap=width*.113*np.sin(pi*t**1.25)**.71
        y=front*w*(.035+.32*(1-u)) + q*.21*(t-.3)*np.sin(pi*t)+q*w*u*.47*(.64-t)
        return np.array([x+q*(gap+u*w),y,t*height])
    U=[0.,.16,.61,1.]
    h=np.linspace(0,1,23)
    for q in (-1,1):
        for sign in (-1,1):
            P=np.array([[point(t,u,q,sign) for u in U] for t in h])
            tint=np.interp(h,[0,.13,.29,1],[.32,.61,.93,1.])[:,None]*[.81,1.,.94,.75]
            m.grid(WHITE,P,P[...,[0,2]]/4,tint,True,back=q*sign>0)
            for t in np.linspace(.062,.948,19):
                slope=g.uniform(.091,.181)
                path=[point(t+min(slope,.91*(1-t))*u**.78,u,q,sign) for u in (.04,.34,.68,.99)]
                bead(m,path,g.uniform(.012,.023),TRIM,taper=[.52,1.,.8,.05],n=4)
            bead(m,P[:,0],.027,BRONZE.mat,tone=1.55,taper=1.-h*.86,n=5)
        for u in [0.,1.]:
            for a,b in zip(h,h[1:]):
                bays.toward(m,WHITE,[point(a,u,q,1),point(b,u,q,1),point(b,u,q,-1),point(a,u,q,-1)],
                            (q*(u-.5)*4,0,a*height),.86)
        for j in range(4):
            a=(j+.5)*pi/4
            out=np.array([q*math.sin(a),math.cos(a),0.])
            folio(m,out*.38,out*.23+(0,0,g.uniform(.34,.92)),out,.134,.079,.041,WHITE,.65,n=5)
    m.lathe(TRIM,(0,0,0),[(.54,0),(.49,.074),(.45,.11),(.405,.112)],24,.63)
    m.solid((-.08,0,height*.43),(.55,.43,height*.86))
    m.solid((0,0,.08),(.93,.72,.16))
    return m


def hanging(seed=0,w=3.,drop=2.4):
    m=Mesh()
    g=bays.rng('curtain'+str(seed))
    front=bays.face(w=w,z0=-drop-.45,z1=0.)
    green=climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF,stem=TRIM,full=1.25,flower=.085,size=1.15)
    climber.spill(m,front,.02,w-.03,green,drop=drop,over=.31,seed=seed+55)
    for i in range(8):
        x=g.uniform(-w/2,w/2)
        t=np.linspace(0,1,10)
        long=drop*g.uniform(.35,1.47)
        p=np.stack([x+.07*np.sin(t*8+i),.09+.15*(1-t)**5,-long*t+.03],1)
        p[0,1]=-.16
        bays.root(m,p,g.uniform(.018,.065),.7,5)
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
    m=Mesh()
    g=bays.rng(f"pier-root-{seed}")
    for i in range(7):
        a=g.uniform(.18,pi-.18)
        z=np.linspace(h,0,26)
        r=.33+.28*(z/h)**8+.25*(1-z/h)**8
        q=a+.24*np.sin(z*1.6+i)+z*.11
        xy=np.stack([np.cos(q),np.sin(q)],1)*r[:,None]
        p=np.column_stack((xy,z))
        v=np.array([math.cos(a),math.sin(a),0])
        foot=p[-1]
        bays.root(m,np.vstack((p,foot+v*.28,foot+v*g.uniform(.6,1.3)-(0,0,.03))),g.uniform(.026,.109),.64,6)
    return m


def witness(height=4.38,stone=WHITE,hand=1):
    """Twin keepers, each looking down at a shard cradled between her hands.
    Mirrored pleats gather under the leading arm and trail off at the hem."""
    import works_ay as W
    m=Mesh()
    slab(m,stone,-.54,-.43,.54,.43,0,.23,.047,.83)
    m.lathe(stone,(0,0,.2),[(.514,0),(.501,.055),(.449,.12),(.002,.12)],20,.96,.82)

    # The inner robe is cut on the bias under a high folded girdle.
    t=np.array([0,.02,.06,.13,.23,.35,.43,.52,.58,.64,.67,.69,.70,.715,.73,.75,
                .78,.80,.84,.87,.90,.93,.97,1.])[:,None]
    a=np.linspace(0,2*pi,29)[None,:]
    r=np.interp(t,[0,.16,.45,.60,.67,.74,.80,.879,.94,1],
                [.448,.375,.324,.314,.268,.307,.39,.363,.161,.135])
    phase=a*8+hand*(.91*np.sin(t*8)+1.2*t)
    w=r+.056*np.cos(phase)*np.interp(t,[0,.68,.94],[1.,.61,.12])
    x=w*np.cos(a)+.041*hand*np.sin(2*pi*t)
    y=w*np.sin(a)*.83+.031*np.cos(t*pi)+.049*np.exp(-((t-.8)/.055)**2)
    z=.298+t*3.34-.16*np.sin(a)**2*np.exp(-((t-.72)/.21)**2)
    uv=np.stack(np.broadcast_arrays(a/(2*pi),z/4),2)
    m.grid(stone,np.stack([x,y,z],2),uv,.827+.164*np.cos(phase),True)

    # Carve the brow, eye sockets, bridge and lips in the face surface.
    z,r,centre,nose,shade=np.array([
        (3.485,.034,.143,0,.56),(3.52,.083,.137,0,.87),(3.58,.123,.115,.014,.94),
        (3.602,.13,.11,.005,.61),(3.618,.134,.11,.016,.9),(3.65,.144,.105,.008,.81),
        (3.667,.148,.105,.067,.7),(3.69,.155,.101,.064,.99),(3.74,.166,.098,.038,.88),
        (3.79,.16,.091,.024,.64),(3.834,.176,.094,.008,.96),(3.944,.18,.086,0,.84),
        (4.044,.142,.08,0,.65),(4.11,.017,.071,0,.49)]).T[:,:,None]
    a=np.array([-pi,-2.1,-1.5,-1.07,-.77,-.48,-.26,-.12,0,.12,.26,.48,.77,1.07,1.5,2.1,pi])[None]
    x=-r*np.sin(a)
    y=centre+r*np.cos(a)+nose*np.exp(-(a/.19)**2)
    face=np.stack((x,y,np.broadcast_to(z,x.shape)),2)
    m.grid(stone,face,np.stack(np.broadcast_arrays(.5+a/7,z/4),2),
           shade*(.82+.18*np.cos(a)),True)

    for q in (-1,1):
        bead(m,[(q*.025,.255,3.772),(q*.063,.243,3.756),(q*.103,.216,3.757),
                (q*.139,.168,3.779)],.014,stone,taper=[.4,1.,.84,.24],n=5)
        # A closed mantle reaches from the crown to the shoulders.
        line=np.array([[0.,.321,4.32],[q*.17,.336,4.206],[q*.253,.332,4.046],
                [q*.264,.322,3.82],[q*.248,.305,3.63],[q*.291,.276,3.43],
                [q*.411,.217,3.21],[q*.476,.161,2.97]])
        bead(m,line,.051,stone,taper=[.84,.94,1.,1.,1.,1.,1.12,.64],n=7,depth=1.26)
        bead(m,line+(-q*.036,.024,-.023),.017,BRONZE.mat,n=5)
        a=np.linspace(0,pi*.68,11)[None,:]
        f=np.linspace(0,1,len(line))[:,None]
        x=line[:,0:1]*(np.cos(a)+.61*np.sin(a))+.014*q*np.sin(a*13+2*f)*np.minimum(1.,f*5)
        y=line[:,1:2]-.603*np.sin(a*.75)
        z=line[:,2:]-.126*np.sin(a*.75)*(1.-f)
        m.grid(stone,np.stack((x,y,z),2),np.stack(np.broadcast_arrays(a/5,f/2),2),
               .78+.115*np.sin(a*13+2*f),True,back=q<0)
        # Nested pectoral folds continue down beneath the crystal.
        for i in range(3):
            path=[(q*(.214+.058*i),.105,3.45-.06*i),(q*(.163+.059*i),.215,3.28-.06*i),
                  (q*(.12+.063*i),.291,3.14-.06*i),(q*(.057+.051*i),.321,3.02-.07*i),
                  (-q*.043,.275,2.749-.06*i)]
            bead(m,path,.041,stone,taper=[.42,.76,1.,1.,.42],n=5)

        # The ridged outer sleeve turns inwards as it reaches the hem.
        rows=np.array([[.396,.14,.294,.15,3.345],[.523,.255,.29,.244,3.065],
                       [.584,.304,.24,.377,2.816],[.591,.269,.215,.416,2.718],
                       [.574,.254,.249,.404,2.547],[.542,.222,.316,.35,2.286],
                       [.516,.216,.353,.246,1.967],[.439,.181,.159,.354,1.589],
                       [.343,.24,.044,.369,1.215],[.240,.302,-.03,.387,.951],
                       [.248,.272,.026,.391,.673],[.402,.163,.157,.411,.312]])
        xo,yo,xi,yi,z=rows.T[:,:,None]
        t=np.linspace(0,1,15)[None,:]
        phase=6*pi*t+.7*np.sin(4*z)
        d=.024*np.cos(phase)+.067*np.sin(pi*t)
        x=q*(xo+(xi-xo)*t+.45*d)
        y=yo+(yi-yo)*t+d
        z=z-.111*np.sin(pi*t)*np.exp(-((z-2.64)/.38)**2)
        m.grid(stone,np.stack((x,y,z),2),np.stack(np.broadcast_arrays(t*.16,z/4),2),
               .806+.174*np.cos(phase),True,back=q>0)
        # Roll the mantle edge behind the elbow and down the flank.
        u=np.linspace(0,pi/2,8)[None,:]
        flank=np.stack((x[:,0:1]*np.cos(u),y[:,0:1]-.46*np.sin(u),
                        np.broadcast_to(z[:,0:1],(len(z),8))),2)
        m.grid(stone,flank,np.stack(np.broadcast_arrays(u/4,z[:,0:1]/4),2),.78,True,back=q<0)
        for j in [0,-1]:
            bead(m,np.stack((x[:,j],y[:,j],z[:,j]),1),.029,stone,n=5)

        arm=[[q*.336,.024,3.151],[q*.398,.124,2.976],[q*.453,.213,2.673],
             [q*.361,.386,2.668],[q*.221,.474,2.752],[q*.138,.519,2.786],
             [q*.061,.517,2.811]]
        bead(m,arm,.119,stone,(0,1,.4),.96,[1.,1.13,1.19,.98,.56,.54,.36],9)
        # Four bent fingers cup the base. The thumb rests against the facet.
        for i in range(4):
            u=.618-.037*i
            bead(m,[(q*.145,u-.025,2.781),(q*.084,u,2.805),(q*.034,u+.011,2.835),
                    (q*(.016+.01*i),u,2.872)],.021,stone,taper=[1.,.92,.85,.51],n=5)
        bead(m,[(q*.191,.464,2.765),(q*.146,.443,2.816),(q*.099,.452,2.87),
                (q*.069,.481,2.902)],.033,stone,taper=[.92,1.,.76,.53],n=6)
    W.crystal(m,(0,.526,2.835),.313,.079,seed=9)
    m.solid((0,0,.13),(1.08,.86,.26))
    m.solid((0,0,2.14),(.78,.62,4.28))
    return Mesh().add(m,scale=(.79,.84,height/4.38))


def vault(width=5.10,run=3.,rise=1.97,stone=WHITE):
    """One panel of the nave. Diagonal branches meet the ridge at mid-bay."""
    m=Mesh()
    for q in (-1,1):
        t=np.linspace(0,pi/2,16)[:,None]
        x=q*width*.5*np.cos(t)
        z=rise*(.81*np.sin(t)+.19*(1-np.cos(t)))
        y=np.linspace(-run/2,run/2,13)[None,:]
        P=np.stack(np.broadcast_arrays(x,y,z-.16*np.cos(y*pi/run)**2*np.sin(t)),2)
        m.grid(stone,P,np.stack(np.broadcast_arrays(t/2,y/4),2),.84,True,back=q==1)
        for edge in (-1,1):
            for j in range(5 if width>2 else 4):
                u=np.linspace(0,pi/2,14 if width>2 else 10)
                k=(j/(4 if width>2 else 3))**1.42
                v=edge*run*.5*(1.-k*np.sin(u))
                path=np.stack([q*width*.5*np.cos(u),v,
                    rise*(.81*np.sin(u)+.19*(1-np.cos(u)))-.16*np.cos(v*pi/run)**2*np.sin(u)-.04],1)
                bead(m,path,.078 if j==0 else .044,stone,normal=(0,1,0),n=6,taper=1.32-.45*np.sin(u))
                if j==0:
                    bead(m,path-(0,0,.114),.037,TRIM,n=5)
    return m


def canopy(width=1.53,h=5.16,stone=WHITE):
    """Cut a deep apse behind the keeper. The reveals roll into the crown."""
    m=Mesh()
    r=width*.5
    slab(m,stone,-r,-.34,r,-.243,0,h+.29,.028,.63)
    # Stepped intrados with a dark joint between the two lobes.
    base=outline(h*.291,r-.178,h*.68,n=18)
    base=np.vstack(([base[0,0],0.,0.],base,[-base[0,0],0.,0.]))
    for d,y,tone in [(-.015,.052,.96),(.016,.026,.81),(.079,.009,.89),(.142,-.014,1.)]:
        edge=base.copy()
        edge[:,0]*=1.+d/(r-.178)
        edge[:,1]+=y
        edge[:,2]+=d*np.maximum(edge[:,2]-h*.68,0)/(h*.291)
        bead(m,edge,.018 if d<.05 else .044,stone,tone=tone,n=6)
    arc=base[:,None,:]
    off=np.array([-.023,-.042,-.054,-.068,-.061,.028,.042,.081,.121,.186])[None,:]
    y=np.array([-.255,-.184,-.089,.019,.054,.047,-.007,.039,.016,-.071])[None,:]
    x=arc[...,0]*(1+off/(r-.178))
    z=arc[...,2]+off*np.maximum(arc[...,2]-h*.68,0)/(h*.291)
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


def press(w=1.16,deep=.82,high=1.68):
    """Pin vise on a stone bed. Four splayed braces carry the screw's load."""
    from lite import craft
    from stock import W as oak
    m=Mesh()
    for q in (-1,1):
        x=q*(w/2-.094)
        craft.member(m,(x,-deep/2,.073),(x,deep/2,.073),.206,.146,oak,"board1",arris=.011)
        craft.member(m,(x,0,.121),(x,0,high),.158,.214,oak,"board1",up=(0,1,0),arris=.013)
        for j in (-1,1):
            craft.member(m,(x,j*.081,.74),(x,j*(deep/2-.053),.123),.095,.135,oak,"board1",arris=.007)
        for z in (.605,high-.334):
            craft.member(m,(x,0,z),(x,0,z+.067),.178,.229,BRONZE,"strap",up=(0,1,0),arris=.006)
        craft.member(m,(x,0,high-.519),(x*.45,0,high-.191),.106,.132,oak,"board1",arris=.009)
        craft.pin(m,(x,-.141,high-.106),(x,.141,high-.106),.039,BRONZE,"bar",8)
        for j in (-1,1):
            craft.pin(m,(x-.056,j*.278,.211),(x+.056,j*.278,.211),.021,BRONZE,"bar",7)
        # Split end grain on the crossbar.
        bead(m,[(q*w*.548,-.136,high-.183),(q*w*.458,-.136,high-.145),
                (q*w*.417,-.136,high-.149),(q*w*.321,-.136,high-.122)],
             .006,DARK,taper=[2.,1.14,.76,.21],n=4)
    craft.member(m,(-w*.55,0,high-.111),(w*.55,0,high-.111),.269,.212,oak,"board1",arris=.016)
    for k,z in enumerate((.008,.175,.341)):
        r=.426-.018*k
        m.lathe(WHITE,(0,0,z),[(r-.036,0),(r,.023),(r,.145),(r-.025,.168),(.001,.168)],28,[.53,.7,.78,.87,.69],.86)
        for i in range(6):
            a=np.arange(5)*(.033*math.sin(i+k))+i*1.047+.29*k
            a[2]-=.049*math.cos(i*4.+k)
            bead(m,np.stack((r*np.cos(a),r*.86*np.sin(a),np.linspace(.02,.154,5)+z),1),
                 .007,DARK,(0,0,1),n=4)
    m.lathe(WHITE,(0,0,.508),[(.21,0),(.223,.027),(.212,.219),(.169,.238),(.001,.238)],18,.92)
    bead(m,[(0,0,.74),(0,0,high+.23)],.078,BRONZE.mat,n=16)
    a=np.linspace(0,pi*28,257)
    bead(m,np.stack((.083*np.cos(a),.083*np.sin(a),.749+(high-.918)*a/a[-1]),1),
         .015,BRONZE.mat,(0,0,1.),tone=1.61,n=4)
    craft.member(m,(-.39,-.10,high+.153),(.39,.10,high+.153),.049,.063,oak,"board1",arris=.01)
    m.solid((0,0,.38),(w,deep,.76))
    m.solid((0,0,high*.5+.35),(w,.35,high-.59))
    return m


def apron(w=3.,d=1.53,h=.55,seed=0):
    """A skirt of overlapping scales. Open ends return under the moulding."""
    m=Mesh()
    slab(m,WHITE,-w/2,-.25,w/2,d,-.072,h-.099,.021,.79)
    slab(m,TRIM,-w/2,-.25,w/2,d+.057,h-.124,h,.019,row=bays.band('mould'))
    for j in range(3):
        for i in range(3):
            r=w/6-j*.063
            path=outline(.375-j*.057,r,.008,d+.007,n=7)
            bead(m,path+((i-1)*w/3,0,0),.028,WHITE)
    g=bays.rng(f'apron{seed}')
    cover=bays.m_cover(m)
    # A dark tide line on the stone. Joint stains run down from the coping.
    x=np.linspace(-w/2,w/2,64)
    z=np.array([0.,.036,.104,.22,.31,.41,.445])[:,None]
    X,Z=np.broadcast_arrays(x,z)
    damp=.48+.23*np.sin(4*x+seed)+.154*np.sin(17*x)+.18*g.uniform(-1,1,len(x))
    wet=np.clip((.26+np.exp(-Z*11)+.43*(Z/.45)**3)*damp+.14*g.random(X.shape),0,1)
    m.grid(WHITE,np.stack([X,0*Z+d+.002,Z],2),np.stack([X,Z],2)/4,
           .76-wet[...,None]*[.68,.575,.72],back=True)
    for i in range(6):
        a=g.uniform(-w/2+.16,w/2-.16)
        size=g.uniform(.14,.51)
        for j in range(11):
            x=a+g.uniform(-.143,.143)
            q=g.uniform(.014,.066)
            length=size*g.uniform(.34,1.)
            cliff.card(cover,(x-q,d+.066,h-.01),(x+q,d+.066,h-.01),
                       (g.uniform(-.04,.04),.006,-length),'end' if j%3 else 'weed',
                       N=(0,1,0),bow=.011,col=g.uniform(.62,1.18))
    m.solid((0,(d-.22)/2,h/2-.047),(w,d+.29,h+.094))
    return m


def choir_lines(run=3.,w=1.43):
    """Slender stems spring in pairs from a shared central root."""
    m=Mesh()
    for q in (-1,1):
        t=np.linspace(0,1,20)
        y=t*run-run/2
        x=q*(.025+w*.415*t**2)
        bead(m,np.stack((x,y,t*0+.002),1),.008,BRONZE.mat,(0,0,1),tone=1.54,n=5)
        for j in [3,8,12]:
            u=np.linspace(0,1,11)
            X=x[j]+q*(.34*u+.18*u**2)
            Y=y[j]+(run/2-y[j])*(.92*u-.38*u**2)
            bead(m,np.stack((X,Y,u*0+.002),1),.008,BRONZE.mat,(0,0,1),tone=1.48,n=5,
                 taper=1.-.75*u)
            folio(m,(X[-3],Y[-3],.001),(X[-1]+q*.097,Y[-1],.001),(0,0,1),
                  .017,.001,.001,BRONZE.mat,n=4)
        bead(m,[(q*(w+.049),-run/2,.001),(q*(w+.049),run/2,.001)],.009,BRONZE.mat,(0,0,1))
    return m


def fork(high=6.35,span=3.,stone=WHITE):
    """Flared buttress. The bronze mitre receives the blue glass like a setting."""
    m=Mesh()
    for q in (-1,1):
        for j in range(4):
            t=np.linspace(0,1,17)
            x=q*(.09+.048*j+(.24+.18*j)*(1-np.cos(pi*t/2)))
            y=.297+.11*np.sin(pi*t)-.242*t**4-.18*(1-t)**4
            z=high*(1-(.54-.06*j)*(1-t))
            bead(m,np.stack((x,y,z),1),.066,stone,n=7,taper=.82+.48*t)
        for a,b,k in [(.43,.61,.112),(.80,.995,.168)]:
            lean=.224 if a>.7 else .025
            path=[(0,.335,a*high),(q*k,.343,high*(a+.054)),(q*k*.41,.395,high*(b-.043)),(0,.515,b*high)]
            bead(m,np.array(path)+(0,lean,0),.032,BRONZE.mat,n=6,tone=1.44)
            if q>0:
                folio(m,(0,.367+lean,a*high),(0,.527+lean,b*high),(0,1,0),k*.86,.035,.011,WELK,.48)
            bead(m,np.array(path)+(0,lean+.051,0),.012,TRIM,n=5)
            for j in range(4):
                t=np.linspace(0.,1.,7)
                p=np.stack([q*k*(.24+.77*np.sin(pi*t)),lean+.4+.089*t,
                    high*a+.143+j*.102+.211*t],1)
                bead(m,p,.014,BRONZE.mat,n=5,tone=1.65)
            folio(m,(0,.341,a*high),(q*.214,.375,(a+.11)*high),(0,1,0),.054,.047,.03,BRONZE.mat,1.36)
    return m


def palm(width=5.1,drop=1.54,stone=WHITE):
    """A pendant fan between consecutive nave bays, folded to both faces."""
    m=Mesh()
    for side in [-1,1]:
        for j in range(-6,7):
            a=j*pi/15
            t=drop*(1.-.26*abs(a))
            x=width*.26*math.sin(a)
            folio(m,(.035*x,side*.026,-drop),(x,side*.012,-drop+t*math.cos(a)**.41),
                  (0,side,0),.145,.094,.018,stone,n=8)
        u=np.linspace(-1,1,35)
        path=np.stack((u*width*.5,0*u+side*.078,-.07-1.92*(1-np.sqrt(1-u**2))),1)
        bead(m,path,.103,stone)
        bead(m,path-(0,0,.128),.043,TRIM)
    m.lathe(TRIM,(0,0,0),[(.014,-drop-.17),(.124,-drop+.014),(.085,-drop+.18)],12,.84)
    return m


def relief(span=1.0,stone=WHITE):
    """A shallow square ceiling coffer with a carved spray."""
    m=Mesh()
    d=span/2
    slab(m,stone,-d,-d,d,d,0,.22,.037,.71,under=True)
    for j,r in enumerate([d-.054,d-.105]):
        bead(m,[(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0),(-r,-r,0)],
             .049-j*.022,stone,(0,0,1),n=8)
    for j in range(-3,4):
        a=j*.402
        folio(m,(0,-d*.66,0),(d*.71*math.sin(a),d*(1.14*math.cos(a)-.48),-.017),
              (0,0,-1),d*.158,.053,.018,stone,n=6)
    return m


def fallen_gate(width=1.93,h=3.27,metal=BRONZE.mat):
    """The lower fork still holds. Broken spring tips writhe across the flags."""
    m=Mesh()
    for q in [-1,1]:
        r=width*.47
        bead(m,[(q*.027,0,0),(q*.031,0,h-.43),(q*.131,.094,h-.14)],.043,metal)
        bead(m,[(q*r,0,0),(q*r,0,h*.43),(q*(r+.124),.05,h*.55)],.051,metal)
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
                arch=outline(.43+.104*k,half+.082*k,level,.104+.021*k,8)
                arch[:,1]*=np.sin(np.linspace(0,pi,len(arch)))**.33
                bead(m,arch+(x,0,0),(.04,.078,.03)[k],stone,tone=(.67,.94,.83)[k])
            for d in (-1,0,1):
                folio(m,(x,.108,level+.035),(x+d*.192,.13,level+.48-abs(d)*.127),
                      (0,1,0),.078,.073,.039,stone,n=5)
        t=np.linspace(0,pi/2,22)
        path=np.stack((q*1.38*np.cos(t),.15-.16*(1-np.sin(t))**6,high-2.27+2.16*np.sin(t)),1)
        bead(m,path,.113,stone)
        bead(m,path+(0,.052,-.155),.056,TRIM)
    return m


def overgrowth(seed=0,w=3.,high=6.35):
    """Fern crowns lean out above the cap, ground ivy thrives behind the grille."""
    from roots_ay import _rosette
    m=Mesh()
    green=bays.m_cover(m)
    g=bays.rng(f"green{seed}")
    for j in range(26):
        x=g.uniform(-.96,.96)
        z=g.uniform(.25,4.44-.54*abs(x))
        _rosette(green,g,np.array((x,-.46,z)),g.uniform(.22,.61))
    for j in range(18+seed*3):
        x=g.uniform(-w/2,w/2)
        _rosette(green,g,np.array((x,g.uniform(-.4,.17),high+.034)),g.uniform(.24,.56+seed*.27))
    for j in range(11):
        x=g.choice([-1,1])*g.uniform(.78,1.39)
        _rosette(green,g,np.array((x,g.uniform(.07,.63),.544)),g.uniform(.11,.55))
    return m


def throat(w=2.58,h=4.24,seed=7):
    """The ribs turn down behind the proscenium and step into the passage."""
    m=Mesh()
    slab(m,WHITE,-1.48,-.41,1.48,0,h-.03,h+1.32,.04,.66,under=True)
    lancet(m,w,h-.23,.057,r=.085)
    for side in (-1,1):
        for i in range(3):
            x=side*(w/2-.048*i)
            bead(m,[(x,0.,0),(x,.052,2.93),(side*.92,0,3.66)],.061,TRIM,tone=.78)
            folio(m,(x,.053,2.62),(side*(1.05-.1*i),.05,3.81),(0,1,0),
                  .102,.053,.09,WHITE)
        for i in range(3):
            x=side*(.165+i*.23)
            folio(m,(x,.04,h-.04),(side*(.41+i*.41),.067,h+.56),(0,1,0),.156,.089,.044)
    return m
