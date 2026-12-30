"""The lapidary's porch. Widths in metres, fittings face +Y."""
import math
import numpy as np

import bays
import works_ay as W
from bloom_ay import bead, folio, outline
from stock import FLOOD, WHITE, TRIM, BRONZE, SILT, DARK, slab, jag
from lite import cliff
from lite.mesh import Mesh


def steps(run=3.,rise=1.5,width=3.,n=10,seed=8):
    """Staggered joints and spalls taken out of the nosings."""
    m=Mesh()
    g=bays.rng(f'nosing{seed}')
    d,h=run/n,rise/n
    for i in range(n):
        y,z=-run/2+i*d,i*h
        seams=[-width/2,*sorted(g.uniform(-width*.32,width*.32,2)),width/2]
        if seams[2]-seams[1]<.25:
            seams.pop(2)
        slab(m,WHITE,-width/2,y+.045,width/2,y+d,z-.02,z+h-.029,.006,.57)
        for x,u in zip(seams,seams[1:]):
            slab(m,WHITE,x+.001,y+.023,u-.001,y+d,z-.016,z+h,.012,.95)
            k=g.integers(18,27)
            a=np.linspace(x+.003,u-.003,k)[None]
            chip=g.uniform(.0,.009,k)*g.choice([.14,1.,1.4],k)
            chip=.58*chip+.21*np.roll(chip,-1)+.21*np.roll(chip,1)
            chip+=np.exp(-((a[0]-g.uniform(x,u))/.064)**2)*g.uniform(.011,.044)
            Y=np.array([.028,-.006,-.017,-.008,.038])[:,None]+chip
            Y+=.022*np.exp(-(a/.68)**2)
            Z=np.array([-.079,-.065,-.039,-.014,0])[:,None]-chip*1.16
            P=np.stack(np.broadcast_arrays(a,Y+y,Z+z+h),2)
            shade=.84+.06*np.sin(a*27+i)-.24*np.abs(a/1.56)**2
            tone=shade-chip[None]*8.+np.arange(5)[:,None]*.035
            # Unroll the rounded lip so its horizontal return has texture depth.
            v=np.cumsum(np.r_[0.,np.linalg.norm(np.diff(P[:,0,1:],axis=0),axis=1)])
            uv=np.stack(np.broadcast_arrays(a,v[:,None]),2)/4
            m.grid(WHITE,P,uv+g.random(2),tone.clip(.35,1.),True)
        m.solid((0,y+d/2,z+h-.245),(width,d,.49))
    return m


def _fault(m,ring,g,axis=2,sign=1,rough=.024):
    """Return the individual flutes onto a shattered lip, then broken grains
    on a common shear plane. The core uses local triangles across the cut."""
    from scipy.spatial import Delaunay
    u,v=(axis+1)%3,(axis+2)%3
    # A continuous, concave outer margin abuts a round inner patch.
    uv=ring[:,[u,v]]
    mid=uv[:-1].mean(axis=0)
    r=np.linalg.norm(uv-mid,axis=1)
    direction=(uv-mid)/r[:,None]
    core=.84*r.min()
    border=mid+direction*core
    design=np.column_stack([uv,np.ones(len(uv))])
    plane=np.linalg.lstsq(design,ring[:,axis],rcond=None)[0]

    # Two bedding steps and a recessed seam run across the whole cut. Keep
    # the terraces quiet so the silhouette, not individual triangles, reads.
    phase=g.uniform(0,math.tau)
    along=np.array([math.cos(phase),math.sin(phase)])
    def split(xy):
        p=np.empty((len(xy),3))
        p[:,[u,v]]=xy
        x=(xy-mid)@along/core
        y=(xy-mid)@(along[::-1]*[1,-1])/core
        cut=x+.167*np.abs(y+.23)+.042*np.sin(13*y)
        relief=(.84*np.tanh(22*(cut-.36))-.58*np.tanh(19*(cut+.57))
                -1.19*np.exp(-((y+.37*x+.09)/.083)**2)
                +.19*np.sin(12*x+3*y)+.21*np.cos(7*y-4*x))
        p[:,axis]=xy@plane[:2]+plane[2]+rough*(relief+g.uniform(-.14,.14,len(xy)))
        return p

    shoulder=split(uv*.62+border*.38)
    inner=split(border)
    inner[-1],shoulder[-1]=inner[0],shoulder[0]
    p=np.stack([ring,shoulder,inner])
    m.grid(WHITE,p,p[...,[u,v]]/4,g.uniform(.76,1.,p.shape[:2]),True,back=sign<0)
    pts=g.uniform(-1,1,(315 if axis==2 else 136,2))
    xy=np.concatenate((border[:-1],mid+core*pts[np.linalg.norm(pts,axis=1)<.932]))
    centre=split(xy)
    centre[:len(inner)-1]=inner[:-1]
    tri=centre[Delaunay(xy).simplices]
    if sign<0:
        tri=tri[:,::-1]
    relief=(tri[...,axis]-tri[...,[u,v]]@plane[:2]-plane[2])/rough
    tone=np.clip(.855+.14*relief,.39,1.)[...,None]*np.ones_like(tri)
    m.tris(WHITE,tri,tri[...,[u,v]]/4,tone)


