"""Bed courses, votive lights and the relief of the crossing."""
import math
import numpy as np
from vs_stock import Mesh, Face, ASH, BRINE, METAL, TRIM, block, curve, tube, egg, rand
import vs_tower as T


def drum(r=7., base=1.2, h=6.):
    m, R = Mesh(), rand("split bed")
    for i in range(6):
        a = i*.93*math.pi/12
        z = base+(h-base)*math.sin(a)
        radius = r*math.cos(a)
        for x,b in ((radius,z),(radius+.045,z-.206)):
            n = round(x*4)
            for t in np.linspace(.095+.025*i,math.tau-.095-.025*i,n):
                block(m,(x*math.cos(t),x*math.sin(t),b-.14),
                      (x*(math.tau-.21-.05*i)/(n-1)-.018,.44,.175),R,
                      yaw=t+math.pi/2,solid=False)
    return m


def light_house():
    m = Mesh()
    f = Face((-1,0,0),(1,0,0),(-1,0,2),(1,0,2))
    o = egg(1,.14,.94,1.62)
    import vs_relief as D
    D.frame(m,f,o,.224,.187,"web",False)
    R=rand("votive")
    for a,b in zip(o,np.roll(o,-1,0)):
        n=b-a
        d=np.array([n[1],-n[0]])/np.linalg.norm(n)
        up=R.uniform(.067,.113)
        x=.18*a+.82*b+.244*d
        y=.82*a+.18*b+.244*d
        from vs_stock import craft
        craft.member(m,f.at(*y,.043),f.at(*x,.043),.11,up,D.STONE,"a",
                     up=f.out,arris=.014,col=R.uniform(.84,1.12))
    m.poly(METAL,f.at(o[:,0],o[:,1],-.64),o*.1,.14)
    for a,b in zip(o,np.roll(o,-1,0)):
        for d,c in ((1,.46),(1.39,.85)):
            p,q=(v*[d,d]+[1-d,.94*(1-d)] for v in (a,b))
            u=[f.at(*p),f.at(*p,-1.05),f.at(*q,-1.05),f.at(*q)]
            m.quad(TRIM,*(u if d==1 else u[::-1]),None,c)
    block(m,(0,-.04,-.07),(1.45,.89,.22),rand("sill"),solid=False)
    import vs_green as G
    m.add(G.fringe(.84,.47,52),(.377,-.437,.13),scale=.72)
    return m