def _chips(m,g,at,extent,tone=.85,n=7):
    """Fractured chips tilted into their bed, some with a surviving broad face."""
    from scipy.spatial import ConvexHull
    a,b,h=extent
    angle=g.uniform(0,math.tau)
    c,s=math.cos(angle),math.sin(angle)
    tilt=g.uniform(-.45,.45,2)
    # A lopsided crown on a wider buried root. Let the hull omit broken
    # corners, instead of continuing every vertex through parallel slices.
    pts=[]
    for i,(z,r,k) in enumerate([(-.26,.83,n-1),(.41,1.,n+1),(1.,g.uniform(.28,.86),n-2)]):
        t=(np.arange(k)+g.random()+g.uniform(-.28,.28,k))*math.tau/k
        d=r*g.uniform(.69,1.17,k)
        xy=np.column_stack((np.cos(t)*d,np.sin(t)*d))+i*tilt*.39
        height=h*(z+xy@tilt+g.uniform(-.18,.18,k))
        pts.extend(np.column_stack(((xy*[a,b])@np.array([[c,s],[-s,c]]),height)))
    pts=np.asarray(pts)
    hull=ConvexHull(pts)
    faces=pts[hull.simplices]
    normal=hull.equations[:,:3]
    inward=np.sum(np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])*normal,axis=1)<0
    faces[inward]=faces[inward,::-1]
    colour=tone*np.clip(.67+.39*faces[...,2]/h,.37,1.)[...,None]*np.ones_like(faces)
    uv=np.stack([faces[...,0]+.83*faces[...,2],faces[...,1]-.59*faces[...,2]],2)/4
    m.tris(WHITE,faces+at,uv,colour)