def spill(h, *, grains=False):
    """A split pier retaining the bank, with powder still caught in its steps."""
    from vs_stock import FLOOR
    m=Mesh()
    R=rand("broken courses")
    rng=np.random.default_rng(59)
    tops=[]
    def ledge(mat,at,size,**opts):
        # The broken ends overhang the stones below. Close the soffits
        # with the actual four displaced corners of each dressed block.
        start=len(m.parts.get(mat,()))
        block(m,at,size,R,mat=mat,solid=False,**opts)
        corners=[face[0][0,0] for face in m.parts[mat][start:start+4]]
        tops.append(m.parts[mat][-1][0])
        m.quad(mat,*corners[::-1],None,.64)
    # The ends of the stones step back into the drum. The long tails
    # overlap in the wall, beneath the root, even where a face is gone.
    beds=h*np.array([0,.081,.166,.218,.283,.336,.418,.482,.524,
                     .611,.659,.736,.811,.875,.934,1.])
    ends=[.85,.89,.51,.81,.58,.32,.59,.26,.14,.41,.19,.12,.11,-.06,-.39]
    for j,(low,high,tip) in enumerate(zip(beds,beds[1:],ends)):
        bottom=-1.41-.75*(high/h)**4
        width=.88-.32*(high/h)+R.uniform(-.09,.09)
        cy=.13*math.sin(j*1.79)+.12
        angle=R.uniform(-.11,.11)
        centre=np.array([(bottom+tip)/2,cy,low-.034])
        ledge(FLOOR,centre,(tip-bottom,width,high-low+.034),yaw=angle,col=R.uniform(.76,1.14))
        # A broken second stone binds each ledge to one cheek of the gap.
        side=1 if j%3==1 else -1
        ledge(T.WALL,(tip-.52,cy+side*width*(.39 if side>0 else .52),low-.037),
              (R.uniform(.62,1.08),.31,(high-low)*R.uniform(.54,.99)),
              yaw=R.uniform(-.19,.21),tilt=R.uniform(-.13,.13))
    # A single slip runs over the projecting ends, winding first to
    # the ship jamb and then towards the exposed roots high in the gap.
    v,u=np.meshgrid(np.linspace(-1.,1.,23),np.linspace(0.,1.,99))
    t=u[:,0]
    outer=np.interp(t,[0,.085,.19,.263,.37,.51,.62,.745,.84,.94,1],
                    [1.83,1.51,.94,.78,.739,.605,.56,.435,.238,.056,-.66])
    axis=-.135-.152*np.sin(13*u)+.07*np.sin(27*u)+.46*u**4
    wide=.479+.423*(1-u)**4+.095*np.cos(17*u)
    y=axis+v*wide
    # Water splits around the masonry, cutting sharp banks on one side
    # of each channel. The strata fan out where the slope slackens.
    furrow=v+.17*np.sin(u*29)+.061*np.cos(u*53)+.026*np.sin(114*u+8*v)
    cut=np.zeros_like(u)
    for seam,width,depth in ((.29,.17,.135),(-.33,.15,.101),(-.04,.09,.056)):
        d=furrow-seam-.09*np.sin(19*u+seam*15)
        cut+=depth*np.exp(-(d/np.where(d<0,width,.54*width))**2)
    x=outer[:,None]-1.46*abs(v)**3.3-cut+.051*np.sin(47*u+5*v)
    x+=.036*np.cos(52*u-11*v)+rng.uniform(-.047,.047,x.shape)
    shelf=np.zeros_like(u)
    for height in beds[2:-1]:
        lip=u*h-height-.04+.11*np.sin(4*v+height*6)+.07*v
        shelf+=np.exp(-(lip/np.where(lip>0,.166,.059))**2)
    # Expose ledges between separate pockets of powder, with a
    # slumped face below each pocket instead of a continuous curtain.
    x+=.173*shelf-.245*(1-np.exp(-8*u))*(1.1+.58*np.sin(27*u+4*v))
    x-=.105*np.sin(9*v+8*u)**4
    z=u*h-.085+.068*np.sin(10*y+16*u)+rng.uniform(-.017,.017,x.shape)
    bed=np.stack([x,y,z],2)
    if grains:
        # The tips of each chip straddle a point inside a real triangle.
        # Even on the tilted courses there is no air under the grit.
        from vs_stock import unit
        grit=Mesh()
        def flake(face,weights,r,colour,flat=False):
            a,b,c=face
            p=weights@face
            n=unit(np.cross(b-a,c-a))
            angle=rng.uniform(0,math.tau)
            along=unit(b-a)
            along=math.cos(angle)*along+math.sin(angle)*np.cross(n,along)
            across=np.cross(n,along)*rng.uniform(.41,.84)
            count=5 if flat else 3
            theta=np.arange(count)*math.tau/count
            rim=p+r*(np.outer(np.cos(theta),along)+np.outer(np.sin(theta),across)
                     )*rng.uniform(.71,1.21,(count,1))+.14*r*n
            tip=p+r*n*rng.uniform(.32,.59)
            for apex,edge,shade in ((tip,rim,colour),(p-.48*r*n,rim[::-1],colour*.51)):
                tri=np.stack([edge,np.roll(edge,-1,axis=0),np.broadcast_to(apex,edge.shape)],1)
                grit.tris(ASH,tri,tri@np.stack([along,np.cross(n,along)],1),shade)
        for top in tops[:-2]:
            # Powder catches on the projecting ends of both courses.
            for i in range(19):
                face=top[i%2]
                weights=rng.dirichlet(1+13*(face[:,0]>face[:,0].mean()))
                r=rng.uniform(.042,.124) if i<5 else rng.uniform(.018,.066)
                flake(face,weights,r,rng.uniform(.28,.56),i<5)
        # Short branching trains, each with a larger shale chip at its foot.
        for i in range(142):
            start=rng.integers(4,89)
            seam=rng.choice([-.49,-.32,-.11,.07,.29,.42]) + rng.uniform(-.09,.09)
            for j in range(7):
                a=start+j
                b=np.argmin(abs(furrow[a]-seam-rng.normal(0,.072)))
                b=np.clip(b,4,17)
                q=bed[a:a+2,b:b+2].reshape(4,3)
                face=q[[0,1,3] if rng.random()<.5 else [0,3,2]]
                # Large flakes lie in the folds. On the near-vertical
                # face only the fine grains embedded in the bank remain.
                n=unit(np.cross(face[1]-face[0],face[2]-face[0]))
                r=rng.uniform(.069,.117) if j==0 else rng.uniform(.012,.052)
                r*=.28+.74*max(0.,n[2])
                flake(face,rng.dirichlet([2,2,2]),r,rng.uniform(.082,.31),j==0)
        return grit
    tone=.261+.042*np.sin(7*v+3*u)-.16*v**2+.049*np.sin(45*u+7*v)-1.08*cut+.063*shelf
    c=(tone+rng.uniform(-.105,.113,tone.shape)).clip(.078,.48)[...,None]*[.87,.91,1.]
    # Powder fills the sharp corners of the runnels. Keep its shading
    # continuous across them and let the individual flakes catch light.
    def lengths(axis):
        return np.cumsum(np.linalg.norm(np.diff(bed,axis=axis,prepend=np.take(bed,[0],axis=axis)),axis=2),axis=axis)
    uv=np.stack((.39*lengths(1)+.61*y,.34*lengths(0)+.66*z),2)*.58
    m.grid(ASH,bed,uv,c*.89,smooth=True)
    # Cinders cut through the slope at the margins of the rills.
    for i in range(49):
        a=R.randrange(7,90)
        b=R.choice((6,8,11,15,17))
        r=R.uniform(.028,.121)
        ledge(FLOOR,bed[a,b]-[.4*r,0,.54*r],(1.74*r,.91*r,r),
              yaw=R.uniform(-.81,.65),tilt=R.uniform(-.58,.62))
    return m


def talus(level, seed=43):
    """Flaked stone washed ahead of the slide, leaves trapped at its edges."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    # Powder collects in long, flat fans. The first stones block
    # the wash, leaving handfuls of fine charcoal at their feet.
    # Give each fragment a buried perimeter and one uneven ridge.
    for count,sides,base,reach in ((251,8,.057,3.8),(740,6,.032,5.2),(963,4,.016,5.51)):
        theta=rng.uniform(-1.12,1.32,count)
        distance=rng.uniform(.42,reach,count)
        x=7.72+distance*np.cos(theta)
        y=-.18+.69*distance*np.sin(theta)
        y=np.clip(y,-1.14,1.41)+rng.normal(0,.091,count)
        r=base*rng.uniform(.33,1.48,(count,1))
        u=np.arange(sides)[None,:]*math.tau/sides+rng.uniform(-.21,.21,(count,sides))
        angle=theta[:,None]+rng.normal(0,.72,(count,1))
        cs,sn=np.cos(angle),np.sin(angle)
        a=r*np.cos(u)*rng.uniform(.75,1.46,u.shape)
        b=r*np.sin(u)*rng.uniform(.39,.93,u.shape)
        X=x[:,None]+a*cs-b*sn
        Y=y[:,None]+a*sn+b*cs
        # The walkable stone is the second bed wherever ash peters out.
        bed=np.maximum(.0,level(X,Y)+.012)
        z=bed-rng.uniform(.002,.008,u.shape)
        skirt=np.stack([X,Y,z],2)
        h=np.maximum(.0,level(x,y)+.012)+r[:,0]*rng.uniform(.12,.58,count)
        high=np.broadcast_to(np.c_[x,y,h][:,None,:],skirt.shape)
        tri=np.stack([skirt,np.roll(skirt,-1,axis=1),high],2)
        colour=rng.uniform(.063,.44,(count,1,1,1))*np.array([.92,.94,.86])
        colour=colour*rng.uniform(.79,1.24,(count,sides,1,1))
        colour=colour*np.array([.62,.62,1.19])[None,None,:,None]
        m.tris(ASH,tri,tri[...,:2]*1.2,colour)
    # Tangled slips of dry leaf gather against larger fragments and
    # along the outer edge of the wet paving, beyond the powdered rock.
    for i in range(172):
        x=rng.uniform(7.98,14.55)
        y=rng.choice([-.96,1.26,-2.96,1.95])+rng.normal(0,.19)
        y=min(y,2.92-.42*max(0,x-13))
        heading=rng.normal(.27,1.2)
        extent=rng.uniform(.044,.164)
        u=extent*np.array([math.cos(heading),math.sin(heading)])
        v=u[::-1]*[-1,1]*rng.uniform(.164,.43)
        t=np.array([-1.,-.29,.54,1.])[:,None]
        xy=[x,y]+t*u+t*t*v*.5
        z=np.maximum(.0,level(*xy.T)+.012)
        fold=rng.uniform(.14,.36)*extent
        mid=np.c_[xy,z+fold*np.array([.47,.37,.69,1.])]
        margin=np.array([.018,.81,1.,.024])[:,None]
        tint=np.array([.63,.29,.089])*rng.uniform(.54,1.22)
        for side in (-1,1):
            edge=np.c_[xy+side*v*margin,z+fold*np.array([.466,-.08,.22,.985])]
            blade=np.stack([mid,edge],1)
            col=np.array([tint*1.36,tint*.73])[None].repeat(4,0)
            m.grid(ASH,blade,blade[:,:,:2]/2.5,col,flip=side>0)
    return m


def apron(level):
    """The fallen end of the retaining wall, tailing off into shards."""
    from vs_stock import FLOOR
    m=Mesh()
    rng=np.random.default_rng(125)
    def fragment(x,y,w,d,h,angle,tilt):
        # Start with the eight corners of a roughly chamfered block.
        # Fracture one end diagonally and peel a thinner layer off the top.
        a=np.array([[-.86,-1.],[.79,-1.],[1.,-.72],[1.,.74],
                    [.51,1.],[-.84,1.],[-1.,.66],[-1.,-.79]])
        a[2:4,0]-=rng.uniform(.0,.54,2)
        a+=rng.uniform(-.065,.065,a.shape)
        a*=np.array([w,d])*.5
        cs,sn=math.cos(angle),math.sin(angle)
        shift=np.array([[cs,sn],[-sn,cs]])
        base=max(-.012,level(x,y))+.012
        top=base+.40*h+tilt*a[:,1]+h*rng.uniform(-.06,.06,len(a))
        def course(size,z):
            return np.c_[(a*size)@shift+[x,y],z]
        sole=course(.93,np.minimum(-.014+0*top,top-h))
        rim=course(1.,top-h*rng.uniform(.21,.39,len(a)))
        cap=course(rng.uniform(.57,.94,(len(a),1)),top)
        # Wet ash clings to the broken ends, high against the uphill
        # face. Carry the lower margin right into the bank beneath it.
        if w>.25:
            # Follow the slope at short intervals. One edge per broken
            # corner can bridge an entire hollow on the steep side.
            u=np.arange(6)[None,:,None]/6.
            lip=((1-u)*rim[:,None]+u*np.roll(rim,-1,axis=0)[:,None]).reshape(-1,3)
            lip=np.vstack([lip,lip[0]])
            t=np.linspace(0,1,7)[:,None,None]
            toe=[x,y]+(lip[:,:2]-[x,y])*1.54
            ground=np.maximum(0.,level(*toe.T))-.041
            # Leave the high edge in the stone. Loose ash cannot
            # stand in a vertical skirt below an overhang.
            lip[:,2]=np.minimum(lip[:,2],level(*lip[:,:2].T)+.076)
            p=(1-t)*lip+t*np.column_stack([toe,ground])
            p[:,:,:2]+=(lip[:,:2]-[x,y])*(.16*np.sin(math.pi*t)-.092)
            bed=level(p[...,0],p[...,1])
            jitter=.013*np.sin(41*p[...,0]+19*p[...,1])
            p[...,2]=bed+.049-.096*t[...,0]**2+jitter
            p[0,:,2]=np.minimum(lip[:,2],p[0,:,2])
            col=np.broadcast_to((.21+.18*t)*[.91,.87,.85],p.shape)
            arc=np.cumsum(np.linalg.norm(np.diff(p,axis=1,prepend=p[:,:1]),axis=2),axis=1)
            slope=np.cumsum(np.linalg.norm(np.diff(p,axis=0,prepend=p[:1]),axis=2),axis=0)
            m.grid(ASH,p,np.stack([arc,slope],2)*1.13,col,flip=True)
        tone=rng.uniform(.77,1.16)
        for lower,upper,c in ((sole,rim,.87),(rim,cap,1.14)):
            for j in range(len(a)):
                m.quad(FLOOR,lower[j-1],lower[j],upper[j],upper[j-1],None,tone*c)
        m.poly(FLOOR,cap,cap[:,:2]/4,tone*1.14)
    pieces=[
        (8.23,-.17,.78,.73,.85,-.24,.5),(8.53,.24,.82,.58,.68,.87,-.37),
        (8.61,-.69,.72,.41,.44,.46,.47),(8.63,.86,.41,.39,.31,-.38,.27),
        (8.97,-.24,.79,.48,.56,-.66,-.51),(9.36,.56,.99,.47,.44,.41,.39),
        (9.53,-.87,.57,.42,.32,-.75,-.35),(10.02,.31,.42,.33,.29,.26,.32),
        (10.28,-.28,.36,.39,.19,.36,.29),(10.67,.82,.26,.19,.15,.81,.19)]
    for x,y,w,d,h,angle,tilt in pieces:
        # Low hummocks of ash bank against each rock, with buried
        # skirts following the same wash as the ground below.
        powder=np.random.default_rng(round(x*100))
        a,t=np.meshgrid(np.linspace(0,math.tau,49),np.linspace(0,1,15))
        r=.19+t*(.62+.14*np.cos(5*a+x)+.078*np.sin(9*a))
        X=x+w*r*np.cos(a)*math.cos(angle)-d*r*np.sin(a)*math.sin(angle)
        Y=y+w*r*np.cos(a)*math.sin(angle)+d*r*np.sin(a)*math.cos(angle)
        Z=np.maximum(0.,level(X,Y)+.012)
        Z+=h*(.24*(1-t)**1.38+.058*np.sin(6*a+3*t)*(1-t))-.027*t**3
        Z+=powder.uniform(-.011,.017,Z.shape)
        Z[:,-1]=Z[:,0]
        q=np.stack([X,Y,Z],2)
        m.grid(ASH,q,q[...,:2]*1.31,(.43-.21*t)[...,None]*[.94,.91,.84],flip=True)
        # Dust breaks into little clumps trapped in the folds. Seat each
        # in a visible triangle of the actual skirt around this stone.
        faces=m.parts[ASH][-1][0]
        f=faces[powder.choice(len(faces),204,replace=False)]
        c=f.mean(1)[:,None,:]
        a=np.arange(5)*math.tau/5+powder.uniform(0,6,(len(f),1))
        r=powder.uniform(.006,.039,(len(f),1))*powder.uniform(.66,1.19,a.shape)
        skirt=c+np.stack([r*np.cos(a),r*np.sin(a),-.49*r],2)
        tip=np.broadcast_to(c+[0,0,1]*r[:,:1,None]*.37,skirt.shape)
        tri=np.stack([skirt,np.roll(skirt,-1,1),tip],2)
        m.tris(ASH,tri,tri[...,:2]*2,np.broadcast_to(powder.uniform(.087,.54,(len(f),1,1,1)),tri.shape))
        fragment(x,y,w,d,h,angle,tilt)
        for _ in range(14):
            a=rng.uniform(0,math.tau)
            b=rng.uniform(.45,1.46)
            u=x+b*w*math.cos(a)
            v=y+b*d*math.sin(a)
            if u<8.03 or v< -1.23 or v>1.38:
                continue
            size=rng.uniform(.057,.231)
            fragment(u,v,size,size*rng.uniform(.56,.92),size*rng.uniform(.45,.88),
                     a,rng.uniform(-.55,.55))
    # Dust down the toe where the damp bank nearly touches the paving.
    # Thin dark runs separate the trailing fans of paler powder.
    x,y=rng.uniform([8.,-1.34],[12.6,1.71],(2400,2)).T
    depth=level(x,y)
    for a,b in np.c_[x,y][(depth<-.008)&(depth>-.053)][:87]:
        turn=.36*b+rng.uniform(-.38,.38)
        u=np.array([math.cos(turn),math.sin(turn)])*rng.uniform(.063,.23)
        v=u[::-1]*[-1,1]*rng.uniform(.16,.48)
        t=np.array([-1.,-.42,.18,.65,1.])[:,None]
        q=[a,b]+u*t
        w=v*np.array([.13,.75,1.,.47,.11])[:,None]
        pts=np.stack([q-w,q+w],1)
        z=rng.uniform(-.004,.013,(5,2,1))
        z[[0,-1]]=-.003
        tint=np.array([.89,.86,.94])*rng.uniform(.21,.52)
        m.grid(ASH,np.concatenate([pts,z],2),pts/2.5,tint,flip=True)
    # A fallen stone seldom retains a whole dressed face. Keep some
    # original paving on the largest caps. On the exposed core, use
    # crushed grit at the local scale of the break. Let the dust collect
    # against upward-facing corners and die out under each overhang.
    faces=m.parts.pop(FLOOR)
    for p,uv,c,n in faces:
        if len(p)==6 and np.ptp(p[...,0])>.62:
            m.tris(FLOOR,p,uv,c*.72,n)
            continue
        normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-10)
        plane=np.argmax(np.abs(normal),axis=1)
        u=np.choose(plane[:,None],p.transpose(2,0,1)[[1,0,0]])
        v=np.choose(plane[:,None],p.transpose(2,0,1)[[2,2,1]])
        x,y,z=p.transpose(2,0,1)
        fleck=np.sin(29*x+13*y)*np.sin(49*z-22*x)
        grey=.126+.041*fleck+.091*np.maximum(normal[:,2:3],0)
        film=np.exp(-np.abs(z-level(x,y)-.013)*18)
        grey+=.145*film
        # Keep to the rough stone above the white line of the sheet.
        uv=np.stack([.61*u,.68+.55*(v-v.mean())],2)
        m.tris(BRINE,p,uv,grey[...,None]*c*[3.35,3.19,2.88],n)
    return m


def crossing(w=2.1):
    """The bronze crossing. The first and last masts stand below the peak."""
    from vs_stock import BRZ, craft
    m=Mesh()
    def wire(path,r=.005,c=1.94,sides=6):
        start=len(m.parts.get(METAL,()))
        tube(m,METAL,np.asarray(path)*w,r*w,sides,c,True)
        # Follow a polished band of the bronze all the way round each stay.
        for xyz,uv,colour,n in m.parts[METAL][start:]:
            uv[...,1]=BRZ.v("worn",.49+.33*np.sin(32*xyz[...,0]+41*xyz[...,2]))
            colour*=1.33+.34*n[...,2,None]
    # Hammered belly, turning back into the plaque under both raised rims.
    t=np.linspace(-1,1,25)
    hull=[]
    for breadth,y,z,bend in ((.263,-.004,.079,.041),(.276,-.064,.083,.045),
                             (.318,-.081,.111,.060),(.351,-.072,.144,.077),
                             (.351,-.004,.144,.077)):
        hull.append(np.stack([breadth*t,y+0*t,z+bend*t**4],1))
    hull=np.array(hull)
    uv=np.stack(np.broadcast_arrays(.64*t[None,:],BRZ.v("plate",np.linspace(.06,.94,5))[:,None]),2)
    colour=np.broadcast_to(np.array([.77,1.52,1.74,1.36,.81])[:,None,None],hull.shape)
    m.grid(METAL,hull*w,uv,colour,True)
    for i in (1,3):
        wire(hull[i],.009,2.11)
    for j in range(2,len(t)-2,2):
        wire(hull[1:4,j],.0035,1.85,5)
        craft.turned(m,hull[2,j]*w,(0,-1,0),[(0,.018),(.009,.017),(.016,.006)],
                     BRZ,"plate",7,2.15)
    for side in (-1,1):
        k=0 if side==-1 else -1
        cap=hull[:,k]*w
        m.poly(METAL,cap if side==-1 else cap[::-1],None,1.34)
        wire([(side*x,-.071,z) for x,z in [(.324,.19),(.359,.223),(.38,.254),
                                             (.362,.267),(.35,.245)]],.011,1.98)
    t=np.linspace(-1,1,44)
    for i in range(2):
        wave=np.stack([.465*t,-.059+0*t,.032+.023*i+.014*np.sin(16*t+2*i+1.16*np.sin(6*t))+.004*np.cos(27*t+i)],1)
        wire(wave,.007,1.53)
        for sign in (-1,1):
            strip=np.stack([wave+[0,.059,sign*.005],wave+[0,0,sign*.005]])
            uv=np.stack(np.broadcast_arrays(t[None,:]*1.8,np.array([.32,.39])[:,None]),2)
            m.grid(METAL,strip*w,uv,.81,True,flip=sign>0)
    for j in (-1,0,1):
        centre=j*.172
        head=.366-.068*abs(j)
        wire([(centre,-.058,.124),(centre,-.058,head)],.008,1.66)
        # Fine shrouds fan out behind the sail. Tarnish remains in
        # the valleys of the twisted strands and under the masthead.
        for hand in (-1,1):
            end=centre+hand*(.176 if hand*j==1 else .139)
            length=np.linspace(0.,1.,7)
            shroud=np.stack([centre+(end-centre)*length,
                             -.065-.043*np.sin(math.pi*length)+.006*np.sin(9*length),
                             head-.008+(.174+.077*(end/.351)**4-head)*length
                             -.021*np.sin(np.pi*length)],1)
            wire(shroud,.0042,(.21,1.18,1.34),5)
            wire(shroud+np.stack([.004*np.cos(14*length),-.003+0*length,
                                  .004*np.sin(14*length)],1),.0023,2.33,4)
        # Stays come right down to the gunwale, leaving the edges of
        # the sails in silhouette.
        for side in (-1,1):
            reach=.145 if side*j==1 else .104
            wire([(centre,-.058,head-.012),(centre+side*reach*.52,-.065,head*.5+.06),
                  (centre+side*reach,-.071,.144+.077*((centre+side*reach)/.351)**4)],.004,2.25,5)
        # Swell the middle of each sail. Its seam lines and rolled hems
        # sit on that surface instead of crossing the space behind it.
        a,b=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,7))
        x=centre+a*(.079-.018*b)+.008*b
        y=-.064-(1-a*a)*(.029+.033*np.sin(math.pi*b))-.006*np.cos(3*math.pi*a)
        z=.164+b*(head-.212)+.011*a*a+.008*a*b
        sail=np.stack([x,y,z],2)
        uv=np.stack([x*w/BRZ.metres,BRZ.v("plate",.04+.92*b)],2)
        # Keep the tarnish below the vertex colour ceiling. Let it
        # creep up the seams from the foot of each overlapping panel.
        salt=.52+.21*np.sin(5*a+7*b+j)*np.cos(9*b-3*a)
        salt+=.24*np.cos(3*math.pi*a)-.37*b
        salt=np.clip((salt-.12)*1.54,0,1)[...,None]
        col=(1.07+.12*a-.16*b+.13*np.sin(3*math.pi*a))[...,None]
        col=col*((1-salt)*[1.,.97,.83]+salt*[.19,1.27,1.63])
        m.grid(METAL,sail*w,uv,col,True)
        for edge in (sail[0],sail[-1],sail[:,0],sail[:,-1]):
            wire(edge,.0046,2.25,5)
        for i in (4,8):
            wire(sail[:,i],.0026,1.35,5)
        wire([sail[-1,0],(centre,-.058,head-.013),sail[-1,-1]],.003,2.12,5)
    return m


def tide_ring(r=1.81,n=32):
    """An inlaid stone circle. Two raised bronze lips contain the carved band."""
    from vs_stock import row
    m,R=Mesh(),rand("crossing stones")
    for j in range(n):
        a=np.linspace(j+.018,j+.982,5)*math.tau/n
        for d,k in ((-.15,"rib"),(-.076,"scallop"),(.11,"names")):
            v=d+(.074 if d<-.1 else .186 if d<0 else .078)
            h=R.uniform(.011,.018)
            arc=np.stack((np.cos(a),np.sin(a),0*a),1)
            p=np.stack([arc*(r+q)+[0,0,z] for q,z in
                        ((d,-.006),(d+.006,h),(v-.006,h),(v,-.006))])
            uv=np.stack(np.broadcast_arrays(((a*r)/2)[None],
                        np.array([row(k,t) for t in (.02,.04,.96,.98)])[:,None]),-1)
            m.grid(TRIM,p,uv,R.uniform(.74,1.14),False,flip=True)
    a=np.linspace(0,math.tau,129)
    for d in (-.076,.11):
        tube(m,METAL,np.stack([(r+d)*np.cos(a),(r+d)*np.sin(a),0*a+.015],1),.012,6,1.2)
    return m


def plinth(w=1.08):
    """The two cast panels on a single stone between the feet of a table."""
    m=Mesh()
    block(m,(0,0,.022),(w*1.28,.94,.54),rand("twin ships"),top=1.,solid=True)
    for sign in (-1,1):
        m.add(crossing(w),(0,.414*sign,.09),math.pi if sign==1 else 0.)
    return m


def reach(seed=10):
    """Silt and green shoots along a three-metre joint at the foot of a wall."""
    import vs_green as G
    from vs_stock import FLOOR
    m=Mesh()
    rng=np.random.default_rng(seed)
    R=rand(seed)
    for i in range(13):
        x=rng.uniform(-1.48,1.48)
        y=rng.uniform(-.61,.04)
        for j in range(4):
            size=rng.uniform(.044,.18)
            block(m,(x+rng.uniform(-.21,.21),y+rng.uniform(-.21,.21),-.034),
                  (size,size*R.uniform(.52,1.46),.043+size*.39),R,mat=FLOOR,
                  yaw=R.random()*3,col=R.uniform(.56,1.14),tilt=R.uniform(-.18,.18),solid=False)
        for j in range(5):
            a=rng.uniform(0,math.tau)
            length=rng.uniform(.11,.36)
            root=np.array([x,y,0.])
            t=np.linspace(0,1,6)
            d=np.array([np.cos(a),np.sin(a),0.])
            p=root+length*(d*(t**2)[:,None]+np.array([0,0,1.])*(t*.96-.43*t**2)[:,None])
            tube(m,TRIM,p,.011-.009*t,4,(.44,.83,.19))
            G._leaf(m,p[2],a+math.pi/2,length*.64,.22,rng)
    return m


def stepped_jamb(seed):
    """Fluted posts and paired lotus capitals either side of a tomb mouth."""
    from vs_stock import craft, BRZ, Z
    import vs_relief as D
    m,R=Mesh(),rand(seed)
    for z,b,d,h in [(0,.46,.56,.24),(.23,.4,.475,.115),(.342,.346,.44,.126),
                    (2.79,.368,.47,.134),(2.91,.431,.52,.136),(3.03,.55,.61,.143)]:
        block(m,(0,0,z),(b,d,h),R,solid=False)
    for j in range(6):
        z=.456+j*.39
        block(m,(0,0,z),(.303,.367,.384),R,solid=False)
        for i in range(5):
            a=math.pi*(i+1)/6
            x,y=.161*math.cos(a),-.179*math.sin(a)
            tube(m,TRIM,[(x,y,z),(x,y,z+.387)],.038,7,R.uniform(.83,1.23))
        if j in (0,5):
            craft.turned(m,(0,0,z),Z,[(0,.205),(.035,.219),(.058,.224),
                         (.073,.211),(.114,.199)],BRZ,"strap",18,cap=False)
    f=Face((-.3,-.226,2.54),(.3,-.226,2.54),(-.3,-.226,3.17),(.3,-.226,3.17))
    D.fan(m,f,.30,.018,.038,.311,count=7)
    return m


def trail(seed=84):
    """Roots break the joints at the edge of the walk. Axis X runs down the slope."""
    import vs_root as R
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(7):
        a=np.linspace(0,1,9)
        v=j*.19+.27*np.sin(a*8+j*.54)
        p=np.stack([a*rng.uniform(2.3,4.47),v,.042*(1-a)**7+.024*np.cos(a*17+j)-.14*a**6,
                    (.09-.081*a)*rng.uniform(.29,1.3)],1)
        R._limb(m,rng,p,7,3)
    return m


def capital(r=4.,wall=3.4,seed=1):
    """One corner of the Dralas vault, from the floor up to the cornice."""
    from vs_stock import craft
    import vs_relief as D
    m,R=Mesh(),rand(seed)
    for z,b,d,h in ((0,.61,.62,.28),(.24,.55,.54,.14),(.37,.465,.46,.12),
                    (wall-.59,.431,.45,.157),(wall-.46,.51,.53,.122),
                    (wall-.35,.619,.61,.17),(wall-.2,.73,.68,.126),
                    (wall-.083,.82,.74,.113)):
        block(m,(0,.027,z),(b,d,h),R,solid=False)
    for i in range(5):
        a=(i+1)*math.pi/6
        p=np.array([.207*math.cos(a),-.219*math.sin(a),0.])
        tube(m,TRIM,[p+[0,0,z] for z in (.43,.55,wall-.62,wall-.51)],
             [.039,.044,.044,.039],7)
    f=Face((-.38,-.325,wall-.44),(.38,-.325,wall-.44),
           (-.38,-.325,wall),(.38,-.325,wall))
    D.fan(m,f,.38,.03,.038,.41,9)
    return m


def cornice(r=4.,n=8,seed=3):
    from vs_stock import craft
    import vs_relief as D
    m,R=Mesh(),rand(seed)
    a=r*math.tan(math.pi/n)
    for h,d,b,k in ((-.33,.19,.08,"a"),(-.193,.265,.205,"rib"),
                    (-.057,.326,.076,"a"),(.044,.37,.142,"rib")):
        craft.member(m,(-a,0,h),(a,0,h),d,b,D.STONE,k,arris=.022)
    for i in range(19):
        x=(i-9)*a*.097
        block(m,(x,-.134,-.288),(.093,.092,.169),R,solid=False)
    return m


def dust(level):
    """Little fans of ash caught in the fracture planes of the broken blocks."""
    from vs_stock import FLOOR, unit
    rng=np.random.default_rng(441)
    m=Mesh()
    rock=apron(level)
    for tri,*_ in rock.parts[FLOOR]+rock.parts[BRINE]:
        if len(tri)!=6:
            continue
        centre=tri.reshape(-1,3).mean(0)
        if centre[2]<.083 or centre[0]>10.67:
            continue
        for face in tri:
            a,b,c=face
            n=unit(np.cross(b-a,c-a))
            if n[2]<.6 or np.linalg.norm(np.cross(b-a,c-a))<.013:
                continue
            # Skew each tongue toward the break and return every
            # edge through its support. Preserve the darker corners.
            # Loose, low lobes of powder run across the facets.
            # The inradius keeps the rim on the stone even where an
            # upper corner has been lost.
            lengths=np.linalg.norm(np.roll(face,1,axis=0)-np.roll(face,-1,axis=0),axis=1)
            point=lengths@face/lengths.sum()
            radius=np.linalg.norm(np.cross(b-a,c-a))/lengths.sum()
            axis=unit(b-a)
            t=(np.arange(8)+rng.uniform(-.19,.19,8))*math.pi/4
            lobes=np.outer(np.cos(t),axis)+np.outer(np.sin(t),np.cross(n,axis))
            r=point+lobes*radius*rng.uniform(.54,1.,(8,1))
            top=point+(r-point)*.63+n*rng.uniform(.002,.009,(8,1))
            p=np.stack([r-.006*n,top],1)
            p=np.concatenate([p,p[:1]])
            col=rng.uniform(.29,.48)
            m.grid(ASH,p,p[...,:2]*1.5,col,back=True)
            m.poly(ASH,top,top[:,:2]*1.5,col*1.34)
    # Millet-sized grains and small clods lodge in the crushed edges.
    # Sample the actual top faces, weighted by area, and bury the toes
    # of the four-sided heaps a little below each tilted plane.
    slabs=np.concatenate([p for p,*_ in rock.parts[FLOOR]+rock.parts[BRINE] if len(p)==6])
    ab,ac=(slabs[:,1:]-slabs[:,:1]).transpose(1,0,2)
    area=np.maximum(0,np.cross(ab,ac)[:,2])
    for i in rng.choice(len(slabs),790,p=area/area.sum()):
        p=rng.dirichlet([.8,1.,1.])@slabs[i]
        n=unit(np.cross(ab[i],ac[i]))
        axis=unit(ab[i])
        t=np.arange(4)*math.pi/2+rng.random()*math.pi
        r=rng.uniform(.008,.042)
        rim=p+r*(np.outer(np.sin(t),axis)+np.outer(np.cos(t),np.cross(n,axis)))-.004*n
        tip=np.broadcast_to(p+n*r*rng.uniform(.15,.46),rim.shape)
        tri=np.stack([np.roll(rim,-1,axis=0),rim,tip],1)
        m.tris(ASH,tri,tri[...,:2]*1.7,rng.uniform(.19,.52))
    return m


def whitecaps(w=2.1,seed=227):
    """Chased inlay behind the loaded ship. Share crossing's lower datum."""
    from vs_stock import BRZ, craft
    m=Mesh()
    rng=np.random.default_rng(seed)
    # The black bed runs into the carved stone. A thin upturned
    # shoulder carries a hammered and a verdigris fillet.
    a=np.linspace(0,math.pi,77)
    h=np.stack([.535*np.cos(a),0*a,.027+.37*np.sin(a)**.76],1)
    h[:,1]=-.016
    out=np.stack([np.cos(a),0*a,np.sin(a)],1)
    profiles=[(-.017,.061),(-.017,-.009),(-.011,-.026),(.002,-.035),
              (.007,-.028),(.013,-.019),(.018,-.023),(.022,.054)]
    p=np.stack([h+out*d+[0,depth,0] for d,depth in profiles])
    uv=np.stack(np.broadcast_arrays(a[None,:]*2.4,BRZ.v("strap",np.linspace(.02,.98,len(p)))[:,None]),2)
    wash=.51+.26*np.cos(a*23)+.13*np.cos(45*a)+.17*np.sin(113*a)
    tones=np.array([.38,.64,.93,1.53,1.13,.38,1.31,.6])
    c=tones[:,None,None]*(1.-wash[None,:,None]*[.76,.19,-.17])
    m.grid(METAL,p*w,uv,c,True,flip=True)
    for j in range(3,76,4):
        craft.turned(m,p[3,j]*w,(0,-1,0),[(-.016,.019),(.005,.024),(.021,.009)],
                     BRZ,"worn",6,(1.51,1.42,1.26))
    # Rolled spray breaks through the two cast waves in the troughs.
    # Each scroll ends in a bead, with its tail cast into the plaque.
    for j,at in enumerate((-.388,-.265,-.127,.077,.229,.366)):
        t=np.linspace(.0,1.,22)
        r=rng.uniform(.041,.064)*(1.-.79*t)
        a=7.54*t-.81
        x=at+np.sign(at)*r*np.cos(a)
        z=.084+r*np.sin(a)
        y=-.071+.087*np.exp(-t*23)+.006*np.sin(5*t)
        q=np.stack([x,y,z],1)
        start=len(m.parts[METAL])
        tube(m,METAL,q*w,w*(.003+.006*(1.-t)),6,(.46,1.17,1.18))
        for xyz,uv,c,n in m.parts[METAL][start:]:
            uv[...,1]=BRZ.v("worn",.51+.36*n[...,2])
            c[...,0]*=1.54+.6*np.sin(41*xyz[...,0]+18*xyz[...,2])
        craft.turned(m,q[-1]*w,(0,-1,0),[(-.016,.011),(0,.019),(.014,.01)],
                     BRZ,"worn",6,(1.5,1.27,1.01))
    return m