def _lichen(m,g,profile,angles,n):
    """Lichen follows the turns of the moulding in low lobed colonies."""
    r,z=np.array(profile).T
    for i in range(n//3):
        a=g.choice(angles)+g.normal(0,.139)
        k=int(g.integers(0,len(r)-2))
        t=np.linspace(-1.,1.,8)[None,:]
        h=np.array([0.,1.,2.])[:,None]
        span=g.uniform(.09,.45)
        theta=a+span*t*(1-.18*(h-1)**2)+g.uniform(-.035,.035,(3,8))
        buds=g.uniform(.001,.017,(3,8))*(1-t**4)
        offset=buds-.011*t**6-.006*(h-1)**2
        R=r[k:k+3,None]+offset
        Z=z[k:k+3,None]+.004*np.sin(36*theta)
        pts=np.stack((R*np.cos(theta),R*np.sin(theta),Z),2)
        tint=g.uniform(.42,1.23,(3,8,1))*[.221,.32,.093]
        m.grid(FLOOD,pts,np.stack((theta*.56,Z*1.5),2),tint,True)


def stump(radius=.306,high=1.94,veins=13,seed=21):
    """The fracture climbs to the right as seen from the stair."""
    m=Mesh()
    g=bays.rng('shaft break'+str(seed))
    base=[(.53,-.038),(.53,.094),(.511,.126),(.455,.139),
          (.449,.15),(.469,.18),(.462,.2),(.433,.224),
          (.411,.23),(.372,.30),(.382,.325),(.414,.34),(.411,.361),
          (.398,.379),(.361,.386),(.369,.411),(.362,.427),(.312,.439)]
    base[-1]=(.284,.439)
    m.lathe(WHITE,(0,0,0),base,42,[.52,.72,.95,.6,.54,.98,.94,.74,.64,
              .83,.71,.96,.9,.78,.56,.95,.85,.66])
    patches=[3.42,4.86,5.67,1.57]
    def damp(p,n):
        a=np.arctan2(p[:,1],p[:,0])
        wet=np.max(np.exp(41*(np.cos(a[:,None]-patches)-1)),axis=1)
        return 1.-wet[:,None]*[.59,.40,.74]
    m.shade(damp)
    n=veins*7
    a=np.linspace(0,math.tau,n+1)[None,:]
    f=np.array([0,.04,.16,.49,.72,.87,.956,.989,1.])[:,None]
    rib=(.5+.5*np.cos(veins*a))**1.67
    r=radius*(.955+.129*rib*np.clip(f/.074,0.,1.)+.065*(1-f)**8)
    # Break off the top of a few ridges, leaving full-length flutes below.
    r=r-f**23*g.uniform(.004,.022,a.shape)
    scar=high+.295*np.cos(a-.54)+.027*np.sin(a*4.0)
    for angle in g.uniform(0,math.tau,6):
        scar-=g.uniform(.03,.105)*np.exp((np.cos(a-angle)-1)*g.uniform(39,220))
    z=.405+f*(scar-.405)+f**19*g.uniform(-.018,.018,a.shape)
    p=np.stack((r*np.cos(a),r*np.sin(a),z),2)
    p[:,-1]=p[:,0]
    stain=np.clip(np.sin(5*a+1.3)+.6*np.cos(8*a)-.6,0,1)
    tone=(.727+.301*rib)*(.96-.41*(1-f)**6-.12*f**15)
    tint=tone[...,None]-stain[...,None]*(1-f[...,None])**3*[.31,.23,.35]
    m.grid(WHITE,p,np.stack(np.broadcast_arrays(a/math.tau,z/4),2),tint,True)
    _fault(m,p[-1],g)
    _lichen(m,g,base[1:],patches,62)
    # Cracks traverse the ridges. Interpolate on the very same polygon chords.
    def seam(a0,z0,da,dz,w,steps):
        t=np.linspace(0,1,steps)
        theta=a0+t*da+g.uniform(-.016,.016,len(t))*np.sin(math.pi*t)
        h=z0+t*dz+g.uniform(-.017,.017,len(t))*np.sin(math.pi*t)
        d=theta*n/math.tau
        i=np.floor(d).astype(int)%n
        k=(d%1)[:,None]
        path=(1-k)*p[3,i]+k*p[3,i+1]
        path[:,:2]*=1.004
        path[:,2]=h
        bead(m,path,w,DARK,n=4,taper=np.linspace(1.,.17,steps))
    for a0,z0 in [(3.67,.94),(4.21,1.32),(5.29,1.16)]:
        seam(a0,z0,.66,.31,.005,22)
        seam(a0,z0,-.24,.13,.004,9)
        seam(a0,z0,.14,-.23,.003,11)
    m.solid((0,0,.17),(.85,.85,.34))
    m.solid((0,0,high*.47),(radius*2,radius*2,high*.94))
    return m


def drums(radius=.32,veins=15,seed=48):
    """A pair of fallen fluted drums. Local +X lies along the old colonnade."""
    m=Mesh()
    g=bays.rng(f'fallen-{seed}')
    for j,(x,y,turn,L) in enumerate([(-.124,-.034,.138,.846),(.954,.013,-.098,.94)]):
        part=Mesh()
        a=np.linspace(0,math.tau,veins*5+1)[None,:]
        f=np.array([0,.016,.048,.068,.088,.14,.83,.91,.979,1.])[:,None]
        flute=(.5+.5*np.cos(veins*a+j))**1.35
        scale=np.array([.94,1.,1.013,.985,.955,.933,.933,.964,.99,.93])[:,None]
        r=radius*(scale+.094*flute*np.clip(16*np.minimum(f,1-f)-1.09,0,1))
        r+=g.uniform(-.005,.004,r.shape)
        axial=L*(f-.5)+g.uniform(-.006,.006,r.shape)*(2*f-1)**8
        axial+=(.067*np.cos(a+2*j)+.017*np.sin(4*a+j))*(1-f)**5
        axial-=(.088*np.sin(a+j)+.025*np.cos(3*a-j))*f**5
        p=np.stack((axial,r*np.cos(a),r*np.sin(a)),2)
        p[:,-1]=p[:,0]
        colour=(.81+.19*flute)*(.779+.18*np.sin(a))*np.ones_like(r)
        part.grid(WHITE,p,np.stack(np.broadcast_arrays(a/math.tau,axial/4),2),colour,True)
        _fault(part,p[0],g,0,-1,.009)
        _fault(part,p[-1],g,0,1,.014)
        part.solid((0,0,0),(L,radius*1.76,radius*1.78))
        m.add(part,(x,y,radius*.98),turn)
    return m


def breach(seed=27):
    """Laminated limestone around an exposed pocket of soil and roots."""
    from roots_ay import _bark
    m=Mesh()
    g=bays.rng('breach'+str(seed))
    slab(m,DARK,-.54,-.54,.54,.54,.43,.62,.02,.46,True)
    cover=bays.m_cover(m)
    # A torn socket, squared at the joints, becoming round as the hole narrows.
    a=np.linspace(0,math.tau,37)[None,:]
    span=.51/np.maximum(abs(np.cos(a)),abs(np.sin(a)))
    h=np.array([.21,-.016,-.071,.036,.145,.187,.415,.49])[:,None]
    rad=span*np.array([1.02,1.02,.882,.72,.73,.62,.42,.36])[:,None]
    rad[2:]+=g.uniform(-.047,.042,rad[2:].shape)
    z=h+g.uniform(-.046,.046,rad.shape)
    p=np.stack([rad*np.cos(a),rad*np.sin(a),z],2)
    p[:,-1]=p[:,0]
    tone=np.array([.46,.81,.93,.83,.66,.69,.49,.28])[:,None]*g.uniform(.76,1.,rad.shape)
    m.grid(WHITE,p,np.stack(np.broadcast_arrays(a/math.tau,(z-rad)/4),2),
           tone,False,back=True)
    for j in range(24):
        t=math.tau*j/24
        c=np.array([math.cos(t),math.sin(t),0.])
        d=np.array([-math.sin(t),math.cos(t),0.])*g.uniform(.061,.154)
        r=g.uniform(.271,.394)
        _chips(m,g,c*r+[0,0,g.uniform(.016,.144)],
               (g.uniform(.052,.117),.096,.158),g.uniform(.62,.92),5)
        at=c*r+[0,0,.171]
        cliff.card(cover,at-d,at+d,c*.08+[0,0,-g.uniform(.19,.34)],'beard',N=-c)
    for i in range(5):
        t=np.linspace(0,1,20)
        angle=math.tau*i/5
        height=g.uniform(1.03,1.69)
        run=.164*np.cos(4*t+angle)*np.sin(t*math.pi)
        path=np.stack([.17*math.cos(angle)+run+.047*np.sin(14*t+angle),
                       .14*math.sin(angle)+.13*np.cos(6*t+angle)+.024*np.cos(21*t),
                       .49-height*t+.025*np.sin(19*t)],1)
        _bark(cover,path,.041*(1.-.96*t)**1.22,6,angle,1.21)
        for j in [4,8,11]:
            u=np.linspace(0,1,9)
            v=u*math.pi
            offset=g.uniform(-.28,.28)
            lateral=np.stack([offset*u+.029*np.sin(2.37*v),
                              .066*np.sin(1.49*v),
                              -.421*u+.021*np.sin(3*v)],1)
            twig=path[j]+lateral
            _bark(cover,twig,.018*(1-.91*u),4,angle,1.35)
            if j==8:
                v=np.linspace(0,1,11)
                end=twig[4]+np.stack([-.073*v,.046*np.sin(4*v),-.21*v],1)
                _bark(cover,end,np.linspace(.008,.0017,len(v)),5,angle,.98)
    return m


def braid(r=.32,z=1.71,scale=1.):
    """High pierced plait on a fluted half-column. An upright sconce grows from it."""
    m=Mesh()
    a=np.linspace(0,math.pi,37)
    for q in (-1,1):
        s=r+.019*q*np.cos(8*a)
        bead(m,np.stack((s*np.cos(a),s*np.sin(a),z+.083*q*np.sin(8*a)),1),.022,WHITE,(0,0,1),n=6)
        bead(m,np.stack((r*np.cos(a),r*np.sin(a),z+.129*q+0*a),1),.026,WHITE,(0,0,1),n=6)
    # The raised edge turns over at the tip. Each petal has two skins and
    # a contrasting central vein, and disappears into the lower collar.
    for j in range(8):
        a=math.pi*(.0625+.125*j)
        u=np.array([math.cos(a),math.sin(a),0.])
        v=np.array([-u[1],u[0],0.])
        t=np.linspace(0,1,10)[:,None]
        h=(1.106 if j%2 else .901)
        f=np.linspace(-1.,1.,7)[None,:]
        width=.159*np.sin(math.pi*(.932*t+.031))**.71
        x=width*f
        z=3.683+h*(t-.123*t**9)+.036*f**2*np.sin(math.pi*t)
        r=.266+.286*np.sin(t*1.396)+.223*t**8
        r=r+.044*np.sin(math.pi*t)*(.61*f**2+1.31*np.cos(f*math.pi/2)**10)
        P=r[...,None]*u+x[...,None]*v+z[...,None]*[0.,0.,1.]
        uv=np.stack((.31+x/4,z/4),2)
        c=.863+.093*np.cos(f*math.pi*2)-.156*(1-t)**5
        m.grid(WHITE,P,uv,c*.91,True)
        m.grid(WHITE,P-.026*u,uv,c*.84,True,back=True)
        for k in (0,-1):
            bead(m,P[:,k]-.012*u,.016,WHITE,normal=u,n=4)
    m.lathe(WHITE,(0,0,0),[(.31,3.675),(.368,3.711),(.382,3.744),(.371,3.779),(.34,3.791)],
            32,[.72,.84,.91,.85,.62],a1=math.pi)
    # Four open lancets spring from the cup. Alternate the rake of their
    # rims so the pierced shape is legible in profile down the aisle.
    bead(m,[(0,.238,2.327),(0,.363,2.49),(0,.461,2.72),(0,.526,2.99)],
         .039,BRONZE.mat,taper=[1.35,.79,.71,1.33],tone=1.12,n=8)
    m.lathe(BRONZE.mat,(0,.526,0),[(.035,2.948),(.074,2.989),(.06,3.012),
            (.102,3.065),(.104,3.087),(.067,3.094)],12,.88)
    for q in (-1,1):
        bead(m,[(0,.249,2.351),(q*.064,.35,2.59),(q*.087,.427,2.76),
                (q*.063,.472,2.89),(0,.521,3.013)],.022,BRONZE.mat,n=6,
                taper=[.47,.72,1.,.73,1.],tone=1.26)
        for side in (-1,1):
            d=np.array([q*.78,side*.626,0.])
            base=np.array([0,.526,3.])
            h=.37 if side==1 else .442
            for edge in (-1,1):
                t=np.linspace(0,1,8)
                spread=.045+.148*t+.044*np.sin(math.pi*t)+edge*.049*np.sin(math.pi*t)**.82
                path=base+spread[:,None]*d+(h*t)[:,None]*[0,0,1]
                bead(m,path,.017,BRONZE.mat,normal=(-d[1],d[0],0),n=6,
                     taper=[1.,1.,.88,.82,.7,.59,.46,.2],tone=1.25 if edge>0 else .87)
    W.crystal(m,(0,.526,3.068),.604,.111)
    return Mesh().add(m,scale=scale)


def scatter(seed=39):
    """Broad flaked limestone under a fan of small chips and loose chert."""
    m=Mesh()
    g=bays.rng(str(seed))
    for i in range(182):
        a=g.uniform(0,math.tau)
        r=g.uniform(.49,1.38)
        # Keep the largest slabs to the sides of the shaft, off the stair.
        if i<8:
            a=g.choice([2.78,3.51,5.3,4.18])+g.uniform(-.211,.229)
            r=g.uniform(.72,1.11)
            size=g.uniform(.126,.22)
        elif i<26:
            size=g.uniform(.074,.127)
        else:
            size=g.uniform(.006,.062) if i<104 else g.uniform(.004,.029)
        offset=np.array([r*math.cos(a)-.10,r*math.sin(a)-.39,-.003])
        axes=size*np.array([1.,g.uniform(.41,.96),g.uniform(.24,.99)])
        _chips(m,g,offset,axes,g.uniform(.67,1.),8 if i<26 else 5)
    return m


def alcove(w=1.57,d=.42,high=2.86):
    """Split arches over the bench for matching each mounting to a cut crystal."""
    m=Mesh()
    slab(m,WHITE,-w/2,-d/2,w/2,-d/2+.06,0,high,.023,.68)
    for x in (-w*.47,0.,w*.47):
        slab(m,WHITE,x-.047,-d/2,x+.047,d/2,0,high,.015,.83)
    for x in (-w*.235,w*.235):
        for j in range(2):
            a=outline(.47+j*.051,w*.19+j*.036,high-.58,d/2,n=11)
            bead(m,a+(x,0,0),.038-j*.009,WHITE)
    for z in (.14,.52,1.,1.49,1.93,2.29):
        slab(m,WHITE,-w*.51,-d/2,w*.51,d/2+.036,z-.084,z,.011,.86,True)
    # Fluted closed cabinets, their cast butterfly locks integral with the fronts.
    for i,z in enumerate((.14,.52,1.,1.49,1.93)):
        for q in (-1,1):
            if (i,q) in [(2,-1),(3,1),(1,-1)]:
                continue
            x=q*w*.234
            slab(m,TRIM,x-.29,-d*.39,x+.29,d*.43,z,z+.163,.016,.8,row=bays.band('flutes'))
            slab(m,WHITE,x-.299,-d*.41,x+.299,d*.451,z+.163,z+.219,.016,.89)
            for t in (-1,1):
                folio(m,(x,d*.47,z+.061),(x+t*.097,d*.47,z+.191),(0,1,0),.037,.011,.009,BRONZE.mat,n=4)
    return m


def bridge(width=4.94,rise=1.37):
    """Vault arch matching the crowns of the twin stone niches."""
    m=Mesh()
    a=np.linspace(0,math.pi,42)
    for j in range(4):
        r=width*.5+.081*j
        path=np.stack((r*np.cos(a),0*a+j*.048,(rise+.085*j)*np.sin(a)),1)
        bead(m,path,[.055,.034,.077,.046][j],WHITE,n=8)
        for q in (-1,1):
            bead(m,[(q*r,.048*j,-.613),(q*r,.048*j,.0)],.06,WHITE,n=7)
    for q in (-1,1):
        # Gather all four hanging ribs onto a single stepped impost, then
        # return its lower point into the reveal of the witness niche.
        x=q*(width*.5+.11)
        slab(m,WHITE,x-.226,-.083,x+.226,.335,-.682,-.58,.022,.86,under=True)
        m.lathe(WHITE,(x,.112,0),[(.021,-1.18),(.091,-1.096),(.119,-.879),
                (.17,-.756),(.164,-.726),(.217,-.708),(.218,-.662)],24,.78)
        for j in range(7):
            f=math.pi*(1.04+.92*j/6)
            d=np.array([math.cos(f),math.sin(f),0.])
            folio(m,np.array([x,.112,-1.114])+d*.065,
                  np.array([x,.112,-.69])+d*.182,d,.075,.037,.016,WHITE,.92,n=5)
        for j in range(5):
            a=.108*j+.188
            folio(m,(q*2.47,-.065,.03),(q*(2.47+.133*j)*math.cos(a),-.024,1.409),
                  (0,-1,0),.091,.068,.021,WHITE,n=7)
    return m


def arcaded_edge(run=3.,rise=1.5):
    """Blind arcades in the cheeks below the staircase lip."""
    m=Mesh()
    for i in range(5):
        x=(i-2)*run/5
        for j in range(3):
            path=outline(.35-.036*j,.297-.045*j,rise-.673,.069-.016*j)
            bead(m,path+(x,0,0),.036-.004*j,WHITE,n=6)
            for q in (-1,1):
                u=x+q*(.297-.045*j)
                bead(m,[(u,.069-.016*j,.21),(u,.069-.016*j,rise-.673)],.036-.004*j,WHITE)
    return m


def tide(w=2.95,seed=0):
    """Copper-rich staining wicked down the high face of the arch."""
    m=Mesh()
    g=bays.rng('runoff'+str(seed))
    for q in (-1,1):
        z=np.linspace(2.01,3.977,27)[:,None]
        x=np.linspace(1.064,w*.5,22)[None,:]
        x=np.maximum(.73,x-.294*(z-2.).clip(0,2.)**3/8)
        y=.0015+0*z
        t=g.uniform(0.,1.,x.shape[1])[None,:]
        v=np.clip((z-2.14-t)*1.74,0.,1.)
        c=np.clip((.794+.195*t)*(1-.59*v**2*g.uniform(.7,1.,x.shape)),.18,1.)
        P=np.stack(np.broadcast_arrays(q*x,y,z),2)
        m.grid(WHITE,P,np.stack(np.broadcast_arrays(q*x/4,z/4),2),
               c[...,None]*np.stack((1.-.49*v,.99-.08*v,1.+.063*v),2),True,back=q>0)
    return m


def fluted_pier(height=6.,flutes=11):
    """A fluted shaft, paired astragals, the calyx and its ribbed impost.
    The stone continues to the springing point inside the row of curled petals."""
    m=Mesh()
    z=np.array([0,.031,.074,.095,.128,.171,.221,.254,.276,.39,.51,.66,1.352,1.45,1.702,
                1.92,2.17,3.38,3.54,3.585,3.611,3.64,3.681,3.71,3.74,3.782,3.802,3.831,
                3.92,4.12,4.35,4.54,4.726,4.85,4.975,5.041,5.20,5.38,6.])*height/6.
    r=np.array([.48,.49,.471,.443,.422,.454,.452,.399,.36,.329,.319,.302,.287,.294,.285,
                .275,.267,.262,.269,.283,.323,.339,.331,.303,.315,.353,.349,.324,
                .346,.401,.459,.48,.441,.403,.401,.427,.47,.484,.491])
    # Leave an unfluted drum under the plait, with short fillets against
    # both astragals. The ribs close before the first projecting moulding.
    z=np.insert(z,14,np.array([1.51,1.543,1.559,1.592])*height/6)
    r=np.insert(r,14,[.295,.302,.316,.306])
    z=np.insert(z,19,np.array([1.825,1.858,1.876])*height/6)
    r=np.insert(r,19,[.306,.316,.286])
    r[18]=.303
    a=np.linspace(0,math.pi,flutes*5+1)[None,:]
    v=(1+np.cos(a*flutes*2))**1.42
    amp=np.interp(z*6/height,[0,.276,.52,1.45,1.54,1.876,1.96,3.38,3.58,4.49,4.81,5.18,6.],
                  [0,0,1,1,0,0,1,1,0,0,.85,.41,0])[:,None]
    R=r[:,None]+.012*amp*v
    P=np.stack(np.broadcast_arrays(R*np.cos(a),R*np.sin(a),z[:,None]),2)
    tone=np.interp(z*6/height,[0,.32,.62,3.61,3.69,3.713,3.777,4.48,4.68,5.21,6.],
                   [.58,.79,1.,1.,.99,.59,1.13,.89,.71,1.,1.])
    m.grid(WHITE,P,np.stack(np.broadcast_arrays(a/8,z[:,None]/4),2),(.833+.064*amp*v)*tone[:,None],True)
    _lichen(m,bays.rng('lotus fillets'),list(zip(r[1:8],z[1:8])),[.61,2.07,2.32],39)
    m.solid((0,0,height/2),(.62,.62,height))
    return m
